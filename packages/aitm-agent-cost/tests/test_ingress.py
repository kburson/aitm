"""Exercise the real C44 receiver with a disposable story and no publication."""

import json
from dataclasses import replace
from uuid import UUID

import pytest
import test_effort_core_export as producer
from aitm_core.models.common import LocalOutcome
from aitm_core.models.operations import story_event_path
from aitm_core.usage import ingest_usage
from pinned_evidence_fixture import pinned_evidence as pinned_evidence
from test_cost import approve, read
from test_effort_core_export import export_evidence as export_evidence
from test_registration import registry
from tests.unit import test_c44 as core

from aitm_agent_cost import EVENT, NAME


@pytest.fixture
def destination(monkeypatch):
    monkeypatch.setattr(core, "STORY", 457)
    monkeypatch.setattr(core, "PATH", story_event_path(457))
    monkeypatch.setattr(core, "registry", lambda: registry(NAME))
    return replace(core.source(), extension=NAME, event_type=EVENT)


def refresh(target, operation):
    return replace(
        target,
        snapshot=target.backend.snapshot(),
        context=replace(target.context, operation=operation),
    )


def test_ambiguous_delivery_conflict_and_rate_revision(
    export_evidence, destination, tmp_path
):
    repo = export_evidence
    producer.exact_receipt(repo)
    producer.roster(repo)
    pair = producer.artifact(repo)
    pin = approve(repo, pair)
    value = read(repo, pin)
    project = producer.PROJECT
    with pytest.raises(ValueError):
        value.submit(UUID(int=2), destination)
    with pytest.raises(ValueError):
        value.submit(project, replace(destination, story=458))
    for blocked in [
        registry(),
        core.load_extensions(
            core.SimpleNamespace(
                config=core.SimpleNamespace(extensions=core.ExtensionConfig(enabled=()))
            ),
            (),
        ),
    ]:
        result = value.submit(project, replace(destination, registry=blocked))
        assert result.command.local is LocalOutcome.UNAVAILABLE
    assert destination.snapshot == destination.backend.snapshot()
    before = core.replay(destination)
    value.submit(project, destination)
    retry = refresh(destination, "retry")
    assert len(core.replay(retry).domains["evidence"].usage) == 1
    assert (
        read(repo, pin).submit(project, retry).command.local is LocalOutcome.COMPLETED
    )
    changed = value.observation.model_copy(update={"source_digest": "f" * 64})
    assert ingest_usage(retry, changed).command.local is LocalOutcome.CONFLICT
    assert retry.snapshot == retry.backend.snapshot()
    rate = tmp_path / "revised.json"
    rate.write_bytes(
        producer.CARD.read_bytes().replace(
            b'"uncached_input_per_million":"2"', b'"uncached_input_per_million":"3"'
        )
    )
    original = json.loads(pair[2])["manifest"]["planning_commit"]
    updated = producer.artifact(repo, rate_card=rate, source_pin=original)
    revised = read(repo, approve(repo, updated, rate))
    stale = replace(destination, context=replace(destination.context, operation="late"))
    assert revised.submit(project, stale).command.local is LocalOutcome.CONFLICT
    assert (
        revised.submit(project, refresh(destination, "new-rate")).command.local
        is LocalOutcome.COMPLETED
    )
    after = core.replay(destination)
    assert after.domains["lifecycle"] == before.domains["lifecycle"]
    facts = after.domains["evidence"].usage
    assert len(facts) == 2
    assert facts[EVENT, pin.report].quantity == 381000000
    assert facts[EVENT, pin.report].provenance.source_digest == pin.bundle_sha256
    assert facts[EVENT, updated[1]].quantity == 471000000


def test_live_planning_pins_and_delayed_usage(tmp_path, destination, monkeypatch):
    """Timing alone, then a delayed turn, through installed wheels and real Git."""
    from test_effort_session_publication import git

    monkeypatch.setenv("GIT_CONFIG_GLOBAL", "/dev/null")
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    repo = tmp_path / "planning"
    repo.mkdir()
    git(repo, "init", "-b", "planning")
    git(repo, "config", "user.email", "fixture@example.invalid")
    git(repo, "config", "user.name", "Fixture")
    producer.write(
        repo, producer.STORY + "/story.md", b'---\nid: 457\ntitle: "test"\n---\n'
    )
    producer.write(repo, producer.STORY + "/events.jsonl", b"")
    producer.roster(repo)
    first = approve(repo, producer.artifact(repo))
    missing = read(repo, first)
    assert missing.totals.picodollars is None
    assert missing.observation.availability == "unknown"
    assert (
        missing.submit(producer.PROJECT, destination).command.local
        is LocalOutcome.COMPLETED
    )
    producer.exact_receipt(repo)
    latest = approve(repo, producer.artifact(repo))
    complete = read(repo, latest)
    assert complete.totals.complete and complete.totals.picodollars == 381000000
    assert (
        complete.submit(producer.PROJECT, refresh(destination, "delayed")).command.local
        is LocalOutcome.COMPLETED
    )
    assert read(repo, first) == missing
    facts = core.replay(destination).domains["evidence"].usage
    assert len(facts) == 2
    assert facts[EVENT, first.report].quantity is None
    assert facts[EVENT, latest.report].quantity == 381000000
    assert not git(repo, "status", "--porcelain")

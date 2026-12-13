from hashlib import sha256
from json import dumps, loads

import pytest

from aitm_core.delivery.source_inventory import (
    SourceReadbackRefused,
    read_source_inventory,
)
from tests.unit.test_c15 import EVENTS, POLICY, STAMP, graduated

READY = {
    "workflow_id": "core",
    "revision": "c" * 64,
    "state_id": "ready-for-plan",
    "label": "Ready",
}


def transition(journal, target):
    rows = journal.splitlines()
    previous = loads(rows[-1])
    source = previous["data"]["initial_state" if len(rows) == 1 else "to"]
    row = {
        "v": 1,
        "id": "advance" if len(rows) == 1 else "depart",
        "operation_id": "advance-op" if len(rows) == 1 else "depart-op",
        "story": 16,
        "ts": STAMP,
        "type": "core.state.changed",
        "sequence": len(rows) + 1,
        "prior_log_digest": sha256(journal).hexdigest(),
        "actor": {"kind": "tool"},
        "policy_digest": POLICY,
        "data": {
            "from": source,
            "to": target,
            "mode": "enforce",
            "edge": {
                "id": "move",
                "workflow_id": target["workflow_id"],
                "revision": target["revision"],
                "source": source["state_id"],
                "target": target["state_id"],
                "kind": "normal",
            },
        },
    }
    return journal + dumps(row).encode() + b"\n"


def inventory(rows, story=16):
    return read_source_inventory(story, "a" * 40, POLICY, {EVENTS: rows}.get)


def test_inventory_retains_exact_native_parking_and_operation_boundaries():
    result = inventory(transition(graduated(), READY))
    assert result.commit == "a" * 40 and result.policy == POLICY
    assert result.lifecycle_state == "ready-for-plan"
    assert [
        (x.phase, x.event, x.operation, x.sequence, x.timestamp)
        for x in result.boundaries
    ] == [
        ("backlog", "created", "graduate", 1, STAMP),
        ("ready", "advance", "advance-op", 2, STAMP),
    ]
    assert set(result.missing) == {"pickup", "assignment", "done"}
    assert result.terminal is None
    assert result.external_qualification == "unverified"
    assert [
        (span.phase, span.entry.event, span.exit.event if span.exit else None)
        for span in result.parking_intervals
    ] == [("backlog", "created", "advance"), ("ready", "advance", None)]

    journal = transition(graduated(), READY)
    result = inventory(
        transition(journal, {**READY, "state_id": "plan", "label": "Plan"})
    )
    assert [
        (span.phase, span.entry.event, span.exit.event if span.exit else None)
        for span in result.parking_intervals
    ] == [("backlog", "created", "advance"), ("ready", "advance", "depart")]


def test_inventory_does_not_infer_parking_from_plan():
    row = loads(graduated())
    row["data"]["initial_state"]["state_id"] = "plan"
    row["data"]["initial_state"]["label"] = "Ready for Planning"
    result = inventory(dumps(row).encode() + b"\n")
    assert result.boundaries[0].phase is None
    assert {"backlog", "ready"} <= set(result.missing)


def test_inventory_refuses_wrong_story_and_broken_prefix():
    with pytest.raises(SourceReadbackRefused, match="belongs to another story"):
        read_source_inventory(
            17, "a" * 40, POLICY, {".aitm/stories/000/17/events.jsonl": graduated()}.get
        )
    broken = transition(graduated(), READY).replace(b'"sequence": 2', b'"sequence": 3')
    with pytest.raises(SourceReadbackRefused, match="sequence"):
        inventory(broken)


def test_installed_route_requires_fresh_shared_ancestry(monkeypatch):
    from types import SimpleNamespace

    from typer.testing import CliRunner

    from aitm_core.cli import delivery_source
    from aitm_core.cli.app import build_cli
    from aitm_core.models.common import LocalOutcome
    from aitm_core.store.continuity import ContinuityStatus
    from aitm_core.store.fetch import Freshness

    tip, ancestor, foreign = "a" * 40, "b" * 40, "c" * 40
    anchor, before_anchor, quarantined = "d" * 40, "e" * 40, "f" * 40
    repository = SimpleNamespace(
        is_ancestor=lambda older, newer: (
            (older, newer)
            in {
                (ancestor, tip),
                (anchor, ancestor),
                (before_anchor, tip),
                (quarantined, tip),
                (anchor, quarantined),
            }
        ),
        _oid=lambda revision: revision,
        resolve_commit_ref=lambda ref: tip,
        read_tree=lambda revision: SimpleNamespace(revision=revision, tree="d" * 40),
        read_blobs=lambda tree, paths: {EVENTS: graduated()},
    )
    shared = SimpleNamespace(status=ContinuityStatus.VERIFIED, valid_tip=tip)
    checked = SimpleNamespace(
        views=SimpleNamespace(shared=shared, code_freshness=Freshness.FRESH),
        outcome=LocalOutcome.COMPLETED,
        policy=SimpleNamespace(revision=tip, source=SimpleNamespace(digest=POLICY)),
    )
    monkeypatch.setattr(delivery_source, "Repository", lambda root, ref: repository)
    monkeypatch.setattr(
        delivery_source,
        "_active_installation",
        lambda probe: (
            SimpleNamespace(
                repository=repository,
                store=SimpleNamespace(
                    root_commit=anchor,
                    store_uuid="test-store",
                    model_copy=lambda update: update,
                ),
            ),
            tip,
        ),
    )
    monkeypatch.setattr(
        delivery_source, "preflight_policy", lambda installation: checked
    )
    monkeypatch.setattr(
        delivery_source,
        "load_profile",
        lambda policy: SimpleNamespace(
            id="core", source=SimpleNamespace(digest=POLICY)
        ),
    )
    monkeypatch.setattr(
        delivery_source,
        "validate_history",
        lambda anchor, revision, **kw: SimpleNamespace(
            tip=revision,
            outcome=LocalOutcome.INTEGRITY_ERROR
            if revision == quarantined
            else LocalOutcome.COMPLETED,
            reason="quarantined planning data",
        ),
    )
    runner = CliRunner()

    def read(*args):
        result = runner.invoke(
            build_cli(),
            ["--json", "evidence", "delivery-source", "16", *args],
            catch_exceptions=False,
        )
        return result.exit_code, loads(result.output)

    code, output = read("--commit", ancestor)
    assert code == 0 and output["inventory"]["commit"] == ancestor
    assert output["inventory"]["external_qualification"] == "unverified"
    code, output = read("--commit", foreign)
    assert code != 0 and "outside verified" in output["evidence"][0]
    code, output = read("--commit", before_anchor)
    assert code != 0 and "outside verified" in output["evidence"][0]
    code, output = read("--commit", quarantined)
    assert code != 0 and "lacks independent admission" in output["evidence"][0]
    shared.status = ContinuityStatus.STALE
    code, output = read()
    assert code != 0 and "inventory" not in output

    shared.status = ContinuityStatus.VERIFIED
    installation, _ = delivery_source._active_installation(repository)
    installation.code_remote = installation.code_remote_ref = None
    installation.store.code_default_ref = "refs/heads/trunk"
    checked.policy.writes_fenced = False
    checked.views.code_freshness = Freshness.LOCAL_ONLY
    checked.views.local = SimpleNamespace(
        ref="refs/heads/trunk", remote=None, observed_commit=tip
    )
    direct, _ = read()
    assert direct != 0
    result = delivery_source._read_installed(
        installation, "hosted", 16, None, allow_local_hosted_policy=True
    )
    assert result.inventory.commit == tip
    checked.views.local.observed_commit = foreign
    refused = delivery_source._read_installed(
        installation, "hosted", 16, None, allow_local_hosted_policy=True
    )
    assert refused.local == LocalOutcome.UNAVAILABLE


def test_assignment_requires_attempt_and_exports_native_rebind():
    from aitm_core.models.operations import story_event_path
    from tests.unit.test_c55 import START, clock, records
    from tests.unit.test_c608_binding import replacement, started

    first = ("core.story.graduated", loads(graduated())["data"])
    session = (started("first", 1),)

    def read(*batches):
        raw = (
            b"\n".join(
                event.raw_record.removesuffix(b"\n") for event in records(*batches)
            )
            + b"\n"
        )
        return read_source_inventory(
            7, "a" * 40, POLICY, {story_event_path(7): raw}.get
        )

    assert "assignment" in read((first,), session).missing
    assert (
        "assignment"
        in read((first,), (START, clock("e2", None, "active")), session).missing
    )
    ended, successor, rebound = replacement()
    event_type, coordinates = rebound
    changed = (event_type, {**coordinates, "recovery_id": "op4"})
    result = read(
        (first,),
        session,
        (START, clock("e3", None, "active")),
        (ended, successor, changed),
    )
    assert "assignment" not in result.missing
    boundary = next(row for row in result.boundaries if row.event_type == event_type)
    assert (
        boundary.prior_binding,
        boundary.binding,
        boundary.prior_generation,
        boundary.generation,
    ) == ("binding-1", "binding-1", 1, 2)

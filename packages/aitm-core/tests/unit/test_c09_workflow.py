"""Check C09 description publishing against seeded local and shared refs."""

from hashlib import sha256
from json import dumps, loads
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from aitm_core.cli.dispatch import publish as retry_publication
from aitm_core.description import DescriptionInput, DescriptionTarget, describe
from aitm_core.events import core_reducers, fold
from aitm_core.models.common import PublicationOutcome
from aitm_core.models.operations import (
    AuthorityOrigin,
    ReadExpectation,
    WriteAuthorization,
    story_event_path,
)
from aitm_core.services import ServicePorts, preflight_policy
from aitm_core.store.objects import GitCommandError
from aitm_core.store.publication import Publisher
from aitm_core.store.reconcile import Resolution, reconcile
from aitm_core.store.remote import GitRemoteAdapter, LeasedPushStatus
from tests.support.c09 import c09_writers as c09_writers
from tests.unit.test_c15 import DESCRIPTION, EVENTS, graduated


def test_describe_attempts_default_publication(description_writers, tmp_path):
    primary, _ = description_writers({EVENTS: graduated()})
    executed = primary.invoke(tmp_path)
    outcome = loads(executed.stdout)
    assert outcome["local"] == "completed"
    assert outcome["publication"] == "verified", executed.stdout
    assert executed.exit_code == 0
    repo = primary.repo
    assert repo.shared == repo.tip()
    saved = repo.read_blobs(repo.tip().tree, (EVENTS, DESCRIPTION))
    assert b"Describe the pinned planning store." in saved[DESCRIPTION]
    story = fold(saved[EVENTS].splitlines(keepends=True), core_reducers())
    assert story.domains["lifecycle"].description.title == "Read the store"


@pytest.mark.parametrize("race_kind", ["authored", "disjoint", "related", "policy"])
def test_racing_writers_replay_only_whole_disjoint_operations(
    description_writers, tmp_path, monkeypatch, race_kind
):
    other_story = 16 if race_kind == "authored" else 17
    files = {EVENTS: graduated()}
    if other_story != 16:
        second_seed = loads(graduated())
        second_seed["story"] = other_story
        files[story_event_path(other_story)] = dumps(second_seed).encode() + b"\n"
    primary, other = description_writers(files)
    repo = primary.repo
    candidates = []

    def race(tip, shared):
        assert repo.shared.revision == shared
        candidates.append(tip)
        if race_kind == "policy":
            settings = repo.read_blobs(repo.code.tree, (".aitm.toml",))[".aitm.toml"]
            updated = settings.replace(b"uv run pytest", b"uv run ruff")
            assert updated != settings
            code = repo.create_commit(
                repo.code, {".aitm.toml": updated}, "Competing policy"
            )
            repo.code = other.repo.code = code
        result = other.handle(tmp_path / "other", story=other_story)
        assert result.publication == "verified", result
        assert repo.shared == other.repo.tip()
        assert repo.shared.revision != tip

    repo.before_send = race
    if race_kind in {"related", "disjoint"}:
        from aitm_core.cli import describe as adapter

        build = adapter.describe
        related = ReadExpectation(
            path=story_event_path(other_story),
            digest=sha256(dumps(second_seed).encode() + b"\n").hexdigest(),
        )

        def read_related(target, fields):
            request = build(target, fields)
            if Path.cwd() != repo.root:
                return request
            if race_kind == "disjoint":
                return request.model_copy(
                    update={"pending_actions": ("deferred-provider-action",)}
                )
            return request.model_copy(
                update={
                    "change": request.change.model_copy(
                        update={"read_set": (*request.change.read_set, related)}
                    ),
                    "intent": request.intent.model_copy(
                        update={
                            "related_preconditions": (
                                *request.intent.related_preconditions,
                                related,
                            )
                        }
                    ),
                }
            )

        monkeypatch.setattr(adapter, "describe", read_related)
    result = primary.handle(tmp_path / "primary")
    assert result.local == "completed", result.evidence
    assert candidates == [repo.pushes[0][0]]
    assert repo.pushes[0][2] is False
    candidates = [revision for revision, _, _ in repo.pushes]
    ran = len(candidates)
    if race_kind != "disjoint":
        assert ran == 1
        assert result.publication == PublicationOutcome.PENDING
        assert result.recovery
        assert any("Publication conflict" in line for line in result.evidence)
        if race_kind == "policy":
            assert any("policy changed" in line for line in result.evidence)
        else:
            assert any("read-set-changed" in line for line in result.evidence)
        assert repo.outbound[result.recovery] == candidates[0]
        assert repo.shared.revision == other.repo.tip().revision
        retry = retry_publication(primary.installation, result.operation_id)
        assert retry.local == "completed", retry.evidence
        assert retry.publication == "pending"
        resolution = Resolution(candidates[0], other.repo.tip().revision)
        retained_before = repo.tip()
        read_exact_ref = repo.read_exact_ref
        for selected, outcome, detail in (
            (
                Mock(side_effect=GitCommandError("show-ref", b"missing retained ref")),
                "unavailable",
                "git show-ref failed: missing retained ref",
            ),
            (
                Mock(return_value=resolution.expected_shared),
                "conflict",
                "retained publication history could not be verified",
            ),
        ):
            with monkeypatch.context() as failed_observation:
                failed_observation.setattr(
                    repo,
                    "read_exact_ref",
                    lambda name: (
                        selected(name)
                        if name == result.recovery
                        else read_exact_ref(name)
                    ),
                )
                rejected = reconcile(
                    primary.installation, result.operation_id, resolution
                )
            selected.assert_called_once_with(result.recovery)
            assert rejected.command.local == outcome
            assert rejected.reason == detail
            assert repo.tip() == rejected.snapshot == retained_before

        resolved = reconcile(primary.installation, result.operation_id, resolution)
        assert resolved.command.local == "completed", resolved.reason
        assert resolved.command.publication == "not-applicable"
        assert repo.tip().revision == other.repo.tip().revision
        assert repo.outbound[result.recovery] == candidates[0]
        if race_kind == "authored":
            installation = primary.installation
            publisher = Publisher(installation)
            original = publisher.request(result.operation_id)
            repo = installation.repository
            authority = preflight_policy(installation).policy
            blobs = repo.read_blobs(repo.tip().tree, (EVENTS, DESCRIPTION))
            replacement = describe(
                DescriptionTarget(
                    16,
                    blobs,
                    original.owner,
                    authority.source.digest,
                    "explicit-replacement",
                    "2026-11-27T19:00:00Z",
                ),
                DescriptionInput(
                    title="Resolved content",
                    actor="operator",
                    want="the retained choice",
                    so_that="it is audited",
                    scope="Use the explicit replacement.",
                ),
            )
            ports = ServicePorts(
                write_authorization=lambda *_: WriteAuthorization(
                    allowed=True, origin=AuthorityOrigin.FIXTURE
                )
            )
            applied = reconcile(
                installation,
                result.operation_id,
                Resolution(candidates[0], other.repo.tip().revision, replacement),
                ports=ports,
            )
            assert applied.command.local == "completed", applied.reason
            assert applied.command.publication == "verified"
            assert publisher.request(replacement.operation_id) == replacement
            lineage = loads(
                repo._git(
                    "cat-file", "blob", publisher._lineage_ref(replacement.operation_id)
                )
            )
            assert lineage["original_request"] == original.request_digest
            assert lineage["replacement_request"] == replacement.request_digest
            assert lineage["retained_revision"] == candidates[0]
        return

    assert ran == 2
    assert result.pending == ("deferred-provider-action",)
    assert result.publication == PublicationOutcome.VERIFIED
    assert repo.pushes[1][2] is True
    assert candidates[0] in {
        revision
        for ref, revision in repo.outbound.items()
        if ref.startswith("refs/aitm/recovery/")
    }
    assert repo.shared.revision == candidates[1]
    pub = Publisher(primary.installation)
    request = pub.request(result.operation_id)
    assert pub.record(repo.tip(), request).command.pending == (
        "deferred-provider-action",
    )
    events = repo.read_blobs(repo.tip().tree, (EVENTS, story_event_path(other_story)))
    for event_stream in events.values():
        assert (
            fold(event_stream.splitlines(keepends=True), core_reducers())
            .domains["lifecycle"]
            .description.title
            == "Read the store"
        )


@pytest.mark.parametrize("pushed", [True, False])
def test_installed_describe_observes_a_lost_ack(description_writers, tmp_path, pushed):
    primary, _ = description_writers({EVENTS: graduated()})
    repo = primary.repo
    original_shared = repo.shared
    if pushed:
        repo.lost_ack = True
    else:
        repo.reject_push = True
    executed = primary.invoke(tmp_path)
    result = loads(executed.stdout)
    assert result["local"] == "completed", executed.stdout
    assert result["publication"] == ("verified" if pushed else "pending")
    [(index, attempted)] = [
        (index, ref)
        for index, (kind, ref) in enumerate(repo.transport)
        if kind == "push"
    ]
    expected_shared = attempted if pushed else original_shared.revision
    assert ("observe", expected_shared) in repo.transport[index + 1 :]
    assert repo.shared.revision == expected_shared
    assert repo.pushes == [(attempted, original_shared.revision, pushed)]
    assert not repo.lost_ack and not repo.reject_push
    if not pushed:
        publisher = Publisher(primary.installation)
        request_ref = publisher._request_ref(result["operation_id"])
        original = repo.outbound[request_ref]
        raw = loads(repo._git("cat-file", "blob", request_ref))
        raw["change"]["read_set"] = []
        corrupt = (
            repo._git("hash-object", "-w", "--stdin", data=dumps(raw).encode())
            .decode()
            .strip()
        )
        repo._git("update-ref", "--no-deref", request_ref, corrupt, original)
        refused = publisher.publish(result["operation_id"])
        assert refused.status == "conflict", refused
        assert refused.local_completed and refused.recovery_ref
        assert repo.shared == original_shared
        repo._git("update-ref", "--no-deref", request_ref, original, corrupt)
        retried = publisher.publish(result["operation_id"])
        assert retried.status == "published", retried
        assert repo.shared.revision == attempted


def test_describe_keeps_an_ack_pending_without_the_exact_remote_update(
    description_writers, tmp_path, monkeypatch
):
    primary, _ = description_writers({EVENTS: graduated()})
    repo = primary.repo
    original_shared = repo.shared.revision
    attempts = []

    def acknowledge_without_update(adapter, route, tip, expected):
        assert adapter.repository is repo
        attempts.append((route, tip, expected, len(repo.transport)))
        return LeasedPushStatus.ACKNOWLEDGED

    monkeypatch.setattr(GitRemoteAdapter, "push_with_lease", acknowledge_without_update)
    result = loads(primary.invoke(tmp_path).stdout)

    assert result["local"] == "completed"
    assert result["publication"] == "pending"
    [(route, tip, expected, index)] = attempts
    assert route == primary.installation.store.planning_remote
    assert (tip, expected) == (repo.tip().revision, original_shared)
    assert ("observe", original_shared) in repo.transport[index:]
    assert repo.shared.revision == original_shared


def test_retained_request_passes_exact_bytes_to_selected_repository(monkeypatch):
    publisher = object.__new__(Publisher)
    publisher.remote = "fixture"
    publisher.namespace = "route"
    writes = []
    retained = []
    blob = "ab" * 20

    def write_blob(data):
        writes.append(data)
        return blob

    publisher.repository = SimpleNamespace(write_blob=write_blob)
    monkeypatch.setattr(
        publisher, "_retain_ref", lambda ref, oid: retained.append((ref, oid))
    )
    operation = SimpleNamespace(
        operation_id="request", model_dump_json=lambda: '{"label":"café"}'
    )

    publisher.retain_request(operation)

    digest = sha256(b"request").hexdigest()
    assert writes == ['{"label":"café"}'.encode()]
    assert retained == [(f"refs/aitm/publication/route/{digest}", blob)]

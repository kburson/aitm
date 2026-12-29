from dataclasses import replace
from importlib.util import find_spec
from types import SimpleNamespace as Namespace
from unittest.mock import Mock

import pytest

from aitm_core import deliverables
from aitm_core.models.attempts import SourceSnapshot
from aitm_core.models.binding import StoryRef
from aitm_core.models.common import CommandResult, LocalOutcome, PublicationOutcome
from aitm_core.models.operations import BlobWrite, ReadExpectation
from aitm_core.services import ServicePorts
from aitm_core.verification.spend import CheckSpend

ARTIFACT = ".aitm/stories/000/16/attachments/result.txt"
DIGEST = "a" * 64


def test_deliverable_add_is_an_installed_route():
    assert find_spec("aitm_core.cli.deliverables") is not None


def _view(tmp_path, key="attempt-a", generation=2):
    state = Namespace(
        story_id=16,
        domains={"lifecycle": Namespace(workflow_state=Namespace(state_id="test"))},
    )
    source = SourceSnapshot(commit="b" * 40, tree="c" * 40)
    return deliverables._View(
        installation=Namespace(
            store=Namespace(
                store_uuid="store",
                planning_ref="refs/heads/records",
                planning_remote=None,
            ),
        ),
        binding=Namespace(
            identity="bound",
            generation=generation,
            session="author",
            worktree=str(tmp_path),
            scope=StoryRef(story=16),
            paths=[Namespace(path=ARTIFACT)],
        ),
        checked=Namespace(policy=Namespace(source=Namespace(digest=DIGEST))),
        snapshot=Namespace(revision="d" * 40),
        raw=b"test log",
        state=state,
        attempt=Namespace(started=Namespace(attempt=key)),
        source=source,
        plan_digest=DIGEST,
        checks=(),
        reads=(
            ReadExpectation(path=".aitm/stories/000/16/events.jsonl", digest=DIGEST),
        ),
    )


def test_registration_identity_tracks_open_attempt_instead_of_holder_generation(
    tmp_path,
):
    first = _view(tmp_path)
    rebound = _view(tmp_path, generation=3)
    restarted = _view(tmp_path, key="attempt-b", generation=4)

    def event(view):
        return deliverables._registration_id(view, ARTIFACT, DIGEST)

    assert event(first) == event(rebound)
    assert event(first) != event(restarted)


def test_bound_parent_symlink_cannot_register(tmp_path, monkeypatch):
    view = _view(tmp_path)
    view.state.domains["lifecycle"].workflow_state.state_id = "dev"
    monkeypatch.setattr(deliverables, "_load", lambda *_: view)
    escaped = tmp_path / "unbound"
    escaped.mkdir()
    (escaped / "result.txt").write_text("external bytes")
    route = (tmp_path / ARTIFACT).parent
    route.parent.mkdir(parents=True)
    route.symlink_to(escaped, target_is_directory=True)
    with pytest.raises(deliverables.DeliverableOperationError):
        deliverables.register_deliverable(
            view.binding, ARTIFACT, installation=view.installation
        )


def test_validation_rejects_reordered_checks_before_managed_work(tmp_path, monkeypatch):
    view = _view(tmp_path)
    checks = (
        deliverables.DeliverableCheck("first", "uv run python first.py"),
        deliverables.DeliverableCheck("second", "uv run python second.py"),
    )
    view = replace(view, checks=checks)
    record = Namespace(
        attempt="attempt-a",
        deliverable_id="artifact",
        path=ARTIFACT,
        raw_digest=DIGEST,
        canonical_digest=DIGEST,
    )
    event = Namespace(id="added", operation_id="operation")
    ref = deliverables._ref(view, record, event)
    monkeypatch.setattr(deliverables, "_load", lambda *_: view)
    monkeypatch.setattr(
        deliverables, "_retained", lambda *_: (record, event, b"content")
    )
    monkeypatch.setattr(deliverables, "load_profile", Mock())
    prepare = Mock()
    monkeypatch.setattr(deliverables, "prepare_deliverable_verification", prepare)
    with pytest.raises(deliverables.DeliverableOperationError, match="accepted checks"):
        deliverables.validate_deliverable(
            ref,
            tuple(reversed(checks)),
            installation=view.installation,
            binding=view.binding,
        )
    prepare.assert_not_called()


@pytest.mark.parametrize("authentic", [True, False])
def test_cold_managed_proof_is_read_before_any_new_preparation(
    tmp_path, monkeypatch, authentic
):
    view = _view(tmp_path)
    saved = Namespace(receipt_proof=f"verification-receipt:{DIGEST}")
    monkeypatch.setattr(
        deliverables,
        "current_check",
        lambda *_: (view.attempt, CheckSpend(1, None, saved)),
    )
    monkeypatch.setattr(deliverables, "_authenticated", lambda *_: authentic)
    prepare = Mock()
    monkeypatch.setattr(deliverables, "prepare_deliverable_verification", prepare)
    if authentic:
        assert (
            deliverables._run_check(view, object(), ServicePorts(), True)
            == saved.receipt_proof
        )
    else:
        with pytest.raises(deliverables.DeliverableOperationError) as error:
            deliverables._run_check(view, object(), ServicePorts(), True)
        assert error.value.command.local == LocalOutcome.UNAVAILABLE
    prepare.assert_not_called()


def test_diagnostic_command_is_preserved_as_validation_refusal(tmp_path, monkeypatch):
    view = _view(tmp_path)
    monkeypatch.setattr(
        deliverables,
        "current_check",
        lambda *_: (view.attempt, CheckSpend(0, None, None)),
    )
    monkeypatch.setattr(deliverables, "DeliverableExecutionRequest", Mock())
    monkeypatch.setattr(
        deliverables,
        "prepare_deliverable_verification",
        Mock(
            return_value=CommandResult(
                operation_id="prepared", local=LocalOutcome.COMPLETED
            )
        ),
    )
    failure = CommandResult(
        operation_id="failed",
        local=LocalOutcome.REFUSED,
        evidence=("diagnostic receipt",),
    )
    monkeypatch.setattr(
        deliverables,
        "run_deliverable_verification",
        Mock(return_value=Namespace(command=failure)),
    )
    with pytest.raises(deliverables.DeliverableOperationError) as error:
        deliverables._run_check(view, object(), ServicePorts(), False)
    assert error.value.command == failure


def test_atomic_publish_preserves_pending_result_and_rechecks_capture(
    tmp_path, monkeypatch
):
    view = _view(tmp_path)
    command = CommandResult(
        operation_id="pending",
        local=LocalOutcome.COMPLETED,
        publication=PublicationOutcome.PENDING,
        recovery="refs/aitm/recovery/pending",
    )
    verify = Mock()
    append = Namespace(records=(b"one exact appended event",))
    monkeypatch.setattr(deliverables, "_observe", lambda *_: view)
    real_append = Mock(return_value=append)
    monkeypatch.setattr(deliverables, "_append", real_append)
    from contextlib import nullcontext

    monkeypatch.setattr(
        deliverables, "Workspace", lambda _: Namespace(lock=nullcontext)
    )
    write = BlobWrite(path=ARTIFACT, content=b"immutable bytes")
    absent = ReadExpectation(path=ARTIFACT, digest=None)

    def mutate(installation, operation, snapshot, *, ports, categories):
        assert installation is view.installation and snapshot is view.snapshot
        assert operation.change.writes == (write,)
        assert operation.change.read_set == (*view.reads, absent)
        assert operation.change.events == (append,)
        assert ports.write_authorization(operation.owner, operation.change).allowed
        verify.side_effect = ValueError("drifting authored bytes")
        assert not ports.write_authorization(operation.owner, operation.change).allowed
        return Namespace(command=command)

    from aitm_core.models.operations import EventAppend

    append = EventAppend(story=16, records=append.records)
    real_append.return_value = append
    monkeypatch.setattr(deliverables, "mutate", mutate)
    with pytest.raises(deliverables.DeliverableOperationError) as error:
        deliverables._publish(
            view,
            ServicePorts(),
            "add",
            "core.deliverable.added",
            object(),
            write,
            absent,
            verify,
        )
    assert error.value.command == command
    assert verify.call_count == 2


def test_equal_historical_shared_tip_does_not_authorize_positive_replay(
    tmp_path, monkeypatch
):
    from aitm_core.store.continuity import ContinuityStatus

    view = _view(tmp_path)
    view.installation.store.planning_remote = "shared"
    view.checked.views = Namespace(
        shared=Namespace(
            valid_tip=view.snapshot.revision,
            status=ContinuityStatus.STALE,
        )
    )
    publishing = Mock()
    monkeypatch.setattr(deliverables, "Publisher", publishing)
    with pytest.raises(deliverables.DeliverableOperationError) as error:
        deliverables._confirm_replay(
            view, Namespace(operation_id="retained"), ServicePorts(), "add", Mock()
        )
    assert error.value.command.operation_id == "retained"
    assert error.value.command.publication == PublicationOutcome.PENDING
    publishing.assert_not_called()


def test_publication_retries_only_same_read_set_after_unrelated_tree_movement(
    tmp_path, monkeypatch
):
    from contextlib import nullcontext

    from aitm_core.models.operations import EventAppend

    view = _view(tmp_path)
    reads = {view.reads[0].path: b"preserved log", ARTIFACT: None}
    view = replace(
        view,
        reads=(
            ReadExpectation(
                path=view.reads[0].path,
                digest=deliverables.digest(reads[view.reads[0].path]),
            ),
        ),
    )
    view.installation.repository = Namespace(
        read_blobs=lambda _, names: {name: reads[name] for name in names}
    )
    newer = replace(view, snapshot=Namespace(revision="e" * 40, tree="f" * 40))
    monkeypatch.setattr(deliverables, "_load", lambda *_: newer)
    monkeypatch.setattr(
        deliverables, "Workspace", lambda _: Namespace(lock=nullcontext)
    )
    monkeypatch.setattr(
        deliverables,
        "_append",
        lambda *_: EventAppend(story=16, records=(b"atomic event",)),
    )
    operations = []

    def mutate(_, operation, snapshot, **_kwargs):
        operations.append((operation, snapshot))
        return Namespace(
            command=CommandResult(
                operation_id=operation.operation_id,
                local=LocalOutcome.CONFLICT
                if snapshot == view.snapshot
                else LocalOutcome.COMPLETED,
            )
        )

    monkeypatch.setattr(deliverables, "mutate", mutate)
    result = deliverables._publish(
        view,
        ServicePorts(),
        "add",
        "core.deliverable.added",
        object(),
        BlobWrite(path=ARTIFACT, content=b"immutable"),
        ReadExpectation(path=ARTIFACT, digest=None),
        Mock(),
    )
    assert result.local == LocalOutcome.COMPLETED
    assert [snapshot for _, snapshot in operations] == [view.snapshot, newer.snapshot]
    assert operations[0][0] == operations[1][0]


def test_format_validation_refuses_invalid_utf8_before_managed_or_publication(
    tmp_path, monkeypatch
):
    view = _view(tmp_path)
    record = Namespace(
        prototype_sha256=DIGEST,
        attempt="attempt-a",
        deliverable_id="artifact",
        path=ARTIFACT,
        raw_digest=DIGEST,
        canonical_digest=DIGEST,
    )
    event = Namespace(id="added", operation_id="operation")
    ref = deliverables._ref(view, record, event)
    monkeypatch.setattr(deliverables, "_load", lambda *_: view)
    monkeypatch.setattr(deliverables, "_retained", lambda *_: (record, event, b"\xff"))
    touches = Mock(side_effect=AssertionError("invalid UTF-8 reached producer"))
    for name in ("_run_check", "_publish", "_confirm_replay"):
        monkeypatch.setattr(deliverables, name, touches)
    monkeypatch.setattr(deliverables, "load_profile", Mock())
    with pytest.raises(deliverables.DeliverableOperationError, match="utf-8") as held:
        deliverables.validate_deliverable(
            ref, (), installation=view.installation, binding=view.binding
        )
    assert held.value.command.local == LocalOutcome.REFUSED
    touches.assert_not_called()

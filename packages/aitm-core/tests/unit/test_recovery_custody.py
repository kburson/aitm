"""Evidence custody binds only its installed, published recovery subject."""

from unittest.mock import Mock

from aitm_core.cli import evidence
from aitm_core.models.common import CommandResult, LocalOutcome


def test_installed_reopen_dispatches_exact_attributable_request(monkeypatch):
    installation = object()
    result = CommandResult(
        operation_id="retained-operation", local=LocalOutcome.COMPLETED
    )
    opener = Mock(return_value=result)
    monkeypatch.setattr(evidence, "Repository", Mock())
    monkeypatch.setattr(
        evidence, "_active_installation", lambda _: (installation, None)
    )
    monkeypatch.setattr(evidence, "reopen_evidence", opener, raising=False)

    command = evidence.handle(
        ("reopen",),
        ("17", "--for", "evidence", "--reason", "Restore proof", "--session", "author"),
    )

    assert command == result
    opener.assert_called_once_with(
        installation, story=17, reason="Restore proof", session="author", ports=None
    )


def test_installed_bind_dispatches_only_derived_evidence_subject(monkeypatch):
    from aitm_core.cli import bind

    installation = object()
    result = CommandResult(
        operation_id="retained-consumption", local=LocalOutcome.COMPLETED
    )
    consumer = Mock(return_value=result)
    monkeypatch.setattr(bind, "Repository", Mock())
    monkeypatch.setattr(bind, "_active_installation", lambda _: (installation, None))
    monkeypatch.setattr(bind, "bind_evidence", consumer, raising=False)

    command = bind.handle(
        ("bind",),
        ("17", "--evidence", "--authority", "authority", "--session", "author"),
    )

    assert command == result
    consumer.assert_called_once_with(
        installation, story=17, identity="authority", session="author"
    )
    blocked = bind.handle(
        ("bind",),
        (
            "17",
            "--evidence",
            "--authority",
            "authority",
            "--session",
            "author",
            "--branch",
            "refs/heads/forged",
        ),
    )
    assert blocked.local != LocalOutcome.COMPLETED
    assert consumer.call_count == 1


def test_evidence_local_image_survives_digest_checked_json_roundtrip():
    from aitm_core.recovery_binding import LocalImage, _image

    image = _image(b"prior\n", b"candidate\n")
    assert LocalImage.model_validate_json(image.model_dump_json()) == image


def _staged_claim():
    from aitm_core.models.attempts import BindingPurpose, SourceSnapshot
    from aitm_core.models.binding import Binding, StoryRef
    from aitm_core.models.common import StoreAnchor
    from aitm_core.models.operations import (
        EventAppend,
        FinalizationIntent,
        Operation,
        OperationCategory,
        ReadExpectation,
        RelatedWriteSet,
    )
    from aitm_core.recovery import CONSUME, _owner
    from aitm_core.recovery_binding import (
        EvidenceClaim,
        _image,
        _observation_bytes,
        _receipt_bytes,
    )

    ref = SourceSnapshot(commit="1" * 40, tree="2" * 40)
    binding = Binding(
        identity="holder",
        purpose=BindingPurpose.EVIDENCE,
        anchor=StoreAnchor(
            store_uuid="3995bf83-d938-4f20-9b2b-b6929b7eb412",
            code_default_ref="refs/heads/trunk",
            planning_ref="refs/heads/planning",
            planning_remote=None,
            root_commit="4" * 40,
        ),
        generation=3,
        scope=StoryRef(story=17),
        session="author",
        worktree="/worktree",
        git_directory="/worktree/.git",
        planning=ref,
        paths=(),
        attempt="attempt",
        source=ref,
        recovery_authority="authority",
    )
    append = EventAppend(story=17, records=(b'{"event":true}',))
    reads = (ReadExpectation(path=append.path, digest="5" * 64),)
    operation = Operation(
        operation_id="holder",
        owner=_owner("author"),
        policy_digest="3" * 64,
        category=OperationCategory.NORMAL,
        intent=FinalizationIntent(
            kind=CONSUME,
            version=1,
            payload=b'{"binding":"holder"}',
            related_preconditions=reads,
        ),
        change=RelatedWriteSet(read_set=reads, events=(append,)),
    )
    return EvidenceClaim(
        binding=binding,
        operation=operation,
        receipt=_image(b"original receipt", _receipt_bytes(binding)),
        observation=_image(None, _observation_bytes(binding)),
    )


def test_staged_claim_roundtrip_preserves_exact_request_and_both_images():
    from aitm_core.recovery_binding import _framed_claim

    claim = _staged_claim()
    restored = _framed_claim("pending.json", claim.bytes())
    assert restored == claim
    assert restored.operation.request_digest == claim.operation.request_digest
    assert restored.operation.change.events == claim.operation.change.events


def test_local_install_resumes_partial_exact_custody_without_rewriting_preview(
    monkeypatch, tmp_path
):
    from types import SimpleNamespace

    from aitm_core import recovery_binding as recovery
    from aitm_core.store.workspace_filesystem import PosixWorkspaceFilesystem

    workspace = SimpleNamespace(
        state=tmp_path,
        filesystem=PosixWorkspaceFilesystem(),
        _record=lambda _: tmp_path / "lease.json",
    )
    claim = _staged_claim()
    old = claim.binding
    binding = old.model_copy(update={"worktree": str(tmp_path)})
    claim = recovery.EvidenceClaim(
        binding=binding,
        operation=claim.operation,
        receipt=recovery._image(claim.receipt.prior, recovery._receipt_bytes(binding)),
        observation=recovery._image(None, recovery._observation_bytes(binding)),
    )
    receipt, observation = recovery._paths(workspace, binding)
    workspace.filesystem.materialize(tmp_path, receipt, claim.receipt.prior, 0o600)
    workspace.filesystem.materialize(
        tmp_path, observation, claim.observation.candidate, 0o644
    )
    install = Mock(wraps=workspace.filesystem.materialize)
    monkeypatch.setattr(workspace.filesystem, "materialize", install)

    recovery._install(workspace, claim)
    recovery._install(workspace, claim)

    install.assert_called_once_with(
        tmp_path, receipt, claim.receipt.candidate, 0o600, observed=claim.receipt.prior
    )
    assert (tmp_path / observation).read_bytes() == claim.observation.candidate
    assert (tmp_path / receipt).read_bytes() == claim.receipt.candidate


def test_local_install_rejects_other_preimage_before_receipt_write(tmp_path):
    from types import SimpleNamespace

    import pytest

    from aitm_core import recovery_binding as recovery
    from aitm_core.store.workspace import BindingConflict
    from aitm_core.store.workspace_filesystem import PosixWorkspaceFilesystem

    workspace = SimpleNamespace(
        state=tmp_path,
        filesystem=PosixWorkspaceFilesystem(),
        _record=lambda _: tmp_path / "lease.json",
    )
    claim = _staged_claim()
    binding = claim.binding.model_copy(update={"worktree": str(tmp_path)})
    claim = recovery.EvidenceClaim(
        binding=binding,
        operation=claim.operation,
        receipt=recovery._image(claim.receipt.prior, recovery._receipt_bytes(binding)),
        observation=recovery._image(None, recovery._observation_bytes(binding)),
    )
    receipt, observation = recovery._paths(workspace, binding)
    workspace.filesystem.materialize(tmp_path, receipt, claim.receipt.prior, 0o600)
    workspace.filesystem.materialize(tmp_path, observation, b"other", 0o644)

    with pytest.raises(BindingConflict, match="Staged evidence custody has changed"):
        recovery._install(workspace, claim)

    assert (tmp_path / observation).read_bytes() == b"other"
    assert (tmp_path / receipt).read_bytes() == claim.receipt.prior


def test_retry_reports_authenticated_pending_request_without_new_operation(monkeypatch):
    from types import SimpleNamespace

    from aitm_core import recovery
    from aitm_core.models.common import PublicationOutcome
    from aitm_core.store.publication import PublicationStatus

    old = _staged_claim().operation
    reopen = old.model_copy(
        update={
            "operation_id": "reopen",
            "intent": old.intent.model_copy(update={"kind": recovery.REOPEN}),
        }
    )
    publisher = Mock()
    publisher.request.return_value = reopen
    publisher.publish.return_value = SimpleNamespace(status=PublicationStatus.PENDING)
    monkeypatch.setattr(recovery, "Publisher", lambda *_: publisher)
    record = object()
    monkeypatch.setattr(
        recovery, "_origin", lambda *_: (record, b"before", b"after", None)
    )
    auth = Mock()
    monkeypatch.setattr(recovery, "_authenticate_operation", auth)
    repository = Mock()
    repository.read_blobs.side_effect = lambda _, paths: dict.fromkeys(
        paths, b"retained"
    )
    installation = SimpleNamespace(
        store=SimpleNamespace(planning_remote="planning"),
        repository=repository,
    )

    result = recovery._publish_pending(installation, 17, "reopen")

    assert result.local == LocalOutcome.COMPLETED
    assert result.publication == PublicationOutcome.PENDING
    assert result.operation_id == "reopen"
    auth.assert_called_once_with(reopen, record, b"before", b"after", b"retained")
    publisher.publish.assert_called_once_with("reopen")


def test_typed_evidence_holder_rejects_branch_and_authored_paths():
    import pytest

    from aitm_core.models.attempts import BindingPurpose, RecoveryConsumption
    from aitm_core.models.evidence import EvidenceSessionStarted

    binding = _staged_claim().binding
    fields = dict(
        attempt=binding.attempt,
        generation=binding.generation,
        purpose=BindingPurpose.EVIDENCE,
        authority_id=binding.recovery_authority,
        binding=binding.identity,
        source=binding.source,
        needs_verification=True,
        session=binding.session,
        worktree=binding.worktree,
        consumption=RecoveryConsumption(
            mode="rerun",
            git_directory=binding.git_directory,
            reopen_event="exact-reopen",
            planning_base=binding.planning,
            proof_refs=(),
            proof_reads=(),
        ),
    )
    for branch, paths in (
        ("refs/heads/forged", ()),
        (None, (".aitm/stories/000/17/attachments/forged.md",)),
    ):
        with pytest.raises(ValueError, match="permits no implementation branch"):
            EvidenceSessionStarted(**fields, branch=branch, allowed_paths=paths)
    assert (
        EvidenceSessionStarted(**fields, branch=None, allowed_paths=()).branch is None
    )


def test_cold_binding_keeps_pending_custody_until_ack_remains_unknown(monkeypatch):
    from types import SimpleNamespace

    from aitm_core import recovery_binding as recovery
    from aitm_core.models.common import PublicationOutcome
    from aitm_core.store.publication import PublicationStatus

    claim = _staged_claim()
    workspace = Mock()
    workspace.installation.store.planning_remote = "planning"
    publisher = Mock()
    publisher.record.return_value = object()
    publisher.publish.return_value = SimpleNamespace(
        status=PublicationStatus.PENDING, recovery_ref=None
    )
    monkeypatch.setattr(recovery, "_images_current", Mock())
    competitor = Mock()
    monkeypatch.setattr(recovery, "_known_competitor", competitor)
    monkeypatch.setattr(recovery, "Publisher", lambda *_: publisher)

    result = recovery._resume(
        workspace, claim.binding.scope, claim, "pending.json", claim.bytes()
    )

    assert result.local == LocalOutcome.UNAVAILABLE
    assert result.publication == PublicationOutcome.PENDING
    assert result.operation_id == claim.operation.operation_id
    publisher.publish.assert_called_once_with(claim.operation.operation_id)
    workspace.filesystem.discard_claim.assert_not_called()
    workspace.filesystem.finish_claim.assert_not_called()
    workspace.filesystem.materialize.assert_not_called()
    competitor.assert_not_called()


def test_cold_binding_releases_only_an_exact_confirmed_loser(monkeypatch):
    from types import SimpleNamespace

    import pytest

    from aitm_core import recovery_binding as recovery
    from aitm_core.store.publication import PublicationStatus

    claim = _staged_claim()
    raw = claim.bytes()
    workspace = Mock()
    workspace.installation.store.planning_remote = "planning"
    publisher = Mock()
    publisher.record.return_value = object()
    publisher.publish.return_value = SimpleNamespace(status=PublicationStatus.CONFLICT)
    read_images = Mock()
    monkeypatch.setattr(recovery, "_images_current", read_images)
    monkeypatch.setattr(recovery, "_known_competitor", Mock(return_value=True))
    monkeypatch.setattr(recovery, "Publisher", lambda *_: publisher)

    with pytest.raises(
        recovery.RecoveryHold, match="recovery-authority-already-consumed"
    ) as denied:
        recovery._resume(workspace, claim.binding.scope, claim, "pending.json", raw)

    assert denied.value.outcome == LocalOutcome.CONFLICT
    read_images.assert_called_with(workspace, claim, stage=True)
    workspace.filesystem.discard_claim.assert_called_once_with(
        workspace.state, "pending.json", raw
    )
    workspace.filesystem.finish_claim.assert_not_called()
    workspace.filesystem.materialize.assert_not_called()


def test_installed_bind_does_not_accept_a_caller_authority_resolver(monkeypatch):
    import pytest

    from aitm_core.cli import bind

    discovery = Mock()
    monkeypatch.setattr(bind, "Repository", discovery)
    injected = Mock()
    with pytest.raises(TypeError, match="authority_lookup"):
        bind.handle(
            ("bind",),
            ("17", "--evidence", "--authority", "authority", "--session", "author"),
            authority_lookup=injected,
        )
    discovery.assert_not_called()
    injected.assert_not_called()


def test_reopen_discovers_and_uses_the_retained_planning_ref(monkeypatch):
    from pathlib import Path
    from types import SimpleNamespace

    from aitm_core.setup import init

    anchor = _staged_claim().binding.anchor.model_copy(
        update={"planning_ref": "refs/heads/actual-recovery-planning"}
    )
    repo = SimpleNamespace(root=Path("/worktree"), ref="refs/heads/aitm-closeout-probe")
    installed_repo = Mock(ref=anchor.planning_ref)
    installed_repo._oid.return_value = "4" * 40
    installation, opening = (
        object(),
        Mock(
            return_value=CommandResult(
                operation_id="opened", local=LocalOutcome.COMPLETED
            )
        ),
    )
    constructor = Mock(return_value=installed_repo)
    open_installation = Mock(return_value=installation)
    monkeypatch.setattr(evidence, "Repository", Mock(return_value=repo))
    monkeypatch.setattr(evidence, "reopen_evidence", opening)
    monkeypatch.setattr(init, "Repository", constructor)
    monkeypatch.setattr(init, "load_installation", open_installation)
    monkeypatch.setattr(init, "state_directory", Mock(return_value=Path("/git/aitm")))
    monkeypatch.setattr(
        init,
        "STATE_FILESYSTEM",
        Mock(
            read=Mock(
                return_value=(
                    '{"anchor":'
                    + anchor.model_dump_json()
                    + ',"accepted_revision":"'
                    + "4" * 40
                    + '"}'
                ).encode()
            )
        ),
    )
    result = evidence.handle(
        ("reopen",),
        ("17", "--for", "evidence", "--reason", "Restore proof", "--session", "author"),
    )

    assert result.local == LocalOutcome.COMPLETED
    constructor.assert_called_once_with(repo.root, anchor.planning_ref)
    open_installation.assert_called_once_with(
        installed_repo, anchor, Path("/git/aitm/installation.json")
    )
    opening.assert_called_once_with(
        installation, story=17, reason="Restore proof", session="author", ports=None
    )


def test_staged_claim_releases_observed_private_output_drift_before_applying(
    monkeypatch,
):
    from types import SimpleNamespace

    import pytest

    from aitm_core import recovery_binding as recovery
    from aitm_core.recovery_proof import RecoveryMode

    claim = _staged_claim().model_copy(
        update={"private_observations": (None, "1" * 64, "2" * 64, "3" * 64)}
    )
    workspace = Mock()
    source = claim.binding.planning
    view = SimpleNamespace(
        snapshot=SimpleNamespace(revision=source.commit, tree=source.tree)
    )
    opened = SimpleNamespace(checkpoint=object())
    stamp = SimpleNamespace(ts="2026-12-09T10:00:00Z")
    monkeypatch.setattr(recovery, "_view", Mock(return_value=view))
    monkeypatch.setattr(recovery, "_read_open", Mock(return_value=opened))
    monkeypatch.setattr(
        recovery, "_selected_holder", Mock(return_value=(claim.binding, object()))
    )
    monkeypatch.setattr(recovery, "_operation", Mock(return_value=claim.operation))
    monkeypatch.setattr(recovery, "_events", Mock(return_value=(stamp,)))
    monkeypatch.setattr(
        recovery,
        "classify_recovery_proof",
        Mock(
            return_value=RecoveryMode(
                "rerun", private_observations=(None, "1" * 64, "4" * 64, "3" * 64)
            )
        ),
    )
    mutate = Mock()
    monkeypatch.setattr(recovery, "_mutate", mutate)

    with pytest.raises(recovery.RecoveryHold, match="recovery-staged-proof-changed"):
        recovery._submit_staged(
            workspace, claim.binding.scope, claim, "pending.json", claim.bytes()
        )

    mutate.assert_not_called()
    workspace.filesystem.discard_claim.assert_called_once_with(
        workspace.state, "pending.json", claim.bytes()
    )
    workspace.filesystem.materialize.assert_not_called()


def test_final_registered_authorizer_fences_companion_drift_without_grant(monkeypatch):
    from types import SimpleNamespace

    from aitm_core import recovery, recovery_binding
    from aitm_core.recovery_proof import RecoveryMode

    original = RecoveryMode("rerun", private_observations=(None, None, "1" * 64, None))
    changed = RecoveryMode("rerun", private_observations=(None, None, "2" * 64, None))
    claim = _staged_claim().model_copy(
        update={"private_observations": original.private_observations}
    )
    workspace = Mock()
    source = claim.binding.planning
    view = SimpleNamespace(
        snapshot=SimpleNamespace(revision=source.commit, tree=source.tree),
        checked=object(),
    )
    opened = SimpleNamespace(checkpoint=object())
    monkeypatch.setattr(recovery_binding, "_view", Mock(return_value=view))
    reobserve_view = Mock(return_value=view)
    monkeypatch.setattr(recovery_binding, "_read_view", reobserve_view)
    monkeypatch.setattr(recovery_binding, "_read_open", Mock(return_value=opened))
    monkeypatch.setattr(recovery_binding, "_images_current", Mock())
    monkeypatch.setattr(
        recovery_binding,
        "_selected_holder",
        Mock(return_value=(claim.binding, object())),
    )
    monkeypatch.setattr(
        recovery_binding, "_operation", Mock(return_value=claim.operation)
    )
    monkeypatch.setattr(
        recovery_binding,
        "_events",
        Mock(return_value=(SimpleNamespace(ts="2026-12-09T10:00:00Z"),)),
    )
    monkeypatch.setattr(
        recovery_binding,
        "classify_recovery_proof",
        Mock(side_effect=(original, changed)),
    )

    def transact(installation, operation, snapshot, *, ports):
        assert installation == workspace.installation and snapshot == view.snapshot
        authorization = ports.write_authorization(operation.owner, operation.change)
        assert not authorization.allowed
        return SimpleNamespace(
            reason=authorization.reason,
            command=CommandResult(
                operation_id=operation.operation_id, local=LocalOutcome.REFUSED
            ),
        )

    monkeypatch.setattr(recovery, "mutate", transact)
    result = recovery_binding._submit_staged(
        workspace, claim.binding.scope, claim, "pending.json", claim.bytes()
    )

    assert result.local == LocalOutcome.REFUSED
    assert result.operation_id == claim.operation.operation_id
    assert result.evidence == ("recovery-staged-proof-changed",)
    reobserve_view.assert_called_once_with(
        workspace.installation, view.checked, view.snapshot, claim.binding.scope.story
    )
    workspace.filesystem.discard_claim.assert_called_once_with(
        workspace.state, "pending.json", claim.bytes()
    )
    workspace.filesystem.materialize.assert_not_called()

"""Contract tests for the typed evidence recovery service."""

from contextlib import nullcontext
from inspect import signature
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from aitm_core import recovery
from aitm_core.delivery import recovery as delivery_recovery
from aitm_core.models.attempts import (
    AttemptReopened,
    BindingPurpose,
    RecoveryAuthority,
    RecoveryConsumption,
    RecoveryOrigin,
    SourceSnapshot,
)
from aitm_core.models.common import CommandResult, LocalOutcome, PublicationOutcome
from aitm_core.store.continuity import ContinuityStatus
from aitm_core.verification import recovery as verification_recovery


@pytest.fixture
def authority():
    return RecoveryAuthority(
        purpose=BindingPurpose.EVIDENCE,
        authority_id="recovery-subject",
        attempt="existing-attempt",
        ended_generation=2,
        source=SourceSnapshot(commit="1" * 40, tree="2" * 40),
        allowed=("proof-reconciliation", "signoff"),
        origin=RecoveryOrigin(
            story=17,
            session="author",
            binding="former-holder",
            closure_event="original-close",
            session_end_event="original-session-end",
            close_operation="original-operation",
            close_digest="a" * 64,
            authority_store="store",
            authority_ref="refs/heads/planning",
            repository="repository",
            policy_digest="b" * 64,
            workflow_digest="c" * 64,
            work_ref="refs/heads/work",
            work=SourceSnapshot(commit="3" * 40, tree="4" * 40),
            plan_digest="d" * 64,
            reason="Recover original proof",
        ),
    )


def test_service_methods_keep_exact_domain_arguments(authority, monkeypatch):
    opened = Mock(
        return_value=CommandResult(
            operation_id="reopen",
            local=LocalOutcome.COMPLETED,
            publication=PublicationOutcome.VERIFIED,
            evidence=(authority.model_dump_json(),),
        )
    )
    monkeypatch.setattr(recovery, "reopen_evidence", opened)
    installation = object()
    service = recovery.RecoveryService(
        installation, authority.origin.session, authority.origin.reason
    )
    assert tuple(signature(service.reopen_evidence).parameters) == ("story", "source")
    assert tuple(signature(service.recover_missing_proof).parameters) == ("authority",)
    result = service.reopen_evidence(17, authority.origin.work)

    assert result == authority
    assert result.source != result.origin.work
    opened.assert_called_once_with(
        installation,
        story=17,
        source=authority.origin.work,
        session=authority.origin.session,
        reason=authority.origin.reason,
    )


def test_typed_opener_does_not_issue_scope_during_pending_publication(
    authority, monkeypatch
):
    monkeypatch.setattr(
        recovery,
        "reopen_evidence",
        Mock(
            return_value=CommandResult(
                operation_id="pending-open",
                local=LocalOutcome.COMPLETED,
                publication=PublicationOutcome.PENDING,
                evidence=("recovery-publication-pending",),
            )
        ),
    )
    service = recovery.RecoveryService(
        object(), authority.origin.session, authority.origin.reason
    )
    with pytest.raises(
        recovery.RecoveryHold, match="recovery-publication-pending"
    ) as hold:
        service.reopen_evidence(authority.origin.story, authority.origin.work)
    assert hold.value.publication == PublicationOutcome.PENDING


def test_typed_opener_requires_work_source_before_dispatch(authority, monkeypatch):
    open_operation = Mock()
    monkeypatch.setattr(recovery, "reopen_evidence", open_operation)
    service = recovery.RecoveryService(
        object(), authority.origin.session, authority.origin.reason
    )
    with pytest.raises(recovery.RecoveryHold, match="recovery-terminal-source-changed"):
        service.reopen_evidence(authority.origin.story, None)
    open_operation.assert_not_called()


@pytest.mark.parametrize("existing_open", (False, True))
def test_wrong_work_pin_refuses_before_any_publication(
    authority, existing_open, monkeypatch
):
    origin = authority.origin
    repo = Mock()
    repo.read_blobs.return_value = {recovery.story_event_path(origin.story): None}
    checked = Mock()
    view = SimpleNamespace(state=object())
    operation = Mock()
    pending = Mock()
    monkeypatch.setattr(recovery, "_mutate", operation)
    monkeypatch.setattr(recovery, "_publish_pending", pending)
    monkeypatch.setattr(recovery, "preflight_policy", Mock(return_value=checked))
    monkeypatch.setattr(recovery, "_view", Mock(return_value=view))
    monkeypatch.setattr(
        recovery, "Workspace", Mock(return_value=SimpleNamespace(lock=nullcontext))
    )
    monkeypatch.setattr(
        recovery,
        "current_attempt",
        Mock(
            return_value=SimpleNamespace(recovery=authority if existing_open else None)
        ),
    )
    monkeypatch.setattr(
        recovery, "_read_open", Mock(return_value=SimpleNamespace(authority=authority))
    )
    basis = SimpleNamespace(checkpoint=object())
    monkeypatch.setattr(recovery, "_checkpoint", Mock(return_value=basis))
    monkeypatch.setattr(recovery, "_scope", Mock(return_value=authority))

    result = recovery.reopen_evidence(
        SimpleNamespace(repository=repo),
        story=origin.story,
        source=authority.source,
        session=origin.session,
        reason=origin.reason,
    )

    assert result.local == LocalOutcome.REFUSED
    assert result.evidence == ("recovery-terminal-source-changed",)
    operation.assert_not_called()
    pending.assert_not_called()


@pytest.fixture
def service_view(authority, monkeypatch):
    repo = Mock()
    state = object()
    original = object()
    attempt = SimpleNamespace(
        recovery=authority,
        recovery_bound=False,
        closed=True,
    )
    views = SimpleNamespace(shared=None)
    checked = SimpleNamespace(views=views)
    installation = SimpleNamespace(
        repository=repo, store=SimpleNamespace(planning_remote=None)
    )
    view = SimpleNamespace(snapshot=repo.tip.return_value, checked=checked, state=state)
    read = Mock(return_value=view)
    monkeypatch.setattr(recovery, "_read_view", read)
    monkeypatch.setattr(recovery, "current_attempt", Mock(return_value=attempt))
    monkeypatch.setattr(
        recovery,
        "_read_open",
        Mock(return_value=SimpleNamespace(authority=authority, checkpoint=original)),
    )
    service = recovery.RecoveryService(
        installation, authority.origin.session, authority.origin.reason, checked=checked
    )
    return service, attempt, original, read


def test_result_reports_qualified_open_awaiting_holder(authority, service_view):
    service, _, original, read = service_view
    result = service.recover_missing_proof(authority)
    assert result.status == "awaiting-holder"
    assert result.publication == PublicationOutcome.NOT_APPLICABLE
    assert result.original is original
    assert result.holder is None
    read.assert_called_once()


def test_foreign_authority_never_inherits_an_open_result(authority, service_view):
    service, _, _, _ = service_view
    result = service.recover_missing_proof(
        authority.model_copy(update={"authority_id": "foreign-authority"})
    )
    assert result.status == "held"
    assert result.reason == "recovery-open-authority-mismatch"
    assert result.original is None


def test_unobserved_shared_snapshot_never_becomes_verified(authority, service_view):
    service, _, _, read = service_view
    service.installation.store.planning_remote = "planning-peer"
    result = service.recover_missing_proof(authority)
    assert result.status == "held"
    assert result.publication == PublicationOutcome.PENDING
    assert result.reason == "recovery-publication-pending"
    read.assert_not_called()


def test_current_verified_shared_result_is_pinned(authority, service_view):
    service, _, _, _ = service_view
    snapshot = service.installation.repository.tip.return_value
    service.installation.store.planning_remote = "planning-peer"
    service.checked.views.shared = SimpleNamespace(
        status=ContinuityStatus.VERIFIED, valid_tip=snapshot.revision
    )
    result = service.recover_missing_proof(authority)
    assert (result.status, result.publication, result.snapshot) == (
        "awaiting-holder",
        PublicationOutcome.VERIFIED,
        snapshot,
    )


@pytest.fixture
def bound_view(service_view, monkeypatch):
    service, attempt, original, _ = service_view
    attempt.recovery_bound = True
    attempt.closed = False
    attempt.clock_mode = "active"
    binding = SimpleNamespace(
        identity="holder", generation=3, session="author", attempt="existing-attempt"
    )
    holder = SimpleNamespace(
        opened=SimpleNamespace(checkpoint=original), mode="rerun", started=object()
    )
    monkeypatch.setattr(
        recovery,
        "Workspace",
        Mock(return_value=SimpleNamespace(lookup=Mock(return_value=binding))),
    )
    monkeypatch.setattr(
        "aitm_core.recovery_binding.read_evidence_holder", Mock(return_value=holder)
    )
    return service, attempt, holder


@pytest.mark.parametrize(
    "reason, expected",
    (
        (None, "effectiveness-proved"),
        ("proof-unavailable", "awaiting-proof"),
        ("live-authority-refused", "held"),
    ),
)
def test_live_rerun_result_retains_only_qualified_evidence(
    authority, bound_view, monkeypatch, reason, expected
):
    service, _, holder = bound_view
    effect = object()
    typed = (
        verification_recovery.RecoveryEffectHold(reason)
        if reason
        else SimpleNamespace(effect=effect)
    )
    monkeypatch.setattr(
        verification_recovery,
        "qualify_current_recovery_effectiveness",
        Mock(return_value=typed),
    )

    result = service.recover_missing_proof(authority)

    assert result.status == expected
    assert result.mode == "rerun"
    assert result.reason == reason
    assert result.effect is (None if reason else effect)
    assert result.holder is (None if expected == "held" else holder.started)


@pytest.mark.parametrize(
    "scenario, expected, reason",
    (
        ("review", "review-proved", None),
        ("delivered", "delivery-observed", None),
        ("missing", "awaiting-proof", "proof-unavailable"),
        ("moved-target", "held", "local-delivery-result-advanced"),
    ),
)
def test_restored_stopped_result_uses_current_delivery_basis(
    authority, bound_view, monkeypatch, scenario, expected, reason
):
    service, attempt, holder = bound_view
    attempt.clock_mode = "terminal-closed"
    holder.mode = "restore-stopped"
    view = SimpleNamespace(recovery=object())
    proof = object()
    monkeypatch.setattr(
        delivery_recovery,
        "load_recovery_view",
        Mock(
            return_value=view,
            side_effect=delivery_recovery.RecoveryCloseoutHold(reason)
            if scenario == "missing"
            else None,
        ),
    )
    monkeypatch.setattr(
        delivery_recovery,
        "_facts",
        Mock(return_value=() if scenario == "review" else (object(),)),
    )
    monkeypatch.setattr(
        delivery_recovery,
        "inspect_recovery_close_evidence",
        Mock(
            return_value=SimpleNamespace(proof=proof),
            side_effect=delivery_recovery.RecoveryCloseoutHold(reason)
            if scenario == "moved-target"
            else None,
        ),
    )

    result = service.recover_missing_proof(authority)

    assert (result.status, result.mode, result.reason) == (
        expected,
        "restore-stopped",
        reason,
    )
    assert result.review is (
        view.recovery if scenario in {"review", "delivered"} else None
    )
    assert result.delivery is (proof if scenario == "delivered" else None)


@pytest.mark.parametrize("matches", (True, False))
def test_pending_replay_checks_authenticated_work_pin_before_retry(
    authority, monkeypatch, matches
):
    origin = authority.origin
    snapshot = SimpleNamespace(tree="tree")
    record = object()
    repo = Mock()
    repo.tip.return_value = snapshot
    repo.read_blobs.side_effect = lambda _, paths: {item: b"retained" for item in paths}
    installation = SimpleNamespace(
        repository=repo, store=SimpleNamespace(planning_remote="planning-peer")
    )
    request = SimpleNamespace(
        intent=SimpleNamespace(kind=recovery.REOPEN),
        change=SimpleNamespace(
            events=(SimpleNamespace(story=17, records=(b"reopen",)),)
        ),
    )
    reopened = AttemptReopened(
        attempt=authority.attempt,
        generation=authority.ended_generation,
        source=authority.source,
        allowance_millis=500,
        closure_reason="missing proof",
        authority=authority,
    )
    publisher = Mock()
    publisher.request.return_value = request
    publisher.publish.return_value = SimpleNamespace(
        status=recovery.PublicationStatus.PUBLISHED
    )
    authenticated = Mock()
    monkeypatch.setattr(recovery, "Publisher", Mock(return_value=publisher))
    monkeypatch.setattr(
        recovery, "_origin", Mock(return_value=(record, b"before", b"after", None))
    )
    monkeypatch.setattr(recovery, "_authenticate_operation", authenticated)
    monkeypatch.setattr(
        recovery,
        "validate_envelope",
        Mock(
            return_value=SimpleNamespace(
                type="core.attempt.reopened", data=reopened.model_dump(mode="json")
            )
        ),
    )

    source = origin.work if matches else authority.source
    if matches:
        assert (
            recovery._publish_pending(installation, 17, "reopen", source=source) is None
        )
        publisher.publish.assert_called_once_with("reopen")
    else:
        with pytest.raises(
            recovery.RecoveryHold, match="recovery-terminal-source-changed"
        ):
            recovery._publish_pending(installation, 17, "reopen", source=source)
        publisher.publish.assert_not_called()
    authenticated.assert_called_once_with(
        request, record, b"before", b"after", b"retained"
    )


@pytest.mark.parametrize("history_kind", ("delivered", "held", "original-only"))
def test_retired_holder_reads_independently_authentic_history(
    authority, service_view, monkeypatch, history_kind
):
    from aitm_core import recovery_terminal, signoff
    from aitm_core.models.evidence import EvidenceSessionStarted

    service, attempt, original, read = service_view
    attempt.recovery_bound = True
    attempt.generation = 3
    attempt.recovery_generations = {3: authority}
    attempt.recovery = None
    view = read.return_value
    view.raw = b"event view"
    view.state = SimpleNamespace(next_sequence=30)
    candidate = EvidenceSessionStarted(
        attempt=authority.attempt,
        generation=3,
        binding="recovery-holder",
        purpose=BindingPurpose.EVIDENCE,
        authority_id=authority.authority_id,
        source=authority.source,
        needs_verification=False,
        consumption=RecoveryConsumption(
            mode="restore-stopped",
            git_directory="/fixture/.git",
            reopen_event="reopen",
            planning_base=authority.source,
        ),
        session="author",
        worktree="/fixture",
        branch=None,
        allowed_paths=(),
    )
    events = [
        SimpleNamespace(
            type="core.attempt.reopened",
            id="reopen",
            data={"authority": authority.model_dump(mode="json")},
        ),
        SimpleNamespace(
            type="core.session.started",
            id="holder",
            data=candidate.model_dump(mode="json"),
        ),
    ]
    monkeypatch.setattr(recovery, "_events", Mock(return_value=events))
    monkeypatch.setattr(
        recovery_terminal, "_regular", Mock(return_value=b"prior signed receipt")
    )
    pin = object()
    monkeypatch.setattr(
        signoff.CloseReceipt,
        "model_validate_json",
        Mock(return_value=SimpleNamespace(recovery_work=pin)),
    )
    delivered = SimpleNamespace(delivery=object())
    proof = (
        delivery_recovery.RecoveryCloseoutHold("proof-unavailable")
        if history_kind == "held"
        else delivery_recovery.RecoveryCloseoutHistory(
            original, delivered if history_kind == "delivered" else None
        )
    )
    reader = Mock(return_value=proof)
    monkeypatch.setattr(delivery_recovery, "read_recovery_closeouts", reader)
    workspace = Mock(
        side_effect=AssertionError("Historical read does not consult a lease")
    )
    monkeypatch.setattr(recovery, "Workspace", workspace)

    result = service.recover_missing_proof(authority)

    workspace.assert_not_called()
    _, coordinates = reader.call_args
    assert coordinates["subject"].work_pin is pin
    assert coordinates["subject"].holder_event == "holder"
    assert coordinates["before_sequence"] == 30
    if history_kind == "delivered":
        assert (result.status, result.mode, result.delivered) == (
            "delivered",
            "restore-stopped",
            delivered,
        )
        assert result.original is original
    else:
        assert result.status == "held"
        assert result.reason == (
            "proof-unavailable" if history_kind == "held" else "proof-conflict"
        )

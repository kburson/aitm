"""Recovery proof uses the retained work and consumes one exact holder spend."""

import pytest

from aitm_core.execution.admission import ExecutionRequest
from aitm_core.models.attempts import ExecutionCandidate, SourceSnapshot
from aitm_core.models.verification import MANAGED_EXECUTOR, CaptureManifest
from aitm_core.reducers.attempts import AttemptIntegrityError, _record_execution

BASE = SourceSnapshot(commit="a" * 40, tree="b" * 40)
WORK = SourceSnapshot(commit="c" * 40, tree="d" * 40)


def request(**extra):
    return ExecutionRequest(
        story=1,
        attempt="attempt",
        generation=3,
        binding="holder",
        session="agent",
        request_id="request",
        action_key="core.verify.local-pre-push",
        executor=MANAGED_EXECUTOR,
        candidate=ExecutionCandidate(source=WORK),
        **extra,
    )


def test_ordinary_request_omits_recovery_authority_and_recovery_round_trips():
    assert "recovery_authority_id" not in request().model_dump()
    recovery = request(recovery_authority_id="authority")
    assert ExecutionRequest.model_validate_json(recovery.model_dump_json()) == recovery


def test_recovery_manifest_declares_exact_branchless_tracked_capture():
    from aitm_core.models.verification import RecoveryCapture

    pin = RecoveryCapture(
        authority="authority",
        holder_event="holder",
        work_ref="refs/heads/author",
        plan_digest="4" * 64,
    )
    manifest = CaptureManifest(
        authority_store="store",
        story=1,
        attempt="attempt",
        binding="holder",
        generation=3,
        branch=None,
        source=WORK,
        policy=BASE,
        policy_digest="5" * 64,
        declarations=(),
        output_roots=(),
        entries=(),
        recovery=pin,
    )
    assert CaptureManifest.model_validate_json(manifest.content) == manifest
    for switched in (
        dict(branch="refs/heads/author"),
        dict(declarations=("checker.py",)),
    ):
        with pytest.raises(ValueError):
            CaptureManifest.model_validate(manifest.model_dump() | switched)


@pytest.mark.parametrize(
    ("origin", "action", "executor", "ident", "valid"),
    [
        (False, "managed-verification", "legacy", "authority", True),
        (False, "managed-verification", "legacy", None, False),
        (False, "managed-verification", "legacy", "other", False),
        (False, "core.verify.local-pre-push", MANAGED_EXECUTOR, "authority", False),
        (True, "managed-verification", MANAGED_EXECUTOR, "authority", False),
        (True, "core.verify.local-pre-push", "other", "authority", False),
        (True, "core.verify.local-pre-push", MANAGED_EXECUTOR, "authority", True),
        (None, "core.verify.local-pre-push", MANAGED_EXECUTOR, "authority", False),
    ],
)
def test_c55_separates_legacy_from_exact_origin_bearing_action(
    origin, action, executor, ident, valid
):
    from types import SimpleNamespace as NS

    from aitm_core.models.attempts import ExecutionRecorded

    authority = NS(
        authority_id="authority",
        allowed=("managed-verification",),
        origin=NS(work=WORK) if origin else None,
    )
    base = NS(
        executions={},
        generation=3,
        binding="holder",
        closed=False,
        clock_mode="active",
        source=BASE,
        recovery_generations={3: authority} if origin is not None else {},
        evidence_generations=(NS(generation=3, binding="holder"),) if origin else (),
        recovery_bound=True,
        recovery=authority if origin is not None else None,
        model_copy=lambda *, update: update,
    )
    fact = ExecutionRecorded(
        attempt="attempt",
        generation=3,
        execution_id="exec",
        request_id="request",
        action_key=action,
        executor=executor,
        authority_store="store",
        authority_ref="refs/heads/planning",
        expected_prior_version="a" * 40,
        source=BASE,
        phase="prepared",
        candidate=ExecutionCandidate(source=WORK, capture_manifest="6" * 64),
        recovery_authority_id=ident,
    )
    if valid:
        assert _record_execution(base, fact)["executions"]["exec"] == (fact,)
    else:
        with pytest.raises(AttemptIntegrityError):
            _record_execution(base, fact)


@pytest.mark.parametrize(
    "result", ["diagnostic-passed", "failed", "publication-pending"]
)
def test_nonauthoritative_process_result_cannot_start_marker_production(result):
    from types import SimpleNamespace as NS

    from aitm_core.models.common import CommandResult, LocalOutcome, PublicationOutcome
    from aitm_core.verification.recovery import record_recovery_effect

    command = CommandResult(
        operation_id="run",
        local=LocalOutcome.COMPLETED,
        publication=PublicationOutcome.PENDING
        if result == "publication-pending"
        else PublicationOutcome.NOT_APPLICABLE,
    )
    service = NS(
        _published=lambda item: item.publication == PublicationOutcome.NOT_APPLICABLE
    )
    process = NS(
        command=command,
        effective=result != "diagnostic-passed",
        observed=NS(
            phase="finished", outcome="failed" if result == "failed" else "passed"
        ),
    )
    assert record_recovery_effect(service, object(), process) is None


def test_recovery_spend_identity_excludes_adjacent_capture_and_preserves_holder_scope():
    from dataclasses import replace
    from types import SimpleNamespace as NS

    from aitm_core.verification.recovery import RecoveryVerificationSubject, _request_id

    class Plan:
        def model_dump(self, *, mode):
            return {"digest": "7" * 64, "generation": 1}

    pin = NS(
        authority_store="store",
        authority_ref="refs/heads/planning",
        work=WORK,
        plan=Plan(),
    )
    subject = RecoveryVerificationSubject(
        1, "authority", "close", "reopen", "holder", 3, "binding", pin
    )
    spend = _request_id(subject, "attempt", "agent", "policy", "workflow")
    assert spend == _request_id(subject, "attempt", "agent", "policy", "workflow")
    assert spend != _request_id(
        replace(subject, generation=4), "attempt", "agent", "policy", "workflow"
    )
    assert spend != _request_id(subject, "attempt", "different", "policy", "workflow")
    assert (
        request().model_copy(update={"request_id": spend}).execution_id
        == request(
            recovery_authority_id="authority",
        )
        .model_copy(
            update={
                "request_id": spend,
                "candidate": ExecutionCandidate(source=WORK, capture_manifest="9" * 64),
            }
        )
        .execution_id
    )


@pytest.mark.parametrize(
    "phase", ["started", "cancel-requested", "uncertain", "finished"]
)
def test_spent_run_does_not_reopen_the_executor_on_retry(phase):
    from types import SimpleNamespace as NS

    from aitm_core.verification.recovery import recovery_launch_spent

    other = NS(
        execution_id="another",
        generation=3,
        recovery_authority_id="different",
        phase=phase,
    )
    current = request(recovery_authority_id="authority")
    before = NS(
        execution_id=current.execution_id,
        generation=3,
        recovery_authority_id="authority",
        phase="admitted",
    )
    latest = NS(
        execution_id=current.execution_id,
        generation=3,
        recovery_authority_id="authority",
        phase=phase,
    )
    assert not recovery_launch_spent(
        current, NS(executions={"other": (other,), current.execution_id: (before,)})
    )
    assert recovery_launch_spent(
        current, NS(executions={current.execution_id: (before, latest)})
    )

"""Compare ordinary completion evidence against the configured Review admission."""

from typing import TYPE_CHECKING, Literal

from aitm_core.machine.guards import GuardDecision
from aitm_core.machine.obligations import HOSTED_DELIVERY
from aitm_core.models.attempts import ExecutionCandidate
from aitm_core.models.events import validate_envelope
from aitm_core.models.evidence import GuardEvaluated
from aitm_core.models.source_review import CodeReviewSource

if TYPE_CHECKING:
    from aitm_core.evidence import CloseEvidence
    from aitm_core.signoff import RetroInput


def prior_review_entry(view, before_sequence: int | None = None):
    evaluated = view.evidence.facts.get("core.guard.evaluated", ())
    for raw in reversed(view.raw.splitlines()):
        event = validate_envelope(raw)
        if before_sequence is not None and event.sequence >= before_sequence:
            continue
        if event.type != "core.state.changed":
            continue
        if event.data.get("from", {}).get("state_id") == HOSTED_DELIVERY.review:
            return None
        entered = event.data.get("to", {})
        if entered.get("state_id") != HOSTED_DELIVERY.review:
            continue
        if entered.get("revision") != view.policy.workflow.digest:
            return None
        if event.policy_digest != view.policy.source.digest:
            return None
        return next(
            (
                guard
                for guard in reversed(evaluated)
                if isinstance(guard.payload, GuardEvaluated)
                and guard.envelope.operation_id == event.operation_id
                and guard.payload.guard == HOSTED_DELIVERY.candidate_guard
                and guard.payload.ok
                and guard.payload.policy_digest == view.policy.source.digest
                and guard.envelope.sequence < event.sequence
            ),
            None,
        )
    return None


def candidate_admission_matches(
    guard: GuardEvaluated,
    source: CodeReviewSource,
    *,
    attempt: str,
    generation: int,
    candidate: ExecutionCandidate,
) -> bool:
    """Check the admitted inputs without consulting mutable provider state."""
    if (source.head, source.tree) != (candidate.source.commit, candidate.source.tree):
        return False
    if (
        guard.source_commits is not None
        and guard.source_commits.candidate != candidate.source
    ):
        return False
    admission = guard.candidate_admission
    if admission is None:
        # Pre-C79 histories have no managed-capture/hosted witness to compare.
        return True
    return (admission.attempt, admission.generation, admission.candidate) == (
        attempt,
        generation,
        candidate,
    ) and (admission.repository, admission.target, admission.base) == (
        source.repository,
        source.scope,
        source.base,
    )


def evaluate_completion_exit(
    identifier: str,
    basis: "CloseEvidence",
    disposition: Literal["delivered", "unverified"],
    proposed_close: "RetroInput | None",
) -> GuardDecision | None:
    """Evaluate the ordinary closeout slots from the proposed atomic sign-off."""
    if identifier not in (
        HOSTED_DELIVERY.closeout_guard,
        HOSTED_DELIVERY.terminal_guard,
        HOSTED_DELIVERY.delivered_guard,
    ):
        return None
    if proposed_close is None:
        return GuardDecision("unavailable", "authored-retrospective-required")
    if disposition == "delivered":
        if basis.proof is None:
            reason = (
                basis.requirement.value
                if basis.requirement
                else "verified-delivery-required"
            )
            return GuardDecision("unavailable", reason)
        return GuardDecision("pass", "ordinary-completion-current", reads=basis.reads)
    if identifier == HOSTED_DELIVERY.delivered_guard:
        return GuardDecision("blocked", "verified-delivery-required")
    if not proposed_close.advisory_unverified or basis.proof is not None:
        return GuardDecision("blocked", "terminal-disposition-mismatch")
    return GuardDecision("pass", "explicit-unverified-completion")

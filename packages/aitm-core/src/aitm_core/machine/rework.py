"""Qualify same-attempt rework and construct its atomic evidence changes."""

from __future__ import annotations

from datetime import datetime
from hashlib import sha256
from typing import TYPE_CHECKING

from pydantic import BaseModel

from aitm_core.events import StoryState
from aitm_core.machine.guards import GuardDecision
from aitm_core.models.attempts import AttemptRecord, ClockChanged
from aitm_core.models.events import validate_envelope
from aitm_core.models.evidence import ReviewInvalidated, ReviewRecorded
from aitm_core.models.operations import ReadExpectation
from aitm_core.reducers.evidence import EvidenceState
from aitm_core.reviews.source import capsule_path, read_capsule
from aitm_core.rules.trips import current_attempt, expansion_child

if TYPE_CHECKING:
    from aitm_core.machine.transitions import TransitionRequest
    from aitm_core.store.backend import OperationResult, Snapshot

type ReworkEvent = tuple[str, str, BaseModel]


def last_review_exit(raw: bytes, review_state: str) -> int:
    for line in reversed(raw.splitlines()):
        event = validate_envelope(line)
        if (
            event.type == "core.state.changed"
            and event.data.get("from", {}).get("state_id") == review_state
        ):
            return event.sequence
    return 0


def unresolved_rework_custody(state: StoryState, active: AttemptRecord) -> str | None:
    attempt = active.started.attempt
    if expansion_child(state, attempt) is not None:
        return "rework-expansion-unresolved"
    evidence = state.domains.get("evidence")
    if isinstance(evidence, EvidenceState) and any(
        row.payload.attempt == attempt
        for kind in ("core.delivery.admitted", "core.delivery.verified")
        for row in evidence.facts.get(kind, ())
    ):
        return "rework-delivery-must-reconcile"
    if any(
        history[-1].phase in {"admitted", "started", "cancel-requested", "uncertain"}
        for history in active.executions.values()
    ):
        return "rework-execution-must-reconcile"
    return None


def evaluate_rework(
    request: TransitionRequest,
    state: StoryState,
    *,
    last_exit: int = 0,
    snapshot: Snapshot | None = None,
) -> tuple[GuardDecision, tuple[ReworkEvent, ...]]:
    """Decide against the same pinned attempt, evidence and binding as the edge."""

    def blocked(code: str):
        return GuardDecision("blocked", code), ()

    active = current_attempt(state)
    evidence = state.domains.get("evidence")
    if active is None or not isinstance(evidence, EvidenceState):
        return GuardDecision("unavailable", "rework-attempt-unavailable"), ()
    if active.closed or active.clock_mode not in {"active", "review-stopped"}:
        return blocked("rework-attempt-unavailable")
    spike = getattr(state.domains.get("lifecycle"), "kind", None) == "spike"
    if spike:
        from aitm_core.machine.transitions import current_deliverable_binding

        if not current_deliverable_binding(request, state):
            return blocked("rework-binding-unavailable")
    elif (
        request.source is None
        or request.binding_ref is None
        or not request.binding_ref.startswith("refs/heads/")
    ):
        return blocked("rework-binding-unavailable")
    attempt = active.started.attempt
    if (
        state.story_id != request.story
        or active.binding is None
        or (request.binding_attempt, request.owner.generation, request.owner.binding)
        != (attempt, active.generation, active.binding)
    ):
        return blocked("rework-binding-stale")
    if (custody := unresolved_rework_custody(state, active)) is not None:
        return blocked(custody)

    reason = (request.reason or "").strip()
    reads = ()
    if spike:
        if not reason:
            return blocked("rework-signal-required")
        held = [
            approval
            for approval in evidence.effective_reviews.values()
            if approval.attempt == attempt
        ]
        if any(
            approval.deliverable is None
            or approval.generation != active.generation
            or approval.deliverable.binding != active.binding
            or approval.source != active.source
            or approval.deliverable.research_snapshot != active.source
            or approval.policy_digest != request.policy_digest
            for approval in held
        ):
            return blocked("deliverable-review-rework-unavailable")
        if held and (
            evidence.deliverable_review_entry is None
            or held[0].deliverable_guard_event_id
            != evidence.deliverable_review_entry.envelope.id
            or held[0].deliverable
            != evidence.deliverable_review_entry.payload.deliverable
        ):
            return blocked("deliverable-review-rework-unavailable")
        if held:
            approval = held[0]
            recorded = evidence.reviews.get(approval.review_id)
            if snapshot is None or recorded is None or recorded.capsule_digest is None:
                return GuardDecision(
                    "unavailable", "deliverable-review-proof-unavailable"
                ), ()
            path = capsule_path(request.story, approval.review_id)
            reference = approval.deliverable.validation_receipt
            blobs = request.backend.read(snapshot, (path, reference.path))
            try:
                read_capsule(blobs[path], recorded, story=request.story)
            except ValueError:
                return GuardDecision(
                    "unavailable", "deliverable-review-proof-unavailable"
                ), ()
            validation = blobs[reference.path]
            if validation is None or sha256(validation).hexdigest() != reference.digest:
                return GuardDecision(
                    "unavailable", "deliverable-validation-proof-unavailable"
                ), ()
            reads = (
                ReadExpectation(path=path, digest=recorded.capsule_digest),
                ReadExpectation(path=reference.path, digest=reference.digest),
            )
    if not reason:
        latest = max(
            (
                row
                for kind in ("core.review.recorded", "core.review.invalidated")
                for row in evidence.facts.get(kind, ())
                if row.envelope.sequence > last_exit
                and row.envelope.policy_digest == request.policy_digest
                and row.payload.attempt == attempt
                and row.payload.generation == active.generation
            ),
            key=lambda row: row.envelope.sequence,
            default=None,
        )
        if latest is not None:
            signal = latest.payload
            if (
                isinstance(signal, ReviewInvalidated)
                and signal.resumes_execution
                and active.clock_mode == "active"
            ):
                reason = f"Retained source invalidation for {signal.review_id}."
            elif (
                isinstance(signal, ReviewRecorded)
                and signal.verdict == "changes"
                and signal.source == request.source
            ):
                reason = f"Changes requested in {signal.review_id}."
        if not reason:
            return blocked("rework-signal-required")

    approvals = tuple(
        row
        for row in evidence.effective_reviews.values()
        if row.attempt == attempt and row.generation == active.generation
    )
    if len(approvals) != int(active.clock_mode == "review-stopped"):
        return blocked("rework-review-clock-conflict")
    guard = GuardDecision("pass", "same-attempt-rework-authorized", reason, reads=reads)
    if not approvals:
        return guard, ()
    approval = approvals[0]
    invalidation_id = f"{request.operation_id}:invalidate-review"
    return guard, (
        (
            "core.review.invalidated",
            invalidation_id,
            ReviewInvalidated(**approval.model_dump(), resumes_execution=True),
        ),
        (
            "core.attempt.clock.changed",
            f"{request.operation_id}:resume-clock",
            ClockChanged(
                attempt=attempt,
                generation=active.generation,
                cause_event_id=invalidation_id,
                **{"from": "review-stopped", "to": "active"},
                observed_at=datetime.fromisoformat(request.at),
                used_millis=active.used_millis,
            ),
        ),
    )


def resume_implementation_for_rework(request: TransitionRequest) -> OperationResult:
    """Run the installed rework edge with the transition's preflight and CAS."""

    from aitm_core.machine.transitions import transition

    if request.direction != "rework":
        raise ValueError("Implementation rework requires the configured rework edge.")
    return transition(request)

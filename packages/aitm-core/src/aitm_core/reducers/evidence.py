"""Fold retained evidence without running guards, actions or verification."""

from collections.abc import Iterable
from dataclasses import dataclass, field, replace
from datetime import datetime
from json import dumps

from pydantic import BaseModel, TypeAdapter, ValidationError

from aitm_core.events import StoryState
from aitm_core.models.attempts import (
    AttemptReconciled,
    AttemptRecord,
    AttemptStarted,
    AttemptState,
    BindingPurpose,
    DeliverableRebound,
    ImplementationRebound,
    RecoveryBinding,
)
from aitm_core.models.binding import Binding, StoryRef
from aitm_core.models.events import EventEnvelope, validate_envelope
from aitm_core.models.evidence import (
    ActionCompleted,
    ActionFailed,
    ActionScope,
    ActivityRecorded,
    DeliverableCheckEffective,
    DeliverableValidated,
    DeliveryAdmitted,
    DeliveryVerified,
    DocumentReviewCompleted,
    DocumentReviewFact,
    DocumentReviewOpened,
    DocumentReviewTurn,
    DraftObserved,
    EvidenceSessionStarted,
    ExpansionCustody,
    ExpansionRecorded,
    ExpansionReservationResolved,
    ExpansionReserved,
    ExpansionResolved,
    GuardEvaluated,
    IdeaCreated,
    LocalVerificationEffective,
    OutcomeRecorded,
    PivotRecorded,
    RecoveryVerificationEffective,
    ReviewActivated,
    ReviewInvalidated,
    ReviewReconstructed,
    ReviewRecorded,
    SessionEnded,
    SessionStarted,
    TestReceipt,
    TripDecided,
    TripRecorded,
    UsageRecorded,
)
from aitm_core.models.lifecycle import JitEvidence, WorkflowObservation
from aitm_core.models.operations import (
    Operation,
    OperationCategory,
    story_event_path,
    story_scope,
)
from aitm_core.reducers.attempts import fold_attempt, validate_boundary_batch
from aitm_core.reviews.topology import Participant

_SCHEMAS = {
    "core.idea.created": IdeaCreated,
    "core.draft.created": DraftObserved,
    "core.draft.discarded": DraftObserved,
    "core.guard.evaluated": GuardEvaluated,
    "core.action.pending": ActionScope,
    "core.action.completed": ActionCompleted,
    "core.action.failed": ActionFailed,
    "core.session.started": SessionStarted | EvidenceSessionStarted,
    "core.session.ended": SessionEnded,
    "core.expansion.reserved": ExpansionReserved,
    "core.expansion.reservation-resolved": ExpansionReservationResolved,
    "core.expansion.recorded": ExpansionRecorded,
    "core.expansion.custody-recorded": ExpansionCustody,
    "core.expansion.resolved": ExpansionResolved,
    "core.trip.recorded": TripRecorded,
    "core.trip.decided": TripDecided,
    "core.pivot.recorded": PivotRecorded,
    "core.test.receipt": TestReceipt,
    "core.review.recorded": ReviewRecorded,
    "core.review.reconstructed": ReviewReconstructed,
    "core.review.activated": ReviewActivated,
    "core.review.invalidated": ReviewInvalidated,
    "core.doc-review.opened": DocumentReviewOpened,
    "core.doc-review.submitted": DocumentReviewTurn,
    "core.doc-review.completed": DocumentReviewCompleted,
    "core.verification.local-effective": LocalVerificationEffective,
    "core.verification.recovery-effective": RecoveryVerificationEffective,
    "core.deliverable.check-effective": DeliverableCheckEffective,
    "core.deliverable.validated": DeliverableValidated,
    "core.delivery.admitted": DeliveryAdmitted,
    "core.delivery.verified": DeliveryVerified,
    "core.outcome.recorded": OutcomeRecorded,
    "core.usage.recorded": UsageRecorded,
    "core.activity.recorded": ActivityRecorded,
}
_ADAPTERS = {kind: TypeAdapter(model) for kind, model in _SCHEMAS.items()}


class EvidenceIntegrityError(ValueError):
    """Evidence is malformed or contradicts a retained fact."""


@dataclass(frozen=True, slots=True)
class ObservedFact:
    envelope: EventEnvelope
    payload: BaseModel


@dataclass(frozen=True, slots=True)
class ActionRecord:
    pending: ActionScope
    results: dict[str, ActionCompleted | ActionFailed] = field(default_factory=dict)

    @property
    def result(self) -> ActionCompleted | ActionFailed | None:
        return next(reversed(self.results.values()), None)


@dataclass(frozen=True, slots=True)
class DocumentReview:
    level: str
    path: str
    opening: DocumentReviewOpened | None = None
    turns: dict[tuple[int, str], DocumentReviewTurn] = field(default_factory=dict)
    completion: DocumentReviewCompleted | None = None

    @property
    def started_at(self) -> str | None:
        if self.opening is not None:
            return self.opening.opened_at
        if self.completion is not None and self.completion.start_basis != "unknown":
            return self.completion.started_at
        return None


@dataclass(frozen=True, slots=True)
class EvidenceState:
    story_id: int
    facts: dict[str, tuple[ObservedFact, ...]] = field(default_factory=dict)
    actions: dict[tuple[str, str, str, int], ActionRecord] = field(default_factory=dict)
    reviews: dict[str, ReviewRecorded] = field(default_factory=dict)
    effective_reviews: dict[str, ReviewActivated] = field(default_factory=dict)
    deliverable_review_entry: ObservedFact | None = None
    deliverable_registration_events: dict[str, tuple[str, ...]] = field(
        default_factory=dict
    )
    document_reviews: dict[str, DocumentReview] = field(default_factory=dict)
    usage: dict[tuple[str, str], UsageRecorded] = field(default_factory=dict)


def evidence_schemas():
    return _SCHEMAS.copy()


def _decode(event: EventEnvelope) -> BaseModel:
    adapter = _ADAPTERS.get(event.type)
    if adapter is None:
        raise EvidenceIntegrityError(f"event is not owned by evidence: {event.type}")
    try:
        return adapter.validate_json(dumps(event.data, allow_nan=False))
    except (ValidationError, ValueError) as error:
        raise EvidenceIntegrityError(
            f"invalid evidence payload for {event.type}"
        ) from error


def _attempt_binding(event: EventEnvelope) -> EventEnvelope:
    # The C55 observation carries only the binding authority fields. The owning
    # evidence record retains the original envelope and the full session payload.
    return event.model_copy(
        update={
            "data": {
                name: event.data[name]
                for name in RecoveryBinding.model_fields
                if name in event.data
            }
        }
    )


def _boundary_event(event: EventEnvelope) -> EventEnvelope:
    if (
        event.type == "core.session.started"
        and event.data.get("purpose") == BindingPurpose.EVIDENCE
    ):
        _decode(event)
        return _attempt_binding(event)
    return event


def validate_core_batch(batch: Iterable[EventEnvelope]) -> None:
    rows = tuple(batch)
    validate_boundary_batch(_boundary_event(event) for event in rows)
    if len(rows) != 1 and any(
        row.type == "core.session.started"
        and isinstance(row.data.get("implementation"), dict)
        and row.data["implementation"].get("provisional") is not None
        or row.type == "core.attempt.reconciled"
        and row.data.get("adoption") is not None
        for row in rows
    ):
        raise EvidenceIntegrityError(
            "First implementation authority requires standalone facts."
        )
    recovery = tuple(row for row in rows if row.type == "core.review.reconstructed")
    if recovery and rows != recovery[:1]:
        raise EvidenceIntegrityError(
            "Recovery reconstruction requires one standalone fact."
        )
    fresh_recovery = tuple(
        row
        for row in rows
        if row.type == "core.review.activated"
        and row.data.get("recovery_admission") is not None
    )
    if fresh_recovery and (
        len(fresh_recovery) != 1
        or tuple(row.type for row in rows)
        != ("core.review.activated", "core.attempt.clock.changed")
    ):
        raise EvidenceIntegrityError(
            "Recovery activation requires one causal clock stop."
        )
    typed_review = tuple(
        event
        for event in rows
        if event.type in {"core.review.activated", "core.review.invalidated"}
        and event.data.get("deliverable") is not None
    )
    if typed_review:
        event = typed_review[0]
        standalone = tuple(row.type for row in rows) == (
            event.type,
            "core.attempt.clock.changed",
        )
        rework = (
            event.type == "core.review.invalidated"
            and rows[0] == event
            and len(rows) >= 4
            and rows[1].type == "core.attempt.clock.changed"
            and all(row.type == "core.guard.evaluated" for row in rows[2:-1])
            and rows[-1].type == "core.state.changed"
            and rows[-1].data.get("edge", {}).get("kind") == "rework"
            and rows[-1].data.get("attempt") == event.data.get("attempt")
        )
        if len(typed_review) != 1 or not (standalone or rework):
            raise EvidenceIntegrityError(
                "The deliverable review lacks one exact clock boundary."
            )
    rebound_types = {
        "core.attempt.implementation-rebound": ImplementationRebound,
        "core.attempt.deliverable-rebound": DeliverableRebound,
    }
    matches = tuple(event.type for event in rows if event.type in rebound_types)
    if not matches:
        return
    kind = matches[0]
    purpose = (
        BindingPurpose.DELIVERABLE
        if rebound_types[kind] is DeliverableRebound
        else BindingPurpose.IMPLEMENTATION
    )
    if tuple(event.type for event in rows) != (
        "core.session.ended",
        "core.session.started",
        kind,
    ):
        raise EvidenceIntegrityError(
            f"{purpose.title()} recovery requires one atomic session handoff."
        )
    ended = _decode(rows[0])
    started = _decode(rows[1])
    change = rebound_types[kind].model_validate_json(dumps(rows[2].data))
    detail = _holder_detail(started, purpose)
    if (
        len({(event.story, event.operation_id) for event in rows}) != 1
        or (rows[0].sequence, rows[1].sequence)
        != (rows[2].sequence - 2, rows[2].sequence - 1)
        or not isinstance(ended, SessionEnded)
        or not isinstance(started, SessionStarted)
        or detail is None
        or ended.reason != f"{purpose}-recovery"
        or (ended.attempt, ended.generation, ended.binding)
        != (change.attempt, change.prior_generation, change.prior_binding)
        or (started.attempt, started.generation, started.binding)
        != (change.attempt, change.generation, change.binding)
        or detail.source != change.source
        or started.branch != getattr(change, "branch", None)
        or change.recovery_id != rows[2].operation_id
        or change.observed_at != datetime.fromisoformat(rows[2].ts)
    ):
        raise EvidenceIntegrityError(f"{purpose.title()} recovery facts disagree.")


def _holder_detail(payload, purpose):
    if isinstance(payload, SessionStarted) and payload.purpose == purpose:
        return (
            payload.deliverable
            if purpose == BindingPurpose.DELIVERABLE
            else payload.implementation
        )
    return None


def _holders(
    state: StoryState, attempt: str, purpose: BindingPurpose
) -> tuple[ObservedFact, ...]:
    domain = state.domains.get("evidence")
    if not isinstance(domain, EvidenceState):
        return ()
    return tuple(
        row
        for row in domain.facts.get("core.session.started", ())
        if isinstance(row.payload, SessionStarted)
        and row.payload.purpose == purpose
        and row.payload.attempt == attempt
    )


def initial_implementation_event(
    state: StoryState, started: AttemptStarted
) -> str | None:
    rows = _holders(state, started.attempt, BindingPurpose.IMPLEMENTATION)
    if not rows or all(row.payload.implementation is None for row in rows):
        # Existing attempts remain replayable without review authority.
        return None
    row, *extra = rows
    payload = row.payload
    if (
        extra
        or payload.implementation is None
        or (payload.generation, payload.binding, payload.implementation.source)
        != (started.generation, started.binding, started.source)
    ):
        raise EvidenceIntegrityError(
            "The attempt disagrees with its initial implementation binding."
        )
    return row.envelope.id


def provisional_implementation_rows(
    state: StoryState, attempt: str
) -> tuple[ObservedFact, ...]:
    return tuple(
        row
        for row in _holders(state, attempt, BindingPurpose.IMPLEMENTATION)
        if row.payload.implementation is not None
        and row.payload.implementation.provisional is not None
    )


def _check_provisional_reservation(state, attempt, holder, event):
    detail = holder.implementation
    pin = detail.provisional
    life = state.domains.get("lifecycle")
    plan = life.accepted_documents.get("plan") if life is not None else None
    if (
        life is None
        or life.kind not in {"story", "defect"}
        or life.graduation.source_kind != "draft"
        or attempt is None
        or attempt.closed
        or attempt.clock_mode != "active"
        or attempt.binding is not None
        or attempt.reconciliation is not None
        or attempt.initial_implementation_event is not None
        or attempt.recovery is not None
        or not attempt.started.provisional
        or any(
            (
                attempt.started.binding,
                attempt.started.source,
                attempt.started.plan_generation,
            )
        )
        or len(attempt.clocks) != 1
        or (
            attempt.started.attempt,
            attempt.generation,
            attempt.clocks[0].cause_event_id,
        )
        != (holder.attempt, pin.attempt_generation, pin.start_event)
        or (
            event.actor.kind,
            event.actor.harness,
            event.actor.session,
            event.policy_digest,
        )
        != ("tool", "aitm-cli", holder.session, pin.policy)
        or plan is None
        or (
            plan.path,
            plan.plan_generation,
            plan.canonical_digest,
            plan.raw_digest,
            plan.policy_digest,
        )
        != (
            pin.plan_path,
            pin.plan_generation,
            pin.plan_digest,
            pin.plan_raw_digest,
            pin.policy,
        )
    ):
        raise EvidenceIntegrityError(
            "Provisional implementation reservation has no matching open start and Plan."
        )


def check_implementation_adoption(state, attempt, fact: AttemptReconciled, event):
    adoption = fact.adoption
    assert adoption is not None
    rows = _holders(state, fact.attempt, BindingPurpose.IMPLEMENTATION)
    if len(rows) != 1 or not provisional_implementation_rows(state, fact.attempt):
        raise EvidenceIntegrityError(
            "Implementation adoption requires one first reservation."
        )
    (row,) = rows
    holder = row.payload
    _check_provisional_reservation(state, attempt, holder, row.envelope)
    domain = state.domains["evidence"]
    if (
        (
            adoption.reservation_event,
            adoption.reservation_operation,
            adoption.generation,
        )
        != (row.envelope.id, row.envelope.operation_id, holder.generation)
        or (fact.binding, fact.source, fact.plan_generation)
        != (
            holder.binding,
            holder.implementation.source,
            holder.implementation.provisional.plan_generation,
        )
        or event.actor != row.envelope.actor
        or event.policy_digest != row.envelope.policy_digest
        or adoption.observed_at != datetime.fromisoformat(event.ts)
        or adoption.observed_at < datetime.fromisoformat(row.envelope.ts)
        or any(
            (end.payload.binding, end.payload.generation)
            == (holder.binding, holder.generation)
            for end in domain.facts.get("core.session.ended", ())
        )
    ):
        raise EvidenceIntegrityError(
            "Implementation adoption disagrees with its retained reservation."
        )


def initial_deliverable_event(state: StoryState, started: AttemptStarted) -> str | None:
    rows = _holders(state, started.attempt, BindingPurpose.DELIVERABLE)
    if not any(row.payload.deliverable is not None for row in rows):
        return None
    row, *extra = rows
    payload = row.payload
    if (
        extra
        or payload.deliverable is None
        or (payload.generation, payload.binding, payload.deliverable.source)
        != (started.generation, started.binding, started.source)
        or any(
            prior.payload.implementation is not None
            for prior in _holders(state, started.attempt, BindingPurpose.IMPLEMENTATION)
        )
    ):
        raise EvidenceIntegrityError(
            "The attempt disagrees with its initial deliverable binding."
        )
    return row.envelope.id


def check_holder_predecessor(
    state: StoryState,
    attempt: AttemptRecord,
    change: ImplementationRebound | DeliverableRebound,
    event: EventEnvelope,
) -> None:
    purpose = (
        BindingPurpose.DELIVERABLE
        if isinstance(change, DeliverableRebound)
        else BindingPurpose.IMPLEMENTATION
    )
    starts = _holders(state, change.attempt, purpose)
    prior = [
        row.payload
        for row in starts
        if row.payload.generation == change.prior_generation
    ]
    replacement = [row for row in starts if row.payload.generation == change.generation]
    domain = state.domains.get("evidence")
    ended = (
        [
            row
            for row in domain.facts.get("core.session.ended", ())
            if row.envelope.operation_id == change.recovery_id
        ]
        if isinstance(domain, EvidenceState)
        else []
    )
    if len(prior) != 1 or len(replacement) != 1 or len(ended) != 1:
        raise EvidenceIntegrityError(
            f"{purpose.title()} recovery requires one retained session handoff."
        )
    previous = prior[0]
    successor = replacement[0]
    retired = ended[0]
    validate_core_batch((retired.envelope, successor.envelope, event))
    prior_detail = _holder_detail(previous, purpose)
    new_detail = _holder_detail(successor.payload, purpose)
    if (
        previous.session != retired.payload.session
        or prior_detail is None
        or new_detail is None
        or previous.branch != getattr(change, "branch", None)
        or prior_detail.authority_store != new_detail.authority_store
        or getattr(prior_detail, "authority_ref", None)
        != getattr(new_detail, "authority_ref", None)
        or prior_detail.source != change.source
        or attempt.binding != previous.binding
    ):
        raise EvidenceIntegrityError(
            f"{purpose.title()} recovery has no retained predecessor session."
        )


def implementation_participants(
    state: StoryState, attempt: AttemptRecord, generation: int, *, authority_store: str
) -> tuple[Participant, ...] | None:
    """Return every comparable implementing holder through one reviewed generation."""
    if attempt.initial_implementation_event is None or generation > attempt.generation:
        return None
    adopted = attempt.reconciliation
    initial = (
        (adopted.adoption.generation, adopted.binding)
        if adopted is not None and adopted.adoption is not None
        else (attempt.started.generation, attempt.started.binding)
    )
    expected = [initial]
    expected.extend(
        (change.generation, change.binding)
        for change in attempt.implementation_rebounds
        if change.generation <= generation
    )
    if expected[-1][0] != generation:
        return None
    rows = tuple(
        row
        for row in _holders(
            state, attempt.started.attempt, BindingPurpose.IMPLEMENTATION
        )
        if row.payload.generation <= generation
    )
    if [
        (row.payload.generation, row.payload.binding) for row in rows
    ] != expected or rows[0].envelope.id != attempt.initial_implementation_event:
        return None
    participants = []
    for row in rows:
        detail = row.payload.implementation
        if (
            detail is None
            or detail.authority_store != authority_store
            or detail.source != attempt.source
            or detail.participant is None
            or not all(
                value.strip()
                for value in (
                    detail.participant.namespace,
                    detail.participant.session,
                    detail.participant.provider,
                )
            )
        ):
            return None
        participants.append(detail.participant)
    return tuple(dict.fromkeys(participants))


def deliverable_holder_lineage(
    state: StoryState,
    attempt: AttemptRecord,
    generation: int,
    *,
    authority_store: str,
    authority_ref: str,
) -> tuple[ObservedFact, ...] | None:
    """Return the exact ordered holder observations through the reviewed generation."""
    attempts = state.domains.get("attempts")
    if (
        not isinstance(attempts, AttemptState)
        or attempts.attempts.get(attempt.started.attempt) != attempt
        or attempt.initial_deliverable_event is None
        or generation > attempt.generation
    ):
        return None
    identity = attempt.started.attempt
    if any(
        row.payload.implementation is not None
        for row in _holders(state, identity, BindingPurpose.IMPLEMENTATION)
    ):
        return None
    expected = [(attempt.started.generation, attempt.started.binding)]
    expected.extend(
        (change.generation, change.binding)
        for change in attempt.deliverable_rebounds
        if change.generation <= generation
    )
    rows = tuple(
        row
        for row in _holders(state, identity, BindingPurpose.DELIVERABLE)
        if row.payload.generation <= generation
    )
    if (
        expected[-1][0] != generation
        or [(row.payload.generation, row.payload.binding) for row in rows] != expected
        or rows[0].envelope.id != attempt.initial_deliverable_event
    ):
        return None
    for row in rows:
        detail = row.payload.deliverable
        if detail is None or (
            detail.authority_store,
            detail.authority_ref,
            detail.source,
        ) != (authority_store, authority_ref, attempt.source):
            return None
    return rows


def deliverable_participants(
    state: StoryState,
    attempt: AttemptRecord,
    generation: int,
    *,
    authority_store: str,
    authority_ref: str,
) -> tuple[Participant, ...] | None:
    """Return comparable, deduplicated branchless authors."""
    rows = deliverable_holder_lineage(
        state,
        attempt,
        generation,
        authority_store=authority_store,
        authority_ref=authority_ref,
    )
    if rows is None:
        return None
    return tuple(dict.fromkeys(row.payload.deliverable.participant for row in rows))


def qualify_deliverable_holder(
    state: StoryState, lease: Binding, *, authority_store: str, authority_ref: str
) -> bool:
    """Match the local receipt to the current retained reservation or attempt."""
    if (
        not lease.active
        or not isinstance(lease.scope, StoryRef)
        or lease.scope.story != state.story_id
        or getattr(state.domains.get("lifecycle"), "kind", None) != "spike"
        or lease.purpose != BindingPurpose.DELIVERABLE
        or not lease.attempt
        or lease.branch is not None
        or lease.source is None
        or (lease.anchor.store_uuid, lease.anchor.planning_ref)
        != (authority_store, authority_ref)
    ):
        return False
    rows = _holders(state, lease.attempt, BindingPurpose.DELIVERABLE)
    current = [
        row
        for row in rows
        if (row.payload.generation, row.payload.binding, row.payload.session)
        == (lease.generation, lease.identity, lease.session)
    ]
    if len(current) != 1:
        return False
    holder = current[0].payload
    if (holder.worktree, holder.allowed_paths) != (
        lease.worktree,
        tuple(item.path for item in lease.paths),
    ):
        return False
    detail = holder.deliverable
    if detail is None or (
        detail.authority_store,
        detail.authority_ref,
        detail.source,
    ) != (authority_store, authority_ref, lease.source):
        return False
    attempts = state.domains.get("attempts")
    active = (
        attempts.attempts[attempts.current_attempt]
        if isinstance(attempts, AttemptState) and attempts.current_attempt
        else None
    )
    if active is None or active.closed:
        return (
            len(rows) == 1
            and (
                not isinstance(attempts, AttemptState)
                or lease.attempt not in attempts.attempts
            )
            and not any(
                row.payload.implementation is not None
                for row in _holders(state, lease.attempt, BindingPurpose.IMPLEMENTATION)
            )
        )
    return (
        active.started.attempt,
        active.generation,
        active.binding,
        active.source,
    ) == (
        lease.attempt,
        lease.generation,
        lease.identity,
        lease.source,
    ) and deliverable_participants(
        state,
        active,
        lease.generation,
        authority_store=authority_store,
        authority_ref=authority_ref,
    ) is not None


def fresh_deliverable_owner(
    state: StoryState, closed: AttemptRecord, operation: Operation
) -> bool:
    """Distinguish a new retained reservation from a closed generation's owner."""
    owner = operation.owner
    intent = operation.intent.kind
    if (
        state.story_id is None
        or closed.initial_deliverable_event is None
        or owner.actor.kind != "tool"
        or owner.actor.harness != "aitm-cli"
        or intent not in {"jit.record", "state.transition", "workspace-sync"}
        or owner.generation is None
        or owner.generation <= closed.generation
        or owner.binding != closed.binding
    ):
        return False
    attempts = state.domains.get("attempts")
    evidence = state.domains.get("evidence")
    if not isinstance(attempts, AttemptState) or not isinstance(
        evidence, EvidenceState
    ):
        return False
    sessions = evidence.facts.get("core.session.started", ())
    prior = next(
        (
            row.payload.deliverable
            for row in sessions
            if row.envelope.id == closed.initial_deliverable_event
            and isinstance(row.payload, SessionStarted)
        ),
        None,
    )
    if prior is None:
        return False
    holders = [
        holder
        for row in sessions
        if isinstance(holder := row.payload, SessionStarted)
        and holder.deliverable is not None
        and (holder.binding, holder.generation, holder.session)
        == (owner.binding, owner.generation, owner.actor.session)
        and (holder.deliverable.authority_store, holder.deliverable.authority_ref)
        == (prior.authority_store, prior.authority_ref)
        and holder.attempt not in attempts.attempts
        and len(_holders(state, holder.attempt, BindingPurpose.DELIVERABLE)) == 1
    ]
    if (
        len(holders) != 1
        or any(
            isinstance(row.payload, SessionStarted)
            and row.payload.binding == owner.binding
            and row.payload.generation > owner.generation
            for row in sessions
        )
        or any(
            (row.payload.binding, row.payload.generation, row.payload.session)
            == (owner.binding, owner.generation, owner.actor.session)
            for row in evidence.facts.get("core.session.ended", ())
        )
    ):
        return False
    holder = holders[0]
    source = holder.deliverable.source
    change = operation.change
    if intent == "workspace-sync":
        # Sync separately holds the workspace lock and authorizes the exact active receipt.
        return (
            operation.category == OperationCategory.AUTHORED_SYNC
            and operation.intent.payload == b"explicit bound authored selection"
            and not change.events
            and not operation.guards
            and not operation.pending_actions
            and story_event_path(state.story_id)
            in {item.path for item in change.read_set}
            and all(story_scope(item.path) == state.story_id for item in change.writes)
        )
    if change.writes:
        return False
    try:
        events = tuple(
            validate_envelope(raw) for append in change.events for raw in append.records
        )
        if any(
            event.story != state.story_id
            or event.actor != owner.actor
            or event.operation_id != operation.operation_id
            for event in events
        ):
            return False
        if intent == "jit.record":
            jit = JitEvidence.model_validate_json(operation.intent.payload)
            return (
                jit.attempt,
                jit.attempt_generation,
                jit.baseline_kind,
                jit.baseline_snapshot,
            ) == (holder.attempt, holder.generation, "deliverable", source) and (
                not events
                or len(events) == 1
                and events[0].type == "core.jit.recorded"
                and JitEvidence.model_validate_json(dumps(events[0].data)) == jit
            )
        if not events:
            # The installed transition preflight has the current observation and only a story read.
            return (
                not operation.guards
                and not operation.pending_actions
                and tuple(read.path for read in change.read_set)
                == (story_event_path(state.story_id),)
                and WorkflowObservation.model_validate_json(operation.intent.payload)
                == getattr(state.domains.get("lifecycle"), "workflow_state", None)
            )
        starts = tuple(
            AttemptStarted.model_validate_json(dumps(event.data))
            for event in events
            if event.type == "core.attempt.started"
        )
        return len(starts) == 1 and (
            starts[0].attempt,
            starts[0].generation,
            starts[0].binding,
            starts[0].source,
        ) == (holder.attempt, holder.generation, holder.binding, source)
    except ValueError:
        return False


def _apply_action(
    state: EvidenceState, fact: ActionScope, event: EventEnvelope
) -> EvidenceState:
    key = fact.key
    record = state.actions.get(key)
    scope = ActionScope.model_validate(
        fact.model_dump(include=set(ActionScope.model_fields))
    )
    if type(fact) is ActionScope:
        if (
            fact.origin_operation != event.operation_id
            or record is not None
            and record.pending != scope
        ):
            raise EvidenceIntegrityError(
                "pending action conflicts with its operation or retained scope"
            )
        if record is not None:
            return state
        next_record = ActionRecord(pending=scope)
    else:
        if record is None or record.pending != scope:
            raise EvidenceIntegrityError(
                "action result lacks a matching pending action"
            )
        prior = record.results.get(event.operation_id)
        if prior is not None:
            if prior != fact:
                raise EvidenceIntegrityError("operation has conflicting action results")
            return state
        if isinstance(record.result, ActionCompleted):
            if record.result != fact:
                raise EvidenceIntegrityError(
                    "completed action has a conflicting result"
                )
            return state
        next_record = replace(
            record, results={**record.results, event.operation_id: fact}
        )
    return replace(state, actions={**state.actions, key: next_record})


def _review_scope(fact: ReviewRecorded | ReviewActivated) -> tuple:
    generation = fact.generation
    if isinstance(fact, ReviewActivated):
        generation = fact.reviewed_generation or generation
    return fact.attempt, generation, fact.source, fact.deliverable


def _apply_review(
    state: EvidenceState, fact: ReviewRecorded | ReviewActivated
) -> EvidenceState:
    recorded = state.reviews.get(fact.review_id)
    if isinstance(fact, ReviewRecorded):
        if recorded is not None and recorded != fact:
            raise EvidenceIntegrityError("review receipt has conflicting data")
        return replace(state, reviews={**state.reviews, fact.review_id: fact})

    if (
        isinstance(fact, ReviewActivated)
        and fact.reviewed_generation is not None
        and fact.reviewed_generation >= fact.generation
    ):
        raise EvidenceIntegrityError(
            "review recovery must preserve an earlier generation"
        )
    if (
        recorded is None
        or recorded.verdict != "pass"
        or _review_scope(recorded) != _review_scope(fact)
    ):
        raise EvidenceIntegrityError("review change lacks a matching passing receipt")
    effective = state.effective_reviews.copy()
    if isinstance(fact, ReviewInvalidated):
        active = effective.get(fact.review_id)
        if active is None or active.model_dump() != fact.model_dump(
            exclude={"resumes_execution"}
        ):
            raise EvidenceIntegrityError(
                "review invalidation lacks a matching effective review"
            )
        del effective[fact.review_id]
    else:
        if fact.review_id in effective:
            raise EvidenceIntegrityError("review is already effective")
        effective[fact.review_id] = fact
    return replace(state, effective_reviews=effective)


def _apply_document_review(
    state: EvidenceState, fact: DocumentReviewFact, event: EventEnvelope
) -> EvidenceState:
    review = state.document_reviews.get(
        fact.record_id, DocumentReview(fact.level, fact.path)
    )
    if (review.level, review.path) != (fact.level, fact.path):
        raise EvidenceIntegrityError(
            "document review record identifies another document or level"
        )
    if isinstance(fact, DocumentReviewOpened):
        if fact.source_operation != event.operation_id:
            raise EvidenceIntegrityError(
                "document review opening disagrees with its source operation"
            )
        if review.opening is not None and review.opening != fact:
            raise EvidenceIntegrityError("document review has competing openings")
        if review.completion is not None:
            _check_review_completion(fact, review.completion)
        review = replace(review, opening=fact)
    elif isinstance(fact, DocumentReviewTurn):
        _check_review_turn(fact)
        key = (fact.round, fact.role)
        prior = review.turns.get(key)
        if prior is not None and prior != fact:
            raise EvidenceIntegrityError(
                "document review turn has conflicting source data"
            )
        if review.completion is not None and fact.round > review.completion.rounds:
            raise EvidenceIntegrityError(
                "document review turn exceeds the recorded completion"
            )
        review = replace(review, turns={**review.turns, key: fact})
    elif isinstance(fact, DocumentReviewCompleted):
        if review.completion is not None and review.completion != fact:
            raise EvidenceIntegrityError("document review has competing completions")
        if any(round_no > fact.rounds for round_no, _ in review.turns):
            raise EvidenceIntegrityError(
                "document review completion omits retained rounds"
            )
        _check_review_completion(review.opening, fact)
        review = replace(review, completion=fact)
    return replace(
        state, document_reviews={**state.document_reviews, fact.record_id: review}
    )


def _check_review_turn(fact: DocumentReviewTurn) -> None:
    if fact.role == "reviewer" and (fact.input_digest is None or fact.decision is None):
        raise EvidenceIntegrityError("reviewer turn lacks reviewed input or decision")
    if fact.role == "author" and (
        fact.output_digest is None
        or fact.patch_path is None
        or fact.decision is not None
    ):
        raise EvidenceIntegrityError(
            "author turn lacks output and patch or includes a decision"
        )
    if fact.start_basis != "unknown" and (
        fact.started_at is None or fact.start_ref is None
    ):
        raise EvidenceIntegrityError(
            "document review turn lacks evidence for its start"
        )
    if fact.started_at is not None and datetime.fromisoformat(
        fact.started_at
    ) > datetime.fromisoformat(fact.submitted_at):
        raise EvidenceIntegrityError("document review turn has an inverted interval")


def _check_review_completion(
    opening: DocumentReviewOpened | None, completion: DocumentReviewCompleted
) -> None:
    if opening is not None:
        if completion.base_digest != opening.content_digest:
            raise EvidenceIntegrityError(
                "document review completion does not match its opening input"
            )
        if (
            completion.started_at is not None
            and completion.started_at != opening.opened_at
        ):
            raise EvidenceIntegrityError(
                "document review completion disagrees with its opening time"
            )
    began = opening.opened_at if opening is not None else completion.started_at
    if began is not None and datetime.fromisoformat(began) > datetime.fromisoformat(
        completion.ended_at
    ):
        raise EvidenceIntegrityError(
            "document review completion has an inverted interval"
        )


def _structured_observation(
    state: EvidenceState, fact: BaseModel, event: EventEnvelope
) -> EvidenceState:
    if isinstance(fact, ActionScope):
        return _apply_action(state, fact, event)
    if isinstance(fact, (ReviewRecorded, ReviewActivated)):
        return _apply_review(state, fact)
    if isinstance(fact, DocumentReviewFact):
        return _apply_document_review(state, fact, event)
    if isinstance(fact, UsageRecorded):
        key = (fact.producer, fact.receipt_id)
        prior = state.usage.get(key)
        if prior is not None and prior != fact:
            raise EvidenceIntegrityError("usage receipt has conflicting data")
        return replace(state, usage={**state.usage, key: fact})
    if isinstance(fact, GuardEvaluated) and (
        fact.operation != event.operation_id
        or event.policy_digest not in (None, fact.policy_digest)
        or event.read_set_digest not in (None, fact.read_set_digest)
    ):
        raise EvidenceIntegrityError(
            "guard provenance disagrees with the event envelope"
        )
    return state


def _check_expansion_custody(
    state: StoryState, evidence: EvidenceState, fact: ExpansionCustody
) -> None:
    from aitm_core.models.attempts import AttemptState

    attempts = state.domains.get("attempts")
    active = (
        attempts.attempts.get(fact.attempt)
        if isinstance(attempts, AttemptState)
        else None
    )
    if (
        active is None
        or active.generation != fact.generation
        or active.clock_mode != "terminal-closed"
        or not active.closed
    ):
        raise EvidenceIntegrityError(
            "Expansion custody requires the exact stopped attempt."
        )
    held = [
        row.payload
        for row in evidence.facts.get("core.expansion.reserved", ())
        if row.payload.reservation == fact.reservation
    ]
    if len(held) != 1 or (held[0].attempt, held[0].generation) != (
        fact.attempt,
        fact.generation,
    ):
        raise EvidenceIntegrityError("Expansion custody lacks the exact reservation.")
    previous = [
        row.payload
        for row in evidence.facts.get("core.expansion.custody-recorded", ())
        if row.payload.reservation == fact.reservation
    ]
    if previous and (
        len(previous) != 1
        or previous[0].disposition != "sender-fenced"
        or fact.disposition == "sender-fenced"
        or previous[0].claim != fact.claim
        or previous[0].semantic_key != fact.semantic_key
    ):
        raise EvidenceIntegrityError(
            "Expansion custody conflicts with a retained fact."
        )
    if (
        fact.authority == "provider-claim"
        and fact.disposition == "no-child"
        and (not previous or previous[0].fence != fact.fence)
    ):
        raise EvidenceIntegrityError(
            "Provider absence requires its previously published fence."
        )


def _check_recovery_review(state, evidence, fact, event):
    restored = isinstance(fact, ReviewReconstructed)
    custody = fact.custody if restored else fact.recovery_admission
    attempts = state.domains.get("attempts")
    active = (
        attempts.attempts.get(fact.attempt)
        if isinstance(attempts, AttemptState)
        else None
    )
    if (
        active is None
        or attempts.current_attempt != fact.attempt
        or active.closed
        or active.generation != fact.generation
        or active.binding != custody.binding
        or not active.recovery_bound
        or active.recovery is None
        or active.recovery.origin is None
        or active.recovery.authority_id != custody.authority_id
        or active.recovery.origin.session != event.actor.session
        or active.clock_mode != ("terminal-closed" if restored else "active")
        or active.recovery.origin.closure_event != custody.close_event
    ):
        raise EvidenceIntegrityError(
            "Review proof lacks its exact current recovery custody."
        )
    holders = [
        row
        for row in evidence.facts.get("core.session.started", ())
        if row.envelope.id == custody.holder_event
        and isinstance(row.payload, EvidenceSessionStarted)
        and row.payload.authority_id == custody.authority_id
        and row.payload.binding == custody.binding
        and row.payload.consumption is not None
        and row.payload.consumption.reopen_event == custody.reopen_event
        and row.payload.consumption.mode == ("restore-stopped" if restored else "rerun")
    ]
    prior = evidence.reviews.get(fact.review_id)
    if (
        len(holders) != 1
        or prior is None
        or prior.verdict != "pass"
        or prior.capsule_digest != custody.capsule_digest
        or prior.generation
        != (fact.original_generation if restored else fact.generation)
        or not any(
            row.envelope.id == custody.recorded_event and row.payload == prior
            for row in evidence.facts.get("core.review.recorded", ())
        )
    ):
        raise EvidenceIntegrityError(
            "Review proof lacks its exact holder and passing capsule."
        )
    if restored and (
        fact.original_generation != active.recovery.ended_generation
        or not {
            fact.original_activation,
            fact.original_stop,
            custody.verification_event,
        }.issubset(holders[0].payload.consumption.proof_refs)
        or any(
            row.payload.generation == fact.generation
            for row in evidence.facts.get(event.type, ())
        )
    ):
        raise EvidenceIntegrityError(
            "Review reconstruction differs from original stopped evidence."
        )


def fold_evidence(state: StoryState, event: EventEnvelope) -> StoryState:
    """Fold one C56-owned fact into the evidence projection."""
    current = state.domains.get("evidence", EvidenceState(event.story))
    if not isinstance(current, EvidenceState):
        raise EvidenceIntegrityError("invalid evidence domain")
    if current.story_id != event.story or state.story_id not in (None, event.story):
        raise EvidenceIntegrityError("evidence event belongs to another story")

    fact = _decode(event)
    if isinstance(fact, ExpansionCustody):
        _check_expansion_custody(state, current, fact)
    if isinstance(fact, ReviewReconstructed) or (
        isinstance(fact, ReviewActivated)
        and fact.recovery_admission is not None
        and not isinstance(fact, ReviewInvalidated)
    ):
        _check_recovery_review(state, current, fact, event)
    if (
        isinstance(fact, (ReviewRecorded, ReviewActivated))
        and fact.deliverable is not None
    ):
        _check_typed_deliverable_review(state, current, fact, event)
    if isinstance(fact, ReviewActivated) and fact.reviewed_generation is not None:
        attempts = state.domains.get("attempts")
        attempt = (
            attempts.attempts.get(fact.attempt)
            if isinstance(attempts, AttemptState)
            and attempts.current_attempt == fact.attempt
            else None
        )
        if (
            attempt is None
            or attempt.closed
            or attempt.generation != fact.generation
            or fact.reviewed_generation
            not in {
                change.prior_generation for change in attempt.implementation_rebounds
            }
        ):
            raise EvidenceIntegrityError(
                "Review activation has no retained implementation recovery lineage."
            )
    updated = _structured_observation(current, fact, event)
    row = ObservedFact(event, fact)
    facts = {**updated.facts, event.type: (*updated.facts.get(event.type, ()), row)}
    domains = {**state.domains, "evidence": replace(updated, facts=facts)}
    return replace(state, domains=domains)


def fold_session_started(state: StoryState, event: EventEnvelope) -> StoryState:
    projected = fold_evidence(state, event)
    observed = projected.domains["evidence"].facts[event.type][-1].payload
    if isinstance(observed, EvidenceSessionStarted):
        if observed.consumption is not None and observed.session != event.actor.session:
            raise EvidenceIntegrityError(
                "Evidence holder session disagrees with its author."
            )
        return fold_attempt(projected, _attempt_binding(event))
    if (
        observed.implementation is not None
        and observed.implementation.provisional is not None
    ):
        from aitm_core.rules.trips import current_attempt

        if _holders(state, observed.attempt, BindingPurpose.IMPLEMENTATION):
            raise EvidenceIntegrityError(
                "Provisional attempt already has an implementation reservation."
            )
        _check_provisional_reservation(state, current_attempt(state), observed, event)
    return projected


def _exact_review_attempt(state, proof):
    attempts = state.domains.get("attempts")
    if not isinstance(attempts, AttemptState) or attempts.current_attempt is None:
        return None
    active = attempts.attempts[attempts.current_attempt]
    if (
        active.closed
        or active.started.provisional
        or (active.started.attempt, active.generation, active.binding, active.source)
        != (proof.attempt, proof.generation, proof.binding, proof.research_snapshot)
    ):
        return None
    return active


def _retained_deliverable_qualification(life, evidence, proof):
    summary = next(
        (
            item
            for item in reversed(evidence.facts.get("core.deliverable.validated", ()))
            if (
                item.payload.attempt,
                item.payload.generation,
                item.payload.deliverable_id,
            )
            == (proof.attempt, proof.generation, proof.registration_id)
        ),
        None,
    )
    registered = life.deliverables.get(proof.registration_id)
    return not (
        summary is None
        or summary.envelope.id != proof.validation_event_id
        or summary.envelope.policy_digest != proof.policy_digest
        or summary.payload.check_policy != proof.policy_digest
        or summary.payload.result != "pass"
        or summary.payload.validation_receipt != proof.validation_receipt
        or summary.payload.input_baseline != proof.research_snapshot.commit
        or registered is None
        or evidence.deliverable_registration_events.get(proof.registration_id)
        != (proof.registration_event_id,)
        or getattr(life.delivery_target, "ref", None) != proof.source.scope
        or getattr(life.accepted_documents.get("plan"), "canonical_digest", None)
        != proof.plan_digest
        or registered.attempt != proof.attempt
        or registered.path != proof.source.path
        or registered.raw_digest != proof.source.digest
        or registered.canonical_digest != summary.payload.deliverable_digest
        or registered.source_snapshot != proof.research_snapshot.commit
    )


def _check_typed_deliverable_review(state, evidence, fact, event):
    proof = fact.deliverable
    life = state.domains.get("lifecycle")
    active = _exact_review_attempt(state, proof)
    if (
        getattr(life, "kind", None) != "spike"
        or active is None
        or active.initial_deliverable_event is None
        or (
            not isinstance(fact, ReviewInvalidated)
            and event.policy_digest != proof.policy_digest
        )
    ):
        raise EvidenceIntegrityError(
            "Deliverable review does not match the current research attempt."
        )
    if isinstance(fact, ReviewInvalidated):
        if active.clock_mode != "review-stopped" or not fact.resumes_execution:
            raise EvidenceIntegrityError(
                "Deliverable invalidation has no exact stopped clock."
            )
        return
    if not _retained_deliverable_qualification(life, evidence, proof):
        raise EvidenceIntegrityError(
            "Deliverable review lacks the current retained validation."
        )
    if isinstance(fact, ReviewActivated):
        entry = evidence.deliverable_review_entry
        latest = next(
            (
                row.payload
                for row in reversed(evidence.facts.get("core.review.recorded", ()))
                if row.payload.deliverable == proof
            ),
            None,
        )
        if (
            active.clock_mode != "active"
            or entry is None
            or entry.envelope.id != fact.deliverable_guard_event_id
            or entry.payload.deliverable != proof
            or life.workflow_state != entry.payload.workflow
            or latest is None
            or latest.review_id != fact.review_id
            or latest.verdict != "pass"
            or any(
                approval.attempt == proof.attempt
                for approval in evidence.effective_reviews.values()
            )
        ):
            raise EvidenceIntegrityError(
                "The current Review entry did not admit this deliverable."
            )


def _with_deliverable_entry(state, evidence, entry):
    if evidence is None or evidence.deliverable_review_entry == entry:
        return state
    return replace(
        state,
        domains={
            **state.domains,
            "evidence": replace(evidence, deliverable_review_entry=entry),
        },
    )


def fold_spike_registration(state: StoryState, event: EventEnvelope) -> StoryState:
    from aitm_core.reducers.lifecycle import fold_lifecycle

    projected = fold_lifecycle(state, event)
    if projected.domains["lifecycle"].kind != "spike":
        return projected
    evidence = projected.domains.get("evidence", EvidenceState(event.story))
    identity = event.data["deliverable_id"]
    prior = evidence.deliverable_registration_events
    events = (*prior.get(identity, ()), event.id)
    updated = replace(
        evidence, deliverable_registration_events={**prior, identity: events}
    )
    return replace(projected, domains={**projected.domains, "evidence": updated})


def fold_spike_review_entry(state: StoryState, event: EventEnvelope) -> StoryState:
    from aitm_core.machine.obligations import HOSTED_DELIVERY
    from aitm_core.reducers.lifecycle import fold_lifecycle

    projected = fold_lifecycle(state, event)
    life = projected.domains["lifecycle"]
    evidence = projected.domains.get("evidence")
    if life.kind != "spike" or evidence is None:
        return projected
    review = life.workflow_state
    if review.state_id != HOSTED_DELIVERY.review:
        return _with_deliverable_entry(projected, evidence, None)
    matches = tuple(
        row
        for row in evidence.facts.get("core.guard.evaluated", ())
        if row.envelope.operation_id == event.operation_id
        and row.envelope.sequence < event.sequence
        and row.payload.guard == HOSTED_DELIVERY.candidate_guard
    )
    row = matches[0] if len(matches) == 1 else None
    if row is None or not row.payload.ok or row.payload.deliverable is None:
        return _with_deliverable_entry(projected, evidence, None)
    guard, proof = row.payload, row.payload.deliverable
    active = _exact_review_attempt(projected, proof)
    if (
        active is None
        or active.clock_mode != "active"
        or active.initial_deliverable_event is None
        or event.data.get("attempt") != proof.attempt
        or guard.workflow != review
        or event.policy_digest != guard.policy_digest
        or row.envelope.policy_digest != guard.policy_digest
        or event.read_set_digest != guard.read_set_digest
        or row.envelope.read_set_digest != guard.read_set_digest
        or not _retained_deliverable_qualification(life, evidence, proof)
    ):
        raise EvidenceIntegrityError(
            "Typed Review entry disagrees with its exact deliverable authority."
        )
    return _with_deliverable_entry(projected, evidence, row)


def fold_spike_rebound(state: StoryState, event: EventEnvelope) -> StoryState:
    projected = fold_attempt(state, event)
    return _with_deliverable_entry(projected, projected.domains.get("evidence"), None)

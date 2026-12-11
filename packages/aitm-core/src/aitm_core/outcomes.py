"""Construct a Close outcome from known evidence without estimating missing time."""

from dataclasses import dataclass
from json import dumps
from typing import Literal

from aitm_core.events import core_reducers, fold
from aitm_core.models.attempts import AttemptState, SourceSnapshot
from aitm_core.models.events import EventEnvelope, validate_envelope
from aitm_core.models.evidence import DeliveryVerified, OutcomeRecorded, UsageRecorded
from aitm_core.models.lifecycle import (
    Estimate,
    LifecycleState,
    StateChange,
    WorkflowObservation,
)
from aitm_core.models.operations import story_event_path
from aitm_core.reducers.evidence import EvidenceState, ObservedFact
from aitm_core.store.backend import Backend, Snapshot

_CALIBRATION_FACTS = frozenset(
    {
        "core.story.graduated",
        "core.estimate.set",
        "core.outcome.recorded",
        "core.delivery.verified",
        "core.state.changed",
    }
)


@dataclass(frozen=True, slots=True)
class CloseOutcomeInput:
    destination: WorkflowObservation
    disposition: Literal["delivered", "unverified"]
    measured_millis: int | None
    complete_engagement: bool
    proof_refs: tuple[str, ...]
    lessons: tuple[str, ...] = ()
    delivery_children: tuple[int, ...] | None = None


def build_close_outcome(basis: CloseOutcomeInput) -> OutcomeRecorded:
    measured = basis.measured_millis
    qualification = (
        "unknown"
        if measured is None
        else "observed"
        if basis.complete_engagement
        else "partial"
    )
    return OutcomeRecorded(
        phase="close",
        workflow=basis.destination,
        disposition=basis.disposition,
        actual_agent_hours=measured / 3_600_000 if measured is not None else None,
        qualification=qualification,
        delivery_children=basis.delivery_children,
        lessons=basis.lessons,
        proof_refs=basis.proof_refs,
    )


@dataclass(frozen=True, slots=True)
class CloseObservation:
    outcome: OutcomeRecorded
    attempted: SourceSnapshot | None
    delivered: DeliveryVerified | None


@dataclass(frozen=True, slots=True)
class TriadStatus:
    story: int
    refine: Estimate | None
    plan: Estimate | None
    jit: Estimate | None
    estimate_history: tuple[Estimate, ...]
    close_outcomes: tuple[CloseObservation, ...]
    usage: tuple[UsageRecorded, ...]
    complete_effort: bool


@dataclass(frozen=True, slots=True)
class OutcomeReport:
    snapshot: Snapshot
    stories: tuple[TriadStatus, ...]


def _close_observation(
    event: EventEnvelope,
    fact: OutcomeRecorded,
    prefix: tuple[EventEnvelope, ...],
    batch: list[EventEnvelope],
    delivery: tuple[ObservedFact, ...],
) -> CloseObservation:
    state = fold(prefix, core_reducers())
    attempts = state.domains.get("attempts")
    active = (
        attempts.attempts.get(attempts.current_attempt)
        if isinstance(attempts, AttemptState) and attempts.current_attempt is not None
        else None
    )
    transitions = [
        StateChange.model_validate_json(dumps(item.data))
        for item in batch
        if item.type == "core.state.changed"
    ]
    if len(transitions) != 1 or not any(
        item.type == "core.signoff.recorded" for item in batch
    ):
        return CloseObservation(fact, None, None)
    terminal = transitions[0]
    if terminal.to_state != fact.workflow or terminal.disposition != fact.disposition:
        return CloseObservation(fact, None, None)
    if active is not None and terminal.attempt != active.started.attempt:
        active = None
    matches = tuple(
        row.payload
        for row in delivery
        if isinstance(row.payload, DeliveryVerified)
        and row.envelope.sequence < event.sequence
        and row.envelope.policy_digest == event.policy_digest
        and row.payload.receipt_digest is not None
        and f"delivery:{row.envelope.id}" in fact.proof_refs
        and active is not None
        and (row.payload.attempt, row.payload.generation)
        == (active.started.attempt, active.generation)
    )
    return CloseObservation(
        fact,
        active.source if active is not None else None,
        matches[0] if len(matches) == 1 and fact.disposition == "delivered" else None,
    )


def triad(story: bytes) -> TriadStatus:
    """Report independent estimates, exact retained outcomes and producer units."""
    records = tuple(validate_envelope(line) for line in story.splitlines(keepends=True))
    state = fold(records, core_reducers())
    unique: dict[str, EventEnvelope] = {}
    for record in records:
        unique.setdefault(record.id, record)
    events = tuple(unique.values())
    lifecycle = state.domains.get("lifecycle")
    if not isinstance(lifecycle, LifecycleState):
        raise ValueError("outcomes require a graduated story")
    estimates = lifecycle.estimates
    evidence = state.domains.get("evidence")
    closes = []
    if isinstance(evidence, EvidenceState):
        delivery = evidence.facts.get("core.delivery.verified", ())
        operations: dict[str, tuple[int, list[EventEnvelope]]] = {}
        for index, event in enumerate(events):
            _, batch = operations.setdefault(event.operation_id, (index, []))
            batch.append(event)
        for row in evidence.facts.get("core.outcome.recorded", ()):
            fact = row.payload
            if isinstance(fact, OutcomeRecorded) and fact.phase == "close":
                first, batch = operations[row.envelope.operation_id]
                closes.append(
                    _close_observation(
                        row.envelope, fact, events[:first], batch, delivery
                    )
                )
    phases = tuple(estimates.get(phase) for phase in ("refine", "plan", "jit"))
    recent = closes[-1] if closes else None
    complete = (
        lifecycle.workflow_state.terminal
        and all(
            estimate is not None and estimate.basis == "effort" for estimate in phases
        )
        and not any(
            event.backfill for event in events if event.type in _CALIBRATION_FACTS
        )
        and recent is not None
        and recent.outcome.workflow == lifecycle.workflow_state
        and recent.outcome.qualification == "observed"
        and recent.outcome.actual_agent_hours is not None
        and recent.delivered is not None
    )
    return TriadStatus(
        lifecycle.story_id,
        *phases,
        tuple(
            Estimate.model_validate_json(dumps(event.data))
            for event in events
            if event.type == "core.estimate.set"
        ),
        tuple(closes),
        tuple(evidence.usage.values()) if isinstance(evidence, EvidenceState) else (),
        complete,
    )


def report_outcomes(
    backend: Backend, snapshot: Snapshot, stories: tuple[int, ...]
) -> OutcomeReport:
    """Query exactly the supplied snapshot without deriving or writing new evidence."""
    paths = tuple(story_event_path(story) for story in stories)
    blobs = backend.read(snapshot, paths)
    results = []
    for story, path in zip(stories, paths, strict=True):
        raw = blobs[path]
        if raw is None:
            raise ValueError(f"outcomes unavailable for story {story}")
        result = triad(raw)
        if result.story != story:
            raise ValueError(f"outcome stream belongs to another story: {story}")
        results.append(result)
    return OutcomeReport(snapshot, tuple(results))

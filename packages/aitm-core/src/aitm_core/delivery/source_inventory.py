"""Read event identities from a pinned, typed Core journal for delivery capture."""

from collections.abc import Callable
from datetime import datetime
from hashlib import sha256
from pathlib import PurePosixPath
from typing import Literal

from pydantic import BaseModel, ConfigDict

from aitm_core.delivery.record import delivery_proof_path, read_delivery_proof
from aitm_core.events import UnavailableReducer, core_reducers, fold
from aitm_core.models.events import EventEnvelope, validate_envelope
from aitm_core.models.evidence import DeliveryVerified
from aitm_core.models.lifecycle import Signoff, WorkflowObservation
from aitm_core.models.operations import story_event_path
from aitm_core.signoff import CloseReceipt, _close_path

type BlobReader = Callable[[str], bytes | None]
type Phase = Literal["backlog", "ready", "pickup", "done"]
_TYPES = {
    "core.story.graduated",
    "core.state.changed",
    "core.attempt.started",
    "core.attempt.closed",
    "core.attempt.implementation-rebound",
    "core.attempt.deliverable-rebound",
    "core.session.started",
    "core.session.ended",
    "core.signoff.recorded",
}


class SourceReadbackRefused(ValueError):
    """The selected story journal cannot supply a trustworthy inventory."""


class SourceBoundary(BaseModel):
    model_config = ConfigDict(frozen=True)

    event: str
    operation: str
    sequence: int
    timestamp: str
    event_type: str
    digest: str
    policy: str | None
    state: str | None
    workflow_id: str | None
    workflow_revision: str | None
    phase: Phase | None
    attempt: str | None
    generation: int | None
    session: str | None
    binding: str | None
    prior_binding: str | None
    prior_generation: int | None
    purpose: str | None


class ParkingInterval(BaseModel):
    model_config = ConfigDict(frozen=True)

    phase: Literal["backlog", "ready"]
    entry: SourceBoundary
    exit: SourceBoundary | None


class TerminalConsistency(BaseModel):
    model_config = ConfigDict(frozen=True)

    event: str
    operation: str
    close_receipt_digest: str
    delivery_proof_digest: str


class SourceInventory(BaseModel):
    model_config = ConfigDict(frozen=True)

    schema_version: Literal["aitm.delivery-source-inventory/v1"] = (
        "aitm.delivery-source-inventory/v1"
    )
    story: int
    commit: str
    policy: str
    journal_sha256: str
    lifecycle_state: str
    cycle_first_sequence: int
    boundaries: tuple[SourceBoundary, ...]
    parking_intervals: tuple[ParkingInterval, ...] = ()
    missing: tuple[str, ...]
    terminal: TerminalConsistency | None
    external_qualification: Literal["unverified"] = "unverified"


def _boundary(row: EventEnvelope, pickups: dict[str, EventEnvelope]) -> SourceBoundary:
    data = row.data
    workflow = None
    if row.type == "core.story.graduated":
        workflow = data["initial_state"]
    elif row.type == "core.state.changed":
        workflow = data["to"]
    state = workflow["state_id"] if workflow else None
    phase = None
    if state == "backlog":
        phase = "backlog"
    elif state in ("ready-for-plan", "ready-for-planning"):
        phase = "ready"
    elif (
        state == "dev"
        and data.get("attempt") is not None
        and (start := pickups.get(row.operation_id)) is not None
        and start.data["attempt"] == data["attempt"]
        and start.sequence < row.sequence
    ):
        phase = "pickup"
    elif state == "done" and workflow.get("terminal", False):
        phase = "done"
    return SourceBoundary(
        event=row.id,
        operation=row.operation_id,
        sequence=row.sequence,
        timestamp=row.ts,
        event_type=row.type,
        digest=sha256(row.raw_record).hexdigest(),
        policy=row.policy_digest,
        state=state,
        workflow_id=workflow["workflow_id"] if workflow else None,
        workflow_revision=workflow["revision"] if workflow else None,
        phase=phase,
        attempt=data.get("attempt"),
        generation=data.get("generation"),
        session=data.get("session"),
        binding=data.get("binding"),
        prior_binding=data.get("prior_binding"),
        prior_generation=data.get("prior_generation"),
        purpose=data.get("purpose"),
    )


def _parking_intervals(
    cycle: tuple[SourceBoundary, ...],
) -> tuple[ParkingInterval, ...]:
    intervals = []
    entry = None
    for boundary in cycle:
        if boundary.state is None:
            continue
        if entry is not None:
            if entry.phase == boundary.phase:
                continue
            if datetime.fromisoformat(boundary.timestamp) < datetime.fromisoformat(
                entry.timestamp
            ):
                raise SourceReadbackRefused("Parking exit timestamp precedes entry.")
            intervals.append(
                ParkingInterval(phase=entry.phase, entry=entry, exit=boundary)
            )
            entry = None
        if boundary.phase in ("backlog", "ready"):
            entry = boundary
    if entry is not None:
        intervals.append(ParkingInterval(phase=entry.phase, entry=entry, exit=None))
    return tuple(intervals)


def _terminal(
    rows: list[EventEnvelope], event: SourceBoundary, story: int, read_blob: BlobReader
) -> TerminalConsistency | None:
    raw = read_blob(_close_path(story, event.operation))
    if raw is None:
        return None
    try:
        close = CloseReceipt.model_validate_json(raw)
    except ValueError:
        return None
    if (
        close.content != raw
        or close.story != story
        or close.operation != event.operation
        or close.disposition != "delivered"
        or close.attempt is None
        or close.attempt != event.attempt
        or close.policy != event.policy
        or close.delivery_digest is None
    ):
        return None
    retro_root = PurePosixPath(story_event_path(story)).parent / "retro"
    if not PurePosixPath(close.retro).is_relative_to(retro_root):
        return None
    retro = read_blob(close.retro)
    if not retro or sha256(retro).hexdigest() != close.retro_digest:
        return None
    operation = [row for row in rows if row.operation_id == event.operation]
    outcome = [row for row in operation if row.type == "core.outcome.recorded"]
    signoff = [row for row in operation if row.type == "core.signoff.recorded"]
    terminal = next(row for row in operation if row.id == event.event)
    digest = sha256(raw).hexdigest()
    if (
        len(outcome) != 1
        or outcome[0].data["phase"] != "close"
        or outcome[0].data["disposition"] != "delivered"
        or WorkflowObservation.model_validate(outcome[0].data["workflow"])
        != close.workflow
        or terminal.data["disposition"] != "delivered"
        or tuple(outcome[0].data["proof_refs"])
        != (*close.proof_refs, f"close-receipt:{digest}")
        or WorkflowObservation.model_validate(terminal.data["to"]) != close.workflow
        or len(signoff) != 1
        or signoff[0].data["retro"] != close.retro
        or signoff[0].data["confidence"] != close.confidence
        or signoff[0].data["verdict"] != "delivered"
        or Signoff.model_validate(signoff[0].data).by != close.author
    ):
        return None
    closed = [row for row in operation if row.type == "core.attempt.closed"]
    if len(closed) != 1 or (
        closed[0].data["attempt"],
        closed[0].data["generation"],
    ) != (close.attempt, close.generation):
        return None
    proof_rows = [
        r
        for r in rows
        if r.type == "core.delivery.verified"
        and r.sequence < event.sequence
        and r.data.get("receipt_digest") == close.delivery_digest
        and r.data["attempt"] == close.attempt
        and r.data["generation"] == close.generation
    ]
    if len(proof_rows) != 1 or f"delivery:{proof_rows[0].id}" not in close.proof_refs:
        return None
    fact = DeliveryVerified.model_validate(proof_rows[0].data, strict=False)
    proof = read_delivery_proof(
        read_blob(delivery_proof_path(story, close.delivery_digest)), fact
    )
    if proof is None or proof.review.story != story:
        return None
    return TerminalConsistency(
        event=event.event,
        operation=event.operation,
        close_receipt_digest=digest,
        delivery_proof_digest=proof.digest,
    )


def cycle_first_sequence(rows) -> int:
    return max(
        (
            row.sequence
            for row in rows
            if row.type == "core.state.changed" and row.data["edge"]["kind"] == "reopen"
        ),
        default=1,
    )


def read_source_inventory(
    story: int, commit: str, policy: str, read_blob: BlobReader
) -> SourceInventory:
    """Project the validated journal without deciding production capture eligibility."""
    raw = read_blob(story_event_path(story))
    if not raw:
        raise SourceReadbackRefused(
            "No Core v1 journal is available for the selected story."
        )
    try:
        rows = [validate_envelope(line) for line in raw.splitlines(keepends=True)]
        state = fold(rows, core_reducers())
    except (ValueError, UnavailableReducer) as error:
        raise SourceReadbackRefused(str(error)) from error
    if state.story_id != story:
        raise SourceReadbackRefused(
            "The selected Core journal belongs to another story."
        )
    life = state.domains.get("lifecycle")
    if life is None:
        raise SourceReadbackRefused("The selected Core journal lacks a lifecycle.")
    unique = list({row.id: row for row in rows}.values())
    first = cycle_first_sequence(unique)
    pickups = {r.operation_id: r for r in unique if r.type == "core.attempt.started"}
    boundaries = tuple(_boundary(row, pickups) for row in unique if row.type in _TYPES)
    cycle = tuple(boundary for boundary in boundaries if boundary.sequence >= first)
    observed = {boundary.phase for boundary in cycle}
    missing = [
        stage
        for stage in ("backlog", "ready", "pickup", "done")
        if stage not in observed
    ]
    attempts = state.domains.get("attempts")
    established_holders = (
        {
            event_id
            for attempt in attempts.attempts.values()
            for event_id in (
                attempt.initial_implementation_event,
                attempt.initial_deliverable_event,
            )
            if event_id is not None
        }
        if attempts is not None
        else set()
    )
    if not any(
        boundary.event_type == "core.session.started"
        and boundary.event in established_holders
        for boundary in cycle
    ):
        missing.append("assignment")
    terminal = None
    if life.workflow_state.terminal and cycle and "done" in observed:
        end = next(boundary for boundary in reversed(cycle) if boundary.phase == "done")
        terminal = _terminal(unique, end, story, read_blob)
        if terminal is None:
            missing.append("terminal-consistency")
    return SourceInventory(
        story=story,
        commit=commit,
        policy=policy,
        journal_sha256=sha256(raw).hexdigest(),
        lifecycle_state=life.workflow_state.state_id,
        cycle_first_sequence=first,
        boundaries=boundaries,
        parking_intervals=_parking_intervals(cycle),
        missing=tuple(missing),
        terminal=terminal,
    )

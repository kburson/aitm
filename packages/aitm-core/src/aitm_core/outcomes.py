"""Construct a Close outcome from known evidence without estimating missing time."""

from dataclasses import dataclass
from typing import Literal

from aitm_core.models.evidence import OutcomeRecorded
from aitm_core.models.lifecycle import WorkflowObservation


@dataclass(frozen=True, slots=True)
class CloseOutcomeInput:
    destination: WorkflowObservation
    disposition: Literal["delivered", "unverified"]
    measured_millis: int | None
    complete_engagement: bool
    proof_refs: tuple[str, ...]
    lessons: tuple[str, ...] = ()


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
        lessons=basis.lessons,
        proof_refs=basis.proof_refs,
    )

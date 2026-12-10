"""Attach current planning evidence to the retained provisional attempt."""

from aitm_core.models.attempts import (
    AttemptReconciled,
    AttemptRecord,
    ImplementationAdoption,
    SourceSnapshot,
)


def attach_attempt_evidence(
    record: AttemptRecord,
    *,
    attempt: str,
    generation: int,
    plan_generation: int,
    source: SourceSnapshot,
    binding: str,
    adoption: ImplementationAdoption | None = None,
) -> AttemptRecord:
    fact = AttemptReconciled(
        attempt=attempt,
        generation=generation,
        plan_generation=plan_generation,
        source=source,
        binding=binding,
        adoption=adoption,
    )
    if record.started.attempt != fact.attempt or record.generation != fact.generation:
        raise ValueError("attempt identity or generation is stale")
    if record.closed or record.recovery is not None or record.clock_mode != "active":
        raise ValueError("attempt requires its active implementation clock")
    if not record.started.provisional:
        raise ValueError("only a provisional attempt can attach planning evidence")
    adoption = fact.adoption
    if adoption is not None:
        if (
            record.binding is not None
            or record.reconciliation is not None
            or record.initial_implementation_event is not None
            or record.started.source is not None
            or record.started.plan_generation is not None
            or record.started.binding is not None
            or record.generation != record.started.generation
            or adoption.generation <= record.generation
            or adoption.observed_at < record.clocks[-1].observed_at
        ):
            raise ValueError("implementation adoption contradicts the original attempt")
        return record.model_copy(
            update={
                "reconciliation": fact,
                "binding": fact.binding,
                "generation": adoption.generation,
                "initial_implementation_event": adoption.reservation_event,
            }
        )
    if (
        record.source not in (None, fact.source)
        or record.plan_generation not in (None, fact.plan_generation)
        or record.binding not in (None, fact.binding)
    ):
        raise ValueError("planning evidence contradicts the retained attempt")
    return record.model_copy(update={"reconciliation": fact, "binding": fact.binding})

"""Constrain typed producer observations to one pinned Core event append."""

from dataclasses import dataclass
from hashlib import sha256
from typing import Annotated, Literal, Self

from pydantic import Field, ValidationError, model_validator

from aitm_core.events import UnavailableReducer, core_reducers, fold
from aitm_core.ext.registry import Registry, RegistryStatus
from aitm_core.models.common import CommandResult, LocalOutcome
from aitm_core.models.evidence import (
    Count,
    Digest,
    EvidenceFact,
    Nonnegative,
    Text,
    UsageProvenance,
    UsageRecorded,
)
from aitm_core.models.lifecycle import LifecycleState
from aitm_core.models.operations import (
    EventAppend,
    FinalizationIntent,
    Operation,
    OperationCategory,
    ReadExpectation,
    RelatedWriteSet,
    story_event_path,
)
from aitm_core.reducers.evidence import EvidenceState
from aitm_core.relationships import EventContext
from aitm_core.store.backend import Backend, OperationResult, Snapshot
from aitm_core.store.objects import UnknownTree


class UsageObservation(EvidenceFact):
    receipt_id: Text
    unit: Text
    quantity: Count | Nonnegative | None
    availability: Literal["observed", "estimated", "partial", "unknown"]
    source_digest: Digest
    proof_refs: Annotated[tuple[Text, ...], Field(min_length=1)]

    @model_validator(mode="after")
    def check_quantity(self) -> Self:
        if (self.quantity is None) != (self.availability == "unknown"):
            raise ValueError("unknown usage requires an absent quantity")
        return self


@dataclass(frozen=True, slots=True)
class UsageSource:
    """Core caller's pinned backend and registry with one registered producer route."""

    backend: Backend
    snapshot: Snapshot
    story: int
    context: EventContext
    registry: Registry
    extension: str
    event_type: str
    version: int


def ingest_usage(source: UsageSource, payload: UsageObservation) -> OperationResult:
    """Validate the producer scope and retain its receipt through ordinary Core CAS."""
    context = source.context

    def result(outcome: LocalOutcome, reason: str) -> OperationResult:
        return OperationResult(
            CommandResult(operation_id=context.operation, local=outcome),
            source.snapshot,
            reason,
        )

    if (
        context.owner.extension is not None
        or type(source.story) is not int
        or source.story <= 0
    ):
        return result(
            LocalOutcome.REFUSED, "usage requires a Core-owned story operation"
        )
    resolution = source.registry.extension_status(source.extension)
    manifest = resolution.registration
    if resolution.status != RegistryStatus.ENABLED or manifest is None:
        return result(LocalOutcome.UNAVAILABLE, "usage producer is not enabled")
    if type(source.version) is not int or source.event_type not in {
        event.id
        for event in manifest.event_types
        if event.model is UsageObservation and event.version == source.version
    }:
        return result(
            LocalOutcome.UNAVAILABLE, "usage producer contract is unavailable"
        )

    try:
        payload = UsageObservation.model_validate(payload.model_dump())
    except (AttributeError, ValidationError):
        return result(LocalOutcome.REFUSED, "invalid usage observation")

    path = story_event_path(source.story)
    try:
        raw = source.backend.read(source.snapshot, (path,))[path]
        state = fold((raw or b"").splitlines(keepends=True), core_reducers())
    except UnavailableReducer as error:
        return result(LocalOutcome.UNAVAILABLE, str(error))
    except (KeyError, UnknownTree, ValueError) as error:
        return result(LocalOutcome.INTEGRITY_ERROR, str(error))
    if (
        raw is None
        or state.story_id != source.story
        or not isinstance(state.domains.get("lifecycle"), LifecycleState)
    ):
        return result(LocalOutcome.REFUSED, "usage requires a graduated target story")

    fact = UsageRecorded(
        producer=source.event_type,
        **payload.model_dump(exclude={"source_digest"}),
        provenance=UsageProvenance(
            extension=manifest.name,
            extension_version=manifest.version,
            event_version=source.version,
            source_digest=payload.source_digest,
        ),
    )
    evidence = state.domains.get("evidence")
    key = (fact.producer, fact.receipt_id)
    prior = evidence.usage.get(key) if isinstance(evidence, EvidenceState) else None
    if prior is not None:
        if prior != fact:
            return result(LocalOutcome.CONFLICT, "usage receipt has conflicting data")
        return result(LocalOutcome.COMPLETED, "usage receipt is already retained")

    reads = (ReadExpectation(path=path, digest=sha256(raw).hexdigest()),)
    record = context.encode(
        source.story,
        "core.usage.recorded",
        state,
        fact,
        "usage",
        include_null_data=True,
    )
    op = Operation(
        operation_id=context.operation,
        owner=context.owner,
        category=OperationCategory.NORMAL,
        policy_digest=context.policy_digest,
        intent=FinalizationIntent(
            kind="core.usage.recorded",
            version=1,
            related_preconditions=reads,
            payload=fact.model_dump_json().encode(),
        ),
        change=RelatedWriteSet(
            read_set=reads, events=(EventAppend(story=source.story, records=(record,)),)
        ),
    )
    return source.backend.transact(op, source.snapshot)

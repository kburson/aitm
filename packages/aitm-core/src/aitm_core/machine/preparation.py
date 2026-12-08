"""Publish scoped intent before running a replay-safe transition preparation."""

from collections.abc import Callable
from dataclasses import dataclass, replace
from hashlib import sha256

import rfc8785

from aitm_core.ext.api import CapabilitySlot
from aitm_core.models.attempts import SourceSnapshot
from aitm_core.models.common import LocalOutcome, PublicationOutcome
from aitm_core.models.config import DeliveryTarget
from aitm_core.models.events import DIGEST
from aitm_core.models.lifecycle import WorkflowObservation
from aitm_core.models.operations import (
    BlobWrite,
    FinalizationIntent,
    Nonempty,
    Operation,
    OperationCategory,
    OperationFact,
    OperationOwner,
    Positive,
    ReadExpectation,
    RelatedWriteSet,
    story_event_path,
)
from aitm_core.services import UnavailablePort
from aitm_core.store.backend import Backend, OperationResult, Snapshot
from aitm_core.store.continuity import ContinuityStatus
from aitm_core.store.fetch import Freshness, RefreshedViews

PREPARATION_INTENT = "state.transition-preparation"
BINDING_PREPARATION = CapabilitySlot(
    id="core.dev.prepare-binding",
    version=1,
    kind="action",
    placements=("action",),
    execution="requested",
)


def qualified_shared_preparation(views: RefreshedViews) -> bool:
    shared = views.shared
    return (
        views.code_freshness in (Freshness.FRESH, Freshness.LOCAL_ONLY)
        and shared is not None
        and shared.status == ContinuityStatus.VERIFIED
        and shared.valid_tip == views.planning.observed_commit
    )


class PreparationAction(OperationFact):
    identifier: Nonempty
    version: Positive


class PreparationScope(OperationFact):
    store: Nonempty
    story: Positive
    owner: OperationOwner
    policy: DIGEST
    workflow: WorkflowObservation
    destination: Nonempty
    operation: str | None
    source: SourceSnapshot | None
    target: DeliveryTarget | None
    branch: str | None
    attempt: str | None
    plan_generation: Positive | None
    mode: Nonempty


class PreparationIntent(OperationFact):
    scope: PreparationScope
    actions: tuple[PreparationAction, ...]
    reads: tuple[ReadExpectation, ...]

    @property
    def identity(self) -> str:
        """Keep the effect identity stable when a new pickup basis is accepted."""
        route = self.scope.model_dump(mode="json", exclude={"plan_generation"})
        return sha256(rfc8785.dumps(route)).hexdigest()

    @property
    def path(self) -> str:
        story_path = story_event_path(self.scope.story).removesuffix("events.jsonl")
        return f"{story_path}evidence/transition-preparation/{self.digest}.json"

    @property
    def content(self) -> bytes:
        return self.model_dump_json().encode()

    @property
    def digest(self) -> str:
        return sha256(self.content).hexdigest()

    @property
    def retained_read(self) -> ReadExpectation:
        return ReadExpectation(path=self.path, digest=self.digest)

    def is_retained(self, backend: Backend, snapshot: Snapshot) -> bool:
        if snapshot.store != self.scope.store:
            return False
        expected = (*self.reads, self.retained_read)
        blobs = backend.read(snapshot, tuple(read.path for read in expected))
        return all(
            (
                sha256(blob).hexdigest()
                if (blob := blobs[read.path]) is not None
                else None
            )
            == read.digest
            for read in expected
        )

    def operation(self) -> Operation:
        reads = (*self.reads, ReadExpectation(path=self.path, digest=None))
        return Operation(
            operation_id=f"transition-preparation:{self.digest}",
            owner=self.scope.owner,
            policy_digest=self.scope.policy,
            category=OperationCategory.NORMAL,
            intent=FinalizationIntent(
                kind=PREPARATION_INTENT,
                version=1,
                related_preconditions=reads,
                payload=self.content,
            ),
            change=RelatedWriteSet(
                read_set=reads,
                writes=(BlobWrite(path=self.path, content=self.content),),
            ),
        )


@dataclass(frozen=True, slots=True)
class PreparationReceipt:
    """A qualified provider observed completion for the exact published intent."""

    intent_digest: str
    evidence: tuple[str, ...]
    reads: tuple[ReadExpectation, ...] = ()

    def is_current(self, backend: Backend, snapshot: Snapshot) -> bool:
        if not isinstance(self.reads, tuple) or any(
            not isinstance(read, ReadExpectation) for read in self.reads
        ):
            return False
        blobs = backend.read(
            snapshot, tuple(dict.fromkeys(read.path for read in self.reads))
        )
        return all(
            (
                sha256(blob).hexdigest()
                if (blob := blobs[read.path]) is not None
                else None
            )
            == read.digest
            for read in self.reads
        )


type PreparationPort = Callable[[PreparationIntent], PreparationReceipt | None]


@dataclass(frozen=True, slots=True)
class PreparationPin:
    snapshot: Snapshot
    intent: PreparationIntent | None
    failure: OperationResult | None = None


@dataclass(frozen=True, slots=True)
class PreparationRequest:
    original: PreparationPin
    backend: Backend
    publish: Callable[[Operation, Snapshot], OperationResult]
    repin: Callable[[], PreparationPin]
    effect: PreparationPort


@dataclass(frozen=True, slots=True)
class PreparationResult:
    snapshot: Snapshot
    outcome: LocalOutcome
    publication: PublicationOutcome
    reason: str | None = None
    receipt: PreparationReceipt | None = None
    failure: OperationResult | None = None


def _verify(
    request: PreparationRequest, intent: PreparationIntent, pin: PreparationPin
) -> PreparationResult | None:
    if pin.failure is not None:
        return PreparationResult(
            pin.snapshot,
            pin.failure.command.local,
            PublicationOutcome.VERIFIED,
            pin.failure.reason,
            failure=pin.failure,
        )
    if pin.intent != intent or not intent.is_retained(request.backend, pin.snapshot):
        return PreparationResult(
            pin.snapshot,
            LocalOutcome.CONFLICT,
            PublicationOutcome.VERIFIED,
            "transition-preparation-scope-changed",
        )
    return None


def prepare_transition(request: PreparationRequest) -> PreparationResult:
    """Publish once, reconcile only under current authority, then refresh again."""
    original = request.original
    intent = original.intent
    if intent is None:
        raise ValueError("transition preparation requires a pinned intent")
    retained = request.backend.read(original.snapshot, (intent.path,))[intent.path]
    if retained is not None and retained != intent.content:
        return PreparationResult(
            original.snapshot,
            LocalOutcome.CONFLICT,
            PublicationOutcome.NOT_APPLICABLE,
            "transition-preparation-scope-changed",
        )
    operation = intent.operation()
    published = request.publish(operation, original.snapshot)
    command = published.command
    if command.operation_id != operation.operation_id:
        return PreparationResult(
            published.snapshot,
            LocalOutcome.INTEGRITY_ERROR,
            PublicationOutcome.NOT_APPLICABLE,
            "transition-preparation-publication-identity-mismatch",
        )
    if (
        command.local != LocalOutcome.COMPLETED
        or command.publication != PublicationOutcome.VERIFIED
    ):
        outcome = (
            LocalOutcome.UNAVAILABLE
            if command.local == LocalOutcome.COMPLETED
            else command.local
        )
        reason = published.reason or "transition-preparation-publication-unverified"
        failure = replace(
            published,
            command=command.model_copy(
                update={"local": outcome, "evidence": (*command.evidence, reason)}
            ),
            reason=reason,
        )
        return PreparationResult(
            published.snapshot, outcome, command.publication, reason, failure=failure
        )

    before = request.repin()
    if failure := _verify(request, intent, before):
        return failure

    try:
        receipt = request.effect(intent)
    except (OSError, UnavailablePort):
        receipt = None
    if (
        not isinstance(receipt, PreparationReceipt)
        or receipt.intent_digest != intent.digest
        or not receipt.evidence
        or not all(isinstance(item, str) and item.strip() for item in receipt.evidence)
    ):
        return PreparationResult(
            before.snapshot,
            LocalOutcome.UNAVAILABLE,
            PublicationOutcome.VERIFIED,
            "transition-preparation-receipt-unavailable",
        )

    after = request.repin()
    if failure := _verify(request, intent, after):
        return failure
    if not receipt.is_current(request.backend, after.snapshot):
        return PreparationResult(
            after.snapshot,
            LocalOutcome.CONFLICT,
            PublicationOutcome.VERIFIED,
            "transition-preparation-proof-changed",
        )
    return PreparationResult(
        after.snapshot,
        LocalOutcome.COMPLETED,
        PublicationOutcome.VERIFIED,
        receipt=receipt,
    )

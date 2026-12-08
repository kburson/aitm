"""Publish explicit target declarations for already graduated stories."""

from collections.abc import Callable
from dataclasses import dataclass, replace
from hashlib import sha256
from json import dumps
from typing import TYPE_CHECKING

from aitm_core.aggregation import AggregatePlan
from aitm_core.decomposition import (
    DecompositionUnavailable,
    assess_issued_entry,
    pin_accepted_document,
    prepare_decomposition,
)
from aitm_core.events import UnavailableReducer, core_reducers, fold
from aitm_core.graduation import GraduationService
from aitm_core.models.common import CommandResult, LocalOutcome, PublicationOutcome
from aitm_core.models.config import DeliveryTarget
from aitm_core.models.events import validate_envelope
from aitm_core.models.lifecycle import LifecycleState, TargetBackfilled
from aitm_core.models.operations import (
    AuthorityOrigin,
    EventAppend,
    FinalizationIntent,
    Operation,
    OperationCategory,
    OperationOwner,
    ReadExpectation,
    RelatedWriteSet,
    WriteAuthorization,
    story_event_path,
)
from aitm_core.providers.githost import FetchResult
from aitm_core.relationships import EventContext
from aitm_core.services import ServicePorts, backend, mutate
from aitm_core.store.backend import Backend, Snapshot
from aitm_core.store.installation import Installation
from aitm_core.store.objects import GitCommandError
from aitm_core.store.publication import PublicationStatus, Publisher, ReplayConflict
from aitm_core.store.refs import RefIdentity

if TYPE_CHECKING:
    from aitm_core.managed.incarnations import IncarnationRecord


@dataclass(frozen=True, slots=True)
class TargetBackfillRequest:
    story: int
    operation_id: str
    owner: OperationOwner
    at: str
    source: DeliveryTarget
    target: DeliveryTarget
    target_incarnation: str | None = None
    role: str = "working"


@dataclass(frozen=True, slots=True)
class _IntegrationSource:
    incarnation: str
    requires_absence: bool


type AuthorizeTarget = Callable[[TargetBackfillRequest, Snapshot, str], bool]
type ObserveTarget = Callable[[DeliveryTarget], FetchResult | None]


class TargetUnavailable(ValueError):
    """The declaration cannot be proved from the current observations."""


def _read(store: Backend, snapshot: Snapshot, path: str):
    raw = store.read(snapshot, (path,))[path]
    return raw, ReadExpectation(
        path=path, digest=sha256(raw).hexdigest() if raw is not None else None
    )


def _story(store: Backend, snapshot: Snapshot, story: int):
    raw, read = _read(store, snapshot, story_event_path(story))
    if not raw:
        raise TargetUnavailable("The graduated story is unavailable.")
    state = fold(raw.splitlines(keepends=True), core_reducers())
    life = state.domains.get("lifecycle")
    if state.story_id != story or not isinstance(life, LifecycleState):
        raise ValueError("The stream does not identify the graduated story.")
    return state, life, read


def _managed_scope(
    installation: Installation,
    store: Backend,
    snapshot: Snapshot,
    policy: str,
    request: TargetBackfillRequest,
) -> tuple[
    "IncarnationRecord | None", "IncarnationRecord | None", tuple[ReadExpectation, ...]
]:
    """Read C81's owner and append-only slot at the same pinned frontier."""
    from aitm_core.managed.incarnations import (
        ManagedAuthority,
        ResourceKey,
        _slot_root,
        _SourceOwner,
        _View,
    )

    authority = ManagedAuthority(installation, lambda *_: False)
    view = _View(snapshot, policy)
    source_key = ResourceKey(
        story=request.story, repository=request.source.repository, role=request.role
    )
    # The literal owner path depends only on repository and ref.
    source_path, target_path = (
        _SourceOwner(source=coordinate, key=source_key, incarnation="lookup").path
        for coordinate in (request.source, request.target)
    )
    source_blob, source_read = _read(store, snapshot, source_path)
    target_blob, target_read = _read(store, snapshot, target_path)
    reads = [source_read, target_read]

    def record(key: ResourceKey):
        current = authority._read(view, key)
        if current is not None:
            reads.append(_read(store, snapshot, current.path)[1])
            probe = current.model_copy(update={"revision": current.revision + 1})
            next_raw, next_read = _read(store, snapshot, probe.path)
            if next_raw is not None:
                raise ValueError("The current resource revision is inconsistent.")
            reads.append(next_read)
        else:
            reads.append(
                _read(store, snapshot, f"{_slot_root(key)}/revision-1.json")[1]
            )
        return current

    own = record(source_key)
    if source_blob is not None and (
        own is None
        or _SourceOwner.model_validate_json(source_blob)
        != _SourceOwner.from_incarnation(own.incarnation)
    ):
        raise ValueError("The source ref belongs to a different resource.")
    if own is not None:
        resource = own.incarnation
        if resource.source != request.source:
            raise ValueError("The source differs from the reserved ref.")
        if any(
            claim is not None
            and (
                claim.state == "sent"
                or (
                    claim.proof is not None
                    and claim.proof.kind == "provider-idempotency"
                )
            )
            for claim in (own.branch, own.draft)
        ):
            raise TargetUnavailable("Earlier resource effects require reconciliation.")
        if (resource.target, resource.target_incarnation) != (
            request.target,
            request.target_incarnation,
        ):
            raise ValueError("The existing resource has a different target.")

    if target_blob is None:
        if request.target_incarnation is not None:
            raise TargetUnavailable("The declared target incarnation is unavailable.")
        return own, None, tuple(reads)

    ownership = _SourceOwner.model_validate_json(target_blob)
    target = record(ownership.key)
    if (
        target is None
        or ownership.key.story == request.story
        or target.incarnation.source != request.target
        or _SourceOwner.from_incarnation(target.incarnation) != ownership
    ):
        raise ValueError("The target does not identify a different managed resource.")
    if (
        target.incarnation.identity != request.target_incarnation
        or target.custody.kind == "terminal"
        or target.branch is None
        or target.branch.state != "settled"
    ):
        raise TargetUnavailable("The exact current target incarnation is unavailable.")
    return own, target, tuple(dict.fromkeys(reads))


def pin_target_parent(
    store: Backend,
    snapshot: Snapshot,
    policy: str,
    story_number: int,
    requested_target: DeliveryTarget,
    life: LifecycleState,
    own: "IncarnationRecord | None",
    target: "IncarnationRecord | None",
    *,
    requires_source_reservation: bool = True,
) -> tuple[tuple[ReadExpectation, ...], _IntegrationSource | None]:
    parent_number = life.relationships.parent
    if parent_number is None:
        if target is not None:
            raise ValueError("An unrelated managed ref cannot be a delivery target.")
        return (), None

    _, parent, parent_read = _story(store, snapshot, parent_number)
    if parent.kind != "epic" or story_number not in parent.relationships.children:
        raise ValueError("The current parent relationship is not reciprocal.")
    plan = parent.accepted_documents.get("plan")
    if plan is None or plan.policy_digest != policy:
        raise TargetUnavailable("The exact accepted parent plan is unavailable.")
    raw = store.read(snapshot, (plan.path,))[plan.path]
    header, plan_read = pin_accepted_document(parent_number, plan, raw)
    scope = AggregatePlan.model_validate_json(dumps(header.get("aggregation", {})))
    if scope.integration_owner is None:
        if target is not None:
            raise ValueError("A pure aggregate supplies no managed target.")
        return (parent_read, plan_read), None

    frozen = prepare_decomposition(
        store, snapshot, parent_number, plan.canonical_digest, policy
    )
    owner_source = f"{parent_number}:{scope.integration_owner}"
    frozen.entry(scope.integration_owner)
    if scope.integration_owner in scope.scope_resolutions:
        raise ValueError("The integration owner is outside the current delivery scope.")
    integration_source = None
    if life.graduation.source_id == owner_source:
        if requested_target != scope.upstream or (
            target is not None
            and target.incarnation.key.story in parent.relationships.children
        ):
            raise ValueError("The integration owner's explicit upstream differs.")
        owner = life
        if own is None:
            if requires_source_reservation:
                raise TargetUnavailable(
                    "The integration owner requires its current reservation."
                )
        else:
            if own.custody.kind == "terminal":
                raise TargetUnavailable(
                    "The integration owner's reservation is terminal."
                )
            settled = own.branch is not None and own.branch.state == "settled"
            if not settled and own.draft is not None and own.draft.state == "settled":
                raise TargetUnavailable(
                    "The existing draft requires a verified branch."
                )
            integration_source = _IntegrationSource(
                own.incarnation.identity, not settled
            )
    else:
        if target is None:
            raise TargetUnavailable(
                "The designated integration resource is unavailable."
            )
        _, owner, _ = _story(store, snapshot, target.incarnation.key.story)
        if (
            owner.story_id not in parent.relationships.children
            or owner.relationships.parent != parent_number
            or owner.graduation.source_id != owner_source
            or owner.delivery_target != scope.upstream
        ):
            raise ValueError("The target is not the accepted integration owner.")
    if owner.kind not in {"story", "defect"} or owner.workflow_state.terminal:
        raise ValueError("The integration owner is not an active delivery story.")
    issued = assess_issued_entry(
        store, frozen, owner.graduation, owner.story_id, design_coverage="own-document"
    )
    if issued.status != "current":
        raise TargetUnavailable(
            issued.reason or "Integration owner issuance is unavailable."
        )
    # Keep the scope pins explicit even though current issuance repeats them.
    reads = tuple(dict.fromkeys((parent_read, plan_read, *issued.reads)))
    return reads, integration_source


def _observe_ref(observe: ObserveTarget, ref: DeliveryTarget) -> FetchResult:
    observed = observe(ref)
    if not isinstance(observed, FetchResult):
        raise TargetUnavailable("The exact literal ref observation is unavailable.")
    result = FetchResult.model_validate(observed)
    if (
        result.target.repository != ref.repository
        or result.target.ref.name != ref.ref
        or result.observation is None
        or not result.evidence
    ):
        raise TargetUnavailable("The exact literal ref observation is unavailable.")
    return result


def _recover_target(
    installation: Installation,
    ports: ServicePorts,
    snapshot: Snapshot,
    request: TargetBackfillRequest,
    policy: str,
    reads: tuple[ReadExpectation, ...],
    integration_source: _IntegrationSource | None,
) -> CommandResult | None:
    local = installation.repository.tip()
    if local == snapshot:
        return None
    publisher = Publisher(installation, ports)
    try:
        operation = publisher.request(request.operation_id)
    except ReplayConflict:
        return None
    if publisher.record(local, operation) is None:
        return None
    if (
        operation.intent.kind != "core.delivery.target-backfill"
        or operation.intent.version != 1
        or operation.category != OperationCategory.NORMAL
        or operation.owner != request.owner
        or operation.policy_digest != policy
        or operation.change.read_set != reads
        or operation.intent.related_preconditions != reads
        or operation.change.writes
        or operation.guards
        or operation.pending_actions
        or len(operation.change.events) != 1
    ):
        raise ReplayConflict(
            "The retained backfill no longer matches current authority."
        )
    append = operation.change.events[0]
    if append.story != request.story or len(append.records) != 1:
        raise ReplayConflict("The retained backfill is outside the current story.")
    event = validate_envelope(append.records[0])
    fact = TargetBackfilled.model_validate_json(operation.intent.payload)
    if (
        event.type != "core.delivery.target-backfilled"
        or event.data != fact.model_dump(mode="json", exclude_none=True)
        or (fact.source, fact.target, fact.target_incarnation)
        != (request.source, request.target, request.target_incarnation)
        or fact.source_incarnation
        != (integration_source.incarnation if integration_source is not None else None)
        or bool(fact.source_absence)
        != (integration_source is not None and integration_source.requires_absence)
    ):
        raise ReplayConflict("The retained fact conflicts with the requested target.")
    published = publisher.publish(request.operation_id)
    if published.status == PublicationStatus.PUBLISHED:
        return CommandResult(
            operation_id=request.operation_id,
            local=LocalOutcome.COMPLETED,
            publication=PublicationOutcome.VERIFIED,
            evidence=("The retained target was published.",),
        )
    return CommandResult(
        operation_id=request.operation_id,
        local=(
            LocalOutcome.CONFLICT
            if published.status == PublicationStatus.CONFLICT
            else LocalOutcome.COMPLETED
        ),
        publication=PublicationOutcome.PENDING,
        evidence=(published.reason or "Target publication is pending.",),
        recovery=published.recovery_ref,
    )


def backfill_target(
    installation: Installation,
    request: TargetBackfillRequest,
    *,
    authorize: AuthorizeTarget,
    observe: ObserveTarget,
    ports: ServicePorts = ServicePorts(),
) -> CommandResult:
    """Record the authorized target. Host access is limited to observation."""

    def outcome(local, reason, publication=PublicationOutcome.NOT_APPLICABLE):
        return CommandResult(
            operation_id=request.operation_id,
            local=local,
            publication=publication,
            evidence=(reason,),
        )

    try:
        for coordinate in (request.source, request.target):
            RefIdentity(coordinate.ref)
            if coordinate.repository != installation.code_repository:
                raise ValueError("The declaration requires the anchored repository.")
        if request.source == request.target or request.owner.extension is not None:
            raise ValueError(
                "The declaration requires distinct refs and Core authority."
            )
        service = GraduationService(installation, request.owner, ports=ports)
        prepared = service.policy()
        if installation.store.planning_remote is None:
            raise TargetUnavailable("Verified shared planning authority is required.")
        snapshot = service.snapshot(prepared)
        assert prepared.policy is not None
        policy = prepared.policy.source.digest
        store = backend(installation.repository, installation.store, ports=ports)
        state, life, story_read = _story(store, snapshot, request.story)

        if authorize(request, snapshot, policy) is not True:
            return outcome(
                LocalOutcome.REFUSED, "Explicit target authority is required."
            )
        if life.delivery_target is not None:
            retained = life.target_backfill
            if (
                life.delivery_target != request.target
                or (
                    retained is not None
                    and (retained.source, retained.target_incarnation)
                    != (request.source, request.target_incarnation)
                )
                or (retained is None and request.target_incarnation is not None)
            ):
                raise ValueError("The story already declares a different target.")
            return outcome(
                LocalOutcome.COMPLETED,
                "The target is already recorded.",
                PublicationOutcome.VERIFIED,
            )
        if life.workflow_state.terminal:
            raise ValueError("A terminal story cannot acquire a delivery target.")

        own, target, managed_reads = _managed_scope(
            installation, store, snapshot, policy, request
        )
        parent_reads, integration_source = pin_target_parent(
            store, snapshot, policy, request.story, request.target, life, own, target
        )
        source_absence = ()
        if integration_source is not None and integration_source.requires_absence:
            source = _observe_ref(observe, request.source)
            assert source.observation is not None
            if source.observation.observed_commit is not None:
                raise TargetUnavailable(
                    "The reserved source ref lacks verified absence."
                )
            source_absence = source.evidence

        reads = tuple(dict.fromkeys((story_read, *managed_reads, *parent_reads)))
        recovered = _recover_target(
            installation, ports, snapshot, request, policy, reads, integration_source
        )
        if recovered is not None:
            return recovered

        result = _observe_ref(observe, request.target)
        assert result.observation is not None
        if result.observation.observed_commit is None:
            raise TargetUnavailable(
                "The literal target could not be positively observed."
            )
        fact = TargetBackfilled(
            source=request.source,
            target=request.target,
            observed_commit=result.observation.observed_commit,
            evidence=result.evidence,
            target_incarnation=request.target_incarnation,
            source_incarnation=integration_source.incarnation
            if integration_source is not None
            else None,
            source_absence=source_absence,
        )
        context = EventContext(request.operation_id, request.owner, request.at, policy)
        event = context.encode(
            request.story, "core.delivery.target-backfilled", state, fact, "target"
        )
        change = RelatedWriteSet(
            read_set=reads, events=(EventAppend(story=request.story, records=(event,)),)
        )
        operation = Operation(
            operation_id=request.operation_id,
            owner=request.owner,
            policy_digest=policy,
            category=OperationCategory.NORMAL,
            intent=FinalizationIntent(
                kind="core.delivery.target-backfill",
                version=1,
                related_preconditions=reads,
                payload=fact.model_dump_json().encode(),
            ),
            change=change,
        )

        def write_authorization(candidate, proposed):
            return WriteAuthorization(
                allowed=(candidate, proposed) == (request.owner, change)
                and authorize(request, snapshot, policy) is True,
                origin=AuthorityOrigin.REGISTERED,
            )

        return mutate(
            installation,
            operation,
            snapshot,
            ports=replace(ports, write_authorization=write_authorization),
        ).command
    except ReplayConflict as error:
        return outcome(LocalOutcome.CONFLICT, str(error), PublicationOutcome.PENDING)
    except (
        DecompositionUnavailable,
        GitCommandError,
        OSError,
        TargetUnavailable,
        UnavailableReducer,
    ) as error:
        return outcome(LocalOutcome.UNAVAILABLE, str(error))
    except ValueError as error:
        return outcome(LocalOutcome.REFUSED, str(error))

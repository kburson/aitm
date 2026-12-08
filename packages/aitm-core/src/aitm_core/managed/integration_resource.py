"""Provision the designated integration owner's shared resource during Plan."""

from dataclasses import dataclass, replace
from hashlib import sha256
from json import dumps

from aitm_core.aggregation import AggregatePlan
from aitm_core.decomposition import (
    DecompositionUnavailable,
    FrozenDecomposition,
    assess_issued_entry,
    pin_accepted_document,
    prepare_decomposition,
    prepare_plan_entry,
)
from aitm_core.events import UnavailableReducer, core_reducers, fold
from aitm_core.ext.api import CapabilitySlot
from aitm_core.ext.registry import load_extensions
from aitm_core.graduation import completed_record
from aitm_core.machine.actions import PROJECTION
from aitm_core.machine.guards import BUILTIN_GUARDS
from aitm_core.machine.obligations import HOSTED_DELIVERY, validate_profile
from aitm_core.machine.preparation import (
    BINDING_PREPARATION,
    qualified_shared_preparation,
)
from aitm_core.machine.profile import ProfileUnavailable, load_profile
from aitm_core.managed.incarnations import ManagedConflict, _View
from aitm_core.managed.provision import (
    ProvisioningService,
    ProvisionRequest,
    ProvisionResult,
)
from aitm_core.models.common import LocalOutcome
from aitm_core.models.lifecycle import LifecycleState
from aitm_core.models.operations import ReadExpectation, story_event_path
from aitm_core.rules.trips import current_attempt
from aitm_core.services import backend, preflight_policy
from aitm_core.store.backend import Backend, Snapshot
from aitm_core.store.objects import GitCommandError

INTEGRATION_RESOURCE = CapabilitySlot(
    id="core.dev.prepare-integration-resource",
    version=1,
    kind="action",
    placements=("action",),
    execution="requested",
)

WORKFLOW_BUILTINS = (
    *BUILTIN_GUARDS,
    BINDING_PREPARATION,
    INTEGRATION_RESOURCE,
    PROJECTION,
)


@dataclass(frozen=True, slots=True)
class IntegrationResourceRequest:
    provisioning: ProvisioningService
    provision: ProvisionRequest
    epic: int
    plan_digest: str


ResourceResult = ProvisionResult


def _story(store: Backend, snapshot: Snapshot, number: int):
    path = story_event_path(number)
    raw = store.read(snapshot, (path,))[path]
    if not raw:
        raise DecompositionUnavailable(f"Story {number} is unavailable.")
    state = fold(raw.splitlines(keepends=True), core_reducers())
    life = state.domains.get("lifecycle")
    if state.story_id != number or not isinstance(life, LifecycleState):
        raise ValueError(f"The pinned stream does not identify story {number}.")
    return state, life, ReadExpectation(path=path, digest=sha256(raw).hexdigest())


def _component_reads(
    request: IntegrationResourceRequest,
    store: Backend,
    frozen: FrozenDecomposition,
    scope: AggregatePlan,
    epic: LifecycleState,
    owner: LifecycleState,
    blocker: LifecycleState,
) -> tuple[ReadExpectation, ...] | None:
    prefix, _, key = blocker.graduation.source_id.partition(":")
    if (
        blocker.story_id not in epic.relationships.children
        or blocker.relationships.parent != epic.story_id
        or owner.story_id not in blocker.relationships.blocking
        or prefix != str(epic.story_id)
        or key not in frozen.entry(scope.integration_owner).dependencies
        or key in scope.scope_resolutions
        or blocker.kind not in {"story", "defect"}
    ):
        return None

    proof = assess_issued_entry(
        store,
        frozen,
        blocker.graduation,
        blocker.story_id,
        design_coverage="own-document",
    )
    if proof.status != "current":
        return None
    target = blocker.delivery_target
    if target is None:
        entry = prepare_plan_entry(frozen, key)
        issued = completed_record(
            request.provisioning.managed.repo, frozen.snapshot, entry
        )
        target = issued.intent.delivery_target if issued is not None else None
    if target != request.provision.incarnation.source:
        return None
    return proof.reads


def prepare_integration_resource(request: IntegrationResourceRequest) -> ResourceResult:
    """Admit branch and draft provisioning without starting a transition or attempt.

    A published send token survives scope drift. C83 must positively reconcile
    that exact dispatch before a fresh Plan admission can send the claim again.
    """
    service, provision = request.provisioning, request.provision
    installation = service.managed.installation
    resource = provision.incarnation
    try:
        if (
            provision.custody.kind != "provisioning"
            or provision.preparation is not None
        ):
            raise ValueError(
                "Plan resource provisioning requires pre-attempt custody and scope."
            )
        prepared = preflight_policy(installation)
        policy = prepared.policy
        if (
            prepared.outcome != LocalOutcome.COMPLETED
            or policy is None
            or policy.writes_fenced
            or not qualified_shared_preparation(prepared.views)
        ):
            raise DecompositionUnavailable(
                "Current shared Plan authority is unavailable."
            )
        profile = load_profile(policy)
        registry = load_extensions(policy, builtins=WORKFLOW_BUILTINS)
        validation = validate_profile(profile, registry, HOSTED_DELIVERY)
        if not validation.available:
            problems = ", ".join(
                f"{problem.location}: {problem.code}" for problem in validation.problems
            )
            reason = f"The committed workflow does not qualify the Plan resource action: {problems}."
            return ProvisionResult("pending" if validation.valid else "refused", reason)
        snapshot = service.managed.repo.read_tree(
            prepared.views.planning.observed_commit
        )
        store = backend(service.managed.repo, installation.store)
        state, owner, owner_read = _story(store, snapshot, resource.key.story)
        workflow = owner.workflow_state
        plan_state = profile.lifecycle.reopen_plan
        if (
            profile.contract != HOSTED_DELIVERY.id
            or workflow.workflow_id != profile.id
            or workflow.revision != profile.source.digest
            or workflow.state_id != plan_state
            or workflow.terminal
            or current_attempt(state) is not None
            or not any(
                phase.id == plan_state and INTEGRATION_RESOURCE.id in phase.action
                for phase in profile.states
            )
            or not any(
                edge.source == plan_state
                and edge.target == HOSTED_DELIVERY.implementation
                and edge.operation == HOSTED_DELIVERY.start
                for edge in profile.ordinary_edges
            )
        ):
            raise ValueError(
                "The story is outside the current configured Plan resource action."
            )
        if (
            owner.kind not in {"story", "defect"}
            or owner.relationships.parent != request.epic
        ):
            raise ValueError(
                "The story is outside the requested integration ownership."
            )
        _, epic, _ = _story(store, snapshot, request.epic)
        if owner.story_id not in epic.relationships.children:
            raise ValueError("The integration owner relationship is not reciprocal.")

        frozen = prepare_decomposition(
            store,
            snapshot,
            request.epic,
            request.plan_digest,
            policy.source.digest,
        )
        accepted = epic.accepted_documents["plan"]
        raw = store.read(snapshot, (accepted.path,))[accepted.path]
        header, _ = pin_accepted_document(epic.story_id, accepted, raw)
        scope = AggregatePlan.model_validate_json(dumps(header.get("aggregation", {})))
        key = scope.integration_owner
        if (
            key is None
            or key in scope.scope_resolutions
            or owner.graduation.source_id != f"{epic.story_id}:{key}"
            or scope.upstream != resource.target
            or owner.delivery_target != scope.upstream
        ):
            raise ValueError(
                "The accepted Plan does not authorize this owner and upstream."
            )
        issued = assess_issued_entry(
            store,
            frozen,
            owner.graduation,
            owner.story_id,
            design_coverage="own-document",
        )
        if issued.status != "current":
            raise DecompositionUnavailable(
                issued.reason or "Current owner issuance is unavailable."
            )

        view = _View(snapshot, policy.source.digest, profile.source.digest)
        reservation = service.managed._read(view, resource.key)
        if reservation is not None and (
            reservation.incarnation != resource
            or reservation.custody != provision.custody
        ):
            raise ValueError(
                "The request conflicts with the current integration reservation or custody."
            )

        reads = [*provision.preconditions, owner_read, *frozen.reads, *issued.reads]
        for number in owner.relationships.blocked_by:
            _, blocker, read = _story(store, snapshot, number)
            reads.append(read)
            if (
                blocker.transitions
                and blocker.transitions[-1].disposition == "delivered"
            ):
                continue
            component = _component_reads(
                request, store, frozen, scope, epic, owner, blocker
            )
            if component is None:
                raise DecompositionUnavailable(
                    f"Provisioning prerequisite {number} is unresolved."
                )
            reads.extend(component)

        return service.provision(
            replace(
                provision,
                preconditions=tuple(dict.fromkeys(reads)),
                workflow_digest=profile.source.digest,
            )
        )
    except (
        DecompositionUnavailable,
        ManagedConflict,
        ProfileUnavailable,
        UnavailableReducer,
        GitCommandError,
        OSError,
    ) as error:
        return ProvisionResult("pending", str(error))
    except ValueError as error:
        return ProvisionResult("refused", str(error))

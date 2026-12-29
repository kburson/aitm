"""Provider-neutral input and result types for configured transition guards."""

from dataclasses import dataclass
from typing import Literal, Protocol

from aitm_core.ext.api import CapabilityScope, CapabilitySlot
from aitm_core.machine.housekeeping import CHECKS
from aitm_core.machine.obligations import HOSTED_DELIVERY
from aitm_core.machine.profile import (
    CHILDREN_READY,
    RECOVERY_CHECKPOINT_GUARD,
    WorkflowEdge,
)
from aitm_core.models.attempts import SourceSnapshot
from aitm_core.models.config import DeliveryTarget
from aitm_core.models.evidence import (
    CandidateAdmissionEvidence,
    ComposedSourceReceipt,
    LocalCandidateAdmissionEvidence,
    LocalDeliveryPhaseUse,
    SourceCommitEvidence,
)
from aitm_core.models.lifecycle import LifecycleState
from aitm_core.models.operations import ReadExpectation, story_event_path
from aitm_core.models.source_review import DeliverableReviewQualification
from aitm_core.store.backend import Blobs, Snapshot

type GuardStatus = Literal["pass", "blocked", "unavailable"]
type GuardPhase = Literal["onExit", "prepare", "edge", "onEnter"]


CORE_GUARDS = (
    "core.story.identity-recorded",
    "core.story.description-complete",
    "core.design.accepted-current",
    "core.refine.complete",
    "core.plan.admission-ready",
    "core.plan.capacity-current",
    HOSTED_DELIVERY.pickup_guard,
    HOSTED_DELIVERY.binding_guard,
    HOSTED_DELIVERY.candidate_guard,
    HOSTED_DELIVERY.rework_guard,
    HOSTED_DELIVERY.closeout_guard,
    HOSTED_DELIVERY.terminal_guard,
    HOSTED_DELIVERY.delivered_guard,
)
SPIKE_REGISTRATION = "core.dev.deliverable-registered"


BUILTIN_GUARDS = tuple(
    CapabilitySlot(id=rule, version=1, kind="guard", placements=("onEnter", "onExit"))
    for rule in (*CORE_GUARDS, *CHECKS)
) + (
    CapabilitySlot(id=CHILDREN_READY, version=1, kind="guard", placements=("onExit",)),
    CapabilitySlot(
        id=RECOVERY_CHECKPOINT_GUARD,
        version=1,
        kind="guard",
        placements=("onExit",),
        scope=CapabilityScope(story_kinds=("story", "defect")),
    ),
    CapabilitySlot(
        id=SPIKE_REGISTRATION,
        version=1,
        kind="guard",
        placements=("onExit",),
        scope=CapabilityScope(story_kinds=("spike",), state_ids=("dev",)),
    ),
)


@dataclass(frozen=True, slots=True)
class ImplementationBinding:
    """Qualified preparation observation tied to one literal route and planning snapshot."""

    snapshot: Snapshot
    story: int
    identity: str
    generation: int
    branch: str
    source: SourceSnapshot
    target: DeliveryTarget
    attempt: str


@dataclass(frozen=True, slots=True)
class GuardDecision:
    status: GuardStatus
    code: str
    reason: str | None = None
    reads: tuple[ReadExpectation, ...] = ()
    plan_generation: int | None = None
    source: SourceSnapshot | None = None
    binding: ImplementationBinding | None = None
    source_commits: SourceCommitEvidence | None = None
    candidate_admission: CandidateAdmissionEvidence | None = None
    local_candidate_admission: LocalCandidateAdmissionEvidence | None = None
    local_delivery_phase: LocalDeliveryPhaseUse | None = None
    deliverable: DeliverableReviewQualification | None = None
    composed_source: ComposedSourceReceipt | None = None


@dataclass(frozen=True, slots=True)
class GuardCall:
    identifier: str
    version: int
    phase: GuardPhase
    snapshot: Snapshot
    story: LifecycleState
    edge: WorkflowEdge
    blobs: Blobs
    policy_digest: str
    child_ready_state: str | None = None
    workflow_id: str | None = None
    workflow_revision: str | None = None


class KindRequirements(Protocol):
    def __call__(self, request: GuardCall) -> GuardDecision: ...


class StoryExitGuards(Protocol):
    def __call__(self, request: GuardCall) -> GuardDecision: ...


class ImplementationBindingPort(Protocol):
    def __call__(self, request: GuardCall) -> ImplementationBinding | None: ...


def _design(call: GuardCall) -> GuardDecision:
    from aitm_core.documents import canonicalize
    from aitm_core.models.documents import DocumentSchema

    if call.story.kind == "defect":
        from aitm_core.design_basis import defect_hold, design_directory

        prefix = design_directory(call.story.story_id) + "/"
        hold = defect_hold(
            call.story,
            artifact=any(
                k.startswith(prefix) and v is not None for k, v in call.blobs.items()
            ),
        )
        return GuardDecision(
            "blocked" if hold else "pass", "defect-design-exemption", hold
        )
    design = call.story.accepted_documents.get("design")
    raw = call.blobs.get(design.path) if design is not None else None
    current = (
        design is not None
        and raw is not None
        and design.policy_digest == call.policy_digest
        and canonicalize(raw, DocumentSchema()).canonical_sha256
        == design.canonical_digest
    )
    return GuardDecision("pass" if current else "blocked", "design-acceptance")


def _refinement(call: GuardCall, leaf_hours: float) -> GuardDecision:
    return _refined(call.story, leaf_hours)


def _refined(story: LifecycleState, leaf_hours: float) -> GuardDecision:
    estimate = story.estimates.get("refine")
    current = (
        estimate is not None
        and estimate.agent_hours > 0
        and bool(estimate.size.strip())
        and estimate.priority in {"P0", "P1", "P2", "P3"}
        and (story.kind == "epic" or estimate.agent_hours <= leaf_hours)
    )
    return GuardDecision("pass" if current else "blocked", "refinement")


def _children_ready(call: GuardCall, leaf_hours: float) -> GuardDecision:
    from aitm_core.aggregation import pin_aggregate_scope

    if call.phase != "onExit":
        return GuardDecision("unavailable", "child-readiness-placement")
    if call.story.kind != "epic":
        return GuardDecision("pass", "child-readiness-inapplicable")
    parent = call.story.workflow_state
    if (
        not call.child_ready_state
        or parent.workflow_id != call.workflow_id
        or parent.revision != call.workflow_revision
    ):
        return GuardDecision("unavailable", "child-readiness-profile")
    try:
        pinned = pin_aggregate_scope(call)
    except ValueError:
        return GuardDecision("blocked", "child-readiness-invalid-evidence")
    if isinstance(pinned, GuardDecision):
        return pinned
    for key, child in pinned.children.items():
        life = child.life
        state = life.workflow_state
        if (
            state.terminal
            or state.workflow_id != call.workflow_id
            or state.revision != call.workflow_revision
            or state.state_id != call.child_ready_state
            or life.description is None
            or life.description.scope != pinned.entries[key].description.scope
            or _refined(life, leaf_hours).status != "pass"
        ):
            return GuardDecision(
                "blocked", "child-not-ready", str(life.story_id), reads=pinned.reads
            )
    return GuardDecision("pass", "children-ready", reads=pinned.reads)


def core_guard(
    call: GuardCall,
    *,
    leaf_hours: float,
    kind_requirements: KindRequirements | None,
    story_exit_guards: StoryExitGuards | None,
    planning_capacity: KindRequirements | None = None,
    implementation_binding: ImplementationBindingPort | None = None,
) -> GuardDecision:
    """Evaluate the locally available facts and hold missing qualified providers."""

    def checked(ok: bool, code: str) -> GuardDecision:
        return GuardDecision("pass" if ok else "blocked", code)

    story = call.story
    if call.identifier == CHILDREN_READY:
        return _children_ready(call, leaf_hours)
    if call.identifier == RECOVERY_CHECKPOINT_GUARD:
        return GuardDecision("unavailable", "recovery-authority-producer-unavailable")
    match call.identifier:
        case "core.story.identity-recorded":
            return checked(bool(story.graduation.issue.strip()), "story-identity")
        case "core.story.description-complete":
            fact = story.description
            return checked(
                fact is not None
                and all(
                    value.strip()
                    for value in (
                        fact.title,
                        fact.actor,
                        fact.want,
                        fact.so_that,
                        fact.scope,
                    )
                ),
                "description",
            )
        case "core.design.accepted-current":
            return _design(call)
        case "core.refine.complete":
            return _refinement(call, leaf_hours)
        case "core.plan.admission-ready":
            for check in (
                _design(call),
                _refinement(call, leaf_hours),
                _dependencies(call),
            ):
                if check.status != "pass":
                    return check
            if kind_requirements is not None:
                return kind_requirements(call)
        case "core.plan.capacity-current":
            if planning_capacity is not None:
                return planning_capacity(call)
        case "core.plan.pickup-basis-current":
            if kind_requirements is not None:
                return kind_requirements(call)
        case "core.dev.binding-ready":
            if implementation_binding is not None:
                proof = implementation_binding(call)
                if proof is not None:
                    return GuardDecision(
                        "pass", "qualified-implementation-binding", binding=proof
                    )
        case _:
            if story_exit_guards is not None:
                return story_exit_guards(call)
    return GuardDecision(
        "unavailable", "qualified-provider-unavailable", call.identifier
    )


def _dependencies(call: GuardCall) -> GuardDecision:
    from aitm_core.events import core_reducers, fold

    for number in call.story.relationships.blocked_by:
        raw = call.blobs.get(story_event_path(number))
        if not raw:
            return GuardDecision(
                "unavailable", "dependency-evidence-missing", str(number)
            )
        state = fold(raw.splitlines(keepends=True), core_reducers())
        lifecycle = state.domains.get("lifecycle")
        if state.story_id != number or not isinstance(lifecycle, LifecycleState):
            raise ValueError("dependency history identifies another story")
        if (
            not lifecycle.transitions
            or lifecycle.transitions[-1].disposition != "delivered"
        ):
            return GuardDecision(
                "blocked", "dependency-delivery-unverified", str(number)
            )
    return GuardDecision("pass", "dependencies-delivered")

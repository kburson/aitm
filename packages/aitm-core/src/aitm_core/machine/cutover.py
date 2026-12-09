"""Reconcile a pinned story across committed workflow revisions without host effects."""

from dataclasses import dataclass
from hashlib import sha256
from typing import Literal

import rfc8785
from pydantic import Field

from aitm_core.delivery.proofs import VerifiedDeliveryProof
from aitm_core.delivery.record import delivery_proof_path, read_delivery_proof
from aitm_core.events import StoryState, core_reducers, fold
from aitm_core.machine.guards import GuardCall, ImplementationBinding, core_guard
from aitm_core.machine.obligations import HOSTED_DELIVERY
from aitm_core.machine.profile import WorkflowEdge, WorkflowProfile
from aitm_core.managed.incarnations import Incarnation, IncarnationRecord
from aitm_core.models.attempts import AttemptRecord, SourceSnapshot
from aitm_core.models.evidence import GuardEvaluated
from aitm_core.models.lifecycle import (
    LifecycleFact,
    LifecycleState,
    WorkflowObservation,
)
from aitm_core.models.operations import story_event_path
from aitm_core.rules.trips import current_attempt, facts
from aitm_core.store.backend import Blobs, Snapshot

type CutoverStatus = Literal["retained", "mapped", "recovery", "closeout", "held"]


@dataclass(frozen=True, slots=True)
class ObservedResource:
    """Current qualified host observation of a durable managed resource."""

    incarnation: Incarnation
    owner: str
    draft: str | None = None


@dataclass(frozen=True, slots=True)
class CutoverRequest:
    snapshot: Snapshot
    story: int
    source: WorkflowProfile
    current: WorkflowProfile
    policy_digest: str
    blobs: Blobs
    state_mappings: tuple[tuple[str, str], ...] = ()
    binding: ImplementationBinding | None = None
    resource: IncarnationRecord | None = None
    resource_observation: ObservedResource | None = None
    pending_host_effects: tuple[str, ...] = ()
    review_guard: GuardEvaluated | None = None
    current_candidate: SourceSnapshot | None = None


class CutoverResult(LifecycleFact):
    schema_version: Literal["aitm.workflow-cutover/v1"] = Field(
        default="aitm.workflow-cutover/v1", alias="schema"
    )
    story: int
    planning_revision: str
    history_digest: str
    policy_digest: str
    current_revision: str
    source: WorkflowObservation
    state: WorkflowObservation
    status: CutoverStatus
    reason: str
    next_state: WorkflowObservation | None = None
    retained_disposition: str | None = None
    plan_digest: str | None = None
    estimate_digests: dict[str, str]
    recheck_at_pickup: bool
    attempt: AttemptRecord | None = None
    resource_eligible_at_pickup: str | None = None
    verification_required: bool = False
    verified_delivery: VerifiedDeliveryProof | None = None

    @property
    def digest(self) -> str:
        return sha256(
            rfc8785.dumps(self.model_dump(mode="json", by_alias=True))
        ).hexdigest()


def _observe(profile: WorkflowProfile, state_id: str) -> WorkflowObservation | None:
    return next(
        (
            WorkflowObservation(
                workflow_id=profile.id,
                revision=profile.source.digest,
                state_id=state.id,
                label=state.label,
                terminal=state.id == profile.lifecycle.terminal,
            )
            for state in profile.states
            if state.id == state_id
        ),
        None,
    )


def _design_is_current(
    request: CutoverRequest, life: LifecycleState, target: str
) -> bool:
    call = GuardCall(
        "core.design.accepted-current",
        1,
        "onExit",
        request.snapshot,
        life,
        WorkflowEdge.model_validate(
            {"from": request.current.recovery.design_rework, "to": target}
        ),
        request.blobs,
        request.policy_digest,
    )
    try:
        decision = core_guard(
            call, leaf_hours=4, kind_requirements=None, story_exit_guards=None
        )
    except ValueError:
        return False
    return decision.status == "pass"


def _resource(
    request: CutoverRequest, life: LifecycleState
) -> tuple[str | None, str | None]:
    record, observed = request.resource, request.resource_observation
    if record is None and observed is None:
        return None, None
    if record is not None and any(
        claim is not None and claim.state == "sent"
        for claim in (record.branch, record.draft)
    ):
        return None, "pending-host-effects"
    if record is None or observed is None or request.blobs.get(record.path) is None:
        return None, "managed-resource-reconciliation"
    try:
        retained = IncarnationRecord.model_validate_json(request.blobs[record.path])
    except ValueError:
        return None, "managed-resource-reconciliation"
    identity = record.incarnation
    draft = record.draft.proof.result if record.draft and record.draft.proof else None
    if (
        retained != record
        or identity != observed.incarnation
        or identity.key.story != request.story
        or identity.target != life.delivery_target
        or record.custody.principal != observed.owner
        or record.settled_branch_proof is None
        or (record.draft is not None and record.draft.state != "settled")
        or draft != observed.draft
    ):
        return None, "managed-resource-reconciliation"
    return identity.identity, None


def _binding_is_current(
    request: CutoverRequest, life: LifecycleState, attempt: AttemptRecord | None
) -> bool:
    binding = request.binding
    if (
        attempt is None
        or attempt.closed
        or binding is None
        or binding.snapshot != request.snapshot
        or binding.story != request.story
        or binding.attempt != attempt.started.attempt
        or binding.generation != attempt.generation
        or binding.identity != attempt.binding
        or binding.source != attempt.source
        or binding.target != life.delivery_target
    ):
        return False
    resource = request.resource
    return resource is None or (
        resource.incarnation.source.ref == binding.branch
        and resource.custody.attempt == binding.attempt
    )


def _review_is_current(
    request: CutoverRequest, attempt: AttemptRecord | None, target: WorkflowObservation
) -> bool:
    guard = request.review_guard
    evidence = guard.candidate_admission if guard else None
    binding = request.binding
    return (
        guard is not None
        and guard.ok
        and guard.mode == "enforce"
        and guard.slot == "onEnter"
        and guard.guard == HOSTED_DELIVERY.candidate_guard
        and guard.workflow == target
        and guard.policy_digest == request.policy_digest
        and evidence is not None
        and attempt is not None
        and binding is not None
        and (evidence.attempt, evidence.generation)
        == (attempt.started.attempt, attempt.generation)
        and evidence.candidate.source == request.current_candidate
        and (evidence.repository, evidence.target)
        == (binding.target.repository, binding.target.ref)
        and (
            request.resource is None
            or evidence.base == request.resource.incarnation.target_base
        )
    )


def _delivery(
    request: CutoverRequest,
    life: LifecycleState,
    folded: StoryState,
    attempt: AttemptRecord | None,
) -> tuple[VerifiedDeliveryProof | None, bool]:
    if attempt is None:
        return None, False
    scope = attempt.started.attempt, attempt.generation
    claims = tuple(
        row
        for row in facts(folded, "core.delivery.admitted")
        if (row.attempt, row.generation) == scope
    )
    outcomes = tuple(
        row
        for row in facts(folded, "core.delivery.verified")
        if (row.attempt, row.generation) == scope
    )
    if not claims and not outcomes:
        return None, False
    if len(claims) > 1 or len(outcomes) != 1:
        return None, True
    result = outcomes[0]
    if claims and (claims[0].target, claims[0].result) != (
        result.target,
        result.result_ref,
    ):
        return None, True
    raw = request.blobs.get(delivery_proof_path(request.story, result.result_digest))
    proof = read_delivery_proof(raw, result)
    if (
        proof is None
        or proof.review.story != request.story
        or proof.target != life.delivery_target
    ):
        return None, True
    return proof, False


def reconcile_workflow_revision(request: CutoverRequest) -> CutoverResult:
    """Produce a typed decision from the unchanged history and qualified observations."""
    raw = request.blobs.get(story_event_path(request.story))
    if raw is None:
        raise ValueError("The pinned story stream is unavailable.")
    folded = fold(raw.splitlines(keepends=True), core_reducers())
    life = folded.domains.get("lifecycle")
    if not isinstance(life, LifecycleState) or life.story_id != request.story:
        raise ValueError("The pinned stream does not identify the requested story.")
    source = life.workflow_state
    attempt = current_attempt(folded)
    plan = life.accepted_documents.get("plan")
    resource, resource_hold = _resource(request, life)

    def decision(
        status: CutoverStatus,
        reason: str,
        destination: WorkflowObservation = source,
        *,
        next_state: WorkflowObservation | None = None,
        verification: bool = False,
        delivered: VerifiedDeliveryProof | None = None,
    ) -> CutoverResult:
        return CutoverResult(
            story=request.story,
            planning_revision=request.snapshot.revision,
            history_digest=sha256(raw).hexdigest(),
            policy_digest=request.policy_digest,
            current_revision=request.current.source.digest,
            source=source,
            state=destination,
            status=status,
            reason=reason,
            next_state=next_state,
            retained_disposition=life.transitions[-1].disposition
            if life.transitions
            else None,
            plan_digest=plan.canonical_digest if plan else None,
            estimate_digests={
                phase: sha256(rfc8785.dumps(fact.model_dump(mode="json"))).hexdigest()
                for phase, fact in sorted(life.estimates.items())
            },
            recheck_at_pickup=bool(plan or life.estimates),
            attempt=attempt,
            resource_eligible_at_pickup=resource if status != "held" else None,
            verification_required=verification,
            verified_delivery=delivered,
        )

    prior = _observe(request.source, source.state_id)
    if prior is None or (source.workflow_id, source.revision, source.terminal) != (
        prior.workflow_id,
        prior.revision,
        prior.terminal,
    ):
        return decision("held", "unknown-or-unanchored-source-state")
    if request.pending_host_effects:
        return decision("held", "pending-host-effects")
    if resource_hold is not None:
        return decision("held", resource_hold)
    if source.terminal:
        return decision("retained", "preserved-terminal-history")

    proof, delivery_hold = _delivery(request, life, folded, attempt)
    if delivery_hold:
        return decision("held", "verified-delivery-reconciliation")
    mappings = dict(request.state_mappings)
    if len(mappings) != len(request.state_mappings):
        return decision("held", "ambiguous-workflow-mapping")
    dev = request.current.recovery.implementation_rework
    state = source.state_id
    target_id = mappings.get(state, dev if state in {"develop", "test"} else state)
    review = _observe(request.current, mappings.get("review", "review"))
    if proof is not None:
        if review is None or review.terminal:
            return decision("held", "no-review-closeout-state")
        return decision(
            "closeout", "resume-exact-verified-delivery", review, delivered=proof
        )

    target = _observe(request.current, target_id)
    if target is None or target.terminal:
        return decision("held", "missing-workflow-mapping")
    design = _observe(request.current, request.current.recovery.design_rework)
    if state == "backlog":
        if design is None or not any(
            edge.source == target.state_id and edge.target == design.state_id
            for edge in request.current.ordinary_edges
        ):
            return decision("held", "missing-backlog-design-transition")
        return decision(
            "mapped", "normal-design-entry-remains-due", target, next_state=design
        )
    if state in {"refine", "ready-for-plan", "ready-for-planning", "plan"}:
        if _design_is_current(request, life, target_id):
            return decision("mapped", "current-design-acceptance", target)
        if design is None or design.terminal:
            return decision("held", "no-design-recovery-state")
        return decision("recovery", "design-acceptance-requires-recovery", design)
    if state in {"develop", "dev", "test", "review"}:
        if not _binding_is_current(request, life, attempt):
            return decision("held", "implementation-binding-reconciliation")
        proved = (
            review is not None
            and not review.terminal
            and _review_is_current(request, attempt, review)
        )
        if state != "review" or proved:
            return decision(
                "mapped",
                "implementation-history-retained",
                target,
                verification=not proved,
            )
        recovery = _observe(request.current, dev)
        if recovery is not None and not recovery.terminal:
            return decision(
                "recovery",
                "current-review-entry-proof-required",
                recovery,
                verification=True,
            )
    if state == "design":
        return decision("mapped", "normal-design-guard-remains-due", target)
    return decision("held", "unknown-workflow-state-mapping")

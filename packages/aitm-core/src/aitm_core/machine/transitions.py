"""Resolve and record a configured transition against one pinned read set."""

from collections.abc import Callable
from dataclasses import dataclass, replace
from datetime import datetime
from hashlib import sha256
from json import dumps
from types import MappingProxyType
from typing import Literal

from pydantic import BaseModel

from aitm_core.events import StoryState, UnavailableReducer, core_reducers, fold
from aitm_core.ext.api import DirectiveRegistration
from aitm_core.ext.registry import Registry
from aitm_core.machine.guards import (
    BUILTIN_GUARDS,
    SPIKE_REGISTRATION,
    GuardCall,
    GuardDecision,
    GuardPhase,
    ImplementationBinding,
)
from aitm_core.machine.kinds import kind_requirements
from aitm_core.machine.obligations import (
    HOSTED_DELIVERY,
    DeliveryContract,
    validate_profile,
)
from aitm_core.machine.preparation import (
    BINDING_PREPARATION,
    PreparationAction,
    PreparationIntent,
    PreparationPin,
    PreparationPort,
    PreparationReceipt,
    PreparationRequest,
    PreparationScope,
    prepare_transition,
)
from aitm_core.machine.profile import WorkflowEdge, WorkflowProfile
from aitm_core.models.attempts import (
    AttemptStarted,
    AttemptState,
    BindingPurpose,
    ClockChanged,
    SourceSnapshot,
)
from aitm_core.models.binding import Binding
from aitm_core.models.common import CommandResult, LocalOutcome, PublicationOutcome
from aitm_core.models.events import EventEnvelope, validate_envelope
from aitm_core.models.evidence import GuardEvaluated
from aitm_core.models.lifecycle import LifecycleState, StateChange, WorkflowObservation
from aitm_core.models.lifecycle import WorkflowEdge as RecordedEdge
from aitm_core.models.operations import (
    EventAppend,
    FinalizationIntent,
    Operation,
    OperationCategory,
    OperationOwner,
    PreflightOutcome,
    ReadExpectation,
    RelatedWriteSet,
    story_event_path,
)
from aitm_core.reducers.evidence import qualify_deliverable_holder
from aitm_core.services import (
    INSTALLED_ATTEMPT_PREFLIGHT,
    ServicePorts,
    UnavailablePort,
)
from aitm_core.store.backend import (
    Backend,
    OperationContext,
    OperationResult,
    Snapshot,
    _preflight,
)

TRANSITION_INTENT = "state.transition"
type GuardMode = Literal["enforce", "advisory"]
type Direction = Literal["forward", "rework"]
type Phase = Callable[[], CommandResult | None]


@dataclass(frozen=True, slots=True)
class TransitionRequest:
    story: int
    operation_id: str
    owner: OperationOwner
    at: str
    backend: Backend
    profile: WorkflowProfile
    registry: Registry
    policy_digest: str
    mode: GuardMode
    guard: Callable[[GuardCall], GuardDecision]
    allowance_millis: int
    contract: DeliveryContract = HOSTED_DELIVERY
    direction: Direction = "forward"
    target: str | None = None
    reason: str | None = None
    source: SourceSnapshot | None = None
    binding_ref: str | None = None
    binding_attempt: str | None = None
    deliverable_binding: Binding | None = None
    deliverable_authority: tuple[str, str] | None = None
    latest_snapshot: Callable[[], Snapshot] | None = None
    before_sync: Phase | None = None
    sync: Phase | None = None
    transact: Callable[[Operation, Snapshot], OperationResult] | None = None
    preparation: PreparationPort | None = None
    preparation_preflight: Phase | None = None
    preparation_snapshot: Callable[[], Snapshot] | None = None
    local_pickup: Callable[[GuardCall], GuardDecision] | None = None
    housekeeping_ports: object | None = None
    housekeeping_installation: object | None = None


@dataclass(frozen=True, slots=True)
class TransitionExplanation:
    snapshot: Snapshot
    source: str | None = None
    target: str | None = None
    operation: str | None = None
    guards: tuple[GuardEvaluated, ...] = ()
    outcome: LocalOutcome = LocalOutcome.COMPLETED
    reason: str | None = None
    pending_actions: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class _Evaluation:
    details: TransitionExplanation
    edge: WorkflowEdge | None = None
    operation: Operation | None = None
    preparation: PreparationIntent | None = None
    local_pickup_refusal: str | None = None


@dataclass(frozen=True, slots=True)
class _LocalPickupHold:
    phase: GuardPhase
    decision: GuardDecision

    @property
    def reason(self) -> str:
        return (
            f"{self.decision.code}. {self.decision.reason}"
            if self.decision.reason
            else self.decision.code
        )


def _read(request: TransitionRequest, snapshot: Snapshot):
    path = story_event_path(request.story)
    raw = request.backend.read(snapshot, (path,))[path]
    if not raw:
        raise ValueError("story history is missing")
    state = fold(raw.splitlines(keepends=True), core_reducers())
    lifecycle = state.domains.get("lifecycle")
    if state.story_id != request.story or not isinstance(lifecycle, LifecycleState):
        raise ValueError("story lifecycle is invalid")
    return path, raw, state, lifecycle


def _snapshot(request: TransitionRequest) -> Snapshot:
    return (request.latest_snapshot or request.backend.snapshot)()


def _find_edge(request: TransitionRequest, current: str) -> WorkflowEdge | None:
    edges = (
        request.profile.ordinary_edges
        if request.direction == "forward"
        else (edge for edge in request.profile.transitions if edge.kind == "rework")
    )
    eligible = [
        edge
        for edge in edges
        if edge.source == current
        and (request.target is None or edge.target == request.target)
    ]
    return eligible[0] if len(eligible) == 1 else None


def _local_start(request, lifecycle, edge) -> bool:
    return (
        request.local_pickup is not None
        and request.direction == "forward"
        and edge.kind == "normal"
        and edge.operation == HOSTED_DELIVERY.start
        and lifecycle.kind in ("story", "defect")
        and lifecycle.graduation.source_kind != "plan-entry"
    )


def _local_preparation(request, lifecycle, edge, slot) -> bool:
    return slot == BINDING_PREPARATION and _local_start(request, lifecycle, edge)


def _local_binding_slot(request, lifecycle, edge, slot, phase) -> bool:
    return (
        phase == "onEnter"
        and slot is not None
        and slot.id == HOSTED_DELIVERY.binding_guard
        and slot in BUILTIN_GUARDS
        and _local_start(request, lifecycle, edge)
    )


def _preparation_actions(request, lifecycle, edge):
    lane = kind_requirements(lifecycle.kind, "implementation")
    actions = []
    for identifier in edge.prepare:
        if (
            identifier == BINDING_PREPARATION.id
            and lane.binding != BindingPurpose.IMPLEMENTATION
        ):
            continue
        slot = request.registry.resolve(identifier).registration
        if slot is None:
            # Retain unavailable slots so the ordinary explanation can name them.
            return None
        if slot.scope.story_kinds and lifecycle.kind not in slot.scope.story_kinds:
            continue
        if not _local_preparation(request, lifecycle, edge, slot):
            actions.append(
                PreparationAction(identifier=identifier, version=slot.version)
            )
    return tuple(actions)


def current_deliverable_binding(request: TransitionRequest, state) -> bool:
    lease = request.deliverable_binding
    return (
        isinstance(lease, Binding)
        and (
            lease.identity,
            lease.generation,
            lease.session,
            lease.attempt,
            lease.source,
        )
        == (
            request.owner.binding,
            request.owner.generation,
            request.owner.actor.session,
            request.binding_attempt,
            request.source,
        )
        and state.story_id == request.story
        and request.binding_ref is None
        and request.deliverable_authority is not None
        and qualify_deliverable_holder(
            state,
            lease,
            authority_store=request.deliverable_authority[0],
            authority_ref=request.deliverable_authority[1],
        )
    )


def _spike_jit_current(request, state, lifecycle, raw) -> bool:
    from aitm_core.jit import Baseline, Coverage, assess_jit

    lease = request.deliverable_binding
    plan = lifecycle.accepted_documents.get("plan")
    jit = lifecycle.jit
    if (
        lease is None
        or plan is None
        or jit is None
        or jit.outcome != "accepted"
        or jit.baseline_snapshot is None
        or jit.attempt_generation is None
        or jit.baseline_kind != "deliverable"
        or not current_deliverable_binding(request, state)
    ):
        return False
    latest = next(
        (
            event
            for line in reversed(raw.splitlines())
            if (event := validate_envelope(line)).type == "core.jit.recorded"
        ),
        None,
    )
    return (
        latest is not None
        and latest.policy_digest == request.policy_digest
        and bool(
            assess_jit(
                Coverage(
                    baseline=Baseline(
                        kind=jit.baseline_kind, snapshot=jit.baseline_snapshot
                    ),
                    plan_digest=jit.plan_digest,
                    plan_generation=jit.plan_generation,
                    attempt=jit.attempt,
                    attempt_generation=jit.attempt_generation,
                    paths=jit.coverage_paths,
                    complete=jit.coverage_status == "complete",
                ),
                Baseline(kind="deliverable", snapshot=lease.source),
                plan_digest=plan.canonical_digest,
                plan_generation=plan.plan_generation,
                attempt=lease.attempt,
                attempt_generation=lease.generation,
            )
        )
    )


def _facts(
    request,
    snapshot,
    lifecycle,
    edge,
    raw,
    path,
    attempt,
    extra_inputs=None,
    *,
    housekeeping=None,
    preparing=False,
    prepared: PreparationIntent | None = None,
    receipt: PreparationReceipt | None = None,
):
    from aitm_core.machine.housekeeping import CHECKS

    source, target = edge.source, edge.target
    profile_states = {entry.id: entry for entry in request.profile.states}
    lane = kind_requirements(lifecycle.kind, "implementation")
    related = tuple(
        dict.fromkeys(
            (
                *(story_event_path(n) for n in lifecycle.relationships.blocked_by),
                *(
                    story_event_path(n)
                    for n in lifecycle.relationships.children
                    if lane.evidence == "aggregate"
                ),
                *(
                    item.path
                    for item in lifecycle.deliverables.values()
                    if lane.evidence == "deliverable"
                ),
                *(entry.path for entry in lifecycle.accepted_documents.values()),
            )
        )
    )
    inputs = {
        **request.backend.read(snapshot, related),
        **(extra_inputs or {}),
        path: raw,
    }
    if lane.evidence == "aggregate":
        from aitm_core.aggregation import delivery_evidence_paths

        paths = delivery_evidence_paths(lifecycle, inputs)
        if paths:
            inputs.update(request.backend.read(snapshot, paths))
    if prepared is not None and receipt is not None:
        proof_reads = (prepared.retained_read, *receipt.reads)
        proof = request.backend.read(
            snapshot, tuple(dict.fromkeys(read.path for read in proof_reads))
        )
        for read in proof_reads:
            blob = proof[read.path]
            if read.digest != (sha256(blob).hexdigest() if blob is not None else None):
                raise ValueError(
                    f"preparation proof does not match pinned evidence: {read.path}"
                )
            if read.path in inputs and inputs[read.path] != blob:
                raise ValueError(
                    f"preparation proof conflicts with guard input: {read.path}"
                )
            inputs[read.path] = blob
    pinned_blobs = MappingProxyType(inputs)
    initial_reads = tuple(
        ReadExpectation(
            path=name, digest=sha256(blob).hexdigest() if blob is not None else None
        )
        for name, blob in inputs.items()
    )
    reads_by_path = {read.path: read for read in initial_reads}
    plan_generation = None
    binding = None
    phases: tuple[tuple[GuardPhase, tuple[str, ...]], ...] = (
        (
            "onExit",
            tuple(
                key
                for key in profile_states[source].on_exit
                if edge.kind != "rework" or key in CHECKS
            ),
        ),
        ("prepare", edge.prepare),
        ("edge", edge.guards),
        (
            "onEnter",
            tuple(
                key
                for key in profile_states[target].on_enter
                if edge.kind != "rework" or key in CHECKS
            ),
        ),
    )
    observation = WorkflowObservation(
        workflow_id=request.profile.id,
        revision=request.profile.source.digest,
        state_id=target,
        label=profile_states[target].label,
        terminal=target == request.profile.lifecycle.terminal,
    )
    observations = []
    local_hold = None
    for phase, identifiers in phases:
        for identifier in identifiers:
            registration = request.registry.resolve(identifier).registration
            slot = (
                registration.slot
                if isinstance(registration, DirectiveRegistration)
                else registration
            )
            if (
                slot is not None
                and slot.scope.story_kinds
                and lifecycle.kind not in slot.scope.story_kinds
            ):
                continue
            if (
                phase == "prepare"
                and identifier == BINDING_PREPARATION.id
                and lane.binding != BindingPurpose.IMPLEMENTATION
            ):
                continue
            local_prepare = phase == "prepare" and _local_preparation(
                request, lifecycle, edge, slot
            )
            if preparing and identifier in CHECKS:
                continue
            if preparing and phase not in ("onExit", "edge") and not local_prepare:
                continue
            if identifier == request.contract.binding_guard and lane.binding is None:
                continue
            if (
                identifier == request.contract.binding_guard
                and lane.binding == BindingPurpose.DELIVERABLE
            ):
                qualified = current_deliverable_binding(
                    request, fold(raw.splitlines(keepends=True), core_reducers())
                )
                if qualified:
                    binding = request.deliverable_binding
                decision = GuardDecision(
                    "pass" if qualified else "unavailable",
                    "deliverable-binding-current"
                    if qualified
                    else "deliverable-binding-unavailable",
                )
                version = str(slot.version) if slot is not None else "unavailable"
            elif local_prepare or _local_binding_slot(
                request, lifecycle, edge, slot, phase
            ):
                assert request.local_pickup is not None
                decision = request.local_pickup(
                    GuardCall(
                        identifier,
                        slot.version,
                        phase,
                        snapshot,
                        lifecycle,
                        edge,
                        pinned_blobs,
                        request.policy_digest,
                    )
                )
                if decision.status != "pass" and local_hold is None:
                    local_hold = _LocalPickupHold(phase, decision)
                version = str(slot.version)
            elif phase == "prepare":
                complete = prepared is not None and any(
                    action.identifier == identifier and action.version == slot.version
                    for action in prepared.actions
                    if slot is not None
                )
                decision = GuardDecision(
                    "pass" if complete else "unavailable",
                    "transition-preparation-verified"
                    if complete
                    else "transition-preparation-required",
                    prepared.identity if complete else None,
                )
                version = str(slot.version) if slot is not None else "unavailable"
            elif slot is None:
                decision = GuardDecision("unavailable", "guard-unavailable", identifier)
                version = "unavailable"
            else:
                call = GuardCall(
                    identifier,
                    slot.version,
                    phase,
                    snapshot,
                    lifecycle,
                    edge,
                    pinned_blobs,
                    request.policy_digest,
                    child_ready_state=profile_states[source].child_ready_state,
                    workflow_id=request.profile.id,
                    workflow_revision=request.profile.source.digest,
                )
                try:
                    if identifier in CHECKS:
                        if housekeeping is None:
                            from aitm_core.housekeeping.routes import preview

                            decision = preview(request, call, raw)
                        elif any(
                            not row.ok
                            and (
                                row.guard in CHECKS
                                or request.mode != "advisory"
                                or edge.kind == "rework"
                                or row.slot == "prepare"
                            )
                            for row in observations
                        ):
                            decision = GuardDecision(
                                "blocked",
                                identifier,
                                "a prior guard failed before housekeeping",
                            )
                        else:
                            decision = housekeeping.step(identifier, phase)
                    else:
                        decision = request.guard(call)
                except UnavailablePort as error:
                    decision = GuardDecision(
                        "unavailable", "guard-unavailable", str(error)
                    )
                except ValueError as error:
                    if not (
                        identifier == HOSTED_DELIVERY.pickup_guard
                        and _local_start(request, lifecycle, edge)
                    ):
                        raise
                    decision = GuardDecision(
                        "blocked", "accepted-pickup-basis-invalid", str(error)
                    )
                if not isinstance(decision, GuardDecision) or decision.status not in {
                    "pass",
                    "blocked",
                    "unavailable",
                }:
                    raise ValueError("configured guard returned an invalid result")
                version = str(slot.version)
            if decision.reads:
                found = request.backend.read(
                    snapshot, tuple(item.path for item in decision.reads)
                )
                for read in decision.reads:
                    blob = found[read.path]
                    current = sha256(blob).hexdigest() if blob is not None else None
                    if read.digest != current:
                        raise ValueError(
                            f"guard read does not match pinned evidence: {read.path}"
                        )
                    reads_by_path[read.path] = read
            if (
                identifier == request.contract.pickup_guard
                and decision.status == "pass"
            ):
                if decision.source is not None and decision.source != request.source:
                    raise ValueError("pickup authority identifies a different source")
                if decision.plan_generation is not None:
                    if (
                        type(decision.plan_generation) is not int
                        or decision.plan_generation <= 0
                    ):
                        raise ValueError(
                            "pickup authority has an invalid plan generation"
                        )
                    if plan_generation not in (None, decision.plan_generation):
                        raise ValueError(
                            "pickup authorities disagree on the plan generation"
                        )
                    plan_generation = decision.plan_generation
            if (
                identifier == request.contract.binding_guard
                and decision.status == "pass"
                and lane.binding == BindingPurpose.IMPLEMENTATION
            ):
                candidate = decision.binding
                valid = (
                    isinstance(candidate, ImplementationBinding)
                    and candidate.snapshot == snapshot
                    and candidate.story == lifecycle.story_id
                    and candidate.identity == request.owner.binding
                    and candidate.generation == request.owner.generation
                    and candidate.branch == request.binding_ref
                    and candidate.branch.startswith("refs/heads/")
                    and candidate.source == request.source
                    and lifecycle.delivery_target is not None
                    and candidate.target == lifecycle.delivery_target
                    and candidate.branch != candidate.target.ref
                    and candidate.attempt == request.binding_attempt
                    and bool(candidate.attempt.strip())
                    and (attempt is None or candidate.attempt == attempt)
                )
                if valid:
                    binding = candidate
                if valid and not _local_binding_slot(
                    request, lifecycle, edge, slot, phase
                ):
                    decision = replace(
                        decision,
                        reason=(
                            f"Binding {candidate.identity} generation {candidate.generation} "
                            f"at {candidate.branch} and {candidate.source.commit} "
                            f"for attempt {candidate.attempt} targets "
                            f"{candidate.target.repository}:{candidate.target.ref}."
                        ),
                    )
                elif not valid:
                    decision = GuardDecision(
                        "unavailable", "implementation-binding-unqualified"
                    )
            observations.append(
                GuardEvaluated(
                    operation=request.operation_id,
                    read_set_digest="0" * 64,
                    policy_digest=request.policy_digest,
                    workflow=lifecycle.workflow_state
                    if phase != "onEnter"
                    else observation,
                    slot=phase,
                    guard=identifier,
                    guard_version=version,
                    ok=decision.status == "pass",
                    code=decision.code
                    if decision.status == "pass"
                    else f"{decision.status}:{decision.code}",
                    reason=decision.reason,
                    mode=request.mode,
                    source_commits=decision.source_commits,
                    composed_source=decision.composed_source,
                    candidate_admission=decision.candidate_admission,
                    local_candidate_admission=decision.local_candidate_admission,
                    local_delivery_phase=decision.local_delivery_phase,
                    deliverable=decision.deliverable,
                )
            )
    reads = tuple(reads_by_path.values())
    read_digest = RelatedWriteSet(read_set=reads).read_set_digest
    guards = tuple(
        row.model_copy(update={"read_set_digest": read_digest}) for row in observations
    )
    return reads, read_digest, observation, guards, plan_generation, binding, local_hold


def _result(
    detail: TransitionExplanation, request: TransitionRequest
) -> OperationResult:
    return OperationResult(
        CommandResult(
            operation_id=request.operation_id,
            local=detail.outcome,
            evidence=(detail.reason,) if detail.reason else (),
        ),
        detail.snapshot,
        detail.reason,
        detail.guards,
    )


def event_records(
    request: TransitionRequest,
    raw: bytes,
    state: StoryState,
    read_digest: str,
    events: list[tuple[str, str, BaseModel]],
) -> tuple[bytes, ...]:
    """Serialize a typed event batch against the exact existing log prefix."""
    digest = sha256(raw if raw.endswith(b"\n") else raw + b"\n")
    records = []
    for sequence, (kind, identity, record) in enumerate(events, state.next_sequence):
        event = (
            EventEnvelope(
                v=1,
                id=identity,
                ts=request.at,
                type=kind,
                story=request.story,
                actor=request.owner.actor,
                operation_id=request.operation_id,
                sequence=sequence,
                prior_log_digest=digest.hexdigest(),
                policy_digest=request.policy_digest,
                read_set_digest=read_digest,
                data=record.model_dump(mode="json", by_alias=True),
            )
            .model_dump_json(exclude_none=True)
            .encode()
        )
        digest.update(event + b"\n")
        records.append(event)

    return tuple(records)


def _plan_generation(request, lifecycle, recorded):
    plan = lifecycle.accepted_documents.get("plan")
    if (
        recorded is None
        and plan is not None
        and plan.policy_digest == request.policy_digest
    ):
        return plan.plan_generation
    return recorded


def _make_operation(
    request,
    edge,
    state,
    lifecycle,
    raw,
    reads,
    read_digest,
    observation,
    guards,
    plan_generation,
    binding,
    rework_events=(),
):
    failed = any(not guard.ok for guard in guards)
    if any(not guard.ok and guard.slot == "prepare" for guard in guards):
        return (
            None,
            LocalOutcome.UNAVAILABLE,
            "prepared transition evidence is unavailable",
        )
    if observation.terminal:
        return (
            None,
            LocalOutcome.UNAVAILABLE,
            "dedicated transition operation is unavailable",
        )
    if edge.kind == "rework" and failed:
        refusal = next(guard for guard in guards if not guard.ok)
        outcome = (
            LocalOutcome.UNAVAILABLE
            if refusal.code.startswith("unavailable:")
            else LocalOutcome.REFUSED
        )
        return None, outcome, refusal.reason or refusal.code
    if edge.operation not in (None, request.contract.start, request.contract.rework):
        return (
            None,
            LocalOutcome.UNAVAILABLE,
            "configured edge operation is unavailable",
        )

    append: list[tuple[str, str, BaseModel]] = list(rework_events)
    attempts = state.domains.get("attempts")
    current = (
        attempts.attempts.get(attempts.current_attempt)
        if isinstance(attempts, AttemptState) and attempts.current_attempt is not None
        else None
    )
    attempt = (
        current.started.attempt if current is not None and not current.closed else None
    )
    lane = kind_requirements(lifecycle.kind, "implementation")
    if (
        edge.operation == request.contract.start
        and not lane.attempt
        and any(
            not guard.ok and guard.guard == request.contract.pickup_guard
            for guard in guards
        )
    ):
        return (
            None,
            LocalOutcome.REFUSED,
            "The exact accepted aggregate child scope is required.",
        )
    transition_allowed = request.mode == "advisory" or not failed
    if edge.operation == request.contract.start and transition_allowed and lane.attempt:
        if attempt is not None:
            return (
                None,
                LocalOutcome.REFUSED,
                "existing attempt requires qualified recovery",
            )
        plan = lifecycle.accepted_documents.get("plan")
        plan_generation = _plan_generation(request, lifecycle, plan_generation)
        if current is not None and current.closed and current.closures:
            stopped = current.closures[-1]
            if stopped.disposition in {"trip", "pivot"}:
                from aitm_core.rules.trips import facts

                recorded = any(
                    item.attempt == current.started.attempt
                    for item in facts(state, "core.trip.decided")
                )
                previous = current.plan_generation
                if (
                    plan_generation is None
                    or plan is None
                    or plan.plan_generation != plan_generation
                    or (previous is not None and plan_generation <= previous)
                    or (stopped.disposition == "trip" and not recorded)
                ):
                    return (
                        None,
                        LocalOutcome.REFUSED,
                        "A fresh accepted plan and the applicable stop decision are required.",
                    )
        if not (plan_generation and binding) and request.mode == "enforce":
            return (
                None,
                LocalOutcome.UNAVAILABLE,
                "current plan and implementation binding are required",
            )
        attempt = (
            binding.attempt if binding else None
        ) or f"{request.operation_id}:attempt"
        if isinstance(attempts, AttemptState) and attempt in attempts.attempts:
            return (
                None,
                LocalOutcome.REFUSED,
                "prepared attempt identity already exists",
            )
        started_id = f"{request.operation_id}:started"
        resource_generation = binding.generation if binding is not None else 1
        append.append(
            (
                "core.attempt.started",
                started_id,
                AttemptStarted(
                    attempt=attempt,
                    generation=resource_generation,
                    plan_generation=plan_generation,
                    binding=binding.identity if binding else None,
                    source=request.source,
                    allowance_millis=request.allowance_millis,
                    provisional=failed or not (plan_generation and binding),
                ),
            )
        )
        append.append(
            (
                "core.attempt.clock.changed",
                f"{request.operation_id}:clock",
                ClockChanged(
                    attempt=attempt,
                    generation=resource_generation,
                    cause_event_id=started_id,
                    **{"from": None, "to": "active"},
                    observed_at=datetime.fromisoformat(request.at),
                    used_millis=0,
                ),
            )
        )

    change = StateChange(
        **{"from": lifecycle.workflow_state, "to": observation},
        edge=RecordedEdge(
            id=f"{edge.source}->{edge.target}",
            workflow_id=request.profile.id,
            revision=observation.revision,
            source=edge.source,
            target=edge.target,
            kind=edge.kind,
        ),
        mode=request.mode,
        reason=request.reason,
        attempt=attempt,
    )
    from aitm_core.machine.actions import pending_scope

    pending = []
    if transition_allowed:
        for index, guard in enumerate(guards):
            append.append(
                ("core.guard.evaluated", f"{request.operation_id}:guard:{index}", guard)
            )
        append.append(("core.state.changed", f"{request.operation_id}:state", change))
        if not failed and edge.kind != "rework":
            target = next(
                item for item in request.profile.states if item.id == edge.target
            )
            for identifier in target.action:
                registration = request.registry.resolve(identifier).registration
                if registration is None:
                    return (
                        None,
                        LocalOutcome.UNAVAILABLE,
                        f"action unavailable: {identifier}",
                    )
                if isinstance(registration, DirectiveRegistration):
                    continue
                if (
                    registration.scope.story_kinds
                    and lifecycle.kind not in registration.scope.story_kinds
                ):
                    continue
                if registration.execution != "queued":
                    continue
                identity = f"{request.operation_id}:action:{identifier}"
                pending.append(identity)
                append.append(
                    (
                        "core.action.pending",
                        identity,
                        pending_scope(
                            request.registry,
                            registration,
                            request.operation_id,
                            attempt,
                            observation,
                        ),
                    )
                )

    records = event_records(request, raw, state, read_digest, append)

    operation = Operation(
        operation_id=request.operation_id,
        owner=request.owner,
        policy_digest=request.policy_digest,
        category=OperationCategory.NORMAL,
        intent=FinalizationIntent(
            kind=TRANSITION_INTENT,
            version=1,
            related_preconditions=reads,
            payload=change.model_dump_json(by_alias=True).encode(),
        ),
        change=RelatedWriteSet(
            read_set=reads,
            events=(EventAppend(story=request.story, records=tuple(records)),)
            if records
            else (),
        ),
        guards=guards,
        pending_actions=tuple(pending),
    )
    outcome = LocalOutcome.COMPLETED if transition_allowed else LocalOutcome.REFUSED
    return operation, outcome, None if transition_allowed else "guard-refused"


def _evaluate(
    request: TransitionRequest,
    snapshot: Snapshot,
    *,
    execute: bool = False,
    preparing: bool = False,
    prepared: PreparationIntent | None = None,
    receipt: PreparationReceipt | None = None,
) -> _Evaluation:
    try:
        path, raw, state, lifecycle = _read(request, snapshot)
        current = lifecycle.workflow_state
        for line in reversed(raw.splitlines()):
            event = validate_envelope(line)
            if (
                event.operation_id != request.operation_id
                or event.type != "core.state.changed"
            ):
                continue
            retained = StateChange.model_validate_json(dumps(event.data))
            expected_direction = (
                "rework" if retained.edge.kind == "rework" else "forward"
            )
            matches = (
                event.actor == request.owner.actor
                and event.policy_digest == request.policy_digest
                and retained.to_state.revision == request.profile.source.digest
                and retained.mode == request.mode
                and expected_direction == request.direction
                and retained.reason == request.reason
                and (
                    request.target is None
                    or retained.to_state.state_id == request.target
                )
            )
            return _Evaluation(
                TransitionExplanation(
                    snapshot,
                    retained.from_state.state_id,
                    retained.to_state.state_id,
                    outcome=LocalOutcome.COMPLETED
                    if matches
                    else LocalOutcome.INTEGRITY_ERROR,
                    reason="transition-already-recorded"
                    if matches
                    else "operation-identity-reused",
                )
            )
        validation = validate_profile(
            request.profile, request.registry, request.contract
        )
        if not validation.valid:
            return _Evaluation(
                TransitionExplanation(
                    snapshot,
                    current.state_id,
                    outcome=LocalOutcome.INTEGRITY_ERROR,
                    reason="invalid-configured-profile",
                )
            )
        if (
            current.workflow_id != request.profile.id
            or current.revision != request.profile.source.digest
        ):
            return _Evaluation(
                TransitionExplanation(
                    snapshot,
                    current.state_id,
                    outcome=LocalOutcome.UNAVAILABLE,
                    reason="workflow reconciliation is required",
                )
            )
        edge = _find_edge(request, current.state_id)
        if edge is None:
            return _Evaluation(
                TransitionExplanation(
                    snapshot,
                    current.state_id,
                    outcome=LocalOutcome.REFUSED,
                    reason="configured edge is unavailable",
                )
            )
        if lifecycle.kind == "defect":
            from aitm_core.design_basis import pinned_hold

            slots = (
                *next(s.on_exit for s in request.profile.states if s.id == edge.source),
                *edge.prepare,
                *edge.guards,
                *next(
                    s.on_enter for s in request.profile.states if s.id == edge.target
                ),
            )
            start = (
                edge.operation in (request.contract.start, request.contract.rework)
                or edge.target == request.contract.implementation
                or request.contract.pickup_guard in slots
            )
            if (
                start
                or edge.kind == "rework"
                or {
                    "core.design.accepted-current",
                    "core.plan.admission-ready",
                }.intersection(slots)
            ):
                hold = pinned_hold(
                    request.backend, snapshot, lifecycle, correction=start
                )
                if hold:
                    return _Evaluation(
                        TransitionExplanation(
                            snapshot,
                            edge.source,
                            edge.target,
                            edge.operation,
                            outcome=LocalOutcome.REFUSED,
                            reason=hold,
                        ),
                        edge,
                    )
        if lifecycle.kind == "spike" and (edge.kind, edge.source, edge.target) == (
            "normal",
            "dev",
            "test",
        ):
            develop = next(
                state for state in request.profile.states if state.id == "dev"
            )
            test = next(state for state in request.profile.states if state.id == "test")
            if (
                SPIKE_REGISTRATION not in develop.on_exit
                or request.contract.candidate_guard
                in (
                    *develop.on_exit,
                    *edge.prepare,
                    *edge.guards,
                    *test.on_enter,
                )
            ):
                return _Evaluation(
                    TransitionExplanation(
                        snapshot,
                        edge.source,
                        edge.target,
                        edge.operation,
                        outcome=LocalOutcome.INTEGRITY_ERROR,
                        reason="spike-test-registration-guard-required",
                    ),
                    edge,
                )
        attempts = state.domains.get("attempts")
        attempt = (
            attempts.current_attempt if isinstance(attempts, AttemptState) else None
        )
        custody = {}
        if attempt is not None and attempts.attempts[attempt].closed:
            previous = attempts.attempts[attempt]
            if (
                edge.operation == request.contract.start
                and previous.closures
                and previous.closures[-1].disposition in {"trip", "pivot"}
            ):
                from aitm_core.rules.trips import stopped_custody_inputs

                try:
                    custody, _ = stopped_custody_inputs(
                        getattr(request.backend, "repository", None),
                        snapshot,
                        state,
                        previous,
                    )
                except ValueError as error:
                    return _Evaluation(
                        TransitionExplanation(
                            snapshot,
                            edge.source,
                            edge.target,
                            edge.operation,
                            outcome=LocalOutcome.REFUSED,
                            reason=str(error),
                        )
                    )
            attempt = None
        rework_events = ()
        if edge.kind == "rework":
            from aitm_core.machine.rework import evaluate_rework, last_review_exit

            rework, rework_events = evaluate_rework(
                request,
                state,
                last_exit=last_review_exit(raw, request.contract.review),
                snapshot=snapshot,
            )
            fallback = request.guard
            rework_guard = request.contract.rework_guard

            def guarded(call):
                return rework if call.identifier == rework_guard else fallback(call)

            request = replace(request, guard=guarded)
        actions = _preparation_actions(request, lifecycle, edge) if preparing else ()
        from aitm_core.housekeeping.routes import stage
        from aitm_core.machine.housekeeping import CHECKS
        from aitm_core.providers.housekeeping import Hold

        try:
            route = (
                stage(request, snapshot, lifecycle, raw, edge, preparing=bool(actions))
                if execute
                else None
            )
            reads, digest, observation, guards, generation, binding, local_hold = (
                _facts(
                    request,
                    snapshot,
                    lifecycle,
                    edge,
                    raw,
                    path,
                    attempt,
                    custody,
                    housekeeping=route,
                    preparing=bool(actions),
                    prepared=prepared,
                    receipt=receipt,
                )
            )
            if route:
                if not actions and all(
                    row.ok
                    or (
                        row.guard not in CHECKS
                        and request.mode == "advisory"
                        and edge.kind != "rework"
                        and row.slot != "prepare"
                    )
                    for row in guards
                ):
                    route.seal()
                snapshot = route.intent.journal.snapshot
        except Hold as error:
            raise UnavailablePort(str(error)) from error
        failed = next((g for g in guards if g.guard in CHECKS and not g.ok), None)
        if failed:
            return _Evaluation(
                TransitionExplanation(
                    snapshot,
                    edge.source,
                    edge.target,
                    edge.operation,
                    guards,
                    LocalOutcome.UNAVAILABLE
                    if failed.code.startswith("unavailable:")
                    else LocalOutcome.REFUSED,
                    failed.reason or failed.code,
                ),
                edge,
            )
        spike = lifecycle.kind == "spike"
        spike_start = spike and edge.operation == request.contract.start
        if (
            request.deliverable_binding is not None
            or spike_start
            or spike
            and attempt is not None
        ) and not current_deliverable_binding(request, state):
            return _Evaluation(
                TransitionExplanation(
                    snapshot,
                    edge.source,
                    edge.target,
                    edge.operation,
                    guards,
                    outcome=LocalOutcome.UNAVAILABLE,
                    reason="deliverable-binding-unavailable",
                ),
                edge,
            )
        if (
            spike_start
            and (
                pickup_failure := next(
                    (
                        guard
                        for guard in guards
                        if guard.guard == request.contract.pickup_guard and not guard.ok
                    ),
                    None,
                )
            )
            is not None
        ):
            return _Evaluation(
                TransitionExplanation(
                    snapshot,
                    edge.source,
                    edge.target,
                    edge.operation,
                    guards,
                    outcome=LocalOutcome.UNAVAILABLE
                    if pickup_failure.code.startswith("unavailable:")
                    else LocalOutcome.REFUSED,
                    reason=pickup_failure.reason or pickup_failure.code,
                ),
                edge,
            )
        if (
            spike_start
            and lifecycle.graduation.source_kind != "plan-entry"
            and not _spike_jit_current(request, state, lifecycle, raw)
        ):
            return _Evaluation(
                TransitionExplanation(
                    snapshot,
                    edge.source,
                    edge.target,
                    edge.operation,
                    tuple(
                        guard.model_copy(
                            update={
                                "ok": False,
                                "code": "blocked:deliverable-jit-unqualified",
                            }
                        )
                        if guard.guard == request.contract.pickup_guard and guard.ok
                        else guard
                        for guard in guards
                    ),
                    outcome=LocalOutcome.REFUSED,
                    reason="deliverable-jit-unqualified",
                ),
                edge,
            )
        if local_hold is not None and local_hold.phase == "prepare":
            return _Evaluation(
                TransitionExplanation(
                    snapshot,
                    edge.source,
                    edge.target,
                    edge.operation,
                    guards,
                    LocalOutcome.UNAVAILABLE,
                    local_hold.reason,
                ),
                edge,
            )
        if actions:
            detail = TransitionExplanation(
                snapshot, edge.source, edge.target, edge.operation, guards
            )
            refusal = next((guard for guard in guards if not guard.ok), None)
            if refusal is not None:
                return _Evaluation(
                    replace(
                        detail,
                        outcome=LocalOutcome.UNAVAILABLE
                        if refusal.code.startswith("unavailable:")
                        else LocalOutcome.REFUSED,
                        reason=refusal.reason or refusal.code,
                    ),
                    edge,
                )
            if (
                request.preparation is None
                or request.transact is None
                or request.latest_snapshot is None
                or edge.kind != "normal"
                or observation.terminal
                or edge.operation not in (None, request.contract.start)
            ):
                return _Evaluation(
                    replace(
                        detail,
                        outcome=LocalOutcome.UNAVAILABLE,
                        reason="qualified-transition-preparation-unavailable",
                    ),
                    edge,
                )
            target = lifecycle.delivery_target
            if any(
                action.identifier == BINDING_PREPARATION.id for action in actions
            ) and not (
                request.source
                and request.owner.binding
                and request.binding_attempt
                and request.binding_attempt.strip()
                and request.binding_ref
                and request.binding_ref.startswith("refs/heads/")
                and target is not None
                and request.binding_ref != target.ref
            ):
                return _Evaluation(
                    replace(
                        detail,
                        outcome=LocalOutcome.UNAVAILABLE,
                        reason="qualified-implementation-lease-unavailable",
                    ),
                    edge,
                )
            if edge.operation == request.contract.start and attempt is not None:
                return _Evaluation(
                    replace(
                        detail,
                        outcome=LocalOutcome.REFUSED,
                        reason="existing attempt requires qualified recovery",
                    ),
                    edge,
                )
            preparation = PreparationIntent(
                scope=PreparationScope(
                    store=snapshot.store,
                    story=request.story,
                    owner=request.owner,
                    policy=request.policy_digest,
                    workflow=lifecycle.workflow_state,
                    destination=edge.target,
                    operation=edge.operation,
                    source=request.source,
                    target=target,
                    branch=request.binding_ref,
                    attempt=request.binding_attempt,
                    plan_generation=_plan_generation(request, lifecycle, generation),
                    mode=request.mode,
                ),
                actions=actions,
                reads=tuple(sorted(reads, key=lambda item: item.path)),
            )
            return _Evaluation(detail, edge, preparation=preparation)
        if prepared is not None and (
            prepared.scope.plan_generation
            != _plan_generation(request, lifecycle, generation)
            or not set(prepared.reads).issubset(reads)
        ):
            return _Evaluation(
                TransitionExplanation(
                    snapshot,
                    edge.source,
                    edge.target,
                    edge.operation,
                    guards,
                    LocalOutcome.CONFLICT,
                    "transition-preparation-scope-changed",
                ),
                edge,
            )
        if (
            prepared is not None
            and (refusal := next((guard for guard in guards if not guard.ok), None))
            is not None
        ):
            return _Evaluation(
                TransitionExplanation(
                    snapshot,
                    edge.source,
                    edge.target,
                    edge.operation,
                    guards,
                    LocalOutcome.UNAVAILABLE
                    if refusal.code.startswith("unavailable:")
                    else LocalOutcome.REFUSED,
                    refusal.reason or refusal.code,
                ),
                edge,
            )
        local_delivery_hold = next(
            (
                guard
                for guard in guards
                if not guard.ok
                and guard.guard == request.contract.delivered_guard
                and guard.slot == "onEnter"
                and guard.code.partition(":")[2].startswith("local-delivery-")
            ),
            None,
        )
        if local_delivery_hold is not None:
            return _Evaluation(
                TransitionExplanation(
                    snapshot,
                    edge.source,
                    edge.target,
                    edge.operation,
                    guards,
                    LocalOutcome.UNAVAILABLE
                    if local_delivery_hold.code.startswith("unavailable:")
                    else LocalOutcome.REFUSED,
                    local_delivery_hold.reason
                    or local_delivery_hold.code.partition(":")[2],
                ),
                edge,
            )
        operation, outcome, reason = _make_operation(
            request,
            edge,
            state,
            lifecycle,
            raw,
            reads,
            digest,
            observation,
            guards,
            generation,
            binding,
            rework_events,
        )
        local_refusal = (
            local_hold.reason
            if local_hold is not None and outcome == LocalOutcome.REFUSED
            else None
        )
        return _Evaluation(
            TransitionExplanation(
                snapshot,
                edge.source,
                edge.target,
                edge.operation,
                guards,
                outcome,
                local_refusal or reason,
                tuple(
                    value.removeprefix(f"{request.operation_id}:action:")
                    for value in operation.pending_actions
                )
                if operation is not None
                else (),
            ),
            edge,
            operation,
            local_pickup_refusal=local_refusal,
        )
    except (UnavailablePort, UnavailableReducer) as error:
        return _Evaluation(
            TransitionExplanation(
                snapshot, outcome=LocalOutcome.UNAVAILABLE, reason=str(error)
            )
        )
    except ValueError as error:
        return _Evaluation(
            TransitionExplanation(
                snapshot, outcome=LocalOutcome.INTEGRITY_ERROR, reason=str(error)
            )
        )


def explain(request: TransitionRequest) -> TransitionExplanation:
    """Read the same pinned evaluation as mutation without performing any phase or write."""

    return _evaluate(request, _snapshot(request)).details


def preflight_transition(
    request: TransitionRequest, port: object
) -> CommandResult | None:
    """Fence an already-open attempt before the independent authored-sync operation."""
    snapshot = _snapshot(request)
    path, raw, state, lifecycle = _read(request, snapshot)
    if request.deliverable_binding is not None and not current_deliverable_binding(
        request, state
    ):
        return CommandResult(
            operation_id=request.operation_id,
            local=LocalOutcome.UNAVAILABLE,
            evidence=("deliverable-binding-unavailable",),
        )
    attempts = state.domains.get("attempts")
    if not isinstance(attempts, AttemptState) or attempts.current_attempt is None:
        return None
    from aitm_core.machine.completion_guards import local_completion_phase

    edge = _find_edge(request, lifecycle.workflow_state.state_id)
    phase_probe = local_completion_phase(request.profile, edge)
    read = ReadExpectation(path=path, digest=sha256(raw).hexdigest())
    operation = Operation(
        operation_id=request.operation_id,
        owner=request.owner,
        policy_digest=request.policy_digest,
        category=OperationCategory.NORMAL,
        change=RelatedWriteSet(read_set=(read,)),
        intent=FinalizationIntent(
            kind="local-delivery-phase.probe" if phase_probe else TRANSITION_INTENT,
            version=1,
            related_preconditions=(read,),
            payload=(
                edge.model_dump_json(by_alias=True).encode()
                if phase_probe and edge is not None
                else lifecycle.workflow_state.model_dump_json().encode()
            ),
        ),
    )
    context = OperationContext(
        operation, snapshot, (attempts.attempts[attempts.current_attempt],)
    )
    if port is INSTALLED_ATTEMPT_PREFLIGHT and hasattr(request.backend, "repository"):
        from aitm_core.rules.trips import record_trip
        from aitm_core.services import installed_attempt_observation

        installation = checked = None
        if phase_probe:
            from aitm_core.services import preflight_policy
            from aitm_core.setup.init import _active_installation

            installation, _ = _active_installation(request.backend.repository)
            checked = preflight_policy(installation)
        at = datetime.fromisoformat(request.at)
        services = request.backend._ports
        finding, graph = installed_attempt_observation(
            request.backend.repository,
            context,
            request.profile,
            request.mode,
            services,
            at,
            installation=installation,
            checked=checked,
        )
        result = finding.preflight
        if finding.cause is not None:
            stop = record_trip(
                context,
                finding,
                graph,
                request.profile,
                request.mode,
                at,
                repository=request.backend.repository,
            )
            if stop is not None:
                if request.transact is None:
                    return CommandResult(
                        operation_id=request.operation_id,
                        local=LocalOutcome.UNAVAILABLE,
                        evidence=("The trip publication route is unavailable.",),
                    )
                recorded = request.transact(stop, snapshot).command
                if (
                    recorded.local != LocalOutcome.COMPLETED
                    or recorded.publication == PublicationOutcome.PENDING
                ):
                    return recorded
                if request.mode == "advisory":
                    return None
                return CommandResult(
                    operation_id=request.operation_id,
                    local=LocalOutcome.REFUSED,
                    publication=recorded.publication,
                    evidence=(finding.cause,),
                )
    else:
        result = _preflight(context, ServicePorts(attempt_preflight=port))
    if result.outcome in (PreflightOutcome.BLOCKED, PreflightOutcome.UNAVAILABLE):
        return CommandResult(
            operation_id=request.operation_id,
            local=LocalOutcome.REFUSED
            if result.outcome == PreflightOutcome.BLOCKED
            else LocalOutcome.UNAVAILABLE,
            evidence=(result.reason or "attempt-preflight-refused",),
        )
    return None


def transition(request: TransitionRequest) -> OperationResult:
    """Preflight, persist authored input independently, then evaluate and CAS."""

    preparation = []

    def include_preparation(result: OperationResult) -> OperationResult:
        if not preparation:
            return result
        command = result.command
        return replace(
            result,
            command=command.model_copy(
                update={"evidence": (*preparation, *command.evidence)}
            ),
        )

    for phase in (request.before_sync, request.sync):
        if phase is None:
            continue
        receipt = phase()
        if receipt is None:
            continue
        if (
            receipt.local != LocalOutcome.COMPLETED
            or receipt.publication == PublicationOutcome.PENDING
        ):
            return OperationResult(
                receipt, _snapshot(request), "transition preparation did not finish"
            )
        preparation.append(
            f"Completed transition prerequisite operation {receipt.operation_id}."
        )
        preparation.extend(receipt.evidence)

    apply = request.transact or request.backend.transact

    def repin() -> PreparationPin:
        if request.preparation_preflight is not None:
            receipt = request.preparation_preflight()
            if receipt is not None:
                snapshot = _snapshot(request)
                return PreparationPin(
                    snapshot,
                    None,
                    OperationResult(
                        receipt, snapshot, "transition preflight held preparation"
                    ),
                )
        try:
            current_snapshot = (
                request.preparation_snapshot()
                if request.preparation_snapshot is not None
                else _snapshot(request)
            )
        except UnavailablePort as error:
            current_snapshot = request.backend.snapshot()
            return PreparationPin(
                current_snapshot,
                None,
                _result(
                    TransitionExplanation(
                        current_snapshot,
                        outcome=LocalOutcome.UNAVAILABLE,
                        reason=str(error),
                    ),
                    request,
                ),
            )
        current = _evaluate(request, current_snapshot, preparing=True)
        return PreparationPin(current.details.snapshot, current.preparation)

    pinned_edge = None
    prepared = None
    prepared_receipt = None
    snapshot = _snapshot(request)
    for _ in range(3):
        if prepared is None:
            evaluation = _evaluate(request, snapshot, preparing=True, execute=True)
            if evaluation.preparation is not None:
                assert request.preparation is not None
                prepared = evaluation.preparation
                result = prepare_transition(
                    PreparationRequest(
                        PreparationPin(evaluation.details.snapshot, prepared),
                        request.backend,
                        apply,
                        repin,
                        request.preparation,
                    )
                )
                if result.failure is not None:
                    return include_preparation(result.failure)
                if result.receipt is None:
                    blocked = _result(
                        replace(
                            evaluation.details,
                            snapshot=result.snapshot,
                            outcome=result.outcome,
                            reason=result.reason,
                        ),
                        request,
                    )
                    return include_preparation(
                        replace(
                            blocked,
                            command=blocked.command.model_copy(
                                update={"publication": result.publication}
                            ),
                        )
                    )
                prepared_receipt = result.receipt
                preparation.extend(prepared_receipt.evidence)
                evaluation = _evaluate(
                    request,
                    result.snapshot,
                    execute=True,
                    prepared=prepared,
                    receipt=prepared_receipt,
                )
        else:
            # After a failed CAS reuse the receipt only on the same retained scope.
            pin = repin()
            if pin.failure is not None:
                return include_preparation(pin.failure)
            if pin.intent != prepared or not prepared.is_retained(
                request.backend, pin.snapshot
            ):
                return include_preparation(
                    _result(
                        TransitionExplanation(
                            pin.snapshot,
                            outcome=LocalOutcome.CONFLICT,
                            reason="transition-preparation-scope-changed",
                        ),
                        request,
                    )
                )
            assert prepared_receipt is not None
            if not prepared_receipt.is_current(request.backend, pin.snapshot):
                return include_preparation(
                    _result(
                        TransitionExplanation(
                            pin.snapshot,
                            outcome=LocalOutcome.CONFLICT,
                            reason="transition-preparation-proof-changed",
                        ),
                        request,
                    )
                )
            evaluation = _evaluate(
                request,
                pin.snapshot,
                execute=True,
                prepared=prepared,
                receipt=prepared_receipt,
            )
        if evaluation.operation is None:
            return include_preparation(_result(evaluation.details, request))
        if pinned_edge is None:
            pinned_edge = evaluation.edge
        elif evaluation.edge != pinned_edge:
            return include_preparation(
                _result(
                    replace(
                        evaluation.details,
                        outcome=LocalOutcome.CONFLICT,
                        reason="selected edge changed",
                    ),
                    request,
                )
            )
        outcome = apply(evaluation.operation, evaluation.details.snapshot)
        if outcome.command.local != LocalOutcome.CONFLICT:
            reason = evaluation.local_pickup_refusal
            if outcome.command.local == LocalOutcome.REFUSED and reason is not None:
                command = outcome.command
                outcome = replace(
                    outcome,
                    command=command.model_copy(
                        update={"evidence": (*command.evidence, reason)}
                    ),
                )
            return include_preparation(outcome)
        if prepared is None:
            snapshot = _snapshot(request)
    return include_preparation(outcome)

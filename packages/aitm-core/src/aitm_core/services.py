"""Wiring slots for optional implementations of mandatory Core capabilities."""

from __future__ import annotations

from contextlib import AbstractContextManager
from dataclasses import dataclass, replace
from json import dumps, loads
from pathlib import Path
from typing import TYPE_CHECKING, Literal, cast

from aitm_core.models.common import CommandResult, LocalOutcome, PublicationOutcome
from aitm_core.store.state_filesystem import STATE_FILESYSTEM

if TYPE_CHECKING:
    from aitm_core.config import PolicySnapshot
    from aitm_core.delivery.hosted_receipt import HostedValidationObserver
    from aitm_core.delivery.intent import MutationAuthority
    from aitm_core.delivery.observe import RemoteObserver
    from aitm_core.delivery.transforms import ApprovalObserver
    from aitm_core.ext.api import Extension
    from aitm_core.machine.actions import ActionAdapter
    from aitm_core.machine.guards import GuardCall, GuardDecision
    from aitm_core.machine.kinds import AggregateEvidence
    from aitm_core.machine.preparation import PreparationPort
    from aitm_core.managed.composed_source import ComposedSourcePort
    from aitm_core.managed.lifecycle_runtime import ManagedLifecycleRuntime
    from aitm_core.models.common import RefreshResult, StoreAnchor
    from aitm_core.models.operations import Operation, ReadExpectation
    from aitm_core.providers.githost import BranchProtectionProvider
    from aitm_core.providers.housekeeping import Projection
    from aitm_core.rules.provisional_implementation import (
        ProvisionalImplementationIntake,
    )
    from aitm_core.rules.provisional_plan import ProvisionalPlanIntake
    from aitm_core.store.backend import OperationCategories, OperationResult, Snapshot
    from aitm_core.store.fetch import RefreshedViews
    from aitm_core.store.gate import Gate
    from aitm_core.store.git_backend import GitBackend
    from aitm_core.store.installation import Installation
    from aitm_core.store.objects import Repository
    from aitm_core.store.validation import (
        DiagnosedHistory,
        ForwardRepairVerifier,
        ValidationReport,
    )
    from aitm_core.verification.guards import CandidateVerification

ServicePortName = Literal[
    "policy_resolution",
    "policy_refresh",
    "validation_gate",
    "forward_repair_verifier",
    "write_authorization",
    "attempt_preflight",
    "activity_observations",
    "post_delivery_fence",
    "init_hooks",
    "init_doctor",
    "init_provider",
    "init_git_host",
    "workflow_cutover",
    "action_retry",
    "entity_sync",
    "lane_selection",
    "kind_requirements",
    "planning_capacity",
    "implementation_binding",
    "transition_preparation",
    "aggregate_evidence",
    "story_exit_guards",
    "candidate_verification",
    "composed_source_observation",
    "ordinary_delivery_observation",
    "delivery_mutation_authority",
    "transformation_approval",
]


INSTALLED_ATTEMPT_PREFLIGHT = object()
INSTALLED_PENDING_ACTIONS = object()


class UnavailablePort(RuntimeError):
    def __init__(self, port: ServicePortName):
        self.port = port
        super().__init__(f"Core service is unavailable: {port}")


def installed_aggregate_evidence(call: GuardCall) -> GuardDecision:
    from aitm_core.aggregation import aggregate_children

    return aggregate_children(call)


@dataclass(frozen=True, slots=True)
class ServicePorts:
    policy_resolution: object | None = None
    policy_refresh: object | None = None
    validation_gate: object | None = None
    forward_repair_verifier: object | None = "default"
    write_authorization: object | None = None
    attempt_preflight: object | None = INSTALLED_ATTEMPT_PREFLIGHT
    activity_observations: object | None = None
    post_delivery_fence: object | None = None
    attempt_installation: Installation | None = None
    init_hooks: object | None = None
    init_doctor: object | None = None
    init_provider: object | None = None
    init_git_host: BranchProtectionProvider | None = None
    confirm_planning_risk: object | None = None
    workflow_cutover: object | None = None
    action_retry: object | None = INSTALLED_PENDING_ACTIONS
    resident_actions: tuple[ActionAdapter, ...] = ()
    lane_selection: object | None = None
    kind_requirements: object | None = None
    planning_capacity: object | None = None
    implementation_binding: object | None = None
    transition_preparation: PreparationPort | None = None
    aggregate_evidence: AggregateEvidence | None = installed_aggregate_evidence
    story_exit_guards: object | None = None
    extension_declarations: tuple[Extension, ...] | None = None
    entity_sync: object | None = None
    candidate_verification: CandidateVerification | None = None
    composed_source_observation: ComposedSourcePort | None = None
    ordinary_delivery_observation: RemoteObserver | None = None
    hosted_validation_observation: HostedValidationObserver | None = None
    delivery_mutation_authority: MutationAuthority | None = None
    transformation_approval: ApprovalObserver | None = None
    provisional_plan: ProvisionalPlanIntake | None = None
    provisional_implementation: ProvisionalImplementationIntake | None = None
    managed_lifecycle: ManagedLifecycleRuntime | None = None
    housekeeping: Projection | None = None
    housekeeping_basis: object | None = None

    def require(self, port: ServicePortName) -> object:
        implementation = getattr(self, port)
        if (
            implementation is None
            or implementation is INSTALLED_ATTEMPT_PREFLIGHT
            or implementation is INSTALLED_PENDING_ACTIONS
        ):
            raise UnavailablePort(port)
        return implementation

    def workflow_guard_ports(
        self,
        source,
        *,
        ordinary_source=None,
        composed_source=None,
        managed_capture=None,
    ):
        """Compose the installed kind policy with any qualified provider ports."""
        from aitm_core.machine.kinds import KIND_EXIT_RULES, evaluate_kind_guard

        def kind(call):
            return evaluate_kind_guard(
                call,
                source=source,
                aggregate=self.aggregate_evidence
                if callable(self.aggregate_evidence)
                else None,
            )

        def exit_guard(call):
            if (
                call.story.kind in {"epic", "spike"}
                and call.identifier in KIND_EXIT_RULES
            ):
                return kind(call)
            if (
                call.identifier == "core.dev.review-candidate-current"
                and self.candidate_verification is not None
            ):
                if (
                    ordinary_source is None
                    and composed_source is None
                    and managed_capture is None
                ):
                    return self.candidate_verification(call)
                return self.candidate_verification(
                    call,
                    ordinary_source=(
                        None
                        if ordinary_source is None
                        else lambda basis: ordinary_source(call, basis)
                    ),
                    composed_source=(
                        None
                        if composed_source is None
                        else lambda basis: composed_source(call, basis)
                    ),
                    managed_capture=managed_capture,
                )
            if callable(self.story_exit_guards):
                return self.story_exit_guards(call)
            return kind(call)

        return self.kind_requirements if callable(
            self.kind_requirements
        ) else kind, exit_guard


def backend(
    repository: Repository,
    anchor: StoreAnchor,
    *,
    ports: ServicePorts | None = None,
    categories: OperationCategories | None = None,
    code_pin: tuple[str, str] | None = None,
    reuse_native_prefix: bool = False,
) -> GitBackend:
    """Compose the Git backend with the mandatory anchored planning validator."""
    from aitm_core.store.gate import RefIdentity, RefMutationKind, ref_gate
    from aitm_core.store.git_backend import GitBackend
    from aitm_core.store.objects import Repository
    from aitm_core.store.validation import (
        ValidationReport,
        native_transaction_validation,
        validate_history,
    )

    services = ports if ports is not None else ServicePorts()

    def pin_failure(tip: str) -> ValidationReport | None:
        if code_pin is not None:
            ref, revision = code_pin
            symbolic = repository._run("symbolic-ref", "-q", ref)
            current = repository._run("show-ref", "--verify", "--hash", ref)
            if (
                symbolic.returncode != 1
                or current.returncode != 0
                or current.stdout.strip() != revision.encode("ascii")
            ):
                return ValidationReport(
                    LocalOutcome.CONFLICT,
                    tip,
                    "code-policy pin changed before mutation",
                )
        return None

    def check(tip: str) -> ValidationReport:
        return pin_failure(tip) or validate_history(
            anchor,
            tip,
            repository=repository,
            forward_repair_verifier=cast(
                'ForwardRepairVerifier | Literal["default"] | None',
                services.forward_repair_verifier,
            ),
        )

    def gate(repo: Repository, target: str) -> AbstractContextManager[Gate]:
        if (
            reuse_native_prefix
            and code_pin is not None
            and code_pin[0] == anchor.code_default_ref
            and services.forward_repair_verifier == "default"
            and type(repo) is Repository
            and repo is repository
            and target == anchor.planning_ref
        ):
            return ref_gate(
                repo,
                RefIdentity(target),
                RefMutationKind.PLANNING,
                planning_transition=native_transaction_validation(
                    anchor, repo, pin_failure
                ),
            )
        return ref_gate(
            repo,
            RefIdentity(target),
            RefMutationKind.PLANNING,
            planning_validation=check,
        )

    return GitBackend(repository, gate, ports=services, categories=categories)


def policy(anchor: Installation, refresh: RefreshResult) -> PolicySnapshot:
    """Resolve effective policy through the committed Core authority."""
    from aitm_core.config import resolve_policy

    return resolve_policy(anchor, refresh)


@dataclass(frozen=True, slots=True)
class PolicyPreflight:
    """Policy and read inputs selected before taking an operation guard."""

    views: RefreshedViews
    policy: PolicySnapshot | None
    outcome: LocalOutcome
    publication: PublicationOutcome
    reason: str | None = None
    expected: Snapshot | None = None
    read_set: tuple[ReadExpectation, ...] = ()

    @property
    def evidence(self) -> tuple[str, ...]:
        lines = [f"Code policy freshness: {self.views.code_freshness}."]
        if self.policy is not None:
            lines.append(
                f"Committed policy {self.policy.revision} "
                f"(configuration {self.policy.source.digest})."
            )
        if self.views.shared is not None:
            lines.append(f"Shared planning status: {self.views.shared.status}.")
        if self.reason:
            lines.append(self.reason)
        return tuple(lines)


def refresh(
    anchor: Installation,
    *,
    cached: bool = False,
    ports: ServicePorts | None = None,
    trusted_checkpoint: str | None = None,
) -> RefreshedViews:
    """Select cached observations or run the common, anchored refresh adapter."""
    from aitm_core.store.fetch import (
        RefreshedViews,
        RefreshPolicy,
        cached_refs,
        refresh_refs,
    )
    from aitm_core.store.repair import repair_verifier

    verifier = ports.forward_repair_verifier if ports is not None else "default"
    if verifier == "default":

        def selected_verifier(
            store: StoreAnchor, diagnosis: DiagnosedHistory, candidate: Snapshot
        ) -> ValidationReport:
            return repair_verifier(anchor.repository)(store, diagnosis, candidate)

        verifier = selected_verifier
    request = RefreshPolicy(
        installation=anchor,
        trusted_checkpoint=trusted_checkpoint,
        forward_repair_verifier=cast("ForwardRepairVerifier | None", verifier),
    )
    if cached:
        return cached_refs(request)
    selected = ports.policy_refresh if ports is not None else None
    if selected is None:
        return refresh_refs(request)
    if not callable(selected):
        raise UnavailablePort("policy_refresh")
    result = selected(request)
    if not isinstance(result, RefreshedViews):
        raise UnavailablePort("policy_refresh")
    return result


def preflight_policy(
    anchor: Installation,
    *,
    cached: bool = False,
    ports: ServicePorts | None = None,
    trusted_checkpoint: str | None = None,
) -> PolicyPreflight:
    """Resolve only the admitted policy and distinguish permission from freshness."""
    views = refresh(
        anchor, cached=cached, ports=ports, trusted_checkpoint=trusted_checkpoint
    )
    return preflight_policy_observation(anchor, views)


def preflight_policy_observation(
    anchor: Installation,
    views: RefreshedViews,
) -> PolicyPreflight:
    """Evaluate an already-observed view without refreshing or changing refs."""
    from aitm_core.config import PolicyUnavailable
    from aitm_core.store.continuity import ContinuityStatus
    from aitm_core.store.fetch import Freshness

    shared = views.shared
    pending = views.code_freshness == Freshness.STALE or (
        shared is not None and shared.status != ContinuityStatus.LOCAL_ONLY
    )
    publication = (
        PublicationOutcome.PENDING if pending else PublicationOutcome.NOT_APPLICABLE
    )
    if views.code_freshness in (Freshness.UNKNOWN, Freshness.FENCED):
        return PolicyPreflight(
            views,
            None,
            LocalOutcome.INTEGRITY_ERROR,
            publication,
            views.code_reason or "No independently admitted committed policy.",
        )
    try:
        pinned = policy(anchor, views)
    except PolicyUnavailable as error:
        return PolicyPreflight(
            views, None, LocalOutcome.INTEGRITY_ERROR, publication, str(error)
        )
    refusal = None
    if pinned.writes_fenced:
        refusal = "Committed policy routing differs from the installation anchor."
    elif shared is not None and shared.status not in (
        ContinuityStatus.LOCAL_ONLY,
        ContinuityStatus.VERIFIED,
        ContinuityStatus.STALE,
        ContinuityStatus.UNKNOWN,
    ):
        refusal = (
            shared.reason or "Shared planning continuity could not be established."
        )
    return PolicyPreflight(
        views,
        pinned,
        LocalOutcome.INTEGRITY_ERROR if refusal else LocalOutcome.COMPLETED,
        publication,
        refusal,
    )


def prepare_mutation(
    anchor: Installation,
    operation: Operation,
    expected: Snapshot,
    *,
    ports: ServicePorts | None = None,
) -> PolicyPreflight:
    """Refresh and pin before dispatching into the clone's operation guard."""
    from aitm_core.models.operations import Operation

    result = preflight_policy(anchor, ports=ports)
    result = replace(result, expected=expected, read_set=operation.change.read_set)
    if result.outcome != LocalOutcome.COMPLETED:
        return result
    if result.views.planning.observed_commit != expected.revision:
        return replace(
            result,
            outcome=LocalOutcome.CONFLICT,
            reason="The planning view moved. Rebuild the operation from a new snapshot.",
        )
    if result.policy is None or result.policy.source.digest != operation.policy_digest:
        return replace(
            result,
            outcome=LocalOutcome.CONFLICT,
            reason="The committed policy changed. Rebuild the operation and its guards.",
        )
    if isinstance(operation, Operation) and operation.intent.kind == "core.graduated":
        from aitm_core.graduation import GraduatedRecord

        record = GraduatedRecord.model_validate_json(operation.intent.payload)
        if record.workflow_digest != result.policy.workflow.digest:
            return replace(
                result,
                outcome=LocalOutcome.CONFLICT,
                reason="The committed graduation workflow changed. Rebuild from the current profile.",
            )
    if isinstance(operation, Operation) and operation.category == "stop_reconciliation":
        from aitm_core.models.events import validate_envelope
        from aitm_core.models.lifecycle import StateChange
        from aitm_core.rules.trips import STOP_CATEGORIES

        if (operation.intent.kind, operation.intent.version) in STOP_CATEGORIES:
            for record in (
                validate_envelope(raw)
                for append in operation.change.events
                for raw in append.records
            ):
                if record.type != "core.state.changed":
                    continue
                state = StateChange.model_validate_json(dumps(record.data))
                if (
                    state.to_state.revision != result.policy.workflow.digest
                    or state.mode != result.policy.config.enforcement.mode
                ):
                    return replace(
                        result,
                        outcome=LocalOutcome.CONFLICT,
                        reason="The configured recovery workflow changed before the stop.",
                    )
    if isinstance(operation, Operation) and operation.intent.kind in {
        "state.transition",
        "state.split",
        "state.design-rework",
        "state.non-delivery",
    }:
        from aitm_core.models.lifecycle import StateChange

        change = StateChange.model_validate_json(operation.intent.payload)
        if (
            change.to_state.revision != result.policy.workflow.digest
            or change.mode != result.policy.config.enforcement.mode
        ):
            return replace(
                result,
                outcome=LocalOutcome.CONFLICT,
                reason="The committed workflow or guard mode changed. Rebuild the transition.",
            )
    return result


def installed_attempt_observation(
    repository,
    context,
    profile,
    mode,
    ports,
    at,
    *,
    installation=None,
    checked=None,
):
    """Resolve qualified observations and pinned attempt facts for C31."""
    from aitm_core.activity import ActivityEvidence, retained_activity
    from aitm_core.machine.delivery_fence import (
        admit_after_delivery_observation,
        installed_local_phase,
    )
    from aitm_core.models.operations import PreflightOutcome, PreflightResult
    from aitm_core.relationships import read_graph
    from aitm_core.rules.trips import TripResult, facts, preflight_attempt

    graph = read_graph(repository, context.snapshot)
    phase = (
        installed_local_phase(installation, checked, profile, context, graph.states)
        if installation is not None and checked is not None
        else None
    )
    delivery = (
        admit_after_delivery_observation(graph.states, context.operation)
        if phase is None
        else admit_after_delivery_observation(
            graph.states, context.operation, phase=phase
        )
    )
    if delivery.outcome in (PreflightOutcome.BLOCKED, PreflightOutcome.UNAVAILABLE):
        return TripResult(delivery), graph
    fence = ports.post_delivery_fence
    if callable(fence):
        admission = fence(context)
        if not isinstance(admission, PreflightResult):
            raise ValueError(
                "Post-delivery authority returned an unqualified decision."
            )
        if admission.outcome in (
            PreflightOutcome.BLOCKED,
            PreflightOutcome.UNAVAILABLE,
        ):
            return TripResult(admission), graph
    if delivery.outcome == PreflightOutcome.PASSED:
        return TripResult(delivery), graph
    probe = ports.activity_observations
    observations = tuple(probe(context)) if callable(probe) else None
    if observations is not None and not all(
        isinstance(row, ActivityEvidence) for row in observations
    ):
        raise ValueError("Attempt activity producer returned untyped observations.")
    scoped_attempts = {
        (attempt.started.attempt, generation, binding)
        for attempt in context.attempts
        for generation, binding in attempt.activity_generations
    }
    retained = tuple(
        item
        for state in graph.states.values()
        for fact in facts(state, "core.activity.recorded")
        if fact.provenance is not None
        and (fact.attempt, fact.provenance.generation, fact.provenance.binding)
        in scoped_attempts
        and (item := retained_activity(fact)) is not None
        and item.qualified
    )
    if retained:
        observations = (*retained, *(observations or ()))
    if ports.provisional_implementation is not None:
        return preflight_attempt(
            context,
            graph,
            observations,
            at,
            mode,
            provisional_plan=ports.provisional_plan,
            provisional_implementation=ports.provisional_implementation,
        ), graph
    if ports.provisional_plan is not None:
        return preflight_attempt(
            context,
            graph,
            observations,
            at,
            mode,
            provisional_plan=ports.provisional_plan,
        ), graph
    return preflight_attempt(context, graph, observations, at, mode), graph


def _trip_categories(operation, categories):
    from aitm_core.models.operations import OperationCategory
    from aitm_core.rules.trips import STOP_CATEGORIES

    key = operation.intent.kind, operation.intent.version
    if (
        operation.category == OperationCategory.STOP_RECONCILIATION
        and key in STOP_CATEGORIES
    ):
        return {**(categories or {}), key: STOP_CATEGORIES[key]}
    return categories


def _local_phase_inputs(operation, anchor, prepared):
    if any(guard.local_delivery_phase is not None for guard in operation.guards):
        return {"installation": anchor, "checked": prepared}
    return {}


def _compose_attempt_policy(anchor, prepared, ports):
    from datetime import UTC, datetime

    from aitm_core.machine.profile import load_profile

    if ports.attempt_preflight is not INSTALLED_ATTEMPT_PREFLIGHT:
        return ports
    assert prepared.policy is not None

    def check(context):
        policy_snapshot = prepared.policy
        assert policy_snapshot is not None
        result, _ = installed_attempt_observation(
            anchor.repository,
            context,
            load_profile(policy_snapshot),
            policy_snapshot.config.enforcement.mode,
            ports,
            datetime.now(UTC),
            **_local_phase_inputs(context.operation, anchor, prepared),
        )
        return result.preflight

    return replace(ports, attempt_preflight=check)


def bound_attempt_check(context, ports):
    """Enforce a typed pre-dispatch check for a composed operation adapter."""
    from datetime import UTC, datetime

    from aitm_core.machine.profile import load_profile
    from aitm_core.models.operations import (
        AuthorityOrigin,
        PreflightOutcome,
        PreflightResult,
    )

    anchor = ports.attempt_installation
    assert anchor is not None
    prepared = preflight_policy(anchor, ports=ports)
    if (
        prepared.outcome != LocalOutcome.COMPLETED
        or prepared.policy is None
        or prepared.views.planning.observed_commit != context.snapshot.revision
        or prepared.policy.source.digest != context.operation.policy_digest
    ):
        return PreflightResult(
            outcome=PreflightOutcome.UNAVAILABLE, reason="attempt-preflight-unavailable"
        )
    policy_snapshot = prepared.policy
    finding, _ = installed_attempt_observation(
        anchor.repository,
        context,
        load_profile(policy_snapshot),
        policy_snapshot.config.enforcement.mode,
        ports,
        datetime.now(UTC),
        **_local_phase_inputs(context.operation, anchor, prepared),
    )
    if finding.cause is not None:
        stopped = _stop_before_dispatch(
            anchor, context.operation, context.snapshot, prepared, ports
        )
        if stopped is not None and (
            stopped.command.publication == PublicationOutcome.PENDING
            or stopped.command.local
            not in {LocalOutcome.REFUSED, LocalOutcome.CONFLICT}
        ):
            return PreflightResult(
                outcome=PreflightOutcome.BLOCKED,
                origin=AuthorityOrigin.REGISTERED,
                reason="The trip outcome is not verified.",
            )
    return finding.preflight


def _stop_before_dispatch(anchor, operation, expected, prepared, ports):
    from datetime import UTC, datetime

    from aitm_core.machine.profile import load_profile
    from aitm_core.models.operations import (
        AuthorityOrigin,
        OperationCategory,
        PreflightOutcome,
        WriteAuthorization,
        story_event_path,
        story_scope,
    )
    from aitm_core.rules.trips import record_trip
    from aitm_core.store.backend import (
        OperationContext,
        OperationResult,
        _read_attempts,
    )

    if (
        ports.attempt_preflight is not INSTALLED_ATTEMPT_PREFLIGHT
        or operation.category
        in (OperationCategory.STOP_RECONCILIATION, OperationCategory.REVIEW_INTAKE)
    ):
        return None
    paths = tuple(
        read.path
        for read in operation.change.read_set
        if (story := story_scope(read.path)) is not None
        and read.path == story_event_path(story)
    )
    reader = getattr(anchor.repository, "read_blobs", None)
    if not paths or not callable(reader):
        return None
    attempts = _read_attempts(reader(expected.tree, paths))
    if not attempts:
        return None
    assert prepared.policy is not None
    profile = load_profile(prepared.policy)
    mode = prepared.policy.config.enforcement.mode
    now = datetime.now(UTC)
    context = OperationContext(operation, expected, attempts)
    finding, graph = installed_attempt_observation(
        anchor.repository,
        context,
        profile,
        mode,
        ports,
        now,
        **_local_phase_inputs(context.operation, anchor, prepared),
    )
    if finding.cause is None:
        if _local_phase_inputs(
            operation, anchor, prepared
        ) and finding.preflight.outcome in (
            PreflightOutcome.BLOCKED,
            PreflightOutcome.UNAVAILABLE,
        ):
            return OperationResult(
                CommandResult(
                    operation_id=operation.operation_id,
                    local=LocalOutcome.CONFLICT,
                    publication=prepared.publication,
                    evidence=(
                        finding.preflight.reason or "local-delivery-phase-changed",
                    ),
                ),
                expected,
                finding.preflight.reason,
            )
        return None
    stop = record_trip(
        context, finding, graph, profile, mode, now, repository=anchor.repository
    )
    if stop is None:
        return None

    def authorize(owner, change):
        return WriteAuthorization(
            allowed=owner == stop.owner and change == stop.change,
            origin=AuthorityOrigin.REGISTERED,
        )

    stopped = mutate(
        anchor, stop, expected, ports=replace(ports, write_authorization=authorize)
    )
    if (
        stopped.command.local != LocalOutcome.COMPLETED
        or stopped.command.publication == PublicationOutcome.PENDING
    ):
        return stopped
    if finding.preflight.outcome == PreflightOutcome.PASSED:
        return OperationResult(
            CommandResult(
                operation_id=operation.operation_id,
                local=LocalOutcome.CONFLICT,
                publication=stopped.command.publication,
                evidence=(
                    "Advisory trip recorded. Re-evaluate against the updated planning snapshot.",
                ),
            ),
            stopped.snapshot,
        )
    return OperationResult(
        CommandResult(
            operation_id=operation.operation_id,
            local=LocalOutcome.REFUSED,
            publication=stopped.command.publication,
            evidence=(finding.preflight.reason or "attempt-trip",),
        ),
        stopped.snapshot,
        finding.preflight.reason,
        preflight=finding.preflight,
    )


def mutate(
    anchor: Installation,
    operation: Operation,
    expected: Snapshot,
    *,
    ports: ServicePorts | None = None,
    categories: OperationCategories | None = None,
) -> OperationResult:
    """Apply a normal local mutation using the same preflight as explicit refresh."""
    from aitm_core.models.operations import Operation
    from aitm_core.store.backend import OperationResult

    prepared = prepare_mutation(anchor, operation, expected, ports=ports)
    if prepared.outcome != LocalOutcome.COMPLETED:
        return OperationResult(
            CommandResult(
                operation_id=operation.operation_id,
                local=prepared.outcome,
                publication=prepared.publication,
                evidence=prepared.evidence,
            ),
            expected,
            prepared.reason,
        )
    if isinstance(operation, Operation):
        from aitm_core.ext.ownership import ExtensionWriteAuthorizer
        from aitm_core.ext.registry import load_extensions

        services = ports if ports is not None else ServicePorts()
        assert prepared.policy is not None
        try:
            stopped = _stop_before_dispatch(
                anchor, operation, expected, prepared, services
            )
            if stopped is not None:
                return stopped
            categories = _trip_categories(operation, categories)
            services = _compose_attempt_policy(anchor, prepared, services)
            registry = load_extensions(prepared.policy, services.extension_declarations)
            core = services.write_authorization
            authorizer = ExtensionWriteAuthorizer(
                registry, core=core if callable(core) else None
            )
        except ValueError as error:
            reason = str(error)
            return OperationResult(
                CommandResult(
                    operation_id=operation.operation_id,
                    local=LocalOutcome.REFUSED,
                    publication=prepared.publication,
                    evidence=(*prepared.evidence, reason),
                ),
                expected,
                reason,
            )
        ports = replace(services, write_authorization=authorizer)

    admitted = prepared.views.local
    ref = anchor.policy_ref(admitted)
    if ref is None or admitted.observed_commit is None:
        raise UnavailablePort("policy_refresh")
    store = anchor.store.model_copy(update={"code_default_ref": ref})
    target = backend(
        anchor.repository,
        store,
        ports=ports,
        categories=categories,
        code_pin=(ref, admitted.observed_commit),
        reuse_native_prefix=True,
    )
    if isinstance(operation, Operation) and any(
        guard.local_delivery_phase is not None for guard in operation.guards
    ):
        from aitm_core.machine.delivery_fence import installed_local_phase
        from aitm_core.machine.profile import load_profile

        profile = load_profile(prepared.policy)

        def qualify_phase(context, states):
            if (
                context.snapshot != expected
                or context.operation != operation
                or context.operation.request_digest != operation.request_digest
            ):
                return None
            return installed_local_phase(anchor, prepared, profile, context, states)

        target._installed_delivery_phase = qualify_phase
    return CommandService(anchor, target, ports, categories).execute(
        operation, expected, prepared
    )


@dataclass(frozen=True, slots=True)
class CommandService:
    installation: Installation
    target: GitBackend
    ports: ServicePorts | None = None
    categories: OperationCategories | None = None

    def execute(
        self, operation: Operation, expected: Snapshot, prepared: PolicyPreflight
    ) -> OperationResult:
        from aitm_core.models.operations import Operation
        from aitm_core.store.backend import OperationResult
        from aitm_core.store.objects import GitCommandError
        from aitm_core.store.publication import PublicationStatus, Publisher

        publisher = None
        if (
            isinstance(operation, Operation)
            and self.installation.store.planning_remote is not None
        ):
            publisher = Publisher(self.installation, self.ports, self.categories)
            try:
                publisher.retain_request(operation)
            except (GitCommandError, OSError, ValueError) as error:
                reason = f"Could not retain the publication request: {error}"
                return OperationResult(
                    CommandResult(
                        operation_id=operation.operation_id,
                        local=LocalOutcome.UNAVAILABLE,
                        publication=prepared.publication,
                        evidence=(*prepared.evidence, reason),
                    ),
                    expected,
                    reason,
                )

        result = self.target.transact(operation, expected)
        command = result.command
        publication = command.publication
        evidence = (*command.evidence, *prepared.evidence)
        recovery = command.recovery
        if command.local == LocalOutcome.COMPLETED and publisher is not None:
            published = publisher.publish(operation.operation_id)
            if published.status == PublicationStatus.PUBLISHED:
                publication = PublicationOutcome.VERIFIED
            elif published.status != PublicationStatus.NOT_APPLICABLE:
                publication = PublicationOutcome.PENDING
                evidence += (f"Publication {published.status}: {published.reason}",)
                recovery = published.recovery_ref or recovery
            elif publication == PublicationOutcome.NOT_APPLICABLE:
                publication = prepared.publication
        elif (
            command.local == LocalOutcome.COMPLETED
            and publication == PublicationOutcome.NOT_APPLICABLE
        ):
            publication = prepared.publication
        return replace(
            result,
            command=command.model_copy(
                update={
                    "publication": publication,
                    "evidence": evidence,
                    "recovery": recovery,
                }
            ),
        )


def _unique_coordinates(pairs: list[tuple[str, object]]) -> dict[str, object]:
    values = dict(pairs)
    if len(values) != len(pairs):
        raise ValueError("Installation coordinates contain a duplicate field.")
    return values


def load_installation(
    repository: Repository, store: StoreAnchor, descriptor: Path | None = None
) -> Installation:
    """Load C07 coordinates independently of the current story worktree."""
    from aitm_core.models.config import BacklogIssuer, LegacyRoot
    from aitm_core.store.installation import Installation

    if descriptor is None:
        descriptor = repository.common_directory() / "aitm" / "installation.json"
    settings = loads(
        STATE_FILESYSTEM.read(descriptor), object_pairs_hook=_unique_coordinates
    )
    if not isinstance(settings, dict):
        raise ValueError("Installation coordinates require a JSON object.")
    required = {"code_repository", "planning_repository", "bootstrap_source"}
    optional = {"code_remote", "code_remote_ref"}
    if (
        not required.issubset(settings)
        or settings.keys()
        - required
        - optional
        - {"issuer", "legacy_root", "anchor", "accepted_revision"}
        or any(
            not isinstance(settings[key], str) or not settings[key].strip()
            for key in required
        )
        or any(
            settings.get(key) is not None
            and (not isinstance(settings[key], str) or not settings[key].strip())
            for key in optional
        )
    ):
        raise ValueError("Invalid anchored installation coordinates.")
    from aitm_core.models.common import StoreAnchor

    retained_anchor = settings.pop("anchor", None)
    accepted_revision = settings.pop("accepted_revision", None)
    if (
        retained_anchor is not None
        and StoreAnchor.model_validate(retained_anchor) != store
    ):
        raise ValueError(
            "The supplied store anchor differs from the installed authority."
        )
    if accepted_revision is not None:
        repository._oid(accepted_revision)
    issuer = BacklogIssuer.model_validate(settings.pop("issuer", None))
    legacy = settings.pop("legacy_root", None)
    return Installation(
        repository=repository,
        store=store,
        issuer=issuer,
        legacy_root=LegacyRoot.model_validate(legacy) if legacy is not None else None,
        **settings,
    )


def stage_shared_graduation(
    anchor: Installation,
    operation: Operation,
    expected: Snapshot,
    *,
    ports: ServicePorts,
) -> OperationResult:
    """Validate a complete candidate and send it without advancing the local planning ref."""
    from aitm_core.ext.ownership import ExtensionWriteAuthorizer
    from aitm_core.ext.registry import load_extensions
    from aitm_core.store.backend import OperationResult, evaluate_operation
    from aitm_core.store.continuity import ContinuityStatus
    from aitm_core.store.fetch import Freshness
    from aitm_core.store.git_backend import ValidationRejected, _record_path
    from aitm_core.store.objects import GitCommandError
    from aitm_core.store.publication import Publisher

    prepared = prepare_mutation(anchor, operation, expected, ports=ports)
    repo = anchor.repository
    if prepared.outcome == LocalOutcome.COMPLETED:
        stopped = _stop_before_dispatch(anchor, operation, expected, prepared, ports)
        if stopped is not None:
            return stopped
        ports = _compose_attempt_policy(anchor, prepared, ports)

    def result(
        local: LocalOutcome, message: str, recovery: str | None = None
    ) -> OperationResult:
        return OperationResult(
            CommandResult(
                operation_id=operation.operation_id,
                local=local,
                publication=PublicationOutcome.PENDING,
                evidence=(message,),
                recovery=recovery,
            ),
            expected,
            message,
        )

    shared = prepared.views.shared
    code = prepared.views.local
    code_ref = anchor.policy_ref(code)
    if (
        operation.intent.kind != "core.graduated"
        or anchor.store.planning_remote is None
        or prepared.outcome != LocalOutcome.COMPLETED
        or prepared.policy is None
        or shared is None
        or shared.status != ContinuityStatus.VERIFIED
        or shared.valid_tip != expected.revision
        or prepared.views.code_freshness not in {Freshness.FRESH, Freshness.LOCAL_ONLY}
        or code_ref is None
        or code.observed_commit is None
    ):
        return result(
            LocalOutcome.CONFLICT,
            prepared.reason or "The verified shared graduation frontier moved.",
        )

    recovery = None
    try:
        registry = load_extensions(prepared.policy, ports.extension_declarations)
        authorize = ports.write_authorization
        services = replace(
            ports,
            write_authorization=ExtensionWriteAuthorizer(
                registry,
                core=authorize if callable(authorize) else None,
            ),
        )
        store = anchor.store.model_copy(update={"code_default_ref": code_ref})
        target = backend(
            repo, store, ports=services, code_pin=(code_ref, code.observed_commit)
        )
        publisher = Publisher(anchor, services)
        with target._gate(repo, repo.ref) as validate:
            current = target.snapshot()
            if current != expected:
                return result(
                    LocalOutcome.CONFLICT,
                    "The local planning view moved before staging.",
                )
            validate(current, None)
            paths = tuple(item.path for item in operation.change.read_set)
            pinned = repo.read_blobs(current.tree, paths)
            evaluation = evaluate_operation(
                operation, current, pinned, ports=services, categories={}
            )
            if evaluation.outcome != LocalOutcome.COMPLETED:
                return result(
                    evaluation.outcome,
                    evaluation.reason or "Graduation candidate was refused.",
                )
            digest = operation.request_digest
            record = target._record(operation, digest, current, evaluation)
            staged = repo.create_commit(
                current,
                {
                    **evaluation.writes,
                    _record_path(
                        operation.operation_id
                    ): record.model_dump_json().encode(),
                },
                operation.operation_id,
            )
            validate(current, staged)
            publisher.retain_request(operation)
            reference = publisher._recovery_ref(staged.revision)
            publisher._retain_ref(reference, staged.revision)
            recovery = reference
            publisher._push(staged.revision, current.revision)
    except ValidationRejected as error:
        return result(LocalOutcome.CONFLICT, str(error), recovery)
    except (GitCommandError, OSError, ValueError) as error:
        return result(LocalOutcome.UNAVAILABLE, str(error), recovery)
    return result(
        LocalOutcome.COMPLETED,
        "The candidate remains provisional until shared readback.",
        recovery,
    )


def expansion_graduation(installation, owner, ports: ServicePorts | None = None):
    """Compose the production expansion finalizer with the selected Core ports."""
    from functools import partial

    from aitm_core.graduation import FinalizerRegistry, GraduationService
    from aitm_core.rules.expansion import EXPANSION_FINALIZER, build_expansion_related

    registry = FinalizerRegistry().register_candidate_finalizer(
        EXPANSION_FINALIZER,
        1,
        partial(build_expansion_related, installation.repository),
    )
    supplied = ports if ports is not None else ServicePorts()
    return GraduationService(
        installation,
        owner,
        registry=registry,
        ports=replace(supplied, attempt_installation=installation),
    )

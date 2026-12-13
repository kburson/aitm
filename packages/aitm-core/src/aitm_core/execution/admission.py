"""Single-use execution admission against the installed planning authority."""

from collections.abc import Callable
from dataclasses import dataclass, replace
from datetime import UTC, datetime
from hashlib import sha256
from uuid import uuid4

import rfc8785
from pydantic import Field

from aitm_core.models.attempts import (
    AttemptBoundary,
    AttemptRecord,
    AttemptState,
    BindingPurpose,
    ExecutionCandidate,
    ExecutionRecorded,
    ObjectId,
    Positive,
    SourceSnapshot,
    Text,
)
from aitm_core.models.binding import StoryRef
from aitm_core.models.common import CommandResult, LocalOutcome, PublicationOutcome
from aitm_core.models.events import EventActor
from aitm_core.models.evidence import (
    DeliverableCheckEffective,
    LocalVerificationEffective,
    RecoveryVerificationEffective,
)
from aitm_core.models.operations import (
    AuthorityOrigin,
    FinalizationIntent,
    Operation,
    OperationCategory,
    OperationOwner,
    PreflightOutcome,
    PreflightResult,
    ReadExpectation,
    RelatedWriteSet,
    WriteAuthorization,
    story_event_path,
)
from aitm_core.models.verification import (
    DELIVERABLE_ACTION,
    MANAGED_EXECUTOR,
    RECOVERY_ACTION,
    DeliverableVerificationSubject,
)
from aitm_core.reducers.evidence import qualify_deliverable_holder
from aitm_core.relationships import EventContext, StoryGraph, read_graph
from aitm_core.rules.trips import _append, admission_commit, current_attempt
from aitm_core.services import PolicyPreflight, ServicePorts, mutate, preflight_policy
from aitm_core.store.backend import OperationResult, Snapshot
from aitm_core.store.continuity import ContinuityStatus
from aitm_core.store.deliverable_binding import observe_deliverable_source
from aitm_core.store.fetch import Freshness, _direct_ref, _is_ancestor
from aitm_core.store.installation import Installation
from aitm_core.store.objects import GitCommandError
from aitm_core.store.workspace import AuthorityUnavailable, BindingConflict, Workspace
from aitm_core.verification.checks import pin_deliverable_subject
from aitm_core.verification.spend import EFFECTIVE_EVENT, check_request_id, check_spend


class ExecutionRequest(AttemptBoundary):
    story: Positive
    binding: Text
    session: Text
    request_id: Text
    action_key: Text
    executor: Text
    candidate: ExecutionCandidate
    deliverable_subject: DeliverableVerificationSubject | None = Field(
        default=None, exclude_if=lambda value: value is None
    )

    recovery_authority_id: Text | None = Field(
        default=None, exclude_if=lambda value: value is None
    )

    @property
    def execution_id(self) -> str:
        return sha256(
            rfc8785.dumps(
                [
                    self.story,
                    self.attempt,
                    self.generation,
                    self.binding,
                    self.session,
                    self.request_id,
                ]
            )
        ).hexdigest()


@dataclass(frozen=True, slots=True)
class Admission:
    request: ExecutionRequest
    execution_id: str
    authority_store: str
    authority_ref: str
    admission_commit: ObjectId


@dataclass(frozen=True, slots=True)
class AdmissionResult:
    command: CommandResult
    admission: Admission | None = None


@dataclass(frozen=True, slots=True)
class _View:
    snapshot: Snapshot
    policy: str
    graph: StoryGraph
    attempt: AttemptRecord
    checked: PolicyPreflight


def check_candidate(service, request: ExecutionRequest, view: _View) -> SourceSnapshot:
    if (
        isinstance(request, ExecutionRequest)
        and request.action_key == DELIVERABLE_ACTION
    ):
        return service._check_deliverable(request, view)
    if (
        isinstance(request, ExecutionRequest)
        and request.recovery_authority_id is not None
    ):
        return service._check_recovery(request, view).binding.source
    return service._check_candidate(request, view.attempt)


@dataclass(frozen=True, slots=True)
class AdmissionService:
    installation: Installation
    ports: ServicePorts = ServicePorts()
    verify_capture: Callable[[ExecutionRequest], bool] | None = None

    @property
    def workspace(self) -> Workspace:
        return Workspace(self.installation)

    def _view(self, request: ExecutionRequest, *, historical: bool = False) -> _View:
        policy = preflight_policy(self.installation, ports=self.ports)
        repo = self.installation.repository
        snapshot = repo.tip()
        shared = policy.views.shared
        if (
            policy.outcome != LocalOutcome.COMPLETED
            or policy.policy is None
            or policy.views.planning.observed_commit != snapshot.revision
            or policy.views.code_freshness
            not in (Freshness.FRESH, Freshness.LOCAL_ONLY)
            or self.installation.store.planning_remote is not None
            and (
                shared is None
                or shared.status != ContinuityStatus.VERIFIED
                or shared.valid_tip != snapshot.revision
            )
        ):
            raise AuthorityUnavailable("Fresh execution authority is unavailable.")
        graph = read_graph(repo, snapshot)
        state = graph.states.get(request.story)
        attempt = current_attempt(state) if state is not None else None
        if historical and state is not None:
            domain = state.domains.get("attempts")
            attempt = (
                domain.attempts.get(request.attempt)
                if isinstance(domain, AttemptState)
                else None
            )
        if (
            attempt is None
            or attempt.started.attempt != request.attempt
            or (
                not historical
                and (attempt.generation, attempt.binding)
                != (request.generation, request.binding)
            )
        ):
            raise BindingConflict(
                "Execution requires the current attempt and generation."
            )
        return _View(snapshot, policy.policy.source.digest, graph, attempt, policy)

    def _binding(self, request: ExecutionRequest):
        return self.workspace.require(
            StoryRef(story=request.story),
            request.binding,
            request.generation,
            request.session,
        )

    def _check_candidate(
        self, request: ExecutionRequest, attempt: AttemptRecord
    ) -> SourceSnapshot:
        binding = self._binding(request)
        if (
            (
                request.deliverable_subject is not None
                or request.recovery_authority_id is not None
            )
            or binding.purpose != BindingPurpose.IMPLEMENTATION
            or binding.attempt != request.attempt
            or binding.source is None
            or binding.source != attempt.source
            or binding.branch is None
            or attempt.closed
            or attempt.clock_mode != "active"
            or (attempt.started.provisional and attempt.reconciliation is None)
        ):
            raise BindingConflict(
                "Execution requires the current active implementation binding."
            )
        repo = self.installation.repository
        source = request.candidate.source
        if (
            _direct_ref(repo, binding.branch) != source.commit
            or repo.read_tree(source.commit).tree != source.tree
            or _is_ancestor(repo, binding.source.commit, source.commit) is not True
        ):
            raise BindingConflict(
                "The exact execution candidate is stale or unrelated."
            )
        if request.candidate.capture_manifest is not None and (
            self.verify_capture is None or self.verify_capture(request) is not True
        ):
            raise BindingConflict("The exact capture manifest is unavailable or stale.")
        return binding.source

    def _check_deliverable(
        self, request: ExecutionRequest, view: _View
    ) -> SourceSnapshot:
        binding = self._binding(request)
        subject = request.deliverable_subject
        attempt = view.attempt
        store = self.installation.store
        state = view.graph.states[request.story]
        if (
            subject is None
            or request.recovery_authority_id is not None
            or request.executor != MANAGED_EXECUTOR
            or (
                subject.story,
                subject.attempt,
                subject.generation,
                subject.binding,
                subject.source,
            )
            != (
                request.story,
                request.attempt,
                request.generation,
                request.binding,
                request.candidate.source,
            )
            or binding.session != request.session
            or attempt.closed
            or attempt.clock_mode != "active"
            or (attempt.started.provisional and attempt.reconciliation is None)
            or not qualify_deliverable_holder(
                state,
                binding,
                authority_store=store.store_uuid,
                authority_ref=store.planning_ref,
            )
            or binding.source != subject.source
            or request.candidate.capture_manifest is None
        ):
            raise BindingConflict(
                "Execution requires the exact active Spike holder and capture."
            )
        observe_deliverable_source(
            self.installation, subject.source, checked=view.checked
        )
        self._deliverable_reads(request, view)
        if self.verify_capture is None or self.verify_capture(request) is not True:
            raise BindingConflict(
                "The exact deliverable capture or environment is stale."
            )
        return subject.source

    def _check_recovery(self, request: ExecutionRequest, view: _View):
        from aitm_core.verification.recovery import request_id, require_recovery_holder

        binding = self._binding(request)
        if (
            binding.purpose != BindingPurpose.EVIDENCE
            or request.action_key != RECOVERY_ACTION
            or request.executor != MANAGED_EXECUTOR
            or request.deliverable_subject is not None
            or request.candidate.capture_manifest is None
            or request.recovery_authority_id != binding.recovery_authority
            or view.attempt.closed
            or view.attempt.clock_mode != "active"
        ):
            raise BindingConflict(
                "Execution requires the exact active recovery binding."
            )
        holder = require_recovery_holder(
            self.installation, view.checked, view.snapshot, binding
        )
        if (
            request.request_id != request_id(holder)
            or request.candidate.source != holder.work_pin.work
            or self.verify_capture is None
            or self.verify_capture(request) is not True
        ):
            raise BindingConflict("The exact recovery request or capture changed.")
        return holder

    def _deliverable_reads(self, request: ExecutionRequest, view: _View):
        try:
            return pin_deliverable_subject(
                self.installation.repository,
                view.snapshot,
                view.graph.states[request.story],
                request.deliverable_subject,
                view.policy,
            )
        except ValueError as error:
            raise BindingConflict(str(error)) from error

    def _spend(self, request: ExecutionRequest, view: _View):
        store = self.installation.store
        subject = request.deliverable_subject
        slot = subject.slot(store.store_uuid, store.planning_ref, view.policy)
        spend = check_spend(
            view.graph.states[request.story],
            view.attempt,
            slot,
            store=store.store_uuid,
            ref=store.planning_ref,
        )
        return slot, spend

    def _record_effective(
        self,
        admission: Admission,
        observed: ExecutionRecorded,
        authenticate_receipt: Callable[[], bool],
    ) -> CommandResult:
        request = admission.request
        with self.workspace.lock():
            view = self._view(request)
            check_candidate(self, request, view)
            slot, spend = self._spend(request, view)
            if (
                spend.effective is not None
                or spend.latest != observed
                or self._history(view, request)[-1:] != (observed,)
                or (observed.phase, observed.outcome) != ("finished", "passed")
                or observed.admission_commit != admission.admission_commit
                or observed.proof is None
            ):
                raise BindingConflict(
                    "The effective check no longer owns its latest spend."
                )
            marker = DeliverableCheckEffective(
                attempt=request.attempt,
                generation=request.generation,
                binding=request.binding,
                execution_id=request.execution_id,
                slot_digest=slot,
                ordinal=spend.ordinal,
                admission_commit=admission.admission_commit,
                capture_manifest=request.candidate.capture_manifest,
                receipt_proof=observed.proof,
                policy_digest=view.policy,
            )

            def confirm_effective() -> None:
                check_candidate(self, request, view)
                if not authenticate_receipt():
                    raise BindingConflict("The observed deliverable receipt changed.")

            command = self._commit(
                view,
                self._build(
                    view,
                    request,
                    EFFECTIVE_EVENT,
                    marker,
                    proof_reads=self._deliverable_reads(request, view),
                ),
                confirm=confirm_effective,
            ).command
            if self._published(command):
                verified = self._view(request)
                if self._spend(request, verified)[1].effective != marker:
                    raise AuthorityUnavailable(
                        "Durable check effectiveness is absent from readback."
                    )
            return command

    def _record_local_effective(
        self, admission: Admission, observed: ExecutionRecorded
    ):
        from aitm_core.verification.local_candidate import (
            LOCAL_EFFECTIVE,
            observe_local_execution,
            qualify_local_candidate,
        )

        request = admission.request
        with self.workspace.lock():
            view = self._view(request)
            state = view.graph.states[request.story]
            if (
                self._history(view, request)[-1:] != (observed,)
                or self._receipt(view, request, observed) != admission
                or observed.admission_commit != admission.admission_commit
            ):
                raise BindingConflict("The local run's observed admission changed.")
            from aitm_core.reducers.evidence import EvidenceState

            evidence = state.domains.get("evidence")
            if isinstance(evidence, EvidenceState) and any(
                row.payload.execution_id == request.execution_id
                for row in evidence.facts.get(LOCAL_EFFECTIVE, ())
            ):
                raise BindingConflict("Local verification is already recorded.")

            def observe():
                check_candidate(self, request, view)
                return observe_local_execution(
                    self.installation,
                    binding=self._binding(request),
                    checked=view.checked,
                    snapshot=view.snapshot,
                    state=state,
                    execution=observed,
                )

            pinned = observe()
            marker = LocalVerificationEffective.model_validate(pinned[0].model_dump())

            def confirm():
                if observe() != pinned:
                    raise BindingConflict("The exact local verification proof changed.")

            operation = self._build(view, request, LOCAL_EFFECTIVE, marker)
            command = self._commit(view, operation, confirm=confirm).command
            if self._published(command):
                retained = self._view(request)
                raw = retained.graph.logs[story_event_path(request.story)]
                if raw is None:
                    raise AuthorityUnavailable(
                        "The effective local proof is absent from readback."
                    )
                current = qualify_local_candidate(
                    self.installation,
                    binding=self._binding(request),
                    checked=retained.checked,
                    snapshot=retained.snapshot,
                    raw=raw,
                )
                if (
                    current.admission != pinned[0]
                    or current.effect.marker.operation_id != operation.operation_id
                ):
                    raise AuthorityUnavailable(
                        "The effective local proof is absent from readback."
                    )
            return command

    def _history(self, view: _View, request: ExecutionRequest):
        history = view.attempt.executions.get(request.execution_id, ())
        if history:
            first = history[0]
            if (
                first.request_id != request.request_id
                or first.generation != request.generation
                or first.action_key != request.action_key
                or first.executor != request.executor
                or first.candidate != request.candidate
                or first.recovery_authority_id != request.recovery_authority_id
                or first.authority_store != self.installation.store.store_uuid
                or first.authority_ref != self.installation.store.planning_ref
            ):
                raise BindingConflict(
                    "The retained execution request has different authority."
                )
        return history

    def _receipt(self, view: _View, request: ExecutionRequest, fact: ExecutionRecorded):
        commit = admission_commit(
            self.installation.repository, view.snapshot, view.graph, request.story, fact
        )
        return Admission(
            request, fact.execution_id, fact.authority_store, fact.authority_ref, commit
        )

    def _build(
        self,
        view: _View,
        request: ExecutionRequest,
        kind: str,
        *facts,
        observations=(),
        proof_reads=(),
        category=OperationCategory.NORMAL,
    ):
        owner = OperationOwner(
            actor=EventActor(kind="tool", harness="aitm-core", session=request.session),
            binding=request.binding,
            generation=request.generation,
        )
        context = EventContext(
            uuid4().hex, owner, datetime.now(UTC).isoformat(), view.policy
        )
        path = story_event_path(request.story)
        raw = view.graph.logs[path]
        if request.recovery_authority_id is not None and kind in {
            "core.execution.admit",
            "core.execution.start",
        }:
            holder = self._check_recovery(request, view)
            proof_reads = tuple(read for read in holder.reads if read.path != path)
        reads = (
            ReadExpectation(path=path, digest=sha256(raw).hexdigest()),
            *proof_reads,
        )
        append = _append(
            context,
            view.graph.states[request.story],
            raw,
            [
                *(
                    (EFFECTIVE_EVENT, fact, "effective")
                    if isinstance(fact, DeliverableCheckEffective)
                    else (kind, fact, "effective")
                    if isinstance(
                        fact,
                        (LocalVerificationEffective, RecoveryVerificationEffective),
                    )
                    else ("core.execution.recorded", fact, fact.phase)
                    for fact in facts
                ),
                *(
                    ("core.activity.recorded", fact, f"activity-{i}")
                    for i, fact in enumerate(observations)
                ),
            ],
            include_null_data=bool(observations),
        )
        return Operation(
            operation_id=context.operation,
            owner=owner,
            policy_digest=view.policy,
            category=category,
            intent=FinalizationIntent(
                kind=kind,
                version=1,
                payload=facts[-1].model_dump_json().encode(),
                related_preconditions=reads,
            ),
            change=RelatedWriteSet(read_set=reads, events=(append,)),
        )

    def _commit(
        self,
        view: _View,
        operation: Operation,
        *,
        confirm: Callable[[], None] | None = None,
    ) -> OperationResult:
        if operation.intent.kind in {"core.execution.admit", "core.execution.start"}:
            recorded = ExecutionRecorded.model_validate_json(operation.intent.payload)
            if recorded.recovery_authority_id is not None:
                request = ExecutionRequest(
                    story=operation.change.events[0].story,
                    attempt=recorded.attempt,
                    generation=recorded.generation,
                    binding=operation.owner.binding,
                    session=operation.owner.actor.session,
                    request_id=recorded.request_id,
                    action_key=recorded.action_key,
                    executor=recorded.executor,
                    candidate=recorded.candidate,
                    recovery_authority_id=recorded.recovery_authority_id,
                )
                if request.execution_id != recorded.execution_id:
                    raise BindingConflict(
                        "The retained recovery execution identity changed."
                    )

                def confirm():
                    self._check_recovery(request, view)

        def authorize(owner, change):
            allowed = owner == operation.owner and change == operation.change
            reason = None
            if allowed and confirm is not None:
                try:
                    confirm()
                except (OSError, ValueError, GitCommandError) as error:
                    allowed, reason = False, str(error)
            return WriteAuthorization(
                allowed=allowed, origin=AuthorityOrigin.REGISTERED, reason=reason
            )

        ports = replace(self.ports, write_authorization=authorize)
        categories = None
        if operation.category == OperationCategory.STOP_RECONCILIATION:

            def check(context):
                return PreflightResult(
                    outcome=PreflightOutcome.PASSED
                    if context.operation == operation
                    else PreflightOutcome.BLOCKED,
                    origin=AuthorityOrigin.REGISTERED,
                )

            ports = replace(ports, attempt_preflight=check)
            categories = {(operation.intent.kind, 1): operation.category}

        return mutate(
            self.installation,
            operation,
            view.snapshot,
            ports=ports,
            categories=categories,
        )

    def _published(self, command: CommandResult) -> bool:
        expected = (
            PublicationOutcome.VERIFIED
            if self.installation.store.planning_remote is not None
            else PublicationOutcome.NOT_APPLICABLE
        )
        return (
            command.local == LocalOutcome.COMPLETED and command.publication == expected
        )

    def _result(self, request: ExecutionRequest, outcome: LocalOutcome, reason: str):
        return CommandResult(
            operation_id=request.execution_id, local=outcome, evidence=(reason,)
        )

    def admit(
        self, request: ExecutionRequest, *, allow_deliverable_retry: bool = False
    ) -> AdmissionResult:
        """Grant one exact request using the current authority ref and attempt tail."""
        try:
            with self.workspace.lock():
                view = self._view(request)
                source = check_candidate(self, request, view)
                if request.action_key == DELIVERABLE_ACTION:
                    slot, spend = self._spend(request, view)
                    expected = check_request_id(
                        slot, spend.next_ordinal(retry=allow_deliverable_retry)
                    )
                    if request.request_id != expected:
                        raise BindingConflict(
                            "The exact deliverable spend ordinal is stale."
                        )
                history = self._history(view, request)
                if history:
                    admission = self._receipt(view, request, history[0])
                    command = CommandResult(
                        operation_id=request.execution_id,
                        local=LocalOutcome.COMPLETED,
                        publication=PublicationOutcome.VERIFIED
                        if self.installation.store.planning_remote is not None
                        else PublicationOutcome.NOT_APPLICABLE,
                    )
                    return AdmissionResult(command, admission)
                prepared = ExecutionRecorded(
                    attempt=request.attempt,
                    generation=request.generation,
                    execution_id=request.execution_id,
                    request_id=request.request_id,
                    action_key=request.action_key,
                    executor=request.executor,
                    authority_store=self.installation.store.store_uuid,
                    authority_ref=self.installation.store.planning_ref,
                    expected_prior_version=view.snapshot.revision,
                    source=source,
                    candidate=request.candidate,
                    recovery_authority_id=request.recovery_authority_id,
                    phase="prepared",
                )
                admitted = prepared.model_copy(
                    update={
                        "phase": "admitted",
                        "proof": f"planning:{view.snapshot.revision}",
                    }
                )
                operation = self._build(
                    view, request, "core.execution.admit", prepared, admitted
                )
                result = self._commit(view, operation)
                if not self._published(result.command):
                    return AdmissionResult(result.command)
                verified = self._view(request)
                history = self._history(verified, request)
                if not history:
                    raise AuthorityUnavailable(
                        "The exact admission is absent from authoritative readback."
                    )
                return AdmissionResult(
                    result.command, self._receipt(verified, request, history[0])
                )
        except (AuthorityUnavailable, GitCommandError, OSError) as error:
            return AdmissionResult(
                self._result(request, LocalOutcome.UNAVAILABLE, str(error))
            )
        except BindingConflict as error:
            return AdmissionResult(
                self._result(request, LocalOutcome.REFUSED, str(error))
            )
        except ValueError as error:
            return AdmissionResult(
                self._result(request, LocalOutcome.INTEGRITY_ERROR, str(error))
            )

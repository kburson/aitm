"""Typed evidence and provenance payloads for the installed Core event registry."""

from datetime import datetime
from typing import Annotated, Literal, Self

from pydantic import AfterValidator, BaseModel, ConfigDict, Field, model_validator

from aitm_core.models.attempts import (
    BindingPurpose,
    ExecutionCandidate,
    ObjectId,
    RecoveryBinding,
    SourceSnapshot,
)
from aitm_core.models.config import DeliveryTarget
from aitm_core.models.deliverable_validation import DeliverableValidationRef
from aitm_core.models.events import UTC_TIMESTAMP, EventActor
from aitm_core.models.lifecycle import (
    Commit,
    Digest,
    Positive,
    RepositoryPath,
    Text,
    WorkflowObservation,
)
from aitm_core.models.source_review import DeliverableReviewQualification
from aitm_core.reviews.topology import Participant


def _utc(value: str) -> str:
    if not UTC_TIMESTAMP.fullmatch(value):
        raise ValueError("an explicit UTC timestamp is required")
    datetime.fromisoformat(value)
    return value


UtcText = Annotated[str, AfterValidator(_utc)]
Nonnegative = Annotated[float, Field(ge=0, allow_inf_nan=False)]
Count = Annotated[int, Field(ge=0)]
Proofs = Annotated[tuple[Text, ...], Field(min_length=1)]
ReviewLevel = Literal["sar", "spr", "xpr"]
Result = Literal["pass", "fail", "unavailable", "uncertain"]


class EvidenceFact(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)


class IdeaCreated(EvidenceFact):
    path: RepositoryPath
    tags: tuple[Text, ...] = ()


class DraftObserved(EvidenceFact):
    path: RepositoryPath
    reason: Text | None = None


class SourceCommitEvidence(EvidenceFact):
    baseline: SourceSnapshot
    candidate: SourceSnapshot
    commits: Annotated[tuple[ObjectId, ...], Field(min_length=1)]


class ComposedSourceReceipt(EvidenceFact):
    """Source eligibility for one accepted managed integration owner."""

    story: Positive
    attempt: Text
    generation: Positive
    binding: Text
    attempt_source: SourceSnapshot
    branch: Annotated[str, Field(pattern=r"^refs/heads/[^\s]+$")]
    incarnation: Text
    upstream: DeliveryTarget
    upstream_incarnation: Text | None
    provisioned_base: ObjectId
    upstream_source: SourceSnapshot
    candidate: SourceSnapshot
    deliveries: Annotated[tuple[Digest, ...], Field(min_length=1)]
    bootstrap: ObjectId | None
    refresh: ObjectId | None

    @model_validator(mode="after")
    def exact_composition(self) -> Self:
        if (
            self.upstream.ref == self.branch
            or self.upstream_source.tree == self.candidate.tree
            or len(set(self.deliveries)) != len(self.deliveries)
        ):
            raise ValueError(
                "Composition requires a distinct upstream and verified nonempty delta."
            )
        return self


class CandidateAdmissionEvidence(EvidenceFact):
    attempt: Text
    generation: Positive
    candidate: ExecutionCandidate
    execution_id: Text
    execution_proof: Text
    pull_request: Positive
    repository: Text
    target: Text
    base: ObjectId
    hosted_tested: SourceSnapshot


class LocalCandidateAdmissionEvidence(EvidenceFact):
    attempt: Text
    generation: Positive
    binding: Text
    repository: Text
    target: Annotated[str, Field(pattern=r"^refs/heads/[^\s]+$")]
    target_base: SourceSnapshot
    branch: Annotated[str, Field(pattern=r"^refs/heads/[^\s]+$")]
    authority_store: Text
    authority_ref: Text
    policy_digest: Digest
    workflow_digest: Digest
    policy_snapshot: SourceSnapshot
    candidate: ExecutionCandidate
    execution_id: Digest
    admission_commit: ObjectId
    execution_proof: Text

    @model_validator(mode="after")
    def require_exact_local_inputs(self) -> Self:
        if (
            self.candidate.capture_manifest is None
            or self.target == self.branch
            or self.authority_ref in {self.target, self.branch}
        ):
            raise ValueError(
                "Local verification requires distinct literal refs and an exact capture."
            )
        return self


class LocalVerificationEffective(LocalCandidateAdmissionEvidence):
    """One authenticated post-dispatch execution becomes eligible for local review."""


class LocalDeliveryPhaseUse(EvidenceFact):
    delivery_event: Text
    receipt_digest: Digest


class GuardEvaluated(EvidenceFact):
    operation: Text
    read_set_digest: Digest
    policy_digest: Digest
    workflow: WorkflowObservation
    slot: Text
    guard: Text
    guard_version: Text
    ok: bool
    code: Text
    reason: Text | None = None
    mode: Literal["enforce", "advisory"]
    source_commits: SourceCommitEvidence | None = Field(
        default=None, exclude_if=lambda value: value is None
    )
    composed_source: ComposedSourceReceipt | None = Field(
        default=None, exclude_if=lambda value: value is None
    )
    candidate_admission: CandidateAdmissionEvidence | None = Field(
        default=None, exclude_if=lambda value: value is None
    )
    local_candidate_admission: LocalCandidateAdmissionEvidence | None = Field(
        default=None, exclude_if=lambda value: value is None
    )
    deliverable: DeliverableReviewQualification | None = Field(
        default=None, exclude_if=lambda value: value is None
    )

    local_delivery_phase: LocalDeliveryPhaseUse | None = Field(
        default=None, exclude_if=lambda value: value is None
    )

    @model_validator(mode="after")
    def exact_deliverable(self) -> Self:
        composed = self.composed_source
        admission = self.candidate_admission
        if composed is not None and (
            self.guard != "core.dev.review-candidate-current"
            or not self.ok
            or self.source_commits is not None
            or self.local_candidate_admission is not None
            or self.local_delivery_phase is not None
            or self.deliverable is not None
            or admission is not None
            and (
                admission.attempt,
                admission.generation,
                admission.repository,
                admission.target,
                admission.base,
                admission.candidate.source,
            )
            != (
                composed.attempt,
                composed.generation,
                composed.upstream.repository,
                composed.upstream.ref,
                composed.upstream_source.commit,
                composed.candidate,
            )
        ):
            raise ValueError(
                "The candidate guard has incompatible composed-source proof."
            )
        local = self.local_candidate_admission
        if self.local_delivery_phase is not None and (
            self.guard != "core.delivery.verified"
            or self.slot != "onEnter"
            or not self.ok
            or self.workflow.terminal
            or self.source_commits is not None
            or self.candidate_admission is not None
            or local is not None
            or self.deliverable is not None
        ):
            raise ValueError("The local completion entry has incompatible proof.")
        if local is not None and (
            self.candidate_admission is not None
            or self.deliverable is not None
            or self.guard != "core.dev.review-candidate-current"
            or self.slot != "onEnter"
            or self.workflow.state_id != "review"
            or not self.ok
            or self.policy_digest != local.policy_digest
            or self.workflow.revision != local.workflow_digest
            or self.source_commits is None
            or self.source_commits.baseline != local.target_base
            or self.source_commits.candidate != local.candidate.source
        ):
            raise ValueError("The local Review-entry guard has incompatible proof.")
        if self.deliverable is not None and (
            self.guard != "core.dev.review-candidate-current"
            or not self.ok
            or self.policy_digest != self.deliverable.policy_digest
            or self.source_commits is not None
            or self.candidate_admission is not None
        ):
            raise ValueError(
                "The passing deliverable candidate guard has incompatible proof."
            )
        return self


class ActionScope(EvidenceFact):
    origin_operation: Text
    owner: Text
    action_id: Text
    target_version: Positive
    owner_version: Text
    attempt: Text | None
    workflow: WorkflowObservation

    @property
    def key(self) -> tuple[str, str, str, int]:
        return self.origin_operation, self.owner, self.action_id, self.target_version


class ActionCompleted(ActionScope):
    outcome: Literal["completed"]
    proof_refs: Proofs


class ActionFailed(ActionScope):
    outcome: Literal["failed", "unavailable", "uncertain"]
    proof_refs: Proofs


class ProvisionalImplementation(EvidenceFact):
    start_event: Text
    attempt_generation: Positive
    prior_binding: Text
    prior_generation: Positive
    git_directory: Text
    authority_ref: Text
    plan_event: Text
    plan_path: RepositoryPath
    plan_generation: Positive
    plan_raw_digest: Digest
    plan_digest: Digest
    policy: Digest


class ImplementationSession(EvidenceFact):
    authority_store: Text
    source: SourceSnapshot
    participant: Participant | None = None
    provisional: ProvisionalImplementation | None = Field(
        default=None, exclude_if=lambda value: value is None
    )


class DeliverableSession(EvidenceFact):
    authority_store: Text
    authority_ref: Text
    source: SourceSnapshot
    participant: Participant


class SessionStarted(EvidenceFact):
    session: Text
    generation: Positive
    attempt: Text | None
    purpose: Literal[
        BindingPurpose.PLANNING,
        BindingPurpose.IMPLEMENTATION,
        BindingPurpose.DELIVERABLE,
    ]
    binding: Text
    worktree: Text
    branch: Text | None
    head: Commit
    allowed_paths: tuple[RepositoryPath, ...]
    implementation: ImplementationSession | None = Field(
        default=None, exclude_if=lambda value: value is None
    )

    deliverable: DeliverableSession | None = Field(
        default=None, exclude_if=lambda value: value is None
    )

    @model_validator(mode="after")
    def exact_implementation_session(self) -> Self:
        detail = self.implementation
        if detail is not None and self.deliverable is not None:
            raise ValueError(
                "Session authority cannot mix implementation and deliverable details."
            )
        if detail is not None and (
            self.purpose != BindingPurpose.IMPLEMENTATION
            or self.attempt is None
            or self.branch is None
            or self.head != detail.source.commit
            or detail.participant is not None
            and detail.participant.session != self.session
        ):
            raise ValueError(
                "Implementation session authority disagrees with its binding."
            )
        if (
            detail is not None
            and (provisional := detail.provisional) is not None
            and (
                detail.participant is None
                or not detail.participant.namespace.strip()
                or not detail.participant.provider.strip()
                or self.binding != provisional.prior_binding
                or self.generation != provisional.prior_generation + 1
                or self.generation <= provisional.attempt_generation
                or self.allowed_paths != (provisional.plan_path,)
            )
        ):
            raise ValueError("Provisional reservation disagrees with its exact scope.")
        deliverable = self.deliverable
        if deliverable is not None and (
            self.purpose != BindingPurpose.DELIVERABLE
            or self.attempt is None
            or not self.attempt.strip()
            or self.branch is not None
            or self.head != deliverable.source.commit
            or deliverable.participant.session != self.session
            or not all(
                value.strip()
                for value in (
                    deliverable.authority_store,
                    deliverable.authority_ref,
                    deliverable.participant.namespace,
                    deliverable.participant.session,
                    deliverable.participant.provider,
                )
            )
        ):
            raise ValueError(
                "Deliverable session authority disagrees with its binding."
            )
        return self


class EvidenceSessionStarted(RecoveryBinding):
    session: Text
    worktree: Text
    branch: Text | None
    allowed_paths: tuple[RepositoryPath, ...]

    @model_validator(mode="after")
    def exact_recovery_scope(self) -> Self:
        if self.consumption is not None and (
            self.branch is not None or self.allowed_paths
        ):
            raise ValueError(
                "Evidence custody permits no implementation branch or authored paths."
            )
        return self


class SessionEnded(EvidenceFact):
    session: Text
    generation: Positive
    attempt: Text | None
    binding: Text
    reason: Text


class AttemptObservation(EvidenceFact):
    attempt: Text
    generation: Positive


class ExpansionReserved(AttemptObservation):
    reservation: Text
    intent: Text
    holder: Text
    dependency: Positive | None = None


class ExpansionReservationResolved(AttemptObservation):
    reservation: Text
    disposition: Literal["linked", "no-child"]
    child: Positive | None = None
    proof_refs: Proofs


class ExpansionCustody(AttemptObservation):
    reservation: Text
    semantic_key: Digest
    disposition: Literal["sender-fenced", "issued", "no-child"]
    authority: Literal["local-allocation", "protocol-no-send", "provider-claim"]
    verified_at: Commit
    claim: Text | None = None
    issue: Positive | None = None
    fence: Text | None = None
    absence: Text | None = None
    proof_refs: Proofs

    @model_validator(mode="after")
    def exact_proof_shape(self) -> Self:
        if self.authority != "provider-claim":
            valid = self.disposition == "no-child" and all(
                field is None
                for field in (self.claim, self.issue, self.fence, self.absence)
            )
        elif self.claim is None:
            valid = False
        elif self.disposition == "issued":
            valid = (
                self.issue is not None and self.fence is None and self.absence is None
            )
        elif self.disposition == "sender-fenced":
            valid = (
                self.issue is None and self.fence is not None and self.absence is None
            )
        else:
            valid = (
                self.issue is None
                and self.fence is not None
                and self.absence is not None
            )
        proof = {
            "local-allocation": f"local-allocation-fenced:{self.verified_at}",
            "protocol-no-send": f"protocol-no-send:{self.verified_at}",
            "provider-claim": {
                "sender-fenced": f"provider-fence:{self.fence}",
                "issued": f"issued-ownership:{self.verified_at}",
                "no-child": f"ordered-provider-observation:{self.verified_at}",
            }[self.disposition],
        }[self.authority]
        if not valid or self.proof_refs != (proof,):
            raise ValueError("The custody disposition and authority proof disagree.")
        return self


class ExpansionRecorded(AttemptObservation):
    reservation: Text
    child: Positive
    kind: Literal["defect", "story"]
    reason: Text


class ExpansionResolved(AttemptObservation):
    child: Positive
    disposition: Text
    dependency: Positive
    proof_refs: Proofs


class TripRecorded(AttemptObservation):
    cause: Literal["second-expansion", "nested-expansion", "time-limit"]
    child_attempt: Text | None = None
    observed_hours: Nonnegative | None = None
    coverage: Text
    detected_at: UtcText
    proof_refs: Proofs


class TripDecided(AttemptObservation):
    decision: Literal["scrap", "refactor"]
    rationale: Text
    analysis_path: RepositoryPath
    expansion_disposition: Text | None = None


class PivotRecorded(EvidenceFact):
    by: EventActor
    reason: Text
    scope_change: Text


class SourceObservation(AttemptObservation):
    source: SourceSnapshot


class TestReceipt(SourceObservation):
    receipt_id: Text
    source_ref: Text
    clean_input: bool
    command: Annotated[tuple[Text, ...], Field(min_length=1)]
    policy_digest: Digest
    lane: Text
    assurance: Text
    started_at: UtcText | None
    ended_at: UtcText | None
    result: Result
    output_digest: Digest | None


class ReviewSubject(SourceObservation):
    deliverable: DeliverableReviewQualification | None = Field(
        default=None, exclude_if=lambda value: value is None
    )

    @model_validator(mode="after")
    def exact_deliverable_subject(self) -> Self:
        if self.deliverable is not None and (
            self.source,
            self.attempt,
            self.generation,
        ) != (
            self.deliverable.research_snapshot,
            self.deliverable.attempt,
            self.deliverable.generation,
        ):
            raise ValueError(
                "The review event differs from the qualified research snapshot or attempt."
            )
        return self


class ReviewRecorded(ReviewSubject):
    review_id: Text
    verdict: Literal["pass", "changes"]
    reviewer_ref: Text
    proof_refs: Proofs
    capsule_digest: Digest | None = Field(
        default=None, exclude_if=lambda value: value is None
    )


class RecoveryReviewAdmission(EvidenceFact):
    authority_id: Text
    close_event: Text
    reopen_event: Text
    holder_event: Text
    binding: Text
    verification_event: Text
    recorded_event: Text
    capsule_digest: Digest


class ReviewReconstructed(SourceObservation):
    review_id: Text
    original_generation: Positive
    original_entry: Text
    original_activation: Text
    original_stop: Text
    original_activation_at: UtcText
    original_stop_at: UtcText
    original_reviewed_at: UtcText | None = Field(
        default=None, exclude_if=lambda value: value is None
    )
    execution_id: Digest
    execution_proof: Text
    capture_manifest: Digest
    custody: RecoveryReviewAdmission


class ReviewActivated(ReviewSubject):
    review_id: Text
    candidate_admission: CandidateAdmissionEvidence | None = Field(
        default=None, exclude_if=lambda value: value is None
    )
    local_candidate_admission: LocalCandidateAdmissionEvidence | None = Field(
        default=None, exclude_if=lambda value: value is None
    )
    activation_capture: Digest | None = Field(
        default=None, exclude_if=lambda value: value is None
    )
    reviewed_generation: Positive | None = Field(
        default=None, exclude_if=lambda value: value is None
    )
    policy_digest: Digest
    proof_refs: Proofs
    reason: Text
    deliverable_guard_event_id: Text | None = Field(
        default=None, exclude_if=lambda value: value is None
    )
    recovery_admission: RecoveryReviewAdmission | None = Field(
        default=None, exclude_if=lambda value: value is None
    )

    @model_validator(mode="after")
    def exact_recovery_admission(self) -> Self:
        if self.recovery_admission is not None and (
            self.activation_capture is None
            or any(
                value is not None
                for value in (
                    self.candidate_admission,
                    self.local_candidate_admission,
                    self.deliverable,
                    self.reviewed_generation,
                )
            )
        ):
            raise ValueError("Recovery Review activation has incompatible evidence.")
        return self

    @model_validator(mode="after")
    def exact_deliverable_guard(self) -> Self:
        local = self.local_candidate_admission
        if local is not None and (
            self.candidate_admission is not None
            or self.deliverable is not None
            or self.reviewed_generation is not None
            or (
                self.attempt,
                self.generation,
                self.source,
                self.activation_capture,
                self.policy_digest,
            )
            != (
                local.attempt,
                local.generation,
                local.candidate.source,
                local.candidate.capture_manifest,
                local.policy_digest,
            )
        ):
            raise ValueError("The local Review activation has incompatible proof.")
        if self.deliverable is None:
            if self.deliverable_guard_event_id is not None:
                raise ValueError("A deliverable guard requires deliverable proof.")
        elif (
            self.deliverable_guard_event_id is None
            or self.activation_capture is not None
            or self.reviewed_generation is not None
            or self.candidate_admission is not None
            or self.deliverable.policy_digest != self.policy_digest
        ):
            raise ValueError(
                "The deliverable review activation has incompatible proof."
            )
        return self


class ReviewInvalidated(ReviewActivated):
    resumes_execution: bool


class DocumentReviewFact(EvidenceFact):
    record_id: Text
    level: ReviewLevel
    path: RepositoryPath


class DocumentReviewOpened(DocumentReviewFact):
    raw_digest: Digest
    content_digest: Digest
    opened_at: UtcText
    opened_by: EventActor
    source_operation: Text


class ReviewParticipant(EvidenceFact):
    host: Text
    provider: Text
    model_id: Text
    effort: Text | None
    session_id: Text | None
    session_id_kind: Literal["native", "adapter", "unknown"]


class DocumentReviewTurn(DocumentReviewFact):
    round: Positive
    role: Literal["reviewer", "author"]
    agent: ReviewParticipant
    started_at: UtcText | None
    submitted_at: UtcText
    start_basis: Literal["recorded", "claim", "prior-submit", "unknown"]
    start_ref: Text | None = None
    input_digest: Digest | None = None
    output_digest: Digest | None = None
    patch_path: RepositoryPath | None = None
    response_path: RepositoryPath
    source_digest: Digest
    finding_ids: tuple[Text, ...]
    decision: Literal["pass", "changes", "round-cap"] | None = None


class DocumentReviewCompleted(DocumentReviewFact):
    rounds: Positive
    outcome: Literal["exhausted", "round-cap"]
    base_digest: Digest
    final_digest: Digest
    started_at: UtcText | None
    start_basis: Literal["recorded", "claim", "prior-submit", "unknown"] = "unknown"
    ended_at: UtcText
    manifest_path: RepositoryPath


class RecoveryVerificationEffective(AttemptObservation):
    authority_id: Text
    binding: Text
    close_event: Text
    reopen_event: Text
    holder_event: Text
    execution_id: Digest
    request_id: Text
    admission_commit: ObjectId
    capture_manifest: Digest
    receipt_proof: Annotated[str, Field(pattern=r"^verification-receipt:[0-9a-f]{64}$")]
    policy_digest: Digest
    workflow_digest: Digest


class DeliverableCheckEffective(AttemptObservation):
    binding: Text
    execution_id: Digest
    slot_digest: Digest
    ordinal: Positive
    admission_commit: ObjectId
    capture_manifest: Digest
    receipt_proof: Annotated[str, Field(pattern=r"^verification-receipt:[0-9a-f]{64}$")]
    policy_digest: Digest


class DeliverableValidated(AttemptObservation):
    deliverable_id: Text
    deliverable_digest: Digest
    input_baseline: Commit
    check_policy: Digest
    result: Result
    proof_refs: Proofs
    validation_receipt: DeliverableValidationRef | None = Field(
        default=None, exclude_if=lambda value: value is None
    )


class DeliveryAdmitted(AttemptObservation):
    intent: Digest
    claim: Digest
    path: RepositoryPath
    binding: Text
    target: Text
    previous: Commit
    result: Commit


class DeliveryVerified(AttemptObservation):
    source: SourceSnapshot | None
    deliverable_digest: Digest | None
    target: Text
    result_ref: Text
    result_digest: Digest
    method: Text
    proof_refs: Proofs
    receipt_digest: Digest | None = Field(
        default=None, exclude_if=lambda value: value is None
    )


class OutcomeRecorded(EvidenceFact):
    phase: Literal["refine", "plan", "close"]
    workflow: WorkflowObservation
    disposition: Text
    actual_agent_hours: Nonnegative | None
    delivery_children: tuple[Positive, ...] | None = Field(
        default=None, exclude_if=lambda value: value is None
    )
    delivery_child_closes: tuple[tuple[Positive, Text], ...] | None = Field(
        default=None, exclude_if=lambda value: value is None
    )
    qualification: Literal["observed", "estimated", "partial", "unknown"]
    lessons: tuple[Text, ...] = ()
    proof_refs: tuple[Text, ...]


class UsageProvenance(EvidenceFact):
    extension: Text
    extension_version: Text
    event_version: Positive
    source_digest: Digest


class UsageRecorded(EvidenceFact):
    producer: Text
    receipt_id: Text
    unit: Text
    quantity: Count | Nonnegative | None
    availability: Literal["observed", "estimated", "partial", "unknown"]
    proof_refs: tuple[Text, ...]
    provenance: UsageProvenance | None = Field(
        default=None, exclude_if=lambda value: value is None
    )


class ActivityProvenance(EvidenceFact):
    source_id: Text
    actor: Text
    actor_kind: Literal["agent", "human", "tool"]
    binding: Text
    generation: Positive
    producer_version: Positive
    measurement_contract: Text
    proof_refs: tuple[Text, ...]


class ActivityRecorded(EvidenceFact):
    producer: Text
    session: Text | None
    attempt: Text | None
    observed_at: UtcText
    ended_at: UtcText | None
    recorded_at: UtcText | None
    coverage: Text
    freshness: Text
    provenance: ActivityProvenance | None = Field(
        default=None, exclude_if=lambda value: value is None
    )

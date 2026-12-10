"""Typed attempt, execution and clock-boundary facts."""

from datetime import timedelta
from enum import StrEnum
from typing import Annotated, Literal

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, field_validator

from aitm_core.models.events import DIGEST

Text = Annotated[str, Field(min_length=1)]
Positive = Annotated[int, Field(gt=0)]
Nonnegative = Annotated[int, Field(ge=0)]
ObjectId = Annotated[str, Field(pattern=r"^[0-9a-f]{40}(?:[0-9a-f]{24})?$")]
ClockMode = Literal["active", "expansion-paused", "review-stopped", "terminal-closed"]
ExecutionPhase = Literal[
    "prepared", "admitted", "started", "cancel-requested", "finished", "uncertain"
]
EvidenceOperation = Literal[
    "managed-verification",
    "review-observation",
    "delivery-observation",
    "proof-reconciliation",
    "signoff",
]


class BindingPurpose(StrEnum):
    PLANNING = "planning"
    IMPLEMENTATION = "implementation"
    DELIVERABLE = "deliverable"
    EVIDENCE = "evidence"


class AttemptFact(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, frozen=True)


class SourceSnapshot(AttemptFact):
    commit: ObjectId
    tree: ObjectId


class ExecutionCandidate(AttemptFact):
    source: SourceSnapshot
    capture_manifest: DIGEST | None = Field(
        default=None, exclude_if=lambda value: value is None
    )


class RecoveryOrigin(AttemptFact):
    story: Positive
    session: Text
    binding: Text
    closure_event: Text
    session_end_event: Text
    close_operation: Text
    close_digest: DIGEST
    authority_store: Text
    authority_ref: Text
    repository: Text
    policy_digest: DIGEST
    workflow_digest: DIGEST
    work_ref: Text
    work: SourceSnapshot
    plan_digest: DIGEST
    reason: Text


class RecoveryProofRead(AttemptFact):
    path: Text
    digest: DIGEST


class RecoveryConsumption(AttemptFact):
    mode: Literal["rerun", "restore-stopped"]
    git_directory: Text
    reopen_event: Text
    planning_base: SourceSnapshot
    proof_refs: tuple[Text, ...] = ()
    proof_reads: tuple[RecoveryProofRead, ...] = ()


class RecoveryAuthority(AttemptFact):
    purpose: Literal[BindingPurpose.EVIDENCE]
    authority_id: Text
    attempt: Text
    ended_generation: Positive
    source: SourceSnapshot
    allowed: Annotated[tuple[EvidenceOperation, ...], Field(min_length=1)]
    origin: RecoveryOrigin | None = Field(
        default=None, exclude_if=lambda value: value is None
    )


class AttemptBoundary(AttemptFact):
    attempt: Text
    generation: Positive


class AttemptStarted(AttemptBoundary):
    plan_generation: Positive | None
    source: SourceSnapshot | None
    binding: Text | None
    allowance_millis: Positive
    provisional: bool = False


class ImplementationAdoption(AttemptFact):
    reservation_event: Text
    reservation_operation: Text
    generation: Positive
    observed_at: AwareDatetime

    @field_validator("observed_at")
    @classmethod
    def explicit_utc(cls, value):
        if value.utcoffset() != timedelta(0):
            raise ValueError("implementation adoption requires UTC")
        return value


class AttemptReconciled(AttemptBoundary):
    plan_generation: Positive
    source: SourceSnapshot
    binding: Text
    adoption: ImplementationAdoption | None = Field(
        default=None, exclude_if=lambda value: value is None
    )


class ImplementationRebound(AttemptBoundary):
    prior_generation: Positive
    prior_binding: Text
    binding: Text
    source: SourceSnapshot
    branch: Text
    recovery_id: Text
    observed_at: AwareDatetime


class DeliverableRebound(AttemptBoundary):
    prior_generation: Positive
    prior_binding: Text
    binding: Text
    source: SourceSnapshot
    recovery_id: Text
    observed_at: AwareDatetime

    @field_validator("observed_at")
    @classmethod
    def explicit_utc(cls, value: AwareDatetime) -> AwareDatetime:
        if value.utcoffset() != timedelta(0):
            raise ValueError("deliverable handoff observation requires UTC")
        return value


class AttemptClosed(AttemptBoundary):
    from_clock: ClockMode
    disposition: Literal[
        "unverified",
        "delivered",
        "abandoned",
        "superseded",
        "duplicate",
        "trip",
        "pivot",
    ]
    reason: Text


class AttemptReopened(AttemptBoundary):
    source: SourceSnapshot
    allowance_millis: Positive
    closure_reason: Text
    authority: RecoveryAuthority


class RecoveryBinding(AttemptBoundary):
    """Observed binding data supplied by the later binding owner."""

    purpose: Literal[BindingPurpose.EVIDENCE]
    authority_id: Text
    binding: Text
    source: SourceSnapshot
    needs_verification: bool
    consumption: RecoveryConsumption | None = Field(
        default=None, exclude_if=lambda value: value is None
    )


class RecoveryGeneration(AttemptFact):
    generation: Positive
    binding: Text
    prior_generation: Positive
    prior_binding: Text
    ended_at: AwareDatetime
    bound_at: AwareDatetime


class ClockChanged(AttemptBoundary):
    cause_event_id: Text
    from_mode: ClockMode | None = Field(alias="from")
    to_mode: ClockMode = Field(alias="to")
    observed_at: AwareDatetime
    used_millis: Nonnegative

    @field_validator("observed_at")
    @classmethod
    def explicit_utc(cls, value: AwareDatetime) -> AwareDatetime:
        if value.utcoffset() != timedelta(0):
            raise ValueError("clock observation requires UTC")
        return value


class ExecutionRecorded(AttemptBoundary):
    execution_id: Text
    request_id: Text
    action_key: Text
    executor: Text
    authority_store: Text
    authority_ref: Text
    expected_prior_version: ObjectId
    source: SourceSnapshot
    phase: ExecutionPhase
    candidate: ExecutionCandidate | None = Field(
        default=None, exclude_if=lambda value: value is None
    )
    recovery_authority_id: Text | None = None
    admission_commit: ObjectId | None = None
    outcome: Text | None = None
    proof: Text | None = None


class AttemptRecord(AttemptFact):
    """A retained attempt and its current generation, clock and execution facts."""

    started: AttemptStarted
    generation: Positive
    binding: Text | None
    allowance_millis: Positive
    used_millis: Nonnegative = 0
    clocks: tuple[ClockChanged, ...] = ()
    closures: tuple[AttemptClosed, ...] = ()
    closed: bool = False
    recovery: RecoveryAuthority | None = None
    reconciliation: AttemptReconciled | None = None
    recovery_bound: bool = False
    recovery_generations: dict[Positive, RecoveryAuthority] = Field(
        default_factory=dict
    )
    evidence_generations: tuple[RecoveryGeneration, ...] = Field(
        default=(), exclude_if=lambda value: not value
    )
    executions: dict[str, tuple[ExecutionRecorded, ...]] = Field(default_factory=dict)
    initial_implementation_event: Text | None = Field(
        default=None, exclude_if=lambda value: value is None
    )
    implementation_rebounds: tuple[ImplementationRebound, ...] = Field(
        default=(), exclude_if=lambda value: not value
    )

    initial_deliverable_event: Text | None = Field(
        default=None, exclude_if=lambda value: value is None
    )
    deliverable_rebounds: tuple[DeliverableRebound, ...] = Field(
        default=(), exclude_if=lambda value: not value
    )

    @property
    def activity_generations(self) -> tuple[tuple[int, str | None], ...]:
        initial = (
            ((self.started.generation, self.started.binding),)
            if self.reconciliation is not None
            and self.reconciliation.adoption is not None
            else ()
        )
        return (
            *initial,
            *(
                (change.prior_generation, change.prior_binding)
                for change in (
                    *self.implementation_rebounds,
                    *self.deliverable_rebounds,
                    *self.evidence_generations,
                )
            ),
            (self.generation, self.binding),
        )

    @property
    def source(self) -> SourceSnapshot | None:
        return (
            self.reconciliation.source if self.reconciliation else self.started.source
        )

    @property
    def plan_generation(self) -> int | None:
        if self.reconciliation:
            return self.reconciliation.plan_generation
        return self.started.plan_generation

    @property
    def clock_mode(self) -> ClockMode | None:
        return self.clocks[-1].to_mode if self.clocks else None


class AttemptState(AttemptFact):
    story_id: Positive
    current_attempt: str | None = None
    attempts: dict[str, AttemptRecord] = Field(default_factory=dict)

"""Join current local verification with an authenticated hosted observation."""

from collections.abc import Callable
from dataclasses import dataclass, replace
from hashlib import sha256
from typing import Literal

from aitm_core.events import core_reducers, fold
from aitm_core.machine.guards import GuardCall, GuardDecision
from aitm_core.models.attempts import (
    AttemptRecord,
    ExecutionCandidate,
    ExecutionRecorded,
    SourceSnapshot,
)
from aitm_core.models.evidence import CandidateAdmissionEvidence, ComposedSourceReceipt
from aitm_core.models.operations import ReadExpectation, story_event_path
from aitm_core.rules.trips import current_attempt, expansion_child

type Observation = Literal["passed", "failed", "pending"]


@dataclass(frozen=True, slots=True)
class HostedCandidate:
    repository: str
    pull_request: int
    target: str
    base: str
    source: SourceSnapshot
    tested: SourceSnapshot


@dataclass(frozen=True, slots=True)
class VerificationBasis:
    story: int
    attempt: str
    generation: int
    candidate: ExecutionCandidate
    policy: str
    source_proof: Literal["story-tagged", "composed"] | None
    expansion_resolved: bool
    hosted: HostedCandidate | None = None


@dataclass(frozen=True, slots=True)
class LocalCandidateProof:
    story: int
    attempt: str
    generation: int
    candidate: ExecutionCandidate
    policy: str
    outcome: Observation


type LocalVerificationPort = Callable[[VerificationBasis], LocalCandidateProof | None]
type AuthenticatedHostedPort = Callable[
    [HostedCandidate], tuple[HostedCandidate, Observation] | None
]


def local_candidate_guard(
    current: VerificationBasis,
    local: LocalVerificationPort | None,
    *,
    composed: ComposedSourceReceipt | None = None,
) -> GuardDecision:
    """Require exact source and local proof before any hosted operation."""
    if current.source_proof not in ("story-tagged", "composed"):
        return GuardDecision("blocked", "candidate-source-proof-missing")
    if current.source_proof == "composed":
        if not isinstance(composed, ComposedSourceReceipt):
            return GuardDecision("unavailable", "composed-source-provider-unavailable")
        if (
            (composed.story, composed.attempt, composed.generation, composed.candidate)
            != (
                current.story,
                current.attempt,
                current.generation,
                current.candidate.source,
            )
            or current.hosted is not None
            and (
                composed.upstream.repository,
                composed.upstream.ref,
                composed.upstream_source.commit,
            )
            != (current.hosted.repository, current.hosted.target, current.hosted.base)
        ):
            return GuardDecision("blocked", "composed-source-candidate-stale")
    if not current.expansion_resolved:
        return GuardDecision("blocked", "candidate-expansion-unresolved")
    if current.candidate.capture_manifest is None:
        return GuardDecision("blocked", "candidate-capture-unavailable")
    receipt = local(current) if local is not None else None
    if receipt is None or receipt.outcome == "pending":
        return GuardDecision("unavailable", "local-verification-pending")
    expected = LocalCandidateProof(
        current.story,
        current.attempt,
        current.generation,
        current.candidate,
        current.policy,
        "passed",
    )
    if receipt != expected:
        return GuardDecision("blocked", "local-verification-failed-or-stale")

    return GuardDecision("pass", "exact-local-candidate-verification-current")


def candidate_guard(
    current: VerificationBasis,
    local: LocalVerificationPort | None,
    hosted: AuthenticatedHostedPort | None,
    *,
    composed: ComposedSourceReceipt | None = None,
) -> GuardDecision:
    """Require exact proof before pre-Review or final closeout."""
    decision = local_candidate_guard(current, local, composed=composed)
    if decision.status != "pass":
        return decision
    target = current.hosted
    if target is None or hosted is None:
        return GuardDecision("unavailable", "hosted-verification-unavailable")
    if target.source != current.candidate.source:
        return GuardDecision("blocked", "hosted-candidate-stale")
    check = hosted(target)
    if check is None or check[1] == "pending":
        return GuardDecision("unavailable", "hosted-verification-pending")
    if check != (target, "passed"):
        return GuardDecision("blocked", "hosted-verification-failed-or-stale")
    return GuardDecision("pass", "exact-candidate-verification-current")


def latest_managed_pre_push(attempt: AttemptRecord) -> ExecutionRecorded | None:
    """Select by opening order, regardless of the latest run's phase or result."""
    return next(
        (
            row
            for history in reversed(attempt.executions.values())
            if (row := history[-1]).generation == attempt.generation
            and row.action_key == "core.verify.local-pre-push"
        ),
        None,
    )


def _current_managed_capture(
    attempt: AttemptRecord,
    candidate: ExecutionCandidate,
    applicable: Callable[[ExecutionRecorded], bool],
) -> ExecutionRecorded | None:
    """Qualify the newest pre-push execution in the current generation."""
    latest = latest_managed_pre_push(attempt)
    if (
        latest is None
        or latest.phase != "finished"
        or latest.outcome != "passed"
        or latest.candidate != candidate
        or latest.proof is None
        or not applicable(latest)
    ):
        return None
    return latest


@dataclass(frozen=True, slots=True)
class CandidateVerification:
    """Compose qualified source, local execution, and hosted evidence readers."""

    basis: Callable[[GuardCall], VerificationBasis | None]
    local: LocalVerificationPort
    hosted: AuthenticatedHostedPort

    def __call__(
        self,
        call: GuardCall,
        *,
        ordinary_source: Callable[[VerificationBasis], GuardDecision] | None = None,
        composed_source: Callable[[VerificationBasis], GuardDecision] | None = None,
        managed_capture: Callable[[ExecutionRecorded], bool] | None = None,
    ) -> GuardDecision:
        path = story_event_path(call.story.story_id)
        raw = call.blobs.get(path)
        if raw is None:
            return GuardDecision("unavailable", "candidate-attempt-unavailable")
        state = fold(raw.splitlines(keepends=True), core_reducers())
        active = current_attempt(state)
        current = self.basis(call)
        if active is None or active.closed or current is None:
            return GuardDecision("unavailable", "candidate-attempt-unavailable")
        if (
            current.story != state.story_id
            or current.attempt != active.started.attempt
            or current.generation != active.generation
            or current.policy != call.policy_digest
            or expansion_child(state, current.attempt) is not None
        ):
            return GuardDecision("blocked", "candidate-attempt-or-expansion-stale")
        source_commits = composed = None
        source_reads = ()
        if (
            ordinary_source is not None or composed_source is not None
        ) and current.hosted is not None:
            target = call.story.delivery_target
            if target is None or (current.hosted.repository, current.hosted.target) != (
                target.repository,
                target.ref,
            ):
                return GuardDecision("blocked", "hosted-candidate-target-mismatch")
        if ordinary_source is not None and current.source_proof == "story-tagged":
            source = ordinary_source(current)
            if source.status != "pass":
                return source
            source_commits = source.source_commits
        elif current.source_proof == "composed":
            if composed_source is None:
                return GuardDecision(
                    "unavailable", "composed-source-provider-unavailable"
                )
            source = composed_source(current)
            if source.status != "pass":
                return source
            composed = source.composed_source
            source_reads = source.reads
            if composed is not None and composed.binding != active.binding:
                return GuardDecision("blocked", "composed-source-candidate-stale")
        execution = None
        if managed_capture is not None:
            execution = _current_managed_capture(
                active, current.candidate, managed_capture
            )
            if execution is None:
                return GuardDecision("unavailable", "candidate-capture-unavailable")
        decision = candidate_guard(current, self.local, self.hosted, composed=composed)
        if decision.status != "pass":
            return decision
        read = ReadExpectation(path=path, digest=sha256(raw).hexdigest())
        admission = None
        if execution is not None:
            target = current.hosted
            assert target is not None and execution.proof is not None
            admission = CandidateAdmissionEvidence(
                attempt=current.attempt,
                generation=current.generation,
                candidate=current.candidate,
                execution_id=execution.execution_id,
                execution_proof=execution.proof,
                pull_request=target.pull_request,
                repository=target.repository,
                target=target.target,
                base=target.base,
                hosted_tested=target.tested,
            )
        return replace(
            decision,
            reads=tuple(dict.fromkeys((*decision.reads, read, *source_reads))),
            source_commits=source_commits,
            composed_source=composed,
            candidate_admission=admission,
        )

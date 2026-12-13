"""Compare authenticated review scopes before refreshing hosted CI."""

from dataclasses import dataclass
from typing import Literal

from pydantic import field_validator

from aitm_core.models.attempts import AttemptFact, Positive, SourceSnapshot
from aitm_core.models.config import Name
from aitm_core.models.events import DIGEST
from aitm_core.models.evidence import CandidateAdmissionEvidence, ReviewActivated
from aitm_core.models.source_review import CodeReviewSource
from aitm_core.store.refs import RefIdentity
from aitm_core.verification.guards import HostedCandidate


class ReviewScope(AttemptFact):
    """Exact candidate and reviewed inputs read from qualified evidence."""

    story: Positive
    attempt: Name
    generation: Positive
    incarnation: Name
    pull_request: Positive
    source: CodeReviewSource
    tested: SourceSnapshot
    diff_digest: DIGEST
    requirements_digest: DIGEST
    policy_digest: DIGEST

    @field_validator("source")
    @classmethod
    def literal_target(cls, source: CodeReviewSource) -> CodeReviewSource:
        if not RefIdentity(source.scope).name.startswith("refs/heads/"):
            raise ValueError("review equivalence requires a literal target branch")
        return source

    @property
    def hosted(self) -> HostedCandidate:
        source = self.source
        return HostedCandidate(
            repository=source.repository,
            pull_request=self.pull_request,
            target=source.scope,
            base=source.base,
            source=SourceSnapshot(commit=source.head, tree=source.tree),
            tested=self.tested,
        )


@dataclass(frozen=True, slots=True)
class ReviewedScope:
    """The original review scope and its current effective activation."""

    scope: ReviewScope
    activation: ReviewActivated
    activation_event: str


class ObservedTargetAdvance(AttemptFact):
    """An authenticated provider's positive ancestry observation."""

    previous: HostedCandidate
    candidate: HostedCandidate
    proof_ref: Name


@dataclass(frozen=True, slots=True)
class ReviewCandidate:
    scope: ReviewScope
    advance: ObservedTargetAdvance | None = None


class EquivalenceResult(AttemptFact):
    """Decision and provenance for the governed refresh path to retain."""

    status: Literal["unchanged", "target-tip-equivalent", "fresh-review-required"]
    reason: str
    previous: ReviewScope
    candidate: ReviewScope
    invalidated_admission: CandidateAdmissionEvidence | None = None
    review_id: str | None = None
    activation_event: str | None = None
    advance: ObservedTargetAdvance | None = None

    @property
    def requires_fresh_ci(self) -> bool:
        return self.status != "unchanged"

    @property
    def requires_fresh_xpr(self) -> bool:
        return self.status == "fresh-review-required"


def _exact_prior_admission(
    previous: ReviewedScope,
) -> CandidateAdmissionEvidence | None:
    scope, activation = previous.scope, previous.activation
    admission = activation.candidate_admission
    if (
        type(activation) is not ReviewActivated
        or not previous.activation_event.strip()
        or admission is None
    ):
        return None

    hosted = scope.hosted
    admitted = HostedCandidate(
        repository=admission.repository,
        pull_request=admission.pull_request,
        target=admission.target,
        base=admission.base,
        source=admission.candidate.source,
        tested=admission.hosted_tested,
    )
    expected_attempt = (scope.attempt, scope.generation)
    if (
        (activation.attempt, activation.generation) != expected_attempt
        or (admission.attempt, admission.generation) != expected_attempt
        or activation.source != hosted.source
        or activation.policy_digest != scope.policy_digest
        or activation.activation_capture != scope.source.input_manifest
        or admission.candidate.capture_manifest != scope.source.input_manifest
        or admission.execution_proof not in activation.proof_refs
        or admitted != hosted
    ):
        return None
    return admission


def compare_review_scope(
    previous: ReviewedScope, candidate: ReviewCandidate
) -> EquivalenceResult:
    """Retain XPR only on exact inputs and observed movement of the same target.

    Callers supply facts qualified by C38/C73 and their authenticated candidate
    reader. The result carries no authority to reuse hosted CI or merge.
    """
    before, current = previous.scope, candidate.scope
    admission = _exact_prior_admission(previous)
    if admission is None:
        return EquivalenceResult(
            status="fresh-review-required",
            reason="prior-review-evidence-unavailable",
            previous=before,
            candidate=current,
        )
    if before == current:
        return EquivalenceResult(
            status="unchanged",
            reason="review-scope-unchanged",
            previous=before,
            candidate=current,
            review_id=previous.activation.review_id,
            activation_event=previous.activation_event,
        )

    # Only the observed target tip and tested snapshot may differ.
    expected = before.model_copy(
        update={
            "source": before.source.model_copy(update={"base": current.source.base}),
            "tested": current.tested,
        }
    )
    advance = candidate.advance
    if before.source.base == current.source.base or expected != current:
        reason = "review-bound-inputs-changed"
    elif (
        advance is None
        or advance.previous != before.hosted
        or advance.candidate != current.hosted
    ):
        reason = "target-advance-unproved"
    else:
        return EquivalenceResult(
            status="target-tip-equivalent",
            reason="same-target-advance-with-exact-review-inputs",
            previous=before,
            candidate=current,
            review_id=previous.activation.review_id,
            activation_event=previous.activation_event,
            invalidated_admission=admission,
            advance=advance,
        )
    return EquivalenceResult(
        status="fresh-review-required",
        reason=reason,
        previous=before,
        candidate=current,
        invalidated_admission=admission,
    )

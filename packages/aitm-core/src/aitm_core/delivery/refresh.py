"""A fresh hosted delivery application backed by an immutable original review."""

from typing import TYPE_CHECKING, Literal

from aitm_core.models.attempts import AttemptFact
from aitm_core.models.config import Name
from aitm_core.models.evidence import CandidateAdmissionEvidence
from aitm_core.models.source_review import CodeReviewSource, ReviewSource
from aitm_core.verification.guards import HostedCandidate
from aitm_core.verification.review_equivalence import EquivalenceResult

if TYPE_CHECKING:
    from aitm_core.delivery.proofs import DeliveryReview


class HostedCheckReceipt(AttemptFact):
    """An authenticated check observation for its exact tested candidate."""

    candidate: HostedCandidate
    outcome: Literal["passed"]
    proof_ref: Name


class RefreshedDeliveryApplication(AttemptFact):
    equivalence: EquivalenceResult
    admission: CandidateAdmissionEvidence
    ci: HostedCheckReceipt


def effective_source(
    review: "DeliveryReview", application: RefreshedDeliveryApplication | None
) -> ReviewSource:
    if application is None:
        return review.reviewed

    comparison = application.equivalence
    previous, current = comparison.previous, comparison.candidate
    advance = comparison.advance
    prior = comparison.invalidated_admission
    if (
        review.recovery is not None
        or not isinstance(review.reviewed, CodeReviewSource)
        or comparison.status != "target-tip-equivalent"
        or (review.review_id, review.activation_event)
        != (comparison.review_id, comparison.activation_event)
        or (
            review.story,
            review.attempt,
            review.generation,
            review.reviewed,
            review.activation_capture,
            review.policy_digest,
        )
        != (
            previous.story,
            previous.attempt,
            previous.generation,
            previous.source,
            previous.source.input_manifest,
            previous.policy_digest,
        )
        or prior is None
        or (prior.attempt, prior.generation) != (previous.attempt, previous.generation)
        or prior.candidate.capture_manifest != previous.source.input_manifest
        or prior.execution_proof not in review.proof_refs
        or HostedCandidate(
            prior.repository,
            prior.pull_request,
            prior.target,
            prior.base,
            prior.candidate.source,
            prior.hosted_tested,
        )
        != previous.hosted
    ):
        raise ValueError("The refreshed application differs from the original review.")

    expected = previous.model_copy(
        update={
            "source": previous.source.model_copy(update={"base": current.source.base}),
            "tested": current.tested,
        }
    )
    if (
        previous.source.base == current.source.base
        or current != expected
        or advance is None
        or advance.previous != previous.hosted
        or advance.candidate != current.hosted
        or not advance.proof_ref.strip()
        or application.ci.candidate != current.hosted
        or application.ci.outcome != "passed"
        or not application.ci.proof_ref.strip()
        or application.admission
        != prior.model_copy(
            update={
                "base": current.source.base,
                "hosted_tested": current.tested,
            }
        )
    ):
        raise ValueError(
            "The refreshed application lacks exact current CI or equivalence."
        )
    return current.source

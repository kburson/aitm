"""A positively equivalent target advance still needs exact fresh hosted CI."""

from dataclasses import replace

from aitm_core.models.attempts import ExecutionCandidate
from aitm_core.verification.guards import (
    LocalCandidateProof,
    VerificationBasis,
    candidate_guard,
)
from aitm_core.verification.review_equivalence import compare_review_scope
from tests.unit.test_c99_review_equivalence import scopes


def test_review_equivalence_and_hosted_observation_remain_independent():
    previous, replacement = scopes()
    scope = replacement.scope
    source = ExecutionCandidate(
        source=scope.hosted.source,
        capture_manifest=scope.source.input_manifest,
    )
    basis = VerificationBasis(
        story=511,
        attempt="attempt-1",
        generation=1,
        candidate=source,
        policy="3" * 64,
        source_proof="story-tagged",
        expansion_resolved=True,
        hosted=scope.hosted,
    )
    local_proof = LocalCandidateProof(511, "attempt-1", 1, source, "3" * 64, "passed")

    def observe_local(_):
        return local_proof

    old_receipt = candidate_guard(
        basis, observe_local, lambda _: (previous.scope.hosted, "passed")
    )
    pending = candidate_guard(
        basis, observe_local, lambda _: (replacement.scope.hosted, "pending")
    )
    new_receipt = candidate_guard(
        basis, observe_local, lambda _: (replacement.scope.hosted, "passed")
    )

    result = compare_review_scope(previous, replacement)
    assert result.status == "target-tip-equivalent"
    assert result.review_id == "original-xpr"
    assert result.activation_event == "original-activation"
    assert result.invalidated_admission == previous.activation.candidate_admission
    assert result.requires_fresh_ci
    assert old_receipt.status == "blocked"
    assert old_receipt.code == "hosted-verification-failed-or-stale"
    assert pending.status == "unavailable"
    assert pending.code == "hosted-verification-pending"
    assert new_receipt.status == "pass"

    changed = replace(
        replacement, scope=scope.model_copy(update={"diff_digest": "7" * 64})
    )
    denied = compare_review_scope(previous, changed)
    assert denied.status == "fresh-review-required"
    assert denied.requires_fresh_xpr
    assert denied.review_id is None
    assert denied.activation_event is None
    assert denied.invalidated_admission == previous.activation.candidate_admission

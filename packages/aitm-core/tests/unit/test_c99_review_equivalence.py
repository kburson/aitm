"""Review retention requires a positively observed advance and exact inputs."""

from dataclasses import replace

import pytest

from aitm_core.models.attempts import ExecutionCandidate, SourceSnapshot
from aitm_core.models.evidence import CandidateAdmissionEvidence, ReviewActivated
from aitm_core.models.source_review import CodeReviewSource
from aitm_core.verification.review_equivalence import (
    EquivalenceResult,
    ObservedTargetAdvance,
    ReviewCandidate,
    ReviewedScope,
    ReviewScope,
    compare_review_scope,
)


def scopes():
    original = ReviewScope(
        story=511,
        attempt="attempt-1",
        generation=1,
        incarnation="implementation-1",
        pull_request=17,
        source=CodeReviewSource(
            kind="code",
            repository="fixture/core",
            scope="refs/heads/integration/ep20",
            base="a" * 40,
            head="b" * 40,
            tree="c" * 40,
            input_manifest="d" * 64,
        ),
        tested=SourceSnapshot(commit="e" * 40, tree="f" * 40),
        diff_digest="1" * 64,
        requirements_digest="2" * 64,
        policy_digest="3" * 64,
    )
    admission = CandidateAdmissionEvidence(
        attempt="attempt-1",
        generation=1,
        candidate=ExecutionCandidate(
            source=SourceSnapshot(commit="b" * 40, tree="c" * 40),
            capture_manifest="d" * 64,
        ),
        execution_id="local-execution",
        execution_proof="local-proof",
        pull_request=17,
        repository="fixture/core",
        target="refs/heads/integration/ep20",
        base="a" * 40,
        hosted_tested=SourceSnapshot(commit="e" * 40, tree="f" * 40),
    )
    active = ReviewActivated(
        attempt="attempt-1",
        generation=1,
        source=SourceSnapshot(commit="b" * 40, tree="c" * 40),
        review_id="original-xpr",
        candidate_admission=admission,
        activation_capture="d" * 64,
        policy_digest="3" * 64,
        proof_refs=("review-proof", "local-proof"),
        reason="Independent pass became effective.",
    )
    previous = ReviewedScope(original, active, "original-activation")
    newer = original.model_copy(
        update={
            "source": original.source.model_copy(update={"base": "4" * 40}),
            "tested": SourceSnapshot(commit="5" * 40, tree="6" * 40),
        }
    )
    return previous, observed_advance(previous, newer)


def observed_advance(previous, scope):
    return ReviewCandidate(
        scope,
        ObservedTargetAdvance(
            previous=previous.scope.hosted,
            candidate=scope.hosted,
            proof_ref="authenticated-fast-forward",
        ),
    )


def test_same_target_advance_preserves_review_only(previous_and_candidate):
    previous, candidate = previous_and_candidate
    result = compare_review_scope(previous, candidate)

    assert result.status == "target-tip-equivalent"
    assert result.requires_fresh_ci
    assert not result.requires_fresh_xpr
    assert result.review_id == "original-xpr"
    assert result.activation_event == "original-activation"
    assert result.invalidated_admission == previous.activation.candidate_admission
    assert result.previous.source.base == "a" * 40
    assert result.candidate.source.base == "4" * 40
    assert result.advance is not None
    assert result.advance.proof_ref == "authenticated-fast-forward"
    assert EquivalenceResult.model_validate_json(result.model_dump_json()) == result


@pytest.fixture
def previous_and_candidate():
    return scopes()


def test_unchanged_candidate_keeps_existing_review_and_ci(previous_and_candidate):
    previous, _ = previous_and_candidate
    result = compare_review_scope(previous, ReviewCandidate(previous.scope))

    assert result.status == "unchanged"
    assert not result.requires_fresh_ci
    assert not result.requires_fresh_xpr
    assert result.review_id == "original-xpr"
    assert result.activation_event == "original-activation"
    assert result.invalidated_admission is None


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("head", "7" * 40),
        ("tree", "7" * 40),
        ("scope", "refs/heads/integration/sibling"),
        ("repository", "foreign/core"),
        ("input_manifest", "7" * 64),
    ],
)
def test_source_or_target_change_requires_fresh_review(
    previous_and_candidate, field, value
):
    previous, candidate = previous_and_candidate
    changed_source = candidate.scope.source.model_copy(update={field: value})
    changed_scope = candidate.scope.model_copy(update={"source": changed_source})

    result = compare_review_scope(previous, observed_advance(previous, changed_scope))
    assert_fresh_review(result, previous.activation.candidate_admission)


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("story", 512),
        ("attempt", "attempt-2"),
        ("generation", 2),
        ("incarnation", "implementation-2"),
        ("pull_request", 18),
        ("diff_digest", "7" * 64),
        ("requirements_digest", "7" * 64),
        ("policy_digest", "7" * 64),
    ],
)
def test_review_scope_drift_requires_fresh_review(previous_and_candidate, field, value):
    previous, candidate = previous_and_candidate
    changed_scope = candidate.scope.model_copy(update={field: value})

    result = compare_review_scope(previous, observed_advance(previous, changed_scope))
    assert_fresh_review(result, previous.activation.candidate_admission)


def test_changed_tested_snapshot_without_target_advance_requires_fresh_review(
    previous_and_candidate,
):
    previous, candidate = previous_and_candidate
    changed_scope = previous.scope.model_copy(update={"tested": candidate.scope.tested})

    result = compare_review_scope(previous, ReviewCandidate(changed_scope))
    assert_fresh_review(result, previous.activation.candidate_admission)


@pytest.mark.parametrize("different_endpoint", [None, "previous", "candidate"])
def test_unproved_target_advance_requires_fresh_review(
    previous_and_candidate, different_endpoint
):
    previous, candidate = previous_and_candidate
    observation = candidate.advance
    assert observation is not None
    if different_endpoint is not None:
        different = replace(getattr(observation, different_endpoint), base="7" * 40)
        observation = observation.model_copy(update={different_endpoint: different})
    else:
        observation = None

    result = compare_review_scope(previous, replace(candidate, advance=observation))
    assert_fresh_review(result, previous.activation.candidate_admission)


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("candidate_admission", None),
        ("activation_capture", "7" * 64),
        ("policy_digest", "7" * 64),
        ("attempt", "foreign-attempt"),
        ("generation", 2),
        ("source", SourceSnapshot(commit="7" * 40, tree="c" * 40)),
    ],
)
def test_stale_activation_cannot_carry_review_or_admission(
    previous_and_candidate, field, value
):
    previous, candidate = previous_and_candidate
    activation = previous.activation.model_copy(update={field: value})

    result = compare_review_scope(replace(previous, activation=activation), candidate)
    assert_fresh_review(result, None)


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("attempt", "foreign-attempt"),
        ("generation", 2),
        ("pull_request", 18),
        ("repository", "foreign/core"),
        ("target", "refs/heads/integration/sibling"),
        ("base", "7" * 40),
        ("hosted_tested", SourceSnapshot(commit="7" * 40, tree="f" * 40)),
        ("execution_proof", "foreign-execution-proof"),
        (
            "candidate",
            ExecutionCandidate(
                source=SourceSnapshot(commit="b" * 40, tree="c" * 40),
                capture_manifest="7" * 64,
            ),
        ),
    ],
)
def test_prior_admission_must_match_entire_original_candidate(
    previous_and_candidate, field, value
):
    previous, candidate = previous_and_candidate
    admission = previous.activation.candidate_admission
    assert admission is not None
    activation = previous.activation.model_copy(
        update={"candidate_admission": admission.model_copy(update={field: value})}
    )

    result = compare_review_scope(replace(previous, activation=activation), candidate)
    assert_fresh_review(result, None)


def assert_fresh_review(result, invalidated_admission):
    assert result.status == "fresh-review-required"
    assert result.requires_fresh_ci
    assert result.requires_fresh_xpr
    assert result.review_id is None
    assert result.activation_event is None
    assert result.invalidated_admission == invalidated_admission
    assert result.advance is None

"""Completion evidence has to point to the candidate admitted into Review."""

from types import SimpleNamespace

import pytest

from aitm_core.evidence import CloseEvidence, EvidenceRequirement
from aitm_core.machine.completion_guards import (
    candidate_admission_matches,
    evaluate_completion_exit,
)
from aitm_core.machine.obligations import HOSTED_DELIVERY
from aitm_core.models.attempts import ExecutionCandidate, SourceSnapshot
from aitm_core.models.evidence import CandidateAdmissionEvidence
from aitm_core.models.source_review import CodeReviewSource


@pytest.fixture
def candidate():
    return ExecutionCandidate(
        source=SourceSnapshot(commit="a" * 40, tree="b" * 40),
        capture_manifest="c" * 64,
    )


@pytest.fixture
def source(candidate):
    return CodeReviewSource(
        kind="code",
        repository="fixture/core",
        scope="refs/heads/trunk",
        base="e" * 40,
        head=candidate.source.commit,
        tree=candidate.source.tree,
        input_manifest=candidate.capture_manifest,
    )


@pytest.fixture
def admitted(candidate, source):
    return CandidateAdmissionEvidence(
        attempt="attempt-1",
        generation=1,
        candidate=candidate,
        execution_id="fixture-execution",
        execution_proof="fixture-receipt",
        pull_request=123,
        repository=source.repository,
        target=source.scope,
        base=source.base,
        hosted_tested=SourceSnapshot(commit="1" * 40, tree="2" * 40),
    )


def test_exact_review_candidate_matches(admitted, source, candidate):
    guard = SimpleNamespace(candidate_admission=admitted, source_commits=None)
    assert candidate_admission_matches(
        guard, source, attempt="attempt-1", generation=1, candidate=candidate
    )


@pytest.mark.parametrize(
    "change",
    [
        {"attempt": "attempt-2"},
        {"generation": 2},
        {"repository": "other/core"},
        {"target": "refs/heads/other"},
        {"base": "f" * 40},
    ],
)
def test_review_rejects_admission_from_another_route_or_attempt(
    admitted, source, candidate, change
):
    guard = SimpleNamespace(
        candidate_admission=admitted.model_copy(update=change), source_commits=None
    )
    assert not candidate_admission_matches(
        guard, source, attempt="attempt-1", generation=1, candidate=candidate
    )


@pytest.mark.parametrize(
    "change",
    [
        {"capture_manifest": "d" * 64},
        {"source": SourceSnapshot(commit="3" * 40, tree="4" * 40)},
    ],
)
def test_review_rejects_mixed_source_or_local_capture(
    admitted, source, candidate, change
):
    guard = SimpleNamespace(candidate_admission=admitted, source_commits=None)
    assert not candidate_admission_matches(
        guard,
        source,
        attempt="attempt-1",
        generation=1,
        candidate=candidate.model_copy(update=change),
    )


def test_closeout_without_a_proposed_retro_is_unavailable():
    decision = evaluate_completion_exit(
        HOSTED_DELIVERY.closeout_guard, CloseEvidence(), "delivered", None
    )
    assert (decision.status, decision.code) == (
        "unavailable",
        "authored-retrospective-required",
    )


def test_closeout_reports_the_missing_exact_lifecycle_candidate():
    decision = evaluate_completion_exit(
        HOSTED_DELIVERY.closeout_guard,
        CloseEvidence(requirement=EvidenceRequirement.CANDIDATE),
        "delivered",
        SimpleNamespace(advisory_unverified=False),
    )
    assert (decision.status, decision.code) == (
        "unavailable",
        EvidenceRequirement.CANDIDATE.value,
    )


def test_unverified_completion_cannot_satisfy_the_delivered_guard():
    decision = evaluate_completion_exit(
        HOSTED_DELIVERY.delivered_guard,
        CloseEvidence(),
        "unverified",
        SimpleNamespace(advisory_unverified=True),
    )
    assert (decision.status, decision.code) == ("blocked", "verified-delivery-required")

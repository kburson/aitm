"""Completion evidence has to point to the candidate admitted into Review."""

from types import SimpleNamespace

import pytest

from aitm_core.evidence import CloseEvidence, EvidenceRequirement
from aitm_core.machine.completion_guards import (
    candidate_admission_matches,
    evaluate_completion_exit,
)
from aitm_core.machine.obligations import HOSTED_DELIVERY
from aitm_core.models.attempts import (
    ExecutionCandidate,
    ExecutionRecorded,
    SourceSnapshot,
)
from aitm_core.models.config import DeliveryTarget
from aitm_core.models.evidence import CandidateAdmissionEvidence, ComposedSourceReceipt
from aitm_core.models.source_review import CodeReviewSource
from aitm_core.verification.guards import _current_managed_capture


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


def test_composed_review_candidate_binds_the_observed_upstream(source, candidate):
    base = SourceSnapshot(commit=source.base, tree="1" * 40)
    composed = ComposedSourceReceipt(
        story=42,
        attempt="attempt-1",
        generation=1,
        binding="current",
        attempt_source=base,
        branch="refs/heads/integration",
        incarnation="integration-v1",
        upstream=DeliveryTarget(repository=source.repository, ref=source.scope),
        upstream_incarnation=None,
        provisioned_base=base.commit,
        upstream_source=base,
        candidate=candidate.source,
        deliveries=("1" * 64,),
        bootstrap=None,
        refresh=None,
    )
    guard = SimpleNamespace(
        candidate_admission=None, source_commits=None, composed_source=composed
    )

    assert candidate_admission_matches(
        guard, source, attempt="attempt-1", generation=1, candidate=candidate
    )
    stale = source.model_copy(update={"base": "f" * 40})
    assert not candidate_admission_matches(
        guard, stale, attempt="attempt-1", generation=1, candidate=candidate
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


@pytest.fixture
def passing_execution(candidate):
    return ExecutionRecorded(
        attempt="attempt-1",
        generation=1,
        execution_id="first-verification",
        request_id="first-request",
        action_key="core.verify.local-pre-push",
        executor="fixture-executor",
        authority_store="fixture-store",
        authority_ref="refs/heads/planning",
        expected_prior_version="1" * 40,
        source=candidate.source,
        phase="finished",
        candidate=candidate,
        outcome="passed",
        proof="first-tool-receipt",
    )


@pytest.mark.parametrize(
    ("phase", "outcome"),
    [
        ("prepared", None),
        ("started", None),
        ("uncertain", None),
        ("finished", "failed"),
    ],
)
def test_unqualified_latest_run_cannot_fall_back(
    candidate, passing_execution, phase, outcome
):
    newer = passing_execution.model_copy(
        update={
            "execution_id": "new-verification",
            "phase": phase,
            "outcome": outcome,
        }
    )
    attempt = SimpleNamespace(
        generation=1,
        executions={
            passing_execution.execution_id: (passing_execution,),
            newer.execution_id: (newer,),
        },
    )
    checks = []
    assert (
        _current_managed_capture(
            attempt, candidate, lambda execution: checks.append(execution) or True
        )
        is None
    )
    assert not checks


def test_latest_current_passing_run_must_retain_its_own_capture(
    candidate, passing_execution
):
    latest = passing_execution.model_copy(
        update={"execution_id": "latest-verification"}
    )
    attempt = SimpleNamespace(
        generation=1,
        executions={
            passing_execution.execution_id: (passing_execution,),
            latest.execution_id: (latest,),
        },
    )
    assert (
        _current_managed_capture(
            attempt, candidate, lambda execution: execution == passing_execution
        )
        is None
    )
    assert (
        _current_managed_capture(
            attempt, candidate, lambda execution: execution == latest
        )
        == latest
    )

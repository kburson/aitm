"""Require local and hosted evidence for the same pinned verification candidate."""

from dataclasses import replace
from hashlib import sha256
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from aitm_core.models.attempts import ExecutionCandidate, SourceSnapshot
from aitm_core.models.operations import ReadExpectation, story_event_path
from aitm_core.verification import guards
from aitm_core.verification.guards import (
    CandidateVerification,
    HostedCandidate,
    LocalCandidateProof,
    VerificationBasis,
    candidate_guard,
)

_SOURCE = SourceSnapshot(commit="1" * 40, tree="2" * 40)
_TRUNK = SourceSnapshot(commit="3" * 40, tree="4" * 40)
_HOSTED = HostedCandidate(
    "owner/repository", 12, "refs/heads/trunk", "9" * 40, _SOURCE, _TRUNK
)
_BASIS = VerificationBasis(
    42,
    "a1",
    2,
    ExecutionCandidate(source=_SOURCE, capture_manifest="a" * 64),
    "b" * 64,
    "story-tagged",
    True,
    _HOSTED,
)
_PATH = story_event_path(_BASIS.story)


def _local(basis):
    return LocalCandidateProof(
        basis.story,
        basis.attempt,
        basis.generation,
        basis.candidate,
        basis.policy,
        "passed",
    )


def _hosted(candidate):
    return candidate, "passed"


@pytest.mark.parametrize(
    ("basis", "local", "hosted", "status", "reason"),
    [
        (
            replace(_BASIS, source_proof=None),
            _local,
            _hosted,
            "blocked",
            "candidate-source-proof-missing",
        ),
        (
            replace(_BASIS, candidate=ExecutionCandidate(source=_SOURCE)),
            _local,
            _hosted,
            "blocked",
            "candidate-capture-unavailable",
        ),
        (_BASIS, None, _hosted, "unavailable", "local-verification-pending"),
        (
            _BASIS,
            lambda basis: replace(_local(basis), outcome="failed"),
            _hosted,
            "blocked",
            "local-verification-failed-or-stale",
        ),
        (
            replace(_BASIS, hosted=replace(_HOSTED, source=_TRUNK)),
            _local,
            _hosted,
            "blocked",
            "hosted-candidate-stale",
        ),
        (
            _BASIS,
            _local,
            lambda candidate: (candidate, "pending"),
            "unavailable",
            "hosted-verification-pending",
        ),
    ],
)
def test_candidate_gate_preserves_specific_missing_and_stale_proof_reasons(
    basis, local, hosted, status, reason
):
    decision = candidate_guard(basis, local, hosted)
    assert (decision.status, decision.code) == (status, reason)
    assert decision.reads == ()


@pytest.mark.parametrize(
    ("condition", "status", "reason"),
    [
        ("missing log", "unavailable", "candidate-attempt-unavailable"),
        ("closed attempt", "unavailable", "candidate-attempt-unavailable"),
        ("stale policy", "blocked", "candidate-attempt-or-expansion-stale"),
        ("pending host", "unavailable", "hosted-verification-pending"),
        ("qualified", "pass", "exact-candidate-verification-current"),
    ],
)
def test_candidate_verification_pins_story_log_only_with_qualified_proof(
    condition, status, reason, monkeypatch
):
    raw = b"retained attempt log\n"
    state = SimpleNamespace(story_id=42)
    fold = Mock(return_value=state)
    monkeypatch.setattr(guards, "fold", fold)
    monkeypatch.setattr(
        guards,
        "current_attempt",
        lambda _: SimpleNamespace(
            started=SimpleNamespace(attempt=_BASIS.attempt),
            generation=_BASIS.generation,
            closed=condition == "closed attempt",
        ),
    )
    monkeypatch.setattr(guards, "expansion_child", lambda *_: None)
    call = SimpleNamespace(
        story=state,
        blobs={} if condition == "missing log" else {_PATH: raw},
        policy_digest="c" * 64 if condition == "stale policy" else _BASIS.policy,
    )
    hosted = Mock(
        side_effect=lambda candidate: (
            candidate,
            "pending" if condition == "pending host" else "passed",
        )
    )
    decision = CandidateVerification(lambda _: _BASIS, _local, hosted)(call)
    assert (decision.status, decision.code) == (status, reason)
    if condition == "qualified":
        assert decision.reads == (
            ReadExpectation(path=_PATH, digest=sha256(raw).hexdigest()),
        )
    else:
        assert decision.reads == ()
    if condition in {"missing log", "closed attempt", "stale policy"}:
        hosted.assert_not_called()
    if condition == "missing log":
        fold.assert_not_called()


def test_composed_source_label_without_typed_proof_cannot_grant_candidate():
    basis = replace(_BASIS, source_proof="composed")
    local = Mock(side_effect=_local)
    hosted = Mock(side_effect=_hosted)

    decision = candidate_guard(basis, local, hosted)

    assert (decision.status, decision.code) == (
        "unavailable",
        "composed-source-provider-unavailable",
    )
    local.assert_not_called()
    hosted.assert_not_called()

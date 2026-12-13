"""Require local and hosted evidence for the same pinned verification candidate."""

from dataclasses import replace
from hashlib import sha256
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from aitm_core.machine.guards import GuardDecision
from aitm_core.models.attempts import ExecutionCandidate, SourceSnapshot
from aitm_core.models.config import DeliveryTarget
from aitm_core.models.evidence import ComposedSourceReceipt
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


@pytest.fixture
def composed_candidate(monkeypatch):
    raw = b"retained attempt log\n"
    story_read = ReadExpectation(path=_PATH, digest=sha256(raw).hexdigest())
    upstream = DeliveryTarget(repository=_HOSTED.repository, ref=_HOSTED.target)
    upstream_source = SourceSnapshot(commit=_HOSTED.base, tree="5" * 40)
    state = SimpleNamespace(story_id=_BASIS.story, delivery_target=upstream)
    monkeypatch.setattr(guards, "fold", lambda *_: state)
    monkeypatch.setattr(
        guards,
        "current_attempt",
        lambda _: SimpleNamespace(
            started=SimpleNamespace(attempt=_BASIS.attempt),
            generation=_BASIS.generation,
            binding="active-holder",
            closed=False,
        ),
    )
    monkeypatch.setattr(guards, "expansion_child", lambda *_: None)
    call = SimpleNamespace(story=state, blobs={_PATH: raw}, policy_digest=_BASIS.policy)
    receipt = ComposedSourceReceipt(
        story=_BASIS.story,
        attempt=_BASIS.attempt,
        generation=_BASIS.generation,
        binding="active-holder",
        attempt_source=upstream_source,
        branch="refs/heads/epic/integration",
        incarnation="integration-resource",
        upstream=upstream,
        upstream_incarnation=None,
        provisioned_base=_HOSTED.base,
        upstream_source=upstream_source,
        candidate=_SOURCE,
        deliveries=("d" * 64,),
        bootstrap=None,
        refresh=None,
    )
    return call, story_read, receipt


def test_candidate_gate_retains_typed_composition_and_exact_read_pins(
    composed_candidate,
):
    call, story_read, receipt = composed_candidate
    composition_read = ReadExpectation(path="evidence/child-delivery", digest="d" * 64)
    basis = replace(_BASIS, source_proof="composed")
    qualify = Mock(
        return_value=GuardDecision(
            "pass",
            "composition-qualified",
            composed_source=receipt,
            reads=(story_read, composition_read),
        )
    )
    hosted = Mock(side_effect=_hosted)
    decision = CandidateVerification(lambda _: basis, _local, hosted)(
        call,
        composed_source=qualify,
    )

    assert (decision.status, decision.code) == (
        "pass",
        "exact-candidate-verification-current",
    )
    assert decision.composed_source == receipt
    assert decision.reads == (story_read, composition_read)
    assert decision.source_commits is None
    qualify.assert_called_once_with(basis)
    hosted.assert_called_once_with(_HOSTED)


@pytest.mark.parametrize(
    ("change", "status", "code"),
    [
        ("missing qualifier", "unavailable", "composed-source-provider-unavailable"),
        ("missing receipt", "unavailable", "composed-source-provider-unavailable"),
        ("other holder", "blocked", "composed-source-candidate-stale"),
        ("different source", "blocked", "composed-source-candidate-stale"),
        ("advanced upstream", "blocked", "composed-source-candidate-stale"),
        ("foreign target", "blocked", "hosted-candidate-target-mismatch"),
    ],
)
def test_candidate_gate_blocks_inapplicable_composition_before_verification(
    composed_candidate, change, status, code
):
    call, _, receipt = composed_candidate
    basis = replace(_BASIS, source_proof="composed")
    if change == "missing receipt":
        receipt = None
    elif change == "other holder":
        receipt = receipt.model_copy(update={"binding": "superseded-holder"})
    elif change == "different source":
        receipt = receipt.model_copy(
            update={"candidate": SourceSnapshot(commit="6" * 40, tree="7" * 40)}
        )
    elif change == "advanced upstream":
        basis = replace(basis, hosted=replace(_HOSTED, base="8" * 40))
    elif change == "foreign target":
        basis = replace(basis, hosted=replace(_HOSTED, target="refs/heads/sibling"))

    local = Mock(side_effect=_local)
    hosted = Mock(side_effect=_hosted)
    qualify = Mock(
        return_value=GuardDecision(
            "pass", "composition-qualified", composed_source=receipt
        )
    )
    decision = CandidateVerification(lambda _: basis, local, hosted)(
        call,
        composed_source=None if change == "missing qualifier" else qualify,
    )

    assert (decision.status, decision.code) == (status, code)
    assert decision.reads == ()
    assert decision.composed_source is None
    local.assert_not_called()
    hosted.assert_not_called()
    if change == "foreign target":
        qualify.assert_not_called()


@pytest.mark.parametrize("source_kind", ["story-tagged", "composed"])
def test_candidate_gate_retains_refusal_from_its_selected_source_authority(
    composed_candidate, source_kind
):
    call, _, _ = composed_candidate
    basis = replace(_BASIS, source_proof=source_kind)
    refusal = GuardDecision(
        "blocked", "source-is-stale", reason="The source pin moved."
    )
    selected = Mock(return_value=refusal)
    other = Mock()
    authorities = (
        {"ordinary_source": selected, "composed_source": other}
        if source_kind == "story-tagged"
        else {"ordinary_source": other, "composed_source": selected}
    )
    local = Mock(side_effect=_local)
    hosted = Mock(side_effect=_hosted)
    decision = CandidateVerification(lambda _: basis, local, hosted)(
        call, **authorities
    )

    assert decision is refusal
    selected.assert_called_once_with(basis)
    other.assert_not_called()
    local.assert_not_called()
    hosted.assert_not_called()

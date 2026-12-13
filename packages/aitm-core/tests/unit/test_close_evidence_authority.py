"""Resolve one exact closeout witness from injected retained records."""

from types import SimpleNamespace

import pytest

from aitm_core import evidence
from aitm_core.delivery.proofs import RevisionMapping, VerifiedDeliveryProof
from aitm_core.delivery.record import _verified_fact
from aitm_core.machine import completion_guards
from aitm_core.models.attempts import SourceSnapshot
from aitm_core.models.common import CommandResult, LocalOutcome, PublicationOutcome
from tests.unit.test_c39 import archive as archive
from tests.unit.test_c39 import git_delivery as git_delivery


@pytest.fixture
def retained_closeout(git_delivery, monkeypatch):
    request, close = git_delivery
    review = request.review
    source = SourceSnapshot(commit=review.reviewed.head, tree=review.reviewed.tree)
    active_review = SimpleNamespace(
        review_id=review.review_id,
        attempt=review.attempt,
        generation=review.generation,
        policy_digest=review.policy_digest,
        activation_capture=review.activation_capture,
        candidate_admission=None,
        local_candidate_admission=None,
        source=source,
        proof_refs=review.proof_refs,
    )
    activated = SimpleNamespace(
        payload=active_review,
        envelope=SimpleNamespace(sequence=4, id=review.activation_event),
    )
    capture_bytes = b"captured manifest bytes"
    capsule = SimpleNamespace(
        policy_digest=review.policy_digest,
        record=b"review",
        source_bytes=capture_bytes,
        execution_id="test-execution",
        execution_proof=review.proof_refs[0],
    )
    manifest = SimpleNamespace(
        story=review.story,
        attempt=review.attempt,
        generation=review.generation,
        policy_digest=review.policy_digest,
        content=capture_bytes,
        source=source,
        digest=review.activation_capture,
        authority_store="fixture-store",
    )
    managed = SimpleNamespace(
        phase="finished",
        outcome="passed",
        proof=capsule.execution_proof,
        generation=review.generation,
        candidate=SimpleNamespace(source=source, capture_manifest=manifest.digest),
        action_key="core.verify.local-pre-push",
        authority_store="fixture-store",
        authority_ref="refs/heads/planning",
    )
    proof = VerifiedDeliveryProof(
        review=review,
        target=request.target,
        authority="ordinary-git",
        method="fast-forward",
        previous_target=request.previous_target,
        merge_base=request.merge_base,
        result=source,
        ordered_parents=(request.previous_target,),
        mapping=(RevisionMapping(source=source, result=source),),
        proof_refs=close.proof_refs,
    )
    delivered = SimpleNamespace(
        payload=_verified_fact(proof),
        envelope=SimpleNamespace(
            sequence=5,
            policy_digest=review.policy_digest,
            id="delivery-event",
        ),
    )
    view = SimpleNamespace(
        story=review.story,
        raw=b"review entry\n",
        state=object(),
        snapshot=SimpleNamespace(tree="planning-tree"),
        policy=SimpleNamespace(
            source=SimpleNamespace(digest=review.policy_digest),
            workflow=SimpleNamespace(digest="workflow"),
        ),
        attempt=SimpleNamespace(
            started=SimpleNamespace(attempt=review.attempt),
            generation=review.generation,
            clock_mode="review-stopped",
            executions={capsule.execution_id: (managed,)},
        ),
        evidence=SimpleNamespace(
            effective_reviews={review.review_id: active_review},
            reviews={
                review.review_id: SimpleNamespace(
                    generation=review.generation, capsule_digest=review.capsule_digest
                )
            },
            facts={
                "core.review.activated": (activated,),
                "core.delivery.verified": (delivered,),
            },
        ),
        capsules={review.review_id: (b"capsule", capsule)},
        binding=SimpleNamespace(anchor=SimpleNamespace(store_uuid="fixture-store")),
        repo=SimpleNamespace(
            ref="refs/heads/planning",
            scoped_tree_path_names=lambda *_: (),
            read_blobs=lambda _, paths: dict.fromkeys(paths, proof.content),
        ),
        life=SimpleNamespace(kind="story", delivery_target=request.target),
    )
    monkeypatch.setattr(evidence, "expansion_child", lambda *_: None)
    predecessor = SimpleNamespace(
        envelope=SimpleNamespace(id="required-entry"),
        payload=SimpleNamespace(
            candidate_admission=None,
            source_commits=None,
            local_candidate_admission=None,
        ),
    )
    monkeypatch.setattr(evidence, "prior_review_entry", lambda *_: predecessor)
    monkeypatch.setattr(
        evidence,
        "CaptureManifest",
        SimpleNamespace(model_validate_json=lambda _: manifest),
    )
    monkeypatch.setattr(
        evidence,
        "SourceReviewRecord",
        SimpleNamespace(
            model_validate_json=lambda _: SimpleNamespace(source=review.reviewed)
        ),
    )
    return view, managed, manifest, proof


@pytest.mark.parametrize(
    ("case", "requirement"),
    [
        ("open expansion", evidence.EvidenceRequirement.EXPANSION),
        ("missing capsule", evidence.EvidenceRequirement.EFFECTIVE_REVIEW),
        ("different capsule policy", evidence.EvidenceRequirement.EFFECTIVE_REVIEW),
        ("invalid capture", evidence.EvidenceRequirement.MANAGED_RERUN),
        ("execution missing", evidence.EvidenceRequirement.MANAGED_RERUN),
        ("different capture authority", evidence.EvidenceRequirement.MANAGED_RERUN),
        ("activation execution missing", evidence.EvidenceRequirement.MANAGED_RERUN),
        ("prior review entry missing", evidence.EvidenceRequirement.LIFECYCLE),
        ("old delivery event", evidence.EvidenceRequirement.DELIVERY),
        ("different delivery target", evidence.EvidenceRequirement.DELIVERY),
    ],
)
def test_closeout_reports_specific_missing_evidence_before_accepting_delivery(
    retained_closeout, case, requirement, monkeypatch
):
    view, managed, manifest, proof = retained_closeout
    control = evidence.inspect_close_evidence(view)
    assert control.proof == proof
    assert control.proof_refs[0] == "review-entry:required-entry"
    assert control.proof_refs[-2] == "delivery:delivery-event"
    assert control.reads[-1].digest == proof.digest
    ((_, capsule),) = view.capsules.values()
    if case == "open expansion":
        monkeypatch.setattr(evidence, "expansion_child", lambda *_: 88)
    elif case == "missing capsule":
        view.capsules.clear()
    elif case == "different capsule policy":
        capsule.policy_digest = "c" * 64
    elif case == "invalid capture":

        def corrupt(_):
            raise ValueError("invalid retained capture")

        monkeypatch.setattr(
            evidence, "CaptureManifest", SimpleNamespace(model_validate_json=corrupt)
        )
    elif case == "execution missing":
        view.attempt.executions.clear()
    elif case == "different capture authority":
        manifest.authority_store = "unowned"
    elif case == "activation execution missing":
        managed.candidate.capture_manifest = manifest.digest
        (active_review,) = view.evidence.effective_reviews.values()
        active_review.activation_capture = "e" * 64
    elif case == "prior review entry missing":
        monkeypatch.setattr(evidence, "prior_review_entry", lambda *_: None)
    elif case == "old delivery event":
        view.evidence.facts["core.delivery.verified"][0].envelope.sequence = 1
    else:
        view.life.delivery_target = proof.target.model_copy(
            update={"ref": "refs/heads/different"}
        )
    result = evidence.inspect_close_evidence(view)
    assert result.requirement == requirement
    assert result.proof is None and result.reads == ()


@pytest.mark.parametrize(
    "case", ["other state", "old workflow", "old policy", "no transition"]
)
def test_prior_review_entry_requires_current_policy_and_actual_review_state(
    case, monkeypatch
):
    view = SimpleNamespace(
        raw=b"transition\n",
        policy=SimpleNamespace(
            source=SimpleNamespace(digest="current-policy"),
            workflow=SimpleNamespace(digest="current-workflow"),
        ),
        evidence=SimpleNamespace(facts={}),
    )
    transition = SimpleNamespace(
        sequence=2,
        type="core.note" if case == "no transition" else "core.state.changed",
        policy_digest="old-policy" if case == "old policy" else "current-policy",
        data={
            "to": {
                "state_id": "other"
                if case == "other state"
                else evidence.HOSTED_DELIVERY.review,
                "revision": "old-workflow"
                if case == "old workflow"
                else "current-workflow",
            }
        },
    )
    monkeypatch.setattr(completion_guards, "validate_envelope", lambda _: transition)
    assert completion_guards.prior_review_entry(view, 3) is None


@pytest.mark.parametrize("settled", [True, False])
def test_reconcile_closeout_refreshes_evidence_only_when_activation_settles(
    settled, monkeypatch
):
    authority = object()
    pending = evidence.CloseEvidence(
        requirement=evidence.EvidenceRequirement.EFFECTIVE_REVIEW
    )
    refreshed = evidence.CloseEvidence(
        requirement=evidence.EvidenceRequirement.DELIVERY
    )
    view = SimpleNamespace(
        life=SimpleNamespace(
            kind="story",
            workflow_state=SimpleNamespace(state_id=evidence.HOSTED_DELIVERY.review),
        )
    )
    views = [view, object()]
    loads = []

    def load(selected):
        assert selected is authority
        observed = views[len(loads)]
        loads.append(observed)
        return observed

    activation = SimpleNamespace(
        command=CommandResult(
            operation_id="activation",
            local=LocalOutcome.COMPLETED,
            publication=PublicationOutcome.VERIFIED
            if settled
            else PublicationOutcome.PENDING,
        )
    )
    monkeypatch.setattr(evidence, "_load", load)
    monkeypatch.setattr(
        evidence,
        "inspect_close_evidence",
        lambda observed: pending if observed is view else refreshed,
    )
    monkeypatch.setattr(evidence, "reconcile_review", lambda _: activation)
    result = evidence.reconcile_evidence(authority)
    assert result.activation is activation
    assert result.evidence == (refreshed if settled else pending)
    assert len(loads) == (2 if settled else 1)

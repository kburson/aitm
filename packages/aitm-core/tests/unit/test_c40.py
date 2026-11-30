"""Transformation approvals retain exact material and independent identities."""

from datetime import UTC, datetime

import pytest

from aitm_core.delivery.proofs import DeliveryReview, RevisionMapping
from aitm_core.delivery.transforms import (
    ApprovalAuthority,
    ApprovalObservation,
    ApprovedTransformation,
    CommitActor,
    CommitConstruction,
    TransformationPlan,
    TransformationRefused,
    TransformationUnavailable,
    TransformInputs,
    _independence,
)
from aitm_core.models.attempts import SourceSnapshot
from aitm_core.models.config import DeliveryTarget
from aitm_core.models.source_review import CodeReviewSource
from aitm_core.reviews.topology import IdentityBinding, IdentityMapping, Participant


@pytest.fixture
def plan():
    target = DeliveryTarget(repository="example/project", ref="refs/heads/trunk")
    pre = "1" * 40
    source = SourceSnapshot(commit="2" * 40, tree="3" * 40)
    result = SourceSnapshot(commit="4" * 40, tree="5" * 40)
    reviewed = CodeReviewSource(
        kind="code",
        repository=target.repository,
        scope=target.ref,
        base=pre,
        head=source.commit,
        tree=source.tree,
        input_manifest="a" * 64,
    )
    review = DeliveryReview(
        story=47,
        attempt="test-attempt",
        generation=1,
        review_id="source-review",
        activation_event="activated",
        capsule_digest="b" * 64,
        policy_digest="c" * 64,
        activation_capture="a" * 64,
        reviewed=reviewed,
        proof_refs=("review:activation",),
    )
    actor = CommitActor(
        name="Planner",
        email="planner@example.invalid",
        when=datetime(2026, 1, 1, tzinfo=UTC),
    )
    inputs = TransformInputs(
        review=review,
        target=target,
        previous_target=pre,
        merge_base=pre,
        method="squash",
        committer=actor,
        squash_message="Review applied\n",
    )
    body = CommitConstruction(
        tree=result.tree,
        parent=pre,
        author=actor.header,
        committer=actor.header,
        message=b"Review applied\n",
    )
    return TransformationPlan(
        inputs=inputs,
        construction=(body,),
        mapping=(RevisionMapping(source=source, result=result),),
    )


def test_approved_transformation_round_trips_exact_construction_and_mapping(plan):
    observation = ApprovalObservation(
        plan_digest=plan.digest,
        expected_result=plan.result,
        reviewer=Participant("fixture", "peer", "provider"),
        proof_refs=("peer:approved",),
    )
    approved = ApprovedTransformation(plan=plan, approval=observation)
    retained = ApprovedTransformation.model_validate_json(approved.content)
    assert retained == approved and retained.digest == approved.digest
    assert retained.plan.construction[0].raw == plan.construction[0].raw


@pytest.mark.parametrize("mutation", ["changed-plan", "changed-result"])
def test_approval_does_not_transfer_to_changed_plan_or_result(plan, mutation):
    digest = "f" * 64 if mutation == "changed-plan" else plan.digest
    result = (
        plan.result.model_copy(update={"tree": "f" * 40})
        if mutation == "changed-result"
        else plan.result
    )
    observation = ApprovalObservation(
        plan_digest=digest,
        expected_result=result,
        reviewer=Participant("fixture", "peer", "provider"),
        proof_refs=("peer:changed",),
    )
    with pytest.raises(ValueError, match="exact transformation or expected result"):
        ApprovedTransformation(plan=plan, approval=observation)


@pytest.mark.parametrize(
    "defect", ["empty", "same-session", "unknown", "same-provider"]
)
def test_approval_requires_documented_independence_from_every_holder(plan, defect):
    writer = Participant("fixture", "writer", "agent")
    prior = Participant("fixture", "retired", "different-agent")
    peer = Participant("review", "peer", "provider")
    implementations = () if defect == "empty" else (writer, prior)
    entries = [
        IdentityBinding(writer, "writer", "writer-family"),
        IdentityBinding(prior, "retired", "retired-family"),
    ]
    if defect != "unknown":
        entries.append(
            IdentityBinding(
                peer,
                "retired" if defect == "same-session" else "reviewer",
                "retired-family"
                if defect in ("same-session", "same-provider")
                else "reviewer-family",
            )
        )
    authority = ApprovalAuthority(
        implementations,
        IdentityMapping("retained-identity", tuple(entries)),
        "distinct-provider",
    )
    approval = ApprovalObservation(
        plan_digest=plan.digest,
        expected_result=plan.result,
        reviewer=peer,
        proof_refs=("peer:approval",),
    )
    kind = TransformationUnavailable if defect == "empty" else TransformationRefused
    with pytest.raises(kind):
        _independence(authority, approval)

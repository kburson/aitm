"""Managed delivery intent is bound to exact effective source and mutation scope."""

from contextlib import nullcontext
from types import SimpleNamespace

import pytest

from aitm_core.delivery import mutate
from aitm_core.delivery.intent import DeliveryIntent, TargetMutationGrant
from aitm_core.models.attempts import SourceSnapshot
from tests.unit.test_c40 import plan as plan


def test_managed_intent_round_trips_exact_pinned_authority(plan):
    inputs = plan.inputs
    intent = DeliveryIntent(
        review=inputs.review,
        target=inputs.target,
        previous_target=inputs.previous_target,
        merge_base=inputs.merge_base,
        method="merge",
        result=plan.result,
    )
    assert DeliveryIntent.model_validate_json(intent.content) == intent
    grant = TargetMutationGrant(
        intent=intent.digest,
        authorization="explicit-fixture",
        proof_refs=("owner-grant",),
    )
    assert grant.intent == intent.digest


@pytest.mark.parametrize(
    "field,value",
    [("previous_target", "a" * 40), ("method", "fast-forward"), ("method", "rebase")],
)
def test_intent_refuses_conflicting_target_or_strategy(plan, field, value):
    inputs = plan.inputs
    values = dict(
        review=inputs.review,
        target=inputs.target,
        previous_target=inputs.previous_target,
        merge_base=inputs.merge_base,
        method="merge",
        result=SourceSnapshot(commit="4" * 40, tree="5" * 40),
    )
    values[field] = value
    with pytest.raises(ValueError):
        DeliveryIntent(**values)


@pytest.mark.parametrize(
    "closed,clock_mode", [(True, "review-stopped"), (False, "active")]
)
def test_first_effect_requires_open_review_stopped_attempt(
    plan, monkeypatch, closed, clock_mode
):
    inputs = plan.inputs
    intent = DeliveryIntent(
        review=inputs.review,
        target=inputs.target,
        previous_target=inputs.previous_target,
        merge_base=inputs.merge_base,
        method="merge",
        result=plan.result,
    )
    authority = SimpleNamespace(
        story=intent.review.story, workspace=SimpleNamespace(lock=nullcontext)
    )
    attempt = SimpleNamespace(closed=closed, clock_mode=clock_mode)
    monkeypatch.setattr(
        mutate, "_load", lambda *a, **kw: SimpleNamespace(attempt=attempt)
    )
    monkeypatch.setattr(mutate, "read_claim", lambda *a: None)
    outcome = mutate.execute_delivery(authority, intent)
    assert outcome.status == "refused"
    assert "open review-stopped attempt" in outcome.reason


def test_ordinary_merge_refuses_squash_approval(plan):
    from aitm_core.delivery.transforms import (
        ApprovalObservation,
        ApprovedTransformation,
    )
    from aitm_core.reviews.topology import Participant

    inputs = plan.inputs
    approval = ApprovalObservation(
        plan_digest=plan.digest,
        expected_result=plan.result,
        reviewer=Participant("fixture", "peer", "provider"),
        proof_refs=("peer:approved",),
    )
    transformation = ApprovedTransformation(plan=plan, approval=approval)
    with pytest.raises(ValueError, match="take no transformation approval"):
        DeliveryIntent(
            review=inputs.review,
            target=inputs.target,
            previous_target=inputs.previous_target,
            merge_base=inputs.merge_base,
            method="merge",
            result=plan.result,
            transformation=transformation,
        )


def test_delivery_claim_binds_the_grant_to_exact_intent(plan):
    from aitm_core.delivery.intent import DeliveryClaim

    inputs = plan.inputs
    intent = DeliveryIntent(
        review=inputs.review,
        target=inputs.target,
        previous_target=inputs.previous_target,
        merge_base=inputs.merge_base,
        method="merge",
        result=plan.result,
    )
    unrelated = TargetMutationGrant(
        intent="0" * 64, authorization="separate-scope", proof_refs=("owner-grant",)
    )
    with pytest.raises(
        ValueError, match="does not authorize this exact delivery intent"
    ):
        DeliveryClaim(
            intent=intent, grant=unrelated, binding="binding", code_revision="9" * 40
        )


@pytest.mark.parametrize(
    ("method", "change", "message"),
    [
        ("merge", "parents", "exact ordered target"),
        ("fast-forward", "result", "exact source outcome"),
        ("merge", "scope", "exact review and target"),
    ],
)
def test_git_proof_refuses_mismatched_material(plan, method, change, message):
    from aitm_core.delivery.proofs import RevisionMapping, VerifiedDeliveryProof
    from aitm_core.models.config import DeliveryTarget

    inputs = plan.inputs
    source = plan.mapping[-1].source
    result = plan.result
    parents = (inputs.previous_target, source.commit)
    target = inputs.target
    if change == "parents":
        parents = parents[::-1]
    if change == "scope":
        target = DeliveryTarget(repository=target.repository, ref="refs/heads/other")
    with pytest.raises(ValueError, match=message):
        VerifiedDeliveryProof(
            review=inputs.review,
            target=target,
            authority="ordinary-git",
            method=method,
            previous_target=inputs.previous_target,
            merge_base=inputs.merge_base,
            result=result,
            ordered_parents=parents,
            mapping=(RevisionMapping(source=source, result=result),),
            proof_refs=("git:observation",),
        )

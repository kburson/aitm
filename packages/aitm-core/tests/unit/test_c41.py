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

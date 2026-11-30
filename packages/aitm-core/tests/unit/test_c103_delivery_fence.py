"""Qualify the pinned delivery fence decisions independently of Git I/O."""

from dataclasses import replace
from types import SimpleNamespace

import pytest

from aitm_core.events import core_reducers, fold
from aitm_core.machine.delivery_fence import admit_after_delivery_observation
from aitm_core.models.attempts import AttemptRecord, AttemptStarted, AttemptState
from aitm_core.models.evidence import (
    ActivityRecorded,
    DeliveryAdmitted,
    DeliveryVerified,
)
from aitm_core.models.operations import (
    BlobWrite,
    EventAppend,
    FinalizationIntent,
    Operation,
    OperationCategory,
    PreflightOutcome,
    ReadExpectation,
    RelatedWriteSet,
    story_event_path,
)
from aitm_core.reducers.evidence import EvidenceState
from aitm_core.relationships import EventContext
from tests.unit.test_c15 import OWNER, STAMP, graduated


def fenced(phase):
    state = fold([graduated()], core_reducers())
    started = AttemptStarted(
        attempt="attempt",
        generation=1,
        plan_generation=None,
        source=None,
        binding="holder",
        allowance_millis=100,
    )
    active = AttemptRecord(
        started=started,
        generation=1,
        binding="holder",
        allowance_millis=100,
    )
    attempts = AttemptState(
        story_id=16, current_attempt="attempt", attempts={"attempt": active}
    )
    admitted = DeliveryAdmitted(
        attempt="attempt",
        generation=1,
        intent="a" * 64,
        claim="b" * 64,
        path="claim",
        target="refs/heads/trunk",
        previous="c" * 40,
        result="d" * 40,
        binding="holder",
    )
    verified = DeliveryVerified(
        attempt="attempt",
        generation=1,
        source=None,
        deliverable_digest=None,
        target=admitted.target,
        result_ref=admitted.result,
        result_digest="e" * 64,
        method="merge",
        proof_refs=("receipt",),
        receipt_digest="e" * 64,
    )
    facts = {}
    if phase in {"pending", "verified", "conflicting"}:
        facts["core.delivery.admitted"] = (SimpleNamespace(payload=admitted),)
    if phase in {"verified", "ordinary"}:
        facts["core.delivery.verified"] = (SimpleNamespace(payload=verified),)
    if phase == "conflicting":
        other = admitted.model_copy(update={"result": "f" * 40})
        facts["core.delivery.admitted"] += (SimpleNamespace(payload=other),)
    return replace(
        state,
        domains={
            **state.domains,
            "evidence": EvidenceState(16, facts=facts),
            "attempts": attempts,
        },
    )


def operation(kind, category=OperationCategory.NORMAL, story=16, payload=b""):
    reads = (ReadExpectation(path=story_event_path(story), digest=None),)
    return Operation(
        operation_id="op",
        owner=OWNER,
        policy_digest="a" * 64,
        category=category,
        intent=FinalizationIntent(
            kind=kind, version=1, related_preconditions=reads, payload=payload
        ),
        change=RelatedWriteSet(read_set=reads),
    )


@pytest.mark.parametrize(
    ("phase", "kind", "category", "outcome", "reason"),
    [
        (
            "none",
            "state.transition",
            OperationCategory.NORMAL,
            PreflightOutcome.NOT_APPLICABLE,
            None,
        ),
        (
            "pending",
            "state.transition",
            OperationCategory.NORMAL,
            PreflightOutcome.BLOCKED,
            "delivery-observation-unresolved",
        ),
        (
            "pending",
            "delivery.managed-admission",
            OperationCategory.NORMAL,
            PreflightOutcome.BLOCKED,
            "delivery-observation-unresolved",
        ),
        (
            "pending",
            "core.attempt.trip",
            OperationCategory.STOP_RECONCILIATION,
            PreflightOutcome.BLOCKED,
            "delivery-observation-unresolved",
        ),
        (
            "pending",
            "delivery.observe",
            OperationCategory.NORMAL,
            PreflightOutcome.BLOCKED,
            "delivery-observation-unresolved",
        ),
        (
            "pending",
            "closeout.signoff",
            OperationCategory.NORMAL,
            PreflightOutcome.BLOCKED,
            "delivery-observation-unresolved",
        ),
        (
            "verified",
            "state.transition",
            OperationCategory.NORMAL,
            PreflightOutcome.BLOCKED,
            "verified-delivery-mutation-fenced",
        ),
        (
            "verified",
            "core.attempt.pivot",
            OperationCategory.STOP_RECONCILIATION,
            PreflightOutcome.BLOCKED,
            "verified-delivery-mutation-fenced",
        ),
        (
            "verified",
            "review.reconcile",
            OperationCategory.NORMAL,
            PreflightOutcome.BLOCKED,
            "verified-delivery-mutation-fenced",
        ),
        (
            "verified",
            "closeout.signoff",
            OperationCategory.NORMAL,
            PreflightOutcome.BLOCKED,
            "verified-delivery-mutation-fenced",
        ),
        (
            "ordinary",
            "core.binding.implementation",
            OperationCategory.NORMAL,
            PreflightOutcome.BLOCKED,
            "verified-delivery-mutation-fenced",
        ),
        (
            "conflicting",
            "delivery.observe",
            OperationCategory.NORMAL,
            PreflightOutcome.UNAVAILABLE,
            "delivery-observation-conflicting",
        ),
    ],
)
def test_fence_classifies_the_exact_state_and_operation(
    phase, kind, category, outcome, reason
):
    result = admit_after_delivery_observation(
        {16: fenced(phase)}, operation(kind, category)
    )
    assert (result.outcome, result.reason) == (outcome, reason)


def test_read_only_sync_and_unrelated_story_are_not_implementation_mutations():
    state = {16: fenced("pending")}
    sync = operation("workspace-sync", OperationCategory.AUTHORED_SYNC)
    assert (
        admit_after_delivery_observation(state, sync).outcome == PreflightOutcome.PASSED
    )
    other = operation("state.transition", story=17)
    assert (
        admit_after_delivery_observation(state, other).outcome
        == PreflightOutcome.NOT_APPLICABLE
    )


def test_authored_sync_cannot_write_post_delivery_source():
    op = operation("workspace-sync", OperationCategory.AUTHORED_SYNC)
    path = ".aitm/stories/000/16/story.md"
    reads = (*op.change.read_set, ReadExpectation(path=path, digest=None))
    changed = op.model_copy(
        update={
            "change": RelatedWriteSet(
                read_set=reads, writes=(BlobWrite(path=path, content=b"new work"),)
            ),
        }
    )
    result = admit_after_delivery_observation({16: fenced("verified")}, changed)
    assert (result.outcome, result.reason) == (
        PreflightOutcome.BLOCKED,
        "verified-delivery-mutation-fenced",
    )


def test_unrelated_read_dependency_does_not_fence_a_different_story_write():
    op = operation("workspace-sync", OperationCategory.AUTHORED_SYNC, story=17)
    path = ".aitm/stories/000/17/story.md"
    reads = (
        *op.change.read_set,
        ReadExpectation(path=path, digest=None),
        ReadExpectation(path=story_event_path(16), digest="a" * 64),
    )
    changed = op.model_copy(
        update={
            "change": RelatedWriteSet(
                read_set=reads, writes=(BlobWrite(path=path, content=b"unrelated"),)
            ),
        }
    )
    result = admit_after_delivery_observation({16: fenced("pending")}, changed)
    assert result.outcome == PreflightOutcome.NOT_APPLICABLE


def test_late_activity_retains_an_observation_without_changing_delivery_authority():
    state = fenced("verified")
    op = operation("core.activity.recorded")
    context = EventContext(op.operation_id, OWNER, STAMP, op.policy_digest)
    activity = ActivityRecorded(
        producer="fixture",
        session="holder",
        attempt="attempt",
        observed_at=STAMP,
        ended_at=STAMP,
        recorded_at=STAMP,
        coverage="partial",
        freshness="historical",
    )
    event = context.encode(
        16, "core.activity.recorded", state, activity, "late", include_null_data=True
    )
    observed = op.model_copy(
        update={
            "change": RelatedWriteSet(
                read_set=op.change.read_set,
                events=(EventAppend(story=16, records=(event,)),),
            ),
        }
    )
    result = admit_after_delivery_observation({16: state}, observed)
    assert result.outcome == PreflightOutcome.PASSED

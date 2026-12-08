"""Exercise the input decisions of the configured same-attempt rework edge."""

from dataclasses import replace
from datetime import datetime
from types import SimpleNamespace

import pytest

from aitm_core.events import StoryState, core_reducers, fold
from aitm_core.machine.rework import evaluate_rework
from aitm_core.models.attempts import (
    AttemptRecord,
    AttemptStarted,
    AttemptState,
    ClockChanged,
    SourceSnapshot,
)
from aitm_core.models.evidence import ReviewActivated, ReviewInvalidated, ReviewRecorded
from aitm_core.reducers.evidence import EvidenceState
from tests.unit.test_c15 import graduated

AT = "2026-11-30T12:00:00+00:00"
SOURCE = SourceSnapshot(commit="a" * 40, tree="b" * 40)


@pytest.fixture
def fixture():
    started = AttemptStarted(
        attempt="attempt",
        generation=3,
        plan_generation=1,
        source=SOURCE,
        binding="bound",
        allowance_millis=5000,
    )
    clock = ClockChanged(
        attempt="attempt",
        generation=3,
        cause_event_id="effective",
        **{"from": "active", "to": "review-stopped"},
        observed_at=datetime.fromisoformat(AT),
        used_millis=900,
    )
    active = AttemptRecord(
        started=started,
        generation=3,
        binding="bound",
        allowance_millis=5000,
        used_millis=900,
        clocks=(clock,),
    )
    approval = ReviewActivated(
        review_id="review",
        attempt="attempt",
        generation=3,
        source=SOURCE,
        policy_digest="c" * 64,
        proof_refs=("proof",),
        reason="Qualified",
    )
    attempts = AttemptState(
        story_id=16, current_attempt="attempt", attempts={"attempt": active}
    )
    evidence = EvidenceState(16, effective_reviews={"review": approval})
    lifecycle = fold([graduated()], core_reducers()).domains["lifecycle"]
    state = StoryState(
        story_id=16,
        domains={
            "attempts": attempts,
            "evidence": evidence,
            "lifecycle": lifecycle,
        },
    )
    context = SimpleNamespace(
        story=16,
        binding_ref="refs/heads/work",
        binding_attempt="attempt",
        source=SOURCE,
        operation_id="rework",
        policy_digest="c" * 64,
        at=AT,
        owner=SimpleNamespace(binding="bound", generation=3),
        reason="Invalidate the previous candidate",
    )
    return state, context, active, evidence


def test_explicit_invalidation_keeps_the_attempt_and_resumes_the_clock(fixture):
    state, request, _, _ = fixture
    guard, events = evaluate_rework(request, state)
    assert guard.status == "pass"
    (invalid_type, invalid_id, invalidation), (clock_type, _, clock) = events
    assert invalid_type == "core.review.invalidated"
    assert invalidation.review_id == "review" and invalidation.resumes_execution
    assert clock_type == "core.attempt.clock.changed"
    assert (clock.attempt, clock.generation, clock.used_millis) == ("attempt", 3, 900)
    assert (clock.from_mode, clock.to_mode, clock.cause_event_id) == (
        "review-stopped",
        "active",
        invalid_id,
    )


@pytest.mark.parametrize(
    ("mutation", "value", "code"),
    [
        ("binding_ref", None, "rework-binding-unavailable"),
        ("binding_ref", "refs/remotes/origin/work", "rework-binding-unavailable"),
        ("source", None, "rework-binding-unavailable"),
        ("binding_attempt", "wrong", "rework-binding-stale"),
        ("binding", "other", "rework-binding-stale"),
        ("generation", 2, "rework-binding-stale"),
        ("reason", None, "rework-signal-required"),
        ("reason", " \t", "rework-signal-required"),
    ],
)
def test_rework_refuses_unqualified_authority_or_missing_signal(
    fixture, mutation, value, code
):
    state, request, _, _ = fixture
    if mutation in {"binding", "generation"}:
        setattr(request.owner, mutation, value)
    else:
        setattr(request, mutation, value)
    guard, events = evaluate_rework(request, state)
    assert (guard.status, guard.code) == ("blocked", code)
    assert events == ()


def test_current_changes_requested_uses_already_active_clock(fixture):
    state, request, active, evidence = fixture
    request.reason = None
    clock = active.clocks[0].model_copy(update={"to_mode": "active"})
    active = active.model_copy(update={"clocks": (clock,)})
    changes = ReviewRecorded(
        review_id="changes",
        attempt="attempt",
        generation=3,
        source=SOURCE,
        verdict="changes",
        reviewer_ref="reviewer",
        proof_refs=("proof",),
    )
    domains = {
        **state.domains,
        "attempts": state.domains["attempts"].model_copy(
            update={"attempts": {"attempt": active}}
        ),
        "evidence": replace(
            evidence,
            effective_reviews={},
            reviews={"changes": changes},
            facts={
                "core.review.recorded": (
                    SimpleNamespace(
                        payload=changes,
                        envelope=SimpleNamespace(
                            sequence=1, policy_digest=request.policy_digest
                        ),
                    ),
                )
            },
        ),
    }
    guard, events = evaluate_rework(request, replace(state, domains=domains))
    assert guard.status == "pass"
    assert events == ()


def test_closed_attempt_cannot_resume(fixture):
    state, request, active, _ = fixture
    attempts = state.domains["attempts"].model_copy(
        update={"attempts": {"attempt": active.model_copy(update={"closed": True})}}
    )
    guard, events = evaluate_rework(
        request, replace(state, domains={**state.domains, "attempts": attempts})
    )
    assert (guard.status, guard.code) == ("blocked", "rework-attempt-unavailable")
    assert events == ()


def test_retained_failed_equivalence_invalidation_is_current_after_review_exit(fixture):
    state, request, active, evidence = fixture
    request.reason = None
    old = next(iter(evidence.effective_reviews.values()))
    invalidation = ReviewInvalidated(**old.model_dump(), resumes_execution=True)
    clock = active.clocks[0].model_copy(update={"to_mode": "active"})
    attempts = state.domains["attempts"].model_copy(
        update={
            "attempts": {"attempt": active.model_copy(update={"clocks": (clock,)})},
        }
    )
    evidence = replace(
        evidence,
        effective_reviews={},
        facts={
            "core.review.invalidated": (
                SimpleNamespace(
                    payload=invalidation,
                    envelope=SimpleNamespace(
                        sequence=5, policy_digest=request.policy_digest
                    ),
                ),
            )
        },
    )
    state = replace(
        state, domains={**state.domains, "attempts": attempts, "evidence": evidence}
    )
    guard, events = evaluate_rework(request, state, last_exit=4)
    assert guard.status == "pass" and events == ()
    stale, events = evaluate_rework(request, state, last_exit=5)
    assert (stale.status, stale.code, events) == (
        "blocked",
        "rework-signal-required",
        (),
    )


@pytest.mark.parametrize("kind", ["core.delivery.admitted", "core.delivery.verified"])
def test_delivery_must_reconcile_before_rework(fixture, kind):
    state, request, _, evidence = fixture
    evidence = replace(
        evidence,
        facts={kind: (SimpleNamespace(payload=SimpleNamespace(attempt="attempt")),)},
    )
    guard, events = evaluate_rework(
        request, replace(state, domains={**state.domains, "evidence": evidence})
    )
    assert (guard.status, guard.code, events) == (
        "blocked",
        "rework-delivery-must-reconcile",
        (),
    )

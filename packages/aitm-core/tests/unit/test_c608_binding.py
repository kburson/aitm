"""Review only sees complete, causally retained implementation membership."""

from copy import deepcopy

import pytest

from aitm_core.events import core_reducers, fold
from aitm_core.reducers import evidence
from aitm_core.reducers.attempts import fold_attempt
from aitm_core.reviews.topology import Participant
from tests.unit.test_c55 import SOURCE, START, TIME, clock, fact, records, start_clock


def started(session, generation, *, participant=True):
    context = {
        "authority_store": "store",
        "source": SOURCE,
        "participant": {
            "namespace": "declared",
            "session": session,
            "provider": "agent",
        }
        if participant
        else None,
    }
    return fact(
        "core.session.started",
        generation,
        session=session,
        purpose="implementation",
        binding="binding-1",
        branch="refs/heads/work",
        head=SOURCE["commit"],
        worktree="/fixture",
        allowed_paths=[],
        implementation=context,
    )


def replacement():
    return (
        fact(
            "core.session.ended",
            session="first",
            binding="binding-1",
            reason="implementation-recovery",
        ),
        started("second", 2),
        fact(
            "core.attempt.implementation-rebound",
            2,
            prior_generation=1,
            prior_binding="binding-1",
            binding="binding-1",
            source=SOURCE,
            branch="refs/heads/work",
            recovery_id="op3",
            observed_at=TIME,
        ),
    )


def reviewed(*batches, generation=2):
    state = fold(records(*batches), core_reducers())
    reader = getattr(evidence, "implementation_participants", None)
    assert callable(reader), (
        "source review must be able to read complete implementation history"
    )
    attempt = state.domains["attempts"].attempts["a1"]
    return attempt, reader(state, attempt, generation, authority_store="store")


def test_rebound_extends_membership_and_preserves_the_clock():
    active, participants = reviewed(
        (started("first", 1),), (START, clock("e2", None, "active")), replacement()
    )
    assert active.generation == 2
    assert active.clock_mode == "active"
    assert active.allowance_millis == 60000 and active.used_millis == 0
    assert participants == (
        Participant("declared", "first", "agent"),
        Participant("declared", "second", "agent"),
    )


def test_reviewed_generation_keeps_original_membership():
    active, participants = reviewed(
        (started("first", 1),),
        (START, clock("e2", None, "active")),
        replacement(),
        generation=1,
    )
    assert active.generation == 2
    assert participants == (Participant("declared", "first", "agent"),)


def test_old_attempt_and_unknown_identity_are_unavailable():
    assert reviewed(start_clock(), generation=1)[1] is None
    assert (
        reviewed(
            (started("first", 1, participant=False),),
            (START, clock("e2", None, "active")),
            generation=1,
        )[1]
        is None
    )


@pytest.mark.parametrize(
    ("index", "field", "value"),
    [
        (0, "generation", 8),
        (1, "binding", "foreign"),
        (2, "recovery_id", "different"),
        (2, "source", {"commit": "f" * 40, "tree": "d" * 40}),
    ],
)
def test_mismatched_recovery_facts_cannot_replay(index, field, value):
    batch = deepcopy(replacement())
    batch[index][1][field] = value
    with pytest.raises(ValueError):
        reviewed((started("first", 1),), (START, clock("e2", None, "active")), batch)


@pytest.mark.parametrize(
    ("index", "field", "value"),
    [
        (0, "generation", 8),
        (0, "binding", "foreign"),
        (1, "binding", "foreign"),
        (1, "branch", "refs/heads/foreign"),
        (
            1,
            "implementation",
            {
                "authority_store": "store",
                "source": {"commit": SOURCE["commit"], "tree": "f" * 40},
            },
        ),
        (1, "operation_id", "different"),
        (2, "operation_id", "different"),
        (2, "sequence", 99),
    ],
)
def test_attempt_fold_rejects_inexact_retained_handoff(index, field, value):
    events = records(
        (started("first", 1),), (START, clock("e2", None, "active")), replacement()
    )
    state = fold(events[:-3], core_reducers())
    ended, successor, rebound = events[-3:]
    handoff = [ended, successor, rebound]
    event = handoff[index]
    update = (
        {field: value}
        if field in {"operation_id", "sequence"}
        else {"data": {**event.data, field: value}}
    )
    handoff[index] = event.model_copy(update=update)
    ended, successor, rebound = handoff
    state = evidence.fold_evidence(evidence.fold_evidence(state, ended), successor)
    with pytest.raises(
        evidence.EvidenceIntegrityError, match="Implementation recovery"
    ):
        fold_attempt(state, rebound)


def test_recovery_preserves_measured_engagement_and_ignores_late_old_holder():
    from datetime import datetime, timedelta

    from aitm_core.activity import ActivityObservation, ingest_activity
    from aitm_core.ext.api import ProducerRef
    from aitm_core.rules.timing import engagement

    active, _ = reviewed(
        (started("first", 1),), (START, clock("e2", None, "active")), replacement()
    )
    opened = datetime.fromisoformat(TIME)
    cutoff = opened + timedelta(seconds=10)
    handoff = active.implementation_rebounds[0].model_copy(
        update={"observed_at": cutoff}
    )
    active = active.model_copy(update={"implementation_rebounds": (handoff,)})
    producer = ProducerRef(
        id="fixture.engagement",
        version=1,
        measurement_contract="engaged-interval/v1",
        coverage_class="measured-engagement",
    )

    def observe(identity, generation, start, end, published):
        return ActivityObservation(
            source_id=identity,
            actor="author",
            actor_kind="agent",
            session=identity,
            attempt="a1",
            generation=generation,
            binding="binding-1",
            observed_at=opened + timedelta(seconds=start),
            ended_at=opened + timedelta(seconds=end),
            recorded_at=opened + timedelta(seconds=published),
            evidence=("observed",),
        )

    observations = ingest_activity(
        producer,
        (
            observe("first", 1, 0, 6, 7),
            observe("second", 2, 10, 14, 14),
            observe("late", 1, 6, 9, 11),
        ),
    ).records
    result = engagement(active, observations, as_of=opened + timedelta(seconds=20))
    assert result.measured_millis == 10000
    assert any("late" in reason for reason in result.unknown)

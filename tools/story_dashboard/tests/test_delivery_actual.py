from dataclasses import replace

from tools.story_dashboard.delivery import (
    CloseKey,
    VerifiedCycle,
    Work,
    project_delivery,
)


def cycle(story, *, pickup=0, done=100, close=None, **fields):
    return VerifiedCycle(
        CloseKey("project", story, close or f"close-{story}"),
        f"cycle-{story}",
        pickup=pickup,
        done=done,
        **fields,
    )


def result(item):
    return project_delivery({item.key: (item,)}, {item.key.story: item.key})[
        item.key.story
    ]


def test_actual_subtracts_only_parked_or_exclusive_user_wait():
    item = cycle(
        1,
        done=240,
        parking=(("backlog", (15, 60)), ("ready", (80, 120))),
        pauses=((140, 170),),
        work=(Work("review", "review", (150, 160)),),
    )
    observed = result(item)
    assert (observed.actual_ms, observed.calendar_ms, observed.user_pause_ms) == (
        135,
        240,
        20,
    )
    assert observed.reviewer_ms == 10
    assert result(replace(item, work=())).actual_ms == 125


def test_open_pause_or_parking_conflict_withholds_actual():
    assert result(cycle(1, gaps=("unresolved-user-request",))).actual_ms is None
    assert (
        result(
            cycle(
                1,
                parking=(("ready", (10, 20)),),
                work=(Work("tool", "tool", (16, 21)),),
            )
        ).actual_ms
        is None
    )


def test_reopen_preserves_closed_periods_without_counting_the_gap():
    first = cycle(1, done=60)
    final = replace(
        cycle(1, pickup=100, done=115, close="second"), cycle="second-cycle"
    )
    records = {first.key: (first,), final.key: (first, final)}
    assert project_delivery(records, {1: final.key})[1].actual_ms == 75
    assert project_delivery(records, {1: first.key})[1].actual_ms == 60
    assert project_delivery(records, {1: None})[1].actual_ms is None


def test_epic_sums_pinned_children_and_distinct_orchestration():
    left, right = cycle(2, done=60), cycle(3, done=90)
    epic = cycle(
        1,
        done=110,
        children=(left.key, right.key),
        work=(Work("orchestration", "agent", (15, 30)),),
    )
    records = {c.key: (c,) for c in (left, right, epic)}
    observed = project_delivery(records, {1: epic.key})[1]
    assert (observed.actual_ms, observed.calendar_ms) == (165, 110)
    assert (
        project_delivery(records | {right.key: ()}, {1: epic.key})[1].actual_ms is None
    )
    nested = cycle(5, done=160, children=(epic.key, left.key))
    assert (
        project_delivery(records | {nested.key: (nested,)}, {5: nested.key})[
            5
        ].actual_ms
        is None
    )


def test_early_work_and_pre_pickup_parking_have_separate_bounds():
    observed = result(
        cycle(
            1,
            pickup=50,
            start=5,
            done=100,
            parking=(("backlog", (10, 20)), ("ready", (30, 40))),
        )
    )
    assert (
        observed.actual_ms,
        observed.calendar_ms,
        observed.backlog_ms,
        observed.ready_ms,
    ) == (75, 50, 10, 10)
    assert result(cycle(1, done=0)).actual_ms == 0


def test_unrelated_in_flight_work_never_extends_a_user_pause():
    observed = result(
        cycle(
            1,
            done=500,
            pauses=((72, 94),),
            work=(
                Work("review", "review", (190, 210)),
                Work("ci", "ci", (320, 399)),
            ),
        )
    )
    assert (observed.user_pause_ms, observed.actual_ms) == (22, 478)


def test_additive_delivery_v1_stays_v1():
    left, right = cycle(2, done=10), cycle(3, done=10)
    parent = cycle(1, done=10, children=(left.key, right.key))
    records = {c.key: (c,) for c in (left, right, parent)}
    legacy = project_delivery(records, {1: parent.key})[1].wire()
    assert (legacy["version"], legacy["actual_ms"], legacy["calendar_ms"]) == (
        "aitm.delivery-time/v1",
        20,
        10,
    )

from dataclasses import replace

from test_timing import event as lifecycle_event
from test_timing import observation, tree

from tools.story_dashboard.attribution import TimingFacts
from tools.story_dashboard.delivery import project_delivery
from tools.story_dashboard.snapshot import _build

MINUTE = 60_000


def event(story, minute, state, **data):
    if state == "done":
        data.setdefault("evidence", ["plan/verified-close-readback.json"])
    return lifecycle_event(story, minute, state, **data)


def deliveries(planning, *rows):
    facts = TimingFacts(rows, (), {}, {}, planning.gaps)
    return project_delivery(planning, facts)


def window(start, end, *, story=186, kind="delivery-window"):
    return observation(
        f"{story}-{start}-{end}",
        start,
        end,
        story=story,
        kind=kind,
        turn=f"work-{story}",
    )


def test_story_actual_deducts_both_parked_states_and_user_pause():
    planning = tree(
        states={186: "done"},
        descendants={186: ()},
        events=tuple(
            event(186, minute, state)
            for minute, state in (
                (15, "backlog"),
                (60, "refine"),
                (80, "ready-for-plan"),
                (120, "plan"),
                (240, "done"),
            )
        ),
    )
    timing = deliveries(
        planning,
        window(0, 240),
        observation("pickup", 0, None, phase="all-phase", kind="workflow-start"),
        observation("user", 140, 170, kind="owner-wait"),
        replace(observation("ci", 190, 220, kind="blocked-wait"), wait_reason="ci"),
        observation("review", 200, 225, actor="reviewer", role="reviewer"),
    )[186]
    assert timing.actual.milliseconds == 125 * MINUTE
    assert timing.actual.coverage == "complete"
    assert timing.calendar.milliseconds == 240 * MINUTE
    assert timing.backlog_ms == 45 * MINUTE
    assert timing.ready_for_planning_ms == 40 * MINUTE
    assert timing.user_pause_ms == 30 * MINUTE
    assert timing.reviewer_ms == 25 * MINUTE


def test_repeat_parking_and_overlap_deduct_once_and_keep_concurrent_ci():
    planning = tree(
        states={186: "done"},
        descendants={186: ()},
        events=tuple(
            event(186, minute, state)
            for minute, state in (
                (0, "plan"),
                (10, "backlog"),
                (20, "refine"),
                (25, "ready-for-plan"),
                (30, "plan"),
                (40, "backlog"),
                (50, "plan"),
                (60, "done"),
            )
        ),
    )
    timing = deliveries(
        planning,
        window(0, 60),
        observation("user", 15, 35, kind="owner-wait"),
        replace(observation("ci", 20, 25, kind="blocked-wait"), wait_reason="ci"),
    )[186]
    assert timing.actual.milliseconds == 30 * MINUTE
    assert timing.backlog_ms == 20 * MINUTE
    assert timing.ready_for_planning_ms == 5 * MINUTE
    assert timing.user_pause_ms == 5 * MINUTE


def test_epic_sums_distinct_parallel_and_nested_delivery():
    states = {180: "done", 181: "done", 186: "done", 187: "done"}
    planning = replace(
        tree(
            states=states,
            descendants={180: (181, 186, 187), 181: (186,), 186: (), 187: ()},
            events=tuple(
                event(n, close, "done")
                for n, close in ((186, 60), (187, 90), (181, 100), (180, 110))
            ),
        ),
        parents={181: 180, 186: 181, 187: 180},
    )
    timing = deliveries(
        planning,
        window(0, 60),
        window(0, 90, story=187),
        window(0, 15, story=180, kind="orchestration-window"),
        observation(
            "epic-pickup", 0, None, story=180, phase="all-phase", kind="workflow-start"
        ),
    )
    assert timing[180].actual.milliseconds == 165 * MINUTE
    assert timing[180].calendar.milliseconds == 110 * MINUTE
    assert timing[180].actual.coverage == "partial"
    assert timing[181].actual.milliseconds == 60 * MINUTE


def test_reopen_preserves_historical_delivery_without_closed_gap():
    planning = tree(
        states={186: "done"},
        descendants={186: ()},
        events=(
            event(186, 30, "done"),
            event(186, 100, "plan"),
            event(186, 120, "done"),
        ),
    )
    timing = deliveries(planning, window(0, 30), window(100, 120))[186]
    assert timing.actual.milliseconds == 50 * MINUTE
    assert timing.calendar.milliseconds == 120 * MINUTE


def test_unresolved_user_pause_holds_the_uncertain_tail():
    planning = tree(
        states={186: "done"},
        descendants={186: ()},
        events=(event(186, 60, "done"),),
    )
    timing = deliveries(
        planning,
        window(0, 60),
        observation("request", 20, None, kind="owner-request"),
    )[186]
    assert timing.actual.milliseconds == 20 * MINUTE
    assert timing.actual.coverage == "partial"


def test_engagement_only_history_has_no_delivery_actual():
    planning = tree(
        states={186: "done"},
        descendants={186: ()},
        events=(event(186, 60, "done"),),
    )
    timing = deliveries(planning, observation("work", 0, 10))[186]
    assert timing.actual.milliseconds is None
    assert timing.actual.coverage == "unknown"
    snapshot, _ = _build(planning, None)
    assert snapshot["stories"][0]["delivery"]["actual"]["coverage"] == "unknown"


def test_duplicate_and_unattested_done_do_not_qualify():
    for terminal in (
        lifecycle_event(186, 60, "done"),
        event(186, 60, "done", disposition="duplicate"),
    ):
        planning = tree(states={186: "done"}, events=(terminal,), descendants={186: ()})
        assert deliveries(planning, window(0, 60))[186].actual.milliseconds is None


def test_unresolved_pending_wait_without_checkpoint_drops_uncertain_tail():
    planning = tree(
        states={186: "done"},
        descendants={186: ()},
        events=(event(186, 60, "done"),),
    )
    pending = observation("pending", 20, None, kind="pending-wait")
    result = deliveries(planning, window(0, 60), pending)[186]
    assert result.actual.milliseconds == 20 * MINUTE
    assert result.actual.coverage == "partial"


def test_inconsistent_parking_transition_holds_delivery_value():
    planning = tree(
        states={186: "done"},
        descendants={186: ()},
        events=(
            event(186, 0, "plan"),
            event(186, 20, "plan", **{"from": "backlog"}),
            event(186, 60, "done"),
        ),
    )
    result = deliveries(planning, window(0, 60))[186]
    assert result.actual.milliseconds is None
    assert "discontinuous-lifecycle-state" in result.actual.reasons


def test_late_child_delivery_does_not_change_closed_epic():
    planning = replace(
        tree(
            states={181: "done", 186: "done"},
            descendants={181: (186,), 186: ()},
            events=(
                event(186, 60, "done"),
                event(181, 70, "done"),
                event(186, 80, "plan"),
                event(186, 100, "done"),
            ),
        ),
        parents={186: 181},
    )
    result = deliveries(
        planning,
        window(0, 60),
        window(80, 100),
        observation("later-pause", 85, 95, kind="owner-wait"),
    )
    assert result[181].actual.milliseconds == 60 * MINUTE
    assert result[186].actual.milliseconds == 70 * MINUTE


def test_native_event_sequence_and_prefix_detect_a_lost_event():
    import hashlib
    import json

    import pytest

    from tools.story_dashboard.evidence import _native_record

    prefix, seen = hashlib.sha256(), {}
    first = {"id": "first", "sequence": 1, "prior_log_digest": prefix.hexdigest()}
    first_bytes = json.dumps(first).encode() + b"\n"
    assert _native_record(prefix, seen, first, first_bytes)
    assert not _native_record(prefix, seen, first, first_bytes)
    skipped = {"id": "third", "sequence": 3, "prior_log_digest": prefix.hexdigest()}
    with pytest.raises(ValueError, match="discontinuous"):
        _native_record(prefix, seen, skipped, json.dumps(skipped).encode() + b"\n")
    wrong_prefix = {"id": "second", "sequence": 2, "prior_log_digest": "0" * 64}
    with pytest.raises(ValueError, match="discontinuous"):
        _native_record(prefix, seen, wrong_prefix, json.dumps(wrong_prefix).encode())


def test_capture_checkpoint_detects_a_lost_final_event():
    import pytest

    from tools.story_dashboard.capture_audit import check_capture

    records = [
        {"cursor": 10, "id": "pickup", "kind": "start"},
        {"cursor": 11, "id": "block", "kind": "user-block", "request": "r"},
        {"cursor": 12, "id": "reply", "kind": "user-unblock", "request": "r"},
        {"cursor": 13, "id": "done", "kind": "end"},
    ]
    claim = {"first_cursor": 10, "last_cursor": 13, "records": records}
    check_capture(claim)
    with pytest.raises(ValueError, match="missing capture events"):
        check_capture(claim | {"records": records[:-1]})
    with pytest.raises(ValueError, match="unresolved user block"):
        check_capture(
            claim
            | {
                "records": [
                    *records[:2],
                    records[2] | {"kind": "handoff", "request": None},
                    records[3],
                ]
            }
        )


def test_admitted_capture_emits_user_wait_from_block_and_actual_response():
    import pytest

    from tools.story_dashboard.attribution import _v1
    from tools.story_dashboard.evidence import Receipt, Registration, _timing

    def at(hour, minute):
        return f"2026-11-10T{hour:02d}:{minute:02d}:00Z"

    row = {
        "observation_id": "window",
        "actor": "worker",
        "phase": "all-phase",
        "role": "implementer",
        "kind": "delivery-window",
        "coverage": "complete",
        "basis": "verified-delivery-window",
        "start_utc": at(9, 0),
        "end_utc": at(10, 0),
        "capture": {
            "first_cursor": 10,
            "last_cursor": 13,
            "records": [
                {"cursor": 10, "id": "start", "kind": "start", "at_utc": at(9, 0)},
                {
                    "cursor": 11,
                    "id": "q",
                    "kind": "user-block",
                    "request": "r",
                    "at_utc": at(9, 15),
                },
                {
                    "cursor": 12,
                    "id": "a",
                    "kind": "user-unblock",
                    "request": "r",
                    "at_utc": at(9, 35),
                },
                {"cursor": 13, "id": "end", "kind": "end", "at_utc": at(10, 0)},
            ],
        },
    }
    recorded = event(186, 61, "done").timestamp
    source = {"sha256": "a" * 64}
    _timing(row, recorded, source)
    with pytest.raises(ValueError, match="missing capture checkpoints"):
        _timing({k: v for k, v in row.items() if k != "capture"}, recorded, source)
    receipt = Receipt(
        Registration(
            186,
            "aitm",
            "story-timing-receipt",
            "attachments/timing/window-186.json",
            "b" * 64,
            "window",
            "journal",
            recorded,
        ),
        "aitm.story-timing-receipt/v1",
        recorded,
        source,
        (row,),
    )
    captured = _v1(receipt, ".aitm/stories/001/186/story.md")
    assert [r.kind for r in captured] == ["delivery-window", "owner-wait"]
    assert captured[1].end_ms - captured[1].start_ms == 20 * MINUTE

#!/usr/bin/env python3
"""Run against pinned #1142 checkout with project and dashboard tests on PYTHONPATH."""
import json

from test_timing import event, observation, stamp, tree
from tools.story_dashboard.capture_audit import check_capture
from tools.story_dashboard.evidence import Event
from tools.story_dashboard.tests.test_delivery import deliveries, window

EPIC, A, B = 181, 186, 187
MINUTE = 60_000


def close(story, minute, operation, *, pins=None):
    outcome = {"phase": "close"}
    if pins is not None:
        outcome |= {"delivery_children": [A, B], "delivery_child_closes": pins}
    specs = (
        ("core.state.changed", {"to": {"state_id": "done", "terminal": True},
                                "edge": {"kind": "terminal"}, "disposition": "delivered"}, None),
        ("core.outcome.recorded", outcome, "synthetic-close-receipt"),
        ("core.signoff.recorded", {}, None),
    )
    return tuple(Event(story, kind, stamp(minute), data, f"synthetic:{operation}:{kind}",
                       stamp(minute), None, 1, None, operation_id=operation, close_receipt=receipt)
                 for kind, data, receipt in specs)


def project(pins):
    rows = (
        *close(A, 60, "close-a1"),
        *close(B, 75, "close-b1"),
        *close(EPIC, 80, "close-e1", pins=pins),
        event(A, 100, "plan"),
        *close(A, 120, "close-a2"),
    )
    planning = tree(
        states={EPIC: "done", A: "done", B: "done"},
        descendants={EPIC: (A, B), A: (), B: ()},
        events=rows,
    )
    timing = deliveries(
        planning, window(0, 60, story=A), window(100, 120, story=A),
        window(5, 75, story=B), window(0, 10, story=EPIC, kind="orchestration-window"),
        window(0, 80, story=EPIC, kind="orchestration-coverage"),
        observation("epic-start", 0, None, story=EPIC, phase="all-phase", kind="workflow-start"),
        observation("a-start", 0, None, story=A, phase="all-phase", kind="workflow-start"),
        observation("b-start", 5, None, story=B, phase="all-phase", kind="workflow-start"),
    )
    return {
        "epic_minutes": timing[EPIC].actual.milliseconds // MINUTE,
        "epic_coverage": timing[EPIC].actual.coverage,
        "epic_reasons": list(timing[EPIC].actual.reasons),
        "current_child_a_minutes": timing[A].actual.milliseconds // MINUTE,
    }


def capture(events):
    records = [dict(cursor=cursor, id=f"obs-{cursor}", kind=kind,
                    at_utc=stamp(minute).isoformat(), **({"request": "request-a"} if request else {}))
               for cursor, (kind, minute, request) in enumerate(events)]
    return dict(first_cursor=0, last_cursor=len(records) - 1, records=records)


def refusal(records):
    try:
        check_capture(capture(records))
    except ValueError as exc:
        return str(exc)
    raise AssertionError("Expected the independent assignment stream to be held")


def main():
    original = project([[A, "close-a1"], [B, "close-b1"]])
    missing = project([[A, "close-a1"]])
    wrong = project([[A, "close-a2"], [B, "close-b1"]])
    assert original["epic_minutes"] == 140 and original["current_child_a_minutes"] == 80, original
    assert missing["epic_minutes"] == 140 and "unpinned-child-close" in missing["epic_reasons"], missing
    assert wrong["epic_minutes"] == 80 and "missing-pinned-child-close" in wrong["epic_reasons"], wrong
    start, end = ("start", 0, False), ("end", 60, False)
    block, unblock = ("user-block", 20, True), ("user-unblock", 48, True)
    handoff = ("handoff", 30, False)
    predecessor = refusal([start, block, handoff, ("end", 30, False)])
    successor = refusal([("start", 30, False), handoff, unblock, end])
    assert (predecessor, successor) == ("unresolved user block", "unblock has no recorded user block")
    assert len(check_capture(capture([start, block, handoff, unblock, end]))) == 1
    print(json.dumps({
        "qualification": "synthetic against prototype source", "pinned": original,
        "missing_pin": missing, "future_pin": wrong,
        "cross_producer_pause": {"predecessor": predecessor, "successor": successor,
                                 "combined_receipt_paired": True},
    }, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()

"""Independent timing and effort examples for metrics v2."""

import json
from datetime import datetime, timedelta, timezone
from itertools import permutations
from pathlib import Path

import pytest

from aitm_core.metrics.contract import (
    VERSION,
    Assignment,
    Contribution,
    Fact,
    PlanRevision,
    Report,
    Scope,
)
from aitm_core.metrics.intervals import difference, epoch_ms, union
from aitm_core.metrics.reduce import reduce_scope

M = 60000
H = 3600000
PIN = "b" * 64
ROOT = Scope(
    project="p",
    root=1,
    story=1,
    tree="a" * 64,
    parents=((2, 1), (3, 2), (4, 1), (5, 1), (6, 1), (7, 1)),
)


def scope(n):
    return ROOT.model_copy(update={"story": n})


def event(kind, t, n=1, op="op", cycle="first", seq=1, **extra):
    key = f"e{n}_{cycle}_{kind}_{op}"
    return Fact(
        scope=scope(n),
        plan=PIN,
        cycle=cycle,
        attempt="a",
        producer="host",
        sequence=t * 100 + seq * 10 + n,
        previous=None,
        event=key,
        occurrence=key,
        source=PIN,
        payload=PIN,
        kind=kind,
        at_ms=t,
        clock="utc",
        precision="ms",
        operation=op,
        **extra,
    )


def window(end, start=0, n=1, cycle="first"):
    note = event("notification", end, n, cycle=cycle, seq=7)
    return [
        event("pickup", start, n, cycle=cycle, seq=0),
        note,
        event(
            "channel_ack" if n == 1 else "handoff_ack",
            end,
            n,
            cycle=cycle,
            seq=8,
            causes=(note.event,),
        ),
    ]


def pair(kind, start, end, n=1, op="op", **kw):
    return [
        event(kind + "_start", start, n, op, seq=2, **kw),
        event(kind + "_end", end, n, op, seq=3, **kw),
    ]


def work(key, start, end, actor="w", n=1, kind="engagement", **kw):
    return Contribution(
        scope=scope(n),
        plan=PIN,
        cycle="first",
        attempt="a",
        occurrence=key,
        source=PIN,
        kind=kind,
        actor=actor,
        start_ms=start,
        end_ms=end,
        **kw,
    )


def run(facts, rows=(), n=1, **kw):
    result = reduce_scope(scope(n), facts, rows, **kw)
    if result.cycles:
        Report(
            version=VERSION,
            scope=scope(n),
            plan=PIN,
            manifest=PIN,
            calculation="test",
            cycles=result.cycles,
            cutoff_ms=result.cutoff_ms,
            measures=result.measures,
        )
    return result


@pytest.mark.parametrize(
    "width,coord,elapsed,effort,ratio",
    [
        (1, False, 21600000, 21600000, "1"),
        (2, False, 10800000, 21600000, "2"),
        (6, False, H, 21600000, "6"),
        (6, True, H, 23400000, "6.5"),
    ],
)
def test_parallel(width, coord, elapsed, effort, ratio):
    rows = [
        work(str(i), i // width * H, (i // width + 1) * H, str(i), i + 2)
        for i in range(6)
    ]
    if coord:
        rows.append(work("c", 0, H // 2))
    r = run(window(elapsed), rows)
    assert (
        r.actual_ms,
        r.effort_ms,
        r.get("engaged_wall").verified,
        r.get("concurrency").verified,
    ) == (elapsed, effort, elapsed, ratio)
    assert r.get("overlap").verified == effort - elapsed


def test_root_retains_outer_work_and_child_requires_own_ack():
    f = window(5 * H) + window(H, n=2)
    assert run(f).actual_ms == 5 * H
    assert run(f, n=2).actual_ms == H
    assert run(f[:-1], n=2).actual_ms is None
    assert run(f[:-1]).actual_ms == 5 * H
    assert run(window(H) + window(2 * H, n=2)).actual_ms is None


def test_parking_and_approval():
    f = (
        window(100 * M)
        + pair("backlog", 0, 10 * M)
        + pair("owner_block", 5 * M, 40 * M)
        + pair("ci", 20 * M, 30 * M, 2)
    )
    r = run(f)
    assert [
        r.get(k).verified for k in ("gross", "parked", "user_only", "actual", "ci")
    ] == [100 * M, 10 * M, 20 * M, 70 * M, 10 * M]
    assert r.intervals["user_only"] == ((10 * M, 20 * M), (30 * M, 40 * M))
    assert run(f + pair("owner_block", 12 * M, 25 * M, op="b")).actual_ms == 70 * M


def test_child_exclusions_do_not_park_parent():
    assert (
        run(
            window(100 * M) + pair("ready", 0, 10 * M, 2), [work("a", 0, 100 * M)]
        ).actual_ms
        == 100 * M
    )
    assert run(window(100 * M) + pair("owner_block", 0, 30 * M, 2)).actual_ms == 100 * M


def test_clip_and_conflict():
    f = window(100, 10) + pair("ready", 0, 30) + pair("owner_block", 90, 110)
    assert run(f).actual_ms == 60
    for r in (run(f + pair("tool", 12, 20)), run(f, [work("w", 10, 40)])):
        assert r.actual_ms is None and r.get("actual").coverage == "partial"
        assert "parking_conflict" in r.get("actual").reasons
        assert r.get("gross").verified == 90


def test_reopen():
    f = window(10 * M) + window(30 * M, 20 * M, cycle="second")
    assert run(f).actual_ms is None
    r = run(f + [event("reopen", 15 * M, cycle="second")])
    assert [r.get(k).verified for k in ("gross", "closed_gap", "actual")] == [
        30 * M,
        10 * M,
        20 * M,
    ]
    assert r.intervals["closed_gap"] == ((10 * M, 20 * M),)
    assert (
        run(
            window(11) + window(30, 10, cycle="b") + [event("reopen", 9, cycle="b")]
        ).actual_ms
        is None
    )


def test_multiple_grants_diagnostics():
    f = window(100) + [
        event("approval_grant", 5, op="a"),
        event("approval_grant", 5, op="b", seq=2),
    ]
    r = run(
        f + pair("board", 1, 70) + pair("post_merge", 71, 99) + pair("review", 10, 20)
    )
    assert [r.get("approval", subject=k).verified for k in "ab"] == [95, 95]
    assert [r.get(k).verified for k in ("actual", "board", "post_merge", "review")] == [
        100,
        69,
        28,
        10,
    ]


def test_nested_duplicate_permutation():
    rows = [work("a", 1, 5, n=2), work("b", 3, 7, n=3), work("c", 4, 9, "v")]
    for order in permutations(rows):
        r = run(reversed(window(10)), [*order, rows[0]])
        assert [r.get(k).verified for k in ("effort", "engaged_wall", "overlap")] == [
            11,
            8,
            3,
        ]
        assert r.get("effort", view="descendant").verified == 6
        assert r.get("effort", view="direct").verified == 5
    assert run(window(10), rows + [work("a", 1, 5, "other")]).effort_ms is None


def test_shared_batch_keeps_parent_only():
    f = window(4330000)
    rows = [work("review", 0, H, consumers=(2, 3, 4, 5, 6, 7))]
    r = run(f, rows)
    assert r.effort_ms == r.get("effort", view="shared").verified == H
    assert r.actual_ms == 4330000
    for n in range(2, 8):
        child = run(f, rows, n)
        assert child.effort_ms is child.actual_ms is None


def test_occupancy():
    rows = [
        work("a", 0, 10, kind="occupancy"),
        work("b", 1, 8, kind="idle"),
        work("c", 3, 7),
    ]
    r = run(window(10), rows)
    assert [
        r.get(k).verified for k in ("occupancy", "idle", "effort", "unclassified")
    ] == [10, 3, 4, 3]
    assert r.intervals["unclassified:w"] == ((0, 1), (8, 10))


def test_gaps_and_zero():
    assert run([]).get("actual").coverage == "unknown"
    assert run(window(10)[:-1]).actual_ms is None
    assert run(window(10)).effort_ms is None
    zero = run(window(0), [work("a", 0, 0)])
    assert (
        zero.effort_ms == zero.actual_ms == 0
        and zero.get("concurrency").verified is None
    )
    r = run(window(10), [work("a", 1, 4), work("b", 3, 8, None)])
    assert r.effort_ms is None and r.get("effort").observed == 3
    assert r.get("concurrency").verified is None
    assert (
        run(window(10), [work("a", 1, 4)], effort_gaps=("missing_actor",)).actual_ms
        == 10
    )
    assert run(window(10), timing_gaps=("missing",)).actual_ms is None


def test_ties_and_clock():
    f = (
        window(10)
        + pair("engagement", 0, 5, actor="a")
        + pair("engagement", 5, 10, op="b", actor="b")
    )
    f[-2] = f[-2].model_copy(update=dict(producer="worker", causes=(f[-3].event,)))
    f[-1] = f[-1].model_copy(update=dict(producer="worker"))
    assert run(f).get("overlap").verified == 0
    for changes in (dict(clock="local"), dict(precision="s")):
        bad = f[:-2] + [f[-2].model_copy(update=changes), f[-1]]
        for fs in (bad, reversed(bad)):
            r = run(fs)
            assert r.get("effort").coverage == "partial" and r.effort_ms is None


def test_missing_pair_and_bad_endpoints():
    f = window(10)
    for bad, reason in (
        (pair("ci", 1, 2)[:1], "incomplete_pair"),
        (pair("owner_block", 5, 4), "incomplete_pair"),
        (pair("validation", 2, 11, 2), "outside_cycle"),
        ([event("pickup", 2, op="dup")], "ambiguous_boundary"),
    ):
        assert reason in run(f + bad).get("actual").reasons
    for changes, reason in (
        (dict(causes=()), "invalid_ack"),
        (dict(causes=("missing",)), "invalid_cause"),
        (dict(clock="other"), "clock_uncertain"),
        (dict(kind="handoff_ack"), "missing_boundary"),
        (dict(plan="c" * 64), "plan_mismatch"),
    ):
        assert (
            reason
            in run(f[:-1] + [f[-1].model_copy(update=changes)]).get("actual").reasons
        )
    assert run(f + f).actual_ms == 10
    assert run(f + [f[0].model_copy(update=dict(payload="d" * 64))]).actual_ms is None
    assert run(f, [work("a", 1, 11, n=2)]).actual_ms is None


def test_interval_math():
    assert union([(1, 4), (0, 7), (7, 9), (4, 5), (10, 10)]) == ((0, 9),)
    assert difference([(0, 10), (12, 20)], [(2, 4), (6, 13), (15, 30)]) == (
        (0, 2),
        (4, 6),
        (13, 15),
    )
    assert (
        epoch_ms(
            datetime(1970, 1, 1, 1, 0, 0, 1999, tzinfo=timezone(timedelta(hours=1)))
        )
        == 1
    )
    for call in (lambda: epoch_ms(datetime(1970, 1, 1)), lambda: union([(1, 0)])):
        with pytest.raises(ValueError):
            call()


def test_issued_plan_binds_roster_clock_and_tree():
    assignments = tuple(
        Assignment(assignment=a, actor=a, story=1, role="dev", attempt="a")
        for a in ("w", "v")
    )
    plan = PlanRevision(
        scope=ROOT,
        cycle="first",
        revision=PIN,
        effective_ms=0,
        acknowledgment=PIN,
        clock="utc",
        producers=("host",),
        routes=("r",),
        assignments=assignments,
        integration_owner="w",
    )
    f = [e.model_copy(update=dict(route="r")) for e in window(10)]
    rows = [work("a", 1, 5, assignment="w")]
    r = run(f, rows, plans=[plan])
    assert r.effort_ms is None and r.get("effort").observed == 4
    rows.append(work("b", 2, 6, "v", assignment="v"))
    assert run(f, rows, plans=[plan]).effort_ms == 8
    for change, reason in (
        (dict(clock="other"), "authority_mismatch"),
        (dict(effective_ms=5), "inactive_plan"),
        (dict(producers=("unknown",)), "authority_mismatch"),
        (dict(routes=("other",)), "authority_mismatch"),
    ):
        assert (
            reason
            in run(f, rows, plans=[plan.model_copy(update=change)])
            .get("actual")
            .reasons
        )
    assert (
        "assignment_mismatch"
        in run(f, [work("a", 0, 10, "v", assignment="w")], plans=[plan])
        .get("effort")
        .reasons
    )
    assert (
        run(
            f,
            [
                rows[0].model_copy(
                    update=dict(scope=scope(1).model_copy(update=dict(tree="c" * 64)))
                )
            ],
        ).actual_ms
        is None
    )
    for parents in (((2, 1), (2, 1)), ((2, 3), (3, 2))):
        with pytest.raises(ValueError):
            reduce_scope(ROOT.model_copy(update=dict(parents=parents)), f, rows)


def test_bad_causality_and_sequence():
    f = window(10)
    assert (
        "producer_order"
        in run(f + [event("issue_close", 0, seq=0)]).get("actual").reasons
    )
    a, b = event("merge", 3), event("issue_close", 3)
    cyclic = [
        a.model_copy(update=dict(causes=(b.event,))),
        b.model_copy(update=dict(causes=(a.event,), producer="peer")),
    ]
    assert "causal_cycle" in run(f + cyclic).get("actual").reasons
    assert run(f + [event("reopen", 1)]).actual_ms is None
    assert run(f + pair("ready", 12, 13)).actual_ms == 10
    assert (
        run(
            f
            + [x.model_copy(update=dict(cycle="unknown")) for x in pair("ready", 1, 2)]
        ).actual_ms
        is None
    )
    assert (
        run(f + pair("engagement", 1, 2, actor="a")[:1], [work("a", 2, 4)]).effort_ms
        is None
    )
    assert (
        run(f, [work("a", 1, 5), work("o", 2, 4, kind="occupancy")]).effort_ms is None
    )


def test_grants_and_board_are_independent_of_delivery():
    f = window(10) + [event("approval_grant", 12)] + pair("board", 1, 4)[:1]
    r = run(f)
    assert r.actual_ms == 10
    assert r.get("approval", subject="op").verified is None
    assert r.get("board").verified is None
    a, b = event("approval_grant", 1), event("approval_grant", 2)
    b = b.model_copy(update=dict(event="second", occurrence="second"))
    assert run(window(10) + [a, b]).get("approval", subject="op").verified is None
    f = window(10) + [
        event("approval_grant", 1, op="a"),
        event("approval_grant", 2, op="b"),
    ]
    assert run(f) == run(reversed(f))


def test_ambiguous_actor_pair_quarantines_both_candidates():
    start, end = pair("engagement", 1, 9, actor="w")
    other = start.model_copy(
        update=dict(at_ms=2, sequence=220, event="other", occurrence="other")
    )
    f = window(10) + [start, end, other]
    assert run(f) == run(reversed(f))
    assert run(f).get("effort").observed is None


def test_missing_end_preserves_closed_history():
    f = (
        window(10)
        + [event("reopen", 12, cycle="new")]
        + window(30, 20, cycle="new")[:-1]
    )
    r = run(f)
    assert [(c.pickup_ms, c.ack_ms) for c in r.cycles] == [(0, 10), (20, None)]
    assert r.actual_ms is None


def test_prospective_membership():
    old = Scope(project="p", root=1, story=1, tree="c" * 64)
    owner = Assignment(assignment="w", actor="w", story=1, role="dev", attempt="a")
    plan = PlanRevision(
        scope=old,
        cycle="first",
        revision=PIN,
        effective_ms=0,
        acknowledgment=PIN,
        clock="utc",
        producers=("host",),
        routes=("r",),
        assignments=(owner,),
        integration_owner="w",
    )
    new = plan.model_copy(
        update=dict(scope=ROOT, revision="d" * 64, predecessor=PIN, effective_ms=5)
    )
    start, *rest = [e.model_copy(update=dict(route="r")) for e in window(10)]
    f = [start.model_copy(update=dict(scope=old))] + [
        e.model_copy(update=dict(plan=new.revision)) for e in rest
    ]
    row = work("a", 0, 5, assignment="w").model_copy(update=dict(scope=old))
    assert run(f, [row], plans=[new, plan]).actual_ms == 10
    assert (
        run(f, [row.model_copy(update=dict(end_ms=6))], plans=[new, plan]).actual_ms
        is None
    )
    assert (
        run(
            f, [row], plans=[plan, new.model_copy(update=dict(predecessor=None))]
        ).actual_ms
        is None
    )


def test_legacy_shared_board_windows_cannot_supply_child_effort():
    # Captured from tools.story_dashboard.delivery.project_delivery in a
    # separate checkout process. Reproduce using VerifiedCycle(CloseKey("p",
    # n, f"close-{n}"), f"cycle-{n}", pickup=0, done=4330000) for n=2..7,
    # then n=1 with children=tuple(x.key for x in children), and serialize
    # project_delivery({x.key:(x,) for x in [*children,parent]}, {1:parent.key})[1].wire().
    legacy = json.loads(
        (Path(__file__).parents[1] / "fixtures" / "legacy-shared-v1.json").read_text()
    )
    assert (
        legacy["version"],
        legacy["coverage"],
        legacy["actual_ms"],
        legacy["calendar_ms"],
    ) == ("aitm.delivery-time/v1", "complete", 25980000, 4330000)
    f = window(4330000)
    for n in range(2, 8):
        f += pair("board", 0, 4330000, n)
    r = run(f)
    assert r.actual_ms == legacy["calendar_ms"] != legacy["actual_ms"]
    assert r.effort_ms is None
    assert all(run(f, n=n).actual_ms is None for n in range(2, 8))


def test_tail_ci_and_ratio_precision():
    r = run(window(2 * H) + pair("ci", H, 2 * H), [work("a", 0, H)])
    assert r.actual_ms == 2 * H and r.effort_ms == r.get("engaged_wall").verified == H
    assert r.get("concurrency").verified == "0.5"
    assert (
        run(window(3), [work("w", 0, 1)]).get("concurrency").verified
        == "0.333333333333333333"
    )


def test_route_and_attempt_must_match_and_absence_retains_cycle():
    start, note, end = window(10)
    for change in (dict(route="wrong"), dict(attempt="other")):
        assert run([start, note, end.model_copy(update=change)]).actual_ms is None
    r = run([start, note])
    assert r.cycles[0].ack_ms is None
    r = run([note, end])
    assert r.cycles[0].pickup_ms is None and r.actual_ms is None


def test_exclusive_conflict_only_invalidates_attribution():
    roster = tuple(
        Assignment(assignment=str(i), actor="w", story=i, role="dev", attempt="a")
        for i in (1, 2)
    )
    plan = PlanRevision(
        scope=ROOT,
        cycle="first",
        revision=PIN,
        effective_ms=0,
        acknowledgment=PIN,
        clock="utc",
        producers=("host",),
        routes=("r",),
        assignments=roster,
        integration_owner="1",
    )
    f = [e.model_copy(update=dict(route="r")) for e in window(20) + window(10, n=2)]
    rows = [work("a", 5, 15, assignment="1"), work("b", 0, 10, n=2, assignment="2")]
    r = run(f, rows, plans=[plan])
    assert r.effort_ms == 15 and r.actual_ms == 20
    assert r.get("effort", view="direct").verified is None
    child = run(f, rows, n=2, plans=[plan])
    assert child.actual_ms == 10 and child.effort_ms is None
    assert "exclusive_conflict" in child.get("effort").reasons
    rows[0] = rows[0].model_copy(update=dict(start_ms=10))
    assert run(f, rows, n=2, plans=[plan]).effort_ms == 10


def test_receipt_conflicts_checked_before_child_selection():
    f = window(20) + window(10, n=2)
    rows = [work("a", 5, 15), work("a", 0, 10, n=2)]
    assert run(f, rows, n=2).effort_ms is None
    assert (
        run(
            f,
            [
                work("a", 1, 4, assignment="same"),
                work("b", 2, 6, "other", assignment="same"),
            ],
        ).effort_ms
        is None
    )


def test_per_actor_engagement_and_occupancy_with_explicit_idle():
    rows = [
        work("a", 0, 10, kind="occupancy"),
        work("b", 0, 10, kind="idle"),
        work("c", 0, 10, "v", kind="occupancy"),
        work("d", 0, 10, "v"),
    ]
    r = run(window(10), rows)
    assert r.get("effort", subject="v").verified == 10
    assert r.get("effort", subject="w").verified is None
    assert r.get("occupancy").verified == 20 and r.get("idle").verified == 10


def test_unobserved_actor_cannot_prove_owner_only_wait():
    f = window(100) + pair("owner_block", 10, 50)
    r = run(f, [work("w", 0, 10)], effort_gaps=("missing_actor",))
    assert r.get("gross").verified == 100 and r.effort_ms is None
    assert r.get("user_only").verified is None and r.actual_ms is None


def test_missing_diagnostic_preserves_valid_delivery():
    f = window(30) + pair("board", 1, 2)[:1] + pair("board", 15, 18, op="b")
    assert run(f).get("board").verified is None
    assert run(f).actual_ms == 30


def test_guard_attempt_and_revision_integrity():
    assignment = Assignment(assignment="w", actor="w", story=1, role="dev", attempt="a")
    plan = PlanRevision(
        scope=ROOT,
        cycle="first",
        revision=PIN,
        effective_ms=0,
        acknowledgment=PIN,
        clock="utc",
        producers=("host",),
        routes=("r",),
        assignments=(assignment,),
        integration_owner="w",
    )
    f = [e.model_copy(update=dict(route="r")) for e in window(10)]
    wrong_tree = ROOT.model_copy(update=dict(tree="e" * 64))
    assert (
        run(f, plans=[plan.model_copy(update=dict(scope=wrong_tree))]).actual_ms is None
    )
    assert (
        run(
            [f[0].model_copy(update=dict(scope=wrong_tree)), *f[1:]], plans=[plan]
        ).actual_ms
        is None
    )
    events = pair("engagement", 1, 5, actor="w", assignment="w") + pair(
        "engagement", 3, 6, op="b", actor="w", assignment="w"
    )
    r = run(
        f + events,
        [
            work("o", 0, 10, kind="occupancy", assignment="w"),
            work("zero", 3, 3, assignment="w"),
        ],
        plans=[plan],
    )
    assert r.effort_ms == 5
    assert (
        run(f, plans=[plan.model_copy(update=dict(predecessor="e" * 64))]).actual_ms
        is None
    )


def test_host_observations_without_assignment_under_enrolled_plan():
    owner = Assignment(assignment="a", actor="w", story=1, role="dev", attempt="a")
    plan = PlanRevision(
        scope=ROOT,
        cycle="first",
        revision=PIN,
        effective_ms=0,
        acknowledgment=PIN,
        clock="utc",
        producers=("host",),
        routes=("r",),
        assignments=(owner,),
        integration_owner="a",
    )
    f = (
        window(20)
        + window(10, 5, n=2)
        + pair("owner_block", 11, 14)
        + [event("approval_grant", 14)]
    )
    rows = [work("before", 0, 4, assignment="a"), work("after", 16, 20, assignment="a")]
    r = run(f, rows, plans=[plan])
    assert (r.actual_ms, r.effort_ms, r.get("approval", subject="op").verified) == (
        17,
        8,
        6,
    )
    assert r.intervals["engagement:w"] == ((0, 4), (16, 20))
    assert run(f, rows, n=2, plans=[plan]).actual_ms == 5
    for bad in (
        event("assignment", 3),
        event("release", 3),
        event("engagement_start", 2),
        event("approval_request", 4, actor="w"),
    ):
        assert (
            "assignment_mismatch"
            in run(f + [bad], rows, plans=[plan]).get("actual").reasons
        )
    with pytest.raises(KeyError):
        r.get("ci")


def test_child_allocation_gap_keeps_own_effort_observed_only():
    f = window(20) + window(10, n=2)
    rows = [work("shared", 0, 5, consumers=(2, 3)), work("own", 5, 10, "v", n=2)]
    parent = run(f, rows)
    assert parent.effort_ms == 10
    assert parent.get("effort", view="shared").verified == 5
    child = run(f, rows, n=2, effort_gaps=("unallocated_shared",))
    assert child.actual_ms == 10 and child.effort_ms is None
    assert child.get("effort").observed == 5 and child.get("effort").reasons == (
        "unallocated_shared",
    )


def test_clock_uncertainty_is_scoped_to_affected_measures():
    f = window(20) + pair("ci", 3, 8, n=2) + pair("owner_block", 2, 12)
    f[3] = f[3].model_copy(update=dict(precision="s"))
    r = run(f, [work("w", 13, 17)])
    assert r.get("gross").verified == 20 and r.effort_ms == 4
    assert "clock_uncertain" in r.get("actual").reasons
    assert r.get("actual").observed == 4
    assert r.get("user_only").observed is None
    bad_board = pair("board", 0, 8)
    bad_board[0] = bad_board[0].model_copy(update=dict(clock="other"))
    r = run(window(10) + bad_board)
    assert r.actual_ms == 10 and "clock_uncertain" in r.get("board").reasons


def test_partial_exclusions_retain_only_evidenced_subtotals():
    f = (
        window(20)
        + pair("ready", 0, 4)
        + pair("owner_block", 5, 10)
        + pair("tool", 12, 15)
        + pair("backlog", 16, 17)[:1]
    )
    r = run(f)
    assert r.actual_ms is None and r.get("actual").observed == 3
    assert r.get("parked").observed == 4
    assert r.get("user_only").observed is None


def test_open_second_request_does_not_erase_observed_first_wait():
    r = run(
        window(20)
        + pair("owner_block", 1, 4)
        + pair("owner_block", 7, 9, op="second")[:1]
    )
    assert r.actual_ms is None and r.get("user_only").observed == 3


def test_superseded_before_pickup_is_not_expected_in_this_window():
    owner = Assignment(assignment="a", actor="w", story=1, role="dev", attempt="a")
    old = owner.model_copy(update=dict(assignment="old", actor="former"))
    first = PlanRevision(
        scope=ROOT,
        cycle="first",
        revision=PIN,
        effective_ms=0,
        acknowledgment=PIN,
        clock="utc",
        producers=("host",),
        routes=("r",),
        assignments=(owner, old),
        integration_owner="a",
    )
    new = first.model_copy(
        update=dict(
            revision="d" * 64, predecessor=PIN, effective_ms=5, assignments=(owner,)
        )
    )
    f = [e.model_copy(update=dict(plan=new.revision)) for e in window(20, 5)]
    row = work("w", 6, 10, assignment="a").model_copy(update=dict(plan=new.revision))
    assert run(f, [row], plans=[first, new]).effort_ms == 4
    f[0] = event("pickup", 1)
    assert run(f, [row], plans=[first, new]).get("effort").reasons == (
        "missing_assignment",
    )


def test_uncertain_approval_and_child_pickup_leave_root_calendar_intact():
    grant = event("approval_grant", 2).model_copy(update=dict(precision="s"))
    pickup = event("pickup", 1, n=2).model_copy(update=dict(clock="peer"))
    r = run(window(10) + [grant, pickup])
    assert r.get("approval", subject="op").reasons == ("clock_uncertain",)
    assert r.get("gross").verified == 10
    assert r.get("actual").reasons == ("clock_uncertain",)

import json
from decimal import Decimal as D

import pytest

from aitm_core.metrics import qualification as q
from aitm_core.metrics.codec import TrustedPin, encode
from aitm_core.metrics.contract import VERSION, Report, Scope
from aitm_core.metrics.qualification import Cycle, Span, Usage, worksheet

H = 3600000
M = 60000


def cycle(end, start=0, key="cycle"):
    return Cycle(cycle=key, pickup_ms=start, ack_ms=end)


def span(kind, a, b, actor=None, key=None, story=1):
    return Span(
        id=key or f"{kind}-{actor}-{a}",
        kind=kind,
        start=a,
        end=b,
        actor=actor,
        story=story,
    )


def worker(a, b, name="worker"):
    return (span("assignment", a, b, name), span("engagement", a, b, name))


def sheet(end, rows=(), usage=(), **kw):
    return worksheet((cycle(end),), rows, usage, story=1, **kw)


@pytest.mark.parametrize(
    "width,coord,expected",
    [
        (1, False, (6, 6, 6, 1)),
        (2, False, (3, 6, 3, 2)),
        (6, False, (1, 6, 1, 6)),
        (6, True, (1, 6.5, 1, 6.5)),
    ],
)
def test_six_distinct_actors(width, coord, expected):
    rows = []
    for i in range(6):
        start = i // width * H
        rows.extend(worker(start, start + H, f"a{i}"))
    if coord:
        rows.extend(worker(0, H // 2))
    w = sheet(6 // width * H, tuple(rows))
    assert (
        w["actual"] / H,
        w["effort"] / H,
        w["engaged_wall"] / H,
        w["concurrency"],
    ) == expected
    assert w["overlap"] == w["effort"] - w["engaged_wall"]
    assert w["effort:a5"] == H


def test_partition():
    w = sheet(
        100 * M,
        (
            span("parked", 0, 10 * M),
            span("owner", 5 * M, 40 * M),
            span("ci", 20 * M, 30 * M),
        ),
    )
    assert [w[k] / M for k in ("parked", "user_only", "actual")] == [10, 20, 70]
    w = worksheet((cycle(10 * M), cycle(30 * M, 20 * M, "next")), (), (), story=1)
    assert [w[k] / M for k in ("gross", "closed_gap", "actual")] == [30, 10, 20]
    for kind in ("parked", "owner"):
        rows = worker(0, 100 * M) if kind == "parked" else ()
        assert (
            sheet(
                100 * M,
                (*rows, span(kind, 0, (10 if kind == "parked" else 30) * M, story=2)),
            )["actual"]
            == 100 * M
        )


def test_handoff_trailing_job_and_shared_root():
    rows = (*worker(0, H), span("ci", H, 2 * H))
    w = sheet(2 * H, rows)
    assert (w["actual"], w["effort"], w["engaged_wall"], w["concurrency"]) == (
        2 * H,
        H,
        H,
        D(".5"),
    )
    assert worksheet((cycle(H),), (), (), story=2)["actual"] == H
    assert sheet(5 * H, worker(0, H))["actual"] == 5 * H
    batch = sheet(H, worker(0, H), shared_children=(2, 3, 4, 5, 6, 7))
    assert batch["actual"] == batch["effort"] == H
    assert [batch[f"child:{i}"] for i in range(2, 8)] == [None] * 6


def test_engagement_over_idle():
    rows = (
        span("assignment", 0, 20, "x"),
        span("idle", 2, 14, "x"),
        span("engagement", 5, 11, "x"),
        span("engagement", 8, 15, "x"),
    )
    w = sheet(20, rows + rows)
    assert (w["occupancy"], w["idle"], w["unclassified"], w["effort"]) == (20, 3, 7, 10)


@pytest.mark.parametrize(
    "end,rows,reason",
    [
        (None, (), "missing_boundary"),
        (10, (span("assignment", 1, None, "x"),), "missing_release"),
        (10, (span("owner", 1, None),), "missing_boundary"),
        (10, (span("ci", 3, 2),), "reversed"),
        (10, (span("parked", 1, 5), span("tool", 2, 4)), "parking_conflict"),
        (10, (span("ci", 1, 3), span("ci", 1, 4)), "receipt_conflict"),
        (10, (span("review", 2, 11),), "outside_cycle"),
        (10, (span("engagement", 1, 3, "x"),), "outside_assignment"),
    ],
)
def test_incomplete(end, rows, reason):
    with pytest.raises(ValueError, match=reason):
        sheet(end, rows)


def test_receipts():
    u = Usage(
        id="a",
        input_tokens=100,
        cached=40,
        cache_write=10,
        output=20,
        reasoning=7,
        rates=("1", "2", "3", "4"),
        reported="0.01",
    )
    w = sheet(H, (), (u, u))
    assert [
        w[k] for k in ("cached", "new", "output", "total", "cache_write", "reasoning")
    ] == [40, 60, 20, 120, 10, 7]
    assert (
        w["estimated"] == D("0.000250")
        and w["reported"] == D(".01")
        and w["billed"] is None
    )
    plain = Usage(id="b", new=10, billed="0.000020")
    w = sheet(H, (), (plain,))
    assert w["actual"] == H and w["estimated"] is None and w["billed"] == D(".000020")
    assert sheet(
        H,
        (),
        (
            Usage(
                id="c",
                input_tokens=10,
                cached=0,
                cache_write=0,
                output=0,
                rates=("1", "2", "3", "4"),
            ),
        ),
    )["estimated"] == D(".000020")
    with pytest.raises(ValueError, match="receipt_conflict"):
        sheet(H, (), (plain, Usage(id="b", new=11)))
    for bad in (
        dict(input_tokens=1, cached=2),
        dict(output=1, reasoning=2),
        dict(new=0, cache_write=1),
        dict(input_tokens=2, cached=0, new=3),
    ):
        with pytest.raises(ValueError, match="quantity"):
            sheet(H, (), (Usage(id="bad", **bad),))


def controlled(ms=540):
    scope = Scope(project="sample", root=1, story=1, tree="a" * 64)
    rows = []
    # Hand-computed: assigned for the whole cycle, active throughout.
    for unit, pairs in (
        (
            "ms",
            dict(
                actual=ms,
                gross=ms,
                closed_gap=0,
                user_only=0,
                parked=0,
                engaged_wall=ms,
            ),
        ),
        ("agent_ms", dict(effort=ms, idle=0, unclassified=0, occupancy=ms, overlap=0)),
        ("ratio", dict(concurrency="1")),
        (
            "tokens",
            dict(
                cached=None,
                new="10",
                cache_write=None,
                reasoning=None,
                total=None,
                output=None,
            ),
        ),
        ("money", dict(estimated=None, reported=None, billed=None)),
    ):
        for name, value in pairs.items():
            row = dict(
                unit=unit,
                basis=name,
                verified=value,
                cutoff_ms=ms,
                coverage="complete" if value is not None else "unknown",
            )
            if value is None:
                row.update(reasons=["missing_" + name])
            if unit == "money":
                row.update(currency="USD")
            rows.append(row)
            if name == "effort":
                rows.append(dict(row, subject="worker"))
    report = Report.model_validate_json(
        json.dumps(
            dict(
                version=VERSION,
                scope=scope.model_dump(),
                plan="b" * 64,
                manifest="c" * 64,
                calculation="metrics_v2",
                cutoff_ms=ms,
                cycles=[cycle(ms).model_dump()],
                measures=rows,
            )
        )
    )
    raw = encode(report)
    digest = json.loads(raw)["digest"]
    pin = TrustedPin(
        project="sample",
        root=1,
        story=1,
        tree=scope.tree,
        version=VERSION,
        digest=digest,
    )
    evidence = q.Evidence(
        cycles=(cycle(ms),), spans=worker(0, ms), usage=(Usage(id="call", new=10),)
    )
    obs = q.Observations(
        run="parallel",
        origin="controlled",
        observer="test",
        precision_ms=1,
        ordered=True,
        pin=pin,
        manifest=report.manifest,
        cutoff_ms=ms,
        usage_cutoff=ms,
        actors=("worker",),
        stories=(1,),
        currency="USD",
        receipt_digest=evidence.digest(),
        evidence=evidence,
    )
    display = D("0.0002") if ms == 540 else D("0")
    board = {
        "Metrics state": "current",
        "Report revision": digest,
        "Actual": display,
        "Agent Effort": display,
        "Cost basis": "verified billed USD",
        "Cost coverage": "unknown",
        "Actual coverage": "complete",
        "Actual basis": "delivery hours",
        "Agent Effort coverage": "complete",
        "Agent Effort basis": "agent-hours",
    }
    viewer = dict(
        digest=digest,
        manifest=report.manifest,
        cutoff_ms=ms,
        pricing=None,
        predecessor=None,
        measures=[],
        intervals={
            k: [[0, ms]]
            for k in (
                "cycles",
                "actual",
                "gross",
                "engaged_wall",
                "engagement:Actor 1",
                "occupancy:Actor 1",
            )
        },
    )
    for m in report.measures:
        row = m.model_dump(mode="json", exclude={"subject"})
        if m.subject:
            row["subject"] = "Actor 1"
        viewer["measures"].append(row)
    return obs, raw, board, viewer


@pytest.mark.parametrize("ms", [180, 540])
def test_end_to_end(ms):
    args = controlled(ms)
    result = q.compare(*args)
    assert result.verdict == "PASS" and not result.reasons
    assert result == q.compare(*args)
    assert result.pins["report"] == args[0].pin.digest
    assert "billed" in result.unsupported and not any(result.deltas.values())
    assert result.live == "HOLD"


def test_fail_closed():
    obs, raw, b, v = controlled()

    def held(expected, other=obs, report=raw, board=b, viewer=v):
        outcome = q.compare(other, report, board, viewer)
        assert outcome.verdict == "HOLD" and expected in outcome.reasons
        return outcome

    for key, value in (
        ("ordered", False),
        ("precision_ms", 1000),
        ("observer", None),
        ("actors", ()),
        ("stories", (2,)),
        ("origin", "historical"),
        ("origin", "live"),
        ("cutoff_ms", 550),
        ("usage_cutoff", 500),
        ("currency", "EUR"),
        ("manifest", "a" * 64),
    ):
        assert (
            q.compare(obs.model_copy(update={key: value}), raw, b, v).verdict == "HOLD"
        )
    held("invalid_report", report=raw + b" ")
    held("stale_board", board={**b, "Metrics state": "pending"})
    held("stale_viewer", viewer=dict(v, digest="b" * 64))
    held("board:Cost", board=dict(b, Cost=D(0)))
    held("board:Actual", board=dict(b, Actual=D(".0001")))
    held("viewer_intervals", viewer=dict(v, intervals={}))
    held("viewer_measure", viewer=dict(v, measures=v["measures"][1:]))
    v["measures"][0]["verified"] -= 1
    held("viewer_measure")
    v["measures"][0]["verified"] += 1
    ev = obs.evidence

    def change(**kw):
        e = ev.model_copy(update=kw)
        return obs.model_copy(update=dict(evidence=e, receipt_digest=e.digest()))

    shortened = change(
        spans=(
            span("assignment", 0, 539, "worker"),
            span("engagement", 0, 539, "worker"),
        )
    )
    assert held("report:effort", shortened).deltas["report:effort"] == 1
    held("missing_release", change(spans=(span("assignment", 0, None, "worker"),)))
    held("missing_boundary", change(cycles=(cycle(None),)))
    held(
        "receipt_mismatch",
        obs.model_copy(update=dict(evidence=ev.model_copy(update=dict(usage=())))),
    )
    held("report:new", change(usage=(Usage(id="call", new=9),)))
    held("cycle_mismatch", change(cycles=(cycle(541),)))
    held("report:billed", change(usage=(Usage(id="call", new=10, billed="1"),)))
    assert q.compare(
        change(spans=ev.spans * 2, usage=ev.usage * 2), raw, b, v
    ) == q.compare(obs, raw, b, v)


def test_bad_roster_and_ambiguous_cycles():
    with pytest.raises(ValueError, match="missing_actor"):
        sheet(H, (span("idle", 0, 2),))
    with pytest.raises(ValueError, match="ambiguous_cycles"):
        worksheet((cycle(H), cycle(H)), (), (), story=1)


def test_no_silent_gaps_or_false_precision():
    with pytest.raises(ValueError, match="outside_assignment"):
        sheet(
            H, (span("assignment", 0, H, "x"), span("engagement", 0, H, "x", story=2))
        )
    with pytest.raises(ValueError, match="outside_assignment"):
        sheet(H, (span("engagement", 0, 0, "x"),))
    assert (
        sheet(
            100,
            (
                span("owner", 0, 100),
                span("validation", 0, 20, story=2),
                span("review", 15, 30),
                span("tool", 35, 55),
            ),
        )["actual"]
        == 50
    )
    assert sheet(10, (), (Usage(id="t", input_tokens=10, output=2),))["total"] == 12
    assert (
        sheet(10, (), (Usage(id="t", input_tokens=10, cached=1, output=2),))[
            "estimated"
        ]
        is None
    )


def test_display_and_pins():
    obs, raw, b, v = controlled()

    def reasons(other=obs, board=b, viewer=v):
        return q.compare(other, raw, board, viewer).reasons

    assert "usage_cutoff" in reasons(obs.model_copy(update=dict(usage_cutoff=541)))
    assert "board_type" in reasons(board=dict(b, Actual=True))
    assert "board_metadata" in reasons(board={**b, "Cost coverage": "complete"})
    assert "malformed_display" in reasons(viewer=dict(v, intervals=None))
    assert "unsupported_claim" in reasons(
        obs.model_copy(
            update=dict(evidence=obs.evidence.model_copy(update=dict(usage=())))
        )
    )
    v["measures"][-1]["reasons"] = ["different"]
    assert "viewer_measure" in reasons()


def test_missing_amount_and_unallocated_child():
    obs, raw, b, v = controlled()
    data = json.loads(raw)["report"]
    data["scope"]["parents"] = [[2, 1]]
    data["measures"].pop()
    data["measures"].extend(
        [
            dict(
                basis="effort",
                view="descendant",
                unit="agent_ms",
                coverage="complete",
                verified=1,
                cutoff_ms=540,
            ),
            dict(
                basis="effort",
                subject="other",
                unit="agent_ms",
                coverage="complete",
                verified=1,
                cutoff_ms=540,
            ),
            dict(
                basis="review",
                unit="ms",
                coverage="complete",
                verified=1,
                cutoff_ms=540,
            ),
        ]
    )
    raw = encode(Report.model_validate_json(json.dumps(data)))
    pin = obs.pin.model_copy(update=dict(digest=json.loads(raw)["digest"]))
    result = q.compare(
        obs.model_copy(update=dict(pin=pin, stories=(1, 2), shared_children=(2,))),
        raw,
        b,
        v,
    )
    assert {
        "unsupported_attribution",
        "unexpected_actor",
        "missing:billed",
        "report:review",
    } <= set(result.reasons)


def test_root_deductions_are_clipped_across_reopen():
    w = worksheet(
        (cycle(20, 10), cycle(40, 30, "again")),
        (span("owner", 0, 50), span("parked", 17, 32)),
        (),
        story=1,
    )
    assert (w["gross"], w["closed_gap"], w["parked"], w["user_only"], w["actual"]) == (
        30,
        10,
        5,
        15,
        0,
    )
    with pytest.raises(ValueError, match="missing_boundary"):
        worksheet((cycle(None),), (), (), story=2)
    obs, raw, b, v = controlled()
    ev = obs.evidence.model_copy(
        update=dict(spans=(span("assignment", 0, 540, "worker"),))
    )
    assert (
        "missing_engagement"
        in q.compare(
            obs.model_copy(update=dict(evidence=ev, receipt_digest=ev.digest())),
            raw,
            b,
            v,
        ).reasons
    )


class FakeRegistry:
    """In-memory authenticated boundary double, never a real host."""

    def __init__(self):
        self.entries = {}

    def verified(self, run):
        return self.entries.get(run)


def synthetic_run(scenario, registry):
    # Independent hand calculation. [100,640) is a 540 ms engaged window.
    obs, raw, board, viewer = controlled()
    report = json.loads(raw)["report"]
    parallel = scenario == "isolated_parallel"
    shared = scenario == "shared_batch"
    actors = ("worker", "peer") if parallel else ("worker",)
    children = (2, 3) if shared else ()
    if shared:
        report["scope"]["parents"] = [[2, 1], [3, 1]]
    report.update(
        cycles=[cycle(640, 100).model_dump()],
        cutoff_ms=640,
        manifest=("d" if parallel else "e" if shared else "f") * 64,
    )
    spans = tuple(r for actor in actors for r in worker(100, 640, actor))
    controls = ()
    if parallel:
        controls = (
            "concurrent_approval",
            "ci_delay",
            "independent_review",
            "interruption",
            "post_merge_retry",
        )
        spans += tuple(span(k, 150, 180) for k in ("owner", "review", "ci"))
        for key in ("ci", "review"):
            report["measures"].append(
                dict(unit="ms", basis=key, coverage="complete", verified=30)
            )
        for row in report["measures"]:
            if row["basis"] in ("occupancy", "effort") and "subject" not in row:
                row.update(verified=1080)
            if row["basis"] == "overlap":
                row.update(verified=540)
            if row["basis"] == "concurrency":
                row.update(verified="2")
        report["measures"].append(
            dict(
                unit="agent_ms",
                basis="effort",
                subject="peer",
                coverage="complete",
                verified=540,
            )
        )
        board["Agent Effort"] = D(".0003")
    for row in report["measures"]:
        row.update(cutoff_ms=640)
    model = Report.model_validate_json(json.dumps(report))
    raw = encode(model)
    digest = json.loads(raw)["digest"]
    board["Report revision"] = digest
    viewer.update(digest=digest, manifest=model.manifest, cutoff_ms=640, measures=[])
    for m in model.measures:
        row = m.model_dump(mode="json", exclude={"subject"})
        if m.subject:
            row["subject"] = f"Actor {actors.index(m.subject) + 1}"
        viewer["measures"].append(row)
    if parallel:
        viewer["intervals"].update({"engagement:Actor 2": [], "occupancy:Actor 2": []})
    viewer["intervals"] = {k: [[100, 640]] for k in viewer["intervals"]}
    if parallel:
        viewer["intervals"].update(ci=[[150, 180]], review=[[150, 180]])
    ev = q.Evidence(
        cycles=model.cycles, spans=spans, usage=(Usage(id=scenario, new=10),)
    )
    obs = obs.model_copy(
        update=dict(
            run=scenario,
            origin="live",
            pin=obs.pin.model_copy(update=dict(digest=digest)),
            manifest=model.manifest,
            actors=actors,
            stories=(1, *children),
            shared_children=children,
            evidence=ev,
            receipt_digest=ev.digest(),
            cutoff_ms=640,
            usage_cutoff=640,
        )
    )
    case = (obs, raw, board, viewer)
    registry.entries[scenario] = q.Registration(
        run=scenario,
        registered_ms=90,
        scenario=scenario,
        case_digest=q.case_digest(*case),
        assignments=tuple(
            (r.id, r.actor, r.story) for r in spans if r.kind == "assignment"
        ),
        controls=tuple((name, str(i) * 64) for i, name in enumerate(controls)),
        scenario_receipt=("5" if parallel else "6" if shared else "7") * 64,
        suite_receipt="a" * 64,
        isolation="8" * 64 if parallel else None,
        handoff="9" * 64 if parallel else None,
    )
    return case


def test_only_a_complete_independently_registered_suite_can_qualify():
    registry = FakeRegistry()
    cases = [
        synthetic_run(s, registry)
        for s in ("sequential", "isolated_parallel", "shared_batch")
    ]
    assert q.qualify(cases).live == "HOLD"
    assert q.qualify(cases, authority=FakeRegistry()).live == "HOLD"
    outcome = q.qualify(cases, authority=registry)
    assert outcome.live == "PASS" and not outcome.reasons
    assert len(outcome.cases) == 3
    assert q.qualify(cases[:-1], authority=registry).live == "HOLD"
    assert q.qualify(cases + [cases[1]], authority=registry).live == "HOLD"
    assert q.qualify([controlled(), *cases], authority=registry).live == "HOLD"
    name = "isolated_parallel"
    saved = registry.entries[name]
    for update in (
        dict(run="wrong"),
        dict(isolation=None),
        dict(handoff=None),
        dict(handoff=saved.isolation),
        dict(registered_ms=100),
        dict(assignments=saved.assignments[:1]),
        dict(controls=()),
        dict(suite_receipt="b" * 64),
        dict(scenario="sequential"),
        dict(case_digest="0" * 64),
    ):
        registry.entries[name] = saved.model_copy(update=update)
        assert q.qualify(cases, authority=registry).live == "HOLD"
    registry.entries[name] = saved
    obs, raw, b, v = cases[1]
    for change in (
        dict(observer="other"),
        dict(usage_cutoff=639),
        dict(actors=obs.actors[::-1]),
        dict(origin="controlled"),
        dict(origin="historical"),
    ):
        assert (
            q.qualify(
                [cases[0], (obs.model_copy(update=change), raw, b, v), cases[2]],
                authority=registry,
            ).live
            == "HOLD"
        )
    for changed in (
        (obs, raw, dict(b, Estimate=D(42)), v),
        (obs, raw, b, dict(v, gaps=[])),
    ):
        assert (
            q.qualify([cases[0], changed, cases[2]], authority=registry).live == "HOLD"
        )


def test_registry_unavailable_and_wrong_scenario():
    class Offline:
        def verified(self, run):
            raise OSError("private details")

    r = FakeRegistry()
    case = synthetic_run("sequential", r)
    assert q.compare(*case, authority=Offline()).reasons == ("authority_unavailable",)
    saved = r.entries["sequential"]
    for update in (
        dict(scenario="isolated_parallel"),
        dict(scenario="shared_batch"),
        dict(controls=(("ci_delay", "b" * 64),)),
        dict(controls=(("concurrent_approval", "d" * 64),)),
    ):
        r.entries["sequential"] = saved.model_copy(update=update)
        assert q.compare(*case, authority=r).verdict == "HOLD"

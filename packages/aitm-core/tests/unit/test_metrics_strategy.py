"""Controlled worker evidence, with identical board windows across strategies."""

from hashlib import sha256

import pytest

from aitm_core.metrics.codec import encode_record
from aitm_core.metrics.contract import Assignment, Fact, PlanRevision, Scope
from aitm_core.metrics.roster import EffectiveAssignment, Handoff, Interval, Roster
from aitm_core.metrics.strategy import Pin, Strategy, admit, classify

children = tuple(range(2, 8))
scope = Scope(
    project="p", root=1, story=1, tree="a" * 64, parents=tuple((s, 1) for s in children)
)
owners = tuple(
    Assignment(
        assignment=f"a{s}",
        actor=f"w{s}",
        story=s,
        attempt="one",
        role="dev",
        workspace=f"ws{s}",
        parallel_group="wave",
    )
    for s in children
)
base = PlanRevision(
    scope=scope,
    cycle="c",
    revision="b" * 64,
    effective_ms=5,
    acknowledgment="c" * 64,
    clock="utc",
    producers=("host",),
    routes=("local",),
    assignments=owners,
    integration_owner="w2",
    gates=("shared_tests", "review"),
)


def pin(plan=base, at=3, **kwargs):
    return Pin(
        plan=plan,
        digest=sha256(encode_record(plan)).hexdigest(),
        accepted_ms=at,
        **kwargs,
    )


def strategy(*pins):
    return Strategy(pickup_ms=10, revisions=pins or (pin(),))


def event(owner, kind, at, plan=base, causes=()):
    key = f"{owner.assignment}_{kind}"
    return Fact(
        scope=scope.model_copy(update={"story": owner.story}),
        plan=plan.revision,
        cycle="c",
        attempt="one",
        assignment=owner.assignment,
        actor=owner.actor,
        clock="utc",
        precision="ms",
        sequence=at,
        previous=None,
        event=key,
        occurrence=key,
        producer="host",
        at_ms=at,
        kind=kind,
        source="d" * 64,
        payload="e" * 64,
        causes=causes,
    )


def observe(plan, serial=False, engaged=True):
    workers = []
    activity = []
    edges = []
    for i, owner in enumerate(plan.assignments):
        at = 10 + (10 * i if serial else 0)
        causes = tuple(f"{p}_release" for p in owner.predecessors)
        start = event(owner, "assignment", at, plan, causes)
        end = event(owner, "release", at + 9, plan)
        edges.extend(
            Handoff(p, owner.assignment, f"{p}_release", start.event)
            for p in owner.predecessors
        )
        spans = ()
        if engaged:
            spans = (
                (
                    event(owner, "engagement_start", at + 1, plan),
                    event(owner, "engagement_end", at + 8, plan),
                ),
            )
            activity.append(
                Interval(owner.actor, at + 1, at + 8, "engagement", (owner.assignment,))
            )
        workers.append(
            EffectiveAssignment(owner, start, end, ((start, end),), spans, ())
        )
    return Roster(tuple(workers), (), tuple(edges), tuple(activity))


def test_identical_board_does_not_confer_independent_allocations():
    board = tuple(Interval("board", 10, 70, "board", (a.assignment,)) for a in owners)
    dependent = tuple(
        a.model_copy(
            update=dict(
                actor="w2",
                workspace="single",
                parallel_group=None,
                predecessors=(f"a{a.story - 1}",) if a.story > 2 else (),
            )
        )
        for a in owners
    )
    batch = base.model_copy(update=dict(assignments=dependent))
    one = observe(batch, serial=True, engaged=False)
    report = classify(strategy(pin(batch)), one, board)
    assert report.unknown_stories == children
    assert "sequential" in report.modes
    assert "shared_batch" in report.modes
    direct = observe(batch, serial=True)
    evidence = direct.intervals[:1]
    partial = classify(strategy(pin(batch)), direct, board + evidence)
    assert partial.eligible == ("a2",)
    assert partial.unknown_stories == (3, 4, 5, 6, 7)

    six = observe(base)
    assert classify(strategy(), six, board).unknown_stories == children
    independent = classify(strategy(), six, board + six.intervals)
    assert independent.modes == ("isolated_parallel",)
    assert independent.unknown_stories == ()
    assert independent.eligible == tuple(a.assignment for a in owners)
    assert not independent.drift


def test_staged_cross_actor_requires_causal_handoff():
    a, b = owners[:2]
    b = b.model_copy(update=dict(predecessors=("a2",), parallel_group=None))
    plan = base.model_copy(update=dict(assignments=(a, b)))
    pinned = strategy(pin(plan))
    roster = observe(plan, serial=True)
    before, after = roster.assignments
    assert not admit(pinned, after.start, ()).admitted
    assert admit(pinned, after.start, (before.release,)).admitted
    assert "staged" in classify(pinned, roster, roster.intervals).modes
    unlinked = Roster(roster.assignments, (), (), roster.intervals)
    assert "a3" not in classify(pinned, unlinked, roster.intervals).eligible


@pytest.mark.parametrize(
    "changes",
    [
        dict(gates=()),
        dict(integration_owner="absent"),
        dict(assignments=(owners[0].model_copy(update={"predecessors": ("a2",)}),)),
        dict(assignments=(owners[0].model_copy(update={"predecessors": ("absent",)}),)),
    ],
)
def test_invalid_strategy_blocks_dispatch(changes):
    assert not admit(
        strategy(pin(base.model_copy(update=changes))),
        event(owners[0], "assignment", 10),
        (),
    ).admitted


def test_only_pinned_prospective_change_can_replace_owner():
    worker = owners[0].model_copy(update=dict(actor="replacement", assignment="new"))
    revised = base.model_copy(
        update=dict(
            assignments=(worker,),
            integration_owner="replacement",
            revision="d" * 64,
            predecessor=base.revision,
            effective_ms=50,
        )
    )
    new = pin(revised, 45, actor="lead", reason="switch")
    start = event(worker, "assignment", 50, revised)
    assert admit(strategy(pin(), new), start, ()).admitted
    for bad in (
        new.model_copy(update=dict(accepted_ms=51)),
        new.model_copy(update=dict(digest="0" * 64)),
        pin(revised, 45),
        pin(
            revised.model_copy(update=dict(predecessor=None)),
            45,
            actor="lead",
            reason="switch",
        ),
    ):
        assert not admit(strategy(pin(), bad), start, ()).admitted
    assert not admit(
        strategy(pin(), new), start.model_copy(update={"at_ms": 49}), ()
    ).admitted
    assert not admit(
        strategy(pin(), new), event(owners[0], "assignment", 50), ()
    ).admitted


def test_unauthorized_concurrency_or_missing_authority_holds_allocations():
    plan = base.model_copy(
        update=dict(
            assignments=tuple(
                a.model_copy(update=dict(parallel_group=None)) for a in owners
            )
        )
    )
    rows = observe(plan)
    result = classify(strategy(pin(plan)), rows, rows.intervals)
    assert not result.eligible
    assert "unauthorized_parallel" in {gap.reason for gap in result.drift}
    partial = Roster(rows.assignments, ("missing_checkpoint",), (), rows.intervals)
    assert not classify(strategy(pin(plan)), partial, rows.intervals).eligible
    assert classify(strategy(), Roster(), ()).unknown_stories == children


def test_retry_requires_changed_attempt_abandon_and_causal_order():
    first, second = owners[:2]
    second = second.model_copy(update=dict(predecessors=("a2",)))

    def attempt(worker, edge, operation=None):
        plan = base.model_copy(update=dict(assignments=(first, worker)))
        dispatch = event(worker, "assignment", 20, causes=(edge.event,)).model_copy(
            update=dict(attempt=worker.attempt, operation=operation)
        )
        return admit(strategy(pin(plan)), dispatch, (edge,)).admitted

    started = event(first, "assignment", 10)
    assert attempt(second, started)
    assert not attempt(second.model_copy(update=dict(parallel_group=None)), started)
    assert not attempt(second, event(first, "release", 21))
    failed = event(first, "release", 19).model_copy(update=dict(operation="abandon"))
    assert not attempt(second, failed, "retry")
    retry = second.model_copy(update=dict(attempt="two"))
    assert not attempt(retry, failed)
    assert attempt(retry, failed, "retry")


def test_pin_precedes_pickup_and_reassignment_requires_fresh_id():
    late = base.model_copy(update=dict(effective_ms=11))
    assert not admit(
        strategy(pin(late)), event(owners[0], "assignment", 12), ()
    ).admitted
    changed = owners[0].model_copy(update=dict(actor="new"))
    plan = base.model_copy(
        update=dict(
            revision="e" * 64,
            predecessor=base.revision,
            effective_ms=20,
            assignments=(changed,),
            integration_owner="new",
        )
    )
    revision = pin(plan, 18, actor="lead", reason="replacement")
    assert not admit(
        strategy(pin(), revision), event(changed, "assignment", 21, plan), ()
    ).admitted


def test_drift_for_different_roster_and_tampered_plan():
    rows = observe(base)
    new = owners[0].model_copy(update=dict(workspace="other"))
    plan = base.model_copy(update=dict(assignments=(new,)))
    report = classify(strategy(pin(plan)), rows, rows.intervals)
    assert {d.reason for d in report.drift} == {
        "undeclared_assignment",
        "assignment_mismatch",
    }
    assert not report.eligible
    assert not classify(
        strategy(pin().model_copy(update=dict(digest="0" * 64))), rows, rows.intervals
    ).eligible


def test_shared_validation_and_workspace_do_not_certify_isolation():
    a, b, c = owners[:3]
    b = b.model_copy(update=dict(workspace=a.workspace))
    c = c.model_copy(update=dict(role="reviewer", workspace=None, exclusive=False))
    plan = base.model_copy(update=dict(assignments=(a, b, c)))
    rows = observe(plan)
    report = classify(strategy(pin(plan)), rows, rows.intervals)
    assert report.modes == ("shared_batch",)
    assert not report.eligible
    assert report.unknown_stories == children


def test_dropping_concurrent_evidence_cannot_hide_drift():
    plan = base.model_copy(
        update=dict(
            assignments=tuple(
                a.model_copy(update=dict(parallel_group=None)) for a in owners
            )
        )
    )
    rows = observe(plan)
    report = classify(strategy(pin(plan)), rows, rows.intervals[:1])
    assert not report.eligible
    assert "unauthorized_parallel" in {d.reason for d in report.drift}

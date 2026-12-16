"""Sanitized aggregate PR, allocation and recovery examples."""

from dataclasses import replace

import pytest

from aitm_core.metrics import shared
from aitm_core.metrics.contract import (
    Assignment,
    Basis,
    Contribution,
    Fact,
    PlanRevision,
    Quantity,
    Scope,
    Unit,
)
from aitm_core.metrics.reduce import reduce_scope
from aitm_core.metrics.roster import EffectiveAssignment, Roster

H = 3600000
PIN = "b" * 64
CHILDREN = (3, 4, 5, 6, 7, 8)
ROOT = Scope(
    project="p",
    root=1,
    story=1,
    tree="a" * 64,
    parents=((2, 1), (3, 2), (4, 2), (5, 1), (6, 1), (7, 1), (8, 1)),
)


def change(row, **kw):
    return type(row).model_validate(row.model_copy(update=kw))


def scope(n):
    return change(ROOT, story=n)


def fact(kind, t, n=1, **kw):
    key = f"e{n}_{kind}"
    return Fact(
        scope=scope(n),
        cycle="c",
        attempt="a",
        plan=PIN,
        producer="host",
        sequence=t * 100
        + n * 10
        + {"notification": 1, "channel_ack": 2, "handoff_ack": 2}.get(kind, 0),
        previous=None,
        event=key,
        occurrence=key,
        source=PIN,
        payload=PIN,
        kind=kind,
        at_ms=t,
        clock="utc",
        precision="ms",
        operation="op",
        **kw,
    )


def window(n):
    note = fact("notification", 2 * H, n)
    return [
        fact("pickup", 0, n),
        note,
        fact(
            "channel_ack" if n == 1 else "handoff_ack", 2 * H, n, causes=(note.event,)
        ),
    ]


def worker(name, n, actor=None, duration=H):
    a = Assignment(
        assignment=name, story=n, actor=actor or name, role="worker", attempt="a"
    )

    def event(kind, t):
        return fact(kind, t, n, actor=a.actor, assignment=name)

    start = event("assignment", 0)
    end = event("release", 2 * H)
    return EffectiveAssignment(
        a,
        start,
        end,
        ((start, end),),
        ((event("engagement_start", 0), event("engagement_end", duration)),),
        (),
    )


REVIEWER = worker("reviewer", 1)
REVIEW = Contribution(
    occurrence="review",
    source=PIN,
    scope=ROOT,
    cycle="c",
    attempt="a",
    plan=PIN,
    kind="engagement",
    actor="reviewer",
    assignment="reviewer",
    start_ms=0,
    end_ms=H,
    consumers=CHILDREN,
)


def inputs(*workers):
    plan = PlanRevision(
        scope=ROOT,
        cycle="c",
        revision=PIN,
        effective_ms=0,
        acknowledgment=PIN,
        clock="utc",
        producers=("host",),
        routes=("channel",),
        assignments=tuple(w.owner for w in workers),
        integration_owner="lead",
    )
    return (plan,), {PIN: Roster(assignments=workers)}


def project(n, rows, owners=(REVIEWER,), **kw):
    plans, roster = inputs(*owners)
    return reduce_scope(scope(n), window(n), rows, plans=plans, roster=roster, **kw)


def money(value, currency="USD"):
    return Quantity(basis=Basis.BILLED, unit=Unit.MONEY, currency=currency, value=value)


def tokens(value):
    return Quantity(basis=Basis.NEW, unit=Unit.TOKENS, value=value)


def test_batch_retry_and_duplicate_export():
    ci = change(
        REVIEW,
        kind="ci",
        actor=None,
        assignment=None,
        occurrence="job",
        start_ms=H,
        end_ms=H + 10,
        quantities=(money("0.01"),),
    )
    retry = change(
        ci,
        occurrence="retry",
        attempt="b",
        source="c" * 64,
        start_ms=H + 10,
        end_ms=H + 30,
    )
    rows = [ci, REVIEW, retry, ci, REVIEW]
    result = shared.allocate(*inputs(REVIEWER), rows)
    assert result.duplicates == ("job", "review")
    assert [s.quantities for s in result.slices if s.kind == "ci"] == [
        (money("0.01"),)
    ] * 2
    assert {n for key, n in result.references if key == "review"} == set(CHILDREN)
    r = project(1, rows)
    assert r.effort_ms == r.get("effort", view="shared").verified == H
    assert r.get("ci").verified == 30
    assert r.actual_ms == 2 * H


def test_unsupported_equal_split_keeps_parent_and_gaps_even_with_child_clock():
    split = shared.Split(
        original=REVIEW,
        parts=tuple(
            shared.Part(story=n, start_ms=i * 600000, end_ms=(i + 1) * 600000)
            for i, n in enumerate(CHILDREN)
        ),
    )
    kw = dict(splits=(split,))
    allocation = shared.allocate(*inputs(REVIEWER), [REVIEW], **kw)
    assert allocation.slices == (REVIEW,)
    assert project(1, [REVIEW], **kw).effort_ms == H
    for n in CHILDREN:
        r = project(n, [REVIEW], **kw)
        assert r.effort_ms is None
        assert "unallocated_shared" in r.get("effort").reasons
    own = change(
        REVIEW,
        occurrence="child",
        actor="dev",
        assignment="dev",
        scope=scope(3),
        consumers=(),
        end_ms=42,
    )
    child = project(3, [own, REVIEW], (REVIEWER, worker("dev", 3, duration=42)))
    assert child.effort_ms is None
    assert child.get("effort").observed == 42
    assert child.get("effort").reasons == ("unallocated_shared",)


def test_nested_owner_with_concurrent_coordinator():
    nested = change(REVIEW, consumers=(3, 4))
    lead = change(
        REVIEW,
        actor="lead",
        assignment="lead",
        occurrence="integration",
        consumers=(),
        end_ms=50,
    )
    r = project(1, [nested, lead], (REVIEWER, worker("lead", 1, duration=50)))
    assert r.effort_ms == H + 50
    assert r.get("effort", view="direct").verified == 50
    assert r.get("effort", view="descendant").verified == H
    assert r.get("engaged_wall").verified == H
    assert project(2, [nested]).get("effort", view="shared").verified == H
    assert "unallocated_shared" in project(3, [nested]).get("effort").reasons


SOURCE = change(
    REVIEW,
    quantities=(
        tokens("10"),
        money("100000000000000000000000000000.000000000000000001"),
    ),
)


def proposal():
    return shared.Split(
        original=SOURCE,
        parts=(
            shared.Part(
                story=3,
                start_ms=0,
                end_ms=10,
                quantities=(tokens("4"), money("0.000000000000000001")),
            ),
            shared.Part(
                story=1,
                start_ms=10,
                end_ms=H,
                quantities=(tokens("6"), money("100000000000000000000000000000")),
            ),
        ),
    )


def authorized(split):
    return dict(splits=(split,), approved=frozenset({split.digest()}))


def test_late_proof_retains_residual_and_original():
    initial = shared.allocate(*inputs(REVIEWER), [SOURCE])
    kw = authorized(proposal())
    result = shared.allocate(*inputs(REVIEWER), [SOURCE], **kw)
    assert initial.slices == (SOURCE,)
    assert [s.scope.story for s in result.slices] == [3, 1]
    assert [s.quantities[0].value for s in result.slices] == ["4", "6"]
    assert project(3, [SOURCE], **kw).effort_ms == 10
    r = project(1, [SOURCE], **kw)
    assert r.effort_ms == H
    assert r.get("effort", view="shared").verified == H - 10
    assert r.get("effort", view="descendant").verified == 10


@pytest.mark.parametrize(
    "override",
    [
        dict(end_ms=9),
        dict(end_ms=11),
        dict(story=2),
        dict(quantities=(tokens("4"), money("0"))),
        dict(quantities=(tokens("5"), money("0.000000000000000001"))),
        dict(quantities=(tokens("4"), money("0.000000000000000001", "EUR"))),
    ],
)
def test_even_signed_invalid_partition_falls_back(override):
    split = proposal()
    a, b = split.parts
    bad = change(split, parts=(change(a, **override), b))
    assert shared.allocate(*inputs(REVIEWER), [SOURCE], **authorized(bad)).slices == (
        SOURCE,
    )


def test_pin_cannot_move_to_a_different_source_or_partition():
    s = proposal()
    forged = change(s, parts=(change(s.parts[0], story=4), s.parts[1]))
    for row, claim in [(SOURCE, forged), (change(SOURCE, source="d" * 64), s)]:
        assert shared.allocate(
            *inputs(REVIEWER), [row], splits=(claim,), approved={s.digest()}
        ).slices == (row,)


def test_exclusive_sibling_claims_keep_root_union():
    owners = (worker("one", 3, "dev"), worker("two", 4, "dev"))
    rows = [
        change(
            REVIEW,
            occurrence=w.owner.assignment,
            scope=scope(w.owner.story),
            actor="dev",
            assignment=w.owner.assignment,
            consumers=(),
        )
        for w in owners
    ]
    assert project(1, rows, owners).effort_ms == H
    for n in (3, 4):
        assert "exclusive_conflict" in project(n, rows, owners).get("effort").reasons


def test_conflicting_retry_is_quarantined():
    rows = [REVIEW, change(REVIEW, end_ms=1)]
    result = shared.allocate(*inputs(REVIEWER), rows)
    assert result.slices == ()
    assert "receipt_conflict" in result.gaps[1]
    assert project(1, rows).effort_ms is None


@pytest.mark.parametrize(
    "row",
    [
        change(REVIEW, end_ms=H + 1),
        change(REVIEW, consumers=(3, 9)),
        change(REVIEW, assignment="wrong"),
    ],
)
def test_unenrolled_work_cannot_be_certified(row):
    result = shared.allocate(*inputs(REVIEWER), [row])
    assert result.slices == ()
    assert result.gaps[1]
    assert project(1, [row]).effort_ms is None


def test_revised_membership_does_not_rewrite_old_work():
    (p,), rosters = inputs(REVIEWER)
    new_scope = change(
        ROOT,
        tree="f" * 64,
        parents=tuple((n, 1 if n == 3 else parent) for n, parent in ROOT.parents),
    )
    nxt = change(p, scope=new_scope, revision="c" * 64, predecessor=PIN, effective_ms=H)
    before = change(REVIEW, consumers=(3, 4))
    after = change(
        before,
        scope=new_scope,
        plan=nxt.revision,
        occurrence="later",
        kind="ci",
        assignment=None,
        actor=None,
        start_ms=H,
        end_ms=H + 10,
    )
    result = shared.allocate(
        (nxt, p), {**rosters, nxt.revision: Roster()}, [before, after]
    )
    assert {s.occurrence: s.scope.story for s in result.slices} == {
        "review": 2,
        "later": 1,
    }


def test_missing_roster_history_or_plan():
    plans, _ = inputs(REVIEWER)
    with pytest.raises(ValueError):
        shared.allocate((), {}, [REVIEW])
    result = shared.allocate(plans, {}, [REVIEW])
    assert "missing_roster" in result.gaps[1]
    assert not result.slices
    history = Roster(assignments=(REVIEWER,), gaps=("missing_release",))
    assert "missing_release" in shared.allocate(plans, {PIN: history}, [REVIEW]).gaps[1]


def test_known_work_cannot_disappear_from_root():
    r = project(1, [change(REVIEW, start_ms=1)])
    assert r.effort_ms is None
    assert r.get("effort").observed == H - 1
    assert "missing_engagement" in r.get("effort").reasons


def test_roster_exclusivity_follows_allocated_owner():
    owners = (worker("one", 1, "dev"), worker("two", 1, "dev"))
    plans, _ = inputs(*owners)
    roster = {PIN: Roster(assignments=owners, gaps=("exclusive_conflict",))}
    rows = [
        change(REVIEW, occurrence=name, assignment=name, actor="dev", consumers=(n,))
        for name, n in (("one", 3), ("two", 4))
    ]
    result = shared.allocate(plans, roster, rows)
    assert "exclusive_conflict" in result.gaps[3]
    assert "exclusive_conflict" in result.gaps[4]
    assert 1 not in result.gaps
    child = reduce_scope(scope(3), window(3), rows, plans=plans, roster=roster)
    assert child.effort_ms is None
    assert "exclusive_conflict" in child.get("effort").reasons


def test_two_incompatible_approvals_cannot_both_charge_the_same_review():
    a = proposal()
    b = change(a, parts=(change(a.parts[0], story=4), a.parts[1]))
    result = shared.allocate(
        *inputs(REVIEWER), [SOURCE], splits=(a, b), approved={a.digest(), b.digest()}
    )
    assert result.slices == (SOURCE,)
    assert "unallocated_shared" in result.gaps[3]


def test_roster_owner_must_match_plan():
    plans, _ = inputs(REVIEWER)
    roster = {PIN: Roster(assignments=(worker("reviewer", 4),))}
    assert not shared.allocate(plans, roster, [REVIEW]).slices


def test_exclusive_dispute_does_not_pollute_independent_assignment():
    workers = (worker("one", 3, "dev"), worker("two", 4, "dev"), worker("third", 5))
    plans, _ = inputs(*workers)
    roster = {PIN: Roster(assignments=workers, gaps=("exclusive_conflict",))}
    rows = [
        change(
            REVIEW,
            occurrence=w.owner.assignment,
            scope=scope(w.owner.story),
            assignment=w.owner.assignment,
            actor=w.owner.actor,
            consumers=(),
        )
        for w in workers
    ]
    assert (
        reduce_scope(scope(5), window(5), rows, plans=plans, roster=roster).effort_ms
        == H
    )


def test_later_assignment_by_same_actor_is_not_disputed():
    first = worker("one", 3, "dev")
    second = worker("two", 4, "dev")
    third = worker("later", 5, "dev")

    def at_h(f):
        return change(f, at_ms=H)

    a, b = third.engagement[0]
    third = replace(
        third,
        start=at_h(third.start),
        occupancy=((at_h(third.start), third.release),),
        engagement=((at_h(a), change(b, at_ms=2 * H)),),
    )
    workers = tuple(
        replace(w, release=at_h(w.release), occupancy=((w.start, at_h(w.release)),))
        for w in (first, second)
    ) + (third,)
    plans, _ = inputs(*workers)
    roster = {PIN: Roster(assignments=workers, gaps=("exclusive_conflict",))}
    rows = [
        change(
            REVIEW,
            occurrence=w.owner.assignment,
            scope=scope(w.owner.story),
            assignment=w.owner.assignment,
            actor="dev",
            consumers=(),
            start_ms=w.start.at_ms,
            end_ms=w.release.at_ms,
        )
        for w in workers
    ]
    assert (
        reduce_scope(scope(5), window(5), rows, plans=plans, roster=roster).effort_ms
        == H
    )

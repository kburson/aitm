"""Controlled worker evidence, with identical board windows across strategies."""

import json
from dataclasses import replace
from hashlib import sha256
from pathlib import Path

import pytest

from aitm_core.metrics.codec import encode_record
from aitm_core.metrics.contract import Assignment, Checkpoint, Fact, PlanRevision, Scope
from aitm_core.metrics.roster import Interval, Roster, roster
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
        scope=plan.scope.model_copy(update={"story": owner.story}),
        plan=plan.revision,
        cycle="c",
        attempt=owner.attempt,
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


def verified(plan, *, serial=False, engaged=True, retry=False):
    """Exercise the real #1203 boundary with a sealed synthetic host journal."""
    events = []
    for i, owner in enumerate(plan.assignments):
        start = 10 + (10 * i if serial else 0)
        causes = tuple(f"{key}_release" for key in owner.predecessors)
        events.append(
            event(owner, "assignment", start, plan, causes).model_copy(
                update={"operation": "retry" if retry and i else None}
            )
        )
        if engaged:
            for kind, offset in (("engagement_start", 1), ("engagement_end", 8)):
                events.append(
                    event(owner, kind, start + offset, plan).model_copy(
                        update={"operation": "work"}
                    )
                )
        events.append(
            event(owner, "release", start + 9, plan).model_copy(
                update={"operation": "abandon" if retry and not i else None}
            )
        )
    return replay(plan, events)


def replay(plan, events):
    facts = []
    allowed = {encode_record(plan)}
    terminals = {}
    for producer in plan.producers:
        head = None
        stream = [e for e in events if e.producer == producer]
        for n, f in enumerate(sorted(stream, key=lambda item: item.at_ms), 1):
            row = f.model_copy(update=dict(sequence=n, previous=head))
            raw = encode_record(row)
            allowed.add(raw)
            head = sha256(raw).hexdigest()
            facts.append(row)
        terminals[producer] = encode_record(
            Checkpoint(
                scope=plan.scope,
                plan=plan.revision,
                cycle=plan.cycle,
                producer=producer,
                sequence=len(stream),
                head=head,
                cutoff_ms=100,
            )
        )

    class Observer:
        def authorize(self, raw):
            return raw in allowed

        def checkpoint(self, raw, producer):
            if raw == encode_record(plan):
                return terminals.get(producer)

    result = roster(plan, reversed(facts), authority=Observer())
    assert result.gaps == ()
    return result


def shared_batch_template():
    """Replay the sanitized plan against the expected discrepancy report."""
    fixture = Path(__file__).parents[1] / "fixtures" / "metrics-strategy.json"
    sample = json.loads(fixture.read_bytes())
    return PlanRevision.model_validate_json(json.dumps(sample["plan"])), sample[
        "expected"
    ]


def test_identical_board_does_not_confer_independent_allocations():
    board = tuple(Interval("board", 10, 70, "board", (a.assignment,)) for a in owners)
    batch, expected = shared_batch_template()
    one = verified(batch, serial=True, engaged=False)
    report = classify(strategy(pin(batch)), one, board)
    assert report.unknown_stories == children
    assert "sequential" in report.modes
    assert "shared_batch" in report.modes
    direct = verified(batch, serial=True)
    evidence = tuple(i for i in direct.intervals if i.kind == "engagement")[:1]
    partial = classify(strategy(pin(batch)), direct, board + evidence)
    full = classify(strategy(pin(batch)), direct, board + direct.intervals)
    assert full.model_dump(mode="json") == expected
    for result in (partial, full):
        assert result.eligible == ()
        assert result.unknown_stories == children
        assert {
            (d.assignment, d.actor, d.reason)
            for d in result.drift
            if d.reason == "shared_work"
        } == {(f"a{s}", "w2", "shared_work") for s in children}

    six = verified(base)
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
    roster = verified(plan, serial=True)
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
    rows = verified(plan)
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
    assert not attempt(retry, failed, "retry")
    retry = retry.model_copy(update=dict(story=first.story))
    assert not attempt(retry.model_copy(update=dict(role="reviewer")), failed, "retry")
    assert not attempt(
        retry.model_copy(update=dict(attempt=first.attempt)), failed, "retry"
    )
    assert not attempt(retry, failed)
    assert not attempt(retry, event(first, "release", 19), "retry")
    assert attempt(retry, failed, "retry")
    assert attempt(retry.model_copy(update=dict(actor=first.actor)), failed, "retry")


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
    rows = verified(base)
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
    rows = verified(plan)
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
    rows = verified(plan)
    report = classify(
        strategy(pin(plan)),
        rows,
        tuple(i for i in rows.intervals if i.kind == "engagement")[:1],
    )
    assert not report.eligible
    assert "unauthorized_parallel" in {d.reason for d in report.drift}


def test_dependent_dispatch_and_close_use_original_revision_and_authority():
    a, b = owners[:2]
    first = base.model_copy(update=dict(assignments=(a,), producers=("host",)))
    b = b.model_copy(update=dict(predecessors=("a2",)))
    next_plan = base.model_copy(
        update=dict(
            assignments=(a, b),
            revision="e" * 64,
            predecessor=first.revision,
            effective_ms=20,
            producers=("new",),
        )
    )
    revised = pin(next_plan, 18, actor="lead", reason="handoff")
    revisions = strategy(pin(first), revised)
    original = verified(first).assignments[0]
    # Use original sealed boundaries as the host would when stitching
    # histories. No single-revision reader can authorize this combined view.
    rows = verified(base.model_copy(update=dict(assignments=(a, b))), serial=True)
    later = rows.assignments[1]
    dispatch = later.start.model_copy(
        update=dict(plan=next_plan.revision, producer="new", sequence=1)
    )
    later = replace(
        later,
        start=dispatch,
        release=later.release.model_copy(
            update=dict(plan=next_plan.revision, producer="new")
        ),
    )
    complete = replace(rows, assignments=(original, later))
    assert admit(revisions, dispatch, (original.release,)).admitted
    report = classify(revisions, complete, complete.intervals)
    assert report.eligible == ("a2", "a3")
    assert {d.reason for d in report.drift} == set()
    for forgery in (
        dict(plan="0" * 64),
        dict(at_ms=20),
        dict(at_ms=9),
        dict(producer="new"),
        dict(actor="other"),
    ):
        assert not admit(
            revisions, dispatch, (original.release.model_copy(update=forgery),)
        ).admitted
    assert not admit(
        strategy(pin(first).model_copy(update=dict(digest="0" * 64)), revised),
        dispatch,
        (original.release,),
    ).admitted
    no_a = first.model_copy(
        update=dict(assignments=(owners[2],), integration_owner="w4")
    )
    assert not admit(
        strategy(pin(no_a), revised), dispatch, (original.release,)
    ).admitted
    assert admit(revisions, original.start, ()).admitted


def test_unknown_descendants_only_within_selected_scope():
    sub = scope.model_copy(update=dict(story=2, parents=((2, 1), (3, 2), (4, 1))))
    plan = base.model_copy(update=dict(scope=sub, assignments=owners[:1]))
    assert classify(strategy(pin(plan)), Roster(), ()).unknown_stories == (3,)
    assert not admit(
        strategy(
            pin(
                base.model_copy(
                    update=dict(scope=sub, assignments=(owners[0], owners[2]))
                )
            )
        ),
        event(owners[0], "assignment", 10, plan),
        (),
    ).admitted


def test_overlapping_occupancy_without_parallel_group_even_when_activity_disjoint():
    plan = base.model_copy(
        update=dict(
            assignments=tuple(
                a.model_copy(update=dict(parallel_group=None)) for a in owners[:2]
            )
        )
    )
    rows = verified(plan)
    left, right = (i for i in rows.intervals if i.kind == "engagement")
    activity = (
        replace(left, end_ms=12),
        replace(right, start_ms=13),
    )
    report = classify(strategy(pin(plan)), replace(rows, intervals=activity), activity)
    assert report.eligible == ()
    assert {d.reason for d in report.drift} == {"unauthorized_parallel"}
    assert "isolated_parallel" not in report.modes


def test_equal_time_without_causality_is_not_sequential():
    plan = base.model_copy(
        update=dict(assignments=owners[:2], producers=("host", "other"))
    )
    a, b = owners[:2]

    def touching(causes):
        events = []
        for owner, producer, at in ((a, "host", 10), (b, "other", 20)):
            for kind, offset in (
                ("assignment", 0),
                ("engagement_start", 1),
                ("engagement_end", 9),
                ("release", 10),
            ):
                row = event(
                    owner,
                    kind,
                    at + offset,
                    plan,
                    causes if owner == b and kind == "assignment" else (),
                )
                events.append(
                    row.model_copy(
                        update=dict(
                            producer=producer,
                            operation="work" if kind.startswith("engagement") else None,
                        )
                    )
                )
        rows = replay(plan, events)
        return classify(strategy(pin(plan)), rows, rows.intervals)

    report = touching(())
    assert "sequential" not in report.modes
    assert report.eligible == ()
    assert {d.reason for d in report.drift} == {"ordering_ambiguous"}
    assert touching(("a2_release",)).eligible == ("a2", "a3")


def test_retry_is_not_staged_handoff():
    a, b = owners[:2]
    b = b.model_copy(update=dict(story=a.story, attempt="two", predecessors=("a2",)))
    plan = base.model_copy(update=dict(assignments=(a, b)))
    rows = verified(plan, serial=True, retry=True)
    first, replacement = rows.assignments
    assert admit(strategy(pin(plan)), replacement.start, (first.release,)).admitted
    report = classify(strategy(pin(plan)), rows, rows.intervals)
    assert report.eligible == ("a2", "a3")
    assert "staged" not in report.modes


@pytest.mark.parametrize("gates", [("integration",), ("shared_tests",), ("review",)])
def test_shared_validation_and_review_must_each_have_a_declared_gate(gates):
    plan = base.model_copy(update=dict(gates=gates))
    assert not admit(
        strategy(pin(plan)), event(owners[0], "assignment", 10), ()
    ).admitted


def test_single_observed_worker_cannot_escape_shared_plan():
    plan, _ = shared_batch_template()
    rows = verified(plan, serial=True)
    partial = Roster(
        rows.assignments[:1],
        intervals=tuple(i for i in rows.intervals if i.kind == "engagement")[:1],
    )
    assert (
        classify(strategy(pin(plan)), partial, partial.intervals).unknown_stories
        == children
    )


def test_unenrolled_start_and_coarse_release_cannot_prove_order():
    plan = base.model_copy(
        update=dict(assignments=owners[:2], gates=("suite", "inspection"))
    )
    pinned = strategy(pin(plan, shared_tests="suite", review="inspection"))
    rows = verified(plan, serial=True)
    a, b = rows.assignments
    assert admit(pinned, b.start, ()).admitted
    early = replace(a, start=a.start.model_copy(update=dict(at_ms=1)))
    assert classify(
        pinned, replace(rows, assignments=(early, b)), rows.intervals
    ).eligible == ("a3",)
    coarse = replace(a, release=a.release.model_copy(update=dict(precision="seconds")))
    report = classify(pinned, replace(rows, assignments=(coarse, b)), rows.intervals)
    assert "sequential" not in report.modes
    assert report.eligible == ("a3",)


def test_accepted_change_only_controls_dispatch_at_its_effective_time():
    revised = base.model_copy(
        update=dict(revision="f" * 64, predecessor=base.revision, effective_ms=50)
    )
    chain = strategy(pin(), pin(revised, 45, actor="lead", reason="schedule"))
    for at in (47, 49, 50, 51):
        assert admit(chain, event(owners[1], "assignment", at), ()).admitted is (
            at < 50
        )
        assert admit(
            chain, event(owners[1], "assignment", at, revised), ()
        ).admitted is (at >= 50)


def test_spanning_assignment_is_held_against_original_revision():
    initial = base.model_copy(update=dict(assignments=owners[:1]))
    rows = verified(initial)
    revised = initial.model_copy(
        update=dict(revision="f" * 64, predecessor=initial.revision, effective_ms=15)
    )
    chain = strategy(pin(initial), pin(revised, 13, actor="lead", reason="schedule"))
    worker = rows.assignments[0]
    for release in (
        worker.release,
        worker.release.model_copy(update=dict(plan=revised.revision)),
    ):
        report = classify(
            chain,
            replace(rows, assignments=(replace(worker, release=release),)),
            rows.intervals,
        )
        assert report.eligible == ()
        assert {(d.reason, d.revision) for d in report.drift} == {
            ("assignment_mismatch", initial.revision)
        }


def test_extraneous_engagement_cannot_validate_attribution():
    rows = verified(base)
    extra = Interval("rogue", 10, 12, "engagement", ("unknown",))
    result = classify(strategy(), rows, rows.intervals + (extra,))
    assert result.eligible == ()
    assert "undeclared_activity" in {d.reason for d in result.drift}


def test_missing_developer_workspace_and_removed_members_are_visible():
    worker = owners[0].model_copy(update=dict(workspace=None))
    plan = base.model_copy(update=dict(assignments=(worker,)))
    rows = verified(plan)
    revised = plan.model_copy(
        update=dict(
            scope=scope.model_copy(update=dict(tree="c" * 64, parents=((2, 1),))),
            revision="f" * 64,
            predecessor=plan.revision,
            effective_ms=25,
        )
    )
    chain = strategy(pin(plan), pin(revised, 21, actor="lead", reason="rescope"))
    assert not admit(chain, rows.assignments[0].start, ()).admitted
    report = classify(chain, rows, rows.intervals)
    assert report.unknown_stories == children
    assert report.drift[0].reason == "missing_workspace"

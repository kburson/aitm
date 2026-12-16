"""Synthetic producer history. All times are original UTC epoch milliseconds."""

from hashlib import sha256

import pytest

from aitm_core.metrics.codec import encode_record
from aitm_core.metrics.contract import Assignment, Checkpoint, Fact, PlanRevision, Scope
from aitm_core.metrics.roster import roster

scope = Scope(project="proj", root=1, story=1, parents=((2, 1),), tree="a" * 64)
first = Assignment(
    assignment="a", actor="one", attempt="try1", story=2, role="dev", workspace="branch"
)
review = Assignment(
    assignment="b", actor="two", attempt="try2", story=1, role="reviewer", parent="a"
)


class History:
    def __init__(self, *workers):
        self.plan = PlanRevision(
            scope=scope,
            cycle="cycle",
            revision="b" * 64,
            effective_ms=0,
            acknowledgment="c" * 64,
            clock="utc",
            producers=("host",),
            routes=("local",),
            assignments=workers,
            integration_owner="one",
        )
        self.rows = []
        self.allowed = {encode_record(self.plan)}
        self.head = None

    def add(self, who, kind, at, operation=None, causes=(), **changes):
        n = len(self.rows) + 1
        row = Fact(
            scope=scope.model_copy(update={"story": who.story}),
            plan=self.plan.revision,
            cycle="cycle",
            attempt=who.attempt,
            assignment=who.assignment,
            actor=who.actor,
            clock="utc",
            precision="ms",
            sequence=n,
            previous=self.head,
            event=f"e{n}",
            occurrence=f"o{n}",
            producer="host",
            at_ms=at,
            kind=kind,
            source="e" * 64,
            payload="f" * 64,
            operation=operation,
            causes=causes,
        ).model_copy(update=changes)
        raw = encode_record(row)
        self.head = sha256(raw).hexdigest()
        self.allowed.add(raw)
        self.rows.append(row)
        return row.event

    def authorize(self, raw):
        return raw in self.allowed

    def checkpoint(self, plan, producer):
        if self.head is None:
            return None
        return encode_record(
            Checkpoint(
                scope=scope,
                plan=self.plan.revision,
                cycle="cycle",
                producer=producer,
                sequence=len(self.rows),
                head=self.head,
                cutoff_ms=100,
            )
        )

    def replay(self):
        return roster(self.plan, reversed(self.rows), authority=self)


def test_actor_union_and_interval_trace():
    a = first.model_copy(update={"exclusive": False})
    b = review.model_copy(update={"actor": "one", "exclusive": False})
    h = History(a, b)
    h.add(a, "assignment", 0)
    h.add(a, "engagement_start", 0, "work")
    h.add(b, "assignment", 5)
    h.add(b, "engagement_start", 5, "review")
    h.add(a, "engagement_end", 8, "work")
    h.add(a, "release", 8)
    h.add(b, "engagement_end", 10, "review")
    h.add(b, "release", 10)
    result = roster(h.plan, h.rows * 2, authority=h)
    assert not result.gaps
    assert [(i.start_ms, i.end_ms, i.assignments) for i in result.intervals] == [
        (0, 5, ("a",)),
        (5, 8, ("a", "b")),
        (8, 10, ("b",)),
    ]
    assert (
        sum(i.end_ms - i.start_ms for i in result.intervals if i.kind == "engagement")
        == 10
    )


def test_failure_retry_handoff_and_late_release():
    b = review.model_copy(
        update={
            "predecessors": ("a",),
            "workspace": "merged",
            "story": first.story,
            "role": first.role,
        }
    )
    h = History(first, b)
    h.add(first, "assignment", 0)
    end = h.add(first, "release", 4, "abandon")
    start = h.add(b, "assignment", 4, "retry", (end,))
    assert "missing_release" in h.replay().gaps
    h.add(b, "release", 9)
    result = h.replay()
    assert not result.gaps
    assert [(a.owner, a.start.at_ms, a.release.at_ms) for a in result.assignments] == [
        (first, 0, 4),
        (b, 4, 9),
    ]
    assert result.handoffs[0].receipt == start
    assert result.handoffs[0].boundary == end


def test_wait_precedence_suspend_resume_and_review_without_checkout():
    h = History(review.model_copy(update={"parent": None}))
    for k, t, op in [
        ("assignment", 0, None),
        ("occupancy_start", 0, "s1"),
        ("idle_start", 1, "wait"),
        ("engagement_start", 2, "work"),
        ("engagement_end", 3, "work"),
        ("idle_end", 4, "wait"),
        ("occupancy_end", 4, "s1"),
        ("occupancy_start", 7, "s2"),
        ("ci_start", 7, "job"),
        ("ci_end", 9, "job"),
        ("occupancy_end", 9, "s2"),
        ("release", 9, None),
    ]:
        h.add(review, k, t, op)
    result = h.replay()
    assert not result.gaps and result.assignments[0].owner.workspace is None
    assert [(i.start_ms, i.end_ms, i.kind) for i in result.intervals] == [
        (0, 1, "unclassified"),
        (1, 2, "idle"),
        (2, 3, "engagement"),
        (3, 4, "idle"),
        (7, 9, "unclassified"),
    ]


@pytest.mark.parametrize(
    "change",
    [
        dict(actor="other"),
        dict(attempt="other"),
        dict(plan="e" * 64),
        dict(at_ms=101),
        dict(clock="other"),
        dict(precision="s"),
        dict(previous="e" * 64),
        dict(sequence=7),
        dict(scope=scope),
        dict(producer="unknown"),
    ],
)
def test_invalid_stream(change):
    h = History(first)
    h.add(first, "assignment", 0, **change)
    h.add(first, "release", 5)
    assert h.replay().gaps
    assert not h.replay().intervals


def test_plan_and_fact_must_be_authorized():
    h = History(first)
    assert "missing_checkpoint" in h.replay().gaps
    h.add(first, "assignment", 0)
    h.allowed.remove(encode_record(h.rows[0]))
    assert "unauthorized" in h.replay().gaps
    h.allowed.clear()
    assert "unauthorized" in h.replay().gaps


def test_missing_receipt_and_wrong_retry():
    b = review.model_copy(update={"predecessors": ("a",)})
    h = History(first, b)
    h.add(first, "assignment", 0)
    h.add(first, "release", 1)
    h.add(b, "assignment", 2)
    h.add(b, "release", 4)
    assert "missing_handoff" in h.replay().gaps
    assert not h.replay().handoffs
    h = History(first)
    h.add(first, "assignment", 0, "retry")
    h.add(first, "release", 1)
    assert "invalid_retry" in h.replay().gaps


def test_exclusive_actor_conflict_preserves_one_parent_union():
    b = review.model_copy(update={"actor": "one"})
    h = History(first, b)
    h.add(first, "assignment", 0)
    h.add(b, "assignment", 0)
    h.add(b, "release", 5)
    h.add(first, "release", 5)
    assert "exclusive_conflict" in h.replay().gaps
    assert len(h.replay().intervals) == 1


@pytest.mark.parametrize(
    "events",
    [
        [("assignment", 0), ("assignment", 1), ("release", 4)],
        [("assignment", 0), ("idle_start", 1), ("release", 4)],
        [("assignment", 0), ("engagement_end", 1), ("release", 4)],
        [("assignment", 0), ("release", 4), ("idle_start", 5), ("idle_end", 6)],
        [
            ("assignment", 0),
            ("occupancy_start", 0),
            ("occupancy_end", 1),
            ("engagement_start", 2),
            ("engagement_end", 3),
            ("release", 4),
        ],
        [
            ("assignment", 0),
            ("occupancy_start", 0),
            ("occupancy_start", 1),
            ("release", 4),
        ],
        [("assignment", 5), ("release", 4)],
        [("release", 5)],
    ],
)
def test_invalid_transitions(events):
    h = History(first)
    for kind, t in events:
        h.add(first, kind, t, "op")
    assert h.replay().gaps
    assert not h.replay().intervals


@pytest.mark.parametrize("group", [None, "wave"])
def test_parallel_successor_requires_pinned_overlap(group):
    a = first.model_copy(update={"parallel_group": group})
    b = review.model_copy(update={"parallel_group": group, "predecessors": ("a",)})
    h = History(a, b)
    h.add(a, "pickup", 0, assignment=None, actor=None)
    edge = h.add(a, "assignment", 1)
    h.add(b, "assignment", 2, causes=(edge,))
    h.add(b, "release", 5)
    h.add(a, "release", 6)
    result = h.replay()
    assert sum(i.end_ms - i.start_ms for i in result.intervals) == 8
    assert result.gaps == (() if group else ("unauthorized_overlap",))
    assert bool(result.handoffs) == bool(group)


def test_assignment_parent_cycle_and_unknown_cause():
    h = History(first.model_copy(update={"parent": "b"}), review)
    for owner in (first, review):
        h.add(owner, "assignment", 0)
        h.add(owner, "release", 0)
    assert "invalid_parent" in h.replay().gaps
    h = History(first)
    h.add(first, "assignment", 0, causes=("unknown",))
    h.add(first, "release", 1)
    assert h.replay().gaps


def test_conflicting_replay_and_bad_pin():
    h = History(first)
    h.add(first, "assignment", 0)
    h.add(first, "release", 1)
    shifted = h.rows[-1].model_copy(update={"at_ms": 2})
    assert "identity_conflict" in roster(h.plan, [*h.rows, shifted], authority=h).gaps
    h.checkpoint = lambda *args: b"bad"
    assert h.replay().gaps


def test_unrelated_assignment_does_not_inherit_engagement():
    a = first.model_copy(update={"exclusive": False})
    b = review.model_copy(update={"actor": "one", "exclusive": False})
    h = History(a, b)
    h.add(a, "assignment", 0)
    h.add(b, "assignment", 0)
    h.add(a, "engagement_start", 0, "work")
    h.add(a, "engagement_end", 1, "work")
    h.add(a, "release", 1)
    h.add(b, "release", 1)
    assert h.replay().intervals[0].assignments == ("a",)


def test_same_tick_across_producers_requires_causality():
    h = History(first)
    h.plan = h.plan.model_copy(update={"producers": ("host", "agent")})
    h.allowed.add(encode_record(h.plan))
    h.add(first, "pickup", 0, actor=None, assignment=None)
    start = h.add(first, "assignment", 0)
    host_head = h.head

    def checkpoint(plan, producer):
        host = producer == "host"
        return encode_record(
            Checkpoint(
                scope=scope,
                plan=h.plan.revision,
                cycle="cycle",
                producer=producer,
                sequence=2 if host else 1,
                head=host_head if host else h.head,
                cutoff_ms=1,
            )
        )

    h.checkpoint = checkpoint
    for causes in ((), (start,)):
        h.add(
            first,
            "release",
            0,
            causes=causes,
            producer="agent",
            sequence=1,
            previous=None,
        )
        result = h.replay()
        assert bool(result.gaps) != bool(causes)
        assert not result.intervals
        h.rows.pop()


def test_child_scope_cannot_enroll_ancestor():
    h = History(review)
    h.plan = h.plan.model_copy(update={"scope": scope.model_copy(update={"story": 2})})
    h.allowed.add(encode_record(h.plan))
    assert "scope_mismatch" in h.replay().gaps


def test_isolated_successor_merge_keeps_both_workspaces_and_source_events():
    successor = review.model_copy(
        update={
            "workspace": "integration",
            "predecessors": ("a",),
            "role": "integrator",
        }
    )
    h = History(first, successor)
    h.add(first, "assignment", 0)
    end = h.add(first, "release", 4)
    start = h.add(successor, "assignment", 5, causes=(end,))
    h.add(successor, "merge", 6, "merge1", (start,))
    h.add(successor, "release", 7)
    result = h.replay()
    assert not result.gaps
    assert [
        (e.predecessor, e.successor, e.boundary, e.receipt) for e in result.handoffs
    ] == [("a", "b", end, start)]
    assert [w.owner.workspace for w in result.assignments] == ["branch", "integration"]


def test_late_release_preserves_time_after_unrelated_newer_record():
    h = History(first)
    h.add(first, "assignment", 1)
    h.add(first, "verification", 12, actor=None, assignment=None)
    h.add(first, "release", 8)
    result = h.replay()
    assert not result.gaps
    assert result.intervals[0].end_ms == 8


def test_suspension_must_follow_producer_order():
    h = History(first)
    h.add(first, "assignment", 0)
    h.add(first, "occupancy_start", 6, "b")
    h.add(first, "occupancy_end", 7, "b")
    h.add(first, "occupancy_start", 2, "a")
    h.add(first, "occupancy_end", 3, "a")
    h.add(first, "release", 8)
    assert h.replay().gaps


def test_unknown_worker_transition_cannot_silently_extend_occupancy():
    h = History(first)
    h.add(first, "assignment", 0)
    h.add(first, "suspend", 1)
    h.add(first, "release", 6)
    assert h.replay().gaps


def test_duplicate_predecessor_cannot_duplicate_receipt():
    successor = review.model_copy(update={"predecessors": ("a", "a")})
    h = History(first, successor)
    h.add(first, "assignment", 0)
    end = h.add(first, "release", 1)
    h.add(successor, "assignment", 2, causes=(end,))
    h.add(successor, "release", 3)
    assert h.replay().gaps
    assert not h.replay().handoffs


@pytest.mark.parametrize(
    "change", [dict(story=1), dict(role="reviewer"), dict(attempt=first.attempt)]
)
def test_abandon_cannot_discharge_an_unrelated_dependency(change):
    successor = first.model_copy(
        update=dict(assignment="b", actor="two", attempt="try2", predecessors=("a",))
    ).model_copy(update=change)
    h = History(first, successor)
    h.add(first, "assignment", 0)
    release = h.add(first, "release", 4, "abandon")
    h.add(successor, "assignment", 5, "retry", (release,))
    h.add(successor, "release", 9)
    result = h.replay()
    assert "invalid_retry" in result.gaps
    assert not result.handoffs

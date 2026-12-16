"""Project admitted metrics v2 evidence onto a single selected membership.

The caller authenticates chains, checkpoint coverage and designated routes, and
passes any unresolved inventory gaps. Facts already retain precision and carry
once-truncated UTC ms. Contributions are authorized, clock-normalized slices
from the roster/allocator. Supply raw actor pairs OR their normalized slices.
With a roster keyed by plan revision, supply original joined contributions
instead. Validation and exclusive checks precede allocation. Supply only
independently approved Split digests. The allocator propagates coverage gaps.
"""

from collections import defaultdict
from collections.abc import Iterable, Mapping, Set
from dataclasses import dataclass, field
from decimal import ROUND_HALF_EVEN, Context, Decimal
from graphlib import CycleError, TopologicalSorter

from .contract import (
    Basis,
    Contribution,
    Coverage,
    Cycle,
    Fact,
    Measure,
    PlanRevision,
    Scope,
)
from .intervals import Spans, difference, duration, union
from .roster import Roster
from .shared import Split, allocate

_CLOCK = "clock_uncertain"
_PAIR = "incomplete_pair"
_ASSIGNMENT = "assignment_mismatch"
_REVISION = "revision_mismatch"
_SCOPE = "scope_mismatch"
_ACTOR = {"engagement", "idle", "occupancy"}
_PARK = {"ready", "backlog"}
_FLIGHT = {"ci", "tool", "review", "validation"}
_DIAGNOSTICS = {"board", "post_merge"}
_PAIRS = _ACTOR | _PARK | _FLIGHT | _DIAGNOSTICS | {"owner_block"}


@dataclass(frozen=True)
class Reduction:
    cycles: tuple[Cycle, ...]
    cutoff_ms: int
    measures: tuple[Measure, ...]
    intervals: dict[str, Spans]

    def get(self, basis: str, *, view="inclusive", subject=None) -> Measure:
        for m in self.measures:
            if (m.basis, m.view, m.subject) == (basis, view, subject):
                return m
        raise KeyError((basis, view, subject))

    @property
    def actual_ms(self):
        return self.get("actual").verified

    @property
    def effort_ms(self):
        return self.get("effort").verified


def _within(scope: Scope, story: int) -> bool:
    parents = dict(scope.parents)
    while story != scope.story:
        if story not in parents:
            return False
        story = parents[story]
    return True


def _before(a: Fact, b: Fact) -> bool:
    if (a.plan, a.producer) == (b.plan, b.producer):
        return a.sequence < b.sequence and a.at_ms <= b.at_ms
    return a.at_ms < b.at_ms or (a.at_ms == b.at_ms and a.event in b.causes)


def _clock_issues(scope, facts, plans):
    """Compare each observation with the selected scope's own clock."""
    pins = {p.revision: p.clock for p in plans}
    clocks = {
        f.clock for f in facts if f.scope.story == scope.story and f.kind == "pickup"
    }
    return {
        f.event
        for f in facts
        if f.precision not in {"ms", "us", "ns"}
        or (clocks and clocks != {f.clock})
        or f.clock != pins.get(f.plan, f.clock)
    }


def _expected_assignments(scope, plans, windows):
    """A revision superseded before pickup cannot contribute a missing worker."""
    superseded = {p.predecessor: p.effective_ms for p in plans}
    for p in plans:
        if p.cycle not in windows:
            continue
        start, end = windows[p.cycle]
        if p.effective_ms > end or superseded.get(p.revision, end + 1) <= start:
            continue
        tree = p.scope.model_copy(update={"story": scope.story})
        for a in p.assignments:
            if _within(tree, a.story):
                yield p.cycle, a.assignment


def _validate_plans(scope, evidence, plans):
    if not plans and any(
        x.scope.model_copy(update={"story": scope.story}) != scope for x in evidence
    ):
        return _SCOPE
    if len({p.revision for p in plans}) != len(plans):
        return _REVISION
    revisions = {}
    for p in sorted(plans, key=lambda p: p.effective_ms):
        prev = revisions.get(p.cycle, [])
        if not prev and p.predecessor is not None:
            return _REVISION
        if (p.scope.project, p.scope.root) != (scope.project, scope.root) or (
            prev
            and (
                p.predecessor != prev[-1].revision
                or p.effective_ms <= prev[-1].effective_ms
            )
        ):
            return _REVISION
        revisions.setdefault(p.cycle, []).append(p)
    if (
        plans
        and max(plans, key=lambda p: p.effective_ms).scope.model_copy(
            update={"story": scope.story}
        )
        != scope
    ):
        return _REVISION
    pins = {}
    for x in evidence:
        if not plans:
            if pins.setdefault(x.cycle, x.plan) != x.plan:
                return "plan_mismatch"
            continue
        at = x.at_ms if isinstance(x, Fact) else x.start_ms
        active = [p for p in revisions.get(x.cycle, []) if p.effective_ms <= at]
        if not active or active[-1].revision != x.plan:
            return "inactive_plan"
        plan = active[-1]
        if x.scope.model_copy(update={"story": plan.scope.story}) != plan.scope:
            return _SCOPE
        if isinstance(x, Fact):
            if x.producer not in plan.producers or (
                x.route and x.route not in plan.routes
            ):
                return "authority_mismatch"
        elif any(at < p.effective_ms < x.end_ms for p in revisions[x.cycle]):
            return "revision_crossing"
        kind = x.kind.rpartition("_")[0] if isinstance(x, Fact) else x.kind
        if (
            kind not in _ACTOR
            and x.kind not in {"assignment", "release"}
            and x.actor is None
            and x.assignment is None
        ):
            continue
        if not any(
            (x.assignment, x.actor, x.scope.story, x.attempt)
            == (a.assignment, a.actor, a.story, a.attempt)
            for a in plan.assignments
        ):
            return _ASSIGNMENT
    owners = {}
    for x in evidence:
        if x.assignment:
            owner = (x.actor, x.scope.story, x.attempt)
            if owners.setdefault((x.cycle, x.assignment), owner) != owner:
                return "assignment_conflict"
    return None


def _validate_streams(facts):
    # Sequence numbers restart at 1 per producer on every plan revision.
    events = {f.event: f for f in facts}
    if len(events) != len(facts) or len({f.occurrence for f in facts}) != len(facts):
        return "receipt_conflict"
    graph = TopologicalSorter()
    streams = {}
    for f in sorted(facts, key=lambda f: f.sequence):
        previous = streams.get((f.plan, f.producer))
        if previous:
            if not _before(previous, f):
                return "producer_order"
            graph.add(f.event, previous.event)
        streams[f.plan, f.producer] = f
        if any(c not in events or not _before(events[c], f) for c in f.causes):
            return "invalid_cause"
        graph.add(f.event, *f.causes)
    try:
        graph.prepare()
    except CycleError:
        return "causal_cycle"
    return None


def _exclusive_conflict(scope, plans, rows, facts):
    """Identify ownership conflicts before discarding siblings from a child view."""
    exclusive = {
        (p.revision, a.assignment) for p in plans for a in p.assignments if a.exclusive
    }
    if not exclusive:
        return False
    claims = defaultdict(list)
    for row in rows:
        if row.kind == "engagement":
            claims[row.actor].append((row.start_ms, row.end_ms, row))
    starts = {
        (f.cycle, f.scope.story, f.operation): f
        for f in facts
        if f.kind == "engagement_start"
    }
    for f in facts:
        if f.kind == "engagement_end":
            a = starts.get((f.cycle, f.scope.story, f.operation))
            if a:
                claims[a.actor].append((a.at_ms, f.at_ms, a))
    for spans in claims.values():
        active = []
        for start, end, x in sorted(spans, key=lambda item: item[0]):
            if start == end:
                continue
            active = [(until, y) for until, y in active if until > start]
            for _, y in active:
                if x.assignment == y.assignment:
                    continue
                if (
                    (x.plan, x.assignment) in exclusive
                    or (y.plan, y.assignment) in exclusive
                ) and (_within(scope, x.scope.story) or _within(scope, y.scope.story)):
                    return True
            active.append((end, x))
    return False


def _cycles(scope, facts):
    """Only a measured story's own notification receipt closes its window."""
    groups = defaultdict(lambda: defaultdict(list))
    ack = "channel_ack" if scope.story == scope.root else "handoff_ack"
    for f in facts:
        if f.scope.story == scope.story and f.kind in {
            "pickup",
            ack,
            "reopen",
            "notification",
        }:
            groups[f.cycle][f.kind].append(f)
    ordered = []
    for key, g in groups.items():
        if len(g["pickup"]) > 1 or len(g[ack]) > 1:
            return (), "ambiguous_boundary"
        start = next(iter(g["pickup"]), None)
        end = next(iter(g[ack]), None)
        if end:
            notes = [
                f
                for f in g["notification"]
                if f.operation
                and (f.operation, f.route, f.attempt)
                == (end.operation, end.route, end.attempt)
                and f.event in end.causes
                and (not start or _before(start, f))
                and _before(f, end)
            ]
            if len(notes) != 1:
                return (), "invalid_ack"
        if not start:
            return (
                (Cycle(cycle=key, ack_ms=end.at_ms if end else None),)
                if len(groups) == 1
                else ()
            ), "missing_boundary"
        ordered.append((start, end, g["reopen"]))
    cycles = []
    previous = None
    # A pickup following a reopen cannot be the initial cycle even at a tie.
    for start, end, reopens in sorted(
        ordered, key=lambda item: (item[0].at_ms, bool(item[2]))
    ):
        if previous is None:
            if reopens:
                return (), "unmatched_reopen"
        elif (
            len(reopens) != 1
            or not _before(previous, reopens[0])
            or not _before(reopens[0], start)
        ):
            return (), "invalid_reopen"
        cycles.append(
            Cycle(
                cycle=start.cycle,
                pickup_ms=start.at_ms,
                ack_ms=end.at_ms if end else None,
            )
        )
        if not end:
            return tuple(cycles), "missing_boundary"
        previous = end
    return tuple(cycles), None if cycles else "missing_boundary"


@dataclass
class _Projection:
    scope: Scope
    cutoff: int
    intervals: dict[str, Spans] = field(default_factory=dict)
    measures: list[Measure] = field(default_factory=list)
    timing: set[str] = field(default_factory=set)
    effort: set[str] = field(default_factory=set)
    windows: dict = field(default_factory=dict)
    spans: dict = field(default_factory=lambda: defaultdict(list))
    actors: list = field(default_factory=list)
    engaged: set = field(default_factory=set)
    issues: dict = field(default_factory=lambda: defaultdict(set))
    uncertain: set = field(default_factory=set)

    def emit(
        self, basis, value, gaps=(), *, subject=None, view="inclusive", partial=False
    ):
        b = Basis(basis)
        if not gaps and value is None:
            gaps = ("missing_evidence",)
        coverage = Coverage.COMPLETE
        if gaps:
            coverage = (
                Coverage.PARTIAL if partial or value is not None else Coverage.UNKNOWN
            )
        self.measures.append(
            Measure(
                basis=b,
                unit=b.unit,
                view=view,
                subject=subject,
                cutoff_ms=self.cutoff,
                coverage=coverage,
                reasons=tuple(sorted(gaps)),
                observed=value if gaps else None,
                verified=None if gaps else value,
            )
        )

    def contains(self, cycle, a, b):
        window = self.windows.get(cycle)
        if window and window[0] <= a <= b <= window[1]:
            return True
        self.timing.add("outside_cycle")
        self.effort.add("outside_cycle")
        return False

    def collect(self, facts, rows):
        pairs = defaultdict(dict)
        grants = defaultdict(list)
        invalid = set()
        for f in facts:
            own = f.scope.story == self.scope.story
            if not own and f.kind in {"pickup", "handoff_ack"}:
                if f.event in self.uncertain:
                    self.timing.add(_CLOCK)
                else:
                    self.contains(f.cycle, f.at_ms, f.at_ms)
            if own and f.kind == "approval_grant":
                grants[f.operation].append(f)
            kind, _, side = f.kind.rpartition("_")
            if kind not in _PAIRS or (not own and kind not in _ACTOR | _FLIGHT):
                continue
            key = (kind, f.scope.story, f.cycle, f.operation)
            if not f.operation or side in pairs[key]:
                invalid.add(key)
            pairs[key][side] = f
        for op, events in sorted(grants.items(), key=lambda pair: pair[0] or ""):
            f = events[0]
            if any(e.event in self.uncertain for e in events):
                self.emit("approval", None, (_CLOCK,), subject=op)
                continue
            if (
                not op
                or len(events) != 1
                or f.cycle not in self.windows
                or f.at_ms > self.windows[f.cycle][1]
            ):
                self.emit("approval", None, ("invalid_grant",), subject=op)
                continue
            end = self.windows[f.cycle][1]
            self.intervals["approval:" + op] = ((f.at_ms, end),)
            self.emit("approval", end - f.at_ms, subject=op)
        for key, pair in pairs.items():
            kind, story, cycle, operation = key
            a, b = pair.get("start"), pair.get("end")
            uncertain = any(e.event in self.uncertain for e in pair.values())
            if (
                uncertain
                or key in invalid
                or not a
                or not b
                or not _before(a, b)
                or a.attempt != b.attempt
                or (
                    kind in _ACTOR
                    and (a.actor, a.assignment) != (b.actor, b.assignment)
                )
            ):
                reason = _CLOCK if uncertain else _PAIR
                self.issues[kind].add(reason)
                if kind not in _DIAGNOSTICS and kind not in {"idle", "occupancy"}:
                    self.timing.add(reason)
                if kind in _ACTOR:
                    self.effort.add(reason)
                continue
            span = (a.at_ms, b.at_ms)
            if kind in _PARK | {"owner_block"}:
                if cycle not in self.windows:
                    self.timing.add("outside_cycle")
                    continue
                window = self.windows[cycle]
                span = (max(span[0], window[0]), min(span[1], window[1]))
                if span[1] < span[0]:
                    continue
            elif kind not in _DIAGNOSTICS and not self.contains(cycle, *span):
                continue
            if kind in _ACTOR:
                if kind == "engagement":
                    self.engaged.add((cycle, a.assignment))
                self.actors.append((kind, story, a.actor, span, False, a.assignment))
            else:
                self.spans[kind].append(span)
        for x in rows:
            if x.kind in _FLIGHT and self.contains(x.cycle, x.start_ms, x.end_ms):
                self.spans[x.kind].append((x.start_ms, x.end_ms))
            if x.kind in _ACTOR and self.contains(x.cycle, x.start_ms, x.end_ms):
                if x.kind == "engagement":
                    self.engaged.add((x.cycle, x.assignment))
                self.actors.append(
                    (
                        x.kind,
                        x.scope.story,
                        x.actor,
                        (x.start_ms, x.end_ms),
                        bool(x.consumers),
                        x.assignment,
                    )
                )

    def delivery(self, cycles, plans):
        if set(_expected_assignments(self.scope, plans, self.windows)) - self.engaged:
            self.effort.add("missing_assignment")
        w = union(self.windows.values())
        gross = ((cycles[0].pickup_ms, self.windows[cycles[-1].cycle][1]),)
        self.intervals.update(gross=gross, closed_gap=difference(gross, w), cycles=w)
        for name in ("gross", "closed_gap"):
            self.emit(name, duration(self.intervals[name]))
        for name in sorted(self.spans.keys() | self.issues.keys()):
            self.intervals[name] = union(self.spans[name])
            if name in _DIAGNOSTICS | {"ci", "tool", "review"}:
                value = duration(self.intervals[name]) if self.spans[name] else None
                self.emit(name, value, self.issues[name], partial=True)
        p = union(self.spans["backlog"] + self.spans["ready"])
        flight = union(
            [s for k in _FLIGHT for s in self.spans[k]]
            + [s for k, _, _, s, _, _ in self.actors if k == "engagement"]
        )
        if difference(p, flight) != p:
            self.timing.add("parking_conflict")
        u = difference(self.spans["owner_block"], p + flight)
        if (p or u) and self.effort:
            # Missing activity could overlap a claimed exclusion.
            self.timing.add("incomplete_activity")
        self.intervals.update(
            parked=p, user_only=u, actual=difference(w, p + u), in_flight=flight
        )
        # With incomplete evidence, only bounded work is known to be
        # delivery. Other valid owner blocks remain observable only if
        # the missing pair itself is an owner block, with intact P and F.
        owner_only = self.timing == {_PAIR} and {
            k for k, v in self.issues.items() if v
        } == {"owner_block"}
        observed = {
            "actual": duration(flight) or None,
            "parked": duration(difference(p, flight)) or None,
            "user_only": duration(u) if owner_only and u else None,
        }
        for name in ("parked", "user_only", "actual"):
            self.emit(
                name,
                observed[name] if self.timing else duration(self.intervals[name]),
                self.timing,
                partial=True,
            )

    def workers(self, conflict):
        lanes = defaultdict(lambda: defaultdict(list))
        for kind, story, actor, span, shared, assignment in self.actors:
            if not actor:
                self.effort.add("missing_actor")
                continue
            lanes[actor][kind].append(span)
        if conflict and self.scope.story != self.scope.root:
            self.effort.add("exclusive_conflict")
        totals = defaultdict(int)
        for actor, lane in sorted(lanes.items()):
            active = union(lane["engagement"])
            occupied = union(lane["occupancy"])
            idle = difference(lane["idle"], active)
            self.intervals["engagement:" + actor] = active
            if not lane["occupancy"]:
                continue
            if difference(active + idle, occupied):
                self.effort.add("outside_occupancy")
            for kind, spans in [
                ("occupancy", occupied),
                ("idle", idle),
                ("unclassified", difference(occupied, active + idle)),
            ]:
                self.intervals[kind + ":" + actor] = spans
                totals[kind] += duration(spans)
        for actor, lane in sorted(lanes.items()):
            value = (
                duration(self.intervals["engagement:" + actor])
                if lane["engagement"]
                else None
            )
            self.emit("effort", value, self.effort, subject=actor)
        for kind, value in totals.items():
            self.emit(kind, value, self.effort)
        for view in ("direct", "shared", "descendant"):
            gaps = self.effort | ({"exclusive_conflict"} if conflict else set())
            self.emit("effort", self._view_effort(view), gaps, view=view)
        active = [
            self.intervals["engagement:" + actor]
            for actor, lane in lanes.items()
            if lane["engagement"]
        ]
        effort = sum(map(duration, active)) if active else None
        self.emit("effort", effort, self.effort)
        wall = union(s for spans in active for s in spans)

        self.intervals["engaged_wall"] = wall
        self.emit("engaged_wall", duration(wall) if active else None, self.effort)
        self.emit("overlap", effort - duration(wall) if active else None, self.effort)
        actual = duration(self.intervals["actual"])
        ratio = None
        if actual and effort is not None and not self.timing and not self.effort:
            ctx = Context(prec=40, rounding=ROUND_HALF_EVEN)
            ratio = (
                format(
                    ctx.quantize(
                        ctx.divide(Decimal(effort), Decimal(actual)), Decimal("1e-18")
                    ),
                    "f",
                )
                .rstrip("0")
                .rstrip(".")
            )
        self.emit("concurrency", ratio)

    def _view_effort(self, view):
        selected = defaultdict(list)
        for kind, story, actor, span, shared, _ in self.actors:
            if kind != "engagement" or not actor:
                continue
            own = story == self.scope.story
            if (
                (view == "direct" and own)
                or (view == "shared" and own and shared)
                or (view == "descendant" and not own)
            ):
                selected[actor].append(span)
        effort = (
            sum(duration(union(spans)) for spans in selected.values())
            if selected
            else None
        )
        return effort


def reduce_scope(
    scope: Scope,
    facts: Iterable[Fact],
    contributions: Iterable[Contribution],
    *,
    plans: Iterable[PlanRevision] = (),
    timing_gaps: Iterable[str] = (),
    effort_gaps: Iterable[str] = (),
    roster: Mapping[str, Roster] | None = None,
    splits: Iterable[Split] = (),
    approved: Set[str] = frozenset(),
    preview: bool = False,
) -> Reduction:
    scope = Scope.model_validate(scope)
    facts = tuple(sorted(set(facts), key=lambda f: (f.event, f.model_dump_json())))
    rows = tuple(
        sorted(set(contributions), key=lambda x: (x.occurrence, x.model_dump_json()))
    )
    plans = tuple(plans)
    uncertain = _clock_issues(scope, facts, plans)
    error = _validate_plans(scope, (*facts, *rows), plans)
    if not error and any(
        f.scope.story == scope.story
        and f.kind in {"pickup", "notification", "channel_ack", "handoff_ack", "reopen"}
        and f.event in uncertain
        for f in facts
    ):
        error = (
            "authority_mismatch"
            if plans
            and any(
                f.clock != p.clock for f in facts for p in plans if p.revision == f.plan
            )
            else _CLOCK
        )
    error = error or _validate_streams(facts)
    conflict = not error and _exclusive_conflict(scope, plans, rows, facts)
    duplicate = len({x.occurrence for x in rows}) != len(rows)
    if roster is not None:
        allocation = allocate(plans, roster, rows, splits=splits, approved=approved)
        rows = allocation.slices
        duplicate = False  # originals already resolved before partitioning
        effort_gaps = (*effort_gaps, *allocation.gaps.get(scope.story, ()))
        timing_gaps = (*timing_gaps, *allocation.timing_gaps)
    facts = tuple(
        f
        for f in facts
        if _within(f.scope.model_copy(update={"story": scope.story}), f.scope.story)
    )
    rows = tuple(
        x
        for x in rows
        if _within(x.scope.model_copy(update={"story": scope.story}), x.scope.story)
    )
    cutoff = max([0, *(x.at_ms for x in facts), *(x.end_ms for x in rows)])
    out = _Projection(scope, cutoff, timing=set(timing_gaps), effort=set(effort_gaps))
    out.uncertain = uncertain
    cycles, error = ((), error) if error else _cycles(scope, facts)
    if preview:
        # Use the current observation cut for diagnostics only. Never create
        # an acknowledgment or expose interim numerical results as delivery.
        if (
            error != "missing_boundary"
            or not cycles
            or cycles[-1].pickup_ms is None
            or cycles[-1].ack_ms is not None
            or {c.cycle for c in cycles} != {p.cycle for p in plans}
        ):
            raise ValueError("preview requires a single final open cycle")
        error = None
    if error:
        for name in (
            "gross",
            "closed_gap",
            "parked",
            "user_only",
            "actual",
            "effort",
            "engaged_wall",
            "overlap",
            "concurrency",
        ):
            out.emit(name, None, (error,), partial=bool(facts))
    else:
        out.windows = {
            c.cycle: (c.pickup_ms, c.ack_ms if c.ack_ms is not None else cutoff)
            for c in cycles
        }
        if duplicate:
            out.effort.add("receipt_conflict")
            out.timing.add("receipt_conflict")
            rows = ()
        out.collect(facts, rows)
        out.delivery(cycles, plans)
        out.workers(conflict)
    if preview:
        redacted = tuple(
            m.model_copy(
                update=dict(
                    coverage=Coverage.UNKNOWN,
                    verified=None,
                    observed=None,
                    reasons=m.reasons or ("pending_ack",),
                )
            )
            for m in out.measures
        )
        return Reduction(cycles, cutoff, redacted, {})
    return Reduction(cycles, cutoff, tuple(out.measures), out.intervals)

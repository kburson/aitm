"""Dispatch and attribution for one enrolled cycle.

Plan template (PlanRevision): list each assignment with story, actor, role
(including reviewers), attempt, workspace if applicable, phase, ordered
predecessor IDs and permitted parallel_group. Use exclusive=False for shared
work. Set gates to shared validation and integration points, integration_owner
to an enrolled actor. That actor coordinates the shared_tests and review
gates unless dedicated reviewer or test assignments are listed. The host may
pin alternative gate names. An empty predecessor list permits initial dispatch.

Supply all pins through the observation cutoff from independent host storage.
The digest covers canonical encode_record(plan) bytes. Pickup, acceptance
times, author and change reason are trusted host metadata, never worker input.
Restate unchanged assignments verbatim, including completed predecessors.
Use independently authorized boundary facts. For classification provide
verified assignment histories, handoffs and intervals through the current
revision, retaining original plans and producers. The single-revision #1203
reader alone cannot establish a cross-revision receipt. Release assignments
before a revision boundary and dispatch fresh IDs for continuing work. Spans
crossing the boundary stay held. Never clear gaps. Activity is the roster's
observed interval stream, optionally with diagnostic
lanes. Eligibility concerns direct attribution only, never numeric effort.
"""

from collections.abc import Iterable
from graphlib import CycleError, TopologicalSorter
from hashlib import sha256
from itertools import combinations
from typing import Annotated

from pydantic import Field

from .codec import encode_record
from .contract import (
    Assignment,
    Decision,
    Digest,
    Fact,
    Nat,
    PlanRevision,
    Record,
    Ref,
    Story,
)
from .roster import Interval, Roster, valid_retry


class Pin(Record):
    plan: PlanRevision
    digest: Digest
    accepted_ms: Nat
    shared_tests: Ref = "shared_tests"
    review: Ref = "review"
    actor: Ref | None = None
    reason: Ref | None = None


class Strategy(Record):
    pickup_ms: Nat
    revisions: Annotated[tuple[Pin, ...], Field(min_length=1)]


class Drift(Record):
    assignment: Ref
    actor: Ref
    reason: Ref
    revision: Digest


class Discrepancy(Record):
    modes: tuple[Ref, ...]
    drift: tuple[Drift, ...]
    eligible: tuple[Ref, ...]
    unknown_stories: tuple[Story, ...]


def _descendants(p: PlanRevision) -> set[int]:
    parents = dict(p.scope.parents)
    selected = set()
    for story in parents:
        current = story
        while current != p.scope.story and current in parents:
            current = parents[current]
        if current == p.scope.story and story != current:
            selected.add(story)
    return selected


def _validate(strategy: Strategy) -> str | None:
    previous = None
    seen = set()
    owners = {}
    for pin in strategy.revisions:
        p = pin.plan
        if pin.digest != sha256(encode_record(p)).hexdigest():
            return "untrusted_plan"
        if pin.accepted_ms > p.effective_ms or p.revision in seen:
            return "invalid_revision"
        if previous is None:
            if (
                p.predecessor
                or p.effective_ms > strategy.pickup_ms
                or pin.accepted_ms >= strategy.pickup_ms
            ):
                return "late_plan"
        elif (
            not pin.actor
            or not pin.reason
            or p.predecessor != previous.revision
            or p.effective_ms <= previous.effective_ms
            or p.cycle != previous.cycle
            or p.clock != previous.clock
            or (p.scope.project, p.scope.root, p.scope.story)
            != (previous.scope.project, previous.scope.root, previous.scope.story)
        ):
            return "invalid_change"
        seen.add(p.revision)
        previous = p
        if (
            pin.shared_tests == pin.review
            or not {pin.shared_tests, pin.review}.issubset(p.gates)
            or p.integration_owner not in {a.actor for a in p.assignments}
        ):
            return "incomplete_strategy"
        allowed = _descendants(p) | {p.scope.story}
        graph = {a.assignment: a.predecessors for a in p.assignments}
        for a in p.assignments:
            if a.story not in allowed:
                return "outside_scope"
            if owners.setdefault(a.assignment, a) != a:
                return "reused_assignment"
            if not set(a.predecessors) <= graph.keys() or len(
                set(a.predecessors)
            ) != len(a.predecessors):
                return "invalid_dependency"
        try:
            TopologicalSorter(graph).prepare()
        except CycleError:
            return "dependency_cycle"
    return None


def _matches(p: PlanRevision, owner: Assignment, f: Fact) -> bool:
    return (
        f.plan == p.revision
        and f.scope == p.scope.model_copy(update={"story": owner.story})
        and f.cycle == p.cycle
        and f.clock == p.clock
        and f.producer in p.producers
        and (not f.route or f.route in p.routes)
        and f.precision in {"ms", "us", "ns"}
        and (f.assignment, f.actor, f.attempt)
        == (owner.assignment, owner.actor, owner.attempt)
    )


def _effective(strategy: Strategy, f: Fact) -> PlanRevision | None:
    return next(
        (
            pin.plan
            for pin in reversed(strategy.revisions)
            if pin.plan.effective_ms <= f.at_ms
        ),
        None,
    )


def _ordered(a: Fact, b: Fact) -> bool:
    if a.clock != b.clock or {a.precision, b.precision} - {"ms", "us", "ns"}:
        return False
    # Producer sequence restarts in each independently checkpointed revision.
    if a.plan == b.plan and a.producer == b.producer:
        return a.sequence < b.sequence and a.at_ms <= b.at_ms
    return a.at_ms < b.at_ms or (a.at_ms == b.at_ms and a.event in b.causes)


def _dispatch(strategy, dispatch, predecessors):
    p = _effective(strategy, dispatch)
    if not p:
        return "invalid_dispatch"
    owners = {a.assignment: a for a in p.assignments}
    owner = owners.get(dispatch.assignment)
    if (
        not owner
        or dispatch.kind != "assignment"
        or not _matches(p, owner, dispatch)
        or dispatch.at_ms < max(strategy.pickup_ms, p.effective_ms)
    ):
        return "invalid_dispatch"
    if owner.role == "dev" and not owner.workspace:
        return "missing_workspace"
    retry = False
    for key in owner.predecessors:
        prior = owners[key]
        named = [
            f
            for f in predecessors
            if f.assignment == key and f.event in dispatch.causes
        ]
        if len(named) != 1:
            return "missing_handoff"
        edge = named[0]
        original = _effective(strategy, edge)
        if (
            not original
            or prior not in original.assignments
            or not _matches(original, prior, edge)
            or edge.at_ms < strategy.pickup_ms
            or not _ordered(edge, dispatch)
        ):
            return "invalid_handoff"
        if edge.kind == "release":
            if edge.operation == "abandon":
                if not valid_retry(prior, owner):
                    return "invalid_retry"
                retry = True
        elif not (
            edge.kind == "assignment"
            and prior.parallel_group
            and prior.parallel_group == owner.parallel_group
        ):
            return "unfinished_dependency"
    if retry != (dispatch.operation == "retry"):
        return "invalid_retry"
    return None


def admit(plan: Strategy, dispatch: Fact, predecessors: Iterable[Fact]) -> Decision:
    """Check proposed assignment against authorized predecessor boundaries."""
    reason = _validate(plan) or _dispatch(plan, dispatch, tuple(predecessors))
    return Decision(admitted=not reason, reasons=(reason,) if reason else ())


def classify(
    plan: Strategy, roster: Roster, activity: Iterable[Interval]
) -> Discrepancy:
    """Compare one current revision to its effective assignments and activity."""
    p = plan.revisions[-1].plan
    invalid = _validate(plan)
    modes = set()
    issues = set()
    declared = {a.assignment: a for a in p.assignments}
    observed = {w.owner.assignment: w for w in roster.assignments}
    lanes = {i for i in activity if i.kind == "engagement"}
    evidence = {i for i in roster.intervals if i.kind == "engagement"}
    active = {}

    def hold(owner, reason):
        row = observed.get(owner.assignment)
        revision = _effective(plan, row.start) if row else None
        issues.add((owner.assignment, owner.actor, reason, (revision or p).revision))

    extra = lanes - evidence
    for key, owner in declared.items():
        if extra:
            hold(owner, "undeclared_activity")
        if invalid:
            hold(owner, invalid)
        for gap in roster.gaps:
            hold(owner, gap)
        worker = observed.get(key)
        if worker is None:
            hold(owner, "missing_assignment")
            continue
        original = _effective(plan, worker.release)
        if (
            worker.owner != owner
            or not original
            or worker.start.plan != worker.release.plan
            or not _matches(original, owner, worker.release)
            or worker.release.kind != "release"
        ):
            hold(owner, "assignment_mismatch")
        edges = [
            h
            for h in roster.handoffs
            if h.successor == key and h.receipt == worker.start.event
        ]
        boundaries = [
            f
            for h in edges
            if h.predecessor in observed
            for f in (observed[h.predecessor].start, observed[h.predecessor].release)
            if f.event == h.boundary
        ]
        reason = invalid or _dispatch(plan, worker.start, boundaries)
        if reason:
            hold(owner, reason)
        elif worker.start.operation != "retry" and any(
            declared[k].actor != owner.actor for k in owner.predecessors
        ):
            modes.add("staged")
        if not owner.exclusive:
            hold(owner, "shared_work")
            modes.add("shared_batch")
        active[key] = [
            i
            for i in evidence
            if i.actor == owner.actor and key in i.assignments and i.start_ms < i.end_ms
        ]
        if not active[key] or not lanes.issuperset(active[key]):
            hold(owner, "missing_engagement")
    for key in observed.keys() - declared.keys():
        hold(observed[key].owner, "undeclared_assignment")

    for x, y in combinations(declared, 2):
        a, b = declared[x], declared[y]
        if (
            a.actor == b.actor
            and a.workspace
            and a.workspace == b.workspace
            and a.story != b.story
        ):
            if x in active and y in active:
                modes.add("shared_batch")
            hold(a, "shared_work")
            hold(b, "shared_work")
        if x not in active or y not in active:
            continue
        left, right = observed[x], observed[y]
        if any(
            end.at_ms == begin.at_ms
            and not _ordered(end, begin)
            and not _ordered(begin, end)
            for first, last in left.occupancy
            for start, stop in right.occupancy
            for end, begin in ((last, start), (stop, first))
        ):
            hold(a, "ordering_ambiguous")
            hold(b, "ordering_ambiguous")
        overlap = any(
            first.at_ms < stop.at_ms and start.at_ms < last.at_ms
            for first, last in left.occupancy
            for start, stop in right.occupancy
        )
        if overlap and (not a.parallel_group or a.parallel_group != b.parallel_group):
            hold(a, "unauthorized_parallel")
            hold(b, "unauthorized_parallel")
        if not any(
            i.start_ms < j.end_ms and j.start_ms < i.end_ms
            for i in active[x]
            for j in active[y]
        ):
            if _ordered(left.release, right.start) or _ordered(
                right.release, left.start
            ):
                modes.add("sequential")
            continue
        if a.actor == b.actor or (a.workspace and a.workspace == b.workspace):
            modes.add("shared_batch")
            hold(a, "shared_work")
            hold(b, "shared_work")
        elif a.workspace and b.workspace:
            modes.add("isolated_parallel")
    held = {key for key, _, _, _ in issues}
    eligible = tuple(sorted(declared.keys() - held))
    descendants = set().union(*(_descendants(pin.plan) for pin in plan.revisions))
    unknown = (descendants - {declared[k].story for k in eligible}) | {
        declared[k].story
        for k in held
        if k in declared and declared[k].story in descendants
    }
    return Discrepancy(
        modes=tuple(sorted(modes)),
        drift=tuple(
            Drift(assignment=k, actor=a, reason=r, revision=revision)
            for k, a, r, revision in sorted(issues)
        ),
        eligible=eligible,
        unknown_stories=tuple(sorted(unknown)),
    )

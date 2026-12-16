"""Replay one enrolled revision of the v2 journal.

Assignment and release bound occupancy unless explicit occupancy pairs record
suspension and resumption. Use release operation 'abandon' and successor
assignment operation 'retry' for a failed attempt. A successor's causes name
each predecessor release (or start for a pinned parallel overlap). This is
distinct from the story-level handoff_ack. The host supplies the effective
revision and original authorized evidence, including non-worker chain links.
"""

from collections import defaultdict
from collections.abc import Iterable
from dataclasses import dataclass
from graphlib import CycleError, TopologicalSorter
from hashlib import sha256

from .codec import decode_record, encode_record
from .contract import Assignment, Checkpoint, Fact, PlanRevision
from .ports import Authority

type Span = tuple[Fact, Fact]

# Distinguish unbound host events from transitions that require an owner.
_WORKER = {"assignment", "release"} | {
    f"{lane}_{edge}"
    for lane in ("occupancy", "engagement", "idle")
    for edge in ("start", "end")
}
_HOST = {
    "pickup",
    "reopen",
    "approval_request",
    "approval_response",
    "approval_grant",
    "issue_close",
    "merge",
    "notification",
    "verification",
    "handoff_ack",
    "channel_ack",
} | {
    f"{lane}_{edge}"
    for lane in (
        "backlog",
        "ready",
        "owner_block",
        "ci",
        "tool",
        "review",
        "validation",
        "board",
        "post_merge",
    )
    for edge in ("start", "end")
}


@dataclass(frozen=True)
class EffectiveAssignment:
    owner: Assignment
    start: Fact
    release: Fact
    occupancy: tuple[Span, ...]
    engagement: tuple[Span, ...]
    idle: tuple[Span, ...]


@dataclass(frozen=True)
class Handoff:
    predecessor: str
    successor: str
    boundary: str
    receipt: str


@dataclass(frozen=True)
class Interval:
    actor: str
    start_ms: int
    end_ms: int
    kind: str
    assignments: tuple[str, ...]


@dataclass(frozen=True)
class Roster:
    assignments: tuple[EffectiveAssignment, ...] = ()
    gaps: tuple[str, ...] = ()
    handoffs: tuple[Handoff, ...] = ()
    intervals: tuple[Interval, ...] = ()


class _Gap(Exception):
    pass


def _require(condition, reason):
    if not condition:
        raise _Gap(reason)


def _before(a: Fact, b: Fact) -> bool:
    if (a.plan, a.producer) == (b.plan, b.producer):
        return a.sequence < b.sequence and a.at_ms <= b.at_ms
    return a.at_ms < b.at_ms or (a.at_ms == b.at_ms and a.event in b.causes)


def _verify(plan, facts, authority, gaps):
    raw = encode_record(plan)
    parents = dict(plan.scope.parents)

    def selected(story):
        while story != plan.scope.story:
            if story not in parents:
                return False
            story = parents[story]
        return True

    _require(all(selected(a.story) for a in plan.assignments), "scope_mismatch")
    order = TopologicalSorter()
    _require(authority.authorize(raw) is True, "unauthorized")
    events = {}
    occurrences = set()
    chains = defaultdict(list)
    for f in facts:
        if events.get(f.event) == f:
            continue
        _require(
            f.event not in events and f.occurrence not in occurrences,
            "identity_conflict",
        )
        events[f.event] = f
        occurrences.add(f.occurrence)
        _require(
            f.plan == plan.revision
            and f.cycle == plan.cycle
            and f.clock == plan.clock
            and f.precision in {"ms", "us", "ns"}
            and f.at_ms >= plan.effective_ms
            and f.producer in plan.producers
            and (not f.route or f.route in plan.routes)
            and selected(f.scope.story)
            and f.scope.model_copy(update={"story": plan.scope.story}) == plan.scope,
            "scope_mismatch",
        )
        chains[f.producer].append(f)
    for producer in plan.producers:
        chain = sorted(chains[producer], key=lambda f: f.sequence)
        head = None
        for n, f in enumerate(chain, 1):
            _require(
                all(c in events and _before(events[c], f) for c in f.causes),
                "invalid_cause",
            )
            order.add(f.event, *f.causes)
            if n > 1:
                order.add(f.event, chain[n - 2].event)
            encoded = encode_record(f)
            _require(authority.authorize(encoded) is True, "unauthorized")
            _require(f.previous == head and f.sequence == n, "broken_chain")
            head = sha256(encoded).hexdigest()
        pin = authority.checkpoint(raw, producer)
        if pin is None:
            gaps.add("missing_checkpoint")
            continue
        cp = decode_record(pin, Checkpoint)
        _require(
            cp.scope == plan.scope
            and cp.producer == producer
            and cp.cycle == plan.cycle
            and cp.plan == plan.revision
            and cp.head == head
            and cp.sequence == len(chain)
            and all(f.at_ms <= cp.cutoff_ms for f in chain),
            "checkpoint_mismatch",
        )
    # A stable timestamp sort retains producer and causal order on ties.
    return sorted((events[k] for k in order.static_order()), key=lambda f: f.at_ms)


def _pairs(rows, kind):
    opened = {}
    pairs = []
    for f in rows:
        if f.kind == kind + "_start":
            _require(f.operation and f.operation not in opened, "invalid_start")
            opened[f.operation] = f
        elif f.kind == kind + "_end":
            start = opened.get(f.operation)
            _require(start and _before(start, f), "invalid_end")
            pairs.append((start, f))
            opened[f.operation] = None
    _require(not any(opened.values()), "missing_end")
    return tuple(pairs)


def _assignment(owner, rows):
    starts = [f for f in rows if f.kind == "assignment"]
    ends = [f for f in rows if f.kind == "release"]
    _require(len(starts) == 1, "missing_or_duplicate_assignment")
    _require(len(ends) == 1, "missing_release")
    start, end = starts[0], ends[0]
    _require(
        _before(start, end)
        and all(
            _before(start, f) and _before(f, end) for f in rows if f not in (start, end)
        ),
        "outside_assignment",
    )
    occupancy = _pairs(rows, "occupancy") or ((start, end),)
    _require(
        all(
            _before(left[1], right[0]) for left, right in zip(occupancy, occupancy[1:])
        ),
        "overlapping_occupancy",
    )
    active = _pairs(rows, "engagement")
    idle = _pairs(rows, "idle")
    for a, b in (*active, *idle):
        _require(
            any(_before(x, a) and _before(b, y) for x, y in occupancy),
            "outside_occupancy",
        )
    return EffectiveAssignment(owner, start, end, occupancy, active, idle)


def valid_retry(prior: Assignment, successor: Assignment) -> bool:
    """A replacement may change actors, but retries the same story and role."""
    return (
        prior.story == successor.story
        and prior.role == successor.role
        and prior.attempt != successor.attempt
    )


def _handoffs(worker, workers):
    start = worker.start
    edges = []
    retry = False
    predecessors = worker.owner.predecessors
    _require(len(set(predecessors)) == len(predecessors), "duplicate_predecessor")
    for key in predecessors:
        prior = workers.get(key)
        _require(prior and prior != worker, "missing_predecessor")
        boundary = prior.release
        if not _before(boundary, start):
            _require(
                prior.owner.parallel_group
                and prior.owner.parallel_group == worker.owner.parallel_group
                and _before(prior.start, start),
                "unauthorized_overlap",
            )
            boundary = prior.start
        elif boundary.operation == "abandon":
            _require(valid_retry(prior.owner, worker.owner), "invalid_retry")
            retry = True
        _require(boundary.event in start.causes, "missing_handoff")
        edges.append(Handoff(key, worker.owner.assignment, boundary.event, start.event))
    _require(retry == (start.operation == "retry"), "invalid_retry")
    return edges


def _partition(actor, workers, gaps):
    # Sweep half-open endpoints. Retain multiplicity for nested waits or work.
    changes = defaultdict(list)
    for key, w in workers.items():
        for kind in ("occupancy", "engagement", "idle"):
            for a, b in getattr(w, kind):
                changes[a.at_ms].append((kind, key, 1))
                changes[b.at_ms].append((kind, key, -1))
    lanes = defaultdict(lambda: defaultdict(int))
    previous = None
    for at, updates in sorted(changes.items()):
        occupied = lanes["occupancy"]
        if occupied:
            if len(occupied) > 1 and any(workers[k].owner.exclusive for k in occupied):
                gaps.add("exclusive_conflict")
            kind = (
                "engagement"
                if lanes["engagement"]
                else "idle"
                if lanes["idle"]
                else "unclassified"
            )
            contributors = lanes[kind] if kind != "unclassified" else occupied
            yield Interval(actor, previous, at, kind, tuple(sorted(contributors)))
        for lane, key, delta in updates:
            lanes[lane][key] += delta
            if not lanes[lane][key]:
                del lanes[lane][key]
        previous = at


def roster(
    plan: PlanRevision, facts: Iterable[Fact], *, authority: Authority
) -> Roster:
    """Return observed histories. Any gap prevents certification of attribution."""
    gaps = set()
    try:
        ordered = _verify(plan, facts, authority, gaps)
    except _Gap as e:
        return Roster(gaps=(str(e),))
    except ValueError:
        return Roster(gaps=("invalid_record",))
    return _assemble(plan.assignments, ordered, gaps)


def _assemble(assignments, ordered, gaps):
    """Build one cycle after authentication and causal ordering of all revisions."""
    owners = {a.assignment: a for a in assignments}
    rows = defaultdict(list)
    try:
        for f in ordered:
            _require(f.kind in _WORKER or f.kind in _HOST, "unsupported_event")
            if f.kind in _HOST and not (f.actor or f.assignment):
                continue
            owner = owners.get(f.assignment)
            _require(
                owner
                and (owner.actor, owner.attempt, owner.story)
                == (f.actor, f.attempt, f.scope.story),
                "assignment_mismatch",
            )
            rows[f.assignment].append(f)
    except _Gap as e:
        return Roster(gaps=(str(e),))
    except ValueError:
        return Roster(gaps=("invalid_record",))
    try:
        lineage = TopologicalSorter()
        for key, owner in owners.items():
            if owner.parent:
                _require(owner.parent in owners, "invalid_parent")
                lineage.add(key, owner.parent)
        lineage.prepare()
    except (CycleError, _Gap):
        return Roster(gaps=("invalid_parent",))
    workers = {}
    actors = defaultdict(dict)
    for key, owner in owners.items():
        try:
            w = _assignment(owner, rows[key])
            workers[key] = actors[owner.actor][key] = w
        except _Gap as e:
            gaps.add(str(e))
    edges = []
    for worker in workers.values():
        try:
            edges.extend(_handoffs(worker, workers))
        except _Gap as e:
            gaps.add(str(e))
    intervals = tuple(
        i for actor, group in actors.items() for i in _partition(actor, group, gaps)
    )
    return Roster(tuple(workers.values()), tuple(sorted(gaps)), tuple(edges), intervals)

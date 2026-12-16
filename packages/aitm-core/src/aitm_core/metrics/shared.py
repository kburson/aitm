"""Allocate authenticated, occurrence-joined contributions before projection.

The host supplies effective plans and their authenticated rosters, plus independent
approval digests for any partitions. Split.digest identifies bytes, not authority.
Keep the originals for replay. Slices retain their occurrence and assignment as
lineage and must never be submitted as new receipts.
"""

from collections import Counter, defaultdict
from collections.abc import Iterable, Mapping, Set
from dataclasses import dataclass
from hashlib import sha256
from itertools import chain, combinations

import rfc8785

from .contract import Contribution, Nat, PlanRevision, Quantity, Record, Story
from .intervals import difference
from .roster import Roster


class Part(Record):
    story: Story
    start_ms: Nat
    end_ms: Nat
    quantities: tuple[Quantity, ...] = ()


class Split(Record):
    original: Contribution
    parts: tuple[Part, ...]

    def digest(self) -> str:
        return sha256(rfc8785.dumps(self.model_dump(mode="json"))).hexdigest()


@dataclass(frozen=True)
class Allocation:
    slices: tuple[Contribution, ...]
    references: tuple[tuple[str, int], ...]
    duplicates: tuple[str, ...]
    gaps: dict[int, tuple[str, ...]]
    timing_gaps: tuple[str, ...]


def _totals(quantities):
    """Integer ticks avoid Decimal context rounding, even at 38+18 digits."""
    totals = defaultdict(int)
    for q in quantities:
        whole, _, frac = q.value.partition(".")
        totals[q.basis, q.currency, q.price] += int(whole + frac.ljust(18, "0"))
    return dict(totals)


def _owned(row, story, consumers, **kw):
    return row.model_copy(
        update=dict(
            scope=row.scope.model_copy(update={"story": story}),
            consumers=consumers,
            **kw,
        )
    )


def _partition(row, owner, claim):
    if claim.original != row or not claim.parts:
        return ()
    cursor = row.start_ms
    slices = []
    for part in claim.parts:
        if (
            part.story not in (*row.consumers, owner)
            or part.start_ms != cursor
            or part.end_ms <= cursor
        ):
            return ()
        cursor = part.end_ms
        slices.append(
            _owned(
                row,
                part.story,
                row.consumers if part.story == owner else (),
                start_ms=part.start_ms,
                end_ms=cursor,
                quantities=part.quantities,
            )
        )
    if cursor != row.end_ms or _totals(
        chain.from_iterable(p.quantities for p in claim.parts)
    ) != _totals(row.quantities):
        return ()
    return tuple(slices)


def _path(story, parents):
    path = [story]
    while story in parents:
        story = parents[story]
        path.append(story)
    return path


def _supported(row, workers):
    if not row.assignment:
        return True  # actorless host receipts have already passed plan validation
    worker = workers.get((row.plan, row.assignment))
    if not worker or worker.start.plan != row.plan or worker.owner.actor != row.actor:
        return False
    spans = getattr(
        worker, row.kind if row.kind in {"engagement", "idle"} else "occupancy"
    )
    intervals = [(a.at_ms, b.at_ms) for a, b in spans]
    return any(a <= row.start_ms <= b for a, b in intervals) and not difference(
        [(row.start_ms, row.end_ms)], intervals
    )


def _disputed(history):
    """Identify overlapping exclusive occupancies even if only one actor was busy."""
    for a, b in combinations(history.assignments, 2):
        if a.owner.actor != b.owner.actor or not (
            a.owner.exclusive or b.owner.exclusive
        ):
            continue
        if any(
            max(x.at_ms, u.at_ms) < min(y.at_ms, v.at_ms)
            for x, y in a.occupancy
            for u, v in b.occupancy
        ):
            yield a.owner.assignment
            yield b.owner.assignment


def allocate(
    tree: Iterable[PlanRevision],
    roster: Mapping[str, Roster],
    contributions: Iterable[Contribution],
    *,
    splits: Iterable[Split] = (),
    approved: Set[str] = frozenset(),
) -> Allocation:
    """Apply only complete authorized partitions, including explicit owner residuals."""
    from .reduce import _exclusive_conflict, _validate_plans

    plans = tuple(PlanRevision.model_validate(p) for p in tree)
    if not plans:
        raise ValueError("allocation requires effective plans")
    scope = max(plans, key=lambda p: p.effective_ms).scope
    workers = {}
    gaps = defaultdict(set)
    timing = set()

    def hold(reason):
        for n in (scope.root, *dict(scope.parents)):
            gaps[n].add(reason)

    conflicted = set()
    for p in plans:
        history = roster.get(p.revision)
        if history is None:
            hold("missing_roster")
            continue
        for reason in history.gaps:
            if reason == "exclusive_conflict":
                conflicted.update((p.revision, k) for k in _disputed(history))
            else:
                hold(reason)
        for w in history.assignments:
            if w.owner in p.assignments:
                workers[p.revision, w.owner.assignment] = w
            else:
                hold("assignment_mismatch")
    claims = defaultdict(set)
    for split in splits:
        claim = Split.model_validate(split)
        if claim.digest() in approved:
            claims[claim.original.occurrence].add(claim)
    groups = defaultdict(set)
    counts = Counter()
    for raw in contributions:
        row = Contribution.model_validate(raw)
        counts[row.occurrence] += 1
        groups[row.occurrence].add(row)
    slices = []
    refs = []
    engagement = defaultdict(list)
    for key, group in sorted(groups.items()):
        if len(group) != 1:
            hold("receipt_conflict")
            timing.add("receipt_conflict")
            continue
        (row,) = group
        parents = dict(row.scope.parents)
        reason = _validate_plans(scope, (row,), plans)
        if (
            reason
            or not _supported(row, workers)
            or set(row.consumers) - {row.scope.root, *parents}
        ):
            hold(reason or "unverified_contribution")
            timing.add(reason or "unverified_contribution")
            continue
        if row.kind == "engagement":
            engagement[row.plan, row.assignment].append((row.start_ms, row.end_ms))
        if not row.consumers:
            slices.append(row)
            continue
        paths = [_path(n, parents) for n in sorted(set(row.consumers))]
        refs.extend((key, path[0]) for path in paths)
        common = set.intersection(*map(set, paths))
        owner = next(n for n in paths[0] if n in common)
        parts = (
            _partition(row, owner, next(iter(claims[key])))
            if len(claims[key]) == 1
            else ()
        )
        if parts:
            slices.extend(parts)
        else:
            slices.append(_owned(row, owner, row.consumers if len(paths) > 1 else ()))
            if row.kind == "engagement":
                for n in set(chain.from_iterable(paths)) - common:
                    gaps[n].add("unallocated_shared")
    # Check original inventory before slicing. A truncated receipt cannot
    # certify a smaller total than the independently observed engagement.
    for key, worker in workers.items():
        spans = [(a.at_ms, b.at_ms) for a, b in worker.engagement]
        if difference(spans, engagement[key]):
            hold("missing_engagement")

    # The source assignments may both be on the root. Check conflicts again
    # after ownership moves to the consumers. Root union stays measurable.
    if _exclusive_conflict(
        scope.model_copy(update={"story": scope.root}), plans, slices, ()
    ):
        for n in dict(scope.parents):
            if _exclusive_conflict(
                scope.model_copy(update={"story": n}), plans, slices, ()
            ):
                gaps[n].add("exclusive_conflict")
    for row in slices:
        if (row.plan, row.assignment) in conflicted and row.kind == "engagement":
            for n in _path(row.scope.story, dict(row.scope.parents))[:-1]:
                gaps[n].add("exclusive_conflict")
    return Allocation(
        tuple(slices),
        tuple(refs),
        tuple(sorted(k for k, c in counts.items() if c > len(groups[k]))),
        {n: tuple(sorted(v)) for n, v in gaps.items()},
        tuple(sorted(timing)),
    )

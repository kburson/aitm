"""Calculate delivery duration from independently admitted native close cycles."""

from collections import Counter
from collections.abc import Iterable, Mapping
from dataclasses import asdict, dataclass

from .attribution import Span
from .timing import _intersects, _subtract, _total, _union

VERSION = "aitm.delivery-time/v1"
_IN_FLIGHT = {"tool", "ci", "review"}
_ORCHESTRATION = _IN_FLIGHT | {"agent"}


@dataclass(frozen=True, slots=True, order=True)
class CloseKey:
    project: str
    story: int
    operation: str


@dataclass(frozen=True, slots=True)
class Work:
    identity: str
    role: str
    span: Span


@dataclass(frozen=True, slots=True)
class VerifiedCycle:
    key: CloseKey
    cycle: str
    pickup: int
    done: int
    start: int | None = None
    parking: tuple[tuple[str, Span], ...] = ()
    pauses: tuple[Span, ...] = ()
    work: tuple[Work, ...] = ()
    owners: tuple[Span, ...] = ()
    children: tuple[CloseKey, ...] | None = None
    evidence: tuple[str, ...] = ()
    gaps: tuple[str, ...] = ()
    checkpoint: tuple[int, str] | None = None


@dataclass(frozen=True, slots=True)
class DeliveryMeasure:
    actual_ms: int | None = None
    coverage: str = "unknown"
    calendar_ms: int | None = None
    backlog_ms: int | None = None
    ready_ms: int | None = None
    user_pause_ms: int | None = None
    reviewer_ms: int | None = None
    tool_ms: int | None = None
    ci_ms: int | None = None
    project: str | None = None
    pickup_ms: int | None = None
    start_ms: int | None = None
    cycles: tuple[str, ...] = ()
    cutoff_ms: int | None = None
    reasons: tuple[str, ...] = ("missing-verified-delivery",)
    closes: tuple[str, ...] = ()
    evidence: tuple[str, ...] = ()

    def wire(self) -> dict:
        return {
            "version": VERSION,
            **asdict(self),
            "reasons": list(self.reasons),
            "closes": list(self.closes),
            "cycles": list(self.cycles),
            "evidence": list(self.evidence),
        }


def _clip(spans: Iterable[Span], window: Span) -> list[Span]:
    return _union(
        (max(start, window[0]), min(end, window[1]))
        for start, end in spans
        if _intersects((start, end), window)
    )


def _without(spans: Iterable[Span], cuts: Iterable[Span]) -> list[Span]:
    exclusions = _union(cuts)
    return _union(
        piece for span in spans for piece in _subtract(span, _clip(exclusions, span))
    )


def _valid(span: Span) -> bool:
    return (
        len(span) == 2
        and all(type(point) is int for point in span)
        and 0 <= span[0] <= span[1] < 2**53
    )


@dataclass(frozen=True, slots=True)
class _CycleTiming:
    delivery: int
    backlog: int
    ready: int
    user_pause: int
    reviewer: int
    tool: int
    ci: int


def _cycle_timing(cycle: VerifiedCycle) -> _CycleTiming | str:
    start = cycle.pickup if cycle.start is None else cycle.start
    window = (start, cycle.done)
    parking = tuple(span for _, span in cycle.parking)
    activity = tuple(row.span for row in cycle.work)
    coordinates = (
        window,
        (cycle.pickup, cycle.done),
        *parking,
        *activity,
        *cycle.pauses,
        *cycle.owners,
    )
    if not all(_valid(span) and span[1] <= cycle.done for span in coordinates):
        return "invalid-interval"
    if start > cycle.pickup or any(
        state not in {"backlog", "ready"} for state, _ in cycle.parking
    ):
        return "invalid-lifecycle"
    if any(
        _intersects(left, right)
        for index, left in enumerate(cycle.owners)
        for right in cycle.owners[index + 1 :]
    ):
        return "overlapping-delivery-owners"
    if any(_intersects(a, b) for a in activity for b in parking):
        return "activity-during-parking"

    in_flight = (work.span for work in cycle.work if work.role in _IN_FLIGHT)
    user_only = _without(_clip(cycle.pauses, window), _clip(in_flight, window))
    user_deducted = _without(user_only, _clip(parking, window))
    active = (
        [window]
        if cycle.children is None
        else _clip(
            (work.span for work in cycle.work if work.role in _ORCHESTRATION), window
        )
    )
    return _CycleTiming(
        _total(_without(active, (*_clip(parking, window), *user_only))),
        _total(_union(span for state, span in cycle.parking if state == "backlog")),
        _total(_union(span for state, span in cycle.parking if state == "ready")),
        _total(user_deducted),
        *(
            _total(
                _clip((item.span for item in cycle.work if item.role == role), window)
            )
            for role in ("review", "tool", "ci")
        ),
    )


@dataclass(frozen=True, slots=True)
class _Result:
    measure: DeliveryMeasure
    scopes: frozenset[tuple[str, int, str]] = frozenset()
    work: frozenset[str] = frozenset()


def project_delivery(
    records: Mapping[CloseKey, tuple[VerifiedCycle, ...]],
    selected: Mapping[int, CloseKey | None],
) -> dict[int, DeliveryMeasure]:
    """Roll up the exact child closes in each admitted parent record."""
    cache: dict[CloseKey, _Result] = {}

    def resolve(
        key: CloseKey, visiting: frozenset[CloseKey], ceiling: int | None = None
    ) -> _Result:
        if key in visiting:
            return _Result(DeliveryMeasure(reasons=("cyclic-epic-roster",)))
        cycles = records.get(key, ())
        if not cycles:
            return _Result(DeliveryMeasure())
        if ceiling is not None and cycles[-1].done > ceiling:
            return _Result(DeliveryMeasure(reasons=("child-close-after-parent",)))
        if key in cache:
            return cache[key]

        identities = [
            (cycle.key.project, cycle.key.story, cycle.cycle) for cycle in cycles
        ]
        gaps = {gap for cycle in cycles for gap in cycle.gaps}
        if (
            cycles[-1].key != key
            or any(row[:2] != (key.project, key.story) for row in identities)
            or len(set(identities)) != len(identities)
            or len({cycle.key for cycle in cycles}) != len(cycles)
            or any(
                previous.done
                > (following.pickup if following.start is None else following.start)
                for previous, following in zip(cycles, cycles[1:])
            )
        ):
            gaps.add("invalid-delivery-cycle-history")
        scopes = set(identities)
        authored = [item.identity for cycle in cycles for item in cycle.work]
        work = set(authored)
        if len(work) != len(authored):
            gaps.add("duplicate-work-contribution")
        totals: Counter[str] = Counter()
        verified = False
        for cycle in cycles:
            timing = _cycle_timing(cycle)
            if isinstance(timing, str):
                gaps.add(timing)
            elif not cycle.gaps:
                verified = True
                totals.update(asdict(timing))
            children = cycle.children or ()
            if len({child.story for child in children}) != len(children):
                gaps.add("duplicate-child-close")
            for child in children:
                if child.project != key.project or child.story == key.story:
                    gaps.add("foreign-or-recursive-child")
                    continue
                branch = resolve(child, visiting | {key}, cycle.done)
                if scopes.intersection(branch.scopes) or work.intersection(branch.work):
                    gaps.add("duplicate-delivery-contribution")
                scopes.update(branch.scopes)
                work.update(branch.work)
                value = branch.measure.actual_ms
                if value is None:
                    gaps.add(f"incomplete-child:{child.story}")
                else:
                    totals["delivery"] += value
                    verified = True
        final = cycles[-1]
        calendar = (cycles[0].pickup, final.done)
        actual = totals["delivery"] if not gaps else None
        rollup = _Result(
            DeliveryMeasure(
                actual_ms=actual,
                coverage="complete"
                if actual is not None
                else "partial"
                if verified
                else "unknown",
                calendar_ms=calendar[1] - calendar[0] if _valid(calendar) else None,
                backlog_ms=totals["backlog"] if verified else None,
                ready_ms=totals["ready"] if verified else None,
                user_pause_ms=totals["user_pause"] if verified else None,
                reviewer_ms=totals["reviewer"] if verified else None,
                tool_ms=totals["tool"] if verified else None,
                ci_ms=totals["ci"] if verified else None,
                project=key.project,
                pickup_ms=cycles[0].pickup,
                start_ms=cycles[0].start
                if cycles[0].start is not None
                else cycles[0].pickup,
                cycles=tuple(cycle.cycle for cycle in cycles),
                cutoff_ms=final.done,
                reasons=tuple(sorted(gaps)),
                closes=tuple(cycle.key.operation for cycle in cycles),
                evidence=tuple(
                    sorted({ref for cycle in cycles for ref in cycle.evidence})
                ),
            ),
            frozenset(scopes),
            frozenset(work),
        )
        cache[key] = rollup
        return rollup

    return {
        story: resolve(key, frozenset()).measure
        if key is not None and key.story == story
        else DeliveryMeasure()
        for story, key in selected.items()
    }

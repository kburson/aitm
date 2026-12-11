"""Project delivery time from pinned lifecycle and positive timing evidence."""

from collections import defaultdict
from dataclasses import dataclass, replace

from .attribution import Span, TimingFacts
from .evidence import Event, PlanningTree, SHA1, UTC_STAMP
from .timing import (
    DurationMeasure,
    EvidenceReference,
    _Evidence,
    _assignment_windows,
    _bounded,
    _boundary,
    _clock_waits,
    _intersects,
    _millis,
    _owner_wait,
    _subtract,
    _total,
    _union,
)

VERSION = "aitm.delivery-time/v1"
_PARKED = {"backlog", "ready-for-plan"}
_REVIEW_ROLES = {"reviewer", "independent-reviewer"}
_DELIVERY_ROLES = {"delivery-agent", "implementer", "coordinator", "orchestrator"}


@dataclass(frozen=True)
class DeliveryTiming:
    actual: DurationMeasure
    calendar: DurationMeasure
    backlog_ms: int | None = None
    ready_for_planning_ms: int | None = None
    user_pause_ms: int | None = None
    reviewer_ms: int | None = None
    pickup_ms: int | None = None
    done_ms: int | None = None
    parking: tuple[tuple[str, int, int], ...] = ()
    user_pauses: tuple[Span, ...] = ()


def _state_name(value):
    if not isinstance(value, str):
        return None
    key = value.strip().lower().replace("_", "-").replace(" ", "-")
    return "ready-for-plan" if key == "ready-for-planning" else key


def _state_change(event: Event):
    if event.kind == "core.state.entered" and event.version in (None, 0):
        return _state_name(event.data.get("state"))
    if event.version != 1:
        return None
    if event.kind == "core.story.graduated":
        state = event.data.get("initial_state")
    elif event.kind == "core.state.changed":
        state = event.data.get("to")
    else:
        return None
    if not isinstance(state, dict):
        return None
    key = _state_name(state.get("state_id"))
    label = _state_name(state.get("label"))
    if key == "done" or label == "done":
        return "done" if state.get("terminal") is True else None
    return label if label in _PARKED else key


def _clip(spans, windows):
    return _union(
        (max(span[0], window[0]), min(span[1], window[1]))
        for span in spans
        for window in windows
        if _intersects(span, window)
    )


def _remove(spans, cuts):
    return _union(
        part for span in spans for part in _subtract(span, _clip(cuts, [span]))
    )


def _verified_close(event, outcomes, signed):
    if event.version in (None, 0):
        refs = event.data.get("evidence")
        merge, closed = event.data.get("merge"), event.data.get("github_closed_at")
        corroborated = (
            isinstance(merge, str)
            and SHA1.fullmatch(merge) is not None
            and isinstance(closed, str)
            and UTC_STAMP.fullmatch(closed) is not None
            and bool(event.data.get("last_gate"))
        )
        return (isinstance(refs, list) and bool(refs) or corroborated) and (
            event.data.get("disposition", "delivered") in ("delivered", "unverified")
        )
    edge = event.data.get("edge")
    return (
        isinstance(edge, dict)
        and edge.get("kind") == "terminal"
        and event.data.get("disposition") in ("delivered", "unverified")
        and (event.operation_id, event.timestamp) in outcomes & signed
    )


def _origin(event):
    origin = event.data.get("from")
    if isinstance(origin, dict):
        label = _state_name(origin.get("label"))
        return (
            label
            if label in _PARKED or label == "done"
            else _state_name(origin.get("state_id"))
        )
    return _state_name(origin)


def _lifecycle(events, cutoff):
    outcomes = {
        (event.operation_id, event.timestamp)
        for event in events
        if event.version == 1
        and event.operation_id
        and event.kind == "core.outcome.recorded"
        and event.data.get("phase") == "close"
        and event.close_receipt is not None
    }
    signed = {
        (event.operation_id, event.timestamp)
        for event in events
        if event.version == 1
        and event.operation_id
        and event.kind == "core.signoff.recorded"
    }
    transitions = [
        (_millis(event.timestamp), state, event)
        for event in events
        if _millis(event.timestamp) <= cutoff and (state := _state_change(event))
    ]
    transitions.sort(key=lambda row: row[0])
    periods, parking, gaps = [], defaultdict(list), set()
    opening = None
    previous = None
    qualified = []
    for point, state, event in transitions:
        if state == "done" and not _verified_close(event, outcomes, signed):
            state = "unverified-terminal-state"
        qualified.append((point, state, event))
        if previous:
            start, prior, _ = previous
            if (origin := _origin(event)) is not None and origin != prior:
                gaps.add("discontinuous-lifecycle-state")
            if prior in _PARKED and start < point:
                parking[prior].append((start, point))
            if prior == "done" and state != "done":
                edge = event.data.get("edge")
                if event.version == 1 and not (
                    isinstance(edge, dict) and edge.get("kind") == "reopen"
                ):
                    gaps.add("unverified-reopen")
                opening = point
        if state == "done" and (previous is None or previous[1] != "done"):
            periods.append((opening, point, event))
        previous = point, state, event
    return qualified, periods, parking, gaps


def _measured_windows(rows, periods, kind, cutoff, evidence, as_of):
    windows = []
    scoped = []
    for row in rows:
        # A window receipt attests the verified portion of pause capture.
        if (
            row.kind != kind
            or row.coverage != "complete"
            or row.basis != "verified-" + kind
            or row.scope.role not in _DELIVERY_ROLES
        ):
            continue
        span = _bounded(row, cutoff)
        if span is None:
            continue
        for opening, close, _ in periods:
            lo = max(span[0], opening) if opening is not None else span[0]
            hi = min(span[1], close)
            if lo < hi:
                windows.append((lo, hi))
                scoped.append((row.scope.actor_key, (lo, hi)))
                evidence.observe(row, as_of)
    conflicts = _union(
        (max(a[0], b[0]), min(a[1], b[1]))
        for i, (actor, a) in enumerate(scoped)
        for other, b in scoped[i + 1 :]
        if actor != other and _intersects(a, b)
    )
    if conflicts:
        evidence.reasons.add("overlapping-delivery-owners")
    return _remove(_union(windows), conflicts)


def _waits(rows, windows, parking, evidence, as_of):
    cutoff = _millis(as_of)
    # Pending receipts carry a checkpoint, never an unblock. Use their known
    # request boundary to remove the uncertain tail even without a checkpoint.
    pending = [row for row in rows if row.kind == "pending-wait"]
    classified = [row for row in rows if row.kind != "pending-wait"]
    owner = _owner_wait(classified, as_of)
    waits = _clock_waits(classified, owner, as_of, evidence)
    user, uncertain, continuing, review = [], [], [], []
    start, end = windows[0][0], windows[-1][1]
    uncertain.extend(
        (row.start_ms if row.start_ms is not None else start, end)
        for row in pending
        if row.start_ms is None or row.start_ms < end
    )
    for row in pending:
        if row.start_ms is None or row.start_ms < end:
            evidence.observe(row, as_of)
    for wait in waits:
        if wait.reason == "user":
            lo = start if wait.start_ms is None else wait.start_ms
            hi = end if wait.end_ms is None else wait.end_ms
            (user if wait.coverage == "complete" else uncertain).append((lo, hi))
        elif wait.reason in {"ci", "tool"} and wait.coverage == "complete":
            if wait.start_ms is not None and wait.end_ms is not None:
                continuing.append((wait.start_ms, wait.end_ms))
    for row in rows:
        span = _bounded(row, cutoff)
        if span is None or row.coverage != "complete":
            continue
        reviewer = row.kind == "agent-turn" and row.scope.role in _REVIEW_ROLES
        if reviewer:
            review.append(span)
        if row.kind == "tool" or reviewer:
            continuing.append(span)
            evidence.observe(row, as_of)
    effective = _remove(_clip(user, windows), [*continuing, *parking])
    uncertain = _remove(_clip(uncertain, windows), [*continuing, *parking])
    if uncertain:
        evidence.reasons.add("unresolved-user-pause")
    return effective, uncertain, _clip(review, windows)


def _direct(rows, events, cutoff, *, epic, as_of, input_gaps):
    evidence, calendar = _Evidence(), _Evidence()
    transitions, periods, parking, lifecycle_gaps = _lifecycle(events, cutoff)
    if not transitions or transitions[-1][1] != "done":
        evidence.reasons.add("missing-done-boundary")
        return DeliveryTiming(evidence.measure(None), calendar.measure(None)), None
    close = periods[-1][2]
    evidence.event(close, "lifecycle-done")
    for event in events:
        if (
            event.operation_id
            and event.operation_id == close.operation_id
            and event.close_receipt
        ):
            evidence.sources.add(EvidenceReference(event.close_receipt))
    calendar.event(close, "lifecycle-done")
    kind = "orchestration-window" if epic else "delivery-window"
    windows = _measured_windows(rows, periods, kind, cutoff, evidence, as_of)
    pickups = [
        point
        for row in rows
        if row.coverage == "complete"
        and row.scope.role not in _REVIEW_ROLES
        and (
            row.kind == "clock-start"
            or (row.kind == "workflow-start" and row.scope.phase == "all-phase")
        )
        and (point := _boundary(row, cutoff)) is not None
    ]
    starts = [*pickups, *(windows[0][:1] if windows else ())]
    audited = (
        _measured_windows(
            rows, periods, "orchestration-coverage", cutoff, evidence, as_of
        )
        if epic
        else []
    )
    first = min(starts, default=None)
    end = _millis(close.timestamp)
    if first is not None:
        if first not in pickups:
            calendar.reasons.add("pickup-inferred-from-qualified-window")
        for row in rows:
            if row.kind in {"clock-start", "workflow-start", kind}:
                calendar.observe(row, as_of)
        gross = calendar.measure(end - first)
    else:
        calendar.reasons.add("missing-delivery-start")
        gross = calendar.measure(None)

    backlog = _union(parking["backlog"])
    ready = _union(parking["ready-for-plan"])
    measures = {
        "backlog_ms": _total(backlog),
        "ready_for_planning_ms": _total(ready),
        "pickup_ms": first,
        "done_ms": end,
        "parking": tuple(
            sorted(
                (state, start, stop)
                for state, spans in parking.items()
                for start, stop in _union(spans)
            )
        ),
    }
    assignments = [
        window
        for window in _assignment_windows(rows, as_of, _Evidence())
        if window.scope.role in _DELIVERY_ROLES
        and window.start_ms is not None
        and window.end_ms is not None
        and window.start_ms < end
    ]
    if not epic and any(
        left.scope.actor_key != right.scope.actor_key
        and _intersects((left.start_ms, left.end_ms), (right.start_ms, right.end_ms))
        for index, left in enumerate(assignments)
        for right in assignments[index + 1 :]
    ):
        lifecycle_gaps.add("overlapping-delivery-owners")
    gaps = input_gaps | lifecycle_gaps
    if gaps:
        evidence.reasons.update(gaps)
        return DeliveryTiming(evidence.measure(None), gross, **measures), close
    if not windows and not audited:
        evidence.reasons.add("missing-qualified-delivery-window")
        return DeliveryTiming(evidence.measure(None), gross, **measures), close
    for _, state, transition in transitions:
        if state in _PARKED or parking:
            evidence.event(transition, "lifecycle-parking")
    cuts = _union([*backlog, *ready])
    delivery_rows = [
        row
        for row in rows
        if row.start_ms is None or row.start_ms < _millis(close.timestamp)
    ]
    user, uncertain, review = (
        _waits(delivery_rows, windows, cuts, evidence, as_of)
        if windows
        else ([], [], [])
    )
    if not pickups:
        evidence.reasons.add("pickup-inferred-from-qualified-window")
    else:
        for row in delivery_rows:
            if row.kind == "clock-start" or (
                row.kind == "workflow-start" and row.scope.phase == "all-phase"
            ):
                evidence.observe(row, as_of)
    reported_work = [
        span
        for row in rows
        if row.kind in {"agent-turn", "tool"}
        or (row.kind == "blocked-wait" and row.wait_reason in {"ci", "tool"})
        if (span := _bounded(row, cutoff)) is not None
    ]
    if _clip(reported_work, cuts):
        evidence.reasons.add("activity-during-parking")
        return DeliveryTiming(evidence.measure(None), gross, **measures), close
    for opening, finish, _ in periods:
        if opening is None:
            if not starts:
                evidence.reasons.add("missing-delivery-start")
                continue
            opening = min(starts)
        expected = _remove([(opening, finish)], cuts)
        coverage = audited if epic else windows
        if _total(_clip(coverage, expected)) < _total(expected):
            evidence.reasons.add("incomplete-delivery-window")
    duration = _total(_remove(windows, [*cuts, *user, *uncertain]))
    return DeliveryTiming(
        evidence.measure(duration, require_complete_zero=True),
        gross,
        user_pause_ms=_total(user),
        reviewer_ms=_total(_remove(review, cuts)) if review else None,
        user_pauses=tuple(user),
        **measures,
    ), close


def project_delivery(
    tree: PlanningTree, facts: TimingFacts
) -> dict[int, DeliveryTiming]:
    """Return distinct delivery contributions bounded by the relevant Done."""
    rows, events, children, input_gaps = (
        defaultdict(list),
        defaultdict(list),
        defaultdict(set),
        defaultdict(set),
    )
    claims = defaultdict(list)
    for row in facts.observations:
        rows[row.scope.story].append(row)
        if row.kind == "delivery-window" and row.turn:
            claims[row.scope.actor_key, row.turn].append(row)
    for story, observations in rows.items():
        retained = []
        for row in observations:
            if row.kind == "orchestration-window" and row.turn:
                relevant = [
                    item
                    for item in claims[row.scope.actor_key, row.turn]
                    if story != item.scope.story
                    and item.start_ms is not None
                    and item.end_ms is not None
                    and item.coverage == "complete"
                ]
                if relevant and row.start_ms is not None and row.end_ms is not None:
                    span = (row.start_ms, row.end_ms)
                    for start, end in _remove(
                        [span], [(item.start_ms, item.end_ms) for item in relevant]
                    ):
                        retained.append(replace(row, start_ms=start, end_ms=end))
                    continue
            retained.append(row)
        rows[story] = retained
    for event in tree.events:
        events[event.story].append(event)
    for child, parent in tree.parents.items():
        children[parent].add(child)
    for gap in facts.input_gaps:
        if gap.code in {
            "invalid-event",
            "missing-journal",
            "invalid-journal",
            "native-journal-integrity",
            "invalid-state",
            "future-event",
            "unbound-draft-event",
            "registration-conflict",
            "invalid-registration",
            "receipt-missing",
            "receipt-digest",
            "invalid-receipt",
            "receipt-blob",
        }:
            input_gaps[gap.story].add(gap.code)
    for gap in facts.gaps:
        if gap.identity is not None:
            kinds = {
                row.kind for row in rows[gap.story] if row.identity == gap.identity
            }
            if (
                gap.code in {"identity-conflict", "unsupported-revision"}
                and not kinds
                or kinds
                & {
                    "delivery-window",
                    "orchestration-window",
                    "orchestration-coverage",
                    "owner-request",
                    "owner-response",
                    "owner-wait",
                    "blocked-wait",
                    "pending-wait",
                }
            ):
                input_gaps[gap.story].add(gap.code)

    cutoff = _millis(tree.as_of)
    cache = {}

    def direct(story, at):
        key = story, at
        if key not in cache:
            epic = getattr(tree.stories[story], "kind", None) == "epic" or bool(
                children[story]
            )
            cache[key] = _direct(
                rows[story],
                events[story],
                at,
                epic=epic,
                as_of=tree.as_of,
                input_gaps=input_gaps[story],
            )
        return cache[key]

    def roster(story, close):
        if close is None:
            return children[story], False, {}
        choices = [
            event.data
            for event in events[story]
            if event.kind == "core.outcome.recorded"
            and event.version == 1
            and event.timestamp == close.timestamp
            and event.operation_id == close.operation_id
            and close.operation_id is not None
            and event.data.get("phase") == "close"
            and isinstance(event.data.get("delivery_children"), list)
        ]
        if len(choices) == 1 and all(
            type(n) is int and n > 0 for n in choices[0]["delivery_children"]
        ):
            entry = choices[0]
            pins = entry.get("delivery_child_closes")
            pins = (
                {
                    str(pair[0]): pair[1]
                    for pair in pins
                    if isinstance(pair, list)
                    and len(pair) == 2
                    and type(pair[0]) is int
                    and isinstance(pair[1], str)
                }
                if isinstance(pins, list)
                else {}
            )
            return set(entry["delivery_children"]), True, pins
        return children[story], False, {}

    results = {}
    for story in sorted(tree.stories):
        own, close = direct(story, cutoff)
        first_children, pinned, pins = roster(story, close)
        if close is None or not first_children:
            results[story] = own
            continue
        measures = [own.actual]
        reasons = set() if pinned else {"unverified-epic-roster"}

        def entries(nodes, closes, parent_close):
            return [
                (child, _millis(parent_close.timestamp), closes.get(str(child)))
                for child in sorted(nodes)
            ]

        stack = entries(first_children, pins, close)
        seen = {story}
        while stack:
            child, at, operation = stack.pop()
            if child in seen:
                reasons.add("duplicate-or-cyclic-delivery-child")
                continue
            seen.add(child)
            if child not in tree.stories:
                reasons.add("missing-delivery-child")
                continue
            if operation is not None:
                marks = [
                    event
                    for event in events[child]
                    if event.operation_id == operation
                    and _state_change(event) == "done"
                    and _millis(event.timestamp) <= at
                ]
                if len(marks) != 1:
                    reasons.add("missing-pinned-child-close")
                    continue
                at = _millis(marks[0].timestamp)
            else:
                reasons.add("unpinned-child-close")
            child_timing, child_close = direct(child, at)
            if operation is not None and (
                child_close is None or child_close.operation_id != operation
            ):
                reasons.add("missing-pinned-child-close")
                continue
            measures.append(child_timing.actual)
            nested, pinned, pins = roster(child, child_close)
            if child_close and nested:
                if not pinned:
                    reasons.add("unverified-epic-roster")
                stack.extend(entries(nested, pins, child_close))
        evidence = _Evidence(reasons=reasons)
        amounts = []
        for measure in measures:
            evidence.advance(measure.evidence_through)
            evidence.bases.update(measure.bases)
            evidence.sources.update(measure.sources)
            evidence.reasons.update(measure.reasons)
            if measure.milliseconds is None:
                evidence.reasons.add("unmeasured-delivery-contribution")
            else:
                amounts.append(measure.milliseconds)
        results[story] = replace(
            own,
            actual=evidence.measure(
                sum(amounts) if amounts else None, require_complete_zero=True
            ),
        )
    return results

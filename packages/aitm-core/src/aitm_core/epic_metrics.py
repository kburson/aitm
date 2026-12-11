"""Build the epic retrospective metrics from direct evidence in a planning tree."""

import re
from collections import defaultdict
from collections.abc import Iterable
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from hashlib import sha256
from pathlib import PurePosixPath
from posixpath import relpath
from urllib.parse import quote

from aitm_core.epic_cost import (
    Tokens,
    historical_tokens,
    object_json,
    read_usage_report,
    sum_tokens,
    supported_turns,
)
from aitm_core.events import StoryState, UnavailableReducer, core_reducers, fold
from aitm_core.models.operations import ReadExpectation, story_event_path
from aitm_core.rules.timing import _covered
from aitm_core.rules.trips import facts

_NAME = "Epic-aggregate-metrics.md"
_MILLISECOND = timedelta(milliseconds=1)
_COST_RECORD = re.compile(r"\d{4}-\d\d-\d\d-\d+-agent-cost\.md")
type Interval = tuple[datetime, datetime]


def report_path(story: int) -> str:
    return f"{_root(story)}/retro/{_NAME}"


def _root(story: int) -> str:
    return story_event_path(story).rsplit("/", 1)[0]


def _stamp(raw: object) -> datetime | None:
    if isinstance(raw, str):
        try:
            result = datetime.fromisoformat(raw)
            return result.astimezone(UTC) if result.utcoffset() is not None else None
        except (ValueError, OverflowError):
            return None
    return None


def _duration(value: timedelta | None) -> str:
    if value is None:
        return "Unknown"
    seconds, milliseconds = divmod(value // _MILLISECOND, 1000)
    days, remainder = divmod(seconds, 86_400)
    hours, remainder = divmod(remainder, 3600)
    minutes, seconds = divmod(remainder, 60)
    values = (
        (days, f"{days}d"),
        (hours, f"{hours}h"),
        (minutes, f"{minutes}m"),
    )
    fraction = f".{milliseconds:03d}" if milliseconds else ""
    return " ".join(
        [*(formatted for count, formatted in values if count), f"{seconds}{fraction}s"]
    )


def _optional_sum(values: Iterable[timedelta | None]) -> timedelta | None:
    present = [value for value in values if value is not None]
    try:
        return sum(present, timedelta()) if present else None
    except OverflowError:
        return None


@dataclass(frozen=True)
class Subject:
    story: int
    raw: bytes
    state: StoryState | None


def _subjects(view, read) -> tuple[Subject, ...]:
    """Follow child links once, and retain a row when a child's evidence is absent."""
    subjects = {view.story: Subject(view.story, view.raw, view.state)}
    pending = {child: view.story for child in view.life.relationships.children}
    while pending:
        nodes, pending = pending, {}
        blobs = read(tuple(story_event_path(story) for story in sorted(nodes)))
        for story, parent in sorted(nodes.items()):
            if story in subjects:
                continue
            raw = blobs[story_event_path(story)]
            if raw:
                try:
                    folded = fold(raw.splitlines(keepends=True), core_reducers())
                except (ValueError, UnavailableReducer):
                    folded = None
            else:
                folded = None
            life = folded.domains.get("lifecycle") if folded else None
            if life is None:
                folded = None
            elif life.story_id != story or life.relationships.parent != parent:
                life = None
                folded = None
            subjects[story] = Subject(story, raw or b"", folded if life else None)
            if life is not None:
                pending.update((child, story) for child in life.relationships.children)
    return tuple(subjects[story] for story in sorted(subjects))


def _interest(path: str, story: int) -> bool:
    rel = PurePosixPath(path).relative_to(_root(story))
    return (
        rel.parent == PurePosixPath("retro")
        and _COST_RECORD.fullmatch(rel.name) is not None
        or rel.parent == PurePosixPath("plan")
        and rel.name.endswith("-source-sar.json")
        or rel.parent
        in (
            PurePosixPath("attachments/effort/reports"),
            PurePosixPath("attachments/timing"),
        )
        and rel.suffix == ".json"
    )


def _events(subject: Subject):
    return [
        row
        for line in subject.raw.splitlines()
        if (row := object_json(line)) and row.get("story") == subject.story
    ]


def child_close_operations(view) -> dict[int, str]:
    """Pin the first-level terminal transactions from the accepted planning view."""
    paths = {
        story_event_path(child): child for child in view.life.relationships.children
    }
    children = {}
    if not paths:
        return children
    for path, raw in view.repo.read_blobs(
        view.snapshot.tree, tuple(sorted(paths))
    ).items():
        if not raw:
            continue
        story = paths[path]
        states = [
            row
            for row in _events(Subject(story, raw, None))
            if row.get("v") == 1 and row.get("type") == "core.state.changed"
        ]
        if not states:
            continue
        terminal = states[-1]
        data = terminal.get("data")
        if not isinstance(data, dict):
            continue
        edge, state = data.get("edge"), data.get("to")
        operation = terminal.get("operation_id")
        if (
            isinstance(edge, dict)
            and edge.get("kind") == "terminal"
            and isinstance(state, dict)
            and state.get("terminal") is True
            and data.get("disposition") in ("delivered", "unverified")
            and isinstance(operation, str)
            and operation
        ):
            children[story] = operation
    return children


def _bounded(row: dict, start: str, end: str, cutoff: datetime) -> Interval | None:
    left, right = _stamp(row.get(start)), _stamp(row.get(end))
    return (
        (left, right)
        if left is not None and right is not None and left < right <= cutoff
        else None
    )


def _registered_timing(subject, events, evidence, cutoff, usage):
    """Apply receipt revisions and accept exact timing pins from native Usage reports."""
    pins = dict(usage.timing_digests if usage is not None else ())
    for event in events:
        data = event.get("data")
        if (
            event.get("type") == "core.evidence.recorded"
            and isinstance(data, dict)
            and data.get("kind") == "story-timing-receipt"
        ):
            pins[f"{_root(subject.story)}/{data.get('path')}"] = data.get("sha256")
    receipts = {}
    for path, digest in pins.items():
        raw = evidence.get(path)
        if not raw or sha256(raw).hexdigest() != digest:
            continue
        doc = object_json(raw)
        rows = doc.get("observations")
        if (
            doc.get("schema") == "aitm.story-timing-receipt/v1"
            and doc.get("subject") == subject.story
            and isinstance(rows, list)
        ):
            receipts[digest] = (path, doc.get("supersedes"), rows)
    activity = defaultdict(lambda: defaultdict(list))
    observations = {}
    conflicts = set()
    superseded = set()
    for _, previous, _ in receipts.values():
        if isinstance(previous, str) and previous in receipts:
            superseded.add(previous)
    paths = set()
    for digest, (path, previous, rows) in receipts.items():
        if (
            digest in superseded
            or previous is not None
            and (not isinstance(previous, str) or previous not in receipts)
        ):
            continue
        paths.add(path)
        for row in rows:
            if not isinstance(row, dict) or row.get("coverage") != "complete":
                continue
            actor, kind, identity = (
                row.get(key) for key in ("actor", "kind", "observation_id")
            )
            if not all(isinstance(value, str) for value in (actor, kind, identity)):
                continue
            if kind not in {"agent-turn", "idle", "blocked-wait", "owner-wait"}:
                continue
            span = _bounded(row, "start_utc", "end_utc", cutoff)
            if span is not None:
                fact = (actor, kind, span)
                if observations.setdefault(identity, fact) != fact:
                    conflicts.add(identity)
    for identity, (actor, kind, span) in observations.items():
        if identity not in conflicts:
            activity[actor][kind].append(span)
    recorded, idle = [], []
    for spans in activity.values():
        waits = [*spans["idle"], *spans["blocked-wait"], *spans["owner-wait"]]
        if spans["agent-turn"]:
            # The excess coverage of work-plus-waits over waits is net work.
            recorded.append(_covered([*spans["agent-turn"], *waits]) - _covered(waits))
        idle.extend((*spans["idle"], *spans["blocked-wait"]))
    return _optional_sum(recorded), idle, sorted(paths)


def _timing(subject, evidence, outcome, cutoff, usage):
    events = _events(subject)
    receipt_effort, idle, paths = _registered_timing(
        subject, events, evidence, cutoff, usage
    )
    recorded = [
        span
        for path, raw in evidence.items()
        if raw
        and path.endswith("-source-sar.json")
        and (doc := object_json(raw))
        and doc.get("verdict") in ("PASS", "FAIL")
        and doc.get("model_calls") == 1
        and (span := _bounded(doc, "started_at", "returned_at", cutoff))
    ]
    starts = []
    closed = None
    for event in events:
        data = event.get("data")
        if not isinstance(data, dict) or (stamp := _stamp(event.get("ts"))) is None:
            continue
        destination = data.get("to")
        if event.get("type") == "core.state.changed" and isinstance(destination, dict):
            if destination.get("terminal") is True:
                closed = stamp
            elif destination.get("state_id") in {"plan", "planning"}:
                starts.append(stamp)
        elif event.get("type") == "core.state.entered" and data.get("state") in {
            "plan",
            "planning",
        }:
            starts.append(stamp)
        elif event.get("type") == "core.issue.closed":
            closed = stamp
    if outcome is None and subject.state is not None:
        outcomes = [
            record
            for record in facts(subject.state, "core.outcome.recorded")
            if record.phase == "close"
        ]
        outcome = outcomes[-1] if outcomes else None
    effort = receipt_effort
    qualification = "Partial" if receipt_effort is not None else "Unknown"
    if usage is not None and usage.engagement_us is not None:
        effort = timedelta(microseconds=usage.engagement_us)
        qualification = "Partial · Usage window"
        paths.append(usage.path)
    if outcome is not None and outcome.actual_agent_hours is not None:
        try:
            effort = timedelta(hours=outcome.actual_agent_hours)
        except OverflowError:
            pass
        else:
            qualification = outcome.qualification.title()
    return (
        effort,
        qualification,
        idle,
        _optional_sum(right - left for left, right in set(recorded)),
        min(starts, default=None),
        closed,
        paths,
    )


def build_report(
    view, close_outcome, closed_at: datetime
) -> tuple[bytes, tuple[ReadExpectation, ...]]:
    """Use pinned direct evidence only, excluding descendant aggregate reports."""
    reads = {}

    def read(paths):
        if paths:
            reads.update(view.repo.read_blobs(view.snapshot.tree, paths))
        return {path: reads[path] for path in paths}

    subjects = _subjects(view, read)
    evidence = {
        subject.story: read(
            tuple(
                sorted(
                    path
                    for path in view.repo.scoped_tree_path_names(
                        view.snapshot.tree, _root(subject.story)
                    )
                    if _interest(path, subject.story)
                )
            )
        )
        for subject in subjects
    }
    reports = [
        report
        for story, blobs in evidence.items()
        for path, raw in blobs.items()
        if raw
        and "/attachments/effort/reports/" in path
        and (report := read_usage_report(story, path, raw, closed_at)) is not None
        and len(report.planning_commit) == len(view.snapshot.revision)
        and view.repo.is_ancestor(report.planning_commit, view.snapshot.revision)
        is True
    ]
    by_source = {report.path: report for report in reports}
    turns, conflicts = supported_turns(reports)
    provider_totals = defaultdict(list)
    for turn in turns:
        provider_totals[turn.provider, turn.model].append(turn)

    usage_rows = []
    totals: list[Tokens] = []
    timing_rows = []
    effort_totals = []
    idle_spans = []
    review_totals = []
    epic_elapsed = None
    base = f"{_root(view.story)}/retro"

    def link(path, label):
        return f"[{label}]({quote(relpath(path, base), safe='/.-')})"

    def row(*cells):
        return "| " + " | ".join(map(str, cells)) + " |"

    def token_columns(counts):
        return tuple(
            f"{count:,}" if count is not None else "Unknown" for count in counts
        )

    def money(amounts):
        return f"${sum(amounts, Decimal(0)):f}" if amounts else "Unknown"

    for subject in subjects:
        n = subject.story
        own = n == view.story
        blobs = evidence[n]
        cost_path = max(
            (p for p in blobs if _COST_RECORD.fullmatch(PurePosixPath(p).name)),
            default=None,
        )
        observed = (
            historical_tokens(blobs[cost_path] or b"")
            if cost_path
            else (None, None, None)
        )
        turn_records = [turn for turn in turns if turn.story == n]
        source = link(cost_path, "Direct Agent Cost") if cost_path else "Unknown"
        if all(value is None for value in observed) and turn_records:
            observed = sum_tokens(turn.tokens for turn in turn_records)
            source = f"{len(turn_records)} turns · " + link(
                turn_records[0].source, "Usage report"
            )
        latest = max(
            (source for source in reports if source.path in blobs),
            key=lambda source: (source.cutoff, source.path),
            default=None,
        )
        label = f"#{n}" + (" direct only" if own else "")
        usage_rows.append(row(label, *token_columns(observed), source, "Unknown"))
        totals.append(observed)
        effort, qualification, idle, review, planning, closure, timing_paths = _timing(
            subject, blobs, close_outcome if own else None, closed_at, latest
        )
        if own:
            closure = closed_at
        elapsed = (
            closure - planning
            if planning and closure and planning <= closure <= closed_at
            else None
        )
        if own:
            epic_elapsed = elapsed
        timing_rows.append(
            row(
                label,
                _duration(effort),
                qualification,
                _duration(_covered(idle) if idle else None),
                _duration(review),
                planning.isoformat(timespec="seconds") if planning else "Unknown",
                closure.isoformat(timespec="seconds") if closure else "Unknown",
                _duration(elapsed),
                " · ".join(
                    [
                        link(story_event_path(n), "Journal"),
                        *(link(path, "Timing receipt") for path in timing_paths),
                    ]
                ),
            )
        )
        effort_totals.append(effort)
        idle_spans.extend(idle)
        review_totals.append(review)
    direct_total = sum_tokens(totals)
    usage_rows.append(
        row(
            "**Recorded subtotal**",
            *token_columns(direct_total),
            "Partial coverage",
            "Unknown",
        )
    )
    timing_rows.append(
        row(
            "**Epic and descendants**",
            _duration(_optional_sum(effort_totals)),
            "Partial"
            if any(value is not None for value in effort_totals)
            else "Unknown",
            _duration(_covered(idle_spans) if idle_spans else None),
            _duration(_optional_sum(review_totals)),
            "—",
            "—",
            _duration(epic_elapsed),
            "Epic elapsed measured once",
        )
    )

    estimate_rows = []
    priced_turns = []
    for (provider, model), group in sorted(provider_totals.items()):
        prices = [turn.estimate for turn in group if turn.estimate is not None]
        priced_turns.extend(prices)
        sources = sorted({turn.source for turn in group if turn.estimate is not None})
        estimate_rows.append(
            row(
                provider,
                model,
                *token_columns(sum_tokens(turn.tokens for turn in group)),
                len(prices),
                len(group),
                money(prices),
                " · ".join(
                    link(path, f"Rate {by_source[path].rate_sha256[:12]}")
                    for path in sources
                )
                or "Unknown",
            )
        )
    estimate_rows.append(
        row(
            "**Epic and descendants**",
            "—",
            *token_columns(sum_tokens(turn.tokens for turn in turns)),
            len(priced_turns),
            len(turns),
            money(priced_turns),
            "Recorded priced turns only",
        )
    )
    estimate = (
        view.life.estimates.get("jit") or view.life.estimates.get("plan")
        if hasattr(view.life, "estimates")
        else None
    )
    body = [
        f"# Epic #{view.story} aggregate metrics",
        "",
        f"Closed at `{closed_at.isoformat()}` from planning snapshot `{view.snapshot.revision}`.",
        "Each row covers only the issue’s own evidence. Nested epic aggregate reports are excluded.",
        *(
            [
                f"Epic estimate · **{estimate.agent_hours:g} h** ({estimate.basis}, {estimate.phase})."
            ]
            if estimate
            else []
        ),
        "",
        "## Cost and token usage",
        "",
        "| Issue | Cached input | New input | Output | Source | Billed cost |",
        "| --- | ---: | ---: | ---: | --- | --- |",
        *usage_rows,
        "",
        "Totals use each issue’s latest direct Agent Cost snapshot when available and fall back to its per-turn receipts. The estimated subtotal prices the available per-turn evidence separately.",
        "",
        "### Estimated token cost (USD)",
        "",
        "| Provider | Model | Cached input | New input | Output | Priced turns | Recorded turns | Estimated subtotal | Rate evidence |",
        "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |",
        *estimate_rows,
        "",
        "Estimates reuse the Usage report’s per-turn calculations and pinned rate basis for each provider and model. Unpriced turns and additional charges are outside the subtotal. Billed cost is Unknown.",
        *(
            [f"{conflicts} conflicting turn identities were excluded."]
            if conflicts
            else []
        ),
        "",
        "## Effort, observed idle, review runtime, and delivery elapsed",
        "",
        "| Issue | Recorded effort | Effort coverage | Observed idle | Review runtime | Planning (UTC) | Closed (UTC) | Planning to close | Evidence |",
        "| --- | ---: | --- | ---: | ---: | --- | --- | ---: | --- |",
        *timing_rows,
        "",
        "Effort uses retained close outcomes or qualified agent-turn intervals when close outcomes lack effort. Observed idle merges overlapping registered intervals. Review runtime can overlap idle. Full timing coverage and owner wait may be Unknown.",
        "Planning-to-close is a calendar interval. The delivery-time projection uses the child close scope retained with the epic outcome.",
        "",
    ]
    return "\n".join(body).encode(), tuple(
        ReadExpectation(
            path=path, digest=sha256(raw).hexdigest() if raw is not None else None
        )
        for path, raw in sorted(reads.items())
    )

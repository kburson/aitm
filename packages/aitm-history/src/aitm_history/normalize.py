"""Conservative imported evidence. No inferred approval or native transition."""

import re
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal

SCHEMA = "aitm.history.story/v1"
PARSER = "timing-table/v1"
ESTIMATE = re.compile(
    r"(?:[-*]\s+)?(?:(refine|plan|close)\s+)?estimate\s*:\s*(?:(proposed|published)\s+)?(\d{1,8}(?:\.\d{1,8})?)\s*(?:h|hours?)",
    re.I,
)
HEADER = [
    "Timestamp",
    "Event",
    "Active",
    "Idle",
    "Δ Words",
    "Word Marker",
    "Description",
]
STAMP = "%Y-%m-%d %H:%M:%S %z"
SECONDS = re.compile(r"<!-- row-sec: a=(\d{1,10}) i=(\d{1,10}) -->\s*$")


@dataclass(frozen=True)
class Attestation:
    """Independent fixture authority. Live imports do not infer one from text."""

    issue_digest: str
    log_digest: str
    actor: int
    phase: str
    attempt: str


def reference(r):
    m = r["meta"]
    return dict(
        repository=m["repository_id"],
        issue_id=m["issue_id"],
        kind=m["kind"],
        item=m.get("comment_id", m["issue_id"]),
        url=m["url"],
        revision=[m["updated_at"], r["digest"]],
        created=m["created_at"],
        actor=m["actor_id"],
        body=m["body_sha256"],
    )


def estimates(body, reasons):
    values = []
    for n, line in enumerate((body or "").splitlines(), 1):
        text = line.strip().replace("**", "")
        match = ESTIMATE.fullmatch(text)
        if match:
            phase, kind, hours = match.groups()
            values.append(
                dict(
                    phase=(phase or "total").lower(),
                    basis=(kind or "unspecified").lower(),
                    hours=format(Decimal(hours).normalize(), "f"),
                    line=n,
                )
            )
        elif re.match(
            r"(?i)^(?:[-*]\s+)?(?:(?:refine|plan|close)\s+)?estimate\s*:", text
        ):
            reasons.add("unsupported-estimate")
    if not values:
        reasons.add("missing-estimate")
    for phase in {v["phase"] for v in values}:
        if len({v["hours"] for v in values if v["phase"] == phase}) > 1:
            reasons.add("conflicting-estimates")
    return values


def _duration(text):
    if text in ("", "0"):
        # Called only with exact row seconds. A blank display agrees only with zero.
        return 0
    if not re.fullmatch(r"(?:\d{1,8}[hms] *){1,3}", text):
        return None
    parts = re.findall(r"(\d+)([hms])", text)
    order = "".join(u for _, u in parts)
    if order not in ("h", "m", "s", "hm", "hs", "ms", "hms"):
        return None
    return sum(int(v) * {"h": 3600, "m": 60, "s": 1}[u] for v, u in parts)


def times(note, reasons):
    lines = (note["body"] or "").splitlines()
    headers = [i for i, line in enumerate(lines) if line.startswith("| Timestamp")]
    if len(headers) != 1 or not any(
        re.fullmatch(r"(?:#+\s*)?(?:⏱️?\s*)?Timing Log", s.strip())
        for s in lines[: headers[0]]
    ):
        reasons.add("unsupported-log")
        return []
    i = headers[0]
    header = [s.strip() for s in lines[i].strip("| ").split("|")]
    if header not in (HEADER, HEADER + ["Full Word Marker"]):
        reasons.add("unsupported-log")
        return []
    rows = []
    previous = None
    for j, line in enumerate(lines[i + 1 :], i + 2):
        if not line.startswith("|") or re.fullmatch(r"[|: -]+", line):
            continue
        cells = [s.strip() for s in line.split("|")]
        try:
            if len(cells) < len(header) + 2:
                raise ValueError
            when = datetime.strptime(cells[1], STAMP)
            elapsed = (when - previous).total_seconds() if previous else 0
        except (ValueError, OverflowError):
            reasons.add("malformed-time")
            continue
        if elapsed < 0:
            reasons.add("nonmonotonic")
        previous = when
        match = SECONDS.search(line)
        active = idle = None
        if match:
            active, idle = map(int, match.groups())
            if active + idle > elapsed:
                reasons.add("overlap")
            if (_duration(cells[3]), _duration(cells[4])) != (active, idle):
                reasons.add("unverified-duration")
        else:
            reasons.add("missing-seconds")
        phase, event = cells[2].split(":", 1) if ":" in cells[2] else ("", cells[2])
        rows.append(
            dict(
                line=j,
                at=when.isoformat(),
                phase=phase if phase in ("refine", "plan", "close") else None,
                event=event if event in ("start", "done") else "other",
                active=active,
                idle=idle,
            )
        )
    if not rows:
        reasons.add("empty-log")
    return rows


def normalize(issue, notes, *, authority=None, drift=False):
    m = issue["meta"]
    reasons = set()
    if drift:
        reasons.add("summary-count-drift")
    if any(r["meta"]["after_cutoff"] for r in [issue, *notes]):
        reasons.add("post-cutoff-edit")
    values = estimates(issue["body"], reasons)
    if m["state"] != "closed" or m["state_reason"] != "completed" or not m["closed_at"]:
        reasons.add("unproved-outcome")
    if not notes:
        reasons.add("missing-log")
    if len(notes) > 1:
        reasons.add("competing-logs")
    logs = [dict(source=reference(n), rows=times(n, reasons)) for n in notes]
    trusted = (
        authority is not None
        and len(notes) == 1
        and authority.attempt
        and authority.phase in ("refine", "plan", "close")
        and authority.issue_digest == issue["digest"]
        and authority.log_digest == notes[0]["digest"]
        and authority.actor == m["actor_id"] == notes[0]["meta"]["actor_id"]
    )
    if not trusted:
        reasons.add("unproved-attribution")
    rows = logs[0]["rows"] if len(logs) == 1 else []
    if (
        len(rows) != 2
        or [r["event"] for r in rows] != ["start", "done"]
        or not rows[0]["phase"]
        or rows[0]["phase"] != rows[1]["phase"]
    ):
        reasons.add("unproved-boundary")
    else:
        start, done = rows
        begin, end = (datetime.fromisoformat(r["at"]) for r in rows)
        span = (end - begin).total_seconds()
        if not (
            span > 0
            and start["active"] == start["idle"] == done["idle"] == 0
            and done["active"] == span
        ):
            reasons.add("unproved-duration")
        if not (
            m["closed_at"]
            and end <= datetime.fromisoformat(m["closed_at"])
            and end <= datetime.fromisoformat(notes[0]["meta"]["updated_at"])
        ):
            reasons.add("unproved-close")
        if not (
            datetime.fromisoformat(m["updated_at"]) < begin
            and len(
                [
                    v
                    for v in values
                    if v["basis"] == "published" and v["phase"] == start["phase"]
                ]
            )
            == 1
        ):
            reasons.add("unproved-chronology")
        if trusted and authority.phase != start["phase"]:
            reasons.add("phase-mismatch")
    if not trusted:
        reasons.add("unproved-chronology")
    disputed = {
        "unverified-duration",
        "conflicting-estimates",
        "competing-logs",
        "malformed-time",
        "nonmonotonic",
        "overlap",
    }
    coverage = (
        "complete"
        if not reasons
        else "disputed"
        if disputed & reasons
        else "partial"
        if any(log["rows"] for log in logs)
        else "unknown"
    )
    return dict(
        schema=SCHEMA,
        parser=PARSER,
        origin="imported",
        number=m["number"],
        title=m["title"],
        labels=m["labels"],
        state=m["state"],
        closed_at=m["closed_at"],
        outcome=m["state_reason"],
        source=reference(issue),
        estimates=values,
        logs=logs,
        coverage=coverage,
        reasons=sorted(reasons),
        eligible=not reasons,
        attempt=authority.attempt if trusted else None,
        actual_seconds=rows[-1]["active"] if not reasons else None,
    )

"""Read direct Agent Cost records and the Usage package's pinned story reports."""

import re
from collections import defaultdict
from dataclasses import dataclass, replace
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from hashlib import sha256
from json import dumps, loads
from pathlib import PurePosixPath

type Tokens = tuple[int | None, int | None, int | None]
_TOKEN_FIELDS = ("cached_input", "new_input", "output")
_COMMIT = re.compile(r"(?:[0-9a-f]{40}|[0-9a-f]{64})")
_DIGEST = re.compile(r"[0-9a-f]{64}")
_LABEL = re.compile(r"[a-zA-Z0-9][a-zA-Z0-9._:-]{0,127}")
_USD = re.compile(r"(?:0|[1-9][0-9]{0,23})(?:\.[0-9]{1,18})?")
_UNKNOWN: Tokens = (None, None, None)


def object_json(raw: bytes) -> dict:
    def distinct(pairs):
        obj = dict(pairs)
        if len(obj) != len(pairs):
            raise ValueError("Repeated fields in metrics evidence")
        return obj

    try:
        data = loads(raw, object_pairs_hook=distinct)
    except (ValueError, RecursionError):
        return {}
    return data if isinstance(data, dict) else {}


def sum_tokens(rows) -> Tokens:
    columns = tuple(zip(*rows))
    return (
        tuple(
            sum(known)
            if (known := tuple(value for value in column if value is not None))
            else None
            for column in columns
        )
        if columns
        else _UNKNOWN
    )


def historical_tokens(raw: bytes) -> Tokens:
    """Read measured columns independently from the newest direct Agent Cost table."""
    counts = []
    for line in raw.decode("utf-8", errors="replace").splitlines():
        parts = [value.strip() for value in line.strip("|").split("|")]
        if not line.startswith("|") or len(parts) != 6:
            continue
        label, *columns, _, _ = parts
        if label.strip("* ").lower().startswith(("total", "subtotal")):
            continue
        counts.append(
            tuple(
                int(value)
                if re.fullmatch(r"[0-9]{1,18}", value := cell.replace(",", ""))
                else None
                for cell in columns
            )
        )
    return sum_tokens(counts)


def _canonical(value: dict) -> bytes:
    return (
        dumps(
            value,
            sort_keys=True,
            separators=(",", ":"),
            ensure_ascii=True,
            allow_nan=False,
        )
        + "\n"
    ).encode("ascii")


def _digest(raw: bytes) -> str:
    return sha256(raw).hexdigest()


def _match(pattern, value) -> bool:
    return isinstance(value, str) and pattern.fullmatch(value) is not None


def _count(value: object) -> bool:
    return type(value) is int and 0 <= value < 2**100


def _as_utc(value: str) -> datetime:
    stamp = datetime.fromisoformat(value)
    if stamp.utcoffset() != UTC.utcoffset(stamp):
        raise ValueError("Expected a UTC Usage cut-off")
    return stamp


@dataclass(frozen=True, slots=True)
class Turn:
    story: int
    source: str
    identity: str
    revision: int
    provider: str
    model: str
    tokens: Tokens
    estimate: Decimal | None


@dataclass(frozen=True, slots=True)
class UsageReport:
    path: str
    cutoff: datetime
    planning_commit: str
    turns: tuple[Turn, ...]
    rate_sha256: str
    engagement_us: int | None
    engagement_coverage: str
    timing_digests: tuple[tuple[str, str], ...]
    held_turns: tuple[tuple[str, int], ...]


def _turn(story, path, raw) -> Turn | None:
    if raw["exclusion"] is not None or raw["usage_scope"] != "bounded":
        return None
    provider, model = raw["provider"], raw["model"]
    if not _match(_LABEL, provider) or not _match(_LABEL, model):
        return None
    counts = tuple(raw["tokens"][key] for key in _TOKEN_FIELDS)
    if any(value is not None and not _count(value) for value in counts):
        return None
    price = raw["api_estimate_usd"]
    return Turn(
        story,
        path,
        raw["identity"],
        raw["revision"],
        provider,
        model,
        counts,
        Decimal(price)
        if _match(_USD, price)
        and raw["coverage"] == "complete"
        and raw["outcome"] == "completed"
        and None not in counts
        else None,
    )


def read_usage_report(
    story: int, path: str, raw: bytes, closed_at: datetime
) -> UsageReport | None:
    """Reuse published per-turn pricing rather than applying rates to story totals."""
    if not 0 < len(raw) <= 16 * 1024 * 1024:
        return None
    try:
        record = object_json(raw)
        identity = record.pop("report_id")
        manifest, report, text = record["manifest"], record["report"], record["text"]
        if (
            record["schema"] != "aitm.story-effort-report/v1"
            or record["renderer"] != "story-effort-text/v1"
            or manifest["story"] != story
            or _digest(_canonical(record)) != identity
            or PurePosixPath(path).name != f"{identity}.json"
            or _canonical(record | {"report_id": identity}) != raw
            or record["digests"]
            != {
                "manifest": _digest(_canonical(manifest)),
                "report": _digest(_canonical(report)),
                "text": _digest(text.encode("ascii")),
            }
            or not _match(_DIGEST, manifest["rate_sha256"])
            or not _match(_COMMIT, manifest["planning_commit"])
            or report["api_price_basis"] != "standard-api-equivalent"
        ):
            return None
        cutoff = _as_utc(manifest["window"]["cutoff_utc"])
        if cutoff > closed_at:
            return None
        descriptors = manifest["inputs"]["receipts"]
        rows = report["turns"]
        admitted = {(row["identity"], row["revision"]) for row in descriptors}
        measured = {(row["identity"], row["revision"]) for row in rows}
        if (
            admitted != measured
            or len(admitted) != len(descriptors)
            or len(measured) != len(rows)
            or any(
                not _match(_DIGEST, key) or type(revision) is not int or revision < 1
                for key, revision in measured
            )
        ):
            return None
        holds = [
            (row["identity"], row["revision"])
            for row in manifest["inputs"].get("excluded", ())
            if row["reason"] in ("withdrawn", "disputed")
        ]
        turns = []
        for row in rows:
            turn = _turn(story, path, row)
            if turn is None:
                holds.append((row["identity"], row["revision"]))
            else:
                turns.append(turn)
        held = tuple(
            (key, rev)
            for key, rev in holds
            if _match(_DIGEST, key) and type(rev) is int and rev > 0
        )
        timing = tuple(
            (item["path"], item["sha256"])
            for item in manifest["inputs"]["timing"]
            if isinstance(item["path"], str) and _match(_DIGEST, item["sha256"])
        )
        engagement = report["engagement_us"]
        coverage = report["engagement_coverage"]["status"]
        return UsageReport(
            path,
            cutoff,
            manifest["planning_commit"],
            tuple(turns),
            manifest["rate_sha256"],
            engagement
            if _count(engagement)
            and engagement <= timedelta.max // timedelta(microseconds=1)
            and coverage in ("complete", "partial")
            else None,
            coverage,
            timing,
            held,
        )
    except (
        KeyError,
        AttributeError,
        TypeError,
        ValueError,
        OverflowError,
        RecursionError,
    ):
        return None


def supported_turns(reports: list[UsageReport]) -> tuple[tuple[Turn, ...], int]:
    """Select the latest revision and rule out conflicting ownership or counters."""
    groups = defaultdict(list)
    held = {}
    for report in reports:
        for key, revision in report.held_turns:
            held[key] = max(
                (revision, report.cutoff), held.get(key, (revision, report.cutoff))
            )
        for turn in report.turns:
            groups[turn.identity].append((report.cutoff, turn))
    selected = []
    conflicts = 0
    for group in groups.values():
        revision = max(turn.revision for _, turn in group)
        latest = [(cutoff, turn) for cutoff, turn in group if turn.revision == revision]
        same_scope = len({(turn.story, turn.provider) for _, turn in group}) == 1
        same_counts = len({(turn.model, turn.tokens) for _, turn in latest}) == 1
        cutoff, turn = max(latest, key=lambda pair: (pair[0], pair[1].source))
        if turn.identity in held and held[turn.identity] >= (revision, cutoff):
            continue
        if not same_scope or not same_counts:
            conflicts += 1
            continue
        estimates = {item.estimate for stamp, item in latest if stamp == cutoff}
        selected.append(turn if len(estimates) == 1 else replace(turn, estimate=None))
    return tuple(selected), conflicts

"""Read immutable story evidence and validate prospective planning registrations."""

import argparse
import hashlib
import json
import os
import re
import subprocess
from collections import defaultdict
from dataclasses import dataclass, replace
from datetime import UTC, datetime
from decimal import Decimal
from pathlib import Path
from typing import Any

if __package__:
    from .capture_audit import check_capture
    from .filesystem import DashboardFilesystem
else:
    from capture_audit import check_capture
    from filesystem import DashboardFilesystem

_FILESYSTEM = DashboardFilesystem()

MAX_BLOB = 2 * 1024 * 1024
TIMING_SCHEMA = "aitm.story-timing-receipt/v1"
USAGE_SCHEMA = "aitm.story-usage-receipt/v1"
SCHEMAS = {"story-timing-receipt": TIMING_SCHEMA, "story-usage-receipt": USAGE_SCHEMA}
LEGACY_PATH = "attachments/2026-11-10-actual-backfill.json"
LEGACY_SHA256 = "8d619b606cfd0142c46da7402ee52c20b95d3a78725894c12cc385309342b139"
COVERAGES = {"complete", "partial", "unknown"}
CLOCK_BOUNDARIES = {"clock-start", "clock-resume", "clock-release"}
COST_SOURCE_KINDS = {
    "verified-billed": {"billing-statement", "invoice"},
    "estimated": {"usage-and-rates"},
}
WAIT_REASONS = {"user", "tool", "ci", "review", "other"}
KINDS = CLOCK_BOUNDARIES | {
    "blocked-wait",
    "delivery-window",
    "orchestration-window",
    "orchestration-coverage",
    "agent-turn",
    "tool",
    "owner-wait",
    "idle",
    "owner-request",
    "owner-response",
    "workflow-start",
    "workflow-delivered",
    "pending-wait",
    "missing",
}
STATES = {
    "backlog",
    "refine",
    "ready-for-plan",
    "plan",
    "develop",
    "test",
    "review",
    "rework",
    "retro",
    "done",
    "blocked",
    "on-hold",
    "cancelled",
    "draft",
    "ready-for-dev",
}
SHA1 = re.compile(r"[0-9a-f]{40}")
SHA256 = re.compile(r"[0-9a-f]{64}")
TOKEN = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.:-]{0,127}")
BATCH = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{0,95}")
UTC_STAMP = re.compile(
    r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d{1,6})?(?:Z|\+00:00)"
)
ROOT = re.compile(r"\.aitm/stories/([0-9]{3,})/([1-9][0-9]{0,11})/(.+)")
RECEIPT_PATH = re.compile(
    r"attachments/timing/([A-Za-z0-9][A-Za-z0-9_-]{0,95})-([1-9][0-9]{0,11})\.json"
)


@dataclass(frozen=True)
class Gap:
    story: int
    code: str
    source: str


@dataclass(frozen=True)
class Story:
    id: int
    title: str
    state: str | None
    state_source: str | None
    path: str
    kind: str | None = None


@dataclass(frozen=True)
class Estimate:
    agent_hours: Decimal | None
    size: str | None
    phase: str | None
    roles: tuple[str, ...] | None
    source: str
    measure_basis: str = "effort"
    whole_story: bool = False
    occurred_at: datetime | None = None


@dataclass(frozen=True)
class Event:
    story: int
    kind: str
    timestamp: datetime
    data: dict[str, Any]
    source: str
    recorded_at: datetime
    actor: dict[str, Any] | None
    version: int | None
    provenance: dict[str, Any] | None
    operation_id: str | None = None
    close_receipt: str | None = None


@dataclass(frozen=True)
class Registration:
    story: int
    project: str
    kind: str
    path: str
    sha256: str
    batch: str
    source: str
    recorded_at: datetime

    @property
    def identity(self):
        return self.project, self.kind, self.sha256


@dataclass(frozen=True)
class Receipt:
    registration: Registration
    schema: str
    recorded_at: datetime
    source: dict[str, str]
    observations: tuple[dict[str, Any], ...] = ()
    selector: dict[str, Any] | None = None
    usage: dict[str, Any] | None = None
    coverage: str | None = None
    verification: dict[str, Any] | None = None
    supersedes: str | None = None

    @property
    def batch(self):
        return self.registration.batch


@dataclass(frozen=True)
class PlanningTree:
    commit: str
    commit_time: datetime
    as_of: datetime
    stories: dict[int, Story]
    events: tuple[Event, ...]
    estimates: dict[int, Estimate]
    parents: dict[int, int]
    descendants: dict[int, tuple[int, ...]]
    registrations: tuple[Registration, ...]
    receipts: tuple[Receipt, ...]
    legacy_seed: bytes | None
    gaps: tuple[Gap, ...]
    _claims: dict[tuple[int, str], tuple[Registration, ...]]
    _blobs: dict[str, "_Blob"]


def _check(condition, reason):
    if not condition:
        raise ValueError(reason)


def _pattern(value, expression):
    return isinstance(value, str) and expression.fullmatch(value) is not None


def _number(value):
    return type(value) is int and value > 0


def _stamp(value):
    _check(_pattern(value, UTC_STAMP), "expected a UTC timestamp")
    return datetime.fromisoformat(value).astimezone(UTC)


def _object(pairs):
    result = {}
    for key, value in pairs:
        _check(key not in result, "duplicate JSON key")
        result[key] = value
    return result


def _nonfinite(_):
    raise ValueError("non-finite JSON number")


def _json(raw, **options):
    return json.loads(
        raw.decode("utf-8"),
        object_pairs_hook=_object,
        parse_constant=_nonfinite,
        **options,
    )


def _fields(obj, required, optional=()):
    _check(
        isinstance(obj, dict)
        and set(required) <= obj.keys() <= set(required) | set(optional),
        "missing or unsupported fields",
    )


def _source(obj):
    _fields(obj, (), ("ref", "sha256"))
    _check(obj, "missing source evidence")
    if "ref" in obj:
        _check(_pattern(obj["ref"], TOKEN), "unsafe source reference")
    if "sha256" in obj:
        _check(_pattern(obj["sha256"], SHA256), "invalid source digest")


def _coverage(value):
    _check(isinstance(value, str) and value in COVERAGES, "invalid coverage")


def _timing(row, recorded, source):
    _fields(
        row,
        (
            "observation_id",
            "actor",
            "phase",
            "role",
            "kind",
            "coverage",
            "basis",
            "start_utc",
            "end_utc",
        ),
        (
            "turn",
            "attempt",
            "source",
            "missing_reason",
            "recorded_at_utc",
            "wait_reason",
            "capture",
        ),
    )
    for key in ("observation_id", "actor", "basis"):
        _check(_pattern(row[key], TOKEN), "invalid observation identity or basis")
    for key in ("phase", "role", "turn", "attempt", "missing_reason"):
        _check(
            row.get(key) is None or _pattern(row[key], TOKEN),
            "invalid observation scope",
        )
    _check(
        isinstance(row["kind"], str) and row["kind"] in KINDS,
        "invalid observation kind",
    )
    _coverage(row["coverage"])
    if "source" in row:
        _source(row["source"])
    row_time = _stamp(row["recorded_at_utc"]) if "recorded_at_utc" in row else recorded
    start, end = tuple(
        _stamp(row[key]) if row[key] is not None else None
        for key in ("start_utc", "end_utc")
    )
    _check(
        all(bound is None or bound.microsecond % 1000 == 0 for bound in (start, end)),
        "expected millisecond occurrence precision",
    )
    _check(start is None or end is None or start < end, "reversed or empty interval")
    if "recorded_at_utc" in row:
        _check(
            all(bound is None or bound <= row_time for bound in (start, end)),
            "observation occurs after its recording",
        )
    if row["kind"] in {
        "delivery-window",
        "orchestration-window",
        "orchestration-coverage",
    }:
        _check(start is not None and end is not None, "delivery window must be bounded")
        _check(
            row["basis"] == "verified-" + row["kind"],
            "delivery coverage must be explicit",
        )
        _check(
            row["role"]
            in {"delivery-agent", "implementer", "coordinator", "orchestrator"},
            "delivery coverage must name the accountable agent",
        )
        _check(
            "sha256" in row.get("source", {}) or "sha256" in source,
            "delivery coverage requires a source digest",
        )
        if row["coverage"] == "complete":
            capture = row.get("capture")
            check_capture(capture)
            records = sorted(capture["records"], key=lambda event: event["cursor"])
            stamps = [_stamp(event.get("at_utc")) for event in records]
            _check(
                stamps[0] == start
                and stamps[-1] == end
                and stamps == sorted(stamps)
                and all(stamp.microsecond % 1000 == 0 for stamp in stamps),
                "capture checkpoints disagree with window occurrence bounds",
            )
    elif "capture" in row:
        raise ValueError("capture trace requires a delivery window")
    if row["kind"] in CLOCK_BOUNDARIES:
        _check(row.get("turn") is not None, "clock boundary requires a window ID")
        release = row["kind"] == "clock-release"
        _check(
            start is None if release else end is None,
            "invalid clock boundary timestamp",
        )
    if row["kind"] == "blocked-wait":
        reason = row.get("wait_reason")
        _check(
            isinstance(reason, str) and reason in WAIT_REASONS,
            "invalid blocked wait reason",
        )
    else:
        _check("wait_reason" not in row, "unexpected wait reason")
    if start is None or end is None:
        boundary = row["kind"] in CLOCK_BOUNDARIES | {
            "owner-request",
            "owner-response",
            "workflow-start",
            "workflow-delivered",
        }
        if not (boundary and ((start is None) != (end is None))):
            _check(
                row["coverage"] != "complete" and row.get("missing_reason"),
                "missing boundary reason",
            )
    return row_time, start, end


def _selector(obj, project):
    _fields(
        obj,
        (
            "project",
            "report_id",
            "window_start_utc",
            "window_end_utc",
            "cutoff_utc",
            "rate_card",
            "pricing_basis",
        ),
    )
    _check(obj["project"] == project, "selector project mismatch")
    for key in ("report_id", "rate_card", "pricing_basis"):
        _check(_pattern(obj[key], TOKEN), "invalid report identity or pricing basis")
    start, end, cutoff = (
        _stamp(obj[key]) for key in ("window_start_utc", "window_end_utc", "cutoff_utc")
    )
    _check(start < end <= cutoff, "invalid report window")
    return cutoff


def _usage(obj, registration):
    direct = obj["usage"]
    _fields(direct, ("tokens", "priced_usd"), ("cost_kind",))
    kind = direct.get("cost_kind")
    _check(
        "cost_kind" not in direct
        or isinstance(kind, str)
        and kind in COST_SOURCE_KINDS,
        "invalid cost kind",
    )
    _check(
        isinstance(direct["tokens"], dict)
        and all(
            _pattern(key, TOKEN) and type(value) is int and value >= 0
            for key, value in direct["tokens"].items()
        ),
        "invalid token quantities",
    )
    price = direct["priced_usd"]
    _check(
        price is None
        or _pattern(price, re.compile(r"(?:0|[1-9][0-9]{0,19})(?:\.[0-9]{1,18})?")),
        "invalid decimal USD",
    )
    _coverage(obj["coverage"])
    cutoff = _selector(obj["selector"], registration.project)
    record = obj.get("verification")
    if kind is not None:
        _check(
            isinstance(record, dict), "tagged cost requires independent verification"
        )
        source_kind = record.get("source_kind")
        _check(
            isinstance(source_kind, str) and source_kind in COST_SOURCE_KINDS[kind],
            "cost kind requires matching verification source",
        )
    if record is not None:
        _fields(
            record,
            (
                "operator_ref",
                "verified_at_utc",
                "source_report_id",
                "source_sha256",
                "verified_story",
                "selector",
                "pricing_basis",
                "coverage",
                "sanitized_data_sha256",
            ),
            ("source_kind",) if kind is not None else (),
        )
        _check(_pattern(record["operator_ref"], TOKEN), "invalid operator reference")
        _check(
            _pattern(record["source_sha256"], SHA256)
            and record["source_sha256"]
            == obj["source"].get("sha256", record["source_sha256"]),
            "verification source digest mismatch",
        )
        _check(
            type(record["verified_story"]) is int
            and record["verified_story"] == registration.story
            and record["selector"] == obj["selector"]
            and record["source_report_id"] == obj["selector"]["report_id"]
            and record["pricing_basis"] == obj["selector"]["pricing_basis"]
            and record["coverage"] == obj["coverage"],
            "verification scope mismatch",
        )
        encoded = json.dumps(
            direct, sort_keys=True, separators=(",", ":"), ensure_ascii=False
        ).encode()
        _check(
            record["sanitized_data_sha256"] == hashlib.sha256(encoded).hexdigest(),
            "sanitized usage digest mismatch",
        )
        verified = _stamp(record["verified_at_utc"])
        _check(verified >= cutoff, "verification precedes report cutoff")
        return verified
    return cutoff


def _registration(event):
    obj = event.data
    _check(
        event.kind == "core.evidence.recorded", "expected a core evidence registration"
    )
    actor_kind = (event.actor or {}).get("kind")
    provenance = event.provenance or {}
    _check(
        event.version == 0
        and provenance.get("route") == "manual-bootstrap"
        and provenance.get("runtime_transition") is False
        and isinstance(actor_kind, str)
        and actor_kind in {"human", "agent", "tool"},
        "expected a v0 manual-bootstrap registration with a known actor kind",
    )
    _fields(obj, ("kind", "path", "sha256", "scope"))
    kind = obj["kind"]
    _check(isinstance(kind, str) and kind in SCHEMAS, "unsupported registration kind")
    match = (
        RECEIPT_PATH.fullmatch(obj["path"]) if isinstance(obj["path"], str) else None
    )
    _check(match and int(match[2]) == event.story, "noncanonical receipt path")
    _check(_pattern(obj["sha256"], SHA256), "invalid receipt digest")
    _fields(obj["scope"], ("story", "project"))
    story = obj["scope"]["story"]
    project = obj["scope"]["project"]
    _check(
        type(story) is int and story == event.story and _pattern(project, TOKEN),
        "registration scope mismatch",
    )
    return Registration(
        story,
        project,
        kind,
        obj["path"],
        obj["sha256"],
        match[1],
        event.source,
        event.recorded_at,
    )


class _FutureReceipt(ValueError):
    pass


def validate_receipt(
    raw: bytes, registration: Registration, *, as_of: datetime | None = None
) -> Receipt:
    """Validate the registered exact bytes; leave time aggregation and Cost assurance to projectors."""
    path = (
        RECEIPT_PATH.fullmatch(registration.path)
        if isinstance(registration.path, str)
        else None
    )
    _check(
        path
        and _number(registration.story)
        and int(path[2]) == registration.story
        and path[1] == registration.batch
        and _pattern(registration.project, TOKEN),
        "noncanonical receipt path or scope",
    )
    _check(len(raw) <= MAX_BLOB, "receipt exceeds byte limit")
    _check(
        hashlib.sha256(raw).hexdigest() == registration.sha256,
        "receipt digest mismatch",
    )
    obj = _json(raw)
    _check(
        isinstance(obj, dict)
        and obj.get("schema") == SCHEMAS.get(registration.kind)
        and registration.kind in SCHEMAS,
        "unsupported or mismatched schema",
    )
    base = ("schema", "project", "subject", "batch", "recorded_at_utc", "source")
    timing = obj["schema"] == TIMING_SCHEMA
    _fields(
        obj,
        base + (("observations",) if timing else ("selector", "usage", "coverage")),
        ("supersedes",) if timing else ("verification", "supersedes"),
    )
    _check(
        obj["project"] == registration.project
        and type(obj["subject"]) is int
        and obj["subject"] == registration.story
        and obj["batch"] == registration.batch,
        "receipt scope mismatch",
    )
    _check(_pattern(obj["batch"], BATCH), "invalid batch identity")
    _source(obj["source"])
    recorded = _stamp(obj["recorded_at_utc"])
    supersedes = obj.get("supersedes")
    _check(
        supersedes is None or _pattern(supersedes, SHA256),
        "invalid superseded receipt digest",
    )
    observations = obj.get("observations", [])
    _check(
        isinstance(observations, list) and (not timing or observations),
        "missing observations",
    )
    if timing:
        latest = max(
            [
                recorded,
                *(
                    bound
                    for row in observations
                    for bound in _timing(row, recorded, obj["source"])
                    if bound is not None
                ),
            ]
        )
    else:
        latest = max(recorded, _usage(obj, registration))
    if as_of is not None and latest > as_of:
        raise _FutureReceipt("receipt includes facts beyond the as-of cutoff")
    _check(
        latest <= recorded <= registration.recorded_at,
        "receipt chronology exceeds recording or registration",
    )
    return Receipt(
        registration,
        obj["schema"],
        recorded,
        obj["source"],
        tuple(observations),
        obj.get("selector"),
        obj.get("usage"),
        obj.get("coverage"),
        obj.get("verification"),
        supersedes,
    )


@dataclass(frozen=True)
class _Blob:
    mode: str
    oid: str
    size: int | None


class _Git:
    def __init__(self, repo: Path, *, executable: Path | None = None):
        self.repo = repo.resolve(strict=True)
        if executable is not None and not executable.is_absolute():
            raise ValueError("Expected an absolute dashboard Git executable")
        self.executable = "git" if executable is None else str(executable)
        self.env = {
            key: val for key, val in os.environ.items() if not key.startswith("GIT_")
        }
        self.env.update(
            GIT_NO_LAZY_FETCH="1",
            GIT_NO_REPLACE_OBJECTS="1",
            GIT_OPTIONAL_LOCKS="0",
            GIT_CONFIG_NOSYSTEM="1",
            GIT_CONFIG_GLOBAL=os.devnull,
            GIT_ALLOW_PROTOCOL="",
        )
        config = (
            self.run("config", "--null", "--name-only", "--list").lower().split(b"\0")
        )
        objects = Path(
            os.fsdecode(
                self.run(
                    "rev-parse", "--path-format=absolute", "--git-path", "objects"
                ).rstrip(b"\n")
            )
        )
        _check(
            not any(
                key in {b"extensions.partialclone", b"extensions.partialclonefilter"}
                or (
                    key.startswith(b"remote.")
                    and key.endswith((b".promisor", b".partialclonefilter"))
                )
                for key in config
            )
            and not any((objects / "pack").glob("*.promisor"))
            and not (objects / "info" / "alternates").exists(),
            "partial or promisor repositories and alternate object stores are unsupported",
        )

    def run(self, *args):
        result = subprocess.run(
            [self.executable, "-C", str(self.repo), *args],
            env=self.env,
            capture_output=True,
            check=False,
        )
        _check(
            result.returncode == 0,
            f"Git could not read {args[0]} from the supplied repository",
        )
        return result.stdout

    def commit_bytes(self, pin: str) -> bytes:
        _check(
            self.run("cat-file", "-t", pin) == b"commit\n",
            "expected a direct commit object",
        )
        _check(
            int(self.run("cat-file", "-s", pin)) <= MAX_BLOB,
            "commit exceeds byte limit",
        )
        return self.run("cat-file", "commit", pin)

    def tree(self, pin):
        result = {}
        for entry in self.run(
            "ls-tree", "-r", "-l", "-z", pin, "--", ".aitm/stories"
        ).split(b"\0"):
            if not entry:
                continue
            meta, _, path = entry.partition(b"\t")
            try:
                path = path.decode("utf-8")
            except UnicodeDecodeError:
                continue
            mode, _, oid, size = meta.decode("ascii").split()
            result[path] = _Blob(mode, oid, None if size == "-" else int(size))
        return result

    def read(self, blob):
        _check(
            blob.mode in {"100644", "100755"}
            and blob.size is not None
            and blob.size <= MAX_BLOB,
            "expected a bounded regular Git blob",
        )
        return self.run("cat-file", "blob", blob.oid)


def _root(story):
    return f".aitm/stories/{story // 100:03d}/{story}/"


def _header(raw):
    text = raw.decode("utf-8")
    rows = text.splitlines()
    _check(rows and rows[0] == "---" and "---" in rows[1:], "missing story frontmatter")
    header = {}
    for line in rows[1 : rows.index("---", 1)]:
        key, sep, value = line.partition(":")
        if sep and key in {
            "id",
            "title",
            "kind",
            "state",
            "parent",
            "children",
            "estimate",
            "updated",
            "created",
        }:
            _check(key not in header, "duplicate frontmatter key")
            header[key] = value.strip()
    return header


def _header_value(header, key):
    value = header.get(key, "null")
    if (
        value.startswith(('"', "[", "{"))
        or value == "null"
        or re.fullmatch(r"[0-9]+", value)
    ):
        return _json(value.encode(), parse_float=Decimal)
    return value


def _header_estimate(value):
    try:
        return _header_value({"estimate": value}, "estimate")
    except json.JSONDecodeError:
        match = re.fullmatch(
            r"\{\s*agent-hours:\s*(null|[0-9]+(?:\.[0-9]+)?),\s*size:\s*(null|[A-Za-z0-9]+)\s*\}",
            value,
        )
        _check(match, "unsupported estimate frontmatter")
        return {
            "agent-hours": None if match[1] == "null" else Decimal(match[1]),
            "size": None if match[2] == "null" else match[2],
        }


def _event(row, story, source):
    _check(
        isinstance(row, dict)
        and type(row.get("story")) is int
        and row["story"] == story
        and _number(story)
        and isinstance(row.get("data"), dict)
        and _pattern(row.get("type"), TOKEN),
        "event identity does not match its story",
    )
    stamp = _stamp(row.get("ts"))
    recorded = _stamp(row["recorded_at_utc"]) if "recorded_at_utc" in row else stamp
    _check(stamp <= recorded, "event occurred after its recording")
    return Event(
        story,
        row["type"],
        stamp,
        row["data"],
        source,
        recorded,
        row["actor"] if isinstance(row.get("actor"), dict) else None,
        row["v"] if type(row.get("v")) is int else None,
        row["provenance"] if isinstance(row.get("provenance"), dict) else None,
        row["operation_id"] if _pattern(row.get("operation_id"), TOKEN) else None,
    )


def _estimate(obj, key, source, *, occurred_at: datetime | None = None):
    _check(isinstance(obj, dict), "invalid estimate")
    _check(not ("hours" in obj and key in obj), "ambiguous estimate hours")
    modern = "hours" in obj
    hours, size, scope = (
        obj.get("hours" if modern else key),
        obj.get("size"),
        obj.get("scope"),
    )
    basis = obj.get("basis", "clock" if modern else "effort")
    _check(
        isinstance(basis, str) and basis in {"clock", "delivery", "effort"},
        "invalid estimate basis",
    )
    _check(
        hours is None
        or (
            type(hours) in {int, float, Decimal}
            and Decimal(str(hours)).is_finite()
            and hours >= 0
        ),
        "invalid estimate hours",
    )
    _check(size is None or _pattern(size, TOKEN), "invalid estimate size")
    phase = (
        scope.get("phase")
        if isinstance(scope, dict)
        else obj.get("phase")
        if basis == "delivery"
        else None
    )
    roles = scope.get("roles") if isinstance(scope, dict) else None
    _check(phase is None or _pattern(phase, TOKEN), "invalid estimate phase")
    _check(
        roles is None
        or (isinstance(roles, list) and all(_pattern(role, TOKEN) for role in roles)),
        "invalid estimate roles",
    )
    return Estimate(
        None if hours is None else Decimal(str(hours)),
        size,
        phase,
        None if roles is None else tuple(sorted(set(roles))),
        source,
        basis,
        basis == "delivery"
        or isinstance(scope, dict)
        and scope.get("measure_scope") == "story",
        occurred_at,
    )


def _close_receipt(event, git, blobs):
    if (
        event.version != 1
        or event.kind != "core.outcome.recorded"
        or not event.operation_id
    ):
        return event
    refs = event.data.get("proof_refs")
    if event.data.get("phase") != "close" or not isinstance(refs, list):
        return event
    path = _root(event.story) + f"evidence/closeout/{event.operation_id}.json"
    blob = blobs.get(path)
    if blob is None:
        return event
    try:
        raw = git.read(blob)
        receipt = _json(raw)
        if (
            isinstance(receipt, dict)
            and receipt.get("schema") == "aitm.close-receipt/v1"
            and receipt.get("operation") == event.operation_id
            and receipt.get("story") == event.story
            and receipt.get("workflow") == event.data.get("workflow")
            and receipt.get("disposition") == event.data.get("disposition")
            and "close-receipt:" + hashlib.sha256(raw).hexdigest() in refs
        ):
            return replace(event, close_receipt=path)
    except (ValueError, RecursionError):
        pass
    return event


def _native_state(row):
    if row.version != 1:
        return None
    if row.kind == "core.state.changed":
        to = row.data.get("to")
    elif row.kind == "core.story.graduated":
        to = row.data.get("initial_state")
    else:
        return None
    if not isinstance(to, dict):
        return None
    names = [to.get("state_id"), to.get("label")]
    for name in names:
        if not isinstance(name, str):
            continue
        state = name.strip().lower().replace("_", "-").replace(" ", "-")
        if state == "ready-for-planning":
            state = "ready-for-plan"
        if state in STATES:
            return state
    return None


def _native_record(prefix, seen, payload, encoded):
    """Mirror Core's sequence and prefix invariants at the projection boundary."""
    identifier = payload.get("id")
    _check(_pattern(identifier, TOKEN), "missing native event identity")
    if identifier in seen:
        _check(seen[identifier] == encoded, "conflicting native event replay")
        return False
    _check(
        type(payload.get("sequence")) is int
        and payload["sequence"] == len(seen) + 1
        and payload.get("prior_log_digest") == prefix.hexdigest(),
        "native event sequence or prefix is discontinuous",
    )
    seen[identifier] = encoded
    prefix.update(encoded.removesuffix(b"\n") + b"\n")
    return True


def _facts(git, blobs, as_of, gaps):
    stories, estimates, events = {}, {}, []
    own_parents, child_claims = {}, defaultdict(set)
    for path, blob in sorted(blobs.items()):
        match = ROOT.fullmatch(path)
        if not match or match[3] != "story.md":
            continue
        story = int(match[2])
        if _root(story) + "story.md" != path:
            continue
        try:
            header = _header(git.read(blob))
            title = _header_value(header, "title")
            _check(
                type(_header_value(header, "id")) is int
                and _header_value(header, "id") == story
                and isinstance(title, str)
                and title.strip(),
                "invalid story identity",
            )
            if "created" in header and _stamp(_header_value(header, "created")) > as_of:
                gaps.append(Gap(story, "future-story", path))
                continue
        except (ValueError, RecursionError):
            gaps.append(Gap(story, "invalid-story", path))
            continue
        journal = _root(story) + "events.jsonl"
        rows = []
        if journal in blobs:
            try:
                raw = git.read(blobs[journal])
            except ValueError:
                gaps.append(Gap(story, "invalid-journal", journal))
                raw = b""
            native_prefix, native_seen = hashlib.sha256(), {}
            native_intact = True
            for line, entry in enumerate(raw.splitlines(keepends=True), 1):
                if not entry.strip():
                    continue
                source = f"{journal}:{line}"
                try:
                    obj = _json(entry)
                    if (
                        isinstance(obj, dict)
                        and obj.get("type") == "core.draft.created"
                        and "story" in obj
                        and obj["story"] is None
                    ):
                        # A historical draft event isn't a story-scoped activity fact.
                        _stamp(obj.get("ts"))
                        gaps.append(Gap(story, "unbound-draft-event", source))
                        continue
                    row = _event(obj, story, source)
                    if row.version == 1:
                        if not native_intact:
                            continue
                        try:
                            if not _native_record(
                                native_prefix, native_seen, obj, entry
                            ):
                                continue
                        except ValueError:
                            native_intact = False
                            gaps.append(Gap(story, "native-journal-integrity", source))
                            continue
                    if row.recorded_at > as_of:
                        gaps.append(Gap(story, "future-event", source))
                    else:
                        rows.append(row)
                except (ValueError, RecursionError):
                    gaps.append(Gap(story, "invalid-event", source))
        else:
            gaps.append(Gap(story, "missing-journal", journal))
        # Python's stable sort preserves journal order for equal UTC instants.
        rows.sort(key=lambda row: (row.timestamp, row.recorded_at))
        rows = [_close_receipt(row, git, blobs) for row in rows]
        events.extend(rows)
        try:
            header_eligible = (
                "updated" not in header
                or _stamp(_header_value(header, "updated")) <= as_of
            )
        except (ValueError, RecursionError):
            header_eligible = False
        if not header_eligible:
            gaps.append(Gap(story, "ineligible-header", path))
        if header_eligible and "parent" in header:
            try:
                parent = _header_value(header, "parent")
                _check(parent is None or _number(parent), "invalid parent")
                own_parents[story] = (parent, False)
            except (ValueError, RecursionError):
                gaps.append(Gap(story, "invalid-ancestry", path))
        if header_eligible and "children" in header:
            try:
                children = _header_value(header, "children")
                _check(
                    isinstance(children, list)
                    and all(_number(child) for child in children),
                    "invalid children",
                )
                for child in children:
                    child_claims[child].add(story)
            except (ValueError, RecursionError):
                gaps.append(Gap(story, "invalid-ancestry", path))
        state, state_source = None, None
        if header_eligible:
            try:
                state = _header_value(header, "state")
                _check(
                    isinstance(state, str) and state in STATES, "invalid story state"
                )
                state_source = path
            except (ValueError, RecursionError):
                gaps.append(Gap(story, "invalid-state", path))
                state = None
            if "estimate" in header:
                try:
                    estimates[story] = _estimate(
                        _header_estimate(header["estimate"]), "agent-hours", path
                    )
                except (ValueError, RecursionError):
                    gaps.append(Gap(story, "invalid-estimate", path))
        for row in rows:
            if row.kind == "core.state.entered":
                candidate = row.data.get("state")
                if isinstance(candidate, str) and candidate in STATES:
                    state, state_source = candidate, row.source
                else:
                    state, state_source = None, None
                    gaps.append(Gap(story, "invalid-state", row.source))
            elif (candidate := _native_state(row)) is not None:
                state, state_source = candidate, row.source
            elif row.kind == "core.estimate.set":
                try:
                    estimates[story] = _estimate(
                        row.data, "agent_hours", row.source, occurred_at=row.timestamp
                    )
                except ValueError:
                    estimates.pop(story, None)
                    gaps.append(Gap(story, "invalid-estimate", row.source))
            elif row.kind == "core.link.parent-set":
                parent = row.data.get("parent")
                if "parent" in row.data and (parent is None or _number(parent)):
                    own_parents[story] = (parent, True)
                else:
                    own_parents[story] = (None, True)
                    gaps.append(Gap(story, "invalid-ancestry", row.source))
            elif row.kind == "core.link.child-added":
                child = row.data.get("child")
                if _number(child):
                    child_claims[child].add(story)
                else:
                    gaps.append(Gap(story, "invalid-ancestry", row.source))
        try:
            kind = _header_value(header, "kind") if header_eligible else None
        except (ValueError, RecursionError):
            kind = None
        stories[story] = Story(
            story,
            title,
            state,
            state_source,
            path,
            kind if isinstance(kind, str) else None,
        )
    return (
        dict(sorted(stories.items())),
        dict(sorted(estimates.items())),
        tuple(sorted(events, key=lambda row: row.story)),
        own_parents,
        child_claims,
    )


def _graph(stories, own_parents, child_claims, gaps):
    parents = {}
    for child in sorted(stories.keys() | child_claims.keys()):
        path = _root(child) + "story.md"
        claims = child_claims[child]
        if child not in stories:
            for parent in sorted(claims):
                gaps.append(Gap(parent, "ancestry-missing", path))
            continue
        parent, explicit = own_parents.get(child, (None, False))
        candidates = ({parent} if parent is not None else set()) | claims
        if not explicit and len(candidates) > 1:
            gaps.extend(
                Gap(affected, "ancestry-conflict", path)
                for affected in sorted(candidates | {child})
            )
            continue
        if not explicit and candidates:
            parent = next(iter(candidates))
        if parent is not None:
            if parent in stories:
                parents[child] = parent
            else:
                gaps.append(Gap(child, "ancestry-missing", path))
    checked, cyclic = set(), set()
    for story in sorted(parents):
        index = {}
        node = story
        while node in parents and node not in checked:
            if node in index:
                cyclic.update(list(index)[index[node] :])
                break
            index[node] = len(index)
            node = parents[node]
        checked.update(index)
    for story in sorted(cyclic):
        del parents[story]
        gaps.append(Gap(story, "ancestry-cycle", stories[story].path))
    descendants = {story: [] for story in sorted(stories)}
    for story in sorted(parents):
        node = story
        while node in parents:
            node = parents[node]
            descendants[node].append(story)
    return parents, {story: tuple(children) for story, children in descendants.items()}


def _registered(git, blobs, events, as_of, gaps):
    claims = defaultdict(list)
    legacy_claims = {}
    for row in events:
        if row.kind != "core.evidence.recorded":
            continue
        kind = row.data.get("kind")
        if kind == "historical-actual-backfill":
            paths = row.data.get("evidence")
            if row.story == 181:
                # An exact retry repeats the original seed registration.
                key = json.dumps(row.data, sort_keys=True, separators=(",", ":"))
                legacy_claims.setdefault(key, row)
            if (
                row.story != 181
                or not isinstance(paths, list)
                or paths.count(LEGACY_PATH) != 1
                or row.data.get("receipt_sha256") != LEGACY_SHA256
            ):
                gaps.append(Gap(row.story, "invalid-legacy-seed", row.source))
        elif isinstance(kind, str) and kind in SCHEMAS:
            try:
                claim = _registration(row)
                claims[claim.story, claim.path].append(claim)
            except ValueError:
                gaps.append(Gap(row.story, "invalid-registration", row.source))

    receipts = []
    for (story, path), entries in sorted(claims.items()):
        claim = entries[0]
        if len({entry.identity for entry in entries}) != 1:
            gaps.append(Gap(story, "registration-conflict", claim.source))
            continue
        full_path = _root(story) + path
        blob = blobs.get(full_path)
        if blob is None:
            gaps.append(Gap(story, "receipt-missing", full_path))
            continue
        try:
            raw = git.read(blob)
        except ValueError:
            gaps.append(Gap(story, "receipt-blob", full_path))
            continue
        if hashlib.sha256(raw).hexdigest() != claim.sha256:
            gaps.append(Gap(story, "receipt-digest", full_path))
            continue
        try:
            receipts.append(validate_receipt(raw, claim, as_of=as_of))
        except _FutureReceipt:
            gaps.append(Gap(story, "future-receipt", full_path))
        except (ValueError, RecursionError):
            gaps.append(Gap(story, "invalid-receipt", full_path))

    legacy = list(legacy_claims.values())
    legacy_seed = None
    path = _root(181) + LEGACY_PATH
    if len(legacy) > 1:
        gaps.append(Gap(181, "legacy-conflict", legacy[1].source))
    elif legacy:
        data = legacy[0].data
        paths = data.get("evidence")
        if (
            isinstance(paths, list)
            and paths.count(LEGACY_PATH) == 1
            and data.get("receipt_sha256") == LEGACY_SHA256
        ):
            try:
                raw = git.read(blobs[path])
                _check(
                    hashlib.sha256(raw).hexdigest() == LEGACY_SHA256,
                    "legacy seed digest mismatch",
                )
                legacy_seed = raw
            except (KeyError, ValueError):
                gaps.append(Gap(181, "legacy-blob", path))
    return (
        tuple(receipts),
        legacy_seed,
        {key: tuple(items) for key, items in claims.items()},
    )


def read_tree(
    repo: Path, commit: str, as_of: datetime, *, git_executable: Path | None = None
) -> PlanningTree:
    """Read only eligible story evidence from a full pinned Git commit."""
    _check(_pattern(commit, SHA1), "expected a full lowercase 40-hex commit")
    _check(
        isinstance(as_of, datetime) and as_of.utcoffset() == UTC.utcoffset(as_of),
        "expected a UTC cutoff",
    )
    git = _Git(repo, executable=git_executable)
    raw = git.commit_bytes(commit)
    header = raw.split(b"\n\n", 1)[0]
    match = re.search(rb"^committer [^\n]+ ([0-9]+) [+-][0-9]{4}$", header, re.M)
    _check(match, "invalid commit timestamp")
    try:
        commit_time = datetime.fromtimestamp(int(match[1]), UTC)
    except (OverflowError, OSError) as exc:
        raise ValueError("invalid commit timestamp") from exc
    _check(as_of >= commit_time, "as-of cutoff precedes commit time")
    blobs = git.tree(commit)
    gaps = []
    stories, estimates, events, own_parents, child_claims = _facts(
        git, blobs, as_of, gaps
    )
    parents, descendants = _graph(stories, own_parents, child_claims, gaps)
    receipts, seed, claims = _registered(git, blobs, events, as_of, gaps)
    return PlanningTree(
        commit,
        commit_time,
        as_of,
        stories,
        events,
        estimates,
        parents,
        descendants,
        tuple(receipt.registration for receipt in receipts),
        receipts,
        seed,
        tuple(sorted(gaps, key=lambda gap: (gap.story, gap.code, gap.source))),
        claims,
        blobs,
    )


def _prospective(repo, tree, raw, event_bytes):
    obj = _json(event_bytes)
    row = _event(
        obj, obj.get("story") if isinstance(obj, dict) else None, "prospective"
    )
    _check(
        row.story in tree.stories, "registration story is absent from the pinned tree"
    )
    _check(row.recorded_at <= tree.as_of, "registration is beyond the as-of cutoff")
    claim = _registration(row)
    prior = tree._claims.get((claim.story, claim.path), ())
    _check(
        all(item.identity == claim.identity for item in prior),
        "registration conflicts with the pinned path",
    )
    if prior:
        _check(
            any(
                item.story == claim.story
                and item.path == claim.path
                and item.identity == claim.identity
                for item in tree.registrations
            ),
            "pinned registration is held; reconcile before retrying",
        )
    path = _root(claim.story) + claim.path
    if path in tree._blobs:
        _check(
            _Git(repo).read(tree._blobs[path]) == raw,
            "receipt would rewrite a pinned path",
        )
    return validate_receipt(raw, claim, as_of=tree.as_of)


def _receipt_summary(receipt):
    claim = receipt.registration
    return {
        "story": claim.story,
        "project": claim.project,
        "path": claim.path,
        "sha256": claim.sha256,
        "schema": receipt.schema,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--commit", required=True)
    parser.add_argument("--as-of", required=True)
    parser.add_argument("--receipt", type=Path)
    parser.add_argument("--registration", type=Path)
    args = parser.parse_args(argv)
    if (args.receipt is None) != (args.registration is None):
        parser.error("--receipt and --registration must be supplied together")
    try:
        tree = read_tree(args.repo, args.commit, _stamp(args.as_of))
        report = {
            "commit": tree.commit,
            "commit_time_utc": tree.commit_time.isoformat(),
            "as_of_utc": tree.as_of.isoformat(),
            "stories": len(tree.stories),
            "events": len(tree.events),
            "receipts": [_receipt_summary(receipt) for receipt in tree.receipts],
            "legacy_seed_sha256": LEGACY_SHA256
            if tree.legacy_seed is not None
            else None,
            "gaps": [
                {"story": gap.story, "code": gap.code, "source": gap.source}
                for gap in tree.gaps
            ],
        }
        if args.receipt is not None:
            receipt = _prospective(
                args.repo,
                tree,
                _FILESYSTEM.read_prospective(args.receipt, MAX_BLOB),
                _FILESYSTEM.read_prospective(args.registration, MAX_BLOB),
            )
            report["prospective"] = _receipt_summary(receipt)
    except (ValueError, OSError, RecursionError) as exc:
        parser.error(str(exc))
    print(json.dumps(report, ensure_ascii=True, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

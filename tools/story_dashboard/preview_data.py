"""Private M6 pilot. Only rebuild_preview accepts production inputs."""

import hashlib
import json
import re
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path

from .evidence import STATES, _Git
from .snapshot import REPOSITORY, SCHEMA, VALIDATION_SCHEMA, _canonical, _git_env

BEFORE = "5aa53d3c9a1dfb2c49a91cac45aadb37a1d5088d"
AFTER = "374ca84f9707e95e30a81f6bb5a24ad226dfdcd5"
CUTOFF = "2026-11-12T00:17:40Z"
HISTORICAL = "bc8063b66522ed3a27c95d1bb0546f1e73249612"
CURRENT = "1cd252acaace6263338be261bdeccf97d999923b"
VERIFICATION_PIN = "622c47c78f28ae93aa7a0f166d4702de1787ef38"
_RECORD = (
    ".aitm/stories/002/247/attachments/2026-11-11-139-m6-timing-pilot-readback.json"
)
_RECORD_SHA = "9e914ff16f42a6d761662ab6d1be2515cafe623c8a155f79286e2859509a2ea8"
_READERS = {"historical": HISTORICAL, "current": CURRENT}
_SOURCE_HASH = {
    HISTORICAL: "1b0c87656e14dc49e9890c1976da7c8c1350c72e3421bc1dd3a0c02bb6d90eb5",
    CURRENT: "0a7c1b18bc5af01ce2fa92a314c2a9552ebdecaaf87d650cc262a7f038411b3b",
}
_ORACLES = {
    (HISTORICAL, BEFORE): (
        "a8df2597579c5f941f40ef1a841f5620d08f826d52be234a88526aa42441a969",
        "20d2e69052b41f4f1d992cd174b8f44cc3273b41a1e03377a860eeddca30f125",
    ),
    (HISTORICAL, AFTER): (
        "34ffb031c5ff06dec2197cea8b7e227225267a29b4a57712aac0e223e78f0d82",
        "821a92bb2e2c2a4f29bea549ceb9b5fbd873061fc0c34f4be2c20bc1c58548a5",
    ),
    (CURRENT, BEFORE): (
        "8c5bee06450d2b4e77f6f4ebd62d049adf33fd1089846fb47385406c9bbb8c86",
        "e67510ec2dea542921d73fa9f382391565104646c0cb875132ab9dfa7ea8df95",
    ),
    (CURRENT, AFTER): (
        "8a1a5a63fefe995b9ce301968df8de496596d1ccece13542d145ace35ed76adc",
        "3200be66cd75f298d1db499e0cf35a66fabeed80e8317dd434ad7a161e425246",
    ),
}
_TIMING = (
    "actual",
    "direct_actual",
    "descendant_actual",
    "working_wall",
    "owner_wait",
    "direct_owner_wait",
    "all_phase_age",
    "implementation_age",
    "all_phase_elapsed",
    "implementation_elapsed",
)
_INCLUSIVE = {
    "actual",
    "descendant_actual",
    "working_wall",
    "owner_wait",
    "inclusive_cost",
}
_REASONS = {
    "invalid-ancestry": (0, "Unresolved scope"),
    "missing-actual-scope": (0, "Unresolved scope"),
    "unresolved-assignment": (0, "Unresolved scope"),
    "unmeasured-descendant": (0, "Unresolved scope"),
    "incomplete-observation": (1, "Incomplete observation"),
    "partial-usage-coverage": (1, "Incomplete usage coverage"),
    "missing-work-evidence": (2, "No work receipt"),
    "missing-owner-wait-evidence": (2, "No wait evidence"),
    "usage-report-not-selected": (2, "Usage report not selected"),
    "missing-usage-receipt": (2, "No attributed usage"),
    "unpriced-usage": (2, "Unpriced usage"),
    "missing-owner-response": (3, "Missing response"),
    "pending-owner-response": (3, "Pending response"),
    "missing-owner-wait-boundary": (3, "Missing wait boundary"),
    "missing-elapsed-start": (3, "Missing elapsed start"),
    "missing-elapsed-finish": (3, "Missing elapsed finish"),
    "open-elapsed-scope": (3, "Open elapsed boundary"),
    "incompatible-elapsed-boundaries": (3, "Incompatible elapsed boundaries"),
}
for _code in (
    "conflicting-usage-source",
    "conflicting-usage-receipts",
    "evidence-held",
    "cross-story-overlap",
    "overlapping-assignments",
    "usage-cutoff-after-as-of",
    "unknown-usage-coverage",
):
    _REASONS[_code] = (1, "Evidence held")


def _check(condition):
    if not condition:
        raise ValueError("Invalid preview input")


def _utc(value):
    _check(
        re.fullmatch(
            r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:\.[0-9]{1,6})?Z",
            value,
        )
    )
    return datetime.fromisoformat(value)


def _sha(raw):
    return hashlib.sha256(raw).hexdigest()


def _serialize(snapshot, validation):
    raw = _canonical(snapshot)
    return raw, _canonical(validation | {"snapshot_sha256": _sha(raw)})


def _pilot(rows, report):
    index = {}
    for row in rows:
        key = row["id"]
        _check(type(key) is int and key > 0 and key not in index)
        parent = row["parent"]
        _check(parent is None or type(parent) is int and parent > 0)
        index[key] = row
    # Audit the known input omission before applying the visibility policy.
    _check(209 not in index)
    pilot = index[139]
    _check(pilot["state"] in STATES)
    children = pilot["descendants"]
    _check(type(children) is list and all(type(x) is int for x in children))
    descendants = set()
    for key in index:
        seen = set()
        cursor = key
        while cursor in index:
            _check(cursor not in seen)
            seen.add(cursor)
            cursor = index[cursor]["parent"]
        if 139 in seen:
            _check(cursor is None)
            if key != 139:
                descendants.add(key)
    _check(len(children) == len(descendants) and set(children) == descendants)
    for gap in report["input_gaps"]:
        if gap["story"] in descendants | {139}:
            _check("ancestry" not in gap["code"])
    return pilot


def _metric(key, m, cutoff, restricted):
    cost = key.endswith("_cost")
    result = {
        "value": None,
        "unit": "USD" if cost else "ms",
        "coverage": "unknown",
        "basis": None,
        "reasons": ["Scope excluded"],
        "pending": False,
        "evidence_through_utc": None,
        "last_verified_at_utc": None,
    }
    if restricted and key in _INCLUSIVE:
        return result
    coverage = m["coverage"]
    _check(coverage in ("complete", "partial", "unknown"))
    stamp = m["evidence_through_utc"]
    _check(stamp is None or _utc(stamp) <= cutoff)
    if cost:
        value = m["priced_usd"]
        _check(m["basis"] in (None, "api-equivalent"))
        if value is not None:
            _check(
                m["basis"] == "api-equivalent"
                and re.fullmatch(r"[0-9]+(?:\.[0-9]+)?", value)
            )
            result["basis"] = "API-equivalent USD"
        _check(type(m["gaps"]) is list)
        codes = [g["code"] for g in m["gaps"]]
    else:
        value = m["milliseconds"]
        _check(value is None or type(value) is int and value >= 0)
        _check(type(m["pending"]) is bool)
        result["pending"] = m["pending"]
        codes = m["reasons"]
    _check(coverage != "unknown" or value is None)
    _check(coverage != "complete" or value is not None)
    _check(type(codes) is list and all(type(c) is str for c in codes))
    fallback = (4, "No qualifying evidence")
    reasons = {_REASONS.get(c, fallback) for c in codes}
    if key == "descendant_actual" and coverage == "unknown":
        reasons = {(0, "No descendants in this scope")}
    if not reasons and coverage != "complete":
        reasons.add(fallback)
    return result | {
        "value": value,
        "coverage": coverage,
        "evidence_through_utc": stamp,
        "reasons": [label for _, label in sorted(reasons)],
    }


def _verify(raw, pilot, metrics, digest, pin, cutoff, built):
    _check(_sha(raw) == _RECORD_SHA)
    record = json.loads(raw)
    _check(
        record["schema"] == "aitm.m6-preview-metric-verification/v1"
        and record["repository"] == REPOSITORY
        and record["project"] == "aitm"
        and record["story"] == 139
        and record["after_pin"] == pin == AFTER
        and record["as_of_utc"] == cutoff == CUTOFF
        and record["snapshot_sha256"] == digest == _ORACLES[HISTORICAL, AFTER][0]
    )
    keys = ["actual", "working_wall"]
    _check(
        record["verified_metrics"] == keys
        and record["metric_scopes"] == dict.fromkeys(keys, "inclusive-story")
    )
    stamp = record["verified_at_utc"]
    _check(_utc(cutoff) <= _utc(stamp) <= built)
    for key in keys:
        claim = record["timing"][key]
        metric = metrics[key]
        _check(
            claim["coverage"] == metric["coverage"]
            and claim["milliseconds"] == metric["value"]
            and claim["evidence_through_utc"] == metric["evidence_through_utc"]
            and _utc(metric["evidence_through_utc"]) <= _utc(stamp)
        )
        _check(
            any(
                e["reason"] is None
                and e["receipt_sha256"] == record["receipt_sha256"]
                and e["path"] == record["receipt_path"]
                for e in pilot["timing"][key]["evidence"]
            )
        )
        metric["last_verified_at_utc"] = stamp


def _project(
    snapshot_bytes,
    validation_bytes,
    *,
    builder_sha,
    built_at_utc,
    metric_verifications=(),
    reader_sha=None,
):
    snapshot = json.loads(snapshot_bytes)
    report = json.loads(validation_bytes)
    _check((snapshot_bytes, validation_bytes) == _serialize(snapshot, report))
    planning = snapshot["planning"]
    _check(
        snapshot["repository"] == REPOSITORY
        and snapshot["schema"] == SCHEMA
        and report["schema"] == VALIDATION_SCHEMA
        and report["planning"] == planning
    )
    pin = planning["commit"]
    _check(all(re.fullmatch("[0-9a-f]{40}", v) for v in (builder_sha, pin)))
    cutoff = planning["as_of_utc"]
    built = _utc(built_at_utc)
    _check(_utc(planning["committed_at_utc"]) <= _utc(cutoff) <= built)
    pilot = _pilot(snapshot["stories"], report)
    restricted = bool(pilot["descendants"])
    metrics = {
        key: _metric(key, pilot["timing"][key], _utc(cutoff), restricted)
        for key in _TIMING
    }
    for scope in ("direct", "inclusive"):
        key = scope + "_cost"
        metrics[key] = _metric(key, pilot["cost"][scope], _utc(cutoff), restricted)
    _check(len(metric_verifications) <= 1)
    if metric_verifications:
        _check(reader_sha == HISTORICAL)
        _verify(
            metric_verifications[0],
            pilot,
            metrics,
            _sha(snapshot_bytes),
            pin,
            cutoff,
            built,
        )

    def watermark(cost):
        return max(
            (
                m["evidence_through_utc"]
                for key, m in metrics.items()
                if key.endswith("_cost") == cost and m["evidence_through_utc"]
            ),
            key=_utc,
            default=None,
        )

    story = {
        "id": 139,
        "title": "Classify the pytest inventory"
        if reader_sha
        else "Synthetic timing fixture",
        "state": pilot["state"],
        "url": "https://github.com/kburson/aitm/issues/139",
        "descendant_count": None if restricted else 0,
        "metrics": metrics,
    }
    return {
        "schema": "aitm.m6-preview/v1",
        "repository": REPOSITORY,
        "project": "aitm",
        "visibility": "local-review" if reader_sha else "synthetic",
        "reader_sha": reader_sha,
        "planning_sha": pin,
        "as_of_utc": cutoff,
        "builder_sha": builder_sha,
        "built_at_utc": built_at_utc,
        "verification_pin": VERIFICATION_PIN if metric_verifications else None,
        "timing_through_utc": watermark(False),
        "usage_through_utc": watermark(True),
        "stories": [story],
    }


def build_preview(
    snapshot_bytes,
    validation_bytes,
    *,
    builder_sha,
    built_at_utc,
    metric_verifications=(),
):
    """Pure projection for fixture tests. External bytes cannot authorize a real preview."""
    try:
        return _project(
            snapshot_bytes,
            validation_bytes,
            builder_sha=builder_sha,
            built_at_utc=built_at_utc,
            metric_verifications=metric_verifications,
        )
    except (KeyError, TypeError, ValueError, IndexError, RecursionError):
        raise ValueError("Invalid preview input") from None


def _synthetic(pin, cutoff):
    planning = {"commit": pin, "as_of_utc": cutoff, "committed_at_utc": cutoff}
    timing = {
        key: {
            "milliseconds": None,
            "coverage": "unknown",
            "reasons": [],
            "pending": False,
            "evidence_through_utc": None,
        }
        for key in _TIMING
    }
    timing["actual"].update(
        milliseconds=1208, coverage="partial", reasons=["incomplete-observation"]
    )
    timing["direct_actual"].update(milliseconds=0, coverage="complete")
    timing["owner_wait"].update(pending=True, reasons=["pending-owner-response"])
    cost = {
        key: {
            "priced_usd": "0.25",
            "coverage": "partial",
            "basis": "api-equivalent",
            "evidence_through_utc": None,
            "gaps": [{"code": "unpriced-usage"}],
        }
        for key in ("direct", "inclusive")
    }
    row = {
        "id": 139,
        "parent": None,
        "descendants": [],
        "state": "test",
        "timing": timing,
        "cost": cost,
    }
    return (
        {
            "schema": SCHEMA,
            "planning": planning,
            "repository": REPOSITORY,
            "stories": [row],
        },
        {
            "schema": VALIDATION_SCHEMA,
            "planning": planning,
            "input_gaps": [],
            "timing_gaps": [],
            "usage_gaps": [],
        },
    )


def _read_verification(git, pin):
    git.run("merge-base", "--is-ancestor", pin, VERIFICATION_PIN)
    raw = git.run("cat-file", "blob", f"{VERIFICATION_PIN}:{_RECORD}")
    _check(_sha(raw) == _RECORD_SHA)
    return raw


# Both pinned revisions expose the same in-memory reader interface. Strip the
# current directory, Python environment, site packages and checkout bytecode.
_RUN_READER = """
import hashlib, sys
from datetime import datetime
from pathlib import Path
sys.path.insert(0, str(Path.cwd()))
from dashboard.snapshot import _build, _canonical, read_tree
tree=read_tree(Path(sys.argv[1]),sys.argv[2],datetime.fromisoformat(sys.argv[3]))
snapshot,report=_build(tree,None)
payload=_canonical(snapshot)
report["snapshot_sha256"]=hashlib.sha256(payload).hexdigest()
sys.stdout.buffer.write(payload+_canonical(report))
"""


def _reader_bytes(source, revision, repo, pin):
    modules = ["attribution", "evidence", "snapshot", "timing", "usage"]
    if revision == CURRENT:
        modules.extend(["delivery", "filesystem"])
    # Only builder Git objects are eligible. Check the ordered module digests
    # before writing any code to the fresh, isolated import directory.
    files = {
        name: source.run(
            "cat-file", "blob", f"{revision}:tools/story_dashboard/{name}.py"
        )
        for name in modules
    }
    _check(
        _sha(b"".join(hashlib.sha256(raw).digest() for raw in files.values()))
        == _SOURCE_HASH[revision]
    )
    with tempfile.TemporaryDirectory() as directory:
        package = Path(directory) / "dashboard"
        package.mkdir()
        (package / "__init__.py").touch()
        for name, raw in files.items():
            (package / f"{name}.py").write_bytes(raw)
        result = subprocess.run(
            [
                sys.executable,
                "-I",
                "-S",
                "-B",
                "-c",
                _RUN_READER,
                str(repo.resolve()),
                pin,
                CUTOFF,
            ],
            cwd=directory,
            env=_git_env(),
            capture_output=True,
            check=True,
        )
    snapshot, validation = result.stdout.split(b"\n", 1)
    return snapshot + b"\n", validation


def rebuild_preview(
    planning_repo: Path,
    planning_sha: str,
    as_of_utc: str,
    *,
    builder_sha: str,
    built_at_utc: str,
    visibility: str,
    verification_pin: str | None = None,
    reader: str = "historical",
) -> dict:
    """Rebuild reviewed pilot bytes, or generate the independent synthetic control."""
    try:
        _check(visibility in ("local-review", "synthetic") and reader in _READERS)
        _check(
            re.fullmatch("[0-9a-f]{40}", planning_sha)
            and re.fullmatch("[0-9a-f]{40}", builder_sha)
        )
        _check(_utc(as_of_utc) <= _utc(built_at_utc))
        source = _Git(Path(__file__).resolve().parents[2])
        _check(source.run("rev-parse", "HEAD") == f"{builder_sha}\n".encode())
        repo = Path(planning_repo)
        git = _Git(repo)
        git.commit_bytes(planning_sha)
        if visibility == "synthetic":
            _check(verification_pin is None)
            return build_preview(
                *_serialize(*_synthetic(planning_sha, as_of_utc)),
                builder_sha=builder_sha,
                built_at_utc=built_at_utc,
            )
        revision = _READERS[reader]
        _check(as_of_utc == CUTOFF and planning_sha in (BEFORE, AFTER))
        records = ()
        if verification_pin is not None:
            _check(
                verification_pin == VERIFICATION_PIN
                and revision == HISTORICAL
                and planning_sha == AFTER
            )
            records = (_read_verification(git, planning_sha),)
        pair = _reader_bytes(source, revision, repo, planning_sha)
        _check(tuple(map(_sha, pair)) == _ORACLES[revision, planning_sha])
        result = _project(
            *pair,
            builder_sha=builder_sha,
            built_at_utc=built_at_utc,
            reader_sha=revision,
            metric_verifications=records,
        )
        _check(
            result["planning_sha"] == planning_sha and result["as_of_utc"] == as_of_utc
        )
        return result
    except (
        KeyError,
        TypeError,
        ValueError,
        IndexError,
        RecursionError,
        OSError,
        subprocess.SubprocessError,
    ):
        raise ValueError("Invalid preview input") from None

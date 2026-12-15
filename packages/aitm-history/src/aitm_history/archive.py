"""Digest-addressed private snapshots. Only the validation summary is publishable."""

import json
import os
import re
from collections import Counter
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

from . import intake
from .normalize import PARSER, SCHEMA, normalize
from .schema import Manifest, Story

MANIFEST = "aitm.history.manifest/v1"
VALIDATION = "aitm.history.validation/v1"


def dependencies():
    return dict(
        core=intake.CORE,
        adapter=intake.ADAPTER,
        receipt=intake.RECEIPT,
        revision=intake.REVISION,
        tree=intake.TREE,
    )


def encoded(data):
    return json.dumps(
        data, sort_keys=True, ensure_ascii=False, allow_nan=False, separators=(",", ":")
    ).encode()


def pin(data):
    return sha256(encoded(data)).hexdigest()


def _require(condition):
    if not condition:
        raise ValueError("history integrity check failed")


def _counts(bundle, stories):
    before = list(
        {
            row["id"]: row
            for row in bundle["before"]
            + [v for p in bundle["pages"] for v in p["inventory"]]
            + bundle["after"]
        }.values()
    )
    return dict(
        issues=len(stories),
        pull_requests=sum(v["pr"] for v in before),
        excluded_issues=sum(
            not v["pr"] and v["created_at"] > bundle["identity"]["cutoff"]
            for v in before
        ),
        comments=sum(v["total"] for v in bundle["cross"].values()),
        excluded_comments=sum(
            p.get("excluded", 0) for parts in bundle["comments"].values() for p in parts
        ),
        selected=sum(len(s["logs"]) for s in stories),
        estimates=sum(len(s["estimates"]) for s in stories),
        eligible=sum(s["eligible"] for s in stories),
        held=sum(not s["eligible"] for s in stories),
        coverage=dict(Counter(s["coverage"] for s in stories)),
        reasons=dict(Counter(r for s in stories for r in s["reasons"])),
    )


def _build(bundle, capture_pin):
    intake.installed()
    _require(pin(bundle) == capture_pin)
    drift = set(intake.validate(bundle))
    stories = []
    for page in bundle["pages"]:
        for issue in page["records"]:
            n = issue["meta"]["number"]
            comments = [r for p in bundle["comments"][str(n)] for r in p["records"]]
            stories.append(normalize(issue, comments, drift=n in drift))
    records = [pin(s) for s in stories]
    counts = _counts(bundle, stories)
    summary = dict(
        schema=VALIDATION,
        capture=capture_pin,
        records=pin(records),
        counts=counts,
        cutoff=bundle["identity"]["cutoff"],
    )
    manifest = dict(
        schema=MANIFEST,
        record_schema=SCHEMA,
        parser=PARSER,
        source=intake.NAME,
        repository_id=intake.REPO_ID,
        capture_schema=intake.SCHEMA,
        dependencies=dependencies(),
        record_digests=records,
        validation=summary,
        unsupported=[
            "commits",
            "edit-history",
            "other-comments",
            "approvals",
            "deleted-content",
        ],
    )
    Manifest.model_validate(manifest)
    for story in stories:
        Story.model_validate(story)
    return manifest, stories


def preview(bundle, capture_pin):
    manifest, _ = _build(bundle, capture_pin)
    return manifest["validation"] | dict(manifest=pin(manifest))


def compare(previous, current):
    """Only pass verified snapshots. None denotes an incomplete acquisition."""
    if previous is None or current is None:
        return {"coverage": "unknown"}

    def indexed(items):
        rows = {s["number"]: pin(s) for s in items}
        _require(len(rows) == len(items))
        return rows

    old, new = map(indexed, (previous, current))
    return dict(
        added=sorted(new.keys() - old.keys()),
        missing=sorted(old.keys() - new.keys()),
        changed=sorted(n for n in old.keys() & new.keys() if old[n] != new[n]),
    )


def _location(root, expected):
    _require(isinstance(expected, str) and re.fullmatch("[0-9a-f]{64}", expected))
    root = Path(root)
    _require(
        not root.is_symlink() and root.is_dir() and not root.stat().st_mode & 0o077
    )
    target = root / expected
    _require(not target.is_symlink())
    return target


def _load(path):
    _require(not path.is_symlink() and path.is_file())
    raw = path.read_bytes()
    data = json.loads(raw)
    _require(encoded(data) == raw)
    return data


def read(root, expected):
    """The owner supplies a separately authenticated manifest digest."""
    intake.installed()
    path = _location(root, expected)
    manifest = _load(path / "manifest.json")
    Manifest.model_validate(manifest)
    _require(
        pin(manifest) == expected
        and manifest["schema"] == MANIFEST
        and manifest["record_schema"] == SCHEMA
        and manifest["parser"] == PARSER
        and manifest["dependencies"] == dependencies()
        and manifest["source"] == intake.NAME
        and manifest["repository_id"] == intake.REPO_ID
        and manifest["capture_schema"] == intake.SCHEMA
    )
    records = _load(path / "records.json")
    summary = manifest["validation"]
    _require(
        summary["schema"] == VALIDATION and len(records) == summary["counts"]["issues"]
    )
    digests = [pin(r) for r in records]
    _require(
        digests == manifest["record_digests"] and pin(digests) == summary["records"]
    )
    _require(all(s["schema"] == SCHEMA and s["parser"] == PARSER for s in records))
    for story in records:
        Story.model_validate(story)
    return records


def replay(root, bundle, capture_pin, expected):
    manifest, stories = _build(bundle, capture_pin)
    _require(pin(manifest) == expected and read(root, expected) == stories)
    return manifest["validation"] | dict(manifest=expected)


def publish(root, bundle, capture_pin, expected, proof, core, adapter):
    _require(intake.handoff(proof, core, adapter) == dependencies())
    manifest, stories = _build(bundle, capture_pin)
    _require(pin(manifest) == expected)
    target = _location(root, expected)
    if not target.exists():
        with TemporaryDirectory(dir=root) as stage:
            folder = Path(stage) / expected
            folder.mkdir(mode=0o700)
            for filename, data in [
                ("records.json", stories),
                ("manifest.json", manifest),
            ]:
                path = folder / filename
                with path.open("xb") as file:
                    file.write(encoded(data))
                    file.flush()
                    os.fsync(file.fileno())
                path.chmod(0o400)
            _require(read(stage, expected) == stories)
            try:
                folder.rename(target)
            except OSError:
                if not target.exists():
                    raise
    return replay(root, bundle, capture_pin, expected)

"""Read legacy header and event shapes at one immutable Git commit."""

import json
import re
from collections import Counter
from collections.abc import Sequence
from hashlib import sha256
from pathlib import Path
from typing import Protocol

from aitm_core.documents import DocumentError, _parse
from aitm_core.models.migration import (
    LegacyFile,
    LegacyHeader,
    LegacyOccurrence,
    LegacyRecord,
    LegacyShape,
    MigrationBlocker,
    MigrationInventory,
)
from aitm_core.models.operations import repository_path
from aitm_core.store.objects import Repository

_STORY_FILE = re.compile(
    r"^\.aitm/stories/([0-9]{3,})/([1-9][0-9]*)/(story\.md|events\.jsonl)$"
)
_OID = re.compile(r"(?:[0-9a-f]{40}|[0-9a-f]{64})")


class LegacyReader(Protocol):
    def resolve_commit_ref(self, ref: str) -> str: ...
    def history_with_parents(self, revision: str) -> list[list[str]]: ...
    def is_shallow(self) -> bool: ...
    def commit_tree_oid(self, commit: str) -> str: ...
    def read_tree_entries(self, tree: str) -> bytes: ...
    def read_blobs(
        self, tree: str, paths: Sequence[str]
    ) -> dict[str, bytes | None]: ...


def _unique_object(pairs: list[tuple[str, object]]) -> dict[str, object]:
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("duplicate legacy JSON key")
    return obj


def _invalid_constant(value: str) -> None:
    raise ValueError(f"non-finite legacy JSON value: {value}")


def _record(path: str, story: int, line: int, raw: bytes) -> LegacyRecord:
    row = json.loads(
        raw, object_pairs_hook=_unique_object, parse_constant=_invalid_constant
    )
    if not isinstance(row, dict):
        raise ValueError("legacy event requires one object")
    return LegacyRecord(
        file_story=story,
        origin=LegacyOccurrence(
            path=path, line=line, raw_digest=sha256(raw).hexdigest()
        ),
        envelope=row,
    )


def inventory_v0(tip: str, *, reader: LegacyReader | None = None) -> MigrationInventory:
    """Census tracked legacy inputs without consulting working-tree contents."""
    if _OID.fullmatch(tip) is None:
        raise ValueError("legacy inventory requires an exact commit object ID")
    source = (
        reader if reader is not None else Repository(Path.cwd(), "refs/heads/planning")
    )
    if source.resolve_commit_ref(tip) != tip:
        raise ValueError("legacy inventory input is not an exact commit")
    history = source.history_with_parents(tip)
    if (
        source.is_shallow()
        or not history
        or len(history[0]) != 1
        or not history[-1]
        or history[-1][0] != tip
        or any(
            len(row) != 2 or row[1] != previous[0]
            for previous, row in zip(history, history[1:], strict=False)
        )
    ):
        raise ValueError("legacy inventory requires a complete linear history")
    tree = source.commit_tree_oid(tip)
    files: dict[str, str] = {}
    story_files: dict[str, tuple[int, str]] = {}
    blockers = []
    for row in source.read_tree_entries(tree).split(b"\0"):
        if not row:
            continue
        raw_header, raw_path = row.split(b"\t", 1)
        if raw_path != b"README.md" and not raw_path.startswith(b".aitm/"):
            continue
        path = repository_path(raw_path.decode("utf-8"))
        mode, kind, oid = raw_header.decode("ascii").split()
        if any(character in path for character in "\r\n"):
            raise ValueError("legacy source path contains a line boundary")
        if kind != "blob" or mode not in {"100644", "100755"}:
            blockers.append(MigrationBlocker(code="non-regular-source", path=path))
            continue
        files[path] = oid
        if match := _STORY_FILE.fullmatch(path):
            _, number, filename = match.groups()
            story_files[path] = (int(number), filename)

    hashes = {}
    headers = []
    records = []
    shapes: Counter[tuple[str, str, tuple[str, ...], tuple[str, ...]]] = Counter()
    raw_files = source.read_blobs(tree, sorted(story_files))
    for path, (story, filename) in sorted(story_files.items()):
        raw = raw_files.get(path)
        if raw is None:
            blockers.append(
                MigrationBlocker(code="missing-source-blob", path=path, story=story)
            )
            continue
        digest = sha256(raw).hexdigest()
        hashes[path] = digest
        if filename == "story.md":
            try:
                fields = _parse(raw).header
                headers.append(
                    LegacyHeader(
                        story=story, path=path, raw_digest=digest, fields=fields
                    )
                )
            except (DocumentError, ValueError):
                blockers.append(
                    MigrationBlocker(
                        code="invalid-legacy-header", path=path, story=story
                    )
                )
                continue
            shapes[
                ("header", str(fields.get("schema", "")), tuple(sorted(fields)), ())
            ] += 1
            continue

        for line, raw_record in enumerate(raw.splitlines(keepends=True), start=1):
            if not raw_record.strip():
                continue
            try:
                record = _record(path, story, line, raw_record)
            except (ValueError, UnicodeError):
                blockers.append(
                    MigrationBlocker(
                        code="invalid-legacy-event", path=path, line=line, story=story
                    )
                )
                continue
            records.append(record)
            envelope = record.envelope
            data = envelope.get("data")
            name = envelope.get("type", envelope.get("event", ""))
            shapes[
                (
                    "event",
                    name if isinstance(name, str) else "",
                    tuple(sorted(envelope)),
                    tuple(sorted(data)) if isinstance(data, dict) else (),
                )
            ] += 1

    return MigrationInventory(
        input_tip=tip,
        legacy_root=history[0][0],
        input_tree=tree,
        files=tuple(
            LegacyFile(path=path, blob=oid, raw_digest=hashes.get(path))
            for path, oid in sorted(files.items())
        ),
        headers=tuple(headers),
        records=tuple(records),
        shapes=tuple(
            LegacyShape(
                category=category,
                name=name,
                fields=fields,
                data_fields=data_fields,
                occurrences=count,
            )
            for (category, name, fields, data_fields), count in sorted(shapes.items())
        ),
        blockers=tuple(blockers),
    )

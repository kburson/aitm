"""Preserve exact authored snapshots and their legacy review evidence."""

import json
import re
from collections.abc import Mapping
from hashlib import sha256
from pathlib import PurePosixPath
from typing import Literal

import rfc8785
from pydantic import Field, JsonValue

from aitm_core.documents import DocumentError, _parse, canonicalize
from aitm_core.models.documents import CANONICAL_SCHEMA, ContentIdentity, DocumentSchema
from aitm_core.models.evidence import ReviewLevel
from aitm_core.models.lifecycle import (
    Digest,
    LifecycleFact,
    Positive,
    RepositoryPath,
    Text,
)
from aitm_core.models.migration import (
    LegacyOccurrence,
    MappedLegacyEvent,
    MappedRecords,
)
from aitm_core.models.operations import repository_path, story_event_path
from aitm_core.reviews.native import _git_blob_matches
from aitm_core.reviews.patches import validate_patch
from aitm_core.reviews.portable import (
    PortableManifest,
    PortableResponse,
    ReconstructedRound,
    ReviewError,
    _parse_record,
)

_COMPLETION = "core.doc-review.completed"
_SUBMISSION = "core.doc-review.submitted"
_RECORD_TYPES = {
    "core.doc.accepted",
    "core.design.accepted",
    "core.plan.accepted",
    "core.design.review.recorded",
    _COMPLETION,
    _SUBMISSION,
}
_LEVELS = ("sar", "spr", "xpr")
_LEGACY_STORY = re.compile(r"^\.aitm/stories/[0-9]+/([1-9][0-9]*)/.+$")
_HUNK = re.compile(rb"@@ -([0-9]+)(?:,([0-9]+))? \+([0-9]+)(?:,([0-9]+))? @@")
_NO_NEWLINE = b"\\ No newline at end of file\n"


class ImportedReviewProof(LifecycleFact):
    source_path: RepositoryPath
    source_raw_digest: Digest | None
    level: ReviewLevel | None = None
    outcome: Text | None = None
    coverage: Text = "unresolved"
    status: Literal["verified-snapshot", "unresolved"] = "unresolved"
    snapshot_path: RepositoryPath | None = None
    snapshot_raw_digest: Digest | None = None
    mapped_content: ContentIdentity | None = None
    legacy_canonical_digest: Text | None = None
    legacy_canonical_version: Text | None = None
    originals: dict[RepositoryPath, Digest] = Field(default_factory=dict)


class ImportedCompletionBackfill(LifecycleFact):
    source_path: RepositoryPath | None
    source_raw_digest: Digest | None
    source_verified_at: Text | None
    status: Literal["reconciled", "unresolved"]
    unresolved: tuple[Text, ...]


class ImportedReviewTurn(LifecycleFact):
    response_path: RepositoryPath | None
    response_raw_digest: Digest | None
    backfill_source_path: RepositoryPath | None
    backfill_source_raw_digest: Digest | None
    start_basis: Text | None
    source_started_at: Text | None
    source_submitted_at: Text | None
    start_source_path: RepositoryPath | None
    start_source_raw_digest: Digest | None
    status: Literal["reconciled", "unresolved"]
    unresolved: tuple[Text, ...]


class ImportedSnapshotBinding(LifecycleFact):
    schema_version: Literal["aitm.imported-snapshot-binding/v1"] = Field(
        default="aitm.imported-snapshot-binding/v1", alias="schema"
    )
    story: Positive
    identity: Text
    event_type: Text
    occurred_at: Text
    origin: LegacyOccurrence
    role: Text | None
    source_path: RepositoryPath | None
    source_raw_digest: Digest | None
    declared_raw_digest: Digest | None
    snapshot_status: Literal["verified", "unresolved"]
    snapshot_path: RepositoryPath | None
    legacy_canonical_digest: Text | None
    legacy_canonical_version: Text | None
    mapped_content: ContentIdentity | None
    acceptance: Literal["historical-only", "unresolved"]
    proofs: tuple[ImportedReviewProof, ...]
    original_event: dict[str, JsonValue]
    turn: ImportedReviewTurn | None = Field(
        default=None, exclude_if=lambda value: value is None
    )
    completion_backfill: ImportedCompletionBackfill | None = Field(
        default=None, exclude_if=lambda value: value is None
    )


def _text(value: JsonValue) -> str | None:
    return value if isinstance(value, str) and value.strip() else None


def _declared_digest(
    data: Mapping[str, JsonValue], *keys: str, kind: Literal["raw", "canonical"] = "raw"
) -> str | None:
    digests = set()
    for key in keys:
        if key not in data:
            continue
        value = data[key]
        if not isinstance(value, str):
            raise ValueError(f"invalid legacy digest: {key}")
        digest = value.removeprefix("sha256:")
        if re.fullmatch(r"[0-9a-f]{64}", digest) is None:
            raise ValueError(f"invalid legacy digest: {key}")
        digests.add(digest)
    if len(digests) > 1:
        raise ValueError(f"conflicting legacy {kind} digest claims")
    return next(iter(digests), None)


def _canonical_claim(data: Mapping[str, JsonValue]) -> tuple[str | None, str | None]:
    digest_keys = ("canonical_digest", "canonical_sha256")
    claims = {key: data[key] for key in digest_keys if data.get(key) is not None}
    _declared_digest(claims, *digest_keys, kind="canonical")
    versions = set()
    for key in ("canonicalizer_version", "canonical_schema"):
        value = data.get(key)
        if value is None:
            continue
        version = _text(value)
        if version is None:
            raise ValueError(f"invalid legacy canonical version: {key}")
        versions.add(version)
    if len(versions) > 1:
        raise ValueError("conflicting legacy canonical version claims")
    return _text(next(iter(claims.values()), None)), next(iter(versions), None)


def _legacy_story(path: str) -> int | None:
    match = _LEGACY_STORY.fullmatch(repository_path(path))
    return int(match[1]) if match else None


def _path(root: str, story: int, name: str, *, proof: bool = False) -> str:
    path = repository_path(name)
    if not name.startswith((".aitm/", "docs/")):
        path = f"{root}/{path}"
    owner = _legacy_story(path)
    if owner != story and not (
        proof and (owner is not None or path.startswith("docs/"))
    ):
        raise ValueError(f"legacy document or proof is outside story scope: {name}")
    return path


def _document_content(
    raw: bytes, story: int, role: str | None, legacy: tuple[str | None, str | None]
) -> ContentIdentity | None:
    try:
        doc = _parse(raw)
    except DocumentError:
        return None
    schema = doc.header.get("schema")
    if schema not in ("aitm.doc/v0", "aitm.doc/v1"):
        return None
    if type(doc.header.get("story")) is not int or doc.header["story"] != story:
        raise ValueError("legacy document header disagrees with story scope")
    header = dict(doc.header)
    if header.get("role") != role and role is not None:
        # Legacy roles sometimes described the acceptance operation (JIT or
        # amendment), rather than the authored document's own schema role.
        return None
    try:
        if schema == "aitm.doc/v0":
            header["schema"] = "aitm.doc/v1"
            # Preserve the authored source list and original body. The mapped
            # hash is separate from any historically declared digest.
            raw = (
                doc.opening
                + json.dumps(header).encode()
                + b"\n"
                + doc.closing
                + doc.body
            )
            fields = {"sources": "array"} if "sources" in header else {}
            content = canonicalize(raw, DocumentSchema(semantic_fields=fields))
        else:
            content = canonicalize(raw, DocumentSchema())
    except DocumentError:
        return None
    digest, version = legacy
    if version == CANONICAL_SCHEMA and digest is not None:
        if digest.removeprefix("sha256:") != content.canonical_sha256:
            raise ValueError(
                "legacy canonical digest disagrees with the exact snapshot"
            )
    return content


def _replay(raw: bytes, artifact: str, patch: bytes, *, create: bool) -> bytes:
    validate_patch(patch, artifact, create=create)
    if not patch:
        return raw
    original = raw.split(b"\n")
    lines = [part + b"\n" for part in original[:-1]]
    if original[-1]:
        lines.append(original[-1])
    edits = patch[:-1].split(b"\n")
    cursor = 0
    result: list[bytes] = []
    # validate_patch already checks headers, hunk counts and marker grammar.
    index = next(i for i, line in enumerate(edits) if _HUNK.match(line))
    while index < len(edits):
        hunk = _HUNK.match(edits[index])
        if hunk is None:
            raise ValueError("invalid portable patch hunk")
        old, old_count, new, new_count = (
            int(value) if value is not None else 1 for value in hunk.groups()
        )
        offset = old - bool(old_count)
        if not cursor <= offset <= len(lines):
            raise ValueError("portable patch has an inconsistent source range")
        result.extend(lines[cursor:offset])
        cursor = offset
        if len(result) != new - bool(new_count):
            raise ValueError("portable patch has an inconsistent output range")
        index += 1
        while index < len(edits) and edits[index][:1] in (b" ", b"+", b"-"):
            operation, value = edits[index][:1], edits[index][1:] + b"\n"
            index += 1
            if index < len(edits) and edits[index] + b"\n" == _NO_NEWLINE:
                value = value[:-1]
                index += 1
            if operation != b"+":
                if cursor >= len(lines) or lines[cursor] != value:
                    raise ValueError("portable patch does not match the pinned base")
                cursor += 1
            if operation != b"-":
                result.append(value)
    result.extend(lines[cursor:])
    return b"".join(result)


def _verify_digest(raw: bytes, expected: str) -> None:
    if sha256(raw).hexdigest() != expected.removeprefix("sha256:"):
        raise ValueError("portable review digest disagrees with replayed bytes")


def _portable_bytes(
    manifest: PortableManifest,
    originals: Mapping[str, bytes],
    *,
    turns: list[ReconstructedRound] | None = None,
) -> tuple[bytes, str]:
    if sum(name.startswith("patch-") for name in originals) != manifest.rounds + 1:
        raise ReviewError(
            "portable patch inventory is incomplete or has extra originals"
        )
    artifact = manifest.artifact_path
    current = _replay(b"", artifact, originals["patch-000.diff"], create=True)
    _verify_digest(current, manifest.base_digest)
    coverage = (
        "portable-turns-verified"
        if len(originals) == 2 + 3 * manifest.rounds
        else "unresolved"
    )
    for index in range(1, manifest.rounds + 1):
        patch = f"patch-{index:03d}.diff"
        before = current
        current = _replay(current, artifact, originals[patch], create=False)
        responses = []
        for role, raw in (("reviewer", before), ("author", current)):
            name = f"{role}-response-{index}.md"
            if name not in originals:
                coverage = "unresolved"
                continue
            turn = _parse_record(originals[name], PortableResponse, name)
            if (
                turn.story,
                turn.level,
                turn.artifact_path,
                turn.artifact_base_commit,
                turn.role,
                turn.round,
                turn.patch,
            ) != (
                manifest.story,
                manifest.level,
                artifact,
                manifest.artifact_base_commit,
                role,
                index,
                patch if role == "author" else None,
            ):
                raise ValueError("portable review turn conflicts with the manifest")
            _verify_digest(raw, turn.artifact_digest)
            responses.append(turn)
        if turns is not None:
            if len(responses) != 2:
                raise ReviewError("missing review response")
            turns.append(ReconstructedRound(*responses, before, current))
    _verify_digest(current, manifest.final_digest)
    return current, coverage


def _snapshot(raw: bytes, archive: str, output: dict[str, bytes]) -> str:
    name = f"{archive}/snapshots/{sha256(raw).hexdigest()}.md"
    output[name] = raw
    return name


def _review_proof(
    path: str,
    event: MappedLegacyEvent,
    document: str | None,
    role: str | None,
    files: Mapping[str, bytes],
    archive: str,
    output: dict[str, bytes],
) -> tuple[ImportedReviewProof, PortableManifest | None]:
    raw = files.get(path)
    level = event.data.get("level", event.data.get("review_kind"))
    fallback = ImportedReviewProof(
        source_path=path,
        source_raw_digest=sha256(raw).hexdigest() if raw is not None else None,
        level=level if level in _LEVELS else None,
    )
    if raw is None or _legacy_story(path) != event.story:
        return fallback, None
    try:
        manifest = _parse_record(raw, PortableManifest, path)
    except ReviewError:
        return fallback, None
    if (
        manifest.story != event.story
        or _legacy_story(manifest.artifact_path) != event.story
    ):
        raise ValueError("portable review manifest is outside the document story scope")
    if document is not None and manifest.artifact_path != document:
        if event.event_type == _COMPLETION:
            raise ValueError(
                "legacy completion and portable manifest disagree on the document"
            )
        return fallback, None
    if event.event_type == _COMPLETION:
        _check_completion(event.data, manifest)
    assert event.story is not None
    legacy = _canonical_claim(_parse(raw).header)
    folder = str(PurePosixPath(path).parent)
    originals = {
        basename: blob
        for name, blob in files.items()
        for parent, _, basename in (name.rpartition("/"),)
        if folder == parent
        and (
            name == path
            or re.fullmatch(
                r"(?:patch-[0-9]+\.diff|(?:author|reviewer)-response-[0-9]+\.md)",
                basename,
            )
        )
    }
    fallback = fallback.model_copy(
        update={
            "level": manifest.level,
            "outcome": manifest.outcome,
            "legacy_canonical_digest": legacy[0],
            "legacy_canonical_version": legacy[1],
            "originals": {
                f"{folder}/{name}": sha256(blob).hexdigest()
                for name, blob in originals.items()
            },
        }
    )
    try:
        reviewed, coverage = _portable_bytes(manifest, originals)
    except (KeyError, ReviewError):
        # Some historical portable records cannot be replayed. Keep the facts
        # that are available without granting the recorded level.
        return fallback, manifest
    content = _document_content(reviewed, event.story, role, legacy)
    return fallback.model_copy(
        update={
            "status": "verified-snapshot",
            "coverage": coverage,
            "snapshot_path": _snapshot(reviewed, archive, output),
            "snapshot_raw_digest": sha256(reviewed).hexdigest(),
            "mapped_content": content,
        }
    ), manifest


def _check_completion(
    data: Mapping[str, JsonValue], manifest: PortableManifest
) -> None:
    for name in ("level", "outcome", "rounds"):
        if name in data and data[name] != getattr(manifest, name):
            raise ValueError(
                f"legacy completion and portable manifest disagree on {name}"
            )
    for name in ("base_digest", "final_digest"):
        digest = _declared_digest(data, name)
        if digest is not None and digest != getattr(manifest, name).removeprefix(
            "sha256:"
        ):
            raise ValueError(
                f"legacy completion and portable manifest disagree on {name}"
            )


def _proof_paths(data: Mapping[str, JsonValue]) -> tuple[str, ...]:
    keys = (
        "review_manifest",
        "native_review_manifest",
        "review",
        "manifest",
        "record",
        "evidence",
        "reviewer_response",
    )
    values = [_text(data.get(key)) for key in keys]
    multiple = data.get("review_manifests")
    if isinstance(multiple, list):
        values.extend(_text(item) for item in multiple)
    return tuple(sorted({name for name in values if name is not None}))


def _original_event(
    event: MappedLegacyEvent, files: Mapping[str, bytes]
) -> dict[str, JsonValue]:
    raw = files.get(event.origin.path)
    if raw is None:
        return event.model_dump(mode="json")
    lines = raw.splitlines(keepends=True)
    if event.origin.line > len(lines):
        raise ValueError(
            "legacy binding occurrence is missing from the pinned event log"
        )
    line = lines[event.origin.line - 1]
    if sha256(line).hexdigest() != event.origin.raw_digest:
        raise ValueError(
            "legacy binding occurrence disagrees with the pinned event log"
        )
    return json.loads(line)


def _utc_timestamp(value: JsonValue) -> str | None:
    if isinstance(value, str):
        match = re.fullmatch(
            r"(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2})(?:\.(\d+))?(?:Z|\+00:00)",
            value,
        )
        if match:
            # Fixed-width UTC fields and a right-trimmed fraction compare
            # chronologically without rounding the source's precision.
            fraction = (match[2] or "").rstrip("0")
            return f"{match[1]}.{fraction}" if fraction else match[1]
    return None


def _same_timestamp(left: JsonValue, right: JsonValue) -> bool:
    stamp = _utc_timestamp(left)
    return stamp is not None and stamp == _utc_timestamp(right)


def _response(path: str, raw: bytes | None) -> PortableResponse | None:
    if raw is None:
        return None
    try:
        return _parse_record(raw, PortableResponse, path)
    except ReviewError:
        return None


def _prior_response(
    path: str,
    response: PortableResponse,
    files: Mapping[str, bytes],
) -> tuple[str, bytes, PortableResponse] | None:
    if response.role == "author":
        role, number = "reviewer", response.round
    elif response.round > 1:
        role, number = "author", response.round - 1
    else:
        return None
    sibling = f"{path.rsplit('/', 1)[0]}/{role}-response-{number}.md"
    raw = files.get(sibling)
    previous = _response(sibling, raw)
    if (
        raw is None
        or previous is None
        or (
            previous.story,
            previous.level,
            previous.artifact_path,
            previous.role,
            previous.round,
        )
        != (response.story, response.level, response.artifact_path, role, number)
    ):
        return None
    return sibling, raw, previous


def _backfill_source(
    backfill: JsonValue,
    expected: str | None,
    story: int,
    root: str,
    files: Mapping[str, bytes],
) -> tuple[str | None, bytes | None, list[str]]:
    reference = _text(backfill.get("source")) if isinstance(backfill, dict) else None
    path = _path(root, story, reference, proof=True) if reference else None
    raw = files.get(path) if path is not None else None
    issues = []
    if raw is None:
        issues.append("backfill-source-unavailable")
    if path is not None and path != expected:
        issues.append("backfill-source-mismatch")
    return path, raw, issues


def _completion_backfill(
    event: MappedLegacyEvent, backfill: JsonValue, root: str, files: Mapping[str, bytes]
) -> ImportedCompletionBackfill:
    assert event.story is not None
    manifest = _text(event.data.get("manifest"))
    expected = _path(root, event.story, manifest, proof=True) if manifest else None
    path, raw, issues = _backfill_source(backfill, expected, event.story, root, files)
    verified_at = None
    if not issues and raw is not None and path is not None:
        try:
            verified_at = _parse_record(raw, PortableManifest, path).verified_at
        except ReviewError:
            issues.append("completion-manifest-unavailable")
        else:
            if not (
                _same_timestamp(event.data.get("ended_at"), verified_at)
                and _same_timestamp(event.occurred_at, verified_at)
            ):
                issues.append("completion-time-mismatch")
    return ImportedCompletionBackfill(
        source_path=path,
        source_raw_digest=sha256(raw).hexdigest() if raw is not None else None,
        source_verified_at=verified_at,
        status="unresolved" if issues else "reconciled",
        unresolved=tuple(issues),
    )


def _review_turn(
    event: MappedLegacyEvent,
    original_event: dict[str, JsonValue],
    document: str | None,
    root: str,
    files: Mapping[str, bytes],
) -> ImportedReviewTurn:
    data = event.data
    response_ref = _text(data.get("response"))
    assert event.story is not None
    path = _path(root, event.story, response_ref, proof=True) if response_ref else None
    raw = files.get(path) if path is not None else None
    digest = sha256(raw).hexdigest() if raw is not None else None
    source = backfill_raw = None
    issues: list[str] = []
    if "backfill" in original_event:
        source, backfill_raw, issues = _backfill_source(
            original_event["backfill"], path, event.story, root, files
        )
    response = _response(path, raw) if path is not None else None
    basis = _text(data.get("start_basis"))
    start_path = start_digest = None
    if response is None:
        issues.append("response-unavailable")
    else:
        if (
            response.story,
            response.level,
            response.artifact_path,
            response.role,
            response.round,
        ) != (
            event.story,
            data.get("level"),
            document,
            data.get("role"),
            data.get("round"),
        ):
            issues.append("response-identity-mismatch")
        agent = data.get("agent")
        session = (
            response.author_session
            if response.role == "author"
            else response.reviewer_session
        )
        if (
            isinstance(agent, dict)
            and agent.get("session") is not None
            and agent["session"] != session
        ):
            issues.append("response-session-mismatch")
        try:
            digest_fields = (
                "response_sha256",
                "response_digest",
                "source_digest",
                "source_sha256",
            )
            expected_response = _declared_digest(
                {key: data[key] for key in digest_fields if data.get(key) is not None},
                *digest_fields,
            )
        except ValueError:
            expected_response = ""
        if expected_response is not None and expected_response != digest:
            issues.append("response-digest-mismatch")
        claim = data.get(
            "output_digest" if response.role == "author" else "input_digest"
        )
        if not isinstance(claim, str) or claim.removeprefix(
            "sha256:"
        ) != response.artifact_digest.removeprefix("sha256:"):
            issues.append("artifact-digest-mismatch")
        if not (
            _same_timestamp(data.get("submitted_at"), response.submitted_at)
            and _same_timestamp(event.occurred_at, response.submitted_at)
        ):
            issues.append("submission-time-mismatch")

        start = response.started_at
        if basis == "prior-submit" and path is not None:
            prior = _prior_response(path, response, files)
            if prior is not None:
                start_path, start_raw, predecessor = prior
                start_digest = sha256(start_raw).hexdigest()
                start = predecessor.submitted_at
                if response.start_basis not in (None, "prior-submit"):
                    issues.append("start-basis-mismatch")
                if response.start_source not in (
                    None,
                    start_path,
                    start_path.rsplit("/", 1)[-1],
                ):
                    issues.append("start-source-mismatch")
                assert raw is not None
                stated_digest = _parse(raw).header.get("start_source_digest")
                if stated_digest not in (None, start_digest, f"sha256:{start_digest}"):
                    issues.append("start-source-digest-mismatch")
                if (
                    response.start_basis == "prior-submit"
                    and response.started_at is not None
                    and not _same_timestamp(response.started_at, start)
                ):
                    issues.append("start-time-mismatch")
            else:
                start = None
        elif (basis, response.start_basis) not in (
            ("recorded", None),
            ("recorded", "recorded"),
            ("claim", "claim"),
        ):
            start = None
        if start is None or not isinstance(data.get("started_at"), str):
            issues.append("start-basis-unavailable")
        elif not _same_timestamp(data.get("started_at"), start):
            issues.append("start-time-mismatch")
        submitted = _utc_timestamp(response.submitted_at)
        if submitted is not None and any(
            stamp is not None and stamp > submitted
            for stamp in (_utc_timestamp(start), _utc_timestamp(response.started_at))
        ):
            issues.append("start-follows-submission")
    return ImportedReviewTurn(
        response_path=path,
        response_raw_digest=digest,
        backfill_source_path=source,
        backfill_source_raw_digest=sha256(backfill_raw).hexdigest()
        if backfill_raw is not None
        else None,
        start_basis=basis,
        source_started_at=response.started_at if response is not None else None,
        source_submitted_at=response.submitted_at if response is not None else None,
        start_source_path=start_path,
        start_source_raw_digest=start_digest,
        status="unresolved" if issues else "reconciled",
        unresolved=tuple(issues),
    )


def _declared_acceptance(
    path: str,
    event: MappedLegacyEvent,
    declared: str | None,
    files: Mapping[str, bytes],
) -> tuple[str, tuple[ImportedReviewProof, ...]] | None:
    raw = files.get(path)
    if (
        event.event_type != "core.design.accepted"
        or raw is None
        or _legacy_story(path) != event.story
    ):
        return None
    try:
        record = json.loads(raw)
    except (UnicodeError, ValueError):
        return None
    if (
        not isinstance(record, dict)
        or record.get("schema") != "aitm.declared-design-acceptance/v1"
    ):
        return None
    artifact = _text(record.get("artifact"))
    policy, reviews = record.get("review_policy"), record.get("reviews")
    if (
        artifact is None
        or not isinstance(policy, dict)
        or not isinstance(reviews, dict)
    ):
        return None
    if (
        record.get("issue") != event.story
        or _legacy_story(artifact) != event.story
        or record.get("decision") != "accepted"
        or _declared_digest(record, "raw_sha256") != declared
        or ("levels" in event.data and event.data["levels"] != policy.get("required"))
        or (
            "assurance" in event.data
            and event.data["assurance"] != policy.get("assurance")
        )
    ):
        raise ValueError(
            "declared design acceptance disagrees with the source occurrence"
        )
    parent = path.rsplit("/", 1)[0]
    snapshot = files.get(artifact)
    matches = snapshot is not None and sha256(snapshot).hexdigest() == declared
    levels = []
    for level in _LEVELS:
        entry = reviews.get(level)
        if not isinstance(entry, dict) or (name := _text(entry.get("path"))) is None:
            continue
        source = f"{parent}/{repository_path(name)}"
        response = files.get(source)
        observed = sha256(response).hexdigest() if response is not None else None
        expected = _declared_digest(entry, "sha256")
        if observed is not None and observed != expected:
            raise ValueError("declared review digest disagrees with pinned evidence")
        verified = (
            matches and observed is not None and entry.get("verdict") == "accepted"
        )
        levels.append(
            ImportedReviewProof(
                source_path=source,
                source_raw_digest=observed,
                level=level,
                outcome=_text(entry.get("verdict")),
                status="verified-snapshot" if verified else "unresolved",
                coverage=_text(policy.get("assurance")) or "unresolved"
                if verified
                else "unresolved",
                snapshot_raw_digest=declared if verified else None,
            )
        )
    return artifact, tuple(levels)


def _preserve_binding(
    event: MappedLegacyEvent, files: Mapping[str, bytes], output: dict[str, bytes]
) -> None:
    story = event.story
    if story is None or _legacy_story(event.origin.path) != story:
        raise ValueError("legacy binding occurrence is outside its story scope")
    root = str(PurePosixPath(event.origin.path).parent)
    archive = f"{story_event_path(story).rsplit('/', 1)[0]}/evidence/migration"
    data = event.data
    role = _text(data.get("role", data.get("kind")))
    if role is None and event.event_type in {
        "core.design.accepted",
        "core.plan.accepted",
    }:
        role = event.event_type.split(".")[1]
    name = _text(data.get("path", data.get("doc", data.get("artifact"))))
    if name is not None and "/" not in name and role in {"plan", "design"}:
        name = f"{role}/{name}"
    document = _path(root, story, name) if name is not None else None
    declared = _declared_digest(
        data,
        "raw_digest",
        "sha256",
        "digest",
        "final_digest",
        "design_sha256",
        "artifact-sha256",
    )
    proofs: dict[str, ImportedReviewProof] = {}
    for name in _proof_paths(data):
        path = _path(root, story, name, proof=True)
        proof, manifest = _review_proof(
            path, event, document, role, files, archive, output
        )
        proofs[path] = proof
        if (
            name == data.get("record")
            and (acceptance := _declared_acceptance(path, event, declared, files))
            is not None
        ):
            artifact, levels = acceptance
            if document is not None and document != artifact:
                raise ValueError("declared design acceptance disagrees on the artifact")
            document = artifact
            proofs.update({item.source_path: item for item in levels})
        if manifest is not None and document is None:
            document = manifest.artifact_path
    current = files.get(document) if document is not None else None
    observed = sha256(current).hexdigest() if current is not None else None
    candidate = current if declared is not None and declared == observed else None
    blob = _text(data.get("artifact_blob"))
    if (
        current is not None
        and declared is not None
        and blob is not None
        and _git_blob_matches(current, blob) != (candidate is not None)
    ):
        raise ValueError("raw digest disagrees with the exact declared artifact blob")
    for proof in proofs.values():
        if proof.snapshot_path is not None and proof.snapshot_raw_digest == declared:
            candidate = output[proof.snapshot_path]
    if (
        candidate is not None
        and blob is not None
        and not _git_blob_matches(candidate, blob)
    ):
        raise ValueError("replayed snapshot disagrees with the declared artifact blob")
    legacy = _canonical_claim(data)
    snapshot = _snapshot(candidate, archive, output) if candidate is not None else None
    content = (
        _document_content(candidate, story, role, legacy)
        if candidate is not None
        else None
    )
    original = _original_event(event, files)
    turn = (
        _review_turn(event, original, document, root, files)
        if event.event_type == _SUBMISSION
        else None
    )
    fact = ImportedSnapshotBinding(
        story=story,
        identity=event.identity,
        event_type=event.event_type,
        occurred_at=event.occurred_at,
        origin=event.origin,
        role=role,
        source_path=document,
        source_raw_digest=observed,
        declared_raw_digest=declared,
        snapshot_status="verified" if snapshot is not None else "unresolved",
        snapshot_path=snapshot,
        legacy_canonical_digest=legacy[0],
        legacy_canonical_version=legacy[1],
        mapped_content=content,
        acceptance="historical-only" if snapshot is not None else "unresolved",
        proofs=tuple(
            proof.model_copy(update={"snapshot_path": snapshot})
            if proof.snapshot_path is None
            and proof.snapshot_raw_digest == declared
            and proof.status == "verified-snapshot"
            else proof
            for proof in proofs.values()
        ),
        original_event=original,
        turn=turn,
        completion_backfill=_completion_backfill(
            event, original["backfill"], root, files
        )
        if event.event_type == _COMPLETION and "backfill" in original
        else None,
    )
    key = sha256(rfc8785.dumps(event.origin.model_dump(mode="json"))).hexdigest()
    output[f"{archive}/bindings/{key}.json"] = (
        rfc8785.dumps(fact.model_dump(mode="json", by_alias=True)) + b"\n"
    )


def preserve_accepted_bindings(
    mapped: MappedRecords, source_files: Mapping[str, bytes]
) -> dict[str, bytes]:
    """Return exact historical snapshots and their separately scoped proof."""
    output: dict[str, bytes] = {}
    for event in sorted(
        mapped.events, key=lambda item: (item.origin.path, item.origin.line)
    ):
        if event.event_type in _RECORD_TYPES:
            _preserve_binding(event, source_files, output)
    return output

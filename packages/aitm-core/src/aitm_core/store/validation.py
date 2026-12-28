"""Validate planning history against the independently supplied store anchor."""

import json
import re
from collections.abc import Callable, Iterator
from dataclasses import dataclass
from enum import StrEnum
from hashlib import sha256
from itertools import batched
from pathlib import PurePosixPath
from typing import Literal, Protocol

from pydantic import JsonValue

from aitm_core.events import UnavailableReducer, core_reducers, fold
from aitm_core.models.common import CommandResult, LocalOutcome, StoreAnchor
from aitm_core.models.operations import WriteAuthorization, repository_path, story_scope
from aitm_core.store.backend import Snapshot
from aitm_core.store.objects import GitCommandError, Repository, UnknownTree

_ROOT_MARKER = b"aitm-planning-root: v1"
MIGRATION_RECEIPT_PATH = ".aitm/migration-receipt.json"
MIGRATION_ARCHIVE = ".aitm/migration/legacy-input/"
_ALLOWED_DATA = frozenset(
    {
        ".csv",
        ".diff",
        ".jpeg",
        ".jpg",
        ".json",
        ".jsonl",
        ".md",
        ".patch",
        ".pdf",
        ".png",
        ".toml",
        ".tsv",
        ".txt",
        ".yaml",
        ".yml",
    }
)
_MONTH = re.compile(r"[0-9]{4}-(?:0[1-9]|1[0-2])")
_SCHEMA = re.compile(r"aitm\.[a-z0-9.-]+/v1")
_EXTENSION_DIRECTORY = re.compile(r"[a-z][a-z0-9-]*")
CORE_ROOT_NAMES = frozenset(
    {
        "README.md",
        "store.json",
        "migration-receipt.json",
        "operations",
        "repairs",
        "ideas",
        "drafts",
        "identity",
        "managed",
    }
)
CORE_STORY_NAMES = frozenset(
    {
        "description.md",
        "draft.md",
        "story.md",
        "events.jsonl",
        "attachments",
        "design",
        "evidence",
        "plan",
        "retro",
        "operations",
    }
)


class PlanningPath(StrEnum):
    MIGRATION_SOURCE = "migration-source"
    DATA = "data"
    EXTENSION_DATA = "extension-data"
    STORE = "store"
    MIGRATION_RECEIPT = "migration-receipt"
    OPERATION = "operation"
    IDENTITY = "identity"
    MANAGED = "managed"
    REPAIR = "repair"
    EVENTS = "events"


@dataclass(frozen=True, slots=True)
class ValidationReport:
    outcome: LocalOutcome
    tip: str
    reason: str | None = None
    valid_prefix: str | None = None
    first_invalid: str | None = None


@dataclass(frozen=True, slots=True)
class DiagnosedHistory:
    valid_prefix: Snapshot
    first_invalid: str
    bad_tip: Snapshot
    reason: str


class ForwardRepairVerifier(Protocol):
    def __call__(
        self,
        anchor: StoreAnchor,
        diagnosed_history: DiagnosedHistory,
        candidate: Snapshot,
    ) -> ValidationReport: ...


@dataclass(frozen=True, slots=True)
class _Entry:
    mode: str
    kind: str
    oid: str


def classify_planning_path(path: str) -> PlanningPath:
    normalized = PurePosixPath(repository_path(path))
    parts = normalized.parts
    suffix = normalized.suffix.lower()
    if parts[0] != ".aitm" or any(part.casefold() == ".git" for part in parts):
        raise ValueError(f"outside planning data paths: {path}")
    if parts == (".aitm", "README.md"):
        return PlanningPath.DATA
    if parts == (".aitm", "store.json"):
        return PlanningPath.STORE
    if path == MIGRATION_RECEIPT_PATH:
        return PlanningPath.MIGRATION_RECEIPT
    if path.startswith(MIGRATION_ARCHIVE) and re.fullmatch(
        r"(?:index|history)\.json|[0-9a-f]{64}\.txt",
        path.removeprefix(MIGRATION_ARCHIVE),
    ):
        return PlanningPath.MIGRATION_SOURCE
    if len(parts) == 3 and suffix == ".json":
        if parts[1] == "operations":
            return PlanningPath.OPERATION
        if parts[1] == "repairs":
            return PlanningPath.REPAIR
    if (
        len(parts) == 4
        and parts[1] == "identity"
        and re.fullmatch(r"[0-9a-f]{64}", parts[2])
        and re.fullmatch(
            r"(?:reservation|issue|owner|graduated|projection|claim-[0-9]+)\.json",
            parts[3],
        )
    ):
        return PlanningPath.IDENTITY
    if (
        len(parts) == 4
        and parts[1] == "managed"
        and re.fullmatch(r"[0-9a-f]{64}", parts[2])
        and re.fullmatch(r"(?:owner|revision-[1-9][0-9]*)\.json", parts[3])
    ):
        return PlanningPath.MANAGED
    if story_scope(path) is not None:
        tail = parts[4:]
        if tail == ("events.jsonl",):
            return PlanningPath.EVENTS
        if len(tail) == 1 and tail[0] in {"description.md", "draft.md", "story.md"}:
            return PlanningPath.DATA
        if len(tail) >= 2 and suffix in _ALLOWED_DATA:
            if tail[0] in {"attachments", "design", "evidence", "plan", "retro"}:
                return PlanningPath.DATA
            if tail[0] == "operations" and suffix == ".json":
                return PlanningPath.OPERATION
            if tail[0] not in CORE_STORY_NAMES | {
                "core"
            } and _EXTENSION_DIRECTORY.fullmatch(tail[0]):
                return PlanningPath.EXTENSION_DATA
    if len(parts) >= 4 and suffix in _ALLOWED_DATA:
        if (
            parts[1] == "ideas"
            and _MONTH.fullmatch(parts[2])
            and len(parts) == 4
            and suffix == ".md"
        ):
            return PlanningPath.DATA
        if parts[1] == "drafts":
            if parts[2] == "discarded" and len(parts) == 4 and suffix == ".json":
                return PlanningPath.DATA
            if _MONTH.fullmatch(parts[2]) and len(parts) >= 5:
                if parts[4:] == ("draft.md",) or (
                    len(parts) >= 6 and parts[4] == "attachments"
                ):
                    return PlanningPath.DATA
    if (
        len(parts) >= 3
        and suffix in _ALLOWED_DATA
        and parts[1] not in CORE_ROOT_NAMES | {"core", "stories"}
        and _EXTENSION_DIRECTORY.fullmatch(parts[1])
    ):
        return PlanningPath.EXTENSION_DATA
    raise ValueError(f"unauthorized planning data path: {path}")


def _entries(repository: Repository, snapshot: Snapshot) -> dict[str, _Entry]:
    raw = repository.read_tree_entries(snapshot.tree)
    entries = {}
    for line in raw.split(b"\0"):
        if line:
            header, name = line.split(b"\t", 1)
            mode, kind, oid = header.decode("ascii").split()
            path = name.decode("utf-8")
            if path in entries:
                raise ValueError(f"duplicate planning path: {path}")
            entries[path] = _Entry(mode, kind, oid)
    return entries


def _unique_fields(pairs: list[tuple[str, JsonValue]]) -> dict[str, JsonValue]:
    row = {}
    for name, value in pairs:
        if name in row:
            raise ValueError(f"duplicate planning field: {name}")
        row[name] = value
    return row


def _typed_json(data: bytes, path: str) -> dict[str, JsonValue]:
    row = json.loads(data, object_pairs_hook=_unique_fields)
    if not isinstance(row, dict):
        raise ValueError(f"expected a planning object in {path}")
    version = row.get("schema", row.get("schema_version"))
    if not isinstance(version, str) or _SCHEMA.fullmatch(version) is None:
        raise ValueError(f"unsupported planning schema in {path}")
    return row


def read_history(repo, snapshot):
    from aitm_core.migration.history import PATH, Historical, verify_approval

    blobs = repo.read_blobs(snapshot.tree, (PATH, MIGRATION_RECEIPT_PATH))
    receipt = _typed_json(blobs[MIGRATION_RECEIPT_PATH], MIGRATION_RECEIPT_PATH)
    required = ("code_revision", "input_tip", "declaration_hash", "workflow_digest")
    if (
        receipt.get("schema") != "aitm.migration-receipt/v1"
        or not all(isinstance(receipt.get(k), str) for k in required)
        or receipt["input_tip"] != receipt.get("approved_prefix")
        or not isinstance(receipt.get("deviations"), list)
        or not all(isinstance(d, str) for d in receipt["deviations"])
    ):
        raise ValueError("invalid historical receipt")
    approved = verify_approval(
        repo,
        receipt["code_revision"],
        receipt["input_tip"],
        receipt["declaration_hash"],
        receipt["workflow_digest"],
        receipt["deviations"],
    )
    return Historical.load(blobs[PATH], receipt["deviations"], approved)


def _check_tree(
    repository: Repository,
    anchor: StoreAnchor,
    before: Snapshot,
    candidate: Snapshot,
    old: dict[str, _Entry],
    new: dict[str, _Entry],
    *,
    cutover: bool = False,
) -> None:
    if cutover and MIGRATION_RECEIPT_PATH not in new:
        raise ValueError("migration cutover requires its receipt")
    from aitm_core.migration.history import PATH

    if PATH in old and not cutover:
        history = read_history(repository, before)
        for path in old.keys() | new.keys():
            if old.get(path) != new.get(path):
                history.check_path(path)
    typed = {}
    extension_changes = set()
    extension_authorizations = set()
    for path, entry in new.items():
        if entry.mode != "100644" or entry.kind != "blob":
            raise ValueError(
                f"planning data requires a regular non-executable blob: {path}"
            )
        role = classify_planning_path(path)
        if old.get(path) != entry:
            if role is PlanningPath.EXTENSION_DATA:
                extension_changes.add(path)
            elif role is PlanningPath.MIGRATION_SOURCE:
                if not cutover:
                    raise ValueError(f"migration source is immutable: {path}")
            elif role is not PlanningPath.DATA:
                typed[path] = role

    retained = {}
    for path, entry in old.items():
        if new.get(path) == entry:
            continue
        role = classify_planning_path(path)
        if role is PlanningPath.EXTENSION_DATA:
            extension_changes.add(path)
        if role in {
            PlanningPath.OPERATION,
            PlanningPath.REPAIR,
            PlanningPath.IDENTITY,
            PlanningPath.MANAGED,
            PlanningPath.MIGRATION_RECEIPT,
            PlanningPath.MIGRATION_SOURCE,
        }:
            raise ValueError(f"retained planning record changed: {path}")
        if role == PlanningPath.EVENTS:
            if path not in new:
                raise ValueError(f"event stream removed: {path}")
            retained[path] = role

    blobs = repository.read_blobs(candidate.tree, tuple(typed))
    prefix = repository.read_blobs(before.tree, tuple(retained))
    for path, role in typed.items():
        content = blobs[path]
        if content is None:
            raise ValueError(f"missing planning blob: {path}")
        if role == PlanningPath.EVENTS:
            previous = prefix.get(path)
            if previous:
                boundary = previous if previous.endswith(b"\n") else previous + b"\n"
                if not content.startswith(boundary):
                    raise ValueError(f"event stream is not append-only: {path}")
            state = fold(content.splitlines(keepends=True), core_reducers())
            if state.story_id not in (None, story_scope(path)):
                raise ValueError(f"event stream belongs to a different story: {path}")
            continue
        row = _typed_json(content, path)
        if role == PlanningPath.MIGRATION_RECEIPT:
            if not cutover:
                raise ValueError(
                    "only the verified migration cutover can create its receipt"
                )
            if row.get("schema") != "aitm.migration-receipt/v1":
                raise ValueError(f"unsupported migration receipt schema: {path}")
        if role == PlanningPath.IDENTITY:
            if path.endswith("/graduated.json"):
                from aitm_core.graduation import validate_graduated_record

                validate_graduated_record(path, content)
            elif path.endswith("/projection.json"):
                from aitm_core.graduation import GraduatedRecord
                from aitm_core.providers.local import ProjectionRecord

                marker = path.removesuffix("projection.json") + "graduated.json"
                issued = repository.read_blobs(candidate.tree, (marker,))[marker]
                if issued is None:
                    raise ValueError("Local projection requires an issued story.")
                story = GraduatedRecord.model_validate_json(issued)
                projected = ProjectionRecord.model_validate_json(content).result
                if (
                    projected.status != "completed"
                    or projected.action.action_id != "project-backlog"
                    or projected.action.operation_id != story.intent.operation_id
                    or projected.publication.issue != story.issue
                    or story.issue.issuer.backlog != "local"
                ):
                    raise ValueError("Invalid local projection receipt.")
            else:
                from aitm_core.providers.identity import validate_identity_record

                validate_identity_record(path, content)
        if role == PlanningPath.MANAGED:
            from aitm_core.managed.incarnations import validate_managed_record

            validate_managed_record(
                path,
                content,
                lambda name: (
                    repository.read_blobs(before.tree, (name,))[name]
                    if name in old
                    else None
                ),
                lambda name: repository.read_blobs(candidate.tree, (name,))[name],
            )
        if role == PlanningPath.STORE:
            if (
                row.get("schema") != "aitm.store/v1"
                or row.get("store_uuid") != anchor.store_uuid
            ):
                raise ValueError(
                    f"planning store identity or schema disagrees with its anchor: {path}"
                )
        if role == PlanningPath.OPERATION:
            if row.get("schema_version") != "aitm.operation-record/v1":
                raise ValueError(f"unsupported transaction record: {path}")
            command = CommandResult.model_validate(row.get("command"))
            identity = sha256(command.operation_id.encode("utf-8")).hexdigest()
            request = row.get("request_digest")
            story = story_scope(path)
            declared_story = row.get("story")
            if story is None:
                if declared_story is not None:
                    raise ValueError(
                        f"story record requires its owning story path: {path}"
                    )
                directory = ".aitm/operations"
            else:
                if type(declared_story) is not int or declared_story != story:
                    raise ValueError(
                        f"operation record does not match its owning story: {path}"
                    )
                directory = f".aitm/stories/{story // 100:03d}/{story}/operations"
            if (
                path != f"{directory}/{identity}.json"
                or row.get("base") != before.revision
                or not isinstance(request, str)
                or re.fullmatch(r"[0-9a-f]{64}", request) is None
            ):
                raise ValueError(f"unbound transaction record: {path}")
            authority = row.get("authorization")
            if isinstance(authority, dict) and (
                "extension" in authority or "owned_paths" in authority
            ):
                receipt = WriteAuthorization.model_validate_json(json.dumps(authority))
                if (
                    receipt.extension is None
                    or command.local is not LocalOutcome.COMPLETED
                ):
                    raise ValueError(f"invalid extension operation receipt: {path}")
                for owned in receipt.owned_paths:
                    if (
                        classify_planning_path(owned) is not PlanningPath.EXTENSION_DATA
                        or owned in extension_authorizations
                    ):
                        raise ValueError(f"ambiguous extension write receipt: {owned}")
                    extension_authorizations.add(owned)
    if PATH in new and (cutover or PlanningPath.EVENTS in typed.values()):
        from aitm_core.relationships import read_graph

        read_graph(repository, candidate)
    unproven = extension_changes - extension_authorizations
    if unproven:
        raise ValueError(
            f"extension data lacks a matching operation receipt: {min(unproven)}"
        )


@dataclass(frozen=True, slots=True)
class _NativePrefix:
    tip: Snapshot
    entries: dict[str, _Entry]
    history: list[list[str]]
    code: str


def _proved_candidate(repository: Repository, candidate: Snapshot) -> bool:
    try:
        return (
            repository.has_complete_history_objects(candidate.revision)
            and repository.read_tree(candidate.revision) == candidate
        )
    except (GitCommandError, OSError, UnknownTree):
        return False


def _walk(
    anchor: StoreAnchor,
    tip: str,
    repository: Repository,
    forward_repair_verifier: ForwardRepairVerifier | None,
    *,
    admitted_code: str | None = None,
    accept_prefix: Callable[[_NativePrefix], None] | None = None,
    prefix: _NativePrefix | None = None,
    candidate: Snapshot | None = None,
) -> ValidationReport:
    if anchor.planning_ref != repository.ref or not anchor.code_default_ref.startswith(
        "refs/"
    ):
        raise ValueError(
            "anchor does not identify the configured planning and code refs"
        )
    revision = repository._oid(tip)
    if repository.is_shallow():
        return ValidationReport(
            LocalOutcome.UNAVAILABLE, revision, "complete-planning-history-required"
        )
    anchor_root = repository._oid(anchor.root_commit)
    code = (
        repository.resolve_commit_ref(anchor.code_default_ref)
        if admitted_code is None
        else repository._oid(admitted_code)
    )
    if repository.has_common_ancestor(revision, code):
        return ValidationReport(LocalOutcome.INTEGRITY_ERROR, revision, "code-ancestry")

    from aitm_core.store.fetch import verified_migration_tip

    base = verified_migration_tip(repository, anchor, code)
    if (
        base is not None
        and repository.is_ancestor(base, revision) is True
        and repository.has_complete_history_objects(revision)
    ):
        previous = repository.read_tree(base)
        entries = _entries(repository, previous)
        # Recheck any earlier repair with the caller's verifier.
        if not any(path.startswith(".aitm/repairs/") for path in entries):
            suffix = repository.history_with_parents(revision, after=base)
            if revision == base or (suffix and suffix[-1][0] == revision):
                return _walk_v1(
                    anchor,
                    revision,
                    repository,
                    previous,
                    entries,
                    suffix,
                    forward_repair_verifier,
                )

    history = repository.history_with_parents(revision)
    if (
        prefix is not None
        and candidate is not None
        and code == prefix.code
        and len(history) == len(prefix.history) + 1
        and history[:-1] == prefix.history
        and history[-1] == [revision, prefix.tip.revision]
        and _proved_candidate(repository, candidate)
    ):
        return _walk_v1(
            anchor,
            revision,
            repository,
            prefix.tip,
            prefix.entries,
            history[-1:],
            forward_repair_verifier,
        )
    if (
        not history
        or history[0] != [anchor_root]
        or repository.commit_header_parents(anchor_root)
    ):
        return ValidationReport(
            LocalOutcome.INTEGRITY_ERROR, revision, "planning-root-mismatch"
        )
    root = repository.read_tree(anchor_root)
    if _entries(repository, root):
        native_error = "nonempty-planning-root"
    elif _ROOT_MARKER not in repository.read_commit_message(root.revision).splitlines():
        native_error = "planning-root-marker-missing"
    else:

        def accept(tip: Snapshot, entries: dict[str, _Entry]) -> None:
            if accept_prefix is not None:
                accept_prefix(_NativePrefix(tip, entries, history, code))

        return _walk_v1(
            anchor,
            revision,
            repository,
            root,
            {},
            history[1:],
            forward_repair_verifier,
            accept_prefix=accept if accept_prefix is not None else None,
        )
    return _walk_legacy(
        anchor,
        revision,
        code,
        repository,
        history,
        native_error,
        forward_repair_verifier,
    )


def _exact_parent(
    repository: Repository, commit: str, parents: list[str], expected: str
) -> bool:
    return parents == [expected] and repository.commit_header_parents(commit) == (
        expected,
    )


def _walk_legacy(
    anchor: StoreAnchor,
    revision: str,
    code: str,
    repository: Repository,
    history: list[list[str]],
    native_error: str,
    forward_repair_verifier: ForwardRepairVerifier | None,
) -> ValidationReport:
    from aitm_core.migration.apply import (
        configured_legacy_root,
        validate_cutover_snapshot,
    )

    legacy = configured_legacy_root(repository, anchor, code)
    if legacy is None:
        return ValidationReport(LocalOutcome.INTEGRITY_ERROR, revision, native_error)

    approved_tip = repository._oid(legacy.approved_tip)
    approved = repository.history_with_parents(approved_tip)
    if (
        not approved
        or approved[0] != [anchor.root_commit]
        or approved[0] != [legacy.root_commit]
        or approved[-1][0] != approved_tip
    ):
        return ValidationReport(
            LocalOutcome.INTEGRITY_ERROR,
            revision,
            "legacy-planning-root-or-tip-mismatch",
        )
    previous = anchor.root_commit
    for (commit, *parents), observed in _history_observations(
        repository, approved[1:], batch_size=512
    ):
        raw = (
            observed[1]
            if observed is not None
            else repository.commit_header_parents(commit)
        )
        if parents != [previous] or raw != (previous,):
            return ValidationReport(
                LocalOutcome.INTEGRITY_ERROR,
                revision,
                "legacy-planning-history-must-be-linear",
                first_invalid=commit,
            )
        previous = commit
    for observed, expected in zip(history, approved, strict=False):
        if observed != expected:
            return ValidationReport(
                LocalOutcome.INTEGRITY_ERROR,
                revision,
                "legacy-planning-prefix-mismatch",
                first_invalid=observed[0],
            )
    if len(history) <= len(approved):
        return ValidationReport(
            LocalOutcome.UNAVAILABLE, revision, "legacy-planning-cutover-required"
        )
    (commit, *parents), *following = history[len(approved) :]
    if not _exact_parent(repository, commit, parents, approved_tip):
        return ValidationReport(
            LocalOutcome.INTEGRITY_ERROR,
            revision,
            "migration-cutover-must-follow-approved-tip",
            first_invalid=commit,
        )
    try:
        before = repository.read_tree(approved_tip)
        candidate = repository.read_tree(commit)
        tree = _entries(repository, candidate)
        _check_tree(repository, anchor, before, candidate, {}, tree, cutover=True)
        validate_cutover_snapshot(repository, anchor, code, approved_tip, candidate)
    except ValueError as error:
        return ValidationReport(
            LocalOutcome.INTEGRITY_ERROR, revision, str(error), first_invalid=commit
        )
    return _walk_v1(
        anchor,
        revision,
        repository,
        candidate,
        tree,
        following,
        forward_repair_verifier,
    )


def _history_observations(
    repository: Repository, history: list[list[str]], *, batch_size: int = 16
) -> Iterator[tuple[list[str], tuple[Snapshot, tuple[str, ...]] | None]]:
    read_group = getattr(repository, "read_history_commits", None)
    if read_group is None:
        yield from ((row, None) for row in history)
        return
    for group in batched(history, batch_size):
        observations = read_group(tuple(row[0] for row in group))
        if observations is None:
            yield from ((row, None) for row in group)
        else:
            yield from zip(group, observations, strict=True)


def _walk_v1(
    anchor: StoreAnchor,
    revision: str,
    repository: Repository,
    initial: Snapshot,
    entries: dict[str, _Entry],
    history: list[list[str]],
    forward_repair_verifier: ForwardRepairVerifier | None,
    *,
    accept_prefix: Callable[[Snapshot, dict[str, _Entry]], None] | None = None,
) -> ValidationReport:
    previous = valid = initial
    last_tree = valid_tree = entries
    first_invalid = reason = None
    repair_refused = False
    repaired = False
    for (commit, *parents), observed in _history_observations(repository, history):
        if parents == [previous.revision]:
            raw_parents = (
                observed[1]
                if observed is not None
                else repository.commit_header_parents(commit)
            )
        else:
            raw_parents = ()
        if raw_parents != (previous.revision,):
            return ValidationReport(
                LocalOutcome.INTEGRITY_ERROR,
                revision,
                "planning-history-must-be-linear",
                valid.revision,
                commit,
            )
        candidate = (
            observed[0] if observed is not None else repository.read_tree(commit)
        )
        tree = _entries(repository, candidate)
        added_repair = any(
            path.startswith(".aitm/repairs/") and last_tree.get(path) != entry
            for path, entry in tree.items()
        )
        if first_invalid is not None:
            if added_repair:
                if not callable(forward_repair_verifier):
                    return ValidationReport(
                        LocalOutcome.UNAVAILABLE,
                        revision,
                        "forward-repair-verifier-unavailable",
                        valid.revision,
                        first_invalid,
                    )
                diagnosis = DiagnosedHistory(
                    valid, first_invalid, previous, reason or "invalid-planning-data"
                )
                proof = forward_repair_verifier(anchor, diagnosis, candidate)
                if (
                    not isinstance(proof, ValidationReport)
                    or proof.outcome != LocalOutcome.COMPLETED
                    or proof.tip != commit
                ):
                    repair_refused = True
                else:
                    _check_tree(repository, anchor, valid, candidate, valid_tree, tree)
                    first_invalid = reason = None
                    repair_refused = False
                    valid, valid_tree = candidate, tree
                    repaired = True
        else:
            try:
                if added_repair:
                    raise ValueError(
                        "forward repair requires a diagnosed invalid history"
                    )
                _check_tree(repository, anchor, valid, candidate, valid_tree, tree)
            except ValueError as error:
                first_invalid, reason = commit, str(error)
            else:
                valid, valid_tree = candidate, tree
        previous, last_tree = candidate, tree

    if first_invalid is not None:
        return ValidationReport(
            LocalOutcome.INTEGRITY_ERROR,
            revision,
            "forward-repair-proof-refused" if repair_refused else reason,
            valid.revision,
            first_invalid,
        )
    if accept_prefix is not None and not repaired:
        accept_prefix(valid, valid_tree)
    return ValidationReport(
        LocalOutcome.COMPLETED, revision, valid_prefix=valid.revision
    )


def validate_history(
    anchor: StoreAnchor,
    tip: str,
    *,
    repository: Repository,
    forward_repair_verifier: ForwardRepairVerifier
    | Literal["default"]
    | None = "default",
) -> ValidationReport:
    """Read and validate without moving refs, checking out trees or editing the index."""
    return _validate_history(anchor, tip, repository, forward_repair_verifier)


def _validate_history(
    anchor: StoreAnchor,
    tip: str,
    repository: Repository,
    verifier: ForwardRepairVerifier | Literal["default"] | None,
    *,
    admitted_code: str | None = None,
    accept_prefix: Callable[[_NativePrefix], None] | None = None,
    prefix: _NativePrefix | None = None,
    candidate: Snapshot | None = None,
) -> ValidationReport:
    try:
        if verifier == "default":
            from aitm_core.store.repair import repair_verifier

            verifier = repair_verifier(repository)
        return _walk(
            anchor,
            tip,
            repository,
            verifier,
            admitted_code=admitted_code,
            accept_prefix=accept_prefix,
            prefix=prefix,
            candidate=candidate,
        )
    except (GitCommandError, OSError, UnavailableReducer) as error:
        return ValidationReport(LocalOutcome.UNAVAILABLE, tip, str(error))
    except ValueError as error:
        return ValidationReport(LocalOutcome.INTEGRITY_ERROR, tip, str(error))


def native_transaction_validation(
    anchor: StoreAnchor,
    repository: Repository,
    pin_failure: Callable[[str], ValidationReport | None],
) -> Callable[[Snapshot, Snapshot | None], ValidationReport]:
    """Lend a validated native prefix to one candidate inside the same ref gate."""
    prefix: _NativePrefix | None = None

    def accept(proof: _NativePrefix) -> None:
        nonlocal prefix
        prefix = proof

    def check(before: Snapshot, candidate: Snapshot | None) -> ValidationReport:
        nonlocal prefix
        proven, prefix = prefix, None
        target = before if candidate is None else candidate
        conflict = pin_failure(target.revision)
        if conflict is not None:
            return conflict
        if candidate is None:
            return _validate_history(
                anchor, before.revision, repository, "default", accept_prefix=accept
            )
        return _validate_history(
            anchor,
            candidate.revision,
            repository,
            "default",
            prefix=proven if proven is not None and proven.tip == before else None,
            candidate=candidate,
        )

    return check

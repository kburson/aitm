"""Rebuild an index from one pinned tree without consulting a worktree."""

from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path

from aitm_core.documents import DocumentError, _parse
from aitm_core.events import core_reducers, fold
from aitm_core.models.events import validate_envelope
from aitm_core.models.evidence import OutcomeRecorded
from aitm_core.models.lifecycle import LifecycleState
from aitm_core.models.operations import story_event_path, story_scope
from aitm_core.reducers.evidence import EvidenceState
from aitm_core.store.backend import Snapshot
from aitm_core.store.objects import GitCommandError, Repository
from aitm_core.store.validation import _entries

from .schema import IndexRow
from .storage import SQLITE_INDEX, IndexBasis, IndexStorage, OwnerProjection


@dataclass(frozen=True, slots=True)
class IndexView:
    snapshot: Snapshot
    repository: Repository
    database: Path
    storage: IndexStorage = field(
        default=SQLITE_INDEX, kw_only=True, compare=False, repr=False
    )

    def project(self, basis: IndexBasis) -> tuple[OwnerProjection, ...]:
        return _project(self, basis)


def _owner(path: str) -> str:
    story = story_scope(path)
    if story is not None:
        return f"story/{story}"
    if path.startswith(".aitm/ideas/") and path.endswith(".md"):
        return f"idea/{path}"
    if path.startswith(".aitm/drafts/") and path.endswith("/draft.md"):
        return f"draft/{path}"
    return f"file/{path}"


def _changed_owners(view: IndexView, previous: str, all_owners: set[str]) -> set[str]:
    if not previous:
        return all_owners
    repo = view.repository
    try:
        data = repo._git(
            "diff-tree",
            "-r",
            "--no-commit-id",
            "--name-only",
            "--no-renames",
            "-z",
            repo._oid(previous),
            view.snapshot.tree,
        )
    except (GitCommandError, ValueError):
        return all_owners
    return {_owner(path.decode()) for path in data.split(b"\0") if path}


def _story(
    owner: str, event_path: str, stream: bytes
) -> tuple[IndexRow | None, tuple[tuple[int, str], ...]]:
    records = tuple(validate_envelope(raw) for raw in stream.splitlines(keepends=True))
    story = fold(records, core_reducers())
    events = tuple(
        (sequence, record.model_dump_json(exclude_none=True))
        for sequence, record in sorted(
            {record.sequence: record for record in records}.items()
        )
    )
    lifecycle = story.domains.get("lifecycle")
    if not isinstance(lifecycle, LifecycleState):
        return None, events
    evidence = story.domains.get("evidence")
    lessons = ()
    if isinstance(evidence, EvidenceState):
        lessons = tuple(
            lesson
            for entry in evidence.facts.get("core.outcome.recorded", ())
            if isinstance(entry.payload, OutcomeRecorded)
            for lesson in entry.payload.lessons
        )
    description = lifecycle.description
    text = ""
    if description is not None:
        text = "\n".join(
            (
                description.actor,
                description.want,
                description.so_that,
                description.scope,
            )
        )
    return IndexRow(
        key=owner,
        kind="story",
        story_id=lifecycle.story_id,
        title=description.title if description else f"Story {lifecycle.story_id}",
        text=text,
        path=event_path,
        state=lifecycle.workflow_state.state_id,
        relationships=lifecycle.relationships,
        lessons=lessons,
    ), events


def _authored(owner: str, path: str, raw: bytes) -> IndexRow:
    kind = "idea" if owner.startswith("idea/") else "draft"
    title = None
    try:
        document = _parse(raw)
        candidate = document.header.get("title")
        if isinstance(candidate, str):
            title = candidate
        body = document.body.decode("utf-8")
    except DocumentError:
        body = raw.decode("utf-8")
    heading = next(
        (line[2:].strip() for line in body.splitlines() if line.startswith("# ")), None
    )
    return IndexRow(
        key=owner,
        kind=kind,
        title=title or heading or Path(path).stem,
        text=body,
        path=path,
    )


def _project(view: IndexView, basis: IndexBasis) -> tuple[OwnerProjection, ...]:
    repo = view.repository
    files = _entries(repo, view.snapshot)
    groups = defaultdict(list)
    for path in sorted(files):
        groups[_owner(path)].append(path)
    changed = _changed_owners(view, basis.tree, set(groups))
    # Include vanished groups if the old tree is no longer readable.
    changed.update(basis.owners - groups.keys())
    source_paths = {}
    for owner in sorted(changed):
        paths = groups.get(owner, ())
        if owner.startswith(("idea/", "draft/")) and paths:
            source_paths[owner] = paths[0]
        elif owner.startswith("story/"):
            story = int(owner.removeprefix("story/"))
            source = story_event_path(story)
            if source in paths:
                source_paths[owner] = source
    blobs = repo.read_blobs(view.snapshot.tree, tuple(source_paths.values()))
    updates = []
    for owner in sorted(changed):
        indexed_files = tuple((path, files[path].oid) for path in groups.get(owner, ()))
        row, events = None, ()
        source = source_paths.get(owner)
        if source is not None:
            raw = blobs[source]
            if raw is None:
                raise ValueError("indexed source is missing from the pinned tree")
            if owner.startswith("story/"):
                row, events = _story(owner, source, raw)
            else:
                row = _authored(owner, source, raw)
        updates.append(OwnerProjection(owner, indexed_files, row, events))
    return tuple(updates)


def index_snapshot(
    snapshot: Snapshot,
    *,
    repository: Repository,
    database: Path,
    storage: IndexStorage = SQLITE_INDEX,
) -> IndexView:
    """Verify the pinned tree before asking storage to replace the projection."""
    if snapshot != repository.read_tree(snapshot.revision):
        raise ValueError("snapshot does not name the pinned repository tree")
    view = IndexView(snapshot, repository, database, storage=storage)
    actual = storage.replace(database, snapshot.tree, view.project)
    return IndexView(snapshot, repository, actual, storage=storage)

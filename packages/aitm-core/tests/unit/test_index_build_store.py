"""Verify pinned-tree projections in SQLite without running Git or opening a WAL."""

import sqlite3
from contextlib import closing
from hashlib import sha256
from json import dumps, loads
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, call

import pytest

from aitm_core.index import build, schema, storage
from aitm_core.models.events import EnvelopeError
from aitm_core.store.backend import Snapshot
from aitm_core.store.objects import GitCommandError, Repository

OLD = Snapshot("planning", "1" * 40, "a" * 40)
NEW = Snapshot("planning", "2" * 40, "b" * 40)
DATABASE = Path("index.sqlite")
IDEA = ".aitm/ideas/2026-11/orchard.md"
DRAFT = ".aitm/drafts/2026-11/orchard/draft.md"
STORY_EVENTS = ".aitm/stories/000/16/events.jsonl"
ATTACHMENT = ".aitm/stories/000/16/attachments/notes.md"
OPAQUE_EVENTS = ".aitm/stories/000/17/events.jsonl"
SOURCELESS = ".aitm/stories/000/18/story.md"
GUIDE = "docs/index.md"
IDEA_KEY = "idea/.aitm/ideas/2026-11/orchard.md"
DRAFT_KEY = "draft/.aitm/drafts/2026-11/orchard/draft.md"


@pytest.fixture
def connection():
    with closing(sqlite3.connect(":memory:")) as database:
        yield database


@pytest.fixture
def tree_view(monkeypatch):
    observations = {}

    def list_entries(repository, snapshot):
        expected_snapshot, entries = observations[repository]
        assert snapshot == expected_snapshot
        return entries

    monkeypatch.setattr(build, "_entries", list_entries)

    def make_view(snapshot, entries, blobs, *, diff=None):
        repository = Mock(spec_set=Repository)
        observations[repository] = (
            snapshot,
            {path: SimpleNamespace(oid=oid) for path, oid in entries.items()},
        )

        def git(*args):
            assert diff is not None, args
            previous, result = diff
            assert args == (
                "diff-tree",
                "-r",
                "--no-commit-id",
                "--name-only",
                "--no-renames",
                "-z",
                previous,
                snapshot.tree,
            )
            if isinstance(result, GitCommandError):
                raise result
            return result

        def oid(value):
            assert diff is not None and value == diff[0]
            return value

        def read_blobs(tree, paths):
            assert tree == snapshot.tree
            assert sorted(paths) == sorted(blobs)
            return blobs

        repository._git.side_effect = git
        repository._oid.side_effect = oid
        repository.read_blobs.side_effect = read_blobs
        return build.IndexView(snapshot, repository, DATABASE)

    return make_view


def _event(story, sequence, event_id, event_type, payload, prefix=b""):
    data = {
        "v": 1,
        "id": event_id,
        "ts": "2026-11-27T12:00:00Z",
        "type": event_type,
        "story": story,
        "actor": {"kind": "tool"},
        "operation_id": event_id,
        "sequence": sequence,
        "prior_log_digest": sha256(prefix).hexdigest(),
        "data": payload,
    }
    return dumps(data).encode() + b"\n"


def _story_stream():
    workflow = {
        "workflow_id": "core",
        "revision": "c" * 64,
        "state_id": "backlog",
        "label": "Backlog",
    }
    graduation = _event(
        16,
        1,
        "graduation",
        "core.story.graduated",
        {
            "kind": "story",
            "source_kind": "draft",
            "source_id": "draft-16",
            "source_digest": "d" * 64,
            "issue": "local-16",
            "parent": 7,
            "initial_state": workflow,
        },
    )
    description = _event(
        16,
        2,
        "description",
        "core.description.set",
        {
            "title": "Pinned orchard",
            "as": "operator",
            "want": "a pinned tree",
            "so_that": "I can replay it",
            "scope": "Verify pear snapshots.",
            "content_hash": "e" * 64,
        },
        graduation,
    )
    prefix = graduation + description
    outcome = _event(
        16,
        3,
        "outcome",
        "core.outcome.recorded",
        {
            "phase": "refine",
            "workflow": workflow,
            "disposition": "refined",
            "actual_agent_hours": None,
            "qualification": "unknown",
            "lessons": ["Check pineapple evidence", "Record exact revisions"],
            "proof_refs": [],
        },
        prefix,
    )
    return prefix + outcome + description


def _replace_connection(connection, view):
    storage.SQLITE_INDEX._replace_connection(
        connection, view.snapshot.tree, view.project
    )


def _files(connection):
    return connection.execute(
        "SELECT path, owner, oid FROM files ORDER BY path"
    ).fetchall()


def _events(connection):
    return [
        (owner, sequence, loads(event))
        for owner, sequence, event in connection.execute(
            "SELECT owner, sequence, event FROM events ORDER BY owner, sequence"
        )
    ]


def _documents(connection, table):
    return {
        key: loads(payload)
        for key, payload in connection.execute(f"SELECT key, payload FROM {table}")
    }


def _matches(connection, term):
    return connection.execute(
        "SELECT key FROM search WHERE search MATCH ? ORDER BY key", (term,)
    ).fetchall()


def _indexed_tree(connection):
    return connection.execute("SELECT singleton, tree FROM metadata").fetchall()


@pytest.mark.parametrize(
    "old_version", [0, schema.INDEX_VERSION + 1], ids=["older-schema", "newer-schema"]
)
def test_initial_build_replaces_legacy_schema_and_projects_tree(
    connection, tree_view, old_version
):
    connection.execute(f"PRAGMA user_version = {old_version}")
    connection.execute("CREATE TABLE stories (legacy_title TEXT)")
    connection.execute("INSERT INTO stories VALUES ('Obsolete title')")
    connection.commit()
    story = _story_stream()
    opaque = _event(17, 1, "observation", "local.index.observed", {"recorded": True})
    view = tree_view(
        OLD,
        {
            DRAFT: "1" * 40,
            IDEA: "2" * 40,
            STORY_EVENTS: "3" * 40,
            ATTACHMENT: "4" * 40,
            OPAQUE_EVENTS: "5" * 40,
            SOURCELESS: "6" * 40,
            GUIDE: "7" * 40,
        },
        {
            DRAFT: b"# Draft orchard\nDraft body",
            IDEA: b"---\ntitle: Orchard idea\n---\n# Alternate heading\nCitrus body",
            STORY_EVENTS: story,
            OPAQUE_EVENTS: opaque,
        },
    )

    _replace_connection(connection, view)

    assert connection.execute("PRAGMA user_version").fetchone() == (
        schema.INDEX_VERSION,
    )
    assert _indexed_tree(connection) == [(1, OLD.tree)]
    assert _files(connection) == [
        (DRAFT, DRAFT_KEY, "1" * 40),
        (IDEA, IDEA_KEY, "2" * 40),
        (ATTACHMENT, "story/16", "4" * 40),
        (STORY_EVENTS, "story/16", "3" * 40),
        (OPAQUE_EVENTS, "story/17", "5" * 40),
        (SOURCELESS, "story/18", "6" * 40),
        (GUIDE, "file/docs/index.md", "7" * 40),
    ]
    assert _documents(connection, "stories") == {
        "story/16": {
            "key": "story/16",
            "kind": "story",
            "title": "Pinned orchard",
            "text": "operator\na pinned tree\nI can replay it\nVerify pear snapshots.",
            "path": STORY_EVENTS,
            "story_id": 16,
            "state": "backlog",
            "relationships": {
                "parent": 7,
                "children": [],
                "blocked_by": [],
                "blocking": [],
            },
            "lessons": ["Check pineapple evidence", "Record exact revisions"],
        }
    }
    assert _documents(connection, "ideas") == {
        IDEA_KEY: {
            "key": IDEA_KEY,
            "kind": "idea",
            "title": "Orchard idea",
            "text": "# Alternate heading\nCitrus body",
            "path": IDEA,
            "story_id": None,
            "state": None,
            "relationships": None,
            "lessons": [],
        }
    }
    assert _documents(connection, "drafts") == {
        DRAFT_KEY: {
            "key": DRAFT_KEY,
            "kind": "draft",
            "title": "Draft orchard",
            "text": "# Draft orchard\nDraft body",
            "path": DRAFT,
            "story_id": None,
            "state": None,
            "relationships": None,
            "lessons": [],
        }
    }
    first, second, third, _ = story.splitlines()
    assert _events(connection) == [
        ("story/16", 1, loads(first)),
        ("story/16", 2, loads(second)),
        ("story/16", 3, loads(third)),
        ("story/17", 1, loads(opaque)),
    ]
    assert _matches(connection, "pineapple") == [("story/16",)]
    assert _matches(connection, "pear") == [("story/16",)]
    assert _matches(connection, "citrus") == [(IDEA_KEY,)]
    assert _matches(connection, "draft") == [(DRAFT_KEY,)]


def test_same_tree_reuses_index_without_repository_reads(connection, tree_view):
    initial = tree_view(OLD, {IDEA: "4" * 40}, {IDEA: b"# Grapefruit"})
    _replace_connection(connection, initial)
    before = list(connection.iterdump())
    repository = Mock(spec_set=Repository)

    _replace_connection(connection, build.IndexView(OLD, repository, DATABASE))

    assert repository.mock_calls == []
    assert list(connection.iterdump()) == before
    assert _matches(connection, "grapefruit") == [(IDEA_KEY,)]


@pytest.mark.parametrize("diff_kind", ["diff", "stale-diff", "diff-unavailable"])
def test_incremental_projection_removes_stale_owners(connection, tree_view, diff_kind):
    initial = tree_view(
        OLD,
        {DRAFT: "1" * 40, IDEA: "2" * 40, STORY_EVENTS: "3" * 40, ATTACHMENT: "4" * 40},
        {
            DRAFT: b"# Stable draft\nSpearmint",
            IDEA: b"# Old idea\nGrapefruit",
            STORY_EVENTS: _story_stream(),
        },
    )
    _replace_connection(connection, initial)
    stable_draft = _documents(connection, "drafts")
    new_blobs = {IDEA: b"# Revised idea\nMulberry"}
    changed_paths = [IDEA, GUIDE]
    if diff_kind == "diff":
        changed_paths.extend((STORY_EVENTS, ATTACHMENT))
    diff_result = ("\0".join(changed_paths) + "\0").encode()
    if diff_kind == "diff-unavailable":
        new_blobs = {DRAFT: b"# Stable draft\nSpearmint", **new_blobs}
        diff_result = GitCommandError("diff-tree", b"missing old tree")
    updated = tree_view(
        NEW,
        {DRAFT: "1" * 40, IDEA: "5" * 40, GUIDE: "6" * 40},
        new_blobs,
        diff=(OLD.tree, diff_result),
    )

    _replace_connection(connection, updated)

    assert _indexed_tree(connection) == [(1, NEW.tree)]
    assert _files(connection) == [
        (DRAFT, DRAFT_KEY, "1" * 40),
        (IDEA, IDEA_KEY, "5" * 40),
        (GUIDE, "file/docs/index.md", "6" * 40),
    ]
    assert _documents(connection, "stories") == {}
    assert _events(connection) == []
    assert _documents(connection, "drafts") == stable_draft
    assert _documents(connection, "ideas")[IDEA_KEY]["title"] == "Revised idea"
    assert _matches(connection, "mulberry") == [(IDEA_KEY,)]
    assert _matches(connection, "spearmint") == [(DRAFT_KEY,)]
    assert _matches(connection, "grapefruit OR pineapple") == []


@pytest.mark.parametrize(
    ("bad_blob", "error", "message"),
    [
        pytest.param(None, ValueError, "indexed source is missing", id="missing-blob"),
        pytest.param(
            b"broken json\n",
            EnvelopeError,
            "invalid event envelope",
            id="malformed-event",
        ),
    ],
)
def test_failed_projection_restores_previous_rows(
    connection, tree_view, bad_blob, error, message
):
    initial = tree_view(
        OLD,
        {IDEA: "2" * 40, STORY_EVENTS: "3" * 40},
        {IDEA: b"# Old idea\nGrapefruit", STORY_EVENTS: _story_stream()},
    )
    _replace_connection(connection, initial)
    before = list(connection.iterdump())
    updated = tree_view(
        NEW,
        {IDEA: "5" * 40, STORY_EVENTS: "6" * 40},
        {IDEA: b"# Partial update\nMulberry", STORY_EVENTS: bad_blob},
        diff=(OLD.tree, (IDEA + "\0" + STORY_EVENTS + "\0").encode()),
    )

    with pytest.raises(error, match=message):
        _replace_connection(connection, updated)

    assert not connection.in_transaction
    assert list(connection.iterdump()) == before
    assert _indexed_tree(connection) == [(1, OLD.tree)]
    assert _matches(connection, "mulberry") == []
    assert _matches(connection, "grapefruit") == [(IDEA_KEY,)]
    assert _matches(connection, "pineapple") == [("story/16",)]


@pytest.mark.parametrize(
    "fail", [False, True], ids=["successful-build", "failed-build"]
)
def test_file_build_enables_wal_and_closes_connection(monkeypatch, fail):
    repository = Mock(spec_set=Repository)
    view = build.IndexView(OLD, repository, DATABASE)
    effects = Mock()
    connection = effects.open_index.return_value
    failure = RuntimeError("projection failed")
    if fail:
        effects.build_connection.side_effect = failure
    monkeypatch.setattr(storage, "open_index", effects.open_index)
    monkeypatch.setattr(
        storage.SQLITE_INDEX, "_replace_connection", effects.build_connection
    )

    if fail:
        with pytest.raises(RuntimeError) as raised:
            storage.SQLITE_INDEX._build_file(DATABASE, OLD.tree, view.project)
        assert raised.value is failure
    else:
        storage.SQLITE_INDEX._build_file(DATABASE, OLD.tree, view.project)

    assert effects.mock_calls == [
        call.open_index(DATABASE),
        call.open_index().execute("PRAGMA journal_mode = WAL"),
        call.build_connection(connection, OLD.tree, view.project),
        call.open_index().close(),
    ]

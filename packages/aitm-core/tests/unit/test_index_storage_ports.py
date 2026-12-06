"""Exercise SQLite index visibility and failures without a filesystem or SQLite database."""

import sqlite3
from io import BytesIO
from pathlib import Path
from unittest.mock import Mock

import pytest

from aitm_core.index import storage
from aitm_core.index.schema import INDEX_VERSION, IndexRow, Query

DATABASE = Path("/cache/index.db")
STORY = IndexRow(
    key="story/33",
    kind="story",
    title="Story",
    text="Searchable story",
    path="story.json",
    story_id=33,
)
IDEA = IndexRow(
    key="idea/2", kind="idea", title="Idea", text="Searchable idea", path="idea.json"
)


@pytest.mark.parametrize(
    ("contents", "wal", "read_only", "corrupt"),
    [
        (None, False, False, False),
        (b"SQLite format 3\x00", False, True, False),
        (b"", False, False, False),
        (b"", True, True, True),
        (b"wrong", False, True, True),
    ],
)
def test_open_requires_a_valid_main_header_if_database_or_wal_exists(
    monkeypatch, contents, wal, read_only, corrupt
):
    opened = Mock(side_effect=FileNotFoundError if contents is None else None)
    if contents is not None:
        opened.return_value = BytesIO(contents)
    monkeypatch.setattr(Path, "open", opened)
    monkeypatch.setattr(Path, "exists", Mock(return_value=wal))
    monkeypatch.setattr(Path, "resolve", lambda self: self)
    connect = Mock()
    monkeypatch.setattr(storage, "sqlite3", Mock(connect=connect))

    if corrupt:
        with pytest.raises(
            storage.IndexStorageError, match="no valid SQLite header"
        ) as error:
            storage.open_index(DATABASE, read_only=read_only)
        assert error.value.kind == "corrupt"
        connect.assert_not_called()
    else:
        assert storage.open_index(DATABASE, read_only=read_only) is connect.return_value
        if read_only:
            connect.assert_called_once_with(
                DATABASE.as_uri() + "?mode=ro", uri=True, timeout=0.05
            )
        else:
            connect.assert_called_once_with(DATABASE, timeout=0.05)
    opened.assert_called_once_with("rb")


@pytest.mark.parametrize(
    ("filter_", "bindings", "tables"),
    [
        (Query(), [], ["stories", "ideas", "drafts"]),
        (
            Query(text='one two"quoted'),
            ['"one" "two""quoted"'],
            ["stories", "ideas", "drafts"],
        ),
        (Query(text="  ", story=33), ["story/33"], ["stories"]),
        (Query(text="one", story=33), ['"one"', "story/33"], ["stories"]),
    ],
)
def test_cached_query_binds_literal_search_and_story_scope(
    monkeypatch, filter_, bindings, tables
):
    connection = Mock()

    def execute(statement, *args):
        if statement == "PRAGMA user_version":
            return Mock(fetchone=lambda: (INDEX_VERSION,))
        if statement == "SELECT tree FROM metadata WHERE singleton = 1":
            return Mock(fetchone=lambda: ("current",))
        if statement.startswith("SELECT payload"):
            table = statement.split()[3]
            assert args == (bindings,)
            if filter_.story is not None:
                assert "key = ?" in statement
            if filter_.text and filter_.text.strip():
                assert "search MATCH ?" in statement
            return {
                "stories": [(STORY.model_dump_json(),)],
                "ideas": [(IDEA.model_dump_json(),)],
                "drafts": [],
            }[table]

    connection.execute.side_effect = execute
    connect = Mock(return_value=connection)
    monkeypatch.setattr(storage, "open_index", connect)
    monkeypatch.setattr(storage, "active_index", Mock(return_value=DATABASE))
    assert storage.SqliteIndex().read(DATABASE, "current", filter_) == (
        (STORY, IDEA) if "ideas" in tables else (STORY,)
    )
    connect.assert_called_once_with(DATABASE, read_only=True)
    assert connection.execute.call_args_list[0].args == ("PRAGMA query_only = ON",)
    assert connection.execute.call_args_list[1].args == ("BEGIN",)
    assert [
        call.args[0].split()[3] for call in connection.execute.call_args_list[4:]
    ] == tables
    connection.close.assert_called_once_with()


@pytest.mark.parametrize(
    "version, cached",
    [(0, ("current",)), (INDEX_VERSION, ("stale",)), (INDEX_VERSION, None)],
)
def test_cached_query_ignores_stale_metadata_or_schema(monkeypatch, version, cached):
    connection = Mock()
    connection.execute.side_effect = (
        None,
        None,
        Mock(fetchone=lambda: (version,)),
        Mock(fetchone=lambda: cached),
    )
    monkeypatch.setattr(storage, "open_index", Mock(return_value=connection))
    monkeypatch.setattr(storage, "active_index", Mock(return_value=DATABASE))

    assert storage.SqliteIndex().read(DATABASE, "current", Query()) is None

    assert connection.execute.call_count == 4
    connection.close.assert_called_once_with()


@pytest.mark.parametrize("operation", ["read", "replace", "exact"])
def test_database_errors_map_to_typed_index_failure_at_each_entry_point(
    monkeypatch, operation
):
    error = sqlite3.DatabaseError("test failure")
    database = Mock()
    database.connect.side_effect = error
    monkeypatch.setattr(storage.sqlite3, "connect", database.connect)
    monkeypatch.setattr(storage, "open_index", Mock(side_effect=error))
    monkeypatch.setattr(storage, "active_index", Mock(return_value=DATABASE))
    monkeypatch.setattr(Path, "mkdir", Mock())
    index = storage.SqliteIndex()
    action, args = {
        "read": (index.read, (DATABASE, "current", Query())),
        "replace": (index.replace, (DATABASE, "current", Mock())),
        "exact": (index.exact, ("current", Query(), Mock())),
    }[operation]
    with pytest.raises(storage.IndexStorageError, match="test failure") as result:
        action(*args)
    assert result.value.kind == "unavailable"
    assert result.value.__cause__ is error


def test_exact_query_uses_one_transient_connection_and_closes_it(monkeypatch):
    connection = Mock()
    connection.execute.return_value = [(STORY.model_dump_json(),)]
    connect = Mock(return_value=connection)
    monkeypatch.setattr(storage.sqlite3, "connect", connect)
    index = storage.SqliteIndex()
    build = Mock()
    monkeypatch.setattr(index, "_replace_connection", build)
    project = Mock()
    assert index.exact("current", Query(stories_only=True), project) == (STORY,)
    build.assert_called_once_with(connection, "current", project)
    connect.assert_called_once_with(":memory:")
    connection.close.assert_called_once_with()

"""Index generation eligibility and pointer publication using private fixtures."""

import sqlite3
from dataclasses import replace
from types import SimpleNamespace
from unittest.mock import ANY, Mock
from uuid import UUID

import pytest

from aitm_core.index import build
from aitm_core.index import storage as unit
from aitm_core.store.backend import Snapshot

_SNAPSHOT = Snapshot(store="fixture", revision="a" * 40, tree="b" * 40)
_PREVIOUS_GENERATION = "c" * 32
_NEXT_GENERATION = UUID("d873faf3-a73d-4f61-b215-2450f7ac86db")


def _sqlite_error(code, message):
    error = sqlite3.DatabaseError(message)
    error.sqlite_errorcode = code
    return error


@pytest.fixture
def generations(tmp_path, monkeypatch):
    parent = tmp_path / "index"
    database = parent / "planning.db"
    pointer = parent / "planning.db.active"
    previous = parent / f"planning.db.generation-{_PREVIOUS_GENERATION}"
    candidate = parent / f"planning.db.generation-{_NEXT_GENERATION.hex}"
    repo = SimpleNamespace(read_tree=Mock(return_value=_SNAPSHOT))
    monkeypatch.setattr(unit, "uuid4", lambda: _NEXT_GENERATION)

    def build_index():
        return build.index_snapshot(_SNAPSHOT, repository=repo, database=database)

    return SimpleNamespace(
        parent=parent,
        database=database,
        pointer=pointer,
        previous=previous,
        candidate=candidate,
        repo=repo,
        run=build_index,
    )


@pytest.mark.parametrize(
    ("contents", "resolves"),
    [
        (None, False),
        (b"\xff", False),
        (b"../planning.db.generation-" + b"c" * 32, False),
        (b"planning.db.generation-" + b"c" * 31, False),
        (b"planning.db.generation-" + b"c" * 33, False),
        (b"planning.db.generation-" + b"c" * 32 + b"/../escape", False),
        (b"c" * 32, False),
        (b"planning.db.generation-" + b"C" * 32, False),
        (b"planning.db.generation-" + b"c" * 32 + b"\n", True),
    ],
    ids=[
        "absent",
        "invalid-encoding",
        "path-traversal",
        "bad-length",
        "extra-hex-digit",
        "suffix-after-valid-name",
        "missing-generation-prefix",
        "uppercase",
        "exact",
    ],
)
def test_active_index_honors_only_exact_local_generation_basename(
    generations, contents, resolves
):
    case = generations
    case.parent.mkdir()
    if contents is not None:
        case.pointer.write_bytes(contents)

    expected = case.previous if resolves else case.database
    assert unit.active_index(case.database) == expected


def _existing_index(case):
    case.parent.mkdir()
    case.previous.write_bytes(b"previous generation")
    case.pointer.write_text(case.previous.name + "\n", encoding="ascii")


@pytest.mark.parametrize("failure", [False, True], ids=["replace", "failed-replace"])
def test_generation_publication_replaces_only_the_pointer_and_cleans_stage(
    generations, monkeypatch, failure
):
    case = generations
    _existing_index(case)
    case.candidate.write_bytes(b"candidate generation")
    observed = []
    real_replace = unit.replace
    refusal = OSError("injected atomic replacement failure")

    def publish(source, target):
        assert source.parent == case.parent and target == case.pointer
        assert source.read_text(encoding="ascii") == case.candidate.name + "\n"
        assert case.pointer.read_text(encoding="ascii") == case.previous.name + "\n"
        observed.append(source)
        if failure:
            raise refusal
        real_replace(source, target)

    monkeypatch.setattr(unit, "replace", publish)
    if failure:
        with pytest.raises(OSError) as error:
            unit._publish_generation(case.database, case.candidate)
        assert error.value is refusal
    else:
        unit._publish_generation(case.database, case.candidate)

    expected = case.previous if failure else case.candidate
    assert case.pointer.read_text(encoding="ascii") == expected.name + "\n"
    assert case.previous.read_bytes() == b"previous generation"
    assert case.candidate.read_bytes() == b"candidate generation"
    (source,) = observed
    assert not source.exists()
    assert set(case.parent.iterdir()) == {case.previous, case.candidate, case.pointer}


def test_index_refuses_snapshot_when_repository_lookup_differs(
    generations, monkeypatch
):
    case = generations
    case.repo.read_tree.return_value = replace(_SNAPSHOT, tree="d" * 40)
    build_file = Mock(side_effect=AssertionError("unqualified snapshot reached build"))
    monkeypatch.setattr(unit.SQLITE_INDEX, "_build_file", build_file)

    with pytest.raises(ValueError, match="does not name the pinned repository tree"):
        case.run()

    case.repo.read_tree.assert_called_once_with(_SNAPSHOT.revision)
    build_file.assert_not_called()
    assert not case.parent.exists()


def test_index_build_reuses_current_generation_on_success(generations, monkeypatch):
    case = generations
    _existing_index(case)
    build_file = Mock()
    monkeypatch.setattr(unit.SQLITE_INDEX, "_build_file", build_file)

    result = case.run()

    assert result == build.IndexView(_SNAPSHOT, case.repo, case.previous)
    build_file.assert_called_once_with(
        case.previous,
        _SNAPSHOT.tree,
        ANY,
    )
    assert unit.active_index(case.database) == case.previous
    assert case.pointer.read_bytes() == (case.previous.name + "\n").encode("ascii")
    assert case.previous.read_bytes() == b"previous generation"
    assert not case.candidate.exists()


@pytest.mark.parametrize(
    "failure", ["header", "corrupt", "extended-corrupt", "not-a-db"]
)
def test_index_recovery_builds_new_generation_before_swapping_pointer(
    generations, monkeypatch, failure
):
    case = generations
    _existing_index(case)
    issues = {
        "header": unit.IndexStorageError("corrupt", "bad header"),
        "corrupt": _sqlite_error(sqlite3.SQLITE_CORRUPT, "corrupt"),
        "extended-corrupt": _sqlite_error(
            sqlite3.SQLITE_CORRUPT | (1 << 8), "extended corrupt"
        ),
        "not-a-db": _sqlite_error(sqlite3.SQLITE_NOTADB, "not a database"),
    }
    attempted = []

    def build_file(database, tree, project):
        assert unit.active_index(case.database) == case.previous, (
            "generation switched before build succeeded"
        )
        assert tree == _SNAPSHOT.tree
        assert project.__self__ == build.IndexView(_SNAPSHOT, case.repo, case.database)
        attempted.append(database)
        if database == case.previous:
            issue = issues[failure]
            raise (
                unit._error(issue)
                if isinstance(issue, sqlite3.DatabaseError)
                else issue
            )
        assert database == case.candidate
        database.write_bytes(b"rebuilt projection")

    monkeypatch.setattr(unit.SQLITE_INDEX, "_build_file", build_file)

    result = case.run()

    assert attempted == [case.previous, case.candidate]
    assert result.database == case.candidate
    assert unit.active_index(case.database) == case.candidate
    assert case.candidate.read_bytes() == b"rebuilt projection"
    assert case.previous.read_bytes() == b"previous generation"


def test_busy_index_does_not_start_a_recovery_generation(generations, monkeypatch):
    case = generations
    _existing_index(case)
    busy = unit._error(
        _sqlite_error(sqlite3.SQLITE_BUSY, "another writer holds the index")
    )
    build_file = Mock(side_effect=busy)
    monkeypatch.setattr(unit.SQLITE_INDEX, "_build_file", build_file)

    with pytest.raises(unit.IndexStorageError) as error:
        case.run()

    assert error.value is busy
    assert error.value.kind == "busy"
    build_file.assert_called_once_with(
        case.previous,
        _SNAPSHOT.tree,
        ANY,
    )
    assert unit.active_index(case.database) == case.previous
    assert case.pointer.read_bytes() == (case.previous.name + "\n").encode("ascii")
    assert case.previous.read_bytes() == b"previous generation"
    assert not case.candidate.exists()


def test_failed_recovery_build_never_switches_readers(generations, monkeypatch):
    case = generations
    _existing_index(case)
    failure = OSError("cannot write candidate database")
    attempted = []

    def build_file(database, tree, project):
        attempted.append(database)
        if database == case.previous:
            raise unit.IndexStorageError("corrupt", "bad header")
        assert database == case.candidate
        database.write_bytes(b"partial projection")
        raise failure

    monkeypatch.setattr(unit.SQLITE_INDEX, "_build_file", build_file)
    with pytest.raises(OSError) as error:
        case.run()

    assert error.value is failure and attempted == [case.previous, case.candidate]
    assert unit.active_index(case.database) == case.previous
    assert case.pointer.read_bytes() == (case.previous.name + "\n").encode("ascii")
    assert case.previous.read_bytes() == b"previous generation"
    assert set(case.parent.iterdir()) - {case.candidate} == {
        case.previous,
        case.pointer,
    }

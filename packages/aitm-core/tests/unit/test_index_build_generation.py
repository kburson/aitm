"""Index generation eligibility and pointer publication using private fixtures."""

import sqlite3
from dataclasses import replace
from types import SimpleNamespace
from unittest.mock import Mock
from uuid import UUID

import pytest

from aitm_core.index import build as unit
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
        return unit.index_snapshot(_SNAPSHOT, repository=repo, database=database)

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
    build = Mock(side_effect=AssertionError("unqualified snapshot reached build"))
    monkeypatch.setattr(unit, "_build_file", build)

    with pytest.raises(ValueError, match="does not name the pinned repository tree"):
        case.run()

    case.repo.read_tree.assert_called_once_with(_SNAPSHOT.revision)
    build.assert_not_called()
    assert not case.parent.exists()


def test_index_build_reuses_current_generation_on_success(generations, monkeypatch):
    case = generations
    _existing_index(case)
    build = Mock()
    monkeypatch.setattr(unit, "_build_file", build)

    result = case.run()

    assert result == unit.IndexView(_SNAPSHOT, case.repo, case.previous)
    build.assert_called_once_with(result)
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
        "header": unit.DamagedIndex("bad header"),
        "corrupt": _sqlite_error(sqlite3.SQLITE_CORRUPT, "corrupt"),
        "extended-corrupt": _sqlite_error(
            sqlite3.SQLITE_CORRUPT | (1 << 8), "extended corrupt"
        ),
        "not-a-db": _sqlite_error(sqlite3.SQLITE_NOTADB, "not a database"),
    }
    attempted = []

    def build(view):
        assert unit.active_index(case.database) == case.previous, (
            "generation switched before build succeeded"
        )
        assert (view.snapshot, view.repository) == (_SNAPSHOT, case.repo)
        attempted.append(view.database)
        if view.database == case.previous:
            raise issues[failure]
        assert view.database == case.candidate
        view.database.write_bytes(b"rebuilt projection")

    monkeypatch.setattr(unit, "_build_file", build)

    result = case.run()

    assert attempted == [case.previous, case.candidate]
    assert result.database == case.candidate
    assert unit.active_index(case.database) == case.candidate
    assert case.candidate.read_bytes() == b"rebuilt projection"
    assert case.previous.read_bytes() == b"previous generation"


def test_busy_index_does_not_start_a_recovery_generation(generations, monkeypatch):
    case = generations
    _existing_index(case)
    busy = _sqlite_error(sqlite3.SQLITE_BUSY, "another writer holds the index")
    build = Mock(side_effect=busy)
    monkeypatch.setattr(unit, "_build_file", build)

    with pytest.raises(sqlite3.DatabaseError) as error:
        case.run()

    assert error.value is busy
    build.assert_called_once_with(unit.IndexView(_SNAPSHOT, case.repo, case.previous))
    assert unit.active_index(case.database) == case.previous
    assert case.pointer.read_bytes() == (case.previous.name + "\n").encode("ascii")
    assert case.previous.read_bytes() == b"previous generation"
    assert not case.candidate.exists()


def test_failed_recovery_build_never_switches_readers(generations, monkeypatch):
    case = generations
    _existing_index(case)
    failure = OSError("cannot write candidate database")
    attempted = []

    def build(view):
        attempted.append(view.database)
        if view.database == case.previous:
            raise unit.DamagedIndex("bad header")
        assert view.database == case.candidate
        view.database.write_bytes(b"partial projection")
        raise failure

    monkeypatch.setattr(unit, "_build_file", build)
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

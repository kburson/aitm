"""Exercise the real read selection with an isolated Git boundary."""

from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from aitm_core.cli import app, read
from aitm_core.store.objects import GitCommandError, Repository

REF = "refs/heads/planning"
OID = "a" * 40


@pytest.fixture
def select(monkeypatch, tmp_path):
    anchor = SimpleNamespace(planning_ref=REF)
    monkeypatch.setattr(read, "STATE_FILESYSTEM", Mock())
    monkeypatch.setattr(
        read, "StoreAnchor", Mock(model_validate_json=Mock(return_value=anchor))
    )
    monkeypatch.setattr(Repository, "_git", Mock(return_value=b"sha1\n/fake\n"))
    load = Mock(side_effect=GitCommandError("probe", b"stop at installation"))
    monkeypatch.setattr(read, "load_installation", load)

    def repository(action="show", refresh=False):
        opts = SimpleNamespace(
            repository=tmp_path, refresh=refresh, anchor=None, installation=None
        )
        with pytest.raises(GitCommandError, match="probe"):
            read._read("id", action, opts, None, Mock())
        return load.call_args.args[0]

    return repository


@pytest.mark.parametrize("action", ["show", "list", "explain"])
def test_read_only_successful_objects_are_reused(monkeypatch, select, action):
    tree = Mock(side_effect=[ValueError(), 1, 2, 3])
    monkeypatch.setattr(Repository, "read_tree", tree)
    repo = select(action)
    with pytest.raises(ValueError):
        repo.read_tree(OID)
    assert repo.read_tree(OID) == repo.read_tree(OID) == 1
    assert repo.read_tree("b" * 40) == 2
    assert select(action).read_tree(OID) == 3
    assert type(select(action, refresh=True)) is Repository
    assert type(select("search")) is Repository


def test_spelling_reuse_keeps_live_refs_and_retries_failures(monkeypatch, select):
    check = Mock(side_effect=[None, GitCommandError("ref", b"bad"), None])
    monkeypatch.setattr(Repository, "validate_ref_name", check)
    monkeypatch.setattr(
        Repository, "require_direct_ref", Mock(side_effect=["old", "new"])
    )
    repo = select()
    repo.validate_ref_name(REF)
    with pytest.raises(GitCommandError):
        repo.validate_ref_name("refs/heads/other")
    repo.validate_ref_name("refs/heads/other")
    assert check.call_count == 3
    assert [repo.require_direct_ref(REF) for _ in range(2)] == ["old", "new"]


def test_missing_and_mutated_results_do_not_poison_blob_reads(monkeypatch, select):
    blobs = Mock(side_effect=[{"a": None}, {"a": b"x"}, {"b": b"y"}, {"a": b"z"}])
    monkeypatch.setattr(Repository, "read_blobs", blobs)
    repo = select()
    assert repo.read_blobs(OID, ["a"]) == {"a": None}
    first = repo.read_blobs(OID, ["a"])
    first["a"] = b"changed"
    assert repo.read_blobs(OID, ("a",)) == {"a": b"x"}
    assert repo.read_blobs(OID, ["b"]) == {"b": b"y"}
    assert repo.read_blobs("b" * 40, ["a"]) == {"a": b"z"}


@pytest.mark.parametrize(
    ("method", "args"), [("is_commit", (OID,)), ("has_regular_blob", (OID, "a"))]
)
def test_only_positive_object_checks_are_reused(monkeypatch, select, method, args):
    check = Mock(side_effect=[False, True, False])
    monkeypatch.setattr(Repository, method, check)
    call = getattr(select(), method)
    assert [call(*args) for _ in range(3)] == [False, True, True]


def test_main_avoids_managed_catalog_on_fixed_read(monkeypatch):
    build = Mock()
    monkeypatch.setattr(app, "build_cli", build)
    monkeypatch.setattr("sys.argv", ["aitm", "--json", "show", "1"])
    assert app.main() == 0
    assert build.call_args.args
    assert build.call_args.args[0][("show",)] == "aitm_core.cli.read"
    monkeypatch.setattr("sys.argv", ["aitm", "--help"])
    app.main()
    build.assert_called_with()

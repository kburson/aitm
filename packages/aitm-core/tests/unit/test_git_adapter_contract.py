"""Cover Python's Git process contract with controlled subprocess replies."""

from subprocess import CompletedProcess
from types import SimpleNamespace

import pytest

from aitm_core.store import objects
from aitm_core.store.backend import Snapshot
from aitm_core.store.objects import GitCommandError, Repository
from aitm_core.store.publication import Publisher, ReplayConflict
from tests.support.c07 import PLANNING

BEFORE = "a" * 40
AFTER = "b" * 40


@pytest.fixture
def git_process(tmp_path, monkeypatch):
    calls = []
    replies = iter(((0, b"", b""), (0, b"/fixture/git\n", b""), (0, b"sha1\n", b"")))

    def run(argv, **kwargs):
        options = dict(kwargs)
        options["env"] = {
            key: value for key, value in kwargs["env"].items() if key.startswith("GIT_")
        }
        calls.append((tuple(argv), options))
        status, stdout, stderr = next(replies)
        return CompletedProcess(argv, status, stdout, stderr)

    monkeypatch.setattr(objects.subprocess, "run", run)
    repo = Repository(tmp_path, PLANNING)
    calls.clear()

    def respond(*values):
        nonlocal replies
        replies = iter(values)

    return repo, calls, respond


def test_git_launch_binds_repository_input_and_selected_index(git_process, monkeypatch):
    repo, calls, respond = git_process
    monkeypatch.setenv("GIT_DIR", "/caller/repo")
    monkeypatch.setenv("GIT_WORK_TREE", "/caller/worktree")
    monkeypatch.setenv("GIT_INDEX_FILE", "/caller/index")
    monkeypatch.setenv("GIT_TRACE2_EVENT", "/fixture/trace")
    index = repo.root / "index"
    respond((0, b"object\n", b""))

    assert (
        repo._git("hash-object", "--stdin", data=b"draft", index=index) == b"object\n"
    )
    ((argv, options),) = calls
    assert argv == ("git", "-C", str(repo.root), "hash-object", "--stdin")
    assert options["input"] == b"draft"
    assert options["capture_output"] is True and options["check"] is False
    env = options["env"]
    assert {"GIT_DIR", "GIT_WORK_TREE"}.isdisjoint(env)
    assert env["GIT_INDEX_FILE"] == str(index)
    assert env["GIT_NO_REPLACE_OBJECTS"] == "1"
    assert env["GIT_TRACE2_EVENT"] == "/fixture/trace"


def test_git_error_keeps_the_command_and_decoded_stderr(git_process):
    repo, _, respond = git_process
    respond((128, b"", b" bad object \xff\n"))

    with pytest.raises(GitCommandError, match="git cat-file failed: bad object �"):
        repo._git("cat-file", "-t", AFTER)


@pytest.mark.parametrize(
    ("exit_status", "observed", "expected"),
    [(0, None, True), (1, AFTER, False), (1, BEFORE, GitCommandError)],
)
def test_compare_and_swap_uses_exact_ref_and_distinguishes_failure(
    git_process, monkeypatch, exit_status, observed, expected
):
    repo, calls, respond = git_process
    respond((exit_status, b"", b"cannot update ref"))

    def tip(_repo):
        assert observed is not None
        return Snapshot(repo.identity, observed, "c" * 40)

    monkeypatch.setattr(Repository, "tip", tip)
    if expected is GitCommandError:
        with pytest.raises(GitCommandError, match="update-ref failed"):
            repo.compare_and_swap(AFTER, BEFORE)
    else:
        assert repo.compare_and_swap(AFTER, BEFORE) is expected
    assert [argv[3:] for argv, _ in calls] == [
        ("update-ref", "--no-deref", PLANNING, AFTER, BEFORE)
    ]


def publisher_for(repo):
    store = SimpleNamespace(store_uuid="fixture", planning_remote="origin")
    return Publisher(SimpleNamespace(repository=repo, store=store))


def test_publisher_uses_a_literal_remote_endpoint_and_exact_lease(git_process):
    repo, calls, respond = git_process
    publisher = publisher_for(repo)
    endpoint = "/fixture/remote with spaces\nand-newline"
    respond((0, b"", b""), (0, (endpoint + "\n").encode(), b""), (1, b"", b"stale"))

    publisher._push(AFTER, BEFORE)

    assert [argv[3:] for argv, _ in calls] == [
        ("merge-base", "--is-ancestor", BEFORE, AFTER),
        ("remote", "get-url", "--", "origin"),
        (
            "push",
            "--porcelain",
            f"--force-with-lease={PLANNING}:{BEFORE}",
            "--",
            endpoint,
            f"{AFTER}:{PLANNING}",
        ),
    ]


def test_publisher_refuses_non_ancestral_update_before_transport(git_process):
    repo, calls, respond = git_process
    publisher = publisher_for(repo)
    respond((1, b"", b""))

    with pytest.raises(ReplayConflict, match="must extend the observed shared tip"):
        publisher._push(AFTER, BEFORE)

    assert [argv[3:] for argv, _ in calls] == [
        ("merge-base", "--is-ancestor", BEFORE, AFTER)
    ]

"""Exercise exact reference observation and private fetch over local Git transport."""

import os
from json import loads
from pathlib import Path
from shutil import which

import pytest

from aitm_core.store.objects import GitRuntimeProfile, Repository
from aitm_core.store.remote import ExactRemoteRef, GitRemoteAdapter
from tests.integration.test_c08_git_adapter import commit, seed_git_directory
from tests.support.c07 import PLANNING


def _seed_local_remote(tmp_path, *, profile_environment):
    executable = which("git")
    assert executable is not None
    root = tmp_path / "checkout"
    common, branches = seed_git_directory(root)
    remote = tmp_path / "bare remote.git"
    remote_heads = remote / "refs/heads"
    remote_heads.mkdir(parents=True)
    (remote / "HEAD").write_text(f"ref: {PLANNING}\n")
    (remote / "config").write_text("[core]\nrepositoryformatversion = 0\nbare = true\n")
    before, _ = commit(common, b"retained local bytes\n")
    assert commit(remote, b"retained local bytes\n")[0] == before
    (branches / "trunk").write_text(f"{before}\n")
    scoped = branches / PLANNING.removeprefix("refs/heads/")
    scoped.write_text(f"{before}\n")
    wanted, _ = commit(remote, b"exact remote bytes\n", before)
    # Seed objects without Git setup launches to measure private ref isolation
    # independently of pack transfer.
    assert commit(common, b"exact remote bytes\n", before)[0] == wanted
    tip = remote / PLANNING
    tip.write_text(f"{wanted}\n")
    (remote_heads / "unrelated").write_text(f"{before}\n")
    (common / "config").write_text(
        "[core]\nrepositoryformatversion = 0\nbare = false\n"
        f'[remote "origin"]\nurl = "{remote}"\n'
        "fetch = +refs/heads/*:refs/remotes/origin/*\n"
    )
    (common / "FETCH_HEAD").write_bytes(b"caller fetch head")
    (common / "index").write_bytes(b"caller index")
    (root / "author.txt").write_bytes(b"caller worktree bytes")

    trace = tmp_path / "git-trace.jsonl"
    profile = GitRuntimeProfile(
        executable=Path(executable).absolute(),
        environment={
            "GIT_ALLOW_PROTOCOL": "file",
            "GIT_CONFIG_COUNT": "0",
            "GIT_CONFIG_GLOBAL": os.devnull,
            "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_TERMINAL_PROMPT": "0",
            "GIT_TRACE2_EVENT": str(trace),
            **profile_environment,
        },
    )
    adapter = GitRemoteAdapter(Repository(root, PLANNING, profile=profile))
    return adapter, common, remote, before, wanted, trace


@pytest.fixture
def local_remote(tmp_path, monkeypatch):
    monkeypatch.delenv("GIT_CONFIG_PARAMETERS", raising=False)
    return _seed_local_remote(tmp_path, profile_environment={})


@pytest.fixture(scope="module")
def g03_remote(tmp_path_factory):
    caller_parameters = os.environ.get("GIT_CONFIG_PARAMETERS")
    seeded = _seed_local_remote(
        tmp_path_factory.mktemp("g03-remote"),
        profile_environment={"GIT_CONFIG_PARAMETERS": ""},
    )
    if os.environ.get("GIT_CONFIG_PARAMETERS") != caller_parameters:
        pytest.fail("G03 fixture changed the caller's Git configuration", pytrace=False)
    yield seeded
    trace = seeded[-1]
    starts = [
        event["argv"]
        for line in trace.read_bytes().splitlines()
        if (event := loads(line))["event"] == "start"
    ]
    assert len(starts) < 10, starts


def _local_refs(common):
    return {
        path.relative_to(common): path.read_bytes() if path.is_file() else None
        for path in (common / "refs").rglob("*")
    }


def test_native_remote_observes_exact_ref_without_local_writes(g03_remote):
    adapter, common, remote, before, wanted, trace = g03_remote
    refs = _local_refs(common)

    assert adapter.observe_ref("origin", PLANNING) == ExactRemoteRef(
        str(remote), PLANNING, wanted
    )
    assert _local_refs(common) == refs
    assert (common / PLANNING).read_text().strip() == before
    assert not (common / "refs/remotes").exists()
    assert (common / "FETCH_HEAD").read_bytes() == b"caller fetch head"
    git_starts(trace, "ls-remote", "upload-pack")


def test_native_remote_fetch_keeps_candidate_private(g03_remote):
    adapter, common, remote, before, wanted, trace = g03_remote
    candidate = "refs/aitm/candidates/file-witness"

    assert adapter.fetch_candidate(
        ExactRemoteRef(str(remote), PLANNING, wanted), candidate
    )
    assert (common / candidate).read_text().strip() == wanted
    assert (common / PLANNING).read_text().strip() == before
    assert not (common / "refs/remotes").exists()
    assert (common / "HEAD").read_text() == "ref: refs/heads/trunk\n"
    assert (common / "FETCH_HEAD").read_bytes() == b"caller fetch head"
    assert (common / "index").read_bytes() == b"caller index"
    assert (common.parent / "author.txt").read_bytes() == b"caller worktree bytes"
    git_starts(trace, "fetch", "upload-pack")


def test_native_remote_publishes_with_exact_lease(local_remote):
    adapter, common, remote, before, wanted, trace = local_remote
    winner, _ = commit(common, b"published with lease\n", wanted)

    # Receive-side housekeeping is outside the transfer and lease contract.
    with (remote / "config").open("a") as config:
        config.write("[receive]\nautogc = false\n")
    assert adapter.push_literal(str(remote), winner, wanted) == "acknowledged"
    assert (remote / PLANNING).read_text().strip() == winner
    assert (remote / "refs/heads/unrelated").read_text().strip() == before
    assert (common / PLANNING).read_text().strip() == before
    starts = git_starts(trace, "push", "receive-pack")
    assert len(starts) < 10, starts


def test_native_remote_rejects_stale_lease_and_reads_exact_winner(local_remote):
    adapter, common, remote, before, winner, trace = local_remote
    stale, _ = commit(common, b"stale alternative\n", before)

    assert adapter.push_with_lease("origin", stale, before) == "rejected"
    assert adapter.readback(str(remote), PLANNING) == ExactRemoteRef(
        str(remote), PLANNING, winner
    )
    assert (common / PLANNING).read_text().strip() == before
    starts = git_starts(trace, "push", "receive-pack")
    assert len(starts) < 10, starts
    git_starts(trace, "ls-remote", "upload-pack")


def git_starts(trace, command, transport):
    events = [loads(line) for line in trace.read_bytes().splitlines()]
    starts = [event["argv"] for event in events if event["event"] == "start"]
    assert any(command in args[3:] for args in starts)
    assert any(transport in args[0] for args in starts)
    return starts

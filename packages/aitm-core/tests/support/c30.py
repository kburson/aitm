"""Seed C30 expansion authority and guard workflow process boundaries."""

import os
import sys
from dataclasses import replace
from subprocess import CompletedProcess

import pytest

from aitm_core.cli import expand
from aitm_core.models.attempts import SourceSnapshot
from aitm_core.models.binding import Binding, StoryRef
from aitm_core.store.workspace import Workspace
from tests.support.c07 import PLANNING, installation
from tests.support.planning_repository import REMOTE


@pytest.fixture(autouse=True)
def guard_processes():
    active = True

    def guard(event, _args):
        if active and event in {
            "subprocess.Popen",
            "os.exec",
            "os.posix_spawn",
            "os.spawn",
            "os.system",
            "os.fork",
            "os.forkpty",
        }:
            raise AssertionError(f"Unexpected process launch during C30: {event}")

    sys.addaudithook(guard)
    yield
    active = False


def shared_worker(repo, boundary):
    boundary.register(repo)
    anchor = installation(repo, repo.genesis.revision)
    return replace(
        anchor, store=anchor.store.model_copy(update={"planning_remote": REMOTE})
    )


def seed(repo, path, raw):
    previous = repo.tip()
    seeded = repo.create_commit(previous, {path: raw}, "Fixture expansion origin")
    assert repo.compare_and_swap(seeded.revision, previous.revision)
    if repo.ref == PLANNING:
        repo.shared = seeded


def prepare_expand_cli(repo, anchor, monkeypatch):
    def select_repo(path, ref):
        assert path == repo.root and ref == "refs/heads/aitm-expansion-probe"
        return repo

    def active_installation(selected):
        assert selected is repo
        return anchor, repo.code.revision

    original_run = repo._run

    def observe_worktree(*args, data=None):
        if args in (
            ("rev-parse", "--show-toplevel"),
            ("rev-parse", "--absolute-git-dir"),
        ):
            assert data is None
            return CompletedProcess(args, 0, os.fsencode(repo.root) + b"\n", b"")
        return original_run(*args, data=data)

    monkeypatch.setattr(expand, "Repository", select_repo)
    monkeypatch.setattr(expand, "_active_installation", active_installation)
    monkeypatch.setattr(repo, "_run", observe_worktree)

    workspace = Workspace(anchor)
    snapshot = repo.tip()
    binding = Binding(
        identity="fixture-binding",
        generation=1,
        anchor=anchor.store,
        scope=StoryRef(story=16),
        purpose="planning",
        session="writer",
        worktree=str(repo.root),
        git_directory=str(repo.root),
        planning=SourceSnapshot(commit=snapshot.revision, tree=snapshot.tree),
        paths=(),
    )
    with workspace.lock():
        workspace.persist(binding)
        assert (
            workspace.require(binding.scope, "fixture-binding", 1, "writer") == binding
        )

"""Shared Git fixtures for legacy integration callers."""

import subprocess
from dataclasses import dataclass, replace
from pathlib import Path

import pytest

from aitm_core.store.fetch import RefreshPolicy
from aitm_core.store.objects import Repository
from tests.support.c07 import (
    DEFAULT,
    PLANNING,
    WORKFLOW,
    WORKFLOW_BYTES,
    installation,
    settings_at,
)

CODE_REMOTE = "code-source"
PLANNING_REMOTE = "planning-source"


def git(root, *args, data=None):
    result = subprocess.run(
        ("git", "-C", str(root), *args), input=data, capture_output=True, check=True
    )
    return result.stdout.decode().strip()


def identify(root):
    git(root, "config", "user.name", "C08 fixture")
    git(root, "config", "user.email", "fixture@example.invalid")


def empty_planning_root(root, message="aitm-planning-root: v1"):
    tree = git(root, "mktree", data=b"")
    return git(root, "commit-tree", tree, "-m", message)


def commit_file(root, path, content):
    target = root / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(content)
    git(root, "add", path)
    git(root, "commit", "-qm", f"Update {path}")
    return git(root, "rev-parse", "HEAD")


def configured_settings(genesis):
    return (
        settings_at(genesis)
        .replace("[store]", f'[store]\nremote = "{PLANNING_REMOTE}"')
        .replace('trunk = "trunk"', f'trunk = "{CODE_REMOTE}/trunk"')
    )


@dataclass
class Topology:
    local: Path
    code: Path
    planning: Path
    policy: RefreshPolicy
    genesis: str
    old_code: str

    @property
    def common(self):
        return Path(
            git(self.local, "rev-parse", "--path-format=absolute", "--git-common-dir")
        )

    def writer(self):
        return git(self.local, "rev-parse", PLANNING)

    def advance_planning(self, path=".aitm/README.md", content=b"planning-data"):
        revision = commit_file(self.planning, path, content)
        git(self.planning, "push", "-q", "origin", f"HEAD:{PLANNING}")
        return revision


@pytest.fixture
def topology(tmp_path):
    local = tmp_path / "local"
    local.mkdir()
    git(local, "init", "-q", "-b", "trunk")
    identify(local)
    genesis = empty_planning_root(local)
    git(local, "update-ref", PLANNING, genesis)
    (local / ".aitm.toml").write_text(configured_settings(genesis))
    workflow = local / WORKFLOW
    workflow.parent.mkdir(parents=True)
    workflow.write_bytes(WORKFLOW_BYTES)
    git(local, "add", ".aitm.toml", WORKFLOW)
    git(local, "commit", "-qm", "Configure trusted code policy")
    old_code = git(local, "rev-parse", DEFAULT)

    clones = {}
    for remote, ref in ((CODE_REMOTE, DEFAULT), (PLANNING_REMOTE, PLANNING)):
        bare = tmp_path / f"{remote}.git"
        bare.mkdir()
        git(bare, "init", "-q", "--bare")
        git(local, "remote", "add", remote, str(bare))
        git(local, "push", "-q", remote, f"{ref}:{ref}")
        clone = tmp_path / remote
        git(
            tmp_path,
            "clone",
            "-q",
            "-b",
            ref.removeprefix("refs/heads/"),
            str(bare),
            str(clone),
        )
        identify(clone)
        clones[remote] = clone

    anchor = installation(Repository(local, PLANNING), genesis)
    landed = replace(
        anchor,
        store=anchor.store.model_copy(update={"planning_remote": PLANNING_REMOTE}),
        code_remote=CODE_REMOTE,
        code_remote_ref=DEFAULT,
    )
    return Topology(
        local,
        clones[CODE_REMOTE],
        clones[PLANNING_REMOTE],
        RefreshPolicy(landed),
        genesis,
        old_code,
    )

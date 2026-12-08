"""Seed repositories for the installed closeout and cold replay routes."""

import os
import sys
from copy import copy
from json import loads
from pathlib import Path
from subprocess import CompletedProcess
from types import SimpleNamespace

import pytest
from typer.testing import CliRunner

from aitm_core.cli import (
    actions,
    bind,
    deliver,
    evidence,
    lifecycle,
    planning,
    read,
    sync,
)
from aitm_core.cli.app import build_cli
from aitm_core.delivery import trees
from aitm_core.setup import init
from aitm_core.store.objects import GitRuntimeProfile, Repository
from tests.support.c07 import DEFAULT, PLANNING
from tests.support.c34 import CapturedRepository

SCRATCH = "refs/heads/aitm-delivery-tree"
VERIFICATION = "refs/heads/verification"


class ReplayRepository(CapturedRepository):
    profile = GitRuntimeProfile()
    delivery_object_directory = Repository.delivery_object_directory
    initialize_bare_object_store = Repository.initialize_bare_object_store

    def __init__(self, root):
        super().__init__(root)
        self.reflog = []
        self.scratch_roots = set()
        self.merge_checks = []

    def restart(self, directory):
        worker = copy(self)
        worker.directory = directory
        worker.common = directory / ".git"
        worker.common.mkdir(parents=True)
        worker.refs = {DEFAULT: self.refs[DEFAULT], PLANNING: self.genesis.revision}
        worker.checkouts = {directory: DEFAULT}
        worker.available = {self.genesis.revision, *self._lineage(self.refs[DEFAULT])}
        worker.objects = {}
        worker.pushes = []
        return worker

    def _run(self, *args, data=None):
        def ok(content):
            return CompletedProcess(args, 0, content, b"")

        match args:
            case ("ls-tree", "-r", "--full-tree", "--name-only", "-z", tree):
                names = sorted(self.trees[tree])
                return ok(b"".join(name.encode() + b"\0" for name in names))
            case (
                "log",
                "--first-parent",
                "-z",
                "--format=%H%x00%T%x00%P%x00%B",
                bounds,
                "--",
            ):
                previous, source = bounds.split("..")
                assert self.parents[source] == previous
                return ok(
                    b"\0".join(
                        value.encode()
                        for value in (
                            source,
                            self.read_tree(source).tree,
                            previous,
                            self.subjects[source],
                            "",
                        )
                    )
                )
            case ("reflog", "show", "-n", "2", "--format=%H%x00%gs", ref):
                assert ref == DEFAULT
                return ok(
                    "".join(
                        f"{rev}\0{action}\n" for rev, action in self.reflog
                    ).encode()
                )
            case ("merge-base", "--all", previous, source):
                assert previous in self.available and source in self.available
                result = super()._run("merge-base", previous, source)
                return CompletedProcess(
                    args, result.returncode, result.stdout, result.stderr
                )
            case ("rev-parse", "--path-format=absolute", "--git-path", "objects"):
                return ok(os.fsencode(self.common / "objects") + b"\n")
            case ("init", "--quiet", "--bare", "--object-format=sha1", temp):
                root = Path(temp)
                assert root != self.root and root.name.startswith("aitm-delivery-tree-")
                assert not list(root.iterdir())
                (root / "objects/info").mkdir(parents=True)
                self.scratch_roots.add(root)
                return ok(b"")
            case ("merge-tree", "--write-tree", previous, source):
                assert self.ref == SCRATCH and self.root in self.scratch_roots
                assert (self.root / "objects/info/alternates").read_bytes() == (
                    os.fsencode(self.common / "objects") + b"\n"
                )
                base = self._run("merge-base", "--all", previous, source)
                assert base.returncode == 0
                baseline = self.trees[self.read_tree(base.stdout.decode().strip()).tree]
                prior_files = self.trees[self.read_tree(previous).tree]
                reviewed_files = self.trees[self.read_tree(source).tree]
                assert (
                    baseline.keys() <= prior_files.keys()
                    and baseline.keys() <= reviewed_files.keys()
                )
                changes = {
                    name: raw
                    for name, raw in reviewed_files.items()
                    if raw != baseline.get(name)
                }
                assert all(
                    prior_files.get(name) == baseline.get(name) for name in changes
                )
                tree = self._tree({**prior_files, **changes})
                self.merge_checks.append((previous, source, tree))
                return ok(tree.encode() + b"\n")
            case _:
                return super()._run(*args, data=data)


@pytest.fixture
def replay_commands(monkeypatch):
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
            raise AssertionError(f"Unexpected replay process event: {event}")

    sys.addaudithook(guard)
    repositories = {}
    views = {}

    def register(repo):
        repositories[repo.root] = repo

    def repository(path, ref):
        path = path.resolve()
        repo = repositories[path]
        key = (path, ref)
        if key not in views:
            views[key] = repo if repo.ref == ref else repo.at_ref(ref)
        return views[key]

    def scratch(path, ref, *, profile):
        assert ref == SCRATCH
        (caller,) = (
            repo for repo in repositories.values() if path in repo.scratch_roots
        )
        assert profile is caller.profile
        view = caller.at_ref(ref)
        view.directory = path
        return view

    for module in (
        actions,
        bind,
        deliver,
        evidence,
        init,
        lifecycle,
        planning,
        read,
        sync,
    ):
        monkeypatch.setattr(module, "Repository", repository)
    monkeypatch.setattr(trees, "Repository", scratch)

    def select(root):
        monkeypatch.chdir(root)

    def cli(root, *arguments):
        select(root)
        result = CliRunner().invoke(build_cli(), ["--json", *arguments])
        if not result.stdout:
            raise AssertionError(result.output) from result.exception
        return loads(result.stdout)

    def restart(repo):
        reloaded = repo.at_ref(repo.ref)
        register(reloaded)
        views.clear()
        return reloaded

    try:
        yield SimpleNamespace(
            cli=cli,
            register=register,
            select=select,
            restart=restart,
        )
    finally:
        active = False

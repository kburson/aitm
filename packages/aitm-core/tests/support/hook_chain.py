"""Supply per-checkout Git facts to the generated hook's Python interpreter."""

import json
import os
import sys
from pathlib import Path
from subprocess import CompletedProcess

from aitm_core.store import objects
from aitm_core.store.backend import Snapshot
from tests.support.c11 import BootstrapRepository

PROCESS_EVENTS = {
    "subprocess.Popen",
    "os.exec",
    "os.posix_spawn",
    "os.spawn",
    "os.system",
    "os.fork",
    "os.forkpty",
}


class HookRepository(BootstrapRepository):
    def __init__(self, root, hooks):
        super().__init__(root)
        self.hooks = hooks

    def _run(self, *args, data=None):
        if args == ("rev-parse", "--path-format=absolute", "--git-path", "hooks"):
            assert data is None
            return CompletedProcess(args, 0, os.fsencode(self.hooks) + b"\n", b"")
        return super()._run(*args, data=data)

    def switch(self, ref):
        assert ref in self.refs
        self.head = ref
        self.checkouts[self.root] = ref

    def land(self, message, *paths):
        files = {path: (self.root / path).read_bytes() for path in paths}
        commit = self.create_commit(self.tip_at(self.head), files, message)
        self.refs[self.head] = commit.revision

    def child_facts(self):
        return {
            "root": str(self.root),
            "common": str(self.common),
            "hooks": str(self.hooks),
            "head": self.head,
            "refs": self.refs,
            "available": sorted(self.available),
            "commits": {rid: row.tree for rid, row in self.commits.items()},
            "parents": self.parents,
            "subjects": self.subjects,
            "trees": {
                tree: {file: raw.hex() for file, raw in files.items()}
                for tree, files in self.trees.items()
            },
        }


def install_child():
    payload = json.loads(Path(os.environ["AITM_TEST_HOOK_FACTS"]).read_bytes())
    root = Path(payload["root"])
    assert Path.cwd() == root
    hooks = Path(payload["hooks"])
    backup = str(hooks / ".pre-push.aitm-original")
    foreign = (backup, "origin", "fixture")

    def guard(event, args):
        if event in PROCESS_EVENTS:
            if event in {"subprocess.Popen", "os.posix_spawn"} and (
                args[0] == backup and tuple(args[1]) == foreign
            ):
                return
            raise AssertionError(f"Unexpected process in generated hook: {event}")

    sys.addaudithook(guard)

    class RepositoryView(HookRepository):
        def __init__(self, path, ref):
            assert path.resolve() == root
            assert ref in {"refs/heads/aitm-hook-probe", "refs/heads/project/records"}
            self.directory = root
            self.ref = ref
            self.common = Path(payload["common"])
            self.hooks = hooks
            self.head = payload["head"]
            self.checkouts = {root: self.head}
            self.refs = payload["refs"]
            self.available = set(payload["available"])
            self.commits = {
                revision: Snapshot(self.identity, revision, tree)
                for revision, tree in payload["commits"].items()
            }
            self.parents = payload["parents"]
            self.subjects = payload["subjects"]
            self.trees = {
                tree: {file: bytes.fromhex(raw) for file, raw in files.items()}
                for tree, files in payload["trees"].items()
            }

    objects.Repository = RepositoryView
    bootstrap = sys.modules.get("aitm_core.setup.init")
    if bootstrap is not None:
        bootstrap.Repository = RepositoryView

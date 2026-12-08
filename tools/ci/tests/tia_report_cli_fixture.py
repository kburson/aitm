"""Historical report checkouts and exact fresh Python CLI dispatch for tests."""

import os
import runpy
import subprocess
import sys
from contextlib import ExitStack
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from tia_git_fixture import TiaRepository
from tia_local_fixture import read_seeded_state, write_seeded_state

_SOURCE = Path(__file__).resolve().parents[3]
_MAX_MANIFEST = 16 * 1024 * 1024
_PROCESS_EVENTS = {
    "subprocess.Popen",
    "os.exec",
    "os.posix_spawn",
    "os.spawn",
    "os.system",
    "os.fork",
    "os.forkpty",
}


def seed_history(fixture, anchors, selected):
    from dulwich.object_store import iter_tree_contents
    from dulwich.objects import Blob, Commit
    from dulwich.repo import Repo

    with Repo(str(_SOURCE)) as repository:
        store = repository.object_store
        for anchor in anchors:
            raw_type, body = store.get_raw(anchor.encode())
            assert raw_type == Commit.type_num
            assert fixture.seed_object("commit", body) == anchor
            commit = Commit.from_raw_string(raw_type, body)
            entries = {}
            for entry in iter_tree_contents(store, commit.tree):
                raw_type, payload = store.get_raw(entry.sha)
                assert raw_type == Blob.type_num and entry.mode == 0o100644
                blob = fixture.seed_object("blob", payload)
                assert blob.encode() == entry.sha
                entries[entry.path] = ("100644", blob)
            tree = fixture.seed_tree(entries)
            assert tree.encode() == commit.tree
            fixture.commits[anchor] = (
                tree,
                tuple(parent.decode() for parent in commit.parents),
            )
    fixture.detach(selected)


class ReportCli:
    def __init__(self, root, manifest, monkeypatch, request):
        from tools.ci.tia import snapshot

        self.manifest = manifest
        self.active = True
        self.allowed = None
        request.addfinalizer(self.finish)
        sys.addaudithook(self.audit)
        root.mkdir()
        self.fixture = TiaRepository(root, monkeypatch, git_module=snapshot)

    def finish(self):
        self.active = False

    def audit(self, event, args):
        if not self.active or event not in _PROCESS_EVENTS:
            return
        if (
            event == "subprocess.Popen"
            and self.allowed is not None
            and args[0] == sys.executable
            and args[1] == self.allowed
            and args[2] == str(_SOURCE)
        ):
            return
        raise AssertionError(f"Unexpected process for TIA report CLI: {event}")

    def run(self, *argv, tracing=False, historical_selector=""):
        write_seeded_state(self.fixture, self.manifest, maximum=_MAX_MANIFEST)
        flags = ["-X", "importtime"] if tracing else []
        assert self.allowed is None
        self.allowed = [
            sys.executable,
            "-B",
            "-E",
            "-s",
            *flags,
            str(Path(__file__).resolve()),
            str(self.manifest),
            historical_selector,
            *argv,
        ]
        try:
            return subprocess.run(
                self.allowed,
                executable=sys.executable,
                cwd=str(_SOURCE),
                env=os.environ | {"PYTHONPATH": "/unqualified-pythonpath"},
                capture_output=True,
                text=True,
                check=False,
            )
        finally:
            self.allowed = None


if __name__ == "__main__":

    def reject(event, _args):
        if event in _PROCESS_EVENTS:
            raise AssertionError(f"Unexpected process in TIA report CLI child: {event}")

    sys.addaudithook(reject)
    sys.path.insert(0, str(_SOURCE))
    from tools.ci.tia import snapshot

    manifest = Path(sys.argv.pop(1)).resolve()
    historical_selector = sys.argv.pop(1)
    fixture = read_seeded_state(manifest, maximum=_MAX_MANIFEST)
    assert sys.argv[1] == "--repo" and Path(sys.argv[2]).resolve() == fixture.root
    with ExitStack() as patches:
        scopes = SimpleNamespace(
            setattr=lambda target, name, value: patches.enter_context(
                patch.object(target, name, value)
            ),
            setenv=lambda key, value: patches.enter_context(
                patch.dict(os.environ, {key: value})
            ),
        )
        fixture.install(scopes, git_module=snapshot)
        if historical_selector:
            # Both historical anchors require the reviewed selector bytes.
            # Leave the report's production digest and module checks in force.
            path = fixture.root / "tools/ci/path_map.py"
            assert sha256(path.read_bytes()).hexdigest() == historical_selector
            spec = spec_from_file_location("tools.ci.path_map", path)
            assert spec is not None and spec.loader is not None
            selector = module_from_spec(spec)
            patches.enter_context(patch.dict(sys.modules, {spec.name: selector}))
            spec.loader.exec_module(selector)
        runpy.run_module(
            "tools.ci.tia.working_tree_report", run_name="__main__", alter_sys=True
        )

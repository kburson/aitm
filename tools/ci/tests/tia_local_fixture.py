"""Keep the TIA local runner live while seeding its Git responses."""

import json
import os
import shutil
import subprocess
import sys
from contextlib import ExitStack
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from tia_git_fixture import TiaRepository

_MAX_MANIFEST_BYTES = 8 * 1024 * 1024
_PROCESS_EVENTS = {"subprocess.Popen", "os.exec", "os.posix_spawn", "os.spawn"}


def reject_git(event, args):
    if event in _PROCESS_EVENTS:
        executable = Path(os.fsdecode(args[0])).name
        if executable == "git" or executable.startswith("git-"):
            raise AssertionError(f"Unexpected Git launch during TIA local: {event}")
    if event == "os.system":
        raise AssertionError("Unexpected shell launch during TIA local")


def _patch_requests(git, local, monkeypatch):
    real_capture = local._capture

    def which(name):
        if name == "git":
            return str(git.executable)
        assert name == "uv"
        return shutil.which(name)

    def capture(args, *, cwd, env=None):
        if args[0] != str(git.executable):
            return real_capture(args, cwd=cwd, env=env)
        assert cwd == git.root and args[1:3] == ["-C", cwd]
        assert env["GIT_CONFIG_GLOBAL"] == os.devnull
        assert env["GIT_CONFIG_NOSYSTEM"] == env["GIT_ATTR_NOSYSTEM"] == "1"
        assert env["GIT_TERMINAL_PROMPT"] == "0"
        assert set(env).isdisjoint({"GIT_DIR", "GIT_WORK_TREE", "GIT_EXTERNAL_DIFF"})
        match tuple(args[3:]):
            case ("rev-parse", "--show-toplevel"):
                result = os.fsencode(git.root) + b"\n"
            case ("rev-parse", "--verify", "--end-of-options", ref):
                assert ref.endswith("^{commit}")
                oid = ref.removesuffix("^{commit}")
                result = oid.encode() + b"\n" if oid in git.commits else None
            case ("config", "--get", "remote.origin.url"):
                result = None
            case other:
                raise AssertionError(f"Unexpected TIA local Git arguments: {other!r}")
        if result is None:
            return subprocess.CompletedProcess(args, 1, b"", b"fixture unavailable")
        return subprocess.CompletedProcess(args, 0, result, b"")

    monkeypatch.setattr(local, "shutil", SimpleNamespace(which=which))
    monkeypatch.setattr(local, "_capture", capture)


def _paths(rows):
    return {path.hex(): entry for path, entry in rows.items()}


def _entries(rows):
    return {bytes.fromhex(path): tuple(entry) for path, entry in rows.items()}


def write_seeded_state(repo, manifest, *, maximum=_MAX_MANIFEST_BYTES):
    assert not (repo.intent or repo.unmerged or repo.renames or repo.assume_unchanged)
    contents = json.dumps(
        {
            "root": str(repo.root),
            "head": repo.head,
            "head_ref": repo.head_ref.hex(),
            "index": _paths(repo.index),
            "objects": {
                oid: (kind, data.hex()) for oid, (kind, data) in repo.objects.items()
            },
            "trees": {oid: _paths(tree) for oid, tree in repo.trees.items()},
            "commits": repo.commits,
        },
        sort_keys=True,
    ).encode()
    assert len(contents) <= maximum
    manifest.write_bytes(contents)


def read_seeded_state(manifest, *, maximum=_MAX_MANIFEST_BYTES):
    assert manifest.stat().st_size <= maximum
    contents = json.loads(manifest.read_bytes())
    repo = TiaRepository.__new__(TiaRepository)
    repo.root = Path(contents["root"]).resolve(strict=True)
    assert not manifest.is_relative_to(repo.root)
    repo.head = contents["head"]
    repo.head_ref = bytes.fromhex(contents["head_ref"])
    repo.index = _entries(contents["index"])
    repo.objects = {
        oid: (kind, bytes.fromhex(data))
        for oid, (kind, data) in contents["objects"].items()
    }
    repo.trees = {oid: _entries(tree) for oid, tree in contents["trees"].items()}
    repo.commits = {
        oid: (tree, tuple(parents))
        for oid, (tree, parents) in contents["commits"].items()
    }
    repo.intent = set()
    repo.assume_unchanged = set()
    repo.unmerged = {}
    repo.renames = {}
    assert (repo.root / ".git/index").read_bytes() == repo._index_rows()
    return repo


def _restore_state(manifest, monkeypatch):
    from tools.ci.tia import local, snapshot

    repo = read_seeded_state(manifest)
    assert repo.root == Path.cwd()
    repo.install(monkeypatch, git_module=snapshot, keep_tool_path=True)
    _patch_requests(repo, local, monkeypatch)
    return local


class LocalWorkflow:
    def __init__(self, root, manifest, local, monkeypatch, request):
        self.active = True
        self.manifest = manifest
        request.addfinalizer(self.finish)
        sys.addaudithook(self.audit)
        self.git = TiaRepository(root, monkeypatch, keep_tool_path=True)
        self.root = self.git.root
        _patch_requests(self.git, local, monkeypatch)

    def audit(self, event, args):
        if self.active:
            reject_git(event, args)

    def finish(self):
        self.active = False

    def cli(self, *args, bypass_capabilities, env):
        assert not self.manifest.is_relative_to(self.root)
        write_seeded_state(self.git, self.manifest)
        mode = "bypass" if bypass_capabilities else "normal"
        return subprocess.run(
            [sys.executable, __file__, str(self.manifest), mode, *args],
            cwd=self.root,
            env=env,
            text=True,
            capture_output=True,
            check=False,
        )


if __name__ == "__main__":
    sys.addaudithook(reject_git)
    state_file, mode, *args = sys.argv[1:]
    assert mode in {"bypass", "normal"}
    with ExitStack() as patches:
        scopes = SimpleNamespace(
            setattr=lambda target, name, value: patches.enter_context(
                patch.object(target, name, value)
            ),
            setenv=lambda key, value: patches.enter_context(
                patch.dict(os.environ, {key: value})
            ),
        )
        target = _restore_state(Path(state_file), scopes)
        if mode == "bypass":
            scopes.setattr(target, "_capabilities", lambda _: None)
        raise SystemExit(target.main(args))

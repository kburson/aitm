"""Native-format planning facts for dashboard tests and their CLI children."""

import hashlib
import json
import os
import runpy
import stat
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

_PROCESS_EVENTS = {
    "subprocess.Popen",
    "os.exec",
    "os.posix_spawn",
    "os.spawn",
    "os.system",
    "os.fork",
    "os.forkpty",
}
_MAX_MANIFEST_BYTES = 8 * 1024 * 1024
_MODULES = {
    "tools.story_dashboard.evidence",
    "tools.story_dashboard.snapshot",
    "tools.story_dashboard.render",
}


class DashboardGit:
    def __init__(self, stamp):
        self.stamp = stamp
        self.objects = {}
        self.trees = {}
        self.commits = {}
        self.checkouts = {}

    def checkout(self, root):
        root.mkdir(parents=True, exist_ok=True)
        (root / ".git/objects").mkdir(parents=True)
        self.checkouts[str(root.resolve())] = {
            "head": None,
            "available": [],
            "config": {},
            "refs": {},
            "replace": {},
        }
        return root.resolve()

    def _state(self, repo):
        return self.checkouts[str(repo.resolve())]

    def _object(self, state, kind, data):
        oid = hashlib.sha1(f"{kind} {len(data)}\0".encode() + data).hexdigest()
        self.objects[oid] = (kind, data)
        if oid not in state["available"]:
            state["available"].append(oid)
        return oid

    def _tree(self, state, entries):
        dirs = {}
        rows = []
        for path, (mode, oid) in entries.items():
            name, separator, child = path.partition("/")
            if separator:
                dirs.setdefault(name, {})[child] = (mode, oid)
            else:
                rows.append((name, mode, oid))
        rows.extend(
            (name, "40000", self._tree(state, children))
            for name, children in dirs.items()
        )
        rows.sort(key=lambda row: row[0] + ("/" if row[1] == "40000" else ""))
        result = self._object(
            state,
            "tree",
            b"".join(
                f"{mode} {name}\0".encode() + bytes.fromhex(oid)
                for name, mode, oid in rows
            ),
        )
        self.trees[result] = entries.copy()
        return result

    def commit(self, repo):
        state = self._state(repo)
        entries = {}
        for file in repo.rglob("*"):
            relative = file.relative_to(repo)
            if relative.parts[0] == ".git":
                continue
            if file.is_symlink():
                mode, data = "120000", os.fsencode(os.readlink(file))
            elif file.is_file():
                mode = "100755" if file.stat().st_mode & stat.S_IXUSR else "100644"
                data = file.read_bytes()
            else:
                continue
            entries[relative.as_posix()] = (mode, self._object(state, "blob", data))
        tree = self._tree(state, entries)
        parent = f"parent {state['head']}\n" if state["head"] is not None else ""
        unix = int(datetime.fromisoformat(self.stamp).timestamp())
        actor = f"Planning Fixture <fixture@example.invalid> {unix} +0000"
        body = f"tree {tree}\n{parent}author {actor}\ncommitter {actor}\n\nfixture\n"
        commit = self._object(state, "commit", body.encode())
        self.commits[commit] = tree
        state["head"] = commit
        return commit

    def clone(self, original, destination):
        clone = self.checkout(destination)
        source = self._state(original)
        target = self._state(clone)
        target["head"] = source["head"]
        target["available"] = source["available"].copy()
        for path, (mode, oid) in self.trees[self.commits[target["head"]]].items():
            file = clone / path
            file.parent.mkdir(parents=True, exist_ok=True)
            data = self.objects[oid][1]
            if mode == "120000":
                file.symlink_to(os.fsdecode(data))
            else:
                file.write_bytes(data)
                if mode == "100755":
                    file.chmod(0o755)
        return clone

    def tag(self, repo, name, pin):
        state = self._state(repo)
        unix = int(datetime.fromisoformat(self.stamp).timestamp())
        body = (
            f"object {pin}\ntype commit\ntag {name}\n"
            f"tagger Planning Fixture <fixture@example.invalid> {unix} +0000\n\nfixture tag\n"
        ).encode()
        tag = self._object(state, "tag", body)
        self.set_ref(repo, f"refs/tags/{name}", tag)
        return tag

    def set_ref(self, repo, ref, oid):
        state = self._state(repo)
        assert oid in state["available"]
        state["refs"][ref] = oid
        path = repo / ".git" / ref
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(oid.encode() + b"\n")

    def replace(self, repo, old, new):
        self._state(repo)["replace"][old] = new
        self.set_ref(repo, f"refs/replace/{old}", new)

    def set_config(self, repo, key, value):
        self._state(repo)["config"][key] = value

    def _read(self, repo, args, env):
        state = self._state(repo)
        match args:
            case ("config", "--null", "--name-only", "--list"):
                return b"".join(key.encode() + b"\0" for key in sorted(state["config"]))
            case ("rev-parse", "--show-prefix"):
                return b"\n"
            case ("rev-parse", "--path-format=absolute", "--git-path", "objects"):
                return os.fsencode(repo / ".git/objects") + b"\n"
            case ("cat-file", option, oid):
                if oid not in state["available"]:
                    return None
                if env.get("GIT_NO_REPLACE_OBJECTS") != "1":
                    oid = state["replace"].get(oid, oid)
                kind, content = self.objects[oid]
                if option == "-t":
                    return kind.encode() + b"\n"
                if option == "-s":
                    return f"{len(content)}\n".encode()
                if option == kind:
                    return content
            case ("ls-tree", "-r", "-l", "-z", pin, "--", scope) if scope in {
                ".aitm/stories",
                ".aitm/visibility/dependency-map-profiles",
            }:
                if pin not in state["available"] or pin not in self.commits:
                    return None
                if env.get("GIT_NO_REPLACE_OBJECTS") != "1":
                    pin = state["replace"].get(pin, pin)
                paths = self.trees[self.commits[pin]]
                return b"".join(
                    f"{mode} blob {oid} {len(self.objects[oid][1])}\t{path}\0".encode()
                    for path, (mode, oid) in sorted(paths.items())
                    if path.startswith(scope + "/")
                )
        raise AssertionError(f"Unexpected pinned dashboard Git arguments: {args!r}")

    def _command(self, command, env):
        git, directory, location, *args = command
        assert (git, directory) == ("git", "-C")
        assert env["GIT_NO_LAZY_FETCH"] == "1" and env["GIT_OPTIONAL_LOCKS"] == "0"
        assert (
            env["GIT_CONFIG_NOSYSTEM"] == "1" and env["GIT_CONFIG_GLOBAL"] == os.devnull
        )
        assert env["GIT_ALLOW_PROTOCOL"] == ""
        assert set(env).isdisjoint(
            {"GIT_DIR", "GIT_WORK_TREE", "GIT_CEILING_DIRECTORIES"}
        )
        return Path(location).resolve(), tuple(args)

    def run(self, command, *, env, capture_output, check):
        assert capture_output and not check
        repo, args = self._command(command, env)
        if args == ("rev-parse", "--is-inside-work-tree", "--is-bare-repository"):
            inside = any((parent / ".git").exists() for parent in (repo, *repo.parents))
            result = b"true\nfalse\n" if inside else None
        else:
            result = self._read(repo, args, env)
        if result is None:
            return subprocess.CompletedProcess(
                command, 128, b"", b"fixture lookup failed"
            )
        return subprocess.CompletedProcess(command, 0, result, b"")

    def check_output(self, command, *, env, stderr):
        repo, args = self._command(command, env)
        assert stderr == subprocess.PIPE
        assert args == ("worktree", "list", "--porcelain", "-z")
        self._state(repo)
        return b"worktree " + os.fsencode(repo) + b"\0\0"

    def attach(self, test):
        from tools.story_dashboard import evidence, snapshot

        patchers = (
            patch.object(evidence, "subprocess", SimpleNamespace(run=self.run)),
            patch.object(
                snapshot,
                "subprocess",
                SimpleNamespace(
                    run=self.run,
                    check_output=self.check_output,
                    PIPE=subprocess.PIPE,
                    CalledProcessError=subprocess.CalledProcessError,
                ),
            ),
        )
        for patcher in patchers:
            patcher.start()
            test.addCleanup(patcher.stop)

    def export(self, path):
        manifest = json.dumps(
            {
                "stamp": self.stamp,
                "objects": {
                    oid: (kind, data.hex())
                    for oid, (kind, data) in self.objects.items()
                },
                "trees": self.trees,
                "commits": self.commits,
                "checkouts": self.checkouts,
            },
            sort_keys=True,
        ).encode()
        assert len(manifest) <= _MAX_MANIFEST_BYTES
        path.write_bytes(manifest)

    @classmethod
    def load(cls, path):
        assert path.stat().st_size <= _MAX_MANIFEST_BYTES
        raw = json.loads(path.read_bytes())
        fixture = cls(raw["stamp"])
        fixture.objects = {
            oid: (kind, bytes.fromhex(data))
            for oid, (kind, data) in raw["objects"].items()
        }
        fixture.trees = raw["trees"]
        fixture.commits = raw["commits"]
        fixture.checkouts = raw["checkouts"]
        return fixture


class ChildLauncher:
    def __init__(self, test, manifest):
        self.manifest = manifest
        self.active = True
        self.allowed = None
        test.addCleanup(setattr, self, "active", False)
        sys.addaudithook(self.guard)

    def guard(self, event, args):
        if not self.active or event not in _PROCESS_EVENTS:
            return
        if (
            event == "subprocess.Popen"
            and self.allowed is not None
            and args[0] == sys.executable
            and args[1] in (list(self.allowed), subprocess.list2cmdline(self.allowed))
        ):
            return
        raise AssertionError(f"Unexpected process launch in dashboard fixture: {event}")

    def run(self, transport, module, *args, env=None):
        assert module in _MODULES and self.allowed is None
        transport.export(self.manifest)
        self.allowed = (
            sys.executable,
            str(Path(__file__).resolve()),
            str(self.manifest),
            module,
            *map(str, args),
        )
        try:
            return subprocess.run(self.allowed, capture_output=True, text=True, env=env)
        finally:
            self.allowed = None


if __name__ == "__main__":

    def reject(event, _args):
        if event in _PROCESS_EVENTS:
            raise AssertionError(f"Unexpected process in dashboard child: {event}")

    sys.addaudithook(reject)
    target = sys.argv.pop(2)
    assert target in _MODULES
    guarded_git = DashboardGit.load(Path(sys.argv.pop(1)))
    sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
    with (
        patch.object(subprocess, "run", guarded_git.run),
        patch.object(subprocess, "check_output", guarded_git.check_output),
    ):
        runpy.run_module(target, run_name="__main__", alter_sys=True)

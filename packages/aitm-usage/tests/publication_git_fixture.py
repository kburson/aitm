"""Seeded Git responses for Usage publication and its dashboard consumer."""

import hashlib
import os
import subprocess
import sys
from contextlib import contextmanager
from datetime import UTC, datetime
from pathlib import Path
from tempfile import TemporaryFile
from threading import RLock
from types import SimpleNamespace

import pytest
from pinned_cli_fixture import PROCESS_EVENTS

from aitm_usage.effort import session_publication

PLANNING = "refs/heads/planning"
COMMIT_TIME = datetime(2026, 11, 25, 20, 1, tzinfo=UTC)


@contextmanager
def config_process(result):
    with TemporaryFile() as stdout:
        stdout.write(result.stdout)
        stdout.seek(0)

        class Process:
            returncode = None

            def wait(self, *, timeout):
                assert timeout >= 0
                self.returncode = result.returncode
                return self.returncode

            def poll(self):
                return self.returncode

            def kill(self):
                self.returncode = -9

        child = Process()
        child.stdout = stdout
        yield child


def object_id(kind, data):
    return hashlib.sha1(f"{kind} {len(data)}\0".encode() + data).hexdigest()


class Checkout:
    def __init__(self, root, origin):
        self.root = root
        self.root.mkdir()
        self.index = root / ".git/index"
        self.index.parent.mkdir()
        self.index.write_bytes(b"caller index sentinel")
        (self.index.parent / "objects").mkdir()
        self.fetch_url = self.push_url = str(origin)
        self.refs = {}
        self.available = set()
        self.branch = "work"
        self.head = None

    def worktree(self):
        return {
            file.relative_to(self.root).as_posix(): file.read_bytes()
            for file in self.root.rglob("*")
            if file.is_file() and ".git" not in file.relative_to(self.root).parts
        }

    def caller_state(self):
        return self.branch, self.head, self.index.read_bytes(), self.worktree()


class PublicationGit:
    def __init__(self, root):
        self.root = root
        self.remote = root / "remote.git"
        self.remote.mkdir()
        self.tip = None
        self.checkouts = {}
        self.blobs = {}
        self.trees = {}
        self.commits = {}
        self.indices = {}
        self.lock = RLock()

    def checkout(self, name):
        checkout = Checkout(self.root / name, self.remote)
        self.checkouts[checkout.root.resolve()] = checkout
        if self.tip is not None:
            self.reset(checkout, self.tip)
        return checkout

    def _blob(self, checkout, data):
        oid = object_id("blob", data)
        self.blobs[oid] = data
        checkout.available.add(oid)
        return oid

    def _tree(self, entries):
        raw = b"".join(
            f"{mode} {path}\0".encode() + bytes.fromhex(oid)
            for path, (mode, oid) in sorted(entries.items())
        )
        oid = object_id("tree", raw)
        self.trees[oid] = entries.copy()
        return oid

    def _commit(self, checkout, tree, parent, message):
        identity = (
            f"AITM fixture <test@example.invalid> {int(COMMIT_TIME.timestamp())} +0000"
        )
        parent_line = f"parent {parent}\n" if parent else ""
        raw = (
            f"tree {tree}\n{parent_line}author {identity}\ncommitter {identity}\n\n"
            f"{message}\n"
        ).encode()
        oid = object_id("commit", raw)
        self.commits[oid] = SimpleNamespace(tree=tree, parent=parent, raw=raw)
        checkout.available.add(oid)
        return oid

    def commit(self, checkout, message, *, symlink=None):
        entries = {
            path: ("100644", self._blob(checkout, data))
            for path, data in checkout.worktree().items()
        }
        if symlink:
            path, target = symlink
            entries[path] = ("120000", self._blob(checkout, target.encode()))
        checkout.head = self._commit(
            checkout, self._tree(entries), checkout.head, message
        )
        return checkout.head

    def _history(self, oid):
        while oid is not None:
            yield oid
            oid = self.commits[oid].parent

    def _entries(self, oid):
        return self.trees[self.commits[oid].tree]

    def _fetch(self, checkout, tip):
        for oid in self._history(tip):
            checkout.available.add(oid)
            checkout.available.update(blob for _, blob in self._entries(oid).values())

    def _fetch_planning_ref(self, checkout, refspec):
        source, target = refspec.split(":")
        forced = source.startswith("+")
        source = source.removeprefix("+")
        assert source == PLANNING and target.startswith("refs/aitm/")
        self._fetch(checkout, self.tip)
        previous = checkout.refs.get(target)
        if (
            previous is not None
            and not forced
            and previous not in self._history(self.tip)
        ):
            return None
        checkout.refs[target] = self.tip
        return b""

    def reset(self, checkout, oid):
        self._fetch(checkout, oid)
        for path in checkout.worktree().keys() - self._entries(oid).keys():
            (checkout.root / path).unlink()
        for path, (mode, blob) in self._entries(oid).items():
            assert mode == "100644"
            target = checkout.root / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(self.blobs[blob])
        checkout.head = oid

    def _push(self, checkout, candidate):
        assert candidate in checkout.available
        if self.tip is not None and self.tip not in self._history(candidate):
            return False
        self.tip = candidate
        return True

    def _push_with_lease(self, checkout, lease, refspec):
        candidate, ref = refspec.split(":")
        assert ref == PLANNING and lease.startswith(f"--force-with-lease={PLANNING}:")
        expected = lease.split(":", 1)[1]
        assert self.commits[candidate].parent == expected
        return b"" if self.tip == expected and self._push(checkout, candidate) else None

    def push(self, checkout):
        with self.lock:
            assert self._push(checkout, checkout.head)

    def read(self, commit, path):
        return self.blobs[self._entries(commit)[path][1]]

    def changed_paths(self, commit):
        after = self._entries(commit)
        before = self._entries(self.commits[commit].parent)
        return sorted(
            path
            for path in before.keys() | after.keys()
            if before.get(path) != after.get(path)
        )

    def _query(self, checkout, args, index, data):
        match args:
            case ("config", "--null", "--includes", "--get-regexp", r"^(remote|url)\."):
                return (
                    b"remote.origin.url\n"
                    + checkout.fetch_url.encode()
                    + b"\0remote.origin.pushurl\n"
                    + checkout.push_url.encode()
                    + b"\0"
                )
            case ("remote", "get-url", "--all", "origin"):
                return checkout.fetch_url.encode() + b"\n"
            case ("remote", "get-url", "--push", "--all", "origin"):
                return checkout.push_url.encode() + b"\n"
            case (
                "fetch",
                "--no-tags",
                "--no-write-fetch-head",
                "--no-auto-maintenance",
                "--refmap=",
                "origin",
                refspec,
            ):
                return self._fetch_planning_ref(checkout, refspec)
            case (
                "fetch",
                "--no-tags",
                "--no-write-fetch-head",
                "--no-auto-maintenance",
                "--no-recurse-submodules",
                "--refmap=",
                "--",
                remote,
                refspec,
            ):
                assert remote == checkout.fetch_url
                return self._fetch_planning_ref(checkout, refspec)
            case ("rev-parse", "--verify", ref):
                assert ref.endswith("^{commit}")
                return checkout.refs[ref.removesuffix("^{commit}")].encode() + b"\n"
            case ("symbolic-ref", "-q", ref):
                assert ref.startswith("refs/aitm/pinned-report-publication/")
                return None
            case ("update-ref", "--no-deref", "-d", ref):
                assert ref.startswith("refs/aitm/pinned-report-publication/")
                checkout.refs.pop(ref, None)
                return b""
            case ("update-ref", "-d", ref):
                assert ref.startswith("refs/aitm/")
                checkout.refs.pop(ref, None)
                return b""
            case ("ls-tree", "-z", tip, "--", path):
                assert tip in checkout.available
                entries = self._entries(tip)
                if path in entries:
                    mode, oid = entries[path]
                    return f"{mode} blob {oid}\t{path}\0".encode()
                descendants = {
                    name[len(path) + 1 :]: entry
                    for name, entry in entries.items()
                    if name.startswith(path + "/")
                }
                if descendants:
                    oid = self._tree(descendants)
                    return f"040000 tree {oid}\t{path}\0".encode()
                return b""
            case ("ls-tree", "-rz", "--name-only", tip, "--", ".aitm/stories"):
                assert tip in checkout.available
                return b"".join(
                    path.encode() + b"\0"
                    for path in sorted(self._entries(tip))
                    if path.startswith(".aitm/stories/")
                )
            case ("read-tree", tip):
                assert tip in checkout.available
                self.indices[index] = self._entries(tip).copy()
                return b""
            case ("hash-object", "-w", "--stdin"):
                assert index is None
                return self._blob(checkout, data).encode() + b"\n"
            case ("update-index", "-z", "--index-info"):
                assert data.endswith(b"\0")
                for record in data[:-1].split(b"\0"):
                    spec, path = record.decode().split("\t", 1)
                    mode, oid = spec.split(" ")
                    assert mode == "100644" and oid in checkout.available
                    self.indices[index][path] = (mode, oid)
                return b""
            case ("write-tree",):
                return self._tree(self.indices[index]).encode() + b"\n"
            case ("commit-tree", tree, "-p", parent, "-m", message):
                assert parent in checkout.available
                return self._commit(checkout, tree, parent, message).encode() + b"\n"
            case ("log", "-2", "--first-parent", "--format=%H", tip, "--", path):
                assert tip in checkout.available
                history = [
                    oid
                    for oid in self._history(tip)
                    if self._entries(oid).get(path)
                    != (
                        self._entries(self.commits[oid].parent).get(path)
                        if self.commits[oid].parent
                        else None
                    )
                ]
                return b"".join(oid.encode() + b"\n" for oid in history[:2])
            case ("merge-base", "--is-ancestor", candidate, tip):
                assert tip in checkout.available
                return b"" if candidate in self._history(tip) else None
            case (
                "push",
                "--porcelain",
                "--no-follow-tags",
                "--no-recurse-submodules",
                lease,
                "origin",
                refspec,
            ):
                return self._push_with_lease(checkout, lease, refspec)
            case (
                "push",
                "--porcelain",
                "--no-follow-tags",
                "--no-recurse-submodules",
                lease,
                "--",
                remote,
                refspec,
            ):
                assert remote == checkout.push_url
                return self._push_with_lease(checkout, lease, refspec)
            case ("cat-file", operation, oid):
                assert oid in checkout.available
                payload = (
                    self.commits[oid].raw if oid in self.commits else self.blobs[oid]
                )
                match operation:
                    case "-s":
                        return f"{len(payload)}\n".encode()
                    case "-t":
                        assert oid in self.commits
                        return b"commit\n"
                    case "commit":
                        assert oid in self.commits
                        return payload
                    case "blob":
                        assert oid in self.blobs
                        return payload
            case (
                "config",
                "--null",
                "--get-regexp",
                r"^url\..*\.(insteadof|pushinsteadof)$",
            ):
                return None
            case ("config", "--null", "--name-only", "--list"):
                return b"remote.origin.url\0"
            case ("rev-parse", "--path-format=absolute", "--git-path", "objects"):
                return os.fsencode(checkout.root / ".git/objects") + b"\n"
            case ("ls-tree", "-r", "-l", "-z", tip, "--", ".aitm/stories"):
                assert tip in checkout.available
                return b"".join(
                    f"{mode} blob {oid} {len(self.blobs[oid])}\t{path}\0".encode()
                    for path, (mode, oid) in sorted(self._entries(tip).items())
                    if path.startswith(".aitm/stories/")
                )
        raise AssertionError(f"Unexpected publication Git arguments: {args!r}")

    def _run(self, command, index, data):
        executable, directory_flag, root, *args = command
        assert (executable, directory_flag) == ("git", "-C")
        checkout = self.checkouts[Path(root).resolve()]
        if args[0] in {"read-tree", "update-index", "write-tree"}:
            assert index is not None and Path(index).is_absolute()
            assert Path(index).resolve() != checkout.index.resolve()
        else:
            assert index is None
        with self.lock:
            result = self._query(checkout, tuple(args), index, data)
        if result is None:
            return subprocess.CompletedProcess(command, 1, b"", b"rejected")
        return subprocess.CompletedProcess(command, 0, result, b"")

    def run(self, command, *, env, input, capture_output, timeout):
        assert capture_output and timeout > 0
        assert (
            env["GIT_NO_REPLACE_OBJECTS"] == "1" and env["GIT_TERMINAL_PROMPT"] == "0"
        )
        assert env["GIT_ALLOW_PROTOCOL"] in {"", "file:https:ssh"}
        if command[3] in {"fetch", "push"}:
            assert env["GIT_ALLOW_PROTOCOL"] == "file:https:ssh"
        return self._run(command, env.get("GIT_INDEX_FILE"), input)

    def dashboard_run(self, command, *, env, capture_output, check):
        assert capture_output and not check
        assert env["GIT_NO_REPLACE_OBJECTS"] == "1" and env["GIT_ALLOW_PROTOCOL"] == ""
        return self._run(command, None, None)

    def start_config(self, command, *, env, stdin, stdout, stderr, bufsize):
        assert env["GIT_ALLOW_PROTOCOL"] == "" and env["GIT_NO_LAZY_FETCH"] == "1"
        assert (stdin, stdout, stderr, bufsize) == (
            subprocess.DEVNULL,
            subprocess.PIPE,
            subprocess.DEVNULL,
            0,
        )
        return config_process(self._run(command, None, None))


@pytest.fixture
def publication_git(tmp_path, monkeypatch):
    active = True

    def guard(event, _args):
        if active and event in PROCESS_EVENTS:
            raise AssertionError(
                f"Unexpected process launch during publication: {event}"
            )

    sys.addaudithook(guard)
    try:
        fixture = PublicationGit(tmp_path)
        monkeypatch.setattr(
            session_publication,
            "subprocess",
            SimpleNamespace(
                run=fixture.run,
                Popen=fixture.start_config,
                PIPE=subprocess.PIPE,
                DEVNULL=subprocess.DEVNULL,
                TimeoutExpired=subprocess.TimeoutExpired,
                CompletedProcess=subprocess.CompletedProcess,
            ),
        )
        yield fixture
        assert all(not checkout.refs for checkout in fixture.checkouts.values())
    finally:
        active = False

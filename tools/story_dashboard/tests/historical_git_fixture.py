"""Read exact local historical objects for dashboard process-response tests."""

import hashlib
import os
import stat
import subprocess
import sys
from contextlib import contextmanager
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from dulwich.object_store import tree_lookup_path
from dulwich.objects import Blob, Commit, ShaFile, Tree
from dulwich.repo import Repo

from tools.story_dashboard import evidence

_PROCESS_EVENTS = {
    "subprocess.Popen",
    "os.exec",
    "os.posix_spawn",
    "os.spawn",
    "os.system",
    "os.fork",
}


class PinnedObjectStore:
    def __init__(self, store):
        self.store = store

    def __getitem__(self, oid):
        _, obj = self.raw(oid)
        return obj

    def raw(self, oid):
        kind, body = self.store.get_raw(oid)
        obj = ShaFile.from_raw_string(kind, body)
        header = obj.type_name + b" " + str(len(body)).encode() + b"\0"
        assert hashlib.sha1(header + body).hexdigest().encode() == oid
        return body, obj


class HistoricalResponses:
    def __init__(self, root, repository, pin):
        self.root = root
        self.repository = repository
        self.pin = pin
        self.store = PinnedObjectStore(repository.object_store)
        self.body, self.commit = self.store.raw(pin.encode())
        assert isinstance(self.commit, Commit)
        self.indexed_blobs = set()

    def entries(self, tree_id, prefix):
        tree = self.store[tree_id]
        assert isinstance(tree, Tree)
        for entry in tree.iteritems():
            path = prefix + entry.path
            if stat.S_ISDIR(entry.mode):
                yield from self.entries(entry.sha, path + b"/")
            else:
                yield path, entry.mode, entry.sha

    def listing(self):
        mode, tree = tree_lookup_path(
            self.store.__getitem__, self.commit.tree, b".aitm/stories"
        )
        assert mode == 0o040000
        output = []
        for path, mode, oid in self.entries(tree, b".aitm/stories/"):
            raw, obj = self.store.raw(oid)
            assert isinstance(obj, Blob)
            self.indexed_blobs.add(oid)
            row = f"{mode:06o} blob {oid.decode()} {len(raw):7}\t".encode()
            output.append(row + path + b"\0")
        return b"".join(output)

    def run(self, command, *, env, capture_output, check):
        assert command[:3] == ["git", "-C", str(self.root)]
        assert capture_output and not check
        assert env["GIT_NO_REPLACE_OBJECTS"] == env["GIT_NO_LAZY_FETCH"] == "1"
        assert env["GIT_ALLOW_PROTOCOL"] == "" and env["GIT_OPTIONAL_LOCKS"] == "0"
        assert (
            env["GIT_CONFIG_NOSYSTEM"] == "1" and env["GIT_CONFIG_GLOBAL"] == os.devnull
        )
        args = tuple(command[3:])
        match args:
            case ("config", "--null", "--name-only", "--list"):
                config = self.repository.get_config()
                output = b"".join(
                    b".".join((*section, name)) + b"\0"
                    for section in config.sections()
                    for name, _ in config.items(section)
                )
            case ("rev-parse", "--path-format=absolute", "--git-path", "objects"):
                output = (
                    os.fsencode(Path(self.repository.commondir()) / "objects") + b"\n"
                )
            case ("cat-file", "-t", pin) if pin == self.pin:
                output = b"commit\n"
            case ("cat-file", "-s", pin) if pin == self.pin:
                output = f"{len(self.body)}\n".encode()
            case ("cat-file", "commit", pin) if pin == self.pin:
                output = self.body
            case ("ls-tree", "-r", "-l", "-z", pin, "--", ".aitm/stories") if (
                pin == self.pin
            ):
                output = self.listing()
            case ("cat-file", "blob", oid):
                assert oid.encode() in self.indexed_blobs
                output, obj = self.store.raw(oid.encode())
                assert isinstance(obj, Blob)
            case _:
                raise AssertionError(
                    f"Unexpected historical dashboard Git args: {args!r}"
                )
        return subprocess.CompletedProcess(command, 0, output, b"")


@contextmanager
def historical_pin(root, pin):
    active = True

    def reject(event, _args):
        if active and event in _PROCESS_EVENTS:
            raise AssertionError(
                f"Unexpected process during historical readback: {event}"
            )

    sys.addaudithook(reject)
    try:
        with Repo(str(root)) as repository:
            try:
                transport = HistoricalResponses(root.resolve(), repository, pin)
            except KeyError:
                yield False
                return
            with patch.object(
                evidence, "subprocess", SimpleNamespace(run=transport.run)
            ):
                yield True
    finally:
        active = False

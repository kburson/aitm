"""Seed Git responses for the real planning Repository and ref gates."""

from copy import copy
from hashlib import sha1
from os import environ, fsencode
from pathlib import Path
from subprocess import CompletedProcess
from types import SimpleNamespace

import pytest

from aitm_core.models.common import StoreAnchor
from aitm_core.store import objects
from tests.support.c07 import DEFAULT, PLANNING
from tests.support.c08 import RefreshRepository

REF = "refs/heads/planning"


class StoreGitFacts(RefreshRepository):
    def __init__(self, root):
        super().__init__(root)
        self.ref = REF
        self.refs[REF] = self.refs.pop(PLANNING)
        self.modes = {}
        self.indexes = {}

    def seed(self, base, files, message):
        commit = self._commit(base, files, message)
        self.available.add(commit.revision)
        return commit

    def set_checkout(self, path, ref):
        assert ref in self.refs
        path.mkdir()
        self.checkouts[path] = ref

    def tree_entry(self, tree, path):
        raw = self.trees[tree][path]
        mode = self.modes.get((tree, path), "100644")
        if mode == "160000":
            kind, oid = "commit", raw.decode()
        else:
            kind = "blob"
            oid = sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()
        return f"{mode} {kind} {oid}\t{path}\0".encode()

    def run(self, args, *, data, index, ambient_index):
        def reply(raw=b"", *, status=0):
            return CompletedProcess(args, status, raw, b"")

        if index is not None:
            assert index != ambient_index
            assert index != self.common / "index"
            assert index.parent.name.startswith("aitm-planning-index-")
            assert args[0] in {"read-tree", "update-index", "write-tree"}
        match args:
            case ("rev-list", "--first-parent", "--reverse", revision_range):
                shared, original = revision_range.split("..", 1)
                revisions = self.replay_revisions(shared, original)
                return reply(
                    b"".join(f"{revision}\n".encode() for revision in revisions)
                )
            case (
                "rev-parse",
                "--show-object-format",
                "--path-format=absolute",
                "--git-common-dir",
            ):
                return reply(b"sha1\n" + fsencode(self.common) + b"\n")
            case ("rev-parse", "--quiet", "--verify", spec) if spec.endswith("^{tree}"):
                revision = spec.removesuffix("^{tree}")
                if revision in self.available:
                    tree = self.commits[revision].tree
                elif revision in self.trees:
                    tree = revision
                else:
                    return reply(status=1)
                return reply(f"{tree}\n".encode())
            case ("read-tree", tree):
                assert index is not None and index not in self.indexes
                self.indexes[index] = dict(self.trees[tree])
                return reply()
            case ("update-index", "-z", "--index-info"):
                files = self.indexes[index]
                assert data.endswith(b"\0")
                for entry in data[:-1].split(b"\0"):
                    if not entry:
                        continue
                    header, path = entry.split(b"\t", 1)
                    mode, revision = header.decode().split()
                    name = path.decode()
                    if mode == "0":
                        assert revision == "0" * self.oid_length
                        files.pop(name, None)
                    else:
                        assert mode == "100644"
                        collisions = [
                            path
                            for path in files
                            if path.startswith(name + "/")
                            or name.startswith(path + "/")
                        ]
                        for occupied in collisions:
                            del files[occupied]
                        files[name] = self.objects[revision]
                return reply()
            case ("write-tree",):
                return reply(f"{self._tree(self.indexes.pop(index))}\n".encode())
            case (
                "diff-tree",
                "-r",
                "--no-renames",
                "--no-commit-id",
                "--name-only",
                "-z",
                before,
                after,
            ):
                old, new = self.trees[before], self.trees[after]
                changed = sorted(
                    path
                    for path in old.keys() | new.keys()
                    if old.get(path) != new.get(path)
                )
                return reply(b"".join(path.encode() + b"\0" for path in changed))
            case ("cat-file", "--batch"):
                assert data.endswith(b"\n")
                output = []
                for request in data.splitlines():
                    tree, path = request.decode().split(":", 1)
                    raw = self.trees[tree].get(path)
                    if raw is None:
                        output.append(request + b" missing\n")
                    else:
                        blob = sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()
                        output.append(
                            f"{blob} blob {len(raw)}\n".encode() + raw + b"\n"
                        )
                return reply(b"".join(output))
            case ("commit-tree", tree, "-p", parent, "-m", message):
                base = self.read_tree(parent)
                old, new = self.trees[base.tree], self.trees[tree]
                writes = {
                    path: new.get(path)
                    for path in old.keys() | new.keys()
                    if old.get(path) != new.get(path)
                }
                result = self.seed(base, writes, message)
                assert result.tree == tree
                return reply(f"{result.revision}\n".encode())
            case ("log", "-1", "--format=%H", revision, "--", path):
                origin = self.record_origin(self.read_tree(revision), path)
                return reply(f"{origin.revision}\n".encode())
            case ("rev-list", "--parents", "-n", "1", revision):
                parent = self.parents[revision]
                return reply(
                    (" ".join(filter(None, (revision, parent))) + "\n").encode()
                )
            case ("rev-list", "--reverse", "--topo-order", "--parents", revision):
                rows = (
                    " ".join(
                        filter(
                            None, (rev, self.parents[rev], self.merge_parents.get(rev))
                        )
                    )
                    for rev in reversed(tuple(self._lineage(revision)))
                )
                return reply(b"".join(f"{line}\n".encode() for line in rows))
            case ("ls-tree", "-r", "-z", "--full-tree", tree):
                return reply(
                    b"".join(
                        self.tree_entry(tree, path) for path in sorted(self.trees[tree])
                    )
                )
            case ("--literal-pathspecs", "ls-tree", "-z", tree, "--", path):
                raw = self.tree_entry(tree, path) if path in self.trees[tree] else b""
                return reply(raw)
            case _:
                assert index is None
                return super()._run(*args, data=data)


@pytest.fixture
def git_facts(tmp_path, monkeypatch, no_processes):
    repositories = {}

    def create(name):
        facts = StoreGitFacts(tmp_path / name)
        repositories[facts.root] = facts
        return facts

    def link(facts, name, ref):
        root = tmp_path / name
        facts.set_checkout(root, ref)
        worker = copy(facts)
        worker.directory = root
        worker.head = ref
        repositories[root] = worker
        return worker

    def run(command, *, input, env, capture_output, check):
        executable, at, root, *args = command
        assert (executable, at) == ("git", "-C")
        assert capture_output and not check
        assert env["GIT_NO_REPLACE_OBJECTS"] == "1"
        index = Path(env["GIT_INDEX_FILE"]) if "GIT_INDEX_FILE" in env else None
        data = environ.get("GIT_INDEX_FILE")
        return repositories[Path(root)].run(
            tuple(args),
            data=input,
            index=index,
            ambient_index=Path(data) if data else None,
        )

    monkeypatch.setattr(objects, "subprocess", SimpleNamespace(run=run))
    return SimpleNamespace(create=create, link=link, repositories=repositories)


@pytest.fixture
def store(git_facts):
    facts = git_facts.create("clone")
    code = facts.seed(None, {"code.txt": b"code default\n"}, "Code root")
    (facts.root / "code.txt").write_bytes(b"code default\n")
    facts.refs[DEFAULT] = code.revision
    repo = objects.Repository(facts.root, REF)
    anchor = StoreAnchor(
        store_uuid="c06-fixture",
        code_default_ref=DEFAULT,
        planning_ref=REF,
        planning_remote=None,
        root_commit=facts.genesis.revision,
    )
    return repo, anchor

"""Supply isolated Git object responses for the delivery transformation test."""

from hashlib import sha1
from os import fsencode
from subprocess import CompletedProcess

from aitm_core.store.backend import Snapshot
from aitm_core.store.objects import Repository
from tests.support.replay import SCRATCH, ReplayRepository

AUTHOR = b"C08 fixture <fixture@example.invalid> 1767225600 +0000"


class TransformationRepository(ReplayRepository):
    write_commit_object = Repository.write_commit_object
    pack_transformation_objects = Repository.pack_transformation_objects
    import_object_pack = Repository.import_object_pack

    def __init__(self, root):
        super().__init__(root)
        self.commit_bytes = {}
        self.constructed = set()
        self.pending_packs = {}
        self.pack_requests = []
        self.installed_packs = []

    def seed(self, parent, files, message):
        commit = self.create_commit(parent, files, message)
        self.commit_bytes[commit.revision] = (
            f"tree {commit.tree}\nparent {parent.revision}\n".encode()
            + b"author "
            + AUTHOR
            + b"\ncommitter "
            + AUTHOR
            + f"\n\n{message}\n".encode()
        )
        return commit

    def scratch(self, path, ref, *, profile):
        assert ref == SCRATCH and path in self.scratch_roots
        assert profile is self.profile
        worker = self.at_ref(ref)
        worker.directory = path
        worker.commits = dict(self.commits)
        worker.parents = dict(self.parents)
        worker.trees = dict(self.trees)
        worker.available = set(self.available)
        worker.commit_bytes = dict(self.commit_bytes)
        worker.constructed = set()
        return worker

    def _run(self, *args, data=None):
        def reply(raw=b"", *, status=0):
            return CompletedProcess(args, status, raw, b"")

        match args:
            case ("cat-file", "commit", revision) if revision in self.commit_bytes:
                assert revision in self.available
                return reply(self.commit_bytes[revision])
            case ("cat-file", "-e", revision) if not revision.endswith("^{commit}"):
                return reply(status=int(self._oid(revision) not in self.available))
            case ("merge-tree", "--write-tree", explicit_base, previous, source):
                assert self.ref == SCRATCH and self.root in self.scratch_roots
                assert (self.root / "objects/info/alternates").read_bytes() == (
                    fsencode(self.common / "objects") + b"\n"
                )
                assert explicit_base.startswith("--merge-base=")
                base = explicit_base.removeprefix("--merge-base=")
                initial = self.trees[self.read_tree(base).tree]
                target = self.trees[self.read_tree(previous).tree]
                reviewed = self.trees[self.read_tree(source).tree]
                assert (
                    initial.keys() <= target.keys()
                    and initial.keys() <= reviewed.keys()
                )
                changes = {
                    path: raw
                    for path, raw in reviewed.items()
                    if initial.get(path) != raw
                }
                if any(target.get(path) != initial.get(path) for path in changes):
                    return reply(status=1)
                result = self._tree(target | changes)
                self.merge_checks.append((previous, source, result))
                return reply(f"{result}\n".encode())
            case ("hash-object", "-w", "-t", "commit", "--stdin"):
                assert self.ref == SCRATCH
                headers, _, message = data.partition(b"\n\n")
                tree, parent, author, committer = headers.splitlines()
                tree = tree.removeprefix(b"tree ").decode()
                parent = parent.removeprefix(b"parent ").decode()
                assert tree in self.trees and parent in self.available
                assert author.startswith(b"author ") and committer.startswith(
                    b"committer "
                )
                assert message
                revision = sha1(f"commit {len(data)}\0".encode() + data).hexdigest()
                self.constructed.add(revision)
                self.commits[revision] = Snapshot(self.identity, revision, tree)
                self.parents[revision] = parent
                self.available.add(revision)
                self.commit_bytes[revision] = data
                return reply(f"{revision}\n".encode())
            case ("pack-objects", "--stdout", "--revs"):
                assert self.ref == SCRATCH
                result, previous, head = data.decode().splitlines()
                assert (previous, head) == (
                    f"^{self.target_before}",
                    f"^{self.reviewed_head}",
                )
                selected = set(self._lineage(result)) & self.constructed
                assert selected == self.constructed and result in selected
                self.pack_requests.append(data)
                pack = f"fixture-pack:{result}".encode()
                self.pending_packs[pack] = {
                    oid: (
                        self.commits[oid].tree,
                        self.trees[self.commits[oid].tree],
                        self.parents[oid],
                        self.commit_bytes[oid],
                    )
                    for oid in selected
                }
                return reply(pack)
            case ("index-pack", "--stdin"):
                assert self.ref != SCRATCH
                packed = self.pending_packs.pop(data)
                self.installed_packs.append(set(packed))
                for revision, (tree, files, parent, raw) in packed.items():
                    self.commits[revision] = Snapshot(self.identity, revision, tree)
                    self.trees[tree] = files
                    self.parents[revision] = parent
                    self.commit_bytes[revision] = raw
                self.available.update(packed)
                return reply()
            case _:
                return super()._run(*args, data=data)

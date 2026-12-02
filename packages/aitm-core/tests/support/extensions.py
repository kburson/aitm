"""Model the committed refs and Git tree modes used by extension workflows."""

from copy import copy
from subprocess import CompletedProcess

from tests.support.c07 import DEFAULT
from tests.support.c11 import BootstrapRepository
from tests.support.planning_repository import oid


class ExtensionRepository(BootstrapRepository):
    def __init__(self, root):
        super().__init__(root)
        self.modes = {}

    def commit_code(self, files, subject):
        commit = self.create_commit(self.tip_at(DEFAULT), files, subject)
        self.refs[DEFAULT] = commit.revision
        return commit

    def clone_local(self, root, planning):
        clone = copy(self)
        clone.directory = root
        clone.common = root / ".git"
        clone.common.mkdir(parents=True)
        clone.checkouts = {root: DEFAULT}
        clone.refs = {ref: self.refs[ref] for ref in (DEFAULT, planning)}
        clone.available = {
            revision for tip in clone.refs.values() for revision in self._lineage(tip)
        }
        clone.objects = {}
        for name, raw in self.trees[clone.tip_at(DEFAULT).tree].items():
            target = root / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(raw)
        return clone

    def tree_entry(self, tree, path):
        raw = self.trees[tree][path]
        mode = self.modes.get((tree, path), "100644")
        return f"{mode} blob {oid(raw)}\t{path}\0".encode()

    def _run(self, *args, data=None):
        match args:
            case ("ls-tree", "-r", "-z", "--full-tree", tree):
                raw = b"".join(
                    self.tree_entry(tree, path) for path in sorted(self.trees[tree])
                )
                return CompletedProcess(args, 0, raw, b"")
            case ("--literal-pathspecs", "ls-tree", "-z", tree, "--", path):
                raw = self.tree_entry(tree, path) if path in self.trees[tree] else b""
                return CompletedProcess(args, 0, raw, b"")
            case _:
                return super()._run(*args, data=data)

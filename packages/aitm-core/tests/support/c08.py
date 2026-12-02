"""Independent code and planning endpoints for anchored refresh tests."""

from subprocess import CompletedProcess

from tests.support.c07 import PLANNING
from tests.support.c11 import BootstrapRepository


class RefreshRepository(BootstrapRepository):
    def __init__(self, root):
        super().__init__(root)
        self.ref = PLANNING
        self.refs[PLANNING] = self.genesis.revision
        self.available.add(self.genesis.revision)
        self.symbolic = {}
        self.merge_parents = {}

    def anchor_remote(self, route, ref):
        endpoint = f"memory:{route}"
        self.routes[route] = endpoint
        self.remotes[endpoint] = {ref: self.refs[ref]}
        tracking = f"refs/remotes/{route}/{ref.removeprefix('refs/heads/')}"
        self.refs[tracking] = self.refs[ref]

    def publish(self, route, ref, changes):
        refs = self.remotes[self.routes[route]]
        base = self.commits[refs[ref]]
        revision = self._commit(base, changes, "Shared edit").revision
        refs[ref] = revision
        return revision

    def force_planning(self, route, revision):
        self.remotes[self.routes[route]][PLANNING] = revision

    def linked_worktree(self, path):
        self.checkouts[path] = PLANNING
        path.mkdir()

    def _lineage(self, revision):
        seen = set()
        pending = [revision]
        while pending:
            revision = pending.pop()
            if revision is None or revision in seen:
                continue
            seen.add(revision)
            yield revision
            if revision in self.merge_parents:
                pending.append(self.merge_parents[revision])
            pending.append(self.parents[revision])

    def _run(self, *args, data=None):
        match args:
            case ("symbolic-ref", "-q", ref) if ref in self.symbolic:
                return CompletedProcess(
                    args, 0, (self.symbolic[ref] + "\n").encode(), b""
                )
            case ("cat-file", "commit", revision) if revision in self.merge_parents:
                snapshot = self.read_tree(revision)
                header = (
                    f"tree {snapshot.tree}\nparent {self.parents[revision]}\n"
                    f"parent {self.merge_parents[revision]}\n"
                )
                return CompletedProcess(
                    args,
                    0,
                    (header + "\n" + self.subjects[revision] + "\n").encode(),
                    b"",
                )
            case _:
                return super()._run(*args, data=data)

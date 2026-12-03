"""Seed per-clone Git facts for bootstrap and reconfiguration workflows."""

from copy import copy
from hashlib import sha1
from subprocess import CompletedProcess

from aitm_core.store.backend import Snapshot
from aitm_core.store.objects import Repository, UnknownTree
from tests.support.c07 import DEFAULT
from tests.support.planning_repository import DiscardRepository, oid

RECORDS = "refs/heads/project/records"
ENDPOINT = "memory:c11"
ZERO = "0" * 40


class BootstrapRepository(DiscardRepository):
    def __init__(self, root, *, hosted=False):
        super().__init__(root, {})
        code = self._commit(None, {}, "Code root")
        self.ref = RECORDS
        self.common = root / ".git"
        self.common.mkdir(parents=True)
        self.head = DEFAULT
        self.checkouts = {root: DEFAULT}
        self.refs = {DEFAULT: code.revision}
        self.available = {code.revision}
        self.remote = {DEFAULT: code.revision} if hosted else None
        self.routes = {"origin": ENDPOINT} if hosted else {}
        self.remotes = {ENDPOINT: self.remote} if hosted else {}
        self.pushes = []

    @property
    def root(self):
        return self.directory

    @property
    def state(self):
        return self.common / "aitm"

    @property
    def identity(self):
        return f"{self.common}:{self.ref}"

    def at_ref(self, ref):
        view = copy(self)
        view.ref = ref
        return view

    def clone(self, root):
        assert self.remote is not None
        worker = copy(self)
        worker.directory = root
        worker.common = root / ".git"
        worker.common.mkdir(parents=True)
        worker.head = DEFAULT
        worker.checkouts = {root: DEFAULT}
        worker.refs = {DEFAULT: self.remote[DEFAULT]}
        worker.available = set(self._lineage(worker.refs[DEFAULT]))
        worker.objects = {}
        worker.routes = dict(self.routes)
        worker.pushes = []
        for path, raw in self.trees[worker.tip_at(DEFAULT).tree].items():
            (root / path).write_bytes(raw)
        return worker

    def checkout(self, path, branch):
        worker = copy(self)
        worker.directory = path
        worker.head = branch
        self.refs[branch] = self.refs[DEFAULT]
        self.checkouts[path] = branch
        path.mkdir()
        return worker

    def tip_at(self, ref):
        return self.read_tree(self.refs[ref])

    def tip(self):
        return Repository.tip(self)

    def _ref(self, ref):
        return self.refs.get(ref)

    def read_tree(self, revision):
        if revision not in self.available:
            raise UnknownTree(revision)
        return Snapshot(self.identity, revision, self.commits[revision].tree)

    def create_commit(self, base, writes, operation_id):
        assert base.revision in self.available
        new = super().create_commit(base, writes, operation_id)
        self.available.add(new.revision)
        return self.read_tree(new.revision)

    def compare_and_swap(self, replacement, expected):
        return Repository.compare_and_swap(self, replacement, expected)

    def land_policy(self):
        files = {
            name: (self.root / name).read_bytes()
            for name in (".aitm.toml", "aitm-workflow.toml", ".gitignore")
        }
        before = self.tip_at(DEFAULT)
        commit = self.create_commit(before, files, "land-policy")
        self.refs[DEFAULT] = commit.revision
        return commit

    def _transaction(self, data):
        first, *updates, prepare, commit = data.decode().splitlines()
        assert (first, prepare, commit) == ("start", "prepare", "commit")
        pending = dict(self.refs)
        lines = iter(updates)
        for line in lines:
            literal = line == "option no-deref"
            action, ref, *values = (next(lines) if literal else line).split()
            if action == "create":
                assert ref not in self.refs
            else:
                assert literal
                assert self.refs.get(ref, ZERO) == values.pop()
            match action, values:
                case "verify", []:
                    continue
                case "delete", []:
                    del pending[ref]
                case "create" | "update", [revision]:
                    if ref.startswith("refs/heads/"):
                        assert revision in self.available
                    pending[ref] = revision
                case _:
                    raise AssertionError((action, ref, values))
        self.refs.update(pending)
        for ref in self.refs.keys() - pending.keys():
            del self.refs[ref]

    def _run(self, *args, data=None):
        def reply(value="", *, status=0):
            return CompletedProcess(args, status, value.encode(), b"")

        def oid_reply(revision):
            return reply(f"{revision}\n") if revision is not None else reply(status=1)

        match args:
            case ("check-ref-format", ref):
                assert ref.startswith("refs/")
                return reply(status=int(".." in ref))
            case ("symbolic-ref", "-q", "HEAD"):
                return reply(f"{self.head}\n")
            case ("symbolic-ref", "-q", ref) if ref.startswith("refs/"):
                return reply(status=1)
            case ("rev-parse", "--path-format=absolute", "--git-common-dir"):
                return reply(str(self.common) + "\n")
            case ("rev-parse", "--path-format=absolute", "--git-path", "hooks"):
                return reply(str(self.common / "hooks") + "\n")
            case ("rev-parse", "--verify", "HEAD"):
                return oid_reply(self.refs[self.head])
            case ("rev-parse", "--verify", ref) if ref.endswith("^{commit}"):
                return oid_reply(self._ref(ref.removesuffix("^{commit}")))
            case ("worktree", "list", "--porcelain", "-z"):
                return reply(
                    "".join(
                        f"worktree {path}\0branch {branch}\0\0"
                        for path, branch in self.checkouts.items()
                    )
                )
            case ("mktree",):
                assert data == b""
                return oid_reply(self._tree({}))
            case ("commit-tree", tree, "-m", message):
                assert self.trees[tree] == {} and data is None
                revision = oid(f"{tree}\0{message}\0{self.common}".encode())
                self.commits[revision] = Snapshot(self.identity, revision, tree)
                self.parents[revision] = None
                self.subjects[revision] = message
                self.available.add(revision)
                return oid_reply(revision)
            case ("cat-file", "-e", spec) if spec.endswith("^{commit}"):
                return reply(
                    status=int(spec.removesuffix("^{commit}") not in self.available)
                )
            case ("hash-object", "-w", "--stdin"):
                revision = sha1(f"blob {len(data)}\0".encode() + data).hexdigest()
                self.objects[revision] = data
                return oid_reply(revision)
            case ("update-ref", "--stdin"):
                self._transaction(data)
                return reply()
            case ("update-ref", "--no-deref", "-d", ref, expected):
                assert self.refs[ref] == expected
                del self.refs[ref]
                return reply()
            case ("update-ref", "--no-deref", ref, new, expected):
                if self.refs.get(ref, ZERO) != expected:
                    return reply(status=1)
                assert new in self.available or new in self.objects
                self.refs[ref] = new
                return reply()
            case ("cat-file", "blob", ref):
                return CompletedProcess(args, 0, self.objects[self.refs[ref]], b"")
            case ("remote", "get-url", "--", route):
                return reply(f"{self.routes[route]}\n")
            case ("ls-remote", "--symref", "--", endpoint, "HEAD"):
                refs = self.remotes[endpoint]
                return reply(f"ref: {DEFAULT}\tHEAD\n{refs[DEFAULT]}\tHEAD\n")
            case ("ls-remote", "--refs", "--exit-code", "--", endpoint, ref):
                refs = self.remotes.get(endpoint)
                if refs is None:
                    return reply(status=128)
                revision = refs.get(ref)
                return reply(f"{revision}\t{ref}\n") if revision else reply(status=2)
            case (
                "-c",
                "fetch.prune=false",
                "-c",
                "fetch.pruneTags=false",
                "fetch",
                "--no-tags",
                "--no-recurse-submodules",
                "--no-write-fetch-head",
                "--no-auto-maintenance",
                "--refmap=",
                "--",
                endpoint,
                update,
            ):
                source, target = update.removeprefix("+").split(":")
                assert (
                    target.startswith("refs/aitm/candidates/")
                    and target not in self.refs
                )
                revision = self.remotes[endpoint][source]
                self.available.update(self._lineage(revision))
                self.refs[target] = revision
                return reply()
            case ("push", "--porcelain", lease, "--", endpoint, update):
                revision, ref = update.split(":")
                refs = self.remotes[endpoint]
                before = refs.get(ref, "")
                self.pushes.append((ref, lease, revision))
                if lease != f"--force-with-lease={ref}:{before}":
                    return reply(status=1)
                assert revision in self.available
                refs[ref] = revision
                return reply()
            case ("add" | "update-index" | "read-tree", *_):
                raise AssertionError(
                    f"Bootstrap must leave the index untouched: {args!r}"
                )
            case _:
                return super()._run(*args, data=data)

"""In-memory commit, ref and publication fixtures for planning workflows."""

from copy import copy
from hashlib import sha256
from json import dumps
from subprocess import CompletedProcess

from aitm_core.store.backend import Snapshot
from aitm_core.store.objects import GitCommandError, Repository, UnknownTree
from tests.support.c07 import DEFAULT, PLANNING, WORKFLOW, WORKFLOW_BYTES, settings_at

REMOTE = "fixture"
DESTINATION = "memory:fixture"


def oid(raw):
    return sha256(raw).hexdigest()[:40]


class DiscardRepository:
    """Model storage and ref observations without making publication decisions."""

    ref = PLANNING
    oid_length = 40
    validate_ref_name = Repository.validate_ref_name
    common_directory = Repository.common_directory
    hooks_directory = Repository.hooks_directory
    read_exact_ref = Repository.read_exact_ref
    read_remote_ref_records = Repository.read_remote_ref_records
    try_read_exact_ref = Repository.try_read_exact_ref
    commit_tree_oid = Repository.commit_tree_oid
    read_head = Repository.read_head
    resolve_retained_ref = Repository.resolve_retained_ref
    read_blob_object = Repository.read_blob_object
    scoped_tree_path_names = Repository.scoped_tree_path_names
    retain_ref_at_object = Repository.retain_ref_at_object
    require_direct_ref = Repository.require_direct_ref
    is_commit = Repository.is_commit
    is_tree = Repository.is_tree
    read_commit_object = Repository.read_commit_object
    reflog_rows = Repository.reflog_rows
    first_parent_history = Repository.first_parent_history
    search_first_parent_history = Repository.search_first_parent_history
    has_tree_entry = Repository.has_tree_entry
    has_regular_blob = Repository.has_regular_blob
    create_empty_root = Repository.create_empty_root
    worktree_coordinates = Repository.worktree_coordinates
    tree_path_names = Repository.tree_path_names
    write_blob = Repository.write_blob
    has_common_ancestor = Repository.has_common_ancestor
    is_shallow = Repository.is_shallow
    resolve_commit_ref = Repository.resolve_commit_ref
    read_tree_entries = Repository.read_tree_entries
    subtree_oid = Repository.subtree_oid
    commit_header_parents = Repository.commit_header_parents
    history_with_parents = Repository.history_with_parents
    read_commit_message = Repository.read_commit_message

    def __init__(self, directory, files):
        self.directory = directory
        self.commits = {}
        self.trees = {}
        self.parents = {}
        self.subjects = {}
        self.objects = {}
        self.outbound = {}
        self.lease_attempts = []
        self.cas_attempts = []
        self.shared_contender = None
        self.local_contender = None
        self.genesis = self._commit(None, {}, "aitm-planning-root: v1")
        settings = settings_at(self.genesis.revision).replace(
            'branch = "records"', f'branch = "records"\nremote = "{REMOTE}"'
        )
        self.code = self._commit(
            None, {".aitm.toml": settings.encode(), WORKFLOW: WORKFLOW_BYTES}, "Policy"
        )
        self.current = self._commit(self.genesis, files, "Seed drafts")
        self._shared = [self.current]

    def _commit(self, base, writes, subject):
        files = dict(self.trees[base.tree]) if base is not None else {}
        for path, raw in writes.items():
            if raw is None:
                del files[path]
            else:
                files[path] = raw
        tree = self._tree(files)
        parent = base.revision if base is not None else None
        revision = oid(dumps([parent, tree, subject]).encode())
        commit = Snapshot("c19-fixture", revision, tree)
        self.commits[revision] = commit
        self.parents[revision] = parent
        self.subjects[revision] = subject
        return commit

    def _tree(self, files):
        tree = oid(
            dumps(sorted((path, raw.hex()) for path, raw in files.items())).encode()
        )
        self.trees[tree] = files
        return tree

    def is_ancestor(self, older, newer):
        return self._oid(older) in self._lineage(self._oid(newer))

    def replay_revisions(self, shared, original):
        older = set(self._lineage(shared))
        revisions = [rev for rev in self._lineage(original) if rev not in older]
        return list(reversed(revisions))

    def commit_subject(self, revision):
        return self.subjects[revision].rstrip("\n")

    def _oid(self, revision):
        assert len(revision) == self.oid_length and int(revision, 16) >= 0
        return revision

    @property
    def shared(self):
        return self._shared[0]

    @shared.setter
    def shared(self, snapshot):
        self._shared[0] = snapshot

    def join_worker(self, directory):
        worker = self.cold_reader(directory)
        worker._shared = self._shared
        worker.objects = {}
        return worker

    def observe_shared(self):
        prior = self.current
        if prior.revision in self._lineage(self.shared.revision):
            self.current = self.shared
        return prior, self.current

    def cold_reader(self, directory):
        reader = copy(self)
        reader.directory = directory
        reader._shared = [self.shared]
        reader.current = self.shared
        reader.outbound = {}
        reader.lease_attempts = []
        reader.cas_attempts = []
        return reader

    def tip(self):
        return self.current

    def read_tree(self, revision):
        try:
            return self.commits[revision]
        except KeyError as error:
            raise UnknownTree(revision) from error

    def read_blobs(self, tree, paths):
        return {path: self.trees[tree].get(path) for path in paths}

    def parent(self, snapshot):
        return self.parents[snapshot.revision]

    def _lineage(self, revision):
        while revision is not None:
            yield revision
            revision = self.parents[revision]

    def record_origin(self, snapshot, path):
        raw = self.trees[snapshot.tree][path]
        origin = snapshot
        for revision in self._lineage(self.parent(snapshot)):
            candidate = self.read_tree(revision)
            if self.trees[candidate.tree].get(path) != raw:
                break
            origin = candidate
        return origin

    def create_commit(self, base, writes, operation_id):
        return self._commit(base, writes, f"AITM operation {operation_id}")

    def compare_and_swap(self, replacement, expected):
        self.cas_attempts.append((replacement, expected))
        if self.local_contender is not None:
            self.current = self.local_contender
            self.local_contender = None
        if self.current.revision != expected:
            return False
        self.current = self.read_tree(replacement)
        return True

    def competing_commit(self, writes):
        return self._commit(self.current, writes, "Competing writer")

    def _ref(self, name):
        if name == self.ref:
            return self.current.revision
        if name == DEFAULT:
            return self.code.revision
        return self.outbound.get(name)

    def _entry(self, path, raw):
        return f"100644 blob {oid(raw)}\t{path}\0".encode()

    def _git(self, *args, data=None):
        result = self._run(*args, data=data)
        if result.returncode:
            raise GitCommandError(args[0], result.stderr)
        return result.stdout

    def _run(self, *args, data=None):
        def ok(stdout=b""):
            return CompletedProcess(args, 0, stdout, b"")

        def absent():
            return CompletedProcess(args, 1, b"", b"fixture ref or object not found")

        match args:
            case ("check-ref-format", ref) if ref in (
                DEFAULT,
                self.ref,
                "refs/remotes/fixture/HEAD",
            ):
                return ok()
            case ("rev-parse", "--path-format=absolute", "--git-common-dir"):
                return ok(str(self.directory).encode() + b"\n")
            case ("rev-parse", "--is-shallow-repository"):
                return ok(b"false\n")
            case ("worktree", "list", "--porcelain", "-z"):
                return ok()
            case ("symbolic-ref", "-q", ref) if ref in (DEFAULT, self.ref):
                return absent()
            case ("rev-parse", "--verify", coordinate) if (
                coordinate == f"{DEFAULT}^{{commit}}"
            ):
                return ok(self.code.revision.encode() + b"\n")
            case (
                ("show-ref", "--verify", "--hash", ref)
                | ("show-ref", "--hash", "--verify", ref)
                | ("rev-parse", "--quiet", "--verify", ref)
                | ("rev-parse", "--verify", "--quiet", ref)
            ):
                value = self._ref(ref)
                return ok(value.encode() + b"\n") if value is not None else absent()
            case (
                "for-each-ref",
                "--count=1",
                "--format=%(refname)%00%(objectname)%00%(symref)",
                "--",
                ref,
            ) if ref.startswith("refs/aitm/candidates/"):
                value = self._ref(ref)
                return ok(f"{ref}\0{value}\0\n".encode() if value is not None else b"")
            case ("rev-parse", coordinate) | ("rev-parse", "--verify", coordinate) if (
                ":" in coordinate
            ):
                tree, folder = coordinate.split(":", 1)
                prefix = folder + "/"
                files = {
                    path.removeprefix(prefix): raw
                    for path, raw in self.trees[tree].items()
                    if path.startswith(prefix)
                }
                if not files:
                    return absent()
                return ok(self._tree(files).encode() + b"\n")
            case ("merge-base", "--is-ancestor", older, newer):
                return ok() if self.is_ancestor(older, newer) else absent()
            case ("merge-base", left, right):
                other = set(self._lineage(right))
                common = next(
                    (rev for rev in self._lineage(left) if rev in other), None
                )
                return ok(common.encode() + b"\n") if common is not None else absent()
            case ("rev-list", "--reverse", "--topo-order", "--parents", revision):
                rows = (
                    " ".join(filter(None, (rev, self.parents[rev])))
                    for rev in reversed(tuple(self._lineage(revision)))
                )
                return ok("".join(f"{row}\n" for row in rows).encode())
            case ("--no-lazy-fetch", "cat-file", "--batch-command") | (
                "--no-lazy-fetch",
                "-c",
                "core.commitGraph=false",
                "rev-list",
                "--objects",
                "--missing=error",
                "--quiet",
                _,
            ):
                return absent()
            case ("cat-file", "commit", revision):
                commit = self.read_tree(revision)
                parent = self.parent(commit)
                header = f"tree {commit.tree}\n"
                if parent is not None:
                    header += f"parent {parent}\n"
                return ok(f"{header}\n{self.subjects[revision]}\n".encode())
            case ("cat-file", "-t", revision):
                if revision in self.commits:
                    return ok(b"commit\n")
                return ok(b"tree\n") if revision in self.trees else absent()
            case ("cat-file", "blob", ref):
                value = self.outbound.get(ref, ref)
                return ok(self.objects[value]) if value in self.objects else absent()
            case ("ls-tree", "-r", "--name-only", "-z", tree, root):
                return ok(
                    b"".join(
                        path.encode() + b"\0"
                        for path in sorted(self.trees[tree])
                        if path.startswith(root + "/")
                    )
                )
            case ("for-each-ref", "--format=%(refname)", "refs/heads"):
                refs = {self.ref, DEFAULT, *self.outbound}
                return ok(
                    "".join(
                        f"{ref}\n"
                        for ref in sorted(refs)
                        if ref.startswith("refs/heads/")
                    ).encode()
                )
            case ("show", "-s", fmt, revision) if fmt in ("--format=%s", "--format=%B"):
                return ok(self.subjects[revision].encode() + b"\n")
            case ("ls-tree", "-r", "-z", "--full-tree", tree):
                return ok(
                    b"".join(
                        self._entry(path, raw)
                        for path, raw in sorted(self.trees[tree].items())
                    )
                )
            case ("--literal-pathspecs", "ls-tree", "-z", tree, "--", path):
                raw = self.trees[tree].get(path)
                return ok(self._entry(path, raw) if raw is not None else b"")
            case ("hash-object", "-w", "--stdin"):
                key = oid(data)
                self.objects[key] = data
                return ok(key.encode() + b"\n")
            case ("update-ref", "--no-deref", ref, replacement, expected):
                assert ref.startswith("refs/aitm/")
                if self.outbound.get(ref, "0" * self.oid_length) != expected:
                    return absent()
                self.outbound[ref] = replacement
                return ok()
            case ("remote", "get-url", "--", remote) if remote == REMOTE:
                return ok(DESTINATION.encode() + b"\n")
            case ("push", "--porcelain", lease, "--", endpoint, update):
                prefix = f"--force-with-lease={self.ref}:"
                assert lease.startswith(prefix) and endpoint == DESTINATION
                revision, ref = update.split(":", 1)
                assert ref == self.ref
                expected = lease.removeprefix(prefix)
                self.lease_attempts.append((revision, expected))
                if self.shared_contender is not None:
                    self.shared = self.shared_contender
                    self.shared_contender = None
                if self.shared.revision != expected:
                    return absent()
                self.shared = self.read_tree(revision)
                return ok()
            case _:
                raise AssertionError(f"Unexpected Git adapter request: {args!r}")

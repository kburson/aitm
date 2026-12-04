"""Seed captured worktree and committed policy without a Git child."""

from dataclasses import replace
from json import dumps
from os import fsencode
from subprocess import CompletedProcess

from aitm_core.models.binding import Binding, StoryRef
from aitm_core.setup import init
from aitm_core.store.objects import Repository
from aitm_core.store.workspace import Workspace
from tests.integration.test_c08 import CODE_REMOTE, PLANNING_REMOTE, configured_settings
from tests.support.c07 import DEFAULT, PLANNING, WORKFLOW, WORKFLOW_BYTES, installation
from tests.support.c08 import RefreshRepository


class CapturedRepository(RefreshRepository):
    read_worktree_records = Repository.read_worktree_records
    read_index_status_records = Repository.read_index_status_records
    read_tree_entries = Repository.read_tree_entries
    read_cached_and_untracked_names = Repository.read_cached_and_untracked_names

    def __init__(self, root):
        super().__init__(root)
        self.executable_paths = {}

    def land_source(self, files):
        snapshot = self.create_commit(self.tip_at(self.head), files, "Captured inputs")
        executable = frozenset(
            name
            for name in self.trees[snapshot.tree]
            if (self.root / name).stat().st_mode & 0o111
        )
        assert self.executable_paths.setdefault(snapshot.tree, executable) == executable
        self.refs[self.head] = snapshot.revision
        return snapshot

    def _run(self, *args, data=None):
        def response(content=b"", status=0):
            return CompletedProcess(args, status, content, b"")

        match args:
            case ("rev-parse", "--show-toplevel"):
                return response(fsencode(self.root) + b"\n")
            case ("rev-parse", "--absolute-git-dir"):
                return response(fsencode(self.common) + b"\n")
            case ("ls-files", "-v", "-z"):
                files = self.trees[self.tip_at(self.head).tree]
                return response(
                    b"".join(b"H " + name.encode() + b"\0" for name in sorted(files))
                )
            case ("ls-files", "--cached", "--others", "-z"):
                tracked = self.trees[self.tip_at(self.head).tree]
                workspace = {
                    path.relative_to(self.root).as_posix()
                    for path in self.root.rglob("*")
                    if (path.is_file() or path.is_symlink())
                    and ".git" not in path.relative_to(self.root).parts
                }
                return response(
                    b"".join(
                        name.encode() + b"\0"
                        for name in sorted(workspace | tracked.keys())
                    )
                )
            case ("ls-tree", "-r", "-z", tree):
                executable = self.executable_paths.get(tree, ())
                return response(
                    b"".join(
                        (
                            self._entry(name, raw).replace(b"100644 ", b"100755 ", 1)
                            if name in executable
                            else self._entry(name, raw)
                        )
                        for name, raw in sorted(self.trees[tree].items())
                    )
                )
            case (
                "--no-optional-locks",
                "diff",
                "--quiet",
                "--no-ext-diff",
                "--ignore-submodules=none",
                revision,
                "--",
            ):
                assert self.refs[self.head] == revision
                tree = self.read_tree(revision).tree
                files = self.trees[tree]
                executable = self.executable_paths.get(tree, ())
                clean = all(
                    (self.root / name).is_file()
                    and (self.root / name).read_bytes() == raw
                    and bool((self.root / name).stat().st_mode & 0o111)
                    == (name in executable)
                    for name, raw in files.items()
                )
                return response(status=int(not clean))
            case _:
                return super()._run(*args, data=data)


def seed_capture_authority(root, *, declared=()):
    repo = CapturedRepository(root)
    genesis = repo.genesis.revision
    settings = configured_settings(genesis)
    if declared:
        settings = settings.replace("inputs = []", f"inputs = {dumps(declared)}")
    code = repo.create_commit(
        repo.tip_at(DEFAULT),
        {".aitm.toml": settings.encode(), WORKFLOW: WORKFLOW_BYTES},
        "Captured verification policy",
    )
    repo.refs[DEFAULT] = code.revision
    repo.anchor_remote(CODE_REMOTE, DEFAULT)
    repo.anchor_remote(PLANNING_REMOTE, PLANNING)
    repo.head = "refs/heads/verification"
    repo.refs[repo.head] = repo.parents[code.revision]
    repo.checkouts[repo.root] = repo.head
    current = installation(repo, genesis)
    anchor = replace(
        current,
        store=current.store.model_copy(update={"planning_remote": PLANNING_REMOTE}),
        code_remote=CODE_REMOTE,
        code_remote_ref=DEFAULT,
    )
    init._record_installation(anchor, code.revision)
    baseline = repo.tip()
    source = repo.tip_at(repo.head)
    binding = Binding(
        identity="c34-provisioning",
        generation=1,
        anchor=anchor.store,
        scope=StoryRef(story=16),
        purpose="implementation",
        session="writer",
        attempt="c34-attempt",
        branch=repo.head,
        worktree=str(repo.root),
        git_directory=str(repo.common),
        planning={"commit": baseline.revision, "tree": baseline.tree},
        source={"commit": source.revision, "tree": source.tree},
        paths=(),
    )
    Workspace(anchor).persist(binding)
    return anchor, binding

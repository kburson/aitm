"""Seed captured-worktree facts while the real installer runs."""

from os import fsencode
from subprocess import CompletedProcess

from tests.support.c08 import RefreshRepository


class CapturedRepository(RefreshRepository):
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

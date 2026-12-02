"""Seed captured-worktree facts while the real installer runs."""

from os import fsencode
from subprocess import CompletedProcess

from tests.support.c08 import RefreshRepository


class CapturedRepository(RefreshRepository):
    def land_source(self, files):
        snapshot = self.create_commit(self.tip_at(self.head), files, "Captured inputs")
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
            case ("ls-tree", "-r", "-z", tree):
                return response(
                    b"".join(
                        self._entry(name, raw)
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
                files = self.trees[self.read_tree(revision).tree]
                clean = all(
                    (self.root / name).is_file()
                    and (self.root / name).read_bytes() == raw
                    for name, raw in files.items()
                )
                return response(status=int(not clean))
            case _:
                return super()._run(*args, data=data)

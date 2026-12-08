"""In-memory bundle filesystem for capture and review policy tests."""

import stat
from contextlib import contextmanager
from pathlib import Path

from aitm_core.store.workspace_filesystem import (
    ExecutableFile,
    FileContents,
    FileInfo,
    NotRegularFile,
)


class MemoryBundleFilesystem:
    def __init__(self, parent=Path("/fixture")):
        self.parent = parent
        self.directories = {parent: FileInfo(stat.S_IFDIR | 0o700, 1)}
        self.files = {}
        self.sequence = 0

    def mkdir(self, path, mode=0o755):
        self.directories[path] = FileInfo(stat.S_IFDIR | mode, 1)

    def resolve(self, path, *, strict=True):
        if strict and path not in self.directories and path not in self.files:
            raise FileNotFoundError(f"No such file: {path}")
        return path

    def temp_parent(self):
        return self.parent

    def create_capture(self, parent):
        self.sequence += 1
        root = parent / f"aitm-capture-{self.sequence}"
        self.mkdir(root, 0o700)
        self.mkdir(root / "source")
        return root

    def write(self, root, path, content, *, mode):
        target = root / path
        if target in self.files or target in self.directories:
            raise FileExistsError(target)
        for parent in target.parents:
            if parent == root:
                break
            if parent not in self.directories:
                self.mkdir(parent)
        self.files[target] = FileContents(content, FileInfo(stat.S_IFREG | mode, 1))

    def seal(self, root):
        for path in self.directories:
            if path.is_relative_to(root):
                self.mkdir(path, 0o555)

    def discard(self, root):
        for paths in (self.directories, self.files):
            for path in tuple(paths):
                if path.is_relative_to(root):
                    del paths[path]

    @contextmanager
    def open(self, root):
        if root not in self.directories:
            raise NotADirectoryError(root)
        yield _Reader(self, root)

    @contextmanager
    def review_scratch(self, *, prefix="aitm-review-"):
        root = self.parent / (prefix + "scratch")
        self.mkdir(root, 0o700)
        try:
            yield root
        finally:
            self.discard(root)


class _Reader:
    def __init__(self, filesystem, root):
        self.filesystem = filesystem
        self.root = root

    @property
    def info(self):
        return self.filesystem.directories[self.root]

    def inventory(self):
        entries = self.filesystem.directories | {
            path: read.info for path, read in self.filesystem.files.items()
        }
        return {
            path.relative_to(self.root).as_posix(): info
            for path, info in entries.items()
            if path != self.root and path.is_relative_to(self.root)
        }

    def names(self):
        return tuple(sorted(name for name in self.inventory() if "/" not in name))

    def read(self, path, *, nonexecutable=False):
        try:
            file = self.filesystem.files[self.root / path]
        except KeyError as error:
            raise FileNotFoundError(path) from error
        if stat.S_ISLNK(file.info.mode):
            raise OSError(f"symbolic file {path}")
        if not stat.S_ISREG(file.info.mode):
            raise NotRegularFile(path)
        if nonexecutable and file.info.mode & 0o111:
            raise ExecutableFile(path)
        return file

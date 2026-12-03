"""Confined reads and independently owned filesystem bundles."""

import os
import shutil
import stat
from collections.abc import Iterator
from contextlib import AbstractContextManager, contextmanager
from pathlib import Path, PurePosixPath
from tempfile import TemporaryDirectory, gettempdir, mkdtemp
from typing import Protocol

from aitm_core.models.operations import repository_path
from aitm_core.store.workspace_filesystem import (
    FileContents,
    FileInfo,
    PosixWorkspaceFilesystem,
)


class BundleReader(Protocol):
    @property
    def info(self) -> FileInfo: ...

    def names(self) -> tuple[str, ...]: ...

    def inventory(self) -> dict[str, FileInfo]: ...

    def read(self, path: str, *, nonexecutable: bool = False) -> FileContents: ...


class BundleFilesystem(Protocol):
    def open(self, root: Path) -> AbstractContextManager[BundleReader]: ...

    def resolve(self, path: Path, *, strict: bool = True) -> Path: ...

    def temp_parent(self) -> Path: ...

    def create_capture(self, parent: Path) -> Path: ...

    def write(self, root: Path, path: str, content: bytes, *, mode: int) -> None: ...

    def seal(self, root: Path) -> None: ...

    def discard(self, root: Path) -> None: ...

    def review_scratch(
        self, *, prefix: str = "aitm-review-"
    ) -> AbstractContextManager[Path]: ...


class PosixBundleFilesystem(PosixWorkspaceFilesystem):
    @contextmanager
    def open(self, root: Path) -> Iterator[BundleReader]:
        with self._open_root(root) as descriptor:
            reader = _Reader(self, descriptor)
            try:
                yield reader
            finally:
                reader._invalidate()

    def resolve(self, path: Path, *, strict: bool = True) -> Path:
        return path.resolve(strict=strict)

    def temp_parent(self) -> Path:
        return Path(gettempdir())

    def create_capture(self, parent: Path) -> Path:
        directory = Path(mkdtemp(prefix="aitm-capture-", dir=parent))
        try:
            (directory / "source").mkdir()
        except OSError:
            self.discard(directory)
            raise
        return directory

    def write(self, root: Path, path: str, content: bytes, *, mode: int) -> None:
        with self._parent(root, path, create=True) as (parent, name):
            self._verify_parent(root, path, parent)
            descriptor = os.open(
                name,
                os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
                0o600,
                dir_fd=parent,
            )
            with os.fdopen(descriptor, "wb") as stream:
                stream.write(content)
                stream.flush()
                os.fchmod(stream.fileno(), mode)

    def _chmod_directories(self, directory: int, mode: int) -> None:
        with os.scandir(directory) as entries:
            children = tuple(
                entry.name for entry in entries if entry.is_dir(follow_symlinks=False)
            )
        for name in children:
            with self._directory_at(directory, (name,)) as child:
                self._chmod_directories(child, mode)
        os.fchmod(directory, mode)

    def seal(self, root: Path) -> None:
        with self._open_root(root) as directory:
            self._chmod_directories(directory, 0o555)

    def discard(self, root: Path) -> None:
        with self._open_root(root) as directory:
            self._chmod_directories(directory, 0o700)
        shutil.rmtree(root)

    @contextmanager
    def review_scratch(self, *, prefix: str = "aitm-review-") -> Iterator[Path]:
        with TemporaryDirectory(prefix=prefix) as scratch:
            yield self.resolve(Path(scratch))


class _Reader:
    def __init__(self, filesystem: PosixBundleFilesystem, directory: int):
        self._filesystem = filesystem
        self._directory: int | None = directory

    def _invalidate(self) -> None:
        self._directory = None

    def _descriptor(self) -> int:
        if self._directory is None:
            raise ValueError("The bundle reader is closed.")
        return self._directory

    @property
    def info(self) -> FileInfo:
        metadata = os.fstat(self._descriptor())
        return FileInfo(metadata.st_mode, metadata.st_nlink)

    def names(self) -> tuple[str, ...]:
        return tuple(sorted(os.listdir(self._descriptor())))

    def read(self, path: str, *, nonexecutable: bool = False) -> FileContents:
        parts = PurePosixPath(repository_path(path)).parts
        with self._filesystem._directory_at(self._descriptor(), parts[:-1]) as parent:
            return self._filesystem._read_at(
                parent, parts[-1], stable=True, nonexecutable=nonexecutable
            )

    def _entries(self, directory: int, prefix: str) -> Iterator[tuple[str, FileInfo]]:
        with os.scandir(directory) as entries:
            children = tuple(
                (row.name, row.stat(follow_symlinks=False)) for row in entries
            )
        for name, metadata in children:
            path = f"{prefix}{name}"
            yield path, FileInfo(metadata.st_mode, metadata.st_nlink)
            if stat.S_ISDIR(metadata.st_mode):
                with self._filesystem._directory_at(directory, (name,)) as child:
                    yield from self._entries(child, f"{path}/")

    def inventory(self) -> dict[str, FileInfo]:
        return dict(self._entries(self._descriptor(), ""))


BUNDLE_FILESYSTEM: BundleFilesystem = PosixBundleFilesystem()

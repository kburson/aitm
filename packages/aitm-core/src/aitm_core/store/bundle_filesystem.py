"""Confined reads and independently owned filesystem bundles."""

import os
import stat
from collections.abc import Iterator
from contextlib import AbstractContextManager, contextmanager
from pathlib import Path, PurePosixPath
from tempfile import TemporaryDirectory, gettempdir, mkdtemp
from typing import Protocol

from aitm_core.models.operations import repository_path
from aitm_core.store.workspace_filesystem import (
    BindingConflict,
    ChangedFile,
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

    def write_retained_review_file(
        self, root: Path, path: str, content: bytes
    ) -> None: ...

    def seal(self, root: Path) -> None: ...

    def discard(self, root: Path) -> None: ...

    def write_delivery_alternate(self, root: Path, objects: str) -> None: ...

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

    def write_retained_review_file(self, root: Path, path: str, content: bytes) -> None:
        """Reconstruct a file in the private review scratch using normal creation modes."""
        target = root / repository_path(path)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(content)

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

    @staticmethod
    def _require_entry(directory: int, name: str, observed: os.stat_result) -> None:
        try:
            current = os.stat(name, dir_fd=directory, follow_symlinks=False)
        except FileNotFoundError as error:
            raise ChangedFile(f"Bundle directory changed at {name}.") from error
        if not os.path.samestat(current, observed):
            raise ChangedFile(f"Bundle directory changed at {name}.")

    def _remove_contents(self, directory: int) -> None:
        with os.scandir(directory) as entries:
            children = [
                (entry.name, entry.stat(follow_symlinks=False)) for entry in entries
            ]
        for name, observed in children:
            if stat.S_ISDIR(observed.st_mode):
                with self._directory_at(directory, (name,)) as child:
                    if not os.path.samestat(os.fstat(child), observed):
                        raise ChangedFile(f"Bundle directory changed at {name}.")
                    os.fchmod(child, 0o700)
                    self._require_entry(directory, name, observed)
                    self._remove_contents(child)
                    self._require_entry(directory, name, observed)
                    os.rmdir(name, dir_fd=directory)
            else:
                self._require_entry(directory, name, observed)
                os.unlink(name, dir_fd=directory)

    def _require_discard_root(
        self, root: Path, parent: int, observed: os.stat_result
    ) -> None:
        try:
            self._verify_parent(root.parent, root.name, parent)
        except BindingConflict as error:
            raise ChangedFile(f"Bundle directory changed at {root}.") from error
        self._require_entry(parent, root.name, observed)

    def discard(self, root: Path) -> None:
        with self._open_root(root.parent) as parent:
            with self._directory_at(parent, (root.name,)) as directory:
                observed = os.fstat(directory)
                self._require_discard_root(root, parent, observed)
                os.fchmod(directory, 0o700)
                self._require_discard_root(root, parent, observed)
                self._remove_contents(directory)
                self._require_discard_root(root, parent, observed)
                # Only the final empty-directory removal uses the checked name.
                os.rmdir(root.name, dir_fd=parent)

    def write_delivery_alternate(self, root: Path, objects: str) -> None:
        """Write the source object directory into the private bare scratch store."""
        (root / "objects/info/alternates").write_text(objects + "\n")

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

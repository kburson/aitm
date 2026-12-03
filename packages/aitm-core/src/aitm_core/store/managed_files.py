"""Confined, mode-preserving publication for hooks and cache receipts."""

import os
import stat
from contextlib import AbstractContextManager, contextmanager, suppress
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import Protocol
from uuid import uuid4

from aitm_core.store.state_filesystem import PosixStateFilesystem
from aitm_core.store.workspace_filesystem import (
    NotRegularFile,
    PosixWorkspaceFilesystem,
    _fingerprint,
)


class FileChanged(ValueError):
    """A publication target no longer identifies the observed file."""


class PublicationUnconfirmed(OSError):
    """Replacement occurred but its containing directory could not be synced."""


@dataclass(frozen=True, slots=True)
class ManagedEntry:
    content: bytes
    mode: int
    executable: bool
    device: int
    inode: int
    links: int
    fingerprint: tuple

    def same_file(self, other: "ManagedEntry") -> bool:
        return (self.device, self.inode) == (other.device, other.inode)


class ManagedFiles(Protocol):
    def configured_hooks_directory(self, path: Path) -> Path: ...

    def snapshot(self, path: Path) -> ManagedEntry | None: ...

    def publish(
        self,
        path: Path,
        content: bytes,
        mode: int,
        *,
        observed: ManagedEntry | None,
        private: bool = False,
    ) -> None: ...

    def backup(
        self, path: Path, destination: Path, *, observed: ManagedEntry
    ) -> ManagedEntry: ...

    def lock(
        self, path: Path, *, private: bool = False
    ) -> AbstractContextManager[None]: ...

    def stage_directory(self, parent: Path, prefix: str) -> Path: ...


class PosixManagedFiles(PosixWorkspaceFilesystem):
    """Share the workspace adapter's no-follow parent and path recheck."""

    @staticmethod
    def configured_hooks_directory(path: Path) -> Path:
        """Resolve the directory explicitly selected by Git before confined IO."""
        return path.resolve(strict=False)

    @staticmethod
    def _parts(path: Path) -> tuple[Path, str]:
        if not path.is_absolute():
            raise ValueError("Managed file path must be absolute.")
        root = Path(path.anchor)
        return root, path.relative_to(root).as_posix()

    @staticmethod
    def _path_parts(path: str) -> tuple[str, ...]:
        relative = PurePosixPath(path)
        if (
            not relative.parts
            or relative.is_absolute()
            or relative.as_posix() != path
            or ".." in relative.parts
            or "\0" in path
        ):
            raise ValueError("Expected a normalized managed relative file path.")
        return relative.parts

    @contextmanager
    def lock(self, path: Path, *, private: bool = False):
        root, relative = self._parts(path)
        with (
            self._parent(
                root,
                relative,
                create=True,
                directory_mode=0o700 if private else 0o777,
            ) as (directory, name),
            PosixStateFilesystem().lock_at(name, directory),
        ):
            self._verify_parent(root, relative, directory)
            yield

    def snapshot(self, path: Path) -> ManagedEntry | None:
        root, relative = self._parts(path)
        try:
            with self._parent(root, relative) as (directory, name):
                entry = self._snapshot_at(directory, name, path)
                self._verify_parent(root, relative, directory)
                return entry
        except FileNotFoundError:
            return None

    @staticmethod
    def _snapshot_at(directory: int, name: str, path: Path) -> ManagedEntry:
        try:
            descriptor = os.open(
                name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=directory
            )
        except OSError as error:
            try:
                state = os.stat(name, dir_fd=directory, follow_symlinks=False)
            except FileNotFoundError:
                raise error from None
            if not stat.S_ISREG(state.st_mode):
                raise NotRegularFile(path) from error
            raise
        with os.fdopen(descriptor, "rb") as stream:
            before = os.fstat(stream.fileno())
            if not stat.S_ISREG(before.st_mode):
                raise NotRegularFile(path)
            content = stream.read()
            executable = os.access(path, os.X_OK)
            after = os.fstat(stream.fileno())
            current = os.stat(name, dir_fd=directory, follow_symlinks=False)
            fingerprint = _fingerprint(after)
            if (
                _fingerprint(before) != fingerprint
                or _fingerprint(current) != fingerprint
            ):
                raise FileChanged(f"File changed at {path}.")
            return ManagedEntry(
                content,
                stat.S_IMODE(after.st_mode),
                executable,
                after.st_dev,
                after.st_ino,
                after.st_nlink,
                fingerprint,
            )

    def _expect(self, directory, name, path, observed):
        try:
            current = self._snapshot_at(directory, name, path)
        except FileNotFoundError:
            current = None
        if current != observed:
            raise FileChanged(f"File changed at {path}.")

    @contextmanager
    def _stage(self, directory: int, content: bytes, mode: int):
        name = f".aitm-file-{uuid4().hex}"
        descriptor = os.open(
            name,
            os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
            0o600,
            dir_fd=directory,
        )
        try:
            with os.fdopen(descriptor, "wb") as writer:
                writer.write(content)
                writer.flush()
                os.fchmod(writer.fileno(), mode)
                os.fsync(writer.fileno())
            yield name
        finally:
            with suppress(FileNotFoundError):
                os.unlink(name, dir_fd=directory)

    def publish(
        self,
        path: Path,
        content: bytes,
        mode: int,
        *,
        observed: ManagedEntry | None,
        private: bool = False,
    ) -> None:
        root, relative = self._parts(path)
        with self._parent(
            root, relative, create=True, directory_mode=0o700 if private else 0o777
        ) as (directory, name):
            published = False
            try:
                with self._stage(directory, content, mode) as staged:
                    self._expect(directory, name, path, observed)
                    self._verify_parent(root, relative, directory)
                    if observed is None:
                        os.link(
                            staged,
                            name,
                            src_dir_fd=directory,
                            dst_dir_fd=directory,
                            follow_symlinks=False,
                        )
                    else:
                        os.replace(
                            staged, name, src_dir_fd=directory, dst_dir_fd=directory
                        )
                    published = True
                os.fsync(directory)
            except OSError as error:
                if not published:
                    raise
                raise PublicationUnconfirmed(
                    f"Cannot confirm the publication at {path}."
                ) from error

    def stage_directory(self, parent: Path, prefix: str) -> Path:
        path = parent / f"{prefix}{uuid4().hex}"
        root, relative = self._parts(path)
        with self._parent(
            root,
            relative,
            create=True,
            directory_mode=0o700,
        ) as (directory, name):
            self._verify_parent(root, relative, directory)
            os.mkdir(name, 0o700, dir_fd=directory)
        return path

    def backup(
        self, path: Path, destination: Path, *, observed: ManagedEntry
    ) -> ManagedEntry:
        if path.parent != destination.parent:
            raise ValueError("Managed backup must use the original directory.")
        root, relative = self._parts(path)
        with self._parent(root, relative) as (directory, name):
            self._expect(directory, name, path, observed)
            self._verify_parent(root, relative, directory)
            os.link(
                name,
                destination.name,
                src_dir_fd=directory,
                dst_dir_fd=directory,
                follow_symlinks=False,
            )
            current = self._snapshot_at(directory, name, path)
            saved = self._snapshot_at(directory, destination.name, destination)
            if (
                not current.same_file(observed)
                or not saved.same_file(observed)
                or current.content != observed.content
                or current.mode != observed.mode
            ):
                raise FileChanged(f"File changed at {path}.")
            os.fsync(directory)
            return current


MANAGED_FILES: ManagedFiles = PosixManagedFiles()

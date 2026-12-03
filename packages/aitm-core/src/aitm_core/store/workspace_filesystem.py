"""Confined filesystem operations for Core workspaces."""

import errno
import os
import stat
import sys
from contextlib import ExitStack, contextmanager, suppress
from pathlib import Path, PurePosixPath
from typing import Protocol
from uuid import uuid4

from aitm_core.models.operations import repository_path


class BindingConflict(ValueError):
    """The binding is occupied, stale or tied to other worktree bytes."""


class NotRegularFile(OSError):
    """A contained path is present but does not identify a regular file."""


class ChangedFile(OSError):
    """A contained path changed during a stable read."""


class WorkspaceFilesystem(Protocol):
    def read(self, root: Path, path: str) -> bytes | None: ...

    def read_stable(self, root: Path, path: str) -> tuple[bytes, bool]: ...

    def materialize(
        self,
        root: Path,
        path: str,
        data: bytes,
        mode: int = 0o644,
        *,
        observed: bytes | None = None,
    ) -> None: ...

    def list_files(self, root: Path, prefix: str) -> tuple[str, ...]: ...

    def has_entry(self, root: Path, path: str) -> bool: ...

    def stage_claim(self, root: Path, path: str, data: bytes) -> None: ...

    def finish_claim(
        self, root: Path, path: str, completed: str, observed: bytes
    ) -> None: ...

    def list_binding_records(self, root: Path) -> tuple[str, ...]: ...


class PosixWorkspaceFilesystem:
    @staticmethod
    def _path_parts(path: str) -> tuple[str, ...]:
        return PurePosixPath(repository_path(path)).parts

    @contextmanager
    def _parent(
        self,
        root: Path,
        path: str,
        *,
        create: bool = False,
        directory_mode: int = 0o777,
    ):
        if sys.platform not in {"darwin", "linux"}:
            raise OSError(errno.ENOTSUP, "Confined workspace IO is unavailable")
        parts = self._path_parts(path)
        flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_DIRECTORY
        with ExitStack() as stack:
            area = os.open(root, flags)
            stack.callback(os.close, area)
            for part in parts[:-1]:
                if create:
                    with suppress(FileExistsError):
                        os.mkdir(part, directory_mode, dir_fd=area)
                area = os.open(part, flags, dir_fd=area)
                stack.callback(os.close, area)
            yield area, parts[-1]

    def _read_at(
        self, directory: int, name: str, *, stable: bool = False
    ) -> tuple[bytes, bool]:
        descriptor = os.open(
            name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=directory
        )
        with os.fdopen(descriptor, "rb") as stream:
            before = os.fstat(stream.fileno())
            if not stat.S_ISREG(before.st_mode):
                raise NotRegularFile(name)
            data = stream.read()
            if stable:
                after = os.fstat(stream.fileno())
                current = os.stat(name, dir_fd=directory, follow_symlinks=False)
                if _fingerprint(before) != _fingerprint(after) or _fingerprint(
                    after
                ) != _fingerprint(current):
                    raise ChangedFile(name)
            return data, bool(before.st_mode & stat.S_IXUSR)

    def read(self, root: Path, path: str) -> bytes | None:
        try:
            with self._parent(root, path) as (directory, name):
                return self._read_at(directory, name)[0]
        except FileNotFoundError:
            return None
        except NotRegularFile as error:
            raise BindingConflict(f"Expected a regular file at {path}.") from error
        except OSError as error:
            raise BindingConflict(
                f"Cannot read a contained regular file at {path}."
            ) from error

    def read_stable(self, root: Path, path: str) -> tuple[bytes, bool]:
        with self._parent(root, path) as (directory, name):
            return self._read_at(directory, name, stable=True)

    @contextmanager
    def _staged(self, parent: int, data: bytes, mode: int):
        temporary = f".aitm-bind-{uuid4().hex}"
        descriptor = os.open(
            temporary,
            os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
            mode,
            dir_fd=parent,
        )
        try:
            with os.fdopen(descriptor, "wb") as stream:
                stream.write(data)
                stream.flush()
                os.fsync(stream.fileno())
            yield temporary
        finally:
            with suppress(FileNotFoundError):
                os.unlink(temporary, dir_fd=parent)

    def materialize(
        self,
        root: Path,
        path: str,
        data: bytes,
        mode: int = 0o644,
        *,
        observed: bytes | None = None,
    ) -> None:
        if self.read(root, path) == data:
            return
        with self._parent(root, path, create=True) as (parent, name):
            with self._staged(parent, data, mode) as temporary:
                if observed is not None:
                    self._replace(root, parent, temporary, name, path, observed)
                else:
                    self._verify_parent(root, path, parent)
                    try:
                        os.link(
                            temporary,
                            name,
                            src_dir_fd=parent,
                            dst_dir_fd=parent,
                            follow_symlinks=False,
                        )
                    except FileExistsError as error:
                        raise BindingConflict(
                            f"Existing workspace bytes differ at {path}."
                        ) from error

    def has_entry(self, root: Path, path: str) -> bool:
        try:
            with self._parent(root, path) as (directory, name):
                os.stat(name, dir_fd=directory, follow_symlinks=False)
        except FileNotFoundError:
            return False
        return True

    def stage_claim(self, root: Path, path: str, data: bytes) -> None:
        self.materialize(root, path, data, 0o600)
        with self._parent(root, path) as (parent, _):
            os.fsync(parent)

    def finish_claim(
        self, root: Path, path: str, completed: str, observed: bytes
    ) -> None:
        """Publish the completed name before removing the pending name under lock."""
        if self._path_parts(completed) != (completed,):
            raise ValueError("Expected a completion filename.")
        with self._parent(root, path) as (parent, pending):
            if pending == completed:
                raise ValueError("Expected distinct pending and completed names.")
            self._check_claim(parent, pending, observed)
            # Publish the observed bytes independently of the mutable pending name.
            with self._staged(parent, observed, 0o600) as temporary:
                self._verify_parent(root, path, parent)
                try:
                    os.link(
                        temporary,
                        completed,
                        src_dir_fd=parent,
                        dst_dir_fd=parent,
                        follow_symlinks=False,
                    )
                except FileExistsError:
                    pass
            self._check_claim(parent, completed, observed)
            # A restart may see both names if cleanup was interrupted.
            os.fsync(parent)
            self._check_claim(parent, pending, observed)
            self._verify_parent(root, path, parent)
            os.unlink(pending, dir_fd=parent)
            os.fsync(parent)

    def _check_claim(self, parent: int, name: str, expected: bytes) -> None:
        try:
            data, _ = self._read_at(parent, name, stable=True)
        except (FileNotFoundError, NotRegularFile, ChangedFile) as error:
            raise BindingConflict(f"Existing claim bytes differ at {name}.") from error
        if data != expected:
            raise BindingConflict(f"Existing claim bytes differ at {name}.")

    def list_binding_records(self, root: Path) -> tuple[str, ...]:
        try:
            with self._parent(root, ".aitm-binding-scan") as (directory, _):
                with os.scandir(directory) as entries:
                    return tuple(
                        sorted(
                            entry.name
                            for entry in entries
                            if entry.name.endswith(".json")
                        )
                    )
        except FileNotFoundError:
            return ()

    def _verify_parent(self, root: Path, path: str, parent: int) -> None:
        try:
            with self._parent(root, path) as (current, _):
                same = os.path.samestat(os.fstat(parent), os.fstat(current))
        except OSError as error:
            raise BindingConflict(f"Workspace parent changed at {path}.") from error
        if not same:
            raise BindingConflict(f"Workspace parent changed at {path}.")

    def _replace(
        self,
        root: Path,
        parent: int,
        temporary: str,
        name: str,
        path: str,
        observed: bytes,
    ) -> None:
        try:
            current, _ = self._read_at(parent, name, stable=True)
        except OSError as error:
            raise BindingConflict(
                f"Existing workspace bytes differ at {path}."
            ) from error
        if current != observed:
            raise BindingConflict(f"Existing workspace bytes differ at {path}.")
        self._verify_parent(root, path, parent)
        os.replace(temporary, name, src_dir_fd=parent, dst_dir_fd=parent)

    def _visit(self, directory: int, relative: str):
        with os.scandir(directory) as entries:
            children = sorted(
                (entry.name, entry.is_dir(follow_symlinks=False)) for entry in entries
            )
        for name, is_directory in children:
            path = f"{relative}/{name}"
            if is_directory:
                child = os.open(
                    name, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=directory
                )
                try:
                    yield from self._visit(child, path)
                finally:
                    os.close(child)
            else:
                yield path

    def list_files(self, root: Path, prefix: str) -> tuple[str, ...]:
        try:
            with self._parent(root, f"{prefix}/.aitm-scan") as (directory, _):
                return tuple(self._visit(directory, prefix))
        except FileNotFoundError:
            return ()
        except OSError as error:
            raise BindingConflict(
                "Cannot inspect the contained authored scope."
            ) from error


def _fingerprint(row: os.stat_result) -> tuple:
    return (
        row.st_dev,
        row.st_ino,
        row.st_mode,
        row.st_size,
        row.st_mtime_ns,
        row.st_ctime_ns,
    )

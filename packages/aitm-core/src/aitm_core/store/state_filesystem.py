"""Own filesystem access for selected clone-state locks and durable records."""

import os
from collections.abc import Iterator
from contextlib import AbstractContextManager, contextmanager
from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import Protocol


class StateLockUnavailable(OSError):
    """The host has no supported advisory locking primitive."""


class StateFilesystem(Protocol):
    def lock(self, path: Path) -> AbstractContextManager[None]: ...

    def exists(self, path: Path) -> bool: ...

    def read(self, path: Path) -> bytes: ...

    def replace(self, path: Path, content: bytes) -> None: ...

    def append(self, path: Path, content: bytes) -> None: ...

    def create(self, path: Path, content: bytes) -> None: ...


class PosixStateFilesystem:
    @contextmanager
    def lock(self, path: Path) -> Iterator[None]:
        try:
            import fcntl
        except ImportError as error:
            raise StateLockUnavailable(
                "POSIX advisory locking is unavailable."
            ) from error
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a+b") as lock:
            fcntl.flock(lock.fileno(), fcntl.LOCK_EX)
            yield

    def exists(self, path: Path) -> bool:
        return path.exists()

    def read(self, path: Path) -> bytes:
        return path.read_bytes()

    @contextmanager
    def _stage(self, path: Path, content: bytes) -> Iterator[Path]:
        with NamedTemporaryFile(dir=path.parent, delete=False) as writer:
            temporary = Path(writer.name)
            try:
                writer.write(content)
                writer.flush()
                os.fsync(writer.fileno())
                yield temporary
            finally:
                temporary.unlink(missing_ok=True)

    def _sync_directory(self, path: Path) -> None:
        directory = os.open(path, os.O_RDONLY)
        try:
            os.fsync(directory)
        finally:
            os.close(directory)

    def replace(self, path: Path, content: bytes) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        with self._stage(path, content) as temporary:
            os.replace(temporary, path)
        self._sync_directory(path.parent)

    def append(self, path: Path, content: bytes) -> None:
        """Durably append bytes while the caller holds the clone lock."""
        path.parent.mkdir(parents=True, exist_ok=True)
        new = not path.exists()
        with path.open("ab") as writer:
            writer.write(content)
            writer.flush()
            os.fsync(writer.fileno())
        if new:
            self._sync_directory(path.parent)

    def create(self, path: Path, content: bytes) -> None:
        """Publish bytes without replacing an existing file, including a symlink."""
        with self._stage(path, content) as temporary:
            try:
                os.link(temporary, path)
            except FileExistsError:
                if (
                    path.is_symlink()
                    or not path.is_file()
                    or self.read(path) != content
                ):
                    raise
        self._sync_directory(path.parent)


STATE_FILESYSTEM: StateFilesystem = PosixStateFilesystem()

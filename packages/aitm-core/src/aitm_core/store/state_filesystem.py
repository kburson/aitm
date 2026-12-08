"""Own filesystem access for selected clone-state locks and durable records."""

import os
import stat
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

    def read_input_text(self, path: Path) -> str: ...

    def read_utf8(self, path: Path) -> str: ...

    def read_regular_nonsymlink(self, path: Path) -> bytes | None: ...

    def replace(self, path: Path, content: bytes) -> None: ...

    def create_directory(self, path: Path) -> None: ...

    def ensure_directory(self, path: Path, *, mode: int = 0o777) -> None: ...

    def remove(self, path: Path, *, missing_ok: bool = False) -> None: ...

    def append(self, path: Path, content: bytes) -> None: ...

    def create(self, path: Path, content: bytes) -> None: ...


class PosixStateFilesystem:
    @contextmanager
    def lock(self, path: Path) -> Iterator[None]:
        flock, exclusive = self._advisory_lock()
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a+b") as lock:
            flock(lock.fileno(), exclusive)
            yield

    @contextmanager
    def lock_at(self, name: str, directory: int) -> Iterator[None]:
        """Acquire the same advisory lock through a pinned parent."""
        flock, exclusive = self._advisory_lock()
        descriptor = os.open(
            name,
            os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW | os.O_NONBLOCK,
            0o600,
            dir_fd=directory,
        )
        try:
            opened = os.fstat(descriptor)
            if not stat.S_ISREG(opened.st_mode) or opened.st_nlink != 1:
                raise StateLockUnavailable(
                    "Expected a private regular advisory lock file."
                )
            flock(descriptor, exclusive)
            observed = os.stat(name, dir_fd=directory, follow_symlinks=False)
            if not os.path.samestat(opened, observed) or observed.st_nlink != 1:
                raise StateLockUnavailable("The advisory lock file changed.")
            yield
        finally:
            os.close(descriptor)

    @staticmethod
    def _advisory_lock():
        try:
            import fcntl
        except ImportError as error:
            raise StateLockUnavailable(
                "POSIX advisory locking is unavailable."
            ) from error
        return fcntl.flock, fcntl.LOCK_EX

    def exists(self, path: Path) -> bool:
        return path.exists()

    def read(self, path: Path) -> bytes:
        return path.read_bytes()

    def read_input_text(self, path: Path) -> str:
        """Read input with the default encoding and universal newline handling."""
        return path.read_text()

    def read_utf8(self, path: Path) -> str:
        return path.read_text(encoding="utf-8")

    def read_regular_nonsymlink(self, path: Path) -> bytes | None:
        """Read a regular file only after the existing leaf checks."""
        if path.is_file() and not path.is_symlink():
            return self.read(path)
        return None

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

    def create_directory(self, path: Path) -> None:
        """Reserve the named recovery directory without reusing an old export."""
        path.mkdir(parents=True, exist_ok=False)
        self._sync_directory(path.parent)

    def ensure_directory(self, path: Path, *, mode: int = 0o777) -> None:
        """Provision a directory with an existing parent, leaving its mode on retry."""
        path.mkdir(mode=mode, exist_ok=True)

    def remove(self, path: Path, *, missing_ok: bool = False) -> None:
        """Retire an acknowledged record and sync its containing directory."""
        try:
            path.unlink()
        except FileNotFoundError:
            if missing_ok:
                return
            raise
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

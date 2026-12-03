"""Confined tracked-file reads and private staging for CI file checks."""

import os
import stat
from collections.abc import Iterator, Sequence
from contextlib import ExitStack, contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory


class FileCheckFilesystem:
    def read_regular(self, root: Path, path: Path) -> bytes:
        self._validate_path(path)
        with self._directory(root, path) as parent:
            before = self._regular_info(parent, path.name)
            fd = os.open(
                path.name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=parent
            )
            with os.fdopen(fd, "rb") as stream:
                self._check_observation(before, os.fstat(fd))
                raw = stream.read(before.st_size + 1)
                self._check_observation(before, os.fstat(fd))
            self._check_observation(before, self._regular_info(parent, path.name))
            if len(raw) != before.st_size:
                raise OSError("tracked file changed during read")
            return raw

    def require_regular(self, root: Path, path: Path) -> None:
        self._validate_path(path)
        with self._directory(root, path) as parent:
            self._regular_info(parent, path.name)

    @staticmethod
    def _validate_path(path: Path) -> None:
        if path.is_absolute() or not path.parts or ".." in path.parts:
            raise OSError("expected a confined tracked path")

    @contextmanager
    def _directory(self, root: Path, path: Path) -> Iterator[int]:
        if not (
            os.open in os.supports_dir_fd
            and os.stat in os.supports_dir_fd
            and os.stat in os.supports_follow_symlinks
            and os.listdir in os.supports_fd
            and all(
                hasattr(os, flag)
                for flag in ("O_DIRECTORY", "O_NOFOLLOW", "O_NONBLOCK")
            )
        ):
            raise OSError("confined tracked-file reads are unsupported on this host")
        with ExitStack() as cleanup:
            flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
            fd = os.open(root, flags)
            cleanup.callback(os.close, fd)
            root_fd = fd
            guards = []
            for name in path.parts[:-1]:
                self._require_exact(fd, name)
                child = os.open(name, flags, dir_fd=fd)
                cleanup.callback(os.close, child)
                guards.append((fd, name, child))
                fd = child
            yield fd
            for parent, name, child in reversed(guards):
                current = os.stat(name, dir_fd=parent, follow_symlinks=False)
                if not os.path.samestat(current, os.fstat(child)):
                    raise OSError("tracked directory changed during read")
            if not os.path.samestat(
                root.stat(follow_symlinks=False), os.fstat(root_fd)
            ):
                raise OSError("tracked root changed during read")

    @staticmethod
    def _require_exact(fd: int, name: str) -> None:
        if name not in os.listdir(fd):
            raise OSError("expected a regular tracked file")

    def _regular_info(self, fd: int, name: str) -> os.stat_result:
        self._require_exact(fd, name)
        info = os.stat(name, dir_fd=fd, follow_symlinks=False)
        if not stat.S_ISREG(info.st_mode):
            raise OSError("expected a regular tracked file")
        return info

    @staticmethod
    def _check_observation(before: os.stat_result, after: os.stat_result) -> None:
        if not os.path.samestat(before, after) or (
            before.st_mode,
            before.st_size,
            before.st_mtime_ns,
            before.st_ctime_ns,
        ) != (after.st_mode, after.st_size, after.st_mtime_ns, after.st_ctime_ns):
            raise OSError("tracked file changed during read")

    @contextmanager
    def markdown_workspace(self, root: Path, files: Sequence[Path]) -> Iterator[Path]:
        """Expose the sandbox only after every tracked input has been copied."""
        with TemporaryDirectory(prefix="aitm-markdown-") as directory:
            workspace = Path(directory)
            for path in files:
                raw = self.read_regular(root, path)
                copied = workspace / path
                copied.parent.mkdir(parents=True, exist_ok=True)
                with copied.open("xb") as stream:
                    stream.write(raw)
            yield workspace

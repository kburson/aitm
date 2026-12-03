"""Host-selected reads for explicitly supplied portable effort inputs."""

import os
import stat
import sys
from pathlib import Path
from typing import Protocol


class EffortFilesystem(Protocol):
    def read_bounded(self, path: Path, limit: int) -> bytes: ...


class LegacyExportFilesystem(Protocol):
    def load_bytes(self, path: Path) -> bytes: ...


class PortableEffortFilesystem:
    def load_bytes(self, path: Path) -> bytes:
        """Read a caller-approved file with ordinary host path semantics."""
        return path.read_bytes()

    def read_bounded(self, path: Path, limit: int) -> bytes:
        with path.open("rb") as stream:
            return stream.read(limit)


class WindowsEffortFilesystem:
    """Read a stable, exactly named regular file on a local Windows drive."""

    @staticmethod
    def _file_state(info: os.stat_result) -> tuple[int, ...]:
        return (
            info.st_dev,
            info.st_ino,
            stat.S_IFMT(info.st_mode),
            info.st_size,
            info.st_mtime_ns,
        )

    def _observe(
        self, path: Path
    ) -> tuple[tuple[tuple[int, int], ...], tuple[int, ...]]:
        directory = Path(path.anchor)
        ancestry = []
        for name in path.parts[1:]:
            info = directory.lstat()
            if (
                not info.st_ino
                or not stat.S_ISDIR(info.st_mode)
                or info.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT
                or name not in os.listdir(directory)
            ):
                raise OSError("Expected an exact Windows effort input path")
            ancestry.append((info.st_dev, info.st_ino))
            directory /= name
        info = directory.lstat()
        if (
            not info.st_ino
            or not stat.S_ISREG(info.st_mode)
            or info.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT
        ):
            raise OSError("Expected a regular Windows effort input file")
        return tuple(ancestry), self._file_state(info)

    def read_bounded(self, path: Path, limit: int) -> bytes:
        parts = path.parts[1:] if path.anchor else path.parts
        if (path.anchor and not path.is_absolute()) or any(
            part == ".." or ":" in part for part in parts
        ):
            raise OSError("Expected a canonical Windows effort input path")
        path = path.absolute()
        if len(path.drive) != 2 or not path.drive.endswith(":"):
            raise OSError("Expected a local Windows effort input drive")
        before = self._observe(path)
        with path.open("rb") as stream:
            if self._file_state(os.fstat(stream.fileno())) != before[1]:
                raise OSError("Windows effort input changed before read")
            raw = stream.read(limit)
            if self._file_state(os.fstat(stream.fileno())) != before[1]:
                raise OSError("Windows effort input changed during read")
        if self._observe(path) != before:
            raise OSError("Windows effort input path changed during read")
        return raw


def select_effort_filesystem() -> EffortFilesystem:
    if sys.platform == "win32":
        return WindowsEffortFilesystem()
    return PortableEffortFilesystem()

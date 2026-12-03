"""Descriptor-relative directory observations for native transcript discovery."""

import os
from collections.abc import Iterator
from contextlib import AbstractContextManager, contextmanager
from dataclasses import dataclass
from typing import Protocol

_DIRECTORY_FLAGS = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW


def _entry_name(name: str) -> str:
    if name in ("", ".", "..") or "/" in name or "\0" in name:
        raise OSError("Expected a single native directory entry name")
    return name


@dataclass(frozen=True, slots=True)
class TranscriptDirectoryEntry:
    _native: os.DirEntry[str]

    @property
    def name(self) -> str:
        return self._native.name

    def info(self) -> os.stat_result:
        return self._native.stat(follow_symlinks=False)

    def is_directory(self) -> bool:
        return self._native.is_dir(follow_symlinks=False)

    def is_file(self) -> bool:
        return self._native.is_file(follow_symlinks=False)


class TranscriptDirectory(Protocol):
    def open_anchor(self, anchor: str) -> int: ...

    def open_child(self, directory: int, name: str) -> int: ...

    def close(self, descriptor: int) -> None: ...

    def descriptor_info(self, descriptor: int) -> os.stat_result: ...

    def entry_info(self, directory: int, name: str) -> os.stat_result: ...

    def scan(
        self, directory: int
    ) -> AbstractContextManager[Iterator[TranscriptDirectoryEntry]]: ...


class PosixTranscriptDirectory:
    """Observe exact native names and open each directory without following links."""

    @staticmethod
    def open_anchor(anchor: str) -> int:
        if anchor not in ("/", "//"):
            raise OSError("Expected a native directory root")
        return os.open(anchor, _DIRECTORY_FLAGS)

    @staticmethod
    def open_child(directory: int, name: str) -> int:
        return os.open(_entry_name(name), _DIRECTORY_FLAGS, dir_fd=directory)

    @staticmethod
    def close(descriptor: int) -> None:
        os.close(descriptor)

    @staticmethod
    def descriptor_info(descriptor: int) -> os.stat_result:
        return os.fstat(descriptor)

    @staticmethod
    def entry_info(directory: int, name: str) -> os.stat_result:
        return os.stat(_entry_name(name), dir_fd=directory, follow_symlinks=False)

    @staticmethod
    @contextmanager
    def scan(directory: int) -> Iterator[Iterator[TranscriptDirectoryEntry]]:
        with os.scandir(directory) as entries:
            yield (TranscriptDirectoryEntry(entry) for entry in entries)


transcript_directory: TranscriptDirectory = PosixTranscriptDirectory()

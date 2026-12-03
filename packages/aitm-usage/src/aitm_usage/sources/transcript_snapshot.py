"""Own descriptor-relative opening and reads for native transcript snapshots."""

import os
from typing import BinaryIO, Protocol

from .transcript_directory import _entry_name, transcript_directory

_FILE_FLAGS = os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW


class TranscriptSnapshotFilesystem(Protocol):
    def open_file(self, directory: int, name: str) -> BinaryIO: ...

    def descriptor_info(self, stream: BinaryIO) -> os.stat_result: ...

    def read_at(self, stream: BinaryIO, size: int, offset: int) -> bytes: ...


class PosixTranscriptSnapshotFilesystem:
    @staticmethod
    def open_file(directory: int, name: str) -> BinaryIO:
        descriptor = os.open(_entry_name(name), _FILE_FLAGS, dir_fd=directory)
        return os.fdopen(descriptor, "rb")

    @staticmethod
    def descriptor_info(stream: BinaryIO) -> os.stat_result:
        return transcript_directory.descriptor_info(stream.fileno())

    @staticmethod
    def read_at(stream: BinaryIO, size: int, offset: int) -> bytes:
        # Bypass the buffered stream without changing its logical read position.
        return os.pread(stream.fileno(), size, offset)


transcript_snapshot: TranscriptSnapshotFilesystem = PosixTranscriptSnapshotFilesystem()

"""Own native directories and retained capture bytes for verification runs."""

from os import fsync
from pathlib import Path


class VerificationRunFilesystem:
    def ensure_runs(self, path: Path) -> None:
        path.mkdir(parents=True, exist_ok=True, mode=0o700)

    def create_run(self, path: Path) -> None:
        path.mkdir(mode=0o700)

    def retain_manifest(self, path: Path, content: bytes) -> None:
        with path.open("xb") as output:
            output.write(content)
            output.flush()
            fsync(output.fileno())


RUN_FILESYSTEM = VerificationRunFilesystem()

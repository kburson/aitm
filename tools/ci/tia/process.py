"""Launch uv cache discovery and locked preparation for a frozen TIA project."""

import subprocess
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from shutil import which


@dataclass(frozen=True, slots=True)
class UvRuntime:
    executable: Path

    @classmethod
    def installed(cls) -> "UvRuntime | None":
        selected = which("uv")
        return cls(Path(selected).absolute()) if selected is not None else None

    def cache_directory(
        self, root: Path, *, environment: Mapping[str, str]
    ) -> subprocess.CompletedProcess[bytes]:
        return self._invoke(["cache", "dir", "--no-config"], root, environment)

    def prepare_locked(
        self,
        root: Path,
        project: Path,
        python: str,
        *,
        environment: Mapping[str, str],
    ) -> subprocess.CompletedProcess[bytes]:
        return self._invoke(
            [
                "sync",
                "--no-config",
                "--locked",
                "--python",
                python,
                "--project",
                str(project),
            ],
            root,
            environment,
        )

    def _invoke(
        self, arguments: list[str], root: Path, environment: Mapping[str, str]
    ) -> subprocess.CompletedProcess[bytes]:
        return subprocess.run(
            [str(self.executable), *arguments],
            cwd=root,
            env=environment,
            capture_output=True,
            check=False,
        )

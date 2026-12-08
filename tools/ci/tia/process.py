"""Launch uv cache discovery and locked preparation for TIA and CI workspaces."""

import subprocess
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from shutil import which


@dataclass(frozen=True, slots=True)
class UvRuntime:
    executable: Path | str = "uv"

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

    def sync_locked_workspace(
        self,
        root: Path,
        project: Path,
        python: str,
        *,
        environment: Mapping[str, str],
    ) -> None:
        """Sync using workspace config and inherited output, with child PATH lookup."""
        subprocess.run(
            [
                str(self.executable),
                "sync",
                "--locked",
                "--python",
                python,
                "--project",
                str(project),
            ],
            cwd=root,
            env=environment,
            check=True,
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

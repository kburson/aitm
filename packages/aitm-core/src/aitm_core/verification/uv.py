"""Expose the installed uv CLI and isolated locked synchronization."""

import os
from dataclasses import dataclass
from pathlib import Path
from shutil import which
from tempfile import TemporaryDirectory
from typing import Protocol

from aitm_core.verification.cache_filesystem import (
    CACHE_FILESYSTEM,
    ProvisionUnavailable,
)
from aitm_core.verification.process import (
    NativeVerificationProcess,
    ProcessLaunch,
    VerificationProcess,
)


@dataclass(frozen=True, slots=True)
class InstalledUv:
    path: Path
    version: str


class UvInstaller(Protocol):
    def installed(self) -> InstalledUv: ...

    def prepare_locked(
        self,
        installer: Path,
        python: Path,
        project: Path,
        environment: Path,
        scratch: Path,
        *,
        offline: bool,
    ) -> None: ...


class NativeUvInstaller:
    """Run only the selected CLI with bounded logs and no ambient uv settings."""

    def __init__(
        self,
        *,
        version_process: VerificationProcess | None = None,
        sync_process: VerificationProcess | None = None,
    ):
        self._version_process = version_process or NativeVerificationProcess(
            timeout=10, stream_limit=4096
        )
        self._sync_process = sync_process or NativeVerificationProcess(
            timeout=300, stream_limit=4 * 1024 * 1024
        )

    def installed(self) -> InstalledUv:
        selected = which("uv")
        if selected is None:
            raise ProvisionUnavailable("The installed uv tool is unavailable.")
        installer = Path(selected).resolve(strict=True)
        with TemporaryDirectory(prefix="aitm-uv-version-") as directory:
            scratch = Path(directory).resolve(strict=True)
            stdout = self._run(
                self._version_process,
                ProcessLaunch(
                    (str(installer), "--version"), scratch, self._environment(scratch)
                ),
                scratch,
                "The installed uv version query failed",
            )
            version = CACHE_FILESYSTEM.read(stdout).decode("utf-8").strip()
        if not version.startswith("uv ") or not version[3:].strip() or "\n" in version:
            raise ProvisionUnavailable(
                "The installed uv tool did not identify its version."
            )
        return InstalledUv(installer, version)

    def prepare_locked(
        self,
        installer: Path,
        python: Path,
        project: Path,
        environment: Path,
        scratch: Path,
        *,
        offline: bool,
    ) -> None:
        env = self._environment(scratch)
        env["UV_PROJECT_ENVIRONMENT"] = str(environment)
        launch = ProcessLaunch(
            (
                str(installer),
                "--no-config",
                "sync",
                "--locked",
                "--no-build",
                "--no-install-workspace",
                "--no-editable",
                "--no-python-downloads",
                "--link-mode",
                "copy",
                "--python",
                str(python),
                *(("--offline",) if offline else ()),
            ),
            project,
            env,
        )
        mode = "offline" if offline else "online"
        with TemporaryDirectory(prefix="aitm-uv-sync-", dir=scratch) as directory:
            self._run(
                self._sync_process,
                launch,
                Path(directory),
                f"Locked uv provisioning failed for the captured dependencies ({mode})",
            )

    @staticmethod
    def _environment(scratch: Path) -> dict[str, str]:
        return {
            "PATH": os.defpath,
            "HOME": str(scratch),
            "XDG_CONFIG_HOME": str(scratch),
            "TMPDIR": str(scratch),
            "UV_CACHE_DIR": str(scratch / "uv-cache"),
        }

    @staticmethod
    def _run(
        process: VerificationProcess, launch: ProcessLaunch, logs: Path, operation: str
    ) -> Path:
        stdout = logs / "stdout"
        running = process.start(launch, stdout, logs / "stderr")
        result = running() if callable(running) else running.finish()
        if result.failure is not None:
            raise ProvisionUnavailable(f"{operation}: {result.failure}.")
        if result.returncode:
            raise ProvisionUnavailable(f"{operation}: exit {result.returncode}.")
        return stdout


UV_INSTALLER: UvInstaller = NativeUvInstaller()

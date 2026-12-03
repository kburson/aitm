"""Native process boundary for installed Usage probes and portable service owners."""

import os
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

ISOLATED_ENVIRONMENT = {"LC_ALL": "C", "PATH": "/usr/bin:/bin"}
_OWNER_ENTRY = """
import sys
sys.path.insert(0, sys.argv.pop(1))
from aitm_usage.supervisor import _own_child
_own_child(sys.argv[1], sys.argv[2], int(sys.argv[3]))
"""


@dataclass(frozen=True, slots=True)
class ProbeResult:
    returncode: int
    stdout: str


class LaunchedChild(Protocol):
    @property
    def pid(self) -> int: ...

    def poll(self) -> int | None: ...
    def terminate(self) -> None: ...
    def wait(self, timeout: float | None = None) -> int: ...
    def kill(self) -> None: ...


class UsageLauncher(Protocol):
    def probe_python(
        self, python: Path, args: tuple[str, ...], timeout: float
    ) -> ProbeResult: ...

    def probe_console(self, executable: Path, timeout: float) -> ProbeResult: ...

    def start_owner(self, directory: Path, label: str, lease: int) -> LaunchedChild: ...

    def start_child(self, arguments: tuple[str, ...]) -> LaunchedChild: ...

    def stop_child(self, child: LaunchedChild, timeout: float) -> None: ...


class NativeUsageLauncher:
    @staticmethod
    def _probe(argv: list[str], timeout: float) -> ProbeResult:
        result = subprocess.run(
            argv,
            env=ISOLATED_ENVIRONMENT,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        return ProbeResult(result.returncode, result.stdout)

    def probe_python(
        self, python: Path, args: tuple[str, ...], timeout: float
    ) -> ProbeResult:
        return self._probe([str(python), "-I", "-S", "-B", *args], timeout)

    def probe_console(self, executable: Path, timeout: float) -> ProbeResult:
        return self._probe([str(executable), "--version"], timeout)

    def start_owner(self, directory: Path, label: str, lease: int) -> LaunchedChild:
        if os.name != "posix":
            raise OSError(
                "The portable service owner requires POSIX descriptor inheritance"
            )
        return subprocess.Popen(
            [
                sys.executable,
                "-I",
                "-c",
                _OWNER_ENTRY,
                str(Path(__file__).resolve().parents[1]),
                str(directory),
                label,
                str(lease),
            ],
            env=ISOLATED_ENVIRONMENT,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            start_new_session=True,
            pass_fds=(lease,),
        )

    def start_child(self, arguments: tuple[str, ...]) -> LaunchedChild:
        return subprocess.Popen(
            arguments, env=ISOLATED_ENVIRONMENT, stdin=subprocess.DEVNULL
        )

    def stop_child(self, child: LaunchedChild, timeout: float) -> None:
        if child.poll() is not None:
            return
        child.terminate()
        try:
            child.wait(timeout=timeout)
        except subprocess.TimeoutExpired:
            child.kill()
            child.wait()


USAGE_LAUNCHER: UsageLauncher = NativeUsageLauncher()

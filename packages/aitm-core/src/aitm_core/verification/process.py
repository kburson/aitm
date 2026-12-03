"""Own the native child, process group, and bounded verification logs."""

import math
import os
import selectors
import signal
import subprocess
from collections.abc import Callable
from contextlib import ExitStack
from dataclasses import dataclass
from pathlib import Path
from time import monotonic
from typing import BinaryIO, Literal, Protocol

from aitm_core.verification.lanes import ProcessLaunch

type ProcessFailure = Literal["timeout", "output-limit"]


@dataclass(frozen=True, slots=True)
class ProcessResult:
    returncode: int
    failure: ProcessFailure | None = None


class VerificationProcess(Protocol):
    def start(
        self, launch: ProcessLaunch, stdout: Path, stderr: Path
    ) -> Callable[[], ProcessResult]: ...


class NativeVerificationProcess:
    """Start under the admission lock and collect streams after its release."""

    def __init__(self, *, timeout: float = 3600, stream_limit: int = 64 * 1024 * 1024):
        if not math.isfinite(timeout) or timeout <= 0 or stream_limit <= 0:
            raise ValueError("Verification process limits must be positive and finite.")
        self._timeout = timeout
        self._stream_limit = stream_limit

    def start(
        self, launch: ProcessLaunch, stdout: Path, stderr: Path
    ) -> Callable[[], ProcessResult]:
        if os.name != "posix":
            raise OSError("The bounded verification process requires POSIX pipes.")
        if not launch.argv or not Path(launch.argv[0]).is_absolute():
            raise ValueError("Verification requires an explicitly selected executable.")
        with ExitStack() as stack:
            out = stack.enter_context(stdout.open("xb"))
            err = stack.enter_context(stderr.open("xb"))
            deadline = monotonic() + self._timeout
            process = subprocess.Popen(
                launch.argv,
                cwd=launch.cwd,
                env=launch.environment,
                stdin=subprocess.DEVNULL,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                start_new_session=True,
            )
            logs = stack.pop_all()

        def finish() -> ProcessResult:
            with process, logs:
                completed = False
                try:
                    failure = self._capture(process, out, err, deadline)
                    if failure is None:
                        code = process.wait(timeout=max(0, deadline - monotonic()))
                        completed = True
                        return ProcessResult(code)
                except subprocess.TimeoutExpired:
                    failure = "timeout"
                finally:
                    if not completed:
                        try:
                            os.killpg(process.pid, signal.SIGKILL)
                        except ProcessLookupError:
                            pass
                return ProcessResult(process.wait(), failure)

        return finish

    def _capture(
        self,
        process: subprocess.Popen[bytes],
        out: BinaryIO,
        err: BinaryIO,
        deadline: float,
    ) -> ProcessFailure | None:
        streams = (process.stdout, process.stderr)
        with selectors.DefaultSelector() as ready:
            for source, destination in zip(streams, (out, err), strict=True):
                ready.register(source, selectors.EVENT_READ, destination)
            counts = dict.fromkeys(streams, 0)
            while ready.get_map():
                remaining = deadline - monotonic()
                if remaining <= 0:
                    return "timeout"
                for key, _ in ready.select(remaining):
                    budget = self._stream_limit - counts[key.fileobj]
                    chunk = os.read(key.fd, min(65536, budget + 1))
                    if not chunk:
                        ready.unregister(key.fileobj)
                        continue
                    key.data.write(chunk[:budget])
                    if len(chunk) > budget:
                        return "output-limit"
                    counts[key.fileobj] += len(chunk)
        return None

"""Own the native child, process group, and bounded verification logs."""

import ctypes
import math
import os
import selectors
import signal
import subprocess
import sys
from collections.abc import Callable
from contextlib import ExitStack
from dataclasses import dataclass
from pathlib import Path
from time import monotonic, sleep
from typing import BinaryIO, Literal, Protocol, runtime_checkable

from aitm_core.verification.lanes import ProcessLaunch

type ProcessFailure = Literal["timeout", "output-limit"]


@dataclass(frozen=True, slots=True)
class ProcessResult:
    returncode: int
    failure: ProcessFailure | None = None


@runtime_checkable
class RunningVerification(Protocol):
    def finish(self) -> ProcessResult: ...

    def discard(self) -> None: ...


class VerificationProcess(Protocol):
    def start(
        self, launch: ProcessLaunch, stdout: Path, stderr: Path
    ) -> RunningVerification | Callable[[], ProcessResult]: ...


def _exited(pid: int) -> bool:
    # WNOWAIT reserves the leader PID (also its process group ID) until cleanup.
    return os.waitid(os.P_PID, pid, os.WEXITED | os.WNOHANG | os.WNOWAIT) is not None


def _darwin_group_empty(group: int) -> bool:
    # Darwin killpg may raise EPERM for groups containing only zombies. Its
    # process list includes zombies, while getpgid only resolves live members.
    try:
        list_pids = ctypes.CDLL("/usr/lib/libproc.dylib", use_errno=True).proc_listpids
    except (AttributeError, OSError):
        return False
    list_pids.argtypes = (
        ctypes.c_uint32,
        ctypes.c_uint32,
        ctypes.c_void_p,
        ctypes.c_int,
    )
    list_pids.restype = ctypes.c_int
    members = (ctypes.c_int * 256)()
    capacity = ctypes.sizeof(members)
    pid_size = ctypes.sizeof(ctypes.c_int)
    ctypes.set_errno(0)
    size = list_pids(2, group, members, capacity)  # PROC_PGRP_ONLY
    if ctypes.get_errno() or not 0 <= size < capacity or size % pid_size:
        return False
    for pid in members[: size // pid_size]:
        if pid <= 0:
            return False
        try:
            if os.getpgid(pid) == group:
                return False
        except ProcessLookupError:
            continue
        except OSError:
            return False
    return True


class NativeVerificationProcess:
    """Start under the admission lock and collect streams after its release."""

    def __init__(self, *, timeout: float = 3600, stream_limit: int = 64 * 1024 * 1024):
        if not math.isfinite(timeout) or timeout <= 0 or stream_limit <= 0:
            raise ValueError("Verification process limits must be positive and finite.")
        self._timeout = timeout
        self._stream_limit = stream_limit

    def start(
        self, launch: ProcessLaunch, stdout: Path, stderr: Path
    ) -> RunningVerification:
        if (
            os.name != "posix"
            or not hasattr(os, "waitid")
            or not hasattr(os, "WNOWAIT")
        ):
            raise OSError(
                "The bounded verification process requires POSIX pipes and waitid."
            )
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
            stack.callback(process.stdout.close)
            stack.callback(process.stderr.close)
            return _RunningProcess(
                process, stack.pop_all(), out, err, deadline, self._stream_limit
            )


class _RunningProcess:
    def __init__(
        self,
        process: subprocess.Popen[bytes],
        resources: ExitStack,
        out: BinaryIO,
        err: BinaryIO,
        deadline: float,
        stream_limit: int,
    ):
        self._process = process
        self._resources = resources
        self._out = out
        self._err = err
        self._deadline = deadline
        self._stream_limit = stream_limit
        self._closed = False

    def finish(self) -> ProcessResult:
        if self._closed:
            raise ValueError("The verification process has already closed.")
        try:
            failure = self._capture()
            if failure is None and not self._await_exit():
                failure = "timeout"
        finally:
            self.discard()
        return ProcessResult(self._process.returncode, failure)

    def _await_exit(self) -> bool:
        while not _exited(self._process.pid):
            remaining = self._deadline - monotonic()
            if remaining <= 0:
                return False
            sleep(min(0.01, remaining))
        return True

    def _signal_group(self) -> None:
        pid = self._process.pid
        # Do not address a group if we have lost the waitable leader.
        _exited(pid)
        try:
            os.killpg(pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        except PermissionError:
            if sys.platform != "darwin" or not _darwin_group_empty(pid):
                self._process.kill()
                raise

    def discard(self) -> None:
        if self._closed:
            return
        self._closed = True
        with self._resources:
            try:
                self._signal_group()
            finally:
                try:
                    self._process.wait(timeout=5)
                except subprocess.TimeoutExpired as error:
                    raise OSError("Could not reap the verification child.") from error

    def _capture(self) -> ProcessFailure | None:
        streams = (self._process.stdout, self._process.stderr)
        with selectors.DefaultSelector() as ready:
            for source, destination in zip(
                streams, (self._out, self._err), strict=True
            ):
                ready.register(source, selectors.EVENT_READ, destination)
            counts = dict.fromkeys(streams, 0)
            while ready.get_map():
                remaining = self._deadline - monotonic()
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

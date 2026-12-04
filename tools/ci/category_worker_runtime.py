"""Supervise the selected Python workers for a category sweep."""

import os
import signal
import subprocess
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol


@dataclass(frozen=True, slots=True)
class WorkerInvocation:
    log: Path
    arguments: tuple[str, ...]


class WorkerSupervisor(Protocol):
    def run(
        self,
        workers: Sequence[WorkerInvocation],
        *,
        cwd: Path,
        environment: Mapping[str, str],
    ) -> tuple[Path, ...]: ...


@dataclass(frozen=True, slots=True)
class NativeWorkerSupervisor:
    executable: str

    def run(
        self,
        workers: Sequence[WorkerInvocation],
        *,
        cwd: Path,
        environment: Mapping[str, str],
    ) -> tuple[Path, ...]:
        processes = []
        original = signal.signal(signal.SIGINT, signal.default_int_handler)
        try:
            for worker in workers:
                with worker.log.open("wb") as out:
                    process = subprocess.Popen(
                        (self.executable, *worker.arguments),
                        cwd=cwd,
                        env=environment,
                        stdout=out,
                        stderr=subprocess.STDOUT,
                        start_new_session=True,
                    )
                    processes.append((worker.log, process))
            return tuple(log for log, process in processes if process.wait())
        finally:
            for _, process in processes:
                if process.poll() is None:
                    os.killpg(process.pid, signal.SIGKILL)
                    process.wait()
            signal.signal(signal.SIGINT, original)

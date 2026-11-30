"""Deterministic qualification helpers for the real shared Git boundary."""

import json
import os
import random
import subprocess
from collections.abc import Callable, Iterator, Sequence
from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import asdict, dataclass, field, replace
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Event
from unittest.mock import patch

from aitm_core.graduation import GraduationService
from aitm_core.machine.actions import ActionAdapter, ActionOutcome, ActionRequest
from aitm_core.services import ServicePorts
from aitm_core.store.objects import GitCommandError, Repository
from aitm_core.store.publication import Publisher
from aitm_core.store.validation import ForwardRepairVerifier
from tests.support.c07 import PLANNING

_BRANCH = PLANNING.removeprefix("refs/heads/")
_WAIT_SECONDS = 5
_GIT_CONFIG = (
    "-c",
    "user.name=AITM Fixture",
    "-c",
    "user.email=fixture@example.invalid",
    "-c",
    "commit.gpgSign=false",
    "-c",
    "core.hooksPath=/dev/null",
)


@dataclass(frozen=True)
class CommandObservation:
    argv: tuple[str, ...]
    status: int
    stdout: str
    stderr: str


@dataclass(frozen=True)
class OperationObservation:
    name: str
    result: str | None
    failure: str | None = None


@dataclass(frozen=True)
class ScheduleTrace:
    seed: int
    operations: tuple[OperationObservation, ...]
    commands: tuple[CommandObservation, ...]


@dataclass
class _Journal:
    commands: list[CommandObservation] = field(default_factory=list)
    faults: list[str] = field(default_factory=list)
    schedules: list[ScheduleTrace] = field(default_factory=list)

    def record(self, command: subprocess.CompletedProcess[bytes]) -> None:
        observation = CommandObservation(
            tuple(command.args),
            command.returncode,
            command.stdout.decode(errors="replace"),
            command.stderr.decode(errors="replace"),
        )
        self.commands.append(observation)
        active = _schedule_commands.get()
        if active is not None:
            active.append(observation)


_active_journal: ContextVar[_Journal | None] = ContextVar("shared_store", default=None)
_schedule_commands: ContextVar[list[CommandObservation] | None] = ContextVar(
    "shared_store_schedule_commands", default=None
)


def run_schedule(
    seed: int, steps: Sequence[tuple[str, Callable[[], str]]]
) -> ScheduleTrace:
    """Replay the order of named steps whose inputs are independent."""

    ordered = list(steps)
    random.Random(seed).shuffle(ordered)
    operations: list[OperationObservation] = []
    commands: list[CommandObservation] = []
    token = _schedule_commands.set(commands)
    try:
        for name, step in ordered:
            try:
                operations.append(OperationObservation(name, step()))
            except Exception as failure:
                operations.append(OperationObservation(name, None, _describe(failure)))
                raise
    finally:
        _schedule_commands.reset(token)
        trace = ScheduleTrace(seed, tuple(operations), tuple(commands))
        journal = _active_journal.get()
        if journal is not None:
            journal.schedules.append(trace)
    return trace


def _describe(failure: BaseException) -> str:
    return f"{type(failure).__name__}: {failure}"


@dataclass
class Barrier:
    _paused: Event = field(default_factory=Event)
    _released: Event = field(default_factory=Event)

    def pause(self) -> None:
        self._paused.set()
        if not self._released.wait(_WAIT_SECONDS):
            raise TimeoutError("fixture worker was never released")

    def wait_until_paused(self) -> None:
        if not self._paused.wait(_WAIT_SECONDS):
            raise TimeoutError("fixture worker never reached its barrier")

    def release(self) -> None:
        self._released.set()


@dataclass(frozen=True)
class FaultHooks:
    _journal: _Journal

    @contextmanager
    def publication_ack(
        self, publisher: Publisher, inject: Callable[[], None]
    ) -> Iterator[None]:
        push = publisher._push

        def after_push(tip: str, expected_shared: str) -> None:
            push(tip, expected_shared)
            self._journal.faults.append("publication_ack")
            inject()

        with patch.object(publisher, "_push", after_push):
            yield

    @contextmanager
    def allocation(self, inject: Callable[..., object]) -> Iterator[None]:
        def build(*args, **kwargs):
            self._journal.faults.append("allocation")
            return inject(*args, **kwargs)

        with patch.object(GraduationService, "build", build):
            yield

    def stale_action(
        self, adapter: ActionAdapter, inject: Callable[[ActionRequest], ActionOutcome]
    ) -> ActionAdapter:
        def reconcile(request: ActionRequest) -> ActionOutcome:
            self._journal.faults.append("stale_action")
            return inject(request)

        return replace(adapter, reconcile=reconcile)

    def repair(
        self, ports: ServicePorts, inject: ForwardRepairVerifier
    ) -> ServicePorts:
        def verify(anchor, diagnosis, candidate):
            self._journal.faults.append("repair")
            return inject(anchor, diagnosis, candidate)

        return replace(ports, forward_repair_verifier=verify)


@dataclass(frozen=True, slots=True)
class _ObservedRepository(Repository):
    journal: _Journal = field(compare=False, repr=False)

    def _run(self, *args, data=None, index=None):
        result = Repository._run(self, *args, data=data, index=index)
        self.journal.record(result)
        return result


def _git(journal: _Journal, root: Path, *args: str) -> str:
    result = subprocess.run(
        ("git", "-C", str(root), *_GIT_CONFIG, *args),
        env={
            **os.environ,
            "GIT_AUTHOR_DATE": "2000-01-01T00:00:00Z",
            "GIT_COMMITTER_DATE": "2000-01-01T00:00:00Z",
        },
        capture_output=True,
        check=False,
        timeout=_WAIT_SECONDS,
    )
    journal.record(result)
    if result.returncode:
        raise GitCommandError(args[0], result.stderr)
    return result.stdout.decode().rstrip("\n")


@dataclass(frozen=True)
class SharedStoreFixture:
    clones: tuple[Repository, Repository]
    remote: Path
    barriers: dict[str, Barrier]
    faults: FaultHooks
    _journal: _Journal = field(repr=False)

    @classmethod
    @contextmanager
    def create(
        cls, root: Path, failure_evidence: Path
    ) -> Iterator["SharedStoreFixture"]:
        journal = _Journal()
        barriers: dict[str, Barrier] = {}
        token = _active_journal.set(journal)
        try:
            with TemporaryDirectory(prefix="shared-store-", dir=root) as temporary:
                workspace = Path(temporary).resolve()
                remote, left, right = (
                    workspace / name for name in ("remote", "left", "right")
                )
                try:
                    _git(
                        journal,
                        workspace,
                        "init",
                        "--bare",
                        f"--initial-branch={_BRANCH}",
                        str(remote),
                    )
                    _git(
                        journal,
                        workspace,
                        "clone",
                        "--no-local",
                        str(remote),
                        str(left),
                    )
                    (left / ".aitm").mkdir()
                    (left / ".aitm" / "README.md").write_text(
                        "aitm-planning-root: v1\n"
                    )
                    _git(journal, left, "add", ".aitm/README.md")
                    _git(journal, left, "commit", "-m", "Fixture genesis")
                    _git(journal, left, "push", "origin", PLANNING)
                    _git(
                        journal,
                        workspace,
                        "clone",
                        "--no-local",
                        str(remote),
                        str(right),
                    )
                    for clone in (left, right):
                        _git(journal, clone, "config", "user.name", "AITM Fixture")
                        _git(
                            journal,
                            clone,
                            "config",
                            "user.email",
                            "fixture@example.invalid",
                        )
                        _git(journal, clone, "config", "commit.gpgSign", "false")
                    clones = (
                        _ObservedRepository(left, PLANNING, journal),
                        _ObservedRepository(right, PLANNING, journal),
                    )
                    yield cls(clones, remote, barriers, FaultHooks(journal), journal)
                except BaseException as failure:
                    evidence = asdict(journal)
                    evidence["failure"] = _describe(failure)
                    failure_evidence.write_text(json.dumps(evidence, indent=2) + "\n")
                    raise
                finally:
                    for barrier in barriers.values():
                        barrier.release()
        finally:
            _active_journal.reset(token)

    def barrier(self, name: str) -> Barrier:
        return self.barriers.setdefault(name, Barrier())

    def git(self, root: Path, *args: str) -> str:
        return _git(self._journal, root, *args)

"""Deterministic fixture schedules and fault evidence with seeded Git responses."""

import json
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
from tests.support.store_git_facts import REF, StoreGitFacts

_WAIT_SECONDS = 5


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
    facts: StoreGitFacts = field(compare=False, repr=False)

    def _run(self, *args, data=None, index=None):
        match args:
            case ("fetch", "origin"):
                endpoint = self.facts.routes["origin"]
                revision = self.facts.remotes[endpoint][PLANNING]
                self.facts.available.update(self.facts._lineage(revision))
                self.facts.refs["FETCH_HEAD"] = revision
                result = subprocess.CompletedProcess(args, 0, b"", b"")
            case ("rev-parse", "FETCH_HEAD"):
                raw = self.facts.refs["FETCH_HEAD"].encode() + b"\n"
                result = subprocess.CompletedProcess(args, 0, raw, b"")
            case _:
                result = self.facts.run(
                    args, data=data, index=index, ambient_index=None
                )
        result.args = ("git", "-C", str(self.root), *args)
        self.journal.record(result)
        return result


@dataclass(frozen=True)
class SharedStoreFixture:
    clones: tuple[Repository, Repository]
    remote: Path
    barriers: dict[str, Barrier]
    faults: FaultHooks
    _journal: _Journal = field(repr=False)
    _remote_refs: dict[str, str] = field(repr=False)

    @classmethod
    @contextmanager
    def create(
        cls, root: Path, failure_evidence: Path, *, with_planning_root: bool = False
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
                    remote.mkdir()
                    writer = StoreGitFacts(left)
                    reader = StoreGitFacts(right)
                    seed = {".aitm/README.md": b"aitm-planning-root: v1\n"}
                    root_commit = (
                        writer.seed(None, {}, "aitm-planning-root: v1")
                        if with_planning_root
                        else None
                    )
                    initial = writer.seed(root_commit, seed, "Fixture genesis")
                    reader.commits = writer.commits
                    reader.trees = writer.trees
                    reader.parents = writer.parents
                    reader.subjects = writer.subjects
                    reader.objects = writer.objects
                    remote_refs = {PLANNING: initial.revision}
                    endpoint = str(remote)
                    for clone in (writer, reader):
                        del clone.refs[REF]
                        clone.ref = clone.head = PLANNING
                        clone.refs[PLANNING] = initial.revision
                        clone.checkouts[clone.root] = PLANNING
                        clone.available = set(clone._lineage(initial.revision))
                        clone.routes["origin"] = endpoint
                        clone.remotes[endpoint] = remote_refs
                        path = clone.root / ".aitm/README.md"
                        path.parent.mkdir()
                        path.write_bytes(seed[".aitm/README.md"])
                    clones = (
                        _ObservedRepository(left, PLANNING, journal, writer),
                        _ObservedRepository(right, PLANNING, journal, reader),
                    )
                    yield cls(
                        clones,
                        remote,
                        barriers,
                        FaultHooks(journal),
                        journal,
                        remote_refs,
                    )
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
        if root == self.remote:
            assert args == ("rev-parse", PLANNING)
            raw = self._remote_refs[PLANNING].encode() + b"\n"
            result = subprocess.CompletedProcess(
                ("git", "-C", str(root), *args), 0, raw, b""
            )
            self._journal.record(result)
        else:
            (clone,) = (repo for repo in self.clones if repo.root == root)
            result = clone._run(*args)
        if result.returncode:
            raise GitCommandError(args[0], result.stderr)
        return result.stdout.decode().rstrip("\n")

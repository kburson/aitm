"""Durable boundaries for an explicitly enrolled delivery workflow."""

import asyncio
import json
import re
import time
from collections.abc import Callable, Sequence
from contextlib import contextmanager
from dataclasses import dataclass, field
from hashlib import sha256
from pathlib import Path
from uuid import UUID

from ..sqlite_storage import AccessMode, SQLiteStorage
from ..types import _unique_fields
from .capture import CaptureLimits, HarnessCommand, NativeProcessCapture, ProcessState

SCHEMA = "aitm.delivery-capture/v1"
MAX_BUNDLE = 2 * 1024 * 1024
MAX_EVENTS = 4096
_TOKEN = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.:-]{0,127}")
_DIGEST = re.compile(r"[a-f0-9]{64}")
_ROLES = {"agent", "tool", "ci", "review"}
_FACTS = {
    "enroll": {"children"},
    "phase": {"phase", "source"},
    "transfer": {"successor"},
    "block": {"request", "source"},
    "block-observed": {"request", "intent"},
    "decision": {"request", "disposition", "source"},
    "decision-observed": {"request", "intent"},
    "work-start": {"operation", "role", "source"},
    "work-end": {"operation", "outcome", "exit_code"},
    "done": {"source", "children"},
}
_FIELDS = {"scope", "id", "assignment", "kind", "facts", "sequence", "utc_ms"}
_GATE_INTENT = ":forward"
_GATE_OBSERVED = ":observed"
_RECOVERED_FIELDS = {"intent_sha256", "observed_ms"}
_GATE_OBSERVATIONS = {"block-observed", "decision-observed"}
_RESERVED_EFFECT_SUFFIXES = (_GATE_INTENT, _GATE_OBSERVED, ":start", ":end")


class CaptureFault(ValueError):
    """The observed events cannot attest complete managed capture."""


def _canonical(value: object) -> bytes:
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"), allow_nan=False
    ).encode()


def decode_capture(data: bytes):
    if len(data) > MAX_BUNDLE:
        raise CaptureFault("delivery evidence exceeds the size limit")
    try:
        value = json.loads(data, object_pairs_hook=_unique_fields)
        if data != _canonical(value):
            raise CaptureFault("delivery evidence is not canonical")
        return value
    except (ValueError, TypeError, RecursionError) as error:
        raise CaptureFault("invalid delivery evidence") from error


def _token(value: object) -> bool:
    return isinstance(value, str) and _TOKEN.fullmatch(value) is not None


def _positive(value: object) -> bool:
    return type(value) is int and 0 < value < 2**63


@dataclass(frozen=True, slots=True)
class DeliveryScope:
    project: UUID
    story: int
    cycle: UUID

    def __post_init__(self):
        if (
            not isinstance(self.project, UUID)
            or not isinstance(self.cycle, UUID)
            or not _positive(self.story)
        ):
            raise CaptureFault("invalid delivery scope")

    def wire(self) -> dict:
        return {
            "project": str(self.project),
            "story": self.story,
            "cycle": str(self.cycle),
        }


def _scope(value) -> DeliveryScope:
    if type(value) is not dict or value.keys() != {"project", "story", "cycle"}:
        raise CaptureFault("invalid delivery scope")
    try:
        scope = DeliveryScope(
            UUID(value["project"]), value["story"], UUID(value["cycle"])
        )
    except (ValueError, AttributeError, TypeError) as error:
        raise CaptureFault("invalid delivery scope") from error
    if scope.wire() != value:
        raise CaptureFault("invalid delivery scope")
    return scope


def _checkpoint(value) -> dict:
    if (
        type(value) is not dict
        or value.keys() != {"scope", "count", "digest"}
        or not _positive(value["count"])
        or value["count"] > MAX_EVENTS
        or not isinstance(value["digest"], str)
        or not _DIGEST.fullmatch(value["digest"])
    ):
        raise CaptureFault("invalid producer checkpoint")
    _scope(value["scope"])
    return value


def _same(value, *choices) -> bool:
    return isinstance(value, str) and value in choices


def _validate(row: dict):
    if type(row) is not dict or row.keys() != _FIELDS:
        raise CaptureFault("invalid event fields")
    scope = _scope(row["scope"])
    kind, facts = row["kind"], row["facts"]
    if (
        not _token(row["id"])
        or not _token(row["assignment"])
        or not isinstance(kind, str)
        or kind not in _FACTS
        or type(facts) is not dict
        or (
            facts.keys() != _FACTS[kind]
            and (
                kind not in _GATE_OBSERVATIONS
                or facts.keys() != _FACTS[kind] | _RECOVERED_FIELDS
            )
        )
        or not _positive(row["sequence"])
        or type(row["utc_ms"]) is not int
        or not 0 <= row["utc_ms"] < 2**63
    ):
        raise CaptureFault("invalid delivery event")
    for key in facts.keys() & {"source", "successor", "request", "intent", "operation"}:
        if not _token(facts[key]):
            raise CaptureFault("invalid opaque source or operation identity")
    if row["id"].endswith(_GATE_INTENT) and kind not in ("block", "decision"):
        raise CaptureFault("event identity is reserved for a managed effect")
    for suffix, kinds, key in (
        (_GATE_OBSERVED, ("block-observed", "decision-observed"), "intent"),
        (":start", ("work-start",), "operation"),
        (":end", ("work-end",), "operation"),
    ):
        if row["id"].endswith(suffix) and (
            kind not in kinds or row["id"] != facts[key] + suffix
        ):
            raise CaptureFault("event identity is reserved for a managed effect")
    if "observed_ms" in facts and (
        type(facts["observed_ms"]) is not int
        or not 0 <= facts["observed_ms"] < 2**63
        or not isinstance(facts["intent_sha256"], str)
        or not _DIGEST.fullmatch(facts["intent_sha256"])
        or not row["id"].endswith(_GATE_OBSERVED)
    ):
        raise CaptureFault("invalid recovered gate receipt")
    match kind:
        case "enroll":
            children = facts["children"]
            if type(children) is not list:
                raise CaptureFault("invalid child roster")
            roster = [_scope(child) for child in children]
            ids = [child.story for child in roster]
            if (
                ids != sorted(set(ids))
                or scope.story in ids
                or any(child.project != scope.project for child in roster)
            ):
                raise CaptureFault("invalid child roster")
        case "phase":
            if not _same(facts["phase"], "backlog", "ready", "preparation", "active"):
                raise CaptureFault("invalid workflow phase")
        case "decision":
            if not _same(facts["disposition"], "reply", "cancel"):
                raise CaptureFault("invalid user decision")
        case "work-start":
            if not isinstance(facts["role"], str) or facts["role"] not in _ROLES:
                raise CaptureFault("invalid work role")
        case "work-end":
            if (
                not _same(facts["outcome"], "exited", "spawn-failed")
                or type(facts["exit_code"]) is not int
                or not -(2**31) <= facts["exit_code"] < 2**31
                or facts["outcome"] == "spawn-failed"
                and facts["exit_code"] != 127
            ):
                raise CaptureFault("invalid process outcome")
        case "done":
            if type(facts["children"]) is not list:
                raise CaptureFault("invalid child checkpoints")
            for child in facts["children"]:
                _checkpoint(child)


@dataclass(slots=True)
class _Request:
    identity: str
    opening: str
    visible: bool = False
    decision: str | None = None


@dataclass(slots=True)
class _State:
    owner: str | None = None
    phase: str = "backlog"
    children: list[dict] = field(default_factory=list)
    request: _Request | None = None
    requests_seen: set[str] = field(default_factory=set)
    work: dict[str, tuple[str, str, bool]] = field(default_factory=dict)
    work_seen: set[str] = field(default_factory=set)
    assignees_seen: set[str] = field(default_factory=set)
    clock_fault: bool = False
    last_time: int = 0

    def apply(self, row: dict):
        kind, facts = row["kind"], row["facts"]
        owner, event = row["assignment"], row["id"]
        if row["utc_ms"] < self.last_time:
            self.clock_fault = True
        self.last_time = row["utc_ms"]
        if self.phase == "done":
            raise CaptureFault("delivery cycle is sealed")
        if self.owner is None:
            if kind != "enroll":
                raise CaptureFault("delivery cycle requires enrollment")
            self.owner, self.children = owner, facts["children"]
            self.assignees_seen.add(owner)
            return
        if kind == "enroll":
            raise CaptureFault("delivery cycle is already enrolled")
        if kind != "work-end" and owner != self.owner:
            raise CaptureFault("event belongs to an obsolete assignment")
        if kind == "phase":
            phase = facts["phase"]
            if phase == self.phase or self.work or self.request:
                raise CaptureFault(
                    "phase change requires a different phase and quiescent work"
                )
            self.phase = phase
            return
        if self.phase == "preparation" and kind in {"transfer", "done"}:
            raise CaptureFault("holder transfer and Done require active pickup")
        if self.phase not in {"preparation", "active"}:
            raise CaptureFault("delivery is parked")
        match kind:
            case "work-start":
                self.start_work(owner, event, facts)
            case "work-end":
                operation = facts["operation"]
                if operation not in self.work or self.work[operation][0] != owner:
                    raise CaptureFault("outcome does not match pending work assignment")
                if self.work[operation][2] != event.endswith(":end"):
                    raise CaptureFault("outcome requires the owning work supervisor")
                del self.work[operation]
            case "transfer":
                successor = facts["successor"]
                if successor in self.assignees_seen:
                    raise CaptureFault("transfer must designate a new assignment")
                if (
                    self.request
                    and (not self.request.visible or self.request.decision)
                    or any(role == "agent" for _, role, _ in self.work.values())
                ):
                    raise CaptureFault("transfer has a pending primary effect")
                self.owner = successor
                self.assignees_seen.add(successor)
            case "done":
                if self.work or self.request:
                    raise CaptureFault("delivery has unfinished work or a user request")
                if self.clock_fault:
                    raise CaptureFault("recorder clock moved backwards")
                children = facts["children"]
                if [child["scope"] for child in children] != self.children:
                    raise CaptureFault(
                        "terminal child checkpoints do not match enrolled roster"
                    )
                self.phase = "done"
            case _:
                self.apply_gate(kind, event, facts)

    def start_work(self, owner, event, facts):
        operation, role = facts["operation"], facts["role"]
        if operation in self.work_seen:
            raise CaptureFault("work operation identity is already used")
        if role == "agent":
            if self.request:
                raise CaptureFault("primary assignment is user blocked")
            if any(role == "agent" for _, role, _ in self.work.values()):
                raise CaptureFault("primary agent work is already running")
        self.work_seen.add(operation)
        self.work[operation] = owner, role, event.endswith(":start")

    def apply_gate(self, kind, event, facts):
        request = facts["request"]
        if kind == "block":
            if self.request or request in self.requests_seen:
                raise CaptureFault(
                    "a user request is already open or this request is retired"
                )
            self.requests_seen.add(request)
            self.request = _Request(request, event)
            return
        pending = self.request
        if pending is None or pending.identity != request:
            raise CaptureFault("no matching pending user request")
        match kind:
            case "block-observed":
                if pending.visible or pending.opening != facts["intent"]:
                    raise CaptureFault(
                        "notification does not match its original intent"
                    )
                self.require_gate_owner(event, pending.opening)
                pending.visible = True
            case "decision":
                if not pending.visible or pending.decision:
                    raise CaptureFault(
                        "user request has a pending or unobserved effect"
                    )
                pending.decision = event
            case "decision-observed":
                if pending.decision != facts["intent"]:
                    raise CaptureFault("resume does not match its decision intent")
                self.require_gate_owner(event, pending.decision)
                self.request = None

    @staticmethod
    def require_gate_owner(event: str, intent: str) -> None:
        # Retain transport verification for sealed pilot streams written before
        # managed intents had a distinct identity. Public append cannot write
        # their reserved acknowledgments, and new managed intents require one.
        if intent.endswith(_GATE_INTENT) and not event.endswith(_GATE_OBSERVED):
            raise CaptureFault("observation requires the owning gate supervisor")


def _fold(rows: list[dict], scope: DeliveryScope) -> _State:
    state = _State()
    seen = {}
    if len(rows) > MAX_EVENTS:
        raise CaptureFault("delivery event limit exceeded")
    for index, row in enumerate(rows, 1):
        _validate(row)
        if (
            row["scope"] != scope.wire()
            or row["sequence"] != index
            or row["id"] in seen
        ):
            raise CaptureFault("delivery event scope, identity or sequence disagrees")
        _check_gate_receipt(row, seen)
        seen[row["id"]] = row
        state.apply(row)
    return state


def gate_intent_digest(intent: dict) -> str:
    """Bind an endpoint receipt to the exact retained forwarding event."""
    return sha256(_canonical(intent)).hexdigest()


def _check_gate_receipt(row, records):
    facts = row["facts"]
    if "observed_ms" not in facts:
        return
    origin = records.get(facts["intent"])
    if (
        origin is None
        or origin["kind"] != row["kind"].removesuffix("-observed")
        or origin["assignment"] != row["assignment"]
        or facts["intent_sha256"] != gate_intent_digest(origin)
        or not origin["utc_ms"] <= facts["observed_ms"] <= row["utc_ms"]
    ):
        raise CaptureFault("recovered gate receipt differs from its exact intent")


def _seal(scope: DeliveryScope, rows: list[dict]) -> dict:
    digest = sha256()
    for row in rows:
        digest.update(_canonical(row) + b"\n")
    return {"scope": scope.wire(), "count": len(rows), "digest": digest.hexdigest()}


def _check_children(row, parent, children):
    supplied = {}
    for value in children:
        mark = _checkpoint(value)
        child = _scope(mark["scope"])
        if (
            child.project != parent.project
            or child.story == parent.story
            or child.story in supplied
        ):
            raise CaptureFault("foreign or duplicate child checkpoint")
        supplied[child.story] = mark
    pinned = row["facts"]["children"]
    if [supplied[k] for k in sorted(supplied)] != pinned:
        raise CaptureFault("epic child checkpoint readback disagrees")


def verify_bundle(bundle: bytes, expected: dict, children=()) -> list[dict]:
    """Match an export to an independently read producer seal and child seals."""
    expected = _checkpoint(expected)
    value = decode_capture(bundle)
    if (
        type(value) is not dict
        or value.keys() != {"schema", "checkpoint", "events"}
        or value["schema"] != SCHEMA
        or value["checkpoint"] != expected
        or type(value["events"]) is not list
    ):
        raise CaptureFault("delivery bundle does not match the expected checkpoint")
    rows = value["events"]
    scope = _scope(expected["scope"])
    state = _fold(rows, scope)
    if state.phase != "done" or _seal(scope, rows) != expected:
        raise CaptureFault("delivery bundle failed producer checkpoint reconciliation")
    _check_children(rows[-1], scope, children)
    return rows


@dataclass(frozen=True, slots=True)
class AppendResult:
    record: dict
    created: bool


class DeliveryRecorder:
    def __init__(self, database: Path, *, clock: Callable[[], int] | None = None):
        self.database = database.absolute()
        self._clock = clock or (lambda: time.time_ns() // 1_000_000)

    @contextmanager
    def _connect(self, write: bool):
        storage = SQLiteStorage(5.0, private_ledger=True)
        mode = AccessMode.CREATE if write else AccessMode.READ_ONLY
        with (
            storage.open(self.database, mode) as db,
            storage.transaction(db, write=write),
        ):
            if write:
                db.execute("""CREATE TABLE IF NOT EXISTS delivery_events (
                    stream TEXT NOT NULL, seq INTEGER NOT NULL, event TEXT NOT NULL,
                    record BLOB NOT NULL, PRIMARY KEY (stream, seq), UNIQUE(stream, event)
                )""")
                db.execute("""CREATE TABLE IF NOT EXISTS delivery_checkpoints (
                    stream TEXT PRIMARY KEY, checkpoint BLOB NOT NULL
                )""")
                db.execute("""CREATE TABLE IF NOT EXISTS delivery_open_cycles (
                    project TEXT NOT NULL, story INTEGER NOT NULL, stream TEXT NOT NULL,
                    PRIMARY KEY (project, story)
                )""")
                db.execute("""CREATE TABLE IF NOT EXISTS delivery_clock_faults (
                    stream TEXT PRIMARY KEY, previous_ms INTEGER NOT NULL,
                    observed_ms INTEGER NOT NULL
                )""")
            yield db

    @staticmethod
    def _key(scope):
        return _canonical(scope.wire()).decode()

    def _records(self, db, scope):
        raw = db.execute(
            "SELECT record FROM delivery_events WHERE stream=? ORDER BY seq",
            (self._key(scope),),
        ).fetchmany(MAX_EVENTS + 1)
        if len(raw) > MAX_EVENTS or sum(len(record) for (record,) in raw) > MAX_BUNDLE:
            raise CaptureFault("producer log exceeds its evidence size limit")
        return [decode_capture(record) for (record,) in raw]

    def _checkpoint(self, db, scope):
        row = db.execute(
            "SELECT checkpoint FROM delivery_checkpoints WHERE stream=?",
            (self._key(scope),),
        ).fetchone()
        if row is None:
            raise CaptureFault("no terminal producer checkpoint")
        mark = _checkpoint(decode_capture(row[0]))
        if mark["scope"] != scope.wire():
            raise CaptureFault("producer checkpoint scope disagrees")
        return mark

    def append(
        self,
        scope: DeliveryScope,
        identity: str,
        assignment: str,
        kind: str,
        /,
        **facts,
    ):
        if isinstance(identity, str) and identity.endswith(_RESERVED_EFFECT_SUFFIXES):
            raise CaptureFault("event identity is reserved for the effect supervisor")
        return self._append(scope, identity, assignment, kind, facts)

    def finish_aggregate(
        self,
        scope: DeliveryScope,
        identity: str,
        assignment: str,
        source: str,
        read_checkpoint: Callable[[DeliveryScope], dict],
    ) -> AppendResult:
        """Seal the enrolled roster using independent child producer readback."""
        with self._connect(write=False) as db:
            rows = self._records(db, scope)
            roster = tuple(_scope(item) for item in _fold(rows, scope).children)
        if not roster:
            raise CaptureFault("aggregate finish requires an enrolled child roster")
        checkpoints = [read_checkpoint(child) for child in roster]
        return self._append(
            scope,
            identity,
            assignment,
            "done",
            {"source": source, "children": checkpoints},
            external=checkpoints,
        )

    def _append(self, scope, identity, assignment, kind, facts, *, external=None):
        request = {
            "scope": scope.wire(),
            "id": identity,
            "assignment": assignment,
            "kind": kind,
            "facts": facts,
        }
        _validate({**request, "sequence": 1, "utc_ms": 0})
        with self._connect(write=True) as db:
            old = db.execute(
                "SELECT record FROM delivery_events WHERE stream=? AND event=?",
                (self._key(scope), identity),
            ).fetchone()
            if old is not None:
                record = decode_capture(old[0])
                if _canonical(request) != _canonical(
                    {key: record[key] for key in request}
                ):
                    raise CaptureFault("delivery event identity has changed bytes")
                return AppendResult(record, False)
            rows = self._records(db, scope)
            state = _fold(rows, scope)
            if len(rows) >= MAX_EVENTS:
                raise CaptureFault("delivery event limit exceeded")
            record = {**request, "sequence": len(rows) + 1, "utc_ms": self._clock()}
            _validate(record)
            _check_gate_receipt(record, {row["id"]: row for row in rows})
            regressed_done = (
                kind == "done"
                and state.phase == "active"
                and assignment == state.owner
                and record["utc_ms"] < state.last_time
            )
            if regressed_done:
                db.execute(
                    "INSERT OR IGNORE INTO delivery_clock_faults VALUES (?,?,?)",
                    (self._key(scope), state.last_time, record["utc_ms"]),
                )
            else:
                state.clock_fault |= self._retained_clock_fault(db, scope)
                self._write_event(db, scope, state, rows, record, external=external)
        if regressed_done:
            raise CaptureFault("recorder clock moved backwards before Done")
        return AppendResult(record, True)

    def _retained_clock_fault(self, db, scope) -> bool:
        return (
            db.execute(
                "SELECT 1 FROM delivery_clock_faults WHERE stream=?",
                (self._key(scope),),
            ).fetchone()
            is not None
        )

    def _write_event(self, db, scope, state, rows, record, *, external=None):
        state.apply(record)
        rows.append(record)
        payload = _canonical(record)
        checkpoint = (
            _seal(scope, rows)
            if record["kind"] == "done"
            else {"scope": scope.wire(), "count": len(rows), "digest": "0" * 64}
        )
        if len(_encode_bundle(checkpoint, rows)) > MAX_BUNDLE:
            raise CaptureFault("producer log exceeds its evidence size limit")
        if record["kind"] == "enroll":
            result = db.execute(
                "INSERT OR IGNORE INTO delivery_open_cycles VALUES (?,?,?)",
                (str(scope.project), scope.story, self._key(scope)),
            )
            if result.rowcount != 1:
                raise CaptureFault("story already has an open cycle in this producer")
        if record["kind"] == "done":
            observed = (
                external
                if external is not None
                else [
                    self._checkpoint(db, _scope(child["scope"]))
                    for child in record["facts"]["children"]
                ]
            )
            _check_children(record, scope, observed)
            db.execute(
                "INSERT INTO delivery_checkpoints VALUES (?,?)",
                (self._key(scope), _canonical(checkpoint)),
            )
            released = db.execute(
                "DELETE FROM delivery_open_cycles WHERE project=? AND story=? AND stream=?",
                (str(scope.project), scope.story, self._key(scope)),
            )
            if released.rowcount != 1:
                raise CaptureFault("terminal event cannot release an unowned scope")
        db.execute(
            "INSERT INTO delivery_events VALUES (?,?,?,?)",
            (self._key(scope), record["sequence"], record["id"], payload),
        )

    def status(self, scope: DeliveryScope) -> dict:
        with self._connect(write=False) as db:
            rows = self._records(db, scope)
            state = _fold(rows, scope)
            if state.owner is None:
                raise CaptureFault("delivery cycle is not enrolled")
            pending = state.request
            return {
                "phase": state.phase,
                "assignment": state.owner,
                "events": len(rows),
                "clock_fault": state.clock_fault
                or self._retained_clock_fault(db, scope),
                "pending_work": sorted(state.work),
                "request": pending.identity if pending else None,
                "pending_forward": bool(
                    pending and (not pending.visible or pending.decision)
                ),
            }

    def _event(self, scope: DeliveryScope, identity: str) -> dict | None:
        with self._connect(write=False) as db:
            row = db.execute(
                "SELECT record FROM delivery_events WHERE stream=? AND event=?",
                (self._key(scope), identity),
            ).fetchone()
            return decode_capture(row[0]) if row else None

    def checkpoint(self, scope: DeliveryScope) -> dict:
        with self._connect(write=False) as db:
            return self._checkpoint(db, scope)

    def child_checkpoints(self, scope: DeliveryScope) -> list[dict]:
        """Read terminal child checkpoints from the producer, not from an export."""
        with self._connect(write=False) as db:
            self._checkpoint(db, scope)
            rows = self._records(db, scope)
            if _fold(rows, scope).phase != "done":
                raise CaptureFault("missing terminal child roster")
            return [
                self._checkpoint(db, _scope(mark["scope"]))
                for mark in rows[-1]["facts"]["children"]
            ]

    def bundle(self, scope: DeliveryScope) -> bytes:
        with self._connect(write=False) as db:
            return _encode_bundle(self._checkpoint(db, scope), self._records(db, scope))


def _encode_bundle(checkpoint, rows):
    return _canonical({"schema": SCHEMA, "checkpoint": checkpoint, "events": rows})


def dispatch_gate(
    recorder, scope, identity, assignment, kind, forward, **facts
) -> bool:
    """Invoke notification/resume only for the first committed intent."""
    if not isinstance(identity, str) or kind not in ("block", "decision"):
        raise CaptureFault("invalid forwarding intent")
    intent = identity + _GATE_INTENT
    observation = intent + _GATE_OBSERVED
    if not _token(observation):
        raise CaptureFault("invalid forwarding intent")
    if not recorder._append(scope, intent, assignment, kind, facts).created:
        return False
    if forward() is True:
        recorder._append(
            scope,
            observation,
            assignment,
            kind + "-observed",
            {"request": facts["request"], "intent": intent},
        )
    return True


@dataclass(frozen=True, slots=True)
class GateObservation:
    intent_sha256: str
    observed_ms: int


def recover_gate(
    recorder: DeliveryRecorder,
    scope: DeliveryScope,
    identity: str,
    observe: Callable[[dict], GateObservation | None],
) -> bool:
    """Reconcile an existing intent from a trusted, read-only endpoint observer."""
    if not isinstance(identity, str) or not _token(
        identity + _GATE_INTENT + _GATE_OBSERVED
    ):
        raise CaptureFault("invalid forwarding intent")
    intent_id = identity + _GATE_INTENT
    intent = recorder._event(scope, intent_id)
    if intent is None or intent["kind"] not in {"block", "decision"}:
        raise CaptureFault("no retained forwarding intent")
    observed_id = intent_id + _GATE_OBSERVED
    existing = recorder._event(scope, observed_id)
    if existing is not None and "observed_ms" not in existing["facts"]:
        return False

    receipt = observe(decode_capture(_canonical(intent)))
    if receipt is None:
        if existing is not None:
            raise CaptureFault("independent recovered gate receipt is unavailable")
        return False
    if not isinstance(
        receipt, GateObservation
    ) or receipt.intent_sha256 != gate_intent_digest(intent):
        raise CaptureFault("endpoint receipt does not match the retained intent")
    return recorder._append(
        scope,
        observed_id,
        intent["assignment"],
        intent["kind"] + "-observed",
        {
            "request": intent["facts"]["request"],
            "intent": intent_id,
            "intent_sha256": receipt.intent_sha256,
            "observed_ms": receipt.observed_ms,
        },
    ).created


@dataclass(frozen=True, slots=True)
class WorkResult:
    outcome: str
    exit_code: int | None
    replay: bool


def run_work(
    recorder: DeliveryRecorder,
    scope: DeliveryScope,
    operation: str,
    assignment: str,
    role: str,
    source: str,
    command: Sequence[str],
) -> WorkResult:
    """Synchronous entry point for managed supervision."""
    try:
        asyncio.get_running_loop()
    except RuntimeError:
        return asyncio.run(
            run_work_async(
                recorder, scope, operation, assignment, role, source, command
            )
        )
    raise CaptureFault("an active event loop requires run_work_async")


async def run_work_async(
    recorder: DeliveryRecorder,
    scope: DeliveryScope,
    operation: str,
    assignment: str,
    role: str,
    source: str,
    command: Sequence[str],
) -> WorkResult:
    """Run explicitly enrolled work once and never infer a lost outcome."""
    if not command or not _token(operation + ":end"):
        raise CaptureFault("work requires a command and bounded operation identity")
    selected = HarnessCommand(tuple(command), Path.cwd())
    if not recorder._append(
        scope,
        operation + ":start",
        assignment,
        "work-start",
        {"operation": operation, "role": role, "source": source},
    ).created:
        end = recorder._event(scope, operation + ":end")
        if end is None:
            return WorkResult("pending", None, True)
        return WorkResult(end["facts"]["outcome"], end["facts"]["exit_code"], True)
    captured = await NativeProcessCapture(discard_output=True).run(
        selected, CaptureLimits(timeout_seconds=3600)
    )
    status = captured.process
    if status.state == ProcessState.LAUNCH_FAILED:
        code, outcome = 127, "spawn-failed"
    elif status.state == ProcessState.EXITED and status.returncode is not None:
        code, outcome = status.returncode, "exited"
    else:
        return WorkResult("pending", None, False)
    recorder._append(
        scope,
        operation + ":end",
        assignment,
        "work-end",
        {"operation": operation, "exit_code": code, "outcome": outcome},
    )
    return WorkResult(outcome, code, False)

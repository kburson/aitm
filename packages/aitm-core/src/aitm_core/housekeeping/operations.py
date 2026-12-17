"""Reconcile one ordered traversal. Every send follows a winning store CAS."""

import json
from collections.abc import Callable, Mapping
from dataclasses import asdict, dataclass
from hashlib import sha256
from pathlib import PurePosixPath
from uuid import uuid4

from aitm_core.machine.guards import GuardCall, GuardDecision
from aitm_core.machine.housekeeping import CHECKS
from aitm_core.models.common import LocalOutcome, PublicationOutcome
from aitm_core.models.operations import (
    BlobWrite,
    FinalizationIntent,
    Operation,
    OperationCategory,
    OperationOwner,
    ReadExpectation,
    RelatedWriteSet,
    story_event_path,
)
from aitm_core.providers.housekeeping import Claim, Hold
from aitm_core.services import ServicePorts
from aitm_core.store.backend import Backend, Snapshot

from .model import Facts, Result, Scope, Value
from .rules import evaluate, fields, targets


def encode(value) -> bytes:
    return json.dumps(
        value, sort_keys=True, allow_nan=False, separators=(",", ":")
    ).encode()


def digest(value) -> str:
    return sha256(encode(value)).hexdigest()


def root(story):
    return f"{PurePosixPath(story_event_path(story)).parent}/evidence/housekeeping"


@dataclass
class Journal:
    backend: Backend
    snapshot: Snapshot
    owner: OperationOwner
    transact: Callable | None = None

    def read(self, path):
        return self.backend.read(self.snapshot, (path,))[path]

    def put(self, scope, path, value, prior=None):
        if self.read(path) != prior:
            raise Hold("concurrent housekeeping write")
        raw = encode(value)
        stream = story_event_path(scope.story)
        reads = tuple(
            ReadExpectation(
                path=p, digest=sha256(data).hexdigest() if data is not None else None
            )
            for p, data in ((path, prior), (stream, self.read(stream)))
        )
        op = Operation(
            operation_id=f"housekeeping-{uuid4().hex}",
            owner=self.owner,
            policy_digest=scope.policy,
            category=OperationCategory.NORMAL,
            intent=FinalizationIntent(
                kind="housekeeping.record",
                version=1,
                related_preconditions=reads,
                payload=raw,
            ),
            change=RelatedWriteSet(
                read_set=reads, writes=(BlobWrite(path=path, content=raw),)
            ),
        )
        result = (self.transact or self.backend.transact)(op, self.snapshot)
        if (
            result.command.local != LocalOutcome.COMPLETED
            or result.command.publication == PublicationOutcome.PENDING
        ):
            raise Hold(result.reason or "pending housekeeping prerequisite")
        self.snapshot = result.snapshot


@dataclass(frozen=True)
class Intent:
    scope: Scope
    operation: str
    calls: tuple[GuardCall, ...]
    accepted: Mapping[str, Value]
    journal: Journal
    restricted: bool = False
    updated: tuple[str, ...] = ()
    offset: int = 0


@dataclass(frozen=True)
class Report:
    results: tuple[Result, ...]

    @property
    def ok(self):
        return all(row.decision.status == "pass" for row in self.results)


def _one(intent, port, call, updated, index):
    s, b, j = intent.scope, intent.accepted, intent.journal
    names = fields(call.identifier, b, updated)
    selected = tuple(targets(s, b, names))

    def fresh():
        return evaluate(
            call, Facts(s, b, {t: port.observe(s, t) for t in selected}, updated)
        )

    result = fresh()
    if not result.proposals:
        return result
    if not CHECKS[call.identifier].target or result.decision.status != "blocked":
        return result
    if intent.restricted and any(d.target.story != s.story for d in result.proposals):
        raise Hold("separate authorized dependent reconciliation required")
    pending = []
    for delta in result.proposals:
        if intent.restricted and delta.target.story != s.story:
            raise Hold("separate authorized dependent reconciliation required")
        key = digest(
            (intent.operation, index, call.phase, call.identifier, asdict(delta.target))
        )
        path = f"{root(s.story)}/effects/{key}.json"
        proposal = dict(scope=asdict(s), delta=asdict(delta), key=key)
        record = j.read(path)
        if record is None:
            j.put(s, path, proposal)
        elif record != encode(proposal):
            raise Hold("claimed or changed target requires reconciliation")
        if port.observe(s, delta.target) != delta.prior:
            raise Hold("provider version changed")
        claimed = proposal | {"state": "claimed"}
        j.put(s, path, claimed, encode(proposal))
        try:
            port.apply(s, delta, Claim(key, s, delta))
        except TimeoutError:
            pass
        pending.append((path, claimed))
    confirmed = fresh()
    if confirmed.decision.status == "pass":
        for path, claimed in pending:
            j.put(s, path, claimed | {"state": "confirmed"}, encode(claimed))
    return confirmed


def reconcile(intent: Intent, ports: ServicePorts, *, preview: bool = False) -> Report:
    results = []
    updated = list(intent.updated)
    s, j = intent.scope, intent.journal
    for index, call in enumerate(intent.calls, intent.offset):
        try:
            if preview or ports.housekeeping is None:
                raise Hold("live verification required")
            path = f"{root(s.story)}/intents/{digest(intent.operation)}.json"
            pin = asdict(s)
            previous = j.read(path)
            if previous is None:
                j.put(s, path, pin)
            elif previous != encode(pin):
                raise Hold("scope changed, reconcile prior operation")
            row = _one(intent, ports.housekeeping, call, tuple(updated), index)
        except (OSError, ValueError, KeyError, TypeError) as exc:
            row = Result(
                GuardDecision(
                    "unavailable",
                    call.identifier,
                    f"{call.identifier} {call.phase} expected current evidence, observed {exc}. repair: inspect prerequisite and retry",
                )
            )
        results.append(row)
        if row.decision.status != "pass":
            break
        if field := CHECKS[call.identifier].target:
            updated.append(field)
    return Report(tuple(results))

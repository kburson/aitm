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
    story_scope,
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
        target = story_event_path(story_scope(path) or scope.story)
        pins = {path: prior, stream: self.read(stream), target: self.read(target)}
        reads = tuple(
            ReadExpectation(
                path=p, digest=sha256(data).hexdigest() if data is not None else None
            )
            for p, data in pins.items()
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
        if result.command.local != LocalOutcome.COMPLETED:
            raise Hold(result.reason or "failed housekeeping prerequisite")
        self.snapshot = result.snapshot
        if result.command.publication == PublicationOutcome.PENDING:
            raise Hold(
                f"resume publication of committed prerequisite {op.operation_id}"
            )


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
    retained: Mapping | None = None


@dataclass(frozen=True)
class Report:
    results: tuple[Result, ...]

    @property
    def ok(self):
        return all(row.decision.status == "pass" for row in self.results)


def effect_path(scope, target):
    key = digest((scope.installation, scope.project, asdict(target)))
    return f"{root(target.story)}/effects/{key}.json"


def _one(intent, port, call, updated, index):
    s, b = intent.scope, intent.accepted
    selected = tuple(targets(s, b, fields(call.identifier, b, updated)))

    def observe():
        return {t: port.observe(s, t) for t in selected}

    observations = observe()
    result = evaluate(call, Facts(s, b, observations, updated))
    if not CHECKS[call.identifier].target:
        return result
    _apply(
        intent,
        port,
        call.identifier,
        call.phase,
        index,
        CHECKS[call.identifier].target,
        observations,
        result.proposals,
    )
    if not result.proposals:
        return result
    return evaluate(call, Facts(s, b, observe(), updated))


def _apply(intent, port, identifier, phase, index, field, observations, proposals):
    s, j = intent.scope, intent.journal
    if intent.restricted and any(d.target.story != s.story for d in proposals):
        raise Hold("separate authorized dependent reconciliation required")

    def adopt(t, obs):
        path = effect_path(s, t)
        record = j.read(path)
        if not record:
            return
        previous = json.loads(record)
        if previous.get("state") != "claimed":
            return
        delta = previous["delta"]
        if (
            obs.complete
            and obs.version
            and obs.version != delta["prior"]["version"]
            and encode(obs.value) == encode(delta["desired"])
        ):
            j.put(
                s,
                path,
                previous | {"state": "confirmed", "observation": asdict(obs)},
                record,
            )
            return
        raise Hold("unresolved send, reconcile claimed target before retry")

    for target in observations:
        if target.field == field and (not intent.restricted or target.story == s.story):
            adopt(target, observations[target])
    for delta in proposals:
        target = delta.target
        path = effect_path(s, target)
        key = digest(
            (intent.operation, index, phase, identifier, asdict(target), delta.desired)
        )
        proposal = dict(
            scope=asdict(s),
            delta=asdict(delta),
            key=key,
            operation=intent.operation,
            index=index,
            phase=phase,
            guard=identifier,
        )
        record = j.read(path)
        if record != encode(proposal):
            if record:
                previous = json.loads(record)
                if (
                    previous.get("state") != "confirmed"
                    or previous["operation"] == intent.operation
                ):
                    raise Hold("changed target requires reconciliation")
            j.put(s, path, proposal, record)
        pre_send = getattr(port, "pre_send", None)
        if pre_send is not None and pre_send(s, delta) is not True:
            raise Hold("external edit requires operator reconciliation")
        if port.observe(s, target) != delta.prior:
            raise Hold("provider version changed")
        # Complete all fallible read-only checks before durably reserving a send.
        prepare = getattr(port, "prepare_send", None)
        send = prepare(s, delta) if prepare is not None else None
        if prepare is not None and not callable(send):
            raise Hold("mutation unavailable")
        j.put(s, path, proposal | {"state": "claimed"}, encode(proposal))
        try:
            claim = Claim(key, s, delta)
            if send is None:
                port.apply(s, delta, claim)
            else:
                send(claim)
        except TimeoutError:
            pass
        adopt(target, port.observe(s, target))


def reverse_dependencies(intent, port):
    """Restore the recorded projection without dispatching an unselected guard."""
    from .graph import blockers
    from .model import Delta

    if port is None:
        raise Hold("dependency projection unavailable")
    s = intent.scope
    desired = blockers(intent.accepted["dependencies"])
    observations = {
        t: port.observe(s, t) for t in targets(s, intent.accepted, ("blocked",))
    }
    if any(not o.complete or not o.version for o in observations.values()):
        raise Hold("partial dependency projection")
    proposals = tuple(
        Delta(t, o, desired[t.story])
        for t, o in observations.items()
        if o.value != desired[t.story]
    )
    _apply(
        intent,
        port,
        "reverse-dependencies",
        "onExit",
        -1,
        "blocked",
        observations,
        proposals,
    )
    confirmed = {t: port.observe(s, t) for t in observations}
    if any(
        not o.complete or not o.version or o.value != desired[t.story]
        for t, o in confirmed.items()
    ):
        raise Hold("dependency reversal unconfirmed")
    return tuple(Delta(t, o, o.value) for t, o in confirmed.items())


def reconcile(intent: Intent, ports: ServicePorts, *, preview: bool = False) -> Report:
    results = []
    updated = list(intent.updated)
    s, j = intent.scope, intent.journal
    for index, call in enumerate(intent.calls, intent.offset):
        try:
            if preview:
                row = evaluate(
                    call,
                    Facts(s, intent.accepted, intent.retained or {}, tuple(updated)),
                )
                results.append(row)
                if row.decision.status != "pass":
                    break
                if field := CHECKS[call.identifier].target:
                    updated.append(field)
                continue
            if ports.housekeeping is None:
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

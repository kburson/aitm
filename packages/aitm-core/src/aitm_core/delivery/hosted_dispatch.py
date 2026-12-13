"""Publish one hosted dispatch intent before invoking its external effect."""

from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Protocol
from uuid import uuid4

from pydantic import model_validator

from aitm_core.delivery.dispatch_ledger import (
    DispatchClaim,
    DispatchHold,
    DispatchLedger,
    DispatchScope,
)
from aitm_core.models.operations import OperationFact


class DispatchRecord(OperationFact):
    claim: DispatchClaim
    sent_at: str | None = None
    send_id: str | None = None

    @model_validator(mode="after")
    def check_send(self):
        if (self.sent_at is None) != (self.send_id is None):
            raise ValueError("A dispatch send requires an exact sender identity.")
        if self.sent_at is not None:
            instant = datetime.fromisoformat(self.sent_at)
            if instant.utcoffset() != timezone.utc.utcoffset(None):
                raise ValueError("Dispatch timestamp must be UTC.")
        return self


@dataclass(frozen=True, slots=True)
class DispatchSnapshot:
    revision: str
    record: DispatchRecord | None = None


class SharedDispatchPlanning(Protocol):
    """A verified planning port whose publish is an expected-head mutation."""

    def read(self, operation: str) -> DispatchSnapshot: ...

    def publish(
        self, expected: DispatchSnapshot, record: DispatchRecord
    ) -> DispatchSnapshot: ...


@dataclass(frozen=True, slots=True)
class Dispatch:
    record: DispatchRecord
    acknowledged_run_id: int | None


def dispatch_once(
    ledger: DispatchLedger,
    planning: SharedDispatchPlanning,
    scope: DispatchScope,
    send: Callable[[DispatchScope, str], int],
) -> Dispatch:
    """Only the publisher of the exact sent claim may send; replays only recover."""
    current = planning.read(scope.operation)
    record = current.record
    if record is None:
        record = DispatchRecord(claim=ledger.prepare(scope))
        current = planning.publish(current, record)
        if current.record != record:
            raise DispatchHold(
                "Published hosted dispatch claim could not be confirmed."
            )
    if record.claim.scope != scope:
        raise DispatchHold(
            "Shared hosted dispatch claim disagrees with the enrollment."
        )
    value = ledger.recover(record.claim)
    if record.send_id is not None:
        return Dispatch(record, ledger.acknowledged(record.claim, record.send_id))
    sent = DispatchRecord(
        claim=record.claim,
        sent_at=datetime.now(timezone.utc).isoformat(),
        send_id=uuid4().hex,
    )
    published = planning.publish(current, sent)
    if (
        published.record != sent
        or published.revision == current.revision
        or planning.read(scope.operation) != published
    ):
        raise DispatchHold(
            "Exact sent claim is uncertain. Reconcile without dispatching."
        )
    try:
        run_id = send(scope, value)
    except (OSError, RuntimeError, ValueError) as error:
        raise DispatchHold("Hosted dispatch acknowledgment is uncertain.") from error
    if type(run_id) is not int or not 0 < run_id < 2**63:
        raise DispatchHold("Hosted dispatch acknowledgment is uncertain.")
    assert sent.send_id is not None
    ledger.acknowledge(sent.claim, sent.send_id, run_id)
    return Dispatch(sent, run_id)

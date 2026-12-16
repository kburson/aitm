"""Reconciliation at the verified-delivery boundary, independent of board effects."""

import json
from collections.abc import Callable
from dataclasses import dataclass
from typing import Annotated, Literal

import rfc8785
from pydantic import Field

from .codec import decode_record
from .contract import Basis, Currency, Digest, Fact, Nat, Record, Ref, Scope, Story
from .ports import Authority, Sender
from .reduce import _before
from .shared import Split
from .store import Store, digest
from .strategy import Strategy


class Binding(Record):
    """Trusted host policy. Never obtain these pins from the journal or CLI."""

    strategies: Annotated[tuple[Strategy, ...], Field(min_length=1)]
    endpoint: Ref
    generation: Story
    attempt: Ref
    proof: Digest | None = None
    reviews: tuple[tuple[Ref, Digest], ...]
    validations: tuple[tuple[Ref, Digest], ...]
    currency: Currency
    accept_gaps: tuple[Basis, ...]
    consumers: tuple[tuple[Ref, tuple[Story, ...]], ...] = ()
    splits: tuple[Split, ...] = ()
    approved: tuple[Digest, ...] = ()
    capture_gaps: tuple[Ref, ...] = ()
    recovery_for: Digest | None = None
    owners: tuple[tuple[Basis, Ref], ...] = ()

    @property
    def delivery_pin(self):
        # Consent may expand on recovery. Source, proof and routing cannot.
        fixed = self.model_dump(
            mode="json", exclude={"accept_gaps", "recovery_for", "owners"}
        )
        return digest(rfc8785.dumps(fixed))

    @property
    def pin(self) -> bytes:
        return rfc8785.dumps(
            {"binding": self.model_dump(mode="json"), "version": "aitm.metrics/v2"}
        )

    @property
    def plan(self):
        return self.strategies[-1].revisions[-1].plan

    @property
    def identity(self):
        scope = self.plan.scope
        return dict(
            project=scope.project,
            root=scope.root,
            story=scope.story,
            cycle=self.plan.cycle,
            generation=self.generation,
            endpoint=self.endpoint,
        )

    @property
    def lineage(self):
        return [
            digest(rfc8785.dumps([s.pickup_ms, pin.model_dump(mode="json")]))
            for s in self.strategies
            for pin in s.revisions
        ]

    @property
    def key(self):
        return digest(rfc8785.dumps(self.identity))


class Usage(Record):
    """Trusted expected invocation pins and (original, invocation, quantity bytes) rows."""

    expected: tuple[tuple[Ref, Digest], ...] = ()
    rows: tuple[tuple[bytes, bytes, tuple[bytes, ...]], ...] = ()
    pricing: Digest | None = None
    cutoff_ms: Nat = 0
    receipts: tuple[Digest, ...] = ()
    supersedes: Digest | None = None

    def pin(self, binding: Binding) -> bytes:
        """Bind the exact price output and watermark to the selected delivery."""
        rows = sorted(
            {
                (digest(row), digest(call), tuple(map(digest, amounts)))
                for row, call, amounts in self.rows
            }
        )
        return rfc8785.dumps(
            dict(
                policy=binding.delivery_pin,
                usage=self.model_dump(mode="json", exclude={"rows"}),
                rows=rows,
            )
        )


class Stream(Record):
    plan: Digest
    producer: Ref
    observed: Nat
    head: Digest | None
    expected_head: Digest | None
    expected: Nat | None
    cutoff_ms: Nat | None
    gaps: tuple[Ref, ...]


@dataclass(frozen=True)
class Inventory:
    binding: Binding
    streams: tuple[Stream, ...]
    facts: tuple[Fact, ...]
    usage: Usage
    authority: Authority
    usage_gap: Ref | None = None


@dataclass(frozen=True)
class Outcome:
    state: Literal["held", "pending", "sealed"]
    reason: str = ""
    digest: str | None = None
    delivered: bool = False
    undisposed: tuple[str, ...] = ()
    owner: str | None = None
    recovery: str | None = None


class Undisposed(ValueError):
    """Known gap awaiting an explicit decision from the delivery authority."""

    def __init__(self, rows, delivered):
        self.outcome = Outcome(
            "held",
            "undisposed_gap",
            delivered=delivered,
            undisposed=tuple(row["basis"] for row in rows),
            owner=rows[0]["owner"],
            recovery="authorize_gaps",
        )
        super().__init__("undisposed_gap")


def check_dispositions(rows, *, delivered=False):
    pending = [row for row in rows if row["decision"] == "undisposed"]
    if pending:
        raise Undisposed(pending, delivered)


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def one(rows, reason):
    items = list(rows)
    require(len(items) == 1, reason)
    return items[0]


def gates(scope: Scope, proof: str, inventory: Inventory):
    """Pin all gates and list observed evidence before the notification effect."""
    b = inventory.binding
    p = b.plan
    require(
        scope == p.scope and proof and proof == b.proof and b.endpoint in p.routes,
        "wrong_scope",
    )
    rows = [
        f
        for f in inventory.facts
        if f.scope.story == scope.story
        and f.cycle == p.cycle
        and f.attempt == b.attempt
    ]
    verified = one(
        (
            f
            for f in rows
            if f.kind == "verification" and f.payload == proof and f.plan == p.revision
        ),
        "missing_verification",
    )
    gates = dict(b.reviews + b.validations)
    require(
        b.reviews
        and b.validations
        and len(gates) == len(b.reviews + b.validations)
        and set(p.gates) <= gates.keys(),
        "missing_gates",
    )
    require(
        all(
            f.operation in gates
            for f in rows
            if f.kind
            in {"validation_start", "validation_end", "review_start", "review_end"}
        ),
        "unexpected_gate",
    )
    for name, payload in gates.items():
        kind = "review" if (name, payload) in b.reviews else "validation"
        start, end = [
            one(
                (f for f in rows if f.operation == name and f.kind == kind + edge),
                "missing_gate",
            )
            for edge in ("_start", "_end")
        ]
        require(
            end.payload == payload and _before(start, end) and _before(end, verified),
            "unverified_gate",
        )
    expected = {a.assignment for a in p.assignments}
    observed = {
        kind: sorted(
            {
                f.assignment
                for f in inventory.facts
                if f.kind == kind and f.cycle == p.cycle
            }
        )
        for kind in ("assignment", "release")
    }
    issues = set(b.capture_gaps)
    issues.update(reason for s in inventory.streams for reason in s.gaps)
    for kind, ids in observed.items():
        if expected - set(ids):
            issues.add("missing_" + kind)
    return dict(
        **b.identity,
        policy=digest(b.pin),
        delivery_pin=b.delivery_pin,
        proof=proof,
        verification=verified.event,
        expected=sorted(expected),
        observed=observed,
        streams=[s.model_dump() for s in inventory.streams],
        gates=sorted(gates),
        gaps=sorted(issues),
    )


def prepare(scope: Scope, proof: str, inventory: Inventory):
    """Produce a private pre-send reconciliation. No persistence or effects."""
    from .reconcile import dispositions, projection, qualify_clock

    prepared = gates(scope, proof, inventory)
    result, amounts, details = projection(
        inventory, inventory.authority, prepared, preview=True
    )
    return dict(
        **prepared,
        **details,
        dispositions=dispositions(
            inventory.binding,
            (*qualify_clock(result.measures, prepared["gaps"]), *amounts),
            pending=True,
        ),
    )


def advance(
    intent_key: str,
    sender: Sender,
    store: Store,
    *,
    before_send: Callable,
    confirm: Callable,
    seal: Callable,
) -> Outcome:
    """Never trust a send result in lieu of authoritative endpoint readback."""
    try:
        frozen = store.intent(intent_key)
        require(frozen is not None, "missing_intent")
        with store.sending():
            previous = store.receipt(intent_key)
            state, raw = sender.lookup(intent_key)
            if state == "absent" and raw is None and previous is None:
                before_send(frozen)
                sent = sender.send(intent_key, frozen)
                state, raw = sender.lookup(intent_key)
                if state == "present" and sent is not None:
                    require(sent == raw, "receipt_conflict")
        if state != "present" or raw is None:
            return Outcome("pending", "acknowledgment_pending")
        require(previous is None or raw == previous, "receipt_conflict")
        ack = decode_record(raw, Fact)
        confirm(ack, frozen)
        return seal(ack, json.loads(frozen))
    except Undisposed as error:
        return error.outcome
    except OSError:
        return Outcome("pending", "readback_pending")
    except ValueError:
        return Outcome("held", "invalid_receipt_or_evidence")

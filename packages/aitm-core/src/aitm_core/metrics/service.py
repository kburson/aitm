"""Host-injected local metrics service. Never publishes or mutates native Close."""

import json
from collections.abc import Callable
from dataclasses import dataclass, replace
from sqlite3 import Error

import rfc8785

from aitm_core.delivery.aggregate_source import read_aggregate_close
from aitm_core.delivery.record import read_delivery_proof
from aitm_core.models.evidence import DeliveryVerified
from aitm_core.store.installation import Installation

from .close import (
    Binding,
    Inventory,
    Outcome,
    Stream,
    Usage,
    advance,
    gates,
    one,
    prepare,
    require,
)
from .codec import decode_record, encode, encode_record
from .contract import VERSION, Checkpoint, Coverage, Fact, Report
from .ports import Authority, Journal, Observer, Sender
from .reconcile import dispositions, projection
from .reduce import _before, _validate_plans, _validate_streams, _within
from .store import Store, digest, population
from .strategy import _validate, admit


@dataclass(frozen=True)
class Native:
    raw: bytes
    fact: DeliveryVerified


@dataclass(frozen=True)
class Service:
    binding: Binding
    store: Store
    authority: Authority
    journal: Journal
    observer: Observer
    sender: Sender
    native: Callable[[], Native | Installation]
    usage: Callable[[], Usage] = Usage

    def _proof(self):
        b = self.binding
        story = b.plan.scope.story
        source = self.native()
        require(source is not None, "missing_native")
        if isinstance(source, Native):
            proof = read_delivery_proof(source.raw, source.fact)
            require(proof is not None, "missing_native")
            identity = proof.review
            require(identity.attempt == b.attempt, "wrong_attempt")
            pin = proof.digest
        else:
            identity = read_aggregate_close(source, story).close
            require(
                identity.disposition == "delivered"
                and identity.workflow.terminal
                and identity.attempt is None,
                "unverified_aggregate",
            )
            pin = digest(identity.content)
        require(
            (identity.story, identity.generation, pin)
            == (story, b.generation, b.proof),
            "native_mismatch",
        )
        return pin

    def _plans(self):
        b = Binding.model_validate(self.binding)
        require(
            b.strategies and self.authority.authorize(b.pin) is True, "untrusted_policy"
        )
        plans = []
        for strategy in b.strategies:
            require(not _validate(strategy), "invalid_strategy")
            for pin in strategy.revisions:
                p = pin.plan
                require(
                    population(p.scope) == population(b.plan.scope)
                    and p.clock == b.plan.clock
                    and len(set(p.producers)) == len(p.producers)
                    and self.authority.authorize(encode_record(p)) is True,
                    "unauthorized_plan",
                )
                plans.append(p)
        require(len({p.cycle for p in plans}) == len(b.strategies), "repeated_cycle")
        return plans

    def enroll(self):
        plans = self._plans()
        self.store.claim(self.binding.plan.scope, self.binding.lineage)
        for p in plans:
            self.journal.enroll(encode_record(p))

    def _stream(self, p, producer, terminal):
        raw = encode_record(p)
        chain = self.journal.read(raw, producer, 0)
        head = None
        events = []
        for i, row in enumerate(chain, 1):
            f = decode_record(row, Fact)
            require(
                self.authority.authorize(row) is True
                and (f.plan, f.producer, f.sequence, f.previous, f.clock)
                == (p.revision, producer, i, head, p.clock)
                and _within(p.scope, f.scope.story)
                and f.precision in {"ms", "us", "ns"},
                "invalid_chain",
            )
            events.append(f)
            head = digest(row)
        expected = self.authority.checkpoint(raw, producer)
        gaps = []
        checkpoint = decode_record(expected, Checkpoint) if expected else None
        if terminal:
            observed = self.observer.terminal(raw, producer)
            if not observed or not checkpoint:
                gaps.append("missing_checkpoint")
            else:
                require(observed == expected, "conflicting_checkpoint")
        if checkpoint:
            cp = checkpoint
            require(
                (cp.scope, cp.plan, cp.cycle, cp.producer)
                == (p.scope, p.revision, p.cycle, producer)
                and cp.sequence >= len(chain)
                and all(f.at_ms <= cp.cutoff_ms for f in events),
                "invalid_checkpoint",
            )
            if cp.sequence > len(chain):
                gaps.append("missing_range")
            else:
                require(cp.head == head, "checkpoint_conflict")
        return events, Stream(
            plan=p.revision,
            producer=producer,
            observed=len(chain),
            head=head,
            expected_head=checkpoint.head if checkpoint else None,
            expected=checkpoint.sequence if checkpoint else None,
            cutoff_ms=checkpoint.cutoff_ms if checkpoint else None,
            gaps=tuple(gaps),
        )

    def _read(self, terminal=False):
        plans = self._plans()
        facts = []
        streams = []
        require(
            self.store.lineage(self.binding.plan.scope) == self.binding.lineage,
            "inactive_revision",
        )
        for p in plans:
            for producer in p.producers:
                events, stream = self._stream(p, producer, terminal)
                facts.extend(events)
                streams.append(stream)
        scope = self.binding.plan.scope
        require(
            not _validate_plans(scope, facts, plans) and not _validate_streams(facts),
            "invalid_history",
        )
        for strategy in self.binding.strategies:
            cycle = strategy.revisions[0].plan.cycle
            start = one(
                (
                    f
                    for f in facts
                    if f.kind == "pickup"
                    and f.scope.story == scope.story
                    and f.cycle == cycle
                ),
                "missing_pickup",
            )
            require(start.at_ms == strategy.pickup_ms, "pickup_mismatch")
        return Inventory(
            self.binding, tuple(streams), tuple(facts), Usage(), self.authority
        )

    def _with_usage(self, inv):

        try:
            usage = Usage.model_validate(self.usage())
            if usage != Usage():
                require(
                    self.authority.authorize(usage.pin(self.binding)) is True,
                    "untrusted_usage",
                )
        except (OSError, ValueError):
            return inv
        return replace(inv, usage=usage)

    def prepare(self):
        """Review frozen inputs and dispositions before an authorized notification."""
        b = self.binding
        scope = b.plan.scope
        inv = self._with_usage(self._read())
        prepared = prepare(scope, self._proof(), inv)
        own = [
            f
            for f in inv.facts
            if f.scope.story == scope.story and f.cycle == b.plan.cycle
        ]
        require(
            not any(
                f.kind in {"notification", "channel_ack", "handoff_ack"} for f in own
            ),
            "orphan_effect",
        )
        current = self.store.current(population(scope))
        reopens = [f for f in own if f.kind == "reopen"]
        if current:
            old = json.loads(current)
            cycles = old["report"]["cycles"]
            require(
                [c["cycle"] for c in cycles]
                == [s.revisions[-1].plan.cycle for s in b.strategies[:-1]],
                "history_mismatch",
            )
            previous = one(
                (
                    f
                    for f in inv.facts
                    if f.scope.story == scope.story
                    and f.cycle == cycles[-1]["cycle"]
                    and f.kind in {"channel_ack", "handoff_ack"}
                ),
                "missing_prior_ack",
            )
            _, manifest = self.store.export(old["digest"])
            require(
                digest(encode_record(previous)) == json.loads(manifest)["ack"],
                "prior_ack_changed",
            )
            start = one((f for f in own if f.kind == "pickup"), "missing_pickup")
            require(
                len(reopens) == 1
                and _before(previous, reopens[0])
                and _before(reopens[0], start),
                "missing_reopen",
            )
        else:
            require(len(b.strategies) == 1 and not reopens, "missing_history")
        return prepared

    def _preflight(self):
        return rfc8785.dumps(self.prepare())

    def _before_send(self, frozen):
        # A host may have persisted its notification before crashing. Only
        # that exact additional fact is permissible on a proven-absent retry.
        b = self.binding
        inv = self._read()
        notes = [
            f
            for f in inv.facts
            if f.cycle == b.plan.cycle
            and f.scope.story == b.plan.scope.story
            and f.kind == "notification"
        ]
        if not notes:
            require(self._preflight() == frozen, "preflight_changed")
            return
        note = one(notes, "notification_conflict")
        prepared = gates(b.plan.scope, self._proof(), inv)
        previous = json.loads(frozen)
        verified = one(
            (f for f in inv.facts if f.event == prepared["verification"]),
            "missing_verification",
        )
        require(
            (note.plan, note.route, note.operation, note.attempt, note.payload)
            == (b.plan.revision, b.endpoint, b.key, b.attempt, digest(frozen))
            and _before(verified, note),
            "notification_conflict",
        )
        self._check_prefix(previous, inv)
        require(
            sum(s["observed"] for s in previous["streams"]) + 1 == len(inv.facts),
            "preflight_changed",
        )

    def dispatch(self, occurrence: str):
        inv = self._read()
        p = self.binding.plan
        raw = self.observer.observe(encode_record(p), occurrence)
        require(raw and self.authority.authorize(raw) is True, "unsupported_dispatch")
        proposed = decode_record(raw, Fact)
        history = [f for f in inv.facts if f.cycle == p.cycle]
        require(
            not any(
                f.scope.story == p.scope.story
                and f.kind
                in {"channel_ack", "handoff_ack", "notification", "verification"}
                for f in history
            )
            and proposed.occurrence == occurrence
            and proposed.plan == p.revision
            and not any(
                f.assignment == proposed.assignment and f.kind == "assignment"
                for f in history
            ),
            "dispatch_conflict",
        )
        owner = one(
            (a for a in p.assignments if a.assignment == proposed.assignment),
            "unknown_assignment",
        )
        for predecessor in owner.predecessors:
            prior = [f for f in history if f.assignment == predecessor]
            start = one(
                (f for f in prior if f.kind == "assignment"), "missing_predecessor"
            )
            ends = [f for f in prior if f.kind == "release"]
            if ends:
                require(
                    len(ends) == 1
                    and start.plan == ends[0].plan
                    and _before(start, ends[0])
                    and ends[0].event in proposed.causes,
                    "invalid_release",
                )
        decision = admit(self.binding.strategies[-1], proposed, history)
        require(
            decision.admitted and not _validate_streams((*inv.facts, proposed)),
            "refused_dispatch",
        )
        stream = one(
            (
                s
                for s in inv.streams
                if (s.plan, s.producer) == (p.revision, proposed.producer)
            ),
            "invalid_producer",
        )
        require(
            (proposed.previous, proposed.sequence) == (stream.head, stream.observed + 1)
            and self.journal.append(raw) == "stored",
            "dispatch_not_stored",
        )
        return decision

    def _confirm(self, ack, frozen):
        b = self.binding
        p = b.plan
        kind = "channel_ack" if p.scope.root == p.scope.story else "handoff_ack"
        require(
            (
                ack.kind,
                ack.scope,
                ack.plan,
                ack.cycle,
                ack.attempt,
                ack.operation,
                ack.route,
                ack.payload,
            )
            == (
                kind,
                p.scope,
                p.revision,
                p.cycle,
                b.attempt,
                b.key,
                b.endpoint,
                digest(frozen),
            )
            and self.authority.authorize(encode_record(ack)) is True,
            "wrong_endpoint",
        )

    @staticmethod
    def _check_prefix(frozen, inv):
        for before, after in zip(frozen["streams"], inv.streams, strict=True):
            chain = [
                f
                for f in inv.facts
                if (f.plan, f.producer) == (after.plan, after.producer)
            ]
            n = before["observed"]
            require(
                (before["plan"], before["producer"]) == (after.plan, after.producer)
                and after.observed >= n
                and (not n or digest(encode_record(chain[n - 1])) == before["head"]),
                "changed_prefix",
            )

    def _seal(self, ack, frozen):
        b = self.binding
        scope = b.plan.scope
        population_key = population(scope)
        current = self.store.current(population_key)
        previous = json.loads(current) if current else None
        inv = self._with_usage(self._read(True))
        if ack not in inv.facts:
            return Outcome("pending", "missing_terminal_ack")
        require(
            all(f.cycle != ack.cycle or f == ack or _before(f, ack) for f in inv.facts),
            "reopen_required",
        )
        prepared = gates(scope, b.proof, inv)
        events = [
            f
            for f in inv.facts
            if f.scope.story == scope.story and f.cycle == ack.cycle
        ]
        verified = one(
            (f for f in events if f.event == frozen["verification"]),
            "verification_changed",
        )
        note = one(
            (f for f in events if f.kind == "notification"), "notification_conflict"
        )
        require(
            note.payload == ack.payload
            and _before(verified, note)
            and _before(note, ack)
            and note.event in ack.causes
            and (note.route, note.operation, note.attempt)
            == (ack.route, b.key, ack.attempt),
            "early_or_wrong_ack",
        )
        for s in inv.streams:
            if s.plan == b.plan.revision and (
                s.cutoff_ms is None or s.cutoff_ms < ack.at_ms
            ):
                prepared["gaps"] = sorted(set(prepared["gaps"]) | {"stale_checkpoint"})
        self._check_prefix(frozen, inv)
        result, amounts, details = projection(inv, self.authority, prepared)
        require(
            result.cycles
            and result.cycles[-1].ack_ms == ack.at_ms
            and len(result.cycles) == len(b.strategies),
            "invalid_cycles",
        )
        self.store.save_receipt(b.key, encode_record(ack))
        cutoff = max(result.cutoff_ms, inv.usage.cutoff_ms)
        measures = (
            tuple(m.model_copy(update={"cutoff_ms": cutoff}) for m in result.measures)
            + amounts
        )
        if prepared["gaps"]:
            measures = tuple(
                m.model_copy(
                    update=dict(
                        coverage=Coverage.PARTIAL,
                        verified=None,
                        observed=m.verified if m.basis != "concurrency" else None,
                        reasons=tuple(prepared["gaps"]),
                    )
                )
                if m.verified is not None
                else m
                for m in measures
            )
        manifest = rfc8785.dumps(
            dict(
                **prepared,
                **details,
                intervals=result.intervals,
                intent=ack.payload,
                ack=digest(encode_record(ack)),
                dispositions=dispositions(b, measures, pending=False),
            )
        )
        pin = digest(manifest)
        if previous:
            old = previous["report"]
            if old["manifest"] == pin:
                self.export(previous["digest"])
                return Outcome("sealed", digest=previous["digest"])
            require(
                old["cutoff_ms"] <= cutoff
                and old["cycles"]
                == [
                    cycle.model_dump() for cycle in result.cycles[: len(old["cycles"])]
                ],
                "stale_revision",
            )
        predecessor = previous["digest"] if previous else None
        report = Report(
            version=VERSION,
            scope=scope,
            plan=b.plan.revision,
            manifest=pin,
            calculation="metrics_v2",
            cutoff_ms=cutoff,
            predecessor=predecessor,
            pricing=inv.usage.pricing,
            cycles=result.cycles,
            measures=measures,
        )
        raw = encode(report)
        if not self.store.seal(population_key, predecessor, raw, manifest):
            return Outcome("held", "concurrent_revision")
        return Outcome("sealed", digest=json.loads(raw)["digest"])

    def reconcile(self):
        try:
            b = self.binding
            if not self.store.intent(b.key):
                self.store.save_intent(b.key, self._preflight())
            return self.recover()
        except (OSError, Error):
            return Outcome("pending", "intent_pending")
        except ValueError:
            return Outcome("held", "unverified_delivery")

    def recover(self):
        try:
            b = self.binding
            frozen = self.store.intent(b.key)
            require(
                frozen and json.loads(frozen)["policy"] == digest(b.pin),
                "intent_mismatch",
            )
            return advance(
                b.key,
                self.sender,
                self.store,
                before_send=self._before_send,
                confirm=self._confirm,
                seal=self._seal,
            )
        except ValueError:
            return Outcome("held", "missing_or_changed_intent")
        except (OSError, Error):
            return Outcome("pending", "store_pending")

    def export(self, pin: str):
        raw, manifest = self.store.export(pin)
        require(
            json.loads(raw)["report"]["scope"]
            == self.binding.plan.scope.model_dump(mode="json", exclude_defaults=True),
            "scope_mismatch",
        )
        return raw, manifest

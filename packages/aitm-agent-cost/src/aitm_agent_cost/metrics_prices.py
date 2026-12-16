"""Private v2 reconciliation. The host independently authenticates Pins.

Expected entries bind each occurrence to the hash of one Usage invocation.
A trusted receipt hash attests independent verification for a bill, or the
provider's own evidence for a report. One charge must identify one whole
invocation. The host keeps native receipts, subscription and allocation data
local. A correction produces a new card and selection, never an in-place edit.
"""

from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction
from hashlib import sha256
from typing import Literal

_UNSUPPORTED = "Agent Cost requires Core metrics v2 for pricing"

try:
    from aitm_core.metrics.codec import decode_record, encode_record
    from aitm_core.metrics.contract import (
        VERSION,
        Basis,
        Currency,
        DecimalText,
        Digest,
        Nat,
        Quantity,
        Record,
        Ref,
        Unit,
    )
    from aitm_usage.effort.metrics_invocations import Invocation, decode
except ModuleNotFoundError as error:
    if error.name != "aitm_core.metrics":
        raise
    raise RuntimeError(_UNSUPPORTED) from None

if VERSION != "aitm.metrics/v2":
    raise RuntimeError(_UNSUPPORTED)

_SCALE = 10**12


class _Pinned(Record):
    @property
    def digest(self):
        return sha256(self.model_dump_json().encode()).hexdigest()


class Rate(Record):
    """Currency units per million. Effective at request start, end exclusive."""

    provider: Literal["codex", "claude", "grok"]
    model: str
    tier: Ref
    start_ms: Nat
    end_ms: Nat
    new: DecimalText
    cached: DecimalText
    output: DecimalText
    write_5m: DecimalText | None = None
    write_1h: DecimalText | None = None
    creation: DecimalText | None = None

    def applies(self, row: Invocation):
        return (self.provider, self.model, self.tier) == (
            row.provider,
            row.model,
            row.tier,
        ) and self.start_ms <= row.start_ms < self.end_ms


class Card(_Pinned):
    currency: Currency
    source: Digest
    watermark_ms: Nat
    rates: tuple[Rate, ...]
    predecessor: Digest | None = None


class Receipt(_Pinned):
    occurrence: Ref | None
    source: Digest
    charge: Ref
    basis: Literal["billed", "reported"]
    amount: DecimalText
    currency: Currency
    watermark_ms: Nat


class Pins(Record):
    expected: tuple[tuple[Ref, Digest], ...]
    currency: Currency
    cutoff_ms: Nat
    card: Card | None = None
    trusted_receipts: tuple[Digest, ...] = ()


@dataclass(frozen=True, slots=True)
class Row:
    occurrence: str
    invocation: bytes
    quantities: tuple[bytes, ...]
    receipts: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class Summary:
    coverage: str
    verified: str | None = None
    observed: str | None = None
    missing: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class Result:
    pins: Pins
    rows: tuple[Row, ...]
    missing: tuple[str, ...]

    @property
    def pricing(self):
        return self.pins.card.digest if self.pins.card else None

    def summary(self, basis: str) -> Summary:
        dimension = Basis(basis)
        missing = list(self.missing)
        values = []
        for row in self.rows:
            for raw in row.quantities:
                q = decode_record(raw, Quantity)
                if q.basis == dimension:
                    values.append(Fraction(q.value))
                    break
            else:
                missing.append(row.occurrence)
        gaps = tuple(sorted(missing))
        if not values:
            return Summary("unknown", missing=gaps)
        total = sum(values)
        value = (
            _money(total, dimension == Basis.ESTIMATED)
            if dimension.unit == Unit.MONEY
            else str(total)
        )
        if value is None:
            return Summary(
                "unknown", missing=tuple(sorted(key for key, _ in self.pins.expected))
            )
        if gaps:
            return Summary("partial", observed=value, missing=gaps)
        return Summary("complete", verified=value)

    @property
    def billed(self):
        return self.summary("billed")

    @property
    def reported(self):
        return self.summary("reported")

    @property
    def estimated(self):
        return self.summary("estimated")


def _money(amount: Fraction, estimate=False):
    # #493 exact picodollar boundary. Never round a component or guess a
    # provider policy when no exact tick exists.
    ticks = amount * _SCALE
    if ticks.denominator != 1 or not 0 <= ticks < 2**53:
        return None
    whole, part = divmod(int(ticks), _SCALE)
    decimals = f"{part:012d}".rstrip("0").ljust(6 if estimate else 0, "0")
    return f"{whole}.{decimals}".rstrip(".")


def _estimate(row: Invocation, pins: Pins):
    card = pins.card
    if not card or card.currency != pins.currency or card.watermark_ms > pins.cutoff_ms:
        return None
    matches = [rate for rate in card.rates if rate.applies(row)]
    # Codex _Counts.read refuses nonzero creation. No separate write rate.
    writes = 0 if row.provider == "codex" else row.cache_write
    if len(matches) != 1 or None in (row.new, row.cached, row.output, writes):
        return None
    rate = matches[0]
    buckets = [
        (row.new - writes, rate.new),
        (row.cached, rate.cached),
        (row.output, rate.output),
    ]
    if row.provider == "claude":
        buckets.extend(
            [
                (row.tokens.cache_write_5m_tokens, rate.write_5m),
                (row.tokens.cache_write_1h_tokens, rate.write_1h),
            ]
        )
    elif row.provider == "grok":
        buckets.append((row.cache_write, rate.creation))
    amount = Fraction()
    for count, unit in buckets:
        if count:
            if unit is None:
                return None
            amount += count * Fraction(unit)
    return _money(amount / 1_000_000, True)


def _inventory(invocations, pins):
    expected = dict(pins.expected)
    if len(expected) != len(pins.expected) or len(set(expected.values())) != len(
        expected
    ):
        raise ValueError("ambiguous expected inventory")
    seen = set()
    calls = {}
    for raw in sorted(set(invocations)):
        row = decode(raw)
        if (
            expected.get(row.occurrence) != sha256(raw).hexdigest()
            or row.watermark_ms > pins.cutoff_ms
        ):
            raise ValueError("untrusted or late invocation")
        identities = {("source", row.source), (row.provider, row.invocation)}
        if seen & identities:
            raise ValueError("reused invocation")
        seen.update(identities)
        calls[row.occurrence] = (raw, row)
    return calls


def _charges(receipts, pins, calls):
    """Reject ambiguous alternatives within each independent money basis."""
    charges = defaultdict(set)
    groups = defaultdict(list)
    for receipt in set(receipts):
        if receipt.digest not in pins.trusted_receipts:
            continue
        charges[receipt.basis, receipt.charge].add(receipt.digest)
        if receipt.occurrence in calls:
            groups[receipt.occurrence, receipt.basis].append(receipt)
    accepted = {}
    for key, group in groups.items():
        receipt = group[0]
        _, row = calls[receipt.occurrence]
        if (
            len(group) == 1
            and len(charges[receipt.basis, receipt.charge]) == 1
            and receipt.source == row.source
            and row.end_ms <= receipt.watermark_ms <= pins.cutoff_ms
            and receipt.currency == pins.currency
        ):
            accepted[key] = receipt
        else:
            accepted[key] = None
    return accepted


def _amount(row, basis, charges, pins):
    key = (row.occurrence, basis)
    receipt = charges.get(key)
    if key in charges and not receipt:
        return None
    amount = Fraction(receipt.amount) if receipt else None
    if basis == Basis.REPORTED and row.grok_cost_usd_ticks is not None:
        # Usage README: Grok's native reporting unit is 10^-10 USD.
        reported = Fraction(row.grok_cost_usd_ticks, 10**10)
        if pins.currency != "USD" or amount not in (None, reported):
            return None
        amount = reported
    return None if amount is None else _money(amount)


def price(invocations, rate_pins: Pins, receipts) -> Result:
    """Return per-occurrence canonical #1200 quantities for the trusted join."""
    pins = Pins.model_validate(rate_pins)
    calls = _inventory(invocations, pins)
    charges = _charges((Receipt.model_validate(r) for r in receipts), pins, calls)
    rows = []
    for key, (raw, row) in sorted(calls.items()):
        quantities = []
        evidence = []
        for basis in (
            Basis.NEW,
            Basis.CACHED,
            Basis.OUTPUT,
            Basis.CACHE_WRITE,
            Basis.REASONING,
            Basis.TOTAL,
        ):
            value = getattr(row, basis.value)
            if value is not None:
                quantities.append(
                    encode_record(
                        Quantity(basis=basis, unit=Unit.TOKENS, value=str(value))
                    )
                )
        for basis in (Basis.BILLED, Basis.REPORTED, Basis.ESTIMATED):
            amount = (
                _estimate(row, pins)
                if basis == Basis.ESTIMATED
                else _amount(row, basis, charges, pins)
            )
            if amount is not None:
                receipt = charges.get((key, basis))
                if receipt:
                    evidence.append(receipt.digest)
                quantities.append(
                    encode_record(
                        Quantity(
                            basis=basis,
                            unit=Unit.MONEY,
                            value=amount,
                            currency=pins.currency,
                            price=pins.card.digest
                            if basis == Basis.ESTIMATED
                            else None,
                        )
                    )
                )
        rows.append(Row(key, raw, tuple(quantities), tuple(evidence)))
    return Result(
        pins, tuple(rows), tuple(sorted(dict(pins.expected).keys() - calls.keys()))
    )

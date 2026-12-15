"""Reproduce approved planning snapshots and prepare optional Core evidence."""

import json
from collections.abc import Mapping
from dataclasses import dataclass
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
from types import MappingProxyType
from uuid import UUID

from aitm_core.usage import UsageObservation, UsageSource, ingest_usage
from aitm_usage.effort.core_export import build_core_export, render_core_bundle
from aitm_usage.effort.pinned_inputs import read_inputs
from aitm_usage.effort.pinned_report import canonical, reopen_pinned_report

from . import EVENT, NAME

_COLUMNS = ("cached_input", "new_input", "output")
_WINDOW = ("window_start_utc", "window_end_utc", "cutoff_utc")


@dataclass(frozen=True)
class Pin:
    """Protected caller selection, authenticated independently of candidate files."""

    story: int
    artifact: str
    report: str
    window: tuple[str, str, str]
    rate_card: Path
    rate_sha256: str
    inputs_sha256: str
    bundle_sha256: str


@dataclass(frozen=True)
class Totals:
    tokens: tuple[int | None, ...]
    priced: int
    unpriced: int
    held: int
    picodollars: int | None
    complete: bool

    def __post_init__(self):
        if self.picodollars is not None and not 0 <= self.picodollars < 2**53:
            raise ValueError("Subtotal outside exact picodollar range")


@dataclass(frozen=True)
class Direct:
    project: UUID
    story: int
    totals: Totals
    observation: UsageObservation
    coverage: Mapping[str, str | int | None]
    hold_reasons: tuple[str, ...]

    def submit(self, project: UUID, source: UsageSource):
        """The host binds project to the backend and supplies a Core-owned operation."""
        if (
            project,
            source.story,
            source.extension,
            source.event_type,
            source.version,
        ) != (self.project, self.story, NAME, EVENT, 1):
            raise ValueError("Wrong destination or producer")
        return ingest_usage(source, self.observation)


@dataclass(frozen=True)
class Report:
    direct: tuple[Direct, ...]
    inclusive: Totals


def _ticks(amount: str) -> int:
    numerator, denominator = Decimal(amount).as_integer_ratio()
    ticks, remainder = divmod(numerator * 10**12, denominator)
    if remainder or not 0 <= ticks < 2**53:
        raise ValueError("Price outside exact picodollar range")
    return ticks


def _subtotal(values):
    known = [v for v in values if v is not None]
    return sum(known) if known else None


def _totals(report, proof, wire):
    compatible = {
        row["row_sha256"] for row in proof["rows"] if row["status"] == "compatible"
    }
    prices = []
    for raw in wire.splitlines():
        if sha256(raw).hexdigest() in compatible:
            amount = json.loads(raw)["price"]["usd"]
            if amount is not None:
                prices.append(_ticks(amount))
    held = len(proof["rows"]) - len(compatible)
    unpriced = len(compatible) - len(prices)
    complete = report["cost_eligible"] and not held and not unpriced
    amount = sum(prices) if prices or complete else None
    if complete and _ticks(report["api_estimate_usd"]) != amount:
        raise ValueError("Report and wire totals disagree")
    return Totals(
        tuple(report["tokens"][key] for key in _COLUMNS),
        len(prices),
        unpriced,
        held,
        amount,
        complete,
    )


def _direct(repo, project, pin, key, sources, attempts):
    args = (repo, pin.artifact, project, pin.story, pin.report)
    envelope = reopen_pinned_report(*args)
    manifest = envelope["manifest"]
    if (
        tuple(manifest["window"][k] for k in _WINDOW) != pin.window
        or manifest["rate_sha256"] != pin.rate_sha256
        or sha256(canonical(manifest["inputs"])).hexdigest() != pin.inputs_sha256
    ):
        raise ValueError("Unapproved inputs, window or rate")
    files = build_core_export(*args, pin.rate_card, key)
    digest = sha256(render_core_bundle(files)).hexdigest()
    proof = json.loads(files["provenance.json"])
    if (
        digest != pin.bundle_sha256
        or sha256(canonical(envelope)).hexdigest() != proof["report_sha256"]
    ):
        raise ValueError("Unapproved export")
    report = envelope["report"]
    identities = {row["source"] for row in proof["rows"]}
    roster = {turn["attempt"] for turn in report["turns"]}
    if attempts is not None:
        inputs = read_inputs(
            repo, project, pin.story, manifest["planning_commit"], manifest["window"]
        )
        if inputs.manifest != manifest["inputs"]:
            raise ValueError("Changed coverage inputs")
        if inputs.coverage:
            roster.update(item["attempt"] for item in inputs.coverage["attempts"])
    if sources & identities or (attempts is not None and attempts & roster):
        raise ValueError("Overlapping story evidence")
    sources.update(identities)
    if attempts is not None:
        attempts.update(roster)
    totals = _totals(report, proof, files["usage.jsonl"])
    value = UsageObservation(
        receipt_id=pin.report,
        unit="standard-api-equivalent-usd-picodollars",
        quantity=totals.picodollars,
        availability="estimated"
        if totals.complete
        else "unknown"
        if totals.picodollars is None
        else "partial",
        source_digest=digest,
        proof_refs=(
            "report:" + proof["report_sha256"],
            "rate:" + pin.rate_sha256,
            "wire:" + proof["wire_sha256"]["usage.jsonl"],
        ),
    )
    return Direct(
        project,
        pin.story,
        totals,
        value,
        MappingProxyType(report["coverage"]),
        tuple(report["cost_hold_reasons"]),
    )


def reconcile(
    repository: Path,
    project: UUID,
    members: set[int],
    pins: list[Pin],
    scope_key: bytes,
) -> Report:
    """Select one immutable snapshot per approved member. No writes or history sums."""
    if (
        not members
        or any(type(n) is not int or n <= 0 for n in members)
        or len(members) != len(pins)
        or {p.story for p in pins} != members
        or len({(p.window, p.rate_sha256) for p in pins}) != 1
    ):
        raise ValueError("Require exactly one aligned report per member")
    sources, attempts = set(), set() if len(pins) > 1 else None
    direct = tuple(
        _direct(repository, project, p, scope_key, sources, attempts) for p in pins
    )
    rows = [d.totals for d in direct]
    inclusive = Totals(
        tuple(
            _subtotal(column)
            for column in zip(*(row.tokens for row in rows), strict=True)
        ),
        sum(r.priced for r in rows),
        sum(r.unpriced for r in rows),
        sum(r.held for r in rows),
        _subtotal(r.picodollars for r in rows),
        all(r.complete for r in rows),
    )
    return Report(direct, inclusive)

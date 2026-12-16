"""Reduce authenticated worker histories and original provider occurrences."""

import json
from collections import defaultdict
from decimal import Decimal, localcontext
from graphlib import TopologicalSorter

from .close import Inventory, require
from .codec import decode_record, encode_record
from .contract import Basis, Contribution, Coverage, Measure, Quantity, Unit
from .ports import Authority
from .reduce import _within, reduce_scope
from .roster import Roster, _assemble
from .shared import allocate
from .store import digest
from .strategy import classify


def _workers(inv):
    histories = {}
    holds = set()
    unknown = set()
    rows = []
    b = inv.binding
    for strategy in b.strategies:
        current = strategy.revisions[-1].plan
        events = {f.event: f for f in inv.facts if f.cycle == current.cycle}
        graph = TopologicalSorter()
        last = {}
        for f in events.values():
            key = f.plan, f.producer
            graph.add(
                f.event, *(c for c in f.causes if c in events), *last.get(key, ())
            )
            last[key] = (f.event,)
        ordered = sorted(
            (events[k] for k in graph.static_order()), key=lambda f: f.at_ms
        )
        history = _assemble(current.assignments, ordered, set())
        comparison = classify(strategy, history, history.intervals)
        unknown.update(comparison.unknown_stories)
        holds.update(
            d.reason
            for d in comparison.drift
            if d.reason not in {"exclusive_conflict", "shared_work"}
        )
        for pin in strategy.revisions:
            workers = tuple(
                w for w in history.assignments if w.start.plan == pin.plan.revision
            )
            histories[pin.plan.revision] = Roster(workers, history.gaps)
        for worker in history.assignments:
            require(worker.start.plan == worker.release.plan, "revision_crossing")
            for kind in ("occupancy", "idle", "engagement"):
                for start, end in getattr(worker, kind):
                    consumers = (
                        dict(b.consumers).get(start.occurrence, ())
                        if kind == "engagement"
                        else ()
                    )
                    if (
                        kind == "engagement"
                        and not worker.owner.exclusive
                        and not consumers
                    ):
                        holds.add("missing_consumers")
                    rows.append(
                        Contribution(
                            scope=start.scope,
                            plan=start.plan,
                            cycle=start.cycle,
                            actor=start.actor,
                            attempt=start.attempt,
                            assignment=start.assignment,
                            source=start.source,
                            occurrence=start.occurrence,
                            kind=kind,
                            start_ms=start.at_ms,
                            end_ms=end.at_ms,
                            consumers=consumers,
                        )
                    )
    return histories, holds, unknown, rows


def _join(inv: Inventory, rows, authority: Authority):
    usage = inv.usage
    expected = dict(usage.expected)
    require(len(expected) == len(usage.expected), "duplicate_inventory")
    originals = {row.occurrence: row for row in rows}
    seen = set()
    identities = set()
    for raw, invocation, quantities in sorted(set(usage.rows)):
        original = decode_record(raw, Contribution)
        key = original.occurrence
        require(
            key not in seen and expected.get(key) == digest(invocation),
            "unexpected_invocation",
        )
        seen.add(key)
        call = json.loads(invocation)
        require(
            isinstance(call, dict)
            and call.get("provider") in {"codex", "claude", "grok"}
            and json.dumps(call, sort_keys=True, separators=(",", ":")).encode()
            == invocation
            and call.get("version") == "aitm.invocation/v2"
            and all(
                call.get(k) == getattr(original, k)
                for k in (
                    "occurrence",
                    "source",
                    "attempt",
                    "assignment",
                    "actor",
                    "start_ms",
                    "end_ms",
                )
            )
            and original.actor
            and original.assignment
            and original.end_ms <= call.get("watermark_ms", -1) <= usage.cutoff_ms,
            "invocation_mismatch",
        )
        identity = call.get("provider"), call.get("invocation")
        require(
            all(identity)
            and identity not in identities
            and original.source not in identities,
            "duplicate_invocation",
        )
        identities.update((identity, original.source))
        require(
            not original.quantities
            and (
                originals.get(key) == original
                if key in originals
                else original.kind == "invocation"
            ),
            "original_conflict",
        )
        amounts = tuple(decode_record(q, Quantity) for q in quantities)
        require(
            len({q.basis for q in amounts}) == len(amounts)
            and all(
                (not q.currency or q.currency == inv.binding.currency)
                and (not q.price or q.price == usage.pricing)
                for q in amounts
            ),
            "incompatible_price",
        )
        joined = original.model_copy(update={"quantities": amounts})
        require(
            authority.authorize(encode_record(joined)) is True, "unauthorized_amount"
        )
        originals[key] = joined
    return tuple(originals.values()), sorted(expected.keys() - seen)


def _amounts(inv, allocation, missing, gaps):
    b = inv.binding
    usage = inv.usage
    scope = b.plan.scope
    slices = [
        s
        for s in allocation.slices
        if s.occurrence in dict(usage.expected) and _within(scope, s.scope.story)
    ]
    for view, selected in (
        ("inclusive", slices),
        ("direct", [s for s in slices if s.scope.story == scope.story]),
        ("shared", [s for s in slices if s.scope.story == scope.story and s.consumers]),
        ("descendant", [s for s in slices if s.scope.story != scope.story]),
    ):
        if view == "inclusive" or selected:
            yield from _measures(b, usage, selected, missing, gaps, view)


def _measures(b, usage, slices, missing, gaps, view):
    for basis in Basis:
        if basis.unit not in {Unit.TOKENS, Unit.MONEY}:
            continue
        reasons = set(gaps)
        if not usage.expected and not gaps:
            reasons.add("unsupported_usage")
        if missing:
            reasons.add("missing_invocation")
        values = [q.value for s in slices for q in s.quantities if q.basis == basis]
        if len(values) != len(slices) or not values:
            reasons.add("missing_" + basis.value)
        with localcontext() as ctx:
            ctx.prec = 80
            amount = format(sum(map(Decimal, values)), "f") if values else None
        yield Measure(
            basis=basis,
            view=view,
            unit=basis.unit,
            currency=b.currency if basis.unit == Unit.MONEY else None,
            price=usage.pricing if basis == Basis.ESTIMATED else None,
            coverage=Coverage.COMPLETE
            if not reasons
            else Coverage.PARTIAL
            if values
            else Coverage.UNKNOWN,
            cutoff_ms=usage.cutoff_ms,
            reasons=tuple(sorted(reasons)),
            verified=amount if not reasons else None,
            observed=amount if reasons else None,
        )


def projection(inv: Inventory, authority: Authority, prepared, *, preview=False):
    b = inv.binding
    plans = [pin.plan for strategy in b.strategies for pin in strategy.revisions]
    histories, holds, unknown, rows = _workers(inv)
    try:
        originals, missing = _join(inv, rows, authority)
        extra = {inv.usage_gap} if inv.usage_gap else set()
    except (ValueError, TypeError):
        originals, missing = tuple(rows), sorted(dict(inv.usage.expected))
        extra = {"invalid_usage"}
    allocation = allocate(
        plans, histories, originals, splits=b.splits, approved=set(b.approved)
    )
    # Preserve event IDs and causes for ordering without counting raw activity twice.
    facts = [
        f.model_copy(update={"kind": "allocated"})
        if f.kind.rpartition("_")[0] in {"occupancy", "engagement", "idle"}
        else f
        for f in inv.facts
    ]
    scope = b.plan.scope
    timing = set(prepared["gaps"])
    gaps = holds | timing
    if scope.story in unknown:
        gaps.add("unresolved_attribution")
    result = reduce_scope(
        scope,
        facts,
        originals,
        plans=plans,
        timing_gaps=timing,
        effort_gaps=gaps,
        roster=histories,
        splits=b.splits,
        approved=set(b.approved),
        preview=preview,
    )
    gaps.update(allocation.gaps.get(scope.story, ()))
    # A host checkpoint covers the clock. Provider inventory and per-row
    # attribution are independently pinned, so only their own gaps apply.
    accepted = {s.occurrence for s in allocation.slices}
    if set(dict(inv.usage.expected)) - accepted - set(missing):
        extra.add("unverified_attribution")
    extra.update(
        set(allocation.gaps.get(scope.story, ()))
        & {"unallocated_shared", "exclusive_conflict"}
    )
    extra.update(holds & {"missing_consumers"})
    amounts = tuple(_amounts(inv, allocation, missing, extra))
    return (
        result,
        amounts,
        dict(
            effort_gaps=sorted(gaps),
            usage_cutoff=inv.usage.cutoff_ms,
            pricing=inv.usage.pricing,
            receipts=inv.usage.receipts,
            expected_invocations=inv.usage.expected,
            usage_pin=digest(inv.usage.pin(b)),
            unknown_stories=sorted(unknown),
            missing_invocations=missing,
            originals=[digest(encode_record(row)) for row in originals],
            references=allocation.references,
            allocation_gaps={str(k): v for k, v in allocation.gaps.items()},
        ),
    )


def qualify_clock(measures, gaps):
    """Apply the same missing-stream rule before and after acknowledgment."""
    if not gaps:
        return tuple(measures)
    return tuple(
        m.model_copy(
            update=dict(
                coverage=Coverage.PARTIAL,
                verified=None,
                observed=m.verified if m.basis != Basis.CONCURRENCY else None,
                reasons=tuple(gaps),
            )
        )
        if m.verified is not None or m.reasons == ("pending_ack",)
        else m
        for m in measures
    )


def dispositions(binding, measures, *, pending):
    issues = defaultdict(set)
    for m in measures:
        issues[m.basis].update(m.reasons)
    result = []
    for basis in Basis:
        if basis not in issues:
            issues[basis].add("unobserved")
        reasons = sorted(issues[basis] - ({"pending_ack"} if pending else set()))
        waiting = pending and not reasons
        consent = basis in binding.accept_gaps
        result.append(
            dict(
                basis=basis.value,
                decision="pending_ack"
                if waiting
                else ("accept_gap" if consent else "undisposed")
                if reasons
                else "verified",
                reasons=reasons,
                owner=dict(binding.owners).get(basis, binding.plan.integration_owner),
                recovery="recover_provider"
                if basis.unit in {Unit.MONEY, Unit.TOKENS}
                else "recover_journal",
            )
        )
    return result

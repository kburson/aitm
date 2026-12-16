"""Controlled board, no GitHub connection or provider credentials."""

from dataclasses import replace
from decimal import Decimal
from hashlib import sha256

import pytest
import rfc8785
from aitm_core.metrics.codec import TrustedPin

from aitm_github.host import METRICS_FIELDS
from aitm_github.metrics_projection import Board, Held, Target, current, publish
from aitm_github.project import metrics_preview

scope = dict(project="sample", root=18, story=18, tree="a" * 64)
fields = tuple(
    (name, str(i), kind) for i, (name, kind) in enumerate(METRICS_FIELDS.items())
)
target = Target("sample", 18, "project-id", "item-id", "USD", fields)
before = (("Estimate", Decimal("3.5")), ("Estimate basis", "agent-hours"))


def report(
    ms=180,
    predecessor=None,
    currency="USD",
    partial=False,
    calculation="metrics_v2",
    billed_cutoff=540,
):
    def measure(name, unit, value, **extra):
        return dict(
            basis=name,
            unit=unit,
            cutoff_ms=540,
            coverage="complete",
            verified=value,
            **extra,
        )

    measures = [
        measure("actual", "ms", ms),
        measure("user_only", "ms", 0),
        measure("parked", "ms", 540 - ms),
        measure("effort", "agent_ms", 540, subject="worker"),
        measure("effort", "agent_ms", 540),
        measure("estimated", "money", "3.0", currency="USD", price="b" * 64),
    ]
    if partial:
        measures.append(
            dict(
                basis="billed",
                unit="money",
                currency=currency,
                coverage="partial",
                observed="5",
                reasons=["gap"],
                cutoff_ms=540,
            )
        )
    else:
        measures.append(measure("billed", "money", "0.000020", currency=currency))
    measures[-1]["cutoff_ms"] = billed_cutoff
    body = dict(
        version="aitm.metrics/v2",
        scope=scope,
        calculation=calculation,
        plan="a" * 64,
        manifest="c" * 64,
        pricing="b" * 64,
        cutoff_ms=540,
        cycles=[dict(cycle="first", pickup_ms=0, ack_ms=540)],
        measures=measures,
    )
    if predecessor:
        body["predecessor"] = predecessor
    digest = sha256(rfc8785.dumps(body)).hexdigest()
    return rfc8785.dumps(dict(report=body, digest=digest)), TrustedPin(
        **scope, version=body["version"], digest=digest
    )


class Fixture:
    def __init__(self, source=None, **kwargs):
        raw, pin = source or report()
        self.board = Board(target, pin, "new", before, exclusive=True, **kwargs)
        self.plan = metrics_preview(raw, pin, self.board)
        self.writes = []
        self.interrupt = 0

    def read(self):
        return self.board

    def commit(self, expected, updated):
        if expected != self.board:
            raise Held("race")
        self.board = updated
        self.writes.append(dict(updated.values))
        if len(self.writes) == self.interrupt:
            raise OSError("lost response")


@pytest.mark.parametrize("ms,rounded", [(180, "0.0000"), (540, "0.0002")])
def test_exact_readback(ms, rounded):
    f = Fixture(report(ms))
    p = f.plan
    assert p.before == before and dict(p.exact) == {
        "Actual": ms,
        "Agent Effort": 540,
        "Cost": "0.000020",
    }
    values = dict(publish(p, f))
    assert values["Actual"] == Decimal(rounded)
    assert values["Agent Effort"] == Decimal("0.0002")
    assert values["Cost"] == Decimal("0.000020")
    assert values["Cost basis"] == "verified billed USD"
    assert values["Estimate basis"] == "agent-hours" and values["Estimate"] == Decimal(
        "3.5"
    )
    assert f.writes[0] == dict(before)
    assert all(row["Metrics state"] == "pending" for row in f.writes[1:-1])
    assert values["Metrics state"] == "current"
    assert values["Report revision"] == p.pin.digest
    assert current(p, f) == p.after
    n = len(f.writes)
    publish(p, f)
    assert len(f.writes) == n


def test_every_lost_response_recovers_or_rolls_back():
    sample = Fixture()
    publish(sample.plan, sample)
    for i in range(1, len(sample.writes) + 1):
        for rollback in (True, False):
            f = Fixture()
            f.interrupt = i
            with pytest.raises(OSError):
                publish(f.plan, f)
            if i < len(sample.writes):
                with pytest.raises(Held):
                    current(f.plan, f)
            result = publish(f.plan, f, rollback=rollback)
            assert result == (before if rollback else f.plan.after)
            if not rollback:
                assert f.writes == sample.writes
            raw, pin = report(540, f.plan.pin.digest)
            f.board = replace(f.board, latest=pin)
            successor = metrics_preview(raw, pin, f.board)
            publish(successor, f)
            assert dict(current(successor, f))["Actual"] == Decimal("0.0002")


def test_concurrent_edit_holds_rollback_and_replay():
    f = Fixture()
    f.interrupt = 4
    with pytest.raises(OSError):
        publish(f.plan, f)
    f.board = replace(f.board, values=(("Actual", Decimal(99)),))
    for rollback in (True, False):
        with pytest.raises(Held):
            publish(f.plan, f, rollback=rollback)
    assert len(f.writes) == 4


@pytest.mark.parametrize("partial,currency", [(True, "USD"), (False, "EUR")])
def test_successor_clears_old_cost_only(partial, currency):
    f = Fixture()
    publish(f.plan, f)
    raw, pin = report(540, f.plan.pin.digest, currency, partial)
    f.board = replace(f.board, latest=pin)
    with pytest.raises(Held):
        current(f.plan, f)
    with pytest.raises(Held):
        publish(f.plan, f)
    p = metrics_preview(raw, pin, f.board)
    values = dict(publish(p, f))
    assert "Cost" not in values
    assert values["Cost coverage"] == ("partial" if partial else "unknown")
    assert values["Actual"] == Decimal("0.0002")
    assert publish(p, f, rollback=True) == f.plan.after
    with pytest.raises(Held):
        current(f.plan, f)


@pytest.mark.parametrize(
    "change",
    [
        dict(provenance="2026-12-15 reconstruction"),
        dict(provenance="legacy"),
        dict(values=before + (("Actual", Decimal(0)),)),
        dict(target=replace(target, fields=fields[:-1])),
        dict(target=replace(target, fields=fields[:-1] + (fields[0],))),
        dict(target=replace(target, story=19)),
        dict(exclusive=False),
    ],
)
def test_held_preview_keeps_preimage(change):
    f = Fixture()
    f.board = replace(f.board, **change)
    p = metrics_preview(*report(), f.board)
    assert p.before == f.board.values
    with pytest.raises(Held):
        publish(p, f)
    assert not f.writes


def test_unowned_rollback_and_tampered_preview():
    f = Fixture()
    with pytest.raises(Held):
        publish(f.plan, f, rollback=True)
    with pytest.raises(Held):
        publish(replace(f.plan, after=()), f)
    with pytest.raises(Held):
        publish(replace(f.plan, sequence=1), f)
    assert not f.writes


def test_failed_readback_holds_before_next_effect():
    class Drift(Fixture):
        def commit(self, expected, updated):
            super().commit(expected, updated)
            self.board = replace(updated, exclusive=False)

    f = Drift()
    with pytest.raises(Held, match="readback"):
        publish(f.plan, f)
    assert f.writes == [dict(before)]


def test_rollback_interrupted_then_fresh_preview_can_retry():
    f = Fixture()
    publish(f.plan, f)
    f.interrupt = len(f.writes) + 1
    with pytest.raises(OSError):
        publish(f.plan, f, rollback=True)
    with pytest.raises(Held):
        publish(f.plan, f)
    assert publish(f.plan, f, rollback=True) == before
    retry = metrics_preview(*report(), f.board)
    assert publish(retry, f) == f.plan.after


def test_reject_unrelated_successor_and_boolean_zero():
    f = Fixture()
    publish(f.plan, f)
    raw, pin = report(540)
    f.board = replace(f.board, latest=pin)
    with pytest.raises(Held):
        publish(metrics_preview(raw, pin, f.board), f)
    f.board = replace(
        f.board,
        latest=f.plan.pin,
        values=tuple((k, False if k == "Actual" else v) for k, v in f.board.values),
    )
    with pytest.raises(Held):
        current(f.plan, f)


@pytest.mark.parametrize(
    "values", [(), (("Estimate", True), ("Estimate basis", "hours"))]
)
def test_estimate_must_be_preserved_with_basis(values):
    f = Fixture()
    f.board = replace(f.board, values=values)
    with pytest.raises(Held):
        publish(metrics_preview(*report(), f.board), f)


def test_unrecognized_calculation_held():
    raw, pin = report(calculation="future")
    f = Fixture((raw, pin))
    with pytest.raises(Held):
        publish(f.plan, f)


def test_interrupted_correction_never_exposes_prior_result_as_current():
    f = Fixture()
    publish(f.plan, f)
    raw, pin = report(540, f.plan.pin.digest, partial=True)
    f.board = replace(f.board, latest=pin)
    correction = metrics_preview(raw, pin, f.board)
    f.interrupt = len(f.writes) + 2
    with pytest.raises(OSError):
        publish(correction, f)
    assert f.writes[-1]["Metrics state"] == "pending"
    for plan in (f.plan, correction):
        with pytest.raises(Held):
            current(plan, f)
    publish(correction, f)
    assert "Cost" not in dict(current(correction, f))


def test_untrusted_report_and_stale_field_pin():
    raw, pin = report()
    f = Fixture()
    with pytest.raises(ValueError):
        metrics_preview(raw, pin.model_copy(update={"digest": "a" * 64}), f.board)
    remapped = (*fields[:-1], (fields[-1][0], "changed", fields[-1][2]))
    f.board = replace(f.board, target=replace(target, fields=remapped))
    with pytest.raises(Held):
        publish(f.plan, f)
    assert not f.writes


def test_compare_and_swap_rejects_an_edit_between_read_and_write():
    class Race(Fixture):
        def commit(self, expected, updated):
            if len(self.writes) == 2:
                self.board = replace(self.board, values=(("Estimate", Decimal(7)),))
            super().commit(expected, updated)

    f = Race()
    with pytest.raises(Held, match="race"):
        publish(f.plan, f)
    assert dict(f.board.values)["Estimate"] == 7
    with pytest.raises(Held):
        publish(f.plan, f, rollback=True)


def test_restart_recovers_original_intent_from_persisted_board_only():
    first = Fixture()
    first.interrupt = 6
    with pytest.raises(OSError):
        publish(first.plan, first)
    saved = first.board
    del first

    class Restarted:
        def __init__(self, board):
            self.board = board

        def read(self):
            return self.board

        def commit(self, expected, updated):
            if expected != self.board:
                raise Held("conflict")
            self.board = updated

    second = Restarted(saved)
    intent = second.read().history[-1].plan
    publish(intent, second)
    assert dict(current(intent, second))["Cost"] == Decimal("0.000020")
    assert publish(intent, second, rollback=True) == before


def test_earlier_billed_cutoff_clears_previously_complete_cost():
    f = Fixture()
    publish(f.plan, f)
    raw, pin = report(540, f.plan.pin.digest, billed_cutoff=100)
    f.board = replace(f.board, latest=pin)
    p = metrics_preview(raw, pin, f.board)
    publish(p, f)
    values = dict(current(p, f))
    assert "Cost" not in values
    assert values["Cost coverage"] == "unknown"
    assert values["Actual"] == Decimal("0.0002")
    assert values["Agent Effort"] == Decimal("0.0002")


def test_missing_estimate_number_is_held_even_with_basis():
    f = Fixture()
    f.board = replace(f.board, values=before[1:])
    with pytest.raises(Held):
        publish(metrics_preview(*report(), f.board), f)


def test_field_order_does_not_matter():
    class Unordered(Fixture):
        def commit(self, expected, updated):
            super().commit(expected, replace(updated, values=updated.values[::-1]))

    f = Unordered()
    publish(f.plan, f)
    assert dict(current(f.plan, f)) == dict(f.plan.after)
    assert dict(publish(f.plan, f, rollback=True)) == dict(before)


def correction(f, predecessor, **kwargs):
    raw, pin = report(540, predecessor.pin.digest, **kwargs)
    f.board = replace(f.board, latest=pin)
    return metrics_preview(raw, pin, f.board)


def test_supersession_at_every_stage_of_a_correction():
    sample = Fixture()
    publish(sample.plan, sample)
    previous = len(sample.writes)
    publish(correction(sample, sample.plan, partial=True), sample)
    for i in range(previous + 1, len(sample.writes) + 1):
        f = Fixture()
        publish(f.plan, f)
        pending = correction(f, f.plan, partial=True)
        f.interrupt = i
        with pytest.raises(OSError):
            publish(pending, f)
        latest = correction(f, pending)
        with pytest.raises(Held):
            publish(pending, f)
        with pytest.raises(Held):
            current(pending, f)
        if i < len(sample.writes):
            assert latest.hold
            assert publish(pending, f, rollback=True) == f.plan.after
        fresh = metrics_preview(latest.raw, latest.pin, f.board)
        publish(fresh, f)
        assert current(fresh, f) == fresh.after


def test_lost_response_at_every_rollback_step_can_retry_and_publish_again():
    sample = Fixture()
    publish(sample.plan, sample)
    previous = len(sample.writes)
    publish(sample.plan, sample, rollback=True)
    for i in range(previous + 1, len(sample.writes) + 1):
        f = Fixture()
        publish(f.plan, f)
        f.interrupt = i
        with pytest.raises(OSError):
            publish(f.plan, f, rollback=True)
        assert publish(f.plan, f, rollback=True) == before
        assert f.writes == sample.writes
        fresh = correction(f, f.plan)
        publish(fresh, f)
        assert current(fresh, f) == fresh.after


def test_supersession_cannot_authorize_cross_scope_or_committed_rollback():
    f = Fixture()
    f.interrupt = 1
    with pytest.raises(OSError):
        publish(f.plan, f)
    saved = f.board
    f.board = replace(saved, latest=saved.latest.model_copy(update={"root": 17}))
    with pytest.raises(Held):
        publish(f.plan, f, rollback=True)
    f.board = saved
    publish(f.plan, f)
    fresh = correction(f, f.plan)
    with pytest.raises(Held):
        publish(f.plan, f, rollback=True)
    publish(fresh, f)
    assert current(fresh, f) == fresh.after


def test_lost_intent_release_receipt_cannot_reactivate_superseded_plan():
    f = Fixture()
    f.interrupt = 1
    with pytest.raises(OSError):
        publish(f.plan, f)
    latest = correction(f, f.plan)
    f.interrupt = 2
    with pytest.raises(OSError):
        publish(f.plan, f, rollback=True)
    assert publish(f.plan, f, rollback=True) == before
    assert len(f.writes) == 2
    with pytest.raises(Held):
        publish(f.plan, f)
    fresh = metrics_preview(latest.raw, latest.pin, f.board)
    publish(fresh, f)
    assert current(fresh, f) == fresh.after

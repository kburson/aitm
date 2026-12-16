"""Independent quantities in decimal currency units, one row per original call."""

from dataclasses import FrozenInstanceError
from hashlib import sha256

import pytest
from aitm_core.metrics.codec import decode_record
from aitm_core.metrics.contract import Quantity
from aitm_usage.effort.metrics_invocations import normalize
from aitm_usage.types import TokenCounts

from aitm_agent_cost.metrics_prices import Card, Pins, Rate, Receipt, price


def call(key="a", tokens=TokenCounts(10, 0, None, None, 0), **kwargs):
    fields = dict(
        provider="codex",
        model="m",
        tier="standard",
        occurrence=key,
        source=key * 64,
        invocation="call" + key,
        actor="reviewer",
        assignment="shared",
        attempt=key,
        start_ms=10,
        end_ms=20,
        watermark_ms=21,
    )
    return normalize(tokens, **(fields | kwargs))


def rate(**changes):
    return Rate(
        **(
            dict(
                provider="codex",
                model="m",
                tier="standard",
                start_ms=0,
                end_ms=30,
                new="2",
                cached="1",
                output="4",
            )
            | changes
        )
    )


def pins(*calls, rates=(rate(),), receipts=(), **changes):
    expected = tuple(
        (key, sha256(raw).hexdigest())
        for key, raw in zip("abcd", calls or (call(),), strict=False)
    )
    card = (
        Card(currency="USD", watermark_ms=25, source="f" * 64, rates=rates)
        if rates
        else None
    )
    return Pins(
        **(
            dict(
                expected=expected,
                card=card,
                currency="USD",
                cutoff_ms=30,
                trusted_receipts=tuple(r.digest for r in receipts),
            )
            | changes
        )
    )


def bill(**changes):
    return Receipt(
        **(
            dict(
                occurrence="a",
                source="a" * 64,
                charge="charge",
                basis="billed",
                amount="0.001",
                currency="USD",
                watermark_ms=26,
            )
            | changes
        )
    )


def test_estimate_is_not_a_bill_and_wire_is_core_compatible():
    result = price([call()], pins(), [])
    assert result.estimated.verified == "0.000020"
    assert result.billed.coverage == result.reported.coverage == "unknown"
    values = {
        q.basis: q
        for q in map(lambda b: decode_record(b, Quantity), result.rows[0].quantities)
    }
    assert values["estimated"].price == result.pricing
    assert values["new"].value == "10"
    assert "billed" not in values and "total" not in values


def test_claude_disjoint_creation_and_included_thinking():
    raw = call(tokens=TokenCounts(90, 40, 7, 3, 20, 5, 120), provider="claude")
    result = price(
        [raw],
        pins(raw, rates=(rate(provider="claude", write_5m="3", write_1h="5"),)),
        [],
    )
    # 50*2 + 40 + 7*3 + 3*5 + 20*4
    assert result.estimated.verified == "0.000256"
    assert result.summary("new").verified == "60"
    assert result.summary("cache_write").verified == "10"


def test_grok_report_and_bill_are_independent():
    raw = call(
        tokens=TokenCounts(100, 40, None, None, 20, 5, 120),
        provider="grok",
        grok_cache_creation_tokens=10,
        grok_cost_usd_ticks=7,
    )
    reported = bill(basis="reported", amount="0.0000000007", charge="provider")
    result = price(
        [raw],
        pins(
            raw,
            rates=(rate(provider="grok", creation="3"),),
            receipts=[bill(), reported],
        ),
        [bill(), reported, bill()],
    )
    assert result.estimated.verified == "0.000250"
    assert result.reported.verified == "0.0000000007"
    assert result.billed.verified == "0.001"


def test_concurrent_shared_review_and_real_retry_replay_once():
    a, b, c = call(), call("b", actor="peer"), call("c", start_ms=20)
    result = price([b, a, c, b], pins(a, b, c), [])
    assert len(result.rows) == 3
    assert result.summary("new").verified == "30"
    assert result.estimated.verified == "0.000060"
    assert result == price([a, b, c], pins(a, b, c), [])


def test_partial_quantities_missing_call_and_unpriced_model():
    b = call("b", tokens=TokenCounts(total_tokens=13))
    c = call("c", model="other")
    result = price([call(), b, c], pins(call(), b, c, call("d")), [])
    assert result.estimated.observed == "0.000020" and result.estimated.verified is None
    assert result.summary("new").observed == "20"
    assert result.summary("total").observed == "13"
    assert result.missing == ("d",)
    assert price([], pins(expected=()), []).billed.coverage == "unknown"


@pytest.mark.parametrize(
    "receipt",
    [
        bill(occurrence=None),
        bill(currency="EUR"),
        bill(source="b" * 64),
        bill(watermark_ms=31),
        bill(watermark_ms=9),
    ],
)
def test_invalid_or_unallocated_bill_does_not_contaminate_estimate(receipt):
    result = price([call()], pins(receipts=[receipt]), [receipt])
    assert result.billed.verified is result.billed.observed is None
    assert result.estimated.verified == "0.000020"


def test_unpinned_and_overlapping_billing_exports():
    assert price([call()], pins(), [bill()]).billed.coverage == "unknown"
    for other in (
        bill(amount="0.002"),
        bill(charge="other"),
        bill(occurrence="b", source="b" * 64),
    ):
        receipts = [bill(), other]
        result = price(
            [call(), call("b")], pins(call(), call("b"), receipts=receipts), receipts
        )
        assert result.billed.coverage == "unknown"


@pytest.mark.parametrize(
    "rates",
    [
        (),
        (rate(tier="priority"),),
        (rate(start_ms=11),),
        (rate(end_ms=10),),
        (rate(), rate(new="4")),
        (rate(new="0.00000001"),),
    ],
)
def test_unsupported_or_inexact_rates_preserve_time(rates):
    result = price([call()], pins(rates=rates), [])
    assert result.estimated.coverage == "unknown"
    assert result.rows[0].invocation == call()


def test_correction_keeps_prior_revision_and_separate_cutoff():
    prior = price([call()], pins(), [])
    card = Card(
        source="d" * 64,
        currency="USD",
        watermark_ms=35,
        rates=(rate(new="3"),),
        predecessor=prior.pricing,
    )
    corrected = price([call()], pins(card=card, cutoff_ms=35), [])
    assert prior.pricing != corrected.pricing
    assert corrected.estimated.verified == "0.000030"
    assert prior.estimated.verified == "0.000020"
    with pytest.raises(FrozenInstanceError):
        prior.rows = ()
    for modified in [
        card,
        card.model_copy(update={"currency": "EUR", "watermark_ms": 25}),
    ]:
        assert price([call()], pins(card=modified), []).estimated.coverage == "unknown"


@pytest.mark.parametrize(
    "extra",
    [
        call("b"),
        call(end_ms=19),
        call("b", invocation="calla"),
        call("b", source="a" * 64),
    ],
)
def test_invocation_conflicts_are_quarantined(extra):
    inventory = pins() if extra == call("b") else pins(call(), extra)
    with pytest.raises(ValueError):
        price([call(), extra], inventory, [])


def test_grok_conflicting_provider_amount_and_absent_creation_price():
    raw = call(
        tokens=TokenCounts(100, 40, None, None, 20, 5, 120),
        provider="grok",
        grok_cache_creation_tokens=10,
        grok_cost_usd_ticks=7,
    )
    other = bill(basis="reported")
    result = price(
        [raw], pins(raw, rates=(rate(provider="grok"),), receipts=[other]), [other]
    )
    assert result.estimated.coverage == result.reported.coverage == "unknown"
    assert result.summary("output").verified == "20"


def test_aggregate_cannot_overflow_exact_ticks():
    receipts = [
        bill(amount="5000"),
        bill(occurrence="b", source="b" * 64, charge="second", amount="5000"),
    ]
    result = price(
        [call(), call("b")], pins(call(), call("b"), receipts=receipts), receipts
    )
    assert result.billed.coverage == "unknown"


def test_duplicate_inventory_rejected():
    with pytest.raises(ValueError):
        price([call()], pins(call(), call()), [])


def test_verified_zero_and_missing_bill_are_distinct():
    receipt = bill(amount="0")
    result = price(
        [call(), call("b")], pins(call(), call("b"), receipts=[receipt]), [receipt]
    )
    assert result.billed.observed == "0"
    assert result.billed.missing == ("b",)
    assert result.billed.verified is None

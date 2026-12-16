"""Sanitized per-request adapter fixtures. No transcript crosses the boundary."""

import json

import pytest

from aitm_usage.effort.metrics_invocations import decode, normalize
from aitm_usage.types import TokenCounts


def invoke(tokens, **changes):
    fields = dict(
        provider="codex",
        model="gpt-5.4",
        tier="default",
        occurrence="review",
        source="a" * 64,
        invocation="call",
        actor="reviewer",
        assignment="shared",
        attempt="first",
        start_ms=1,
        end_ms=8,
        watermark_ms=9,
    )
    return normalize(tokens, **(fields | changes))


def test_codex_gross_includes_reads_and_reasoning_is_in_output():
    row = decode(
        invoke(
            TokenCounts(
                100, 40, output_tokens=20, reasoning_output_tokens=5, total_tokens=120
            )
        )
    )
    assert (row.cached, row.new, row.output, row.reasoning, row.total) == (
        40,
        60,
        20,
        5,
        120,
    )
    assert (row.end_ms - row.start_ms, row.assignment, row.watermark_ms) == (
        7,
        "shared",
        9,
    )


def test_claude_adapter_folds_reads_into_input_but_keeps_creation_disjoint():
    # Native 50 plain, 40 read, 7 short and 3 long writes, output includes thinking.
    row = decode(invoke(TokenCounts(90, 40, 7, 3, 20, 5, 120), provider="claude"))
    assert (row.new, row.cache_write, row.output, row.reasoning) == (60, 10, 20, 5)
    exclusive = decode(
        invoke(TokenCounts(140, 40, 0, 0, 20, 5, 160), provider="claude")
    )
    assert exclusive.new == 100


def test_grok_retained_gross_includes_creation_and_reads():
    row = decode(
        invoke(
            TokenCounts(100, 40, None, None, 20, 5, 120),
            provider="grok",
            grok_cache_creation_tokens=10,
            grok_cost_usd_ticks=7,
        )
    )
    assert (
        row.new,
        row.cache_write,
        row.output,
        row.reasoning,
        row.grok_cost_usd_ticks,
    ) == (60, 10, 20, 5, 7)


def test_missing_split_keeps_independent_total():
    row = decode(invoke(TokenCounts(90, None, output_tokens=10, total_tokens=100)))
    assert (row.cached, row.new, row.total) == (None, None, 100)
    assert decode(invoke(TokenCounts(90, 40, 7), provider="claude")).new is None
    assert decode(invoke(TokenCounts(90, 40), provider="grok")).cache_write is None


@pytest.mark.parametrize(
    "counts,changes",
    [
        (TokenCounts(2, 3), {}),
        (TokenCounts(10, 5), dict(provider="grok", grok_cache_creation_tokens=6)),
        (TokenCounts(output_tokens=1, reasoning_output_tokens=2), {}),
        (TokenCounts(2, 1, output_tokens=2, total_tokens=5), {}),
        (TokenCounts(cached_input_tokens=4, total_tokens=3), {}),
        (TokenCounts(10, 4, 1), {}),
        (TokenCounts(), dict(grok_cost_usd_ticks=1)),
        (TokenCounts(), dict(provider="other")),
        (TokenCounts(), dict(model="/private/file")),
        (TokenCounts(), dict(start_ms=True)),
        (TokenCounts(), dict(end_ms=10)),
        (TokenCounts(), dict(start_ms=9)),
        (TokenCounts(), dict(source="raw")),
        (TokenCounts(), dict(provider="grok", grok_cost_usd_ticks=-1)),
    ],
)
def test_rejects_unbound_or_incompatible_request(counts, changes):
    with pytest.raises(ValueError):
        invoke(counts, **changes)


def test_rejects_shifted_split_and_private_fields():
    raw = invoke(TokenCounts(10, 4))
    for change in ({"new": 5}, {"message": "private"}):
        with pytest.raises(ValueError):
            decode(
                json.dumps(
                    json.loads(raw) | change, sort_keys=True, separators=(",", ":")
                ).encode()
            )
    with pytest.raises(ValueError):
        decode(b"[]")


def test_unreported_codex_write_is_unknown():
    assert decode(invoke(TokenCounts())).cache_write is None


def test_extra_native_token_fields_cannot_leak():
    from dataclasses import dataclass

    @dataclass(frozen=True, slots=True)
    class PrivateCounts(TokenCounts):
        native_session: int = 987654321

    with pytest.raises(ValueError):
        invoke(PrivateCounts())

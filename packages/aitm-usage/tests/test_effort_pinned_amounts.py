import json
from hashlib import sha256
from importlib.resources import files
from pathlib import Path
from types import SimpleNamespace

import pytest

_CARD = Path(
    str(files("aitm_usage").joinpath("rates", "effort", "2026-11-25-sol-standard.json"))
)
_BUNDLE = _CARD.with_name("2026-12-07-codex-claude-standard-global.json")
_CLAUDE_SOURCE = _CARD.with_name(
    "2026-12-07-claude-opus-5-5-standard-global-source.json"
)
_CLAUDE_EXTRACT = {
    "provider": "claude",
    "model": "claude-opus-5-5",
    "tier": "standard",
    "region": "global",
    "currency": "USD",
    "source_url": (
        "https://assets.claude.com/a04aca860a54b7323e33f449706e9b43680e1346.pdf#page=1"
    ),
    "source_effective_on": "2026-11-09",
    "source_observed_on": "2026-12-07",
    "uncached_input_per_million": "4.00",
    "cache_read_per_million": "0.20",
    "cache_write_5m_per_million": "5.00",
    "cache_write_1h_per_million": "8.00",
    "output_per_million": "20.00",
}
_START = "2026-11-25T01:00:00Z"
_STOP = "2026-11-25T01:00:10Z"


def _rates():
    from aitm_usage.effort.pinned_amounts import load_comparison_rates

    return load_comparison_rates(_CARD, sha256(_CARD.read_bytes()).hexdigest())


def _tokens(gross=100, cached=10, output=20, *, reasoning=5, short=None, long=None):
    return {
        "input_tokens": gross,
        "cached_input_tokens": cached,
        "output_tokens": output,
        "reasoning_output_tokens": reasoning,
        "cache_write_5m_tokens": short,
        "cache_write_1h_tokens": long,
        "total_tokens": None
        if gross is None or output is None
        else gross + output + (short or 0) + (long or 0),
    }


def _turn(
    number=1, *, tokens=None, requests=None, start=_START, end=_STOP, **overrides
):
    counts = tokens if tokens is not None else _tokens()
    return {
        "attempt": f"{number:064x}",
        "identity": f"{100 + number:064x}",
        "revision": 1,
        "role": "worker",
        "provider": "codex",
        "model": "gpt-6.2-sol",
        "coverage": "complete",
        "outcome": "completed",
        "usage_scope": "bounded",
        "time_basis": "native",
        "started_at": start,
        "ended_at": end,
        "tokens": counts,
        "rate_inputs": requests if requests is not None else [counts],
        "reported_grok_usd_ticks": None,
    } | overrides


def _coverage(turns=(), **overrides):
    return {
        "admission": "closed",
        "attempts": [{"attempt": row["attempt"], "state": "observed"} for row in turns],
        "unattributed": 0,
        "verified_no_work": False,
    } | overrides


def _summarize(turns=(), *, coverage=None, gaps=(), timing=(), rates=None):
    from aitm_usage.effort.pinned_amounts import summarize

    return summarize(
        SimpleNamespace(receipts=turns, coverage=coverage, gaps=gaps, timing=timing),
        _rates() if rates is None else rates,
    )


class RateCard:
    def __init__(self, raw):
        self.raw = raw

    def read_bounded(self, path, limit):
        assert path == _CARD
        assert limit == (2 << 20) + 1
        return self.raw[:limit]


def test_pinned_card_requires_expected_digest_and_canonical_bytes():
    from aitm_usage.effort.pinned_amounts import load_comparison_rates

    raw = _CARD.read_bytes()
    digest = sha256(raw).hexdigest()
    card = RateCard(raw)
    rates = load_comparison_rates(_CARD, digest, filesystem=card)
    assert rates.sha256 == digest
    source = _CARD.with_name("2026-11-25-sol-standard-source.json")
    assert rates.source_sha256 == sha256(source.read_bytes()).hexdigest()
    with pytest.raises(ValueError):
        load_comparison_rates(_CARD, "1" * 64, filesystem=card)
    tampered = raw + b"\n"
    with pytest.raises(ValueError):
        load_comparison_rates(
            _CARD, sha256(tampered).hexdigest(), filesystem=RateCard(tampered)
        )


def test_pinned_card_rejects_unsupported_tier_and_unqualified_provider():
    from aitm_usage.effort.pinned_amounts import load_comparison_rates

    original = _CARD.read_bytes()
    for old, new in ((b'"standard"', b'"fast"'), (b'"codex"', b'"other"')):
        raw = original.replace(old, new)
        assert raw != original
        with pytest.raises(ValueError):
            load_comparison_rates(
                _CARD, sha256(raw).hexdigest(), filesystem=RateCard(raw)
            )


@pytest.mark.parametrize(
    ("input_tokens", "expected"), [(272000, "0.54481"), (272001, "1.089124")]
)
def test_context_threshold_applies_to_full_request(input_tokens, expected):
    turn = _turn(tokens=_tokens(input_tokens, 100, 100))
    result = _summarize((turn,), coverage=_coverage((turn,)))
    assert result["api_estimate_usd"] == expected
    assert result["cost_eligible"] is True
    assert result["engagement_us"] is None
    assert result["turns"][0]["native_duration_us"] == 10_000_000


def test_two_short_requests_are_not_priced_as_one_long_request():
    request = _tokens(150000, 100, 100)
    turn = _turn(
        tokens=_tokens(300000, 200, 200, reasoning=10), requests=[request, request]
    )
    assert _summarize((turn,))["api_estimate_usd"] == "0.60162"


@pytest.mark.parametrize(
    "overrides",
    [
        {"model": "gpt-6.2-astra"},
        {"rate_inputs": []},
        {"rate_inputs": [_tokens(99, 10, 20)]},
        {"rate_inputs": [_tokens(100, 10, 20, short=1)]},
        {"rate_inputs": [_tokens(100, 10, 20, reasoning=21)]},
        {"rate_inputs": [_tokens(100, 101, 20)]},
        {"rate_inputs": [_tokens(100, 10, 20) | {"total_tokens": 121}]},
    ],
)
def test_unqualified_rate_inputs_hold_complete_cost(overrides):
    turn = _turn(**overrides)
    result = _summarize((turn,), coverage=_coverage((turn,)))
    assert result["api_estimate_usd"] is None
    assert result["cost_eligible"] is False
    assert "incomplete-pricing" in result["cost_hold_reasons"]
    assert result["turns"][0]["api_estimate_gap"] in {
        "unsupported-rate-model",
        "missing-request-inputs",
        "unsupported-cache-write-basis",
        "invalid-request-counters",
        "request-counter-mismatch",
    }


def test_partial_turn_retains_known_columns_and_native_interval():
    complete = _turn()
    interrupted = _turn(
        2,
        tokens=_tokens(None, 7, None, reasoning=None),
        coverage="partial",
        outcome="interrupted",
    )
    result = _summarize(
        (complete, interrupted), coverage=_coverage((complete, interrupted))
    )
    assert result["tokens"] == {"cached_input": 17, "new_input": 90, "output": 20}
    assert result["token_coverage"]["cached_input"]["status"] == "partial"
    assert result["token_coverage"]["output"]["known_turns"] == 1
    assert result["api_estimate_usd"] == "0.000381"
    assert result["api_estimate_coverage"]["status"] == "partial"
    assert result["cost_eligible"] is False
    assert [row["native_duration_us"] for row in result["turns"]] == [10_000_000] * 2


def test_cache_creation_is_counted_exactly_once_across_provider_dialects():
    claude = _turn(
        1, provider="claude", model="claude-sonnet-5-5", tokens=_tokens(short=3, long=4)
    )
    grok = _turn(
        2,
        provider="grok",
        model="grok-4.7-build-fast",
        reported_grok_usd_ticks=72,
        grok_cache_creation_tokens=7,
    )
    result = _summarize((claude, grok), coverage=_coverage((claude, grok)))
    assert result["tokens"] == {"cached_input": 20, "new_input": 187, "output": 40}
    assert result["provider_reported_grok_usd_ticks"] == 72
    assert result["provider_reported_grok_coverage"]["status"] == "complete"
    assert result["api_estimate_usd"] is None
    assert result["verified_billed_usd"] is None
    assert result["cost_eligible"] is False


def test_older_without_roster_keeps_measured_numerator_and_holds_cost():
    result = _summarize((_turn(),))
    assert result["coverage"]["expected_turns"] is None
    assert result["coverage"]["measured_turns"] == 1
    assert result["api_estimate_usd"] == "0.000381"
    assert result["cost_eligible"] is False


def test_verified_no_work_differs_from_absent_evidence_and_empty_admission():
    for coverage in (None, _coverage()):
        result = _summarize(coverage=coverage)
        assert result["api_estimate_usd"] is None
        assert result["tokens"] == {
            "cached_input": None,
            "new_input": None,
            "output": None,
        }
        assert result["cost_eligible"] is False
    result = _summarize(coverage=_coverage(verified_no_work=True))
    assert (
        result["coverage"]["expected_turns"]
        == result["coverage"]["measured_turns"]
        == 0
    )
    assert result["tokens"] == {"cached_input": 0, "new_input": 0, "output": 0}
    assert result["api_estimate_usd"] == "0"
    assert result["cost_eligible"] is True


def test_gaps_dispute_inclusive_scope_and_duplicate_attempt_exclude_same_quantity():
    normal = _turn()
    disputed = _turn(2)
    inclusive = _turn(3, usage_scope="inclusive")
    duplicate = _turn(4)
    duplicate_copy = _turn(4, identity=f"{1000:064x}")
    rows = (normal, disputed, inclusive, duplicate, duplicate_copy)
    coverage = _coverage(rows[:-1])
    coverage["attempts"][1]["state"] = "disputed"
    result = _summarize(rows, coverage=coverage, gaps=("cutoff-lineage",))
    assert result["coverage"]["measured_turns"] == 1
    assert result["coverage"]["disputed"] == 1
    assert result["tokens"] == {"cached_input": 10, "new_input": 90, "output": 20}
    assert result["api_estimate_usd"] == "0.000381"
    assert result["cost_eligible"] is False


def test_qualified_timing_unions_by_actor_and_subtracts_evidenced_owner_wait():
    first = _turn()
    middle = _turn(2, start="2026-11-25T01:00:05Z", end="2026-11-25T01:00:15Z")
    other = _turn(3, start="2026-11-25T01:00:07Z", end="2026-11-25T01:00:09Z")
    rows = (first, middle, other)
    timing = tuple(
        {
            "attempt": row["attempt"],
            "actor": "actor-b" if row is other else "actor-a",
            "clock": "project-clock",
            "start": row["started_at"],
            "end": row["ended_at"],
            "owner_waits": (
                [{"start": "2026-11-25T01:00:06Z", "end": "2026-11-25T01:00:08Z"}]
                if row is middle
                else []
            ),
        }
        for row in rows
    )
    assert (
        _summarize(rows, coverage=_coverage(rows), timing=timing)["engagement_us"]
        == 15_000_000
    )
    unaligned = (timing[0], timing[1] | {"clock": "other-clock"}, timing[2])
    assert (
        _summarize(rows, coverage=_coverage(rows), timing=unaligned)["engagement_us"]
        is None
    )


def test_invalid_timing_evidence_holds_engagement_independently_of_cost():
    turn = _turn()
    rows = (turn,)
    timing = (
        {
            "attempt": turn["attempt"],
            "actor": "actor-a",
            "clock": "project-clock",
            "start": _START,
            "end": _STOP,
            "owner_waits": [],
        },
    )
    summary = _summarize(
        rows,
        coverage=_coverage(rows),
        gaps=("timing-evidence-invalid",),
        timing=timing,
    )
    assert summary["cost_eligible"] is True
    assert summary["api_estimate_usd"] == "0.000381"
    assert summary["engagement_us"] is None
    assert summary["engagement_coverage"]["status"] == "unknown"


def _canonical(fields):
    return (json.dumps(fields, sort_keys=True, separators=(",", ":")) + "\n").encode()


def _bundle(source):
    return {
        "schema": "aitm.story-effort-comparison-rates/v2",
        "version": "2026-12-07",
        "cards": {
            "codex": json.loads(_CARD.read_bytes()),
            "claude": _CLAUDE_EXTRACT | {"source_sha256": sha256(source).hexdigest()},
        },
    }


class BundleFiles:
    def __init__(self, bundle, source):
        self.files = {_BUNDLE: bundle, _CLAUDE_SOURCE: source}

    def read_bounded(self, path, limit):
        assert limit == (2 << 20) + 1
        return self.files[path][:limit]


def _load_bundle(raw, source, digest=None):
    from aitm_usage.effort.pinned_amounts import load_comparison_rates

    return load_comparison_rates(
        _BUNDLE,
        sha256(raw).hexdigest() if digest is None else digest,
        filesystem=BundleFiles(raw, source),
    )


@pytest.fixture
def bundle_rates():
    source = _canonical(_CLAUDE_EXTRACT)
    return _load_bundle(_canonical(_bundle(source)), source)


def test_v2_preserves_sol_request_threshold_results(bundle_rates):
    rates = _rates()
    assert rates.claude is None
    assert bundle_rates.version == "2026-12-07"
    assert bundle_rates.source_sha256 == rates.source_sha256
    turn = _turn(tokens=_tokens(272001, 100, 100))
    assert _summarize((turn,), rates=bundle_rates) == _summarize((turn,), rates=rates)


def test_packaged_bundle_uses_exact_sol_card_and_reviewed_claude_extract():
    from aitm_usage.effort.pinned_amounts import load_comparison_rates

    source = _CLAUDE_SOURCE.read_bytes()
    bundle = _BUNDLE.read_bytes()
    assert source == _canonical(_CLAUDE_EXTRACT)
    assert _canonical(json.loads(bundle)["cards"]["codex"]) == _CARD.read_bytes()
    rates = load_comparison_rates(_BUNDLE, sha256(bundle).hexdigest())
    assert rates.claude.source_sha256 == sha256(source).hexdigest()
    assert _summarize((_claude_turn(),), rates=rates)["api_estimate_usd"] == "0.001514"


@pytest.mark.parametrize(
    ("path", "replacement"),
    [
        (("schema",), "aitm.story-effort-comparison-rates/v3"),
        (("unexpected",), True),
        (("version",), "2026-12-7"),
        (("version",), "2026-12-06"),
        (("cards",), []),
        (("cards", "grok"), {}),
        (("cards", "claude"), None),
        (("cards", "codex"), None),
        (("cards", "codex", "version"), "2026-12-08"),
        (("cards", "claude", "unexpected"), True),
        (("cards", "claude", "provider"), "codex"),
        (("cards", "claude", "model"), "claude-opus-5-5-latest"),
        (("cards", "claude", "tier"), "fast"),
        (("cards", "claude", "region"), "us"),
        (("cards", "claude", "currency"), "EUR"),
        (("cards", "claude", "source_url"), "https://example.org/pricing"),
        (("cards", "claude", "source_observed_on"), "2026-11-08"),
        (("cards", "claude", "source_effective_on"), "2026-11-31"),
        (("cards", "claude", "uncached_input_per_million"), "0"),
        (("cards", "claude", "cache_read_per_million"), "-0.2"),
        (("cards", "claude", "cache_write_5m_per_million"), "1e-6"),
        (("cards", "claude", "cache_write_1h_per_million"), "8.0000001"),
        (("cards", "claude", "output_per_million"), 20),
    ],
    ids=(
        "schema",
        "outer-extra",
        "date-format",
        "bundle-predates-claude",
        "cards-shape",
        "extra-provider",
        "missing-claude",
        "missing-codex",
        "bundle-predates-codex",
        "claude-extra",
        "provider",
        "model",
        "tier",
        "region",
        "currency",
        "url",
        "date-order",
        "invalid-date",
        "zero-rate",
        "negative-rate",
        "exponent",
        "precision",
        "numeric-rate",
    ),
)
def test_bundle_rejects_invalid_members(path, replacement):
    source = _canonical(_CLAUDE_EXTRACT)
    bundle = _bundle(source)
    member = bundle
    for key in path[:-1]:
        member = member[key]
    if replacement is None:
        del member[path[-1]]
    else:
        member[path[-1]] = replacement
    with pytest.raises(ValueError):
        _load_bundle(_canonical(bundle), source)


def test_bundle_rejects_noncanonical_duplicate_or_wrong_digest():
    source = _canonical(_CLAUDE_EXTRACT)
    raw = _canonical(_bundle(source))
    duplicated = raw.replace(
        b'"region":"global"', b'"region":"global","region":"global"'
    )
    assert duplicated != raw
    for candidate in (duplicated, raw + b"\n"):
        with pytest.raises(ValueError):
            _load_bundle(candidate, source)
    with pytest.raises(ValueError):
        _load_bundle(raw, source, "0" * 64)


@pytest.mark.parametrize(
    ("key", "value"),
    [
        ("provider", "codex"),
        ("model", "claude-sonnet-5-5"),
        ("tier", "fast"),
        ("region", "us"),
        ("currency", "EUR"),
        ("source_url", "https://example.org/pricing"),
        ("source_effective_on", "2026-11-08"),
        ("source_observed_on", "2026-12-06"),
        ("uncached_input_per_million", "4.01"),
        ("cache_read_per_million", "0.21"),
        ("cache_write_5m_per_million", "5.01"),
        ("cache_write_1h_per_million", "8.01"),
        ("output_per_million", "20.01"),
        ("unexpected", True),
    ],
    ids=(
        "provider",
        "model",
        "tier",
        "region",
        "currency",
        "url",
        "effective-date",
        "observed-date",
        "uncached",
        "read",
        "write-5m",
        "write-1h",
        "output",
        "extra-field",
    ),
)
def test_bundle_rejects_source_field_mismatch_even_with_matching_digest(key, value):
    source = _canonical(_CLAUDE_EXTRACT | {key: value})
    with pytest.raises(ValueError):
        _load_bundle(_canonical(_bundle(source)), source)


def test_bundle_rejects_wrong_source_digest_and_noncanonical_source():
    source = _canonical(_CLAUDE_EXTRACT)
    wrong_digest = _bundle(source + b"\n")
    with pytest.raises(ValueError):
        _load_bundle(_canonical(wrong_digest), source)
    noncanonical = source + b"\n"
    with pytest.raises(ValueError):
        _load_bundle(_canonical(_bundle(noncanonical)), noncanonical)


def _claude_turn(number=1, *, tokens=None, requests=None, **overrides):
    return _turn(
        number,
        tokens=_tokens(30, 20, 50, short=30, long=40) if tokens is None else tokens,
        requests=requests,
        **(
            {
                "provider": "claude",
                "model": "claude-opus-5-5",
                "rate_route": "claude-api-standard-global",
            }
            | overrides
        ),
    )


def test_claude_exact_weighting_sums_with_sol_separately_from_grok_ticks(bundle_rates):
    claude = _claude_turn(
        tokens=_tokens(48, 31, 69, reasoning=9, short=43, long=57),
        requests=[
            _tokens(30, 20, 50, reasoning=5, short=30, long=40),
            _tokens(18, 11, 19, reasoning=4, short=13, long=17),
        ],
    )
    sol = _turn(2)
    grok = _turn(
        3, provider="grok", model="grok-4.7-build-fast", reported_grok_usd_ticks=29
    )
    rows = (claude, sol, grok)
    result = _summarize(rows, coverage=_coverage(rows), rates=bundle_rates)
    assert result["turns"][0]["api_estimate_usd"] == "0.0021252"
    assert result["api_estimate_usd"] == "0.0025062"
    assert result["api_estimate_coverage"] == {"known_turns": 2, "status": "partial"}
    assert result["provider_reported_grok_usd_ticks"] == 29
    assert result["cost_eligible"] is False


def test_bounded_interrupted_claude_pricing_retains_subtotal(bundle_rates):
    turn = _claude_turn(coverage="partial", outcome="interrupted")
    result = _summarize((turn,), coverage=_coverage((turn,)), rates=bundle_rates)
    assert result["api_estimate_usd"] == "0.001514"
    assert result["api_estimate_coverage"] == {"known_turns": 1, "status": "partial"}
    assert result["cost_eligible"] is False


def test_legacy_claude_receipts_remain_measured_and_unpriced(bundle_rates):
    turn = _claude_turn()
    del turn["rate_route"]
    result = _summarize((turn,), rates=bundle_rates)
    assert result["tokens"] == {"cached_input": 20, "new_input": 80, "output": 50}
    assert result["turns"][0]["api_estimate_gap"] == "missing-rate-route"
    assert result["api_estimate_usd"] is None
    assert (
        _summarize((turn,))["turns"][0]["api_estimate_gap"] == "unsupported-rate-model"
    )


@pytest.mark.parametrize(
    ("overrides", "gap"),
    [
        ({"model": "claude-sonnet-5-5"}, "unsupported-rate-model"),
        ({"rate_route": "claude-api-standard-us"}, "unsupported-rate-route"),
        ({"requests": []}, "missing-request-inputs"),
        (
            {"requests": [_tokens(30, 20, 50, short=40, long=30)]},
            "request-counter-mismatch",
        ),
        (
            {"requests": [_tokens(31, 20, 49, short=30, long=40)]},
            "request-counter-mismatch",
        ),
        (
            {"requests": [_tokens(30, 19, 50, short=30, long=40)]},
            "request-counter-mismatch",
        ),
        (
            {"requests": [_tokens(30, 20, 50, short=30, long=40, reasoning=4)]},
            "request-counter-mismatch",
        ),
        (
            {"requests": [_tokens(30, 20, 50, short=30, long=40, reasoning=None)]},
            "request-counter-mismatch",
        ),
        (
            {"requests": [_tokens(30, 20, 50, short=30, long=40, reasoning=51)]},
            "invalid-request-counters",
        ),
        (
            {"requests": [_tokens(30, 20, 50, short=None, long=40)]},
            "invalid-request-counters",
        ),
        (
            {"requests": [_tokens(30, 20, 50, short=30, long=None)]},
            "invalid-request-counters",
        ),
        (
            {"requests": [_tokens(30, 31, 50, short=30, long=40)]},
            "invalid-request-counters",
        ),
        (
            {"requests": [_tokens(30, 20, 50, short=-1, long=40)]},
            "invalid-request-counters",
        ),
        (
            {"requests": [_tokens(30, 20, 50, short=True, long=40)]},
            "invalid-request-counters",
        ),
        (
            {"requests": [_tokens(30, 20, 50, short=2**63, long=40)]},
            "invalid-request-counters",
        ),
        (
            {
                "requests": [
                    _tokens(30, 20, 50, short=30, long=40) | {"total_tokens": 169}
                ]
            },
            "invalid-request-counters",
        ),
        (
            {
                "requests": [
                    _tokens(30, 20, 50, short=30, long=40) | {"total_tokens": None}
                ]
            },
            "invalid-request-counters",
        ),
        (
            {"tokens": _tokens(30, 20, 50, short=30, long=40) | {"total_tokens": 169}},
            "invalid-request-counters",
        ),
    ],
)
def test_unqualified_claude_inputs_hold_cost_and_keep_measured_tokens(
    bundle_rates, overrides, gap
):
    turn = _claude_turn(**overrides)
    result = _summarize((turn,), coverage=_coverage((turn,)), rates=bundle_rates)
    assert result["tokens"] == {"cached_input": 20, "new_input": 80, "output": 50}
    assert result["turns"][0]["api_estimate_gap"] == gap
    assert result["api_estimate_usd"] is None
    assert result["cost_eligible"] is False


def test_claude_explicit_zero_writes_and_absent_thinking_can_be_priced(bundle_rates):
    turn = _claude_turn(tokens=_tokens(30, 20, 50, short=0, long=0, reasoning=None))
    result = _summarize((turn,), coverage=_coverage((turn,)), rates=bundle_rates)
    assert result["api_estimate_usd"] == "0.001044"
    assert result["cost_eligible"] is True

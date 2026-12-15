"""Use the #459 producer with fake pinned Git objects."""

import json
from dataclasses import replace
from hashlib import sha256
from uuid import UUID

import pytest
import test_effort_core_export as producer
from aitm_usage.effort.core_export import render_core_bundle
from aitm_usage.effort.pinned_report import canonical
from aitm_usage.effort.store import EffortError
from pinned_evidence_fixture import pinned_evidence as pinned_evidence
from test_effort_core_export import export_evidence as export_evidence

KNOWN = "8161c0f07b5623685595fc69cb057aebe599e84fd01dc132558a2eeec65cd1b4"


def approve(repo, pair, card=producer.CARD):
    from aitm_agent_cost.cost import Pin

    manifest = json.loads(pair[2])["manifest"]
    return Pin(
        story=producer.STORY_ID,
        artifact=pair[0],
        report=pair[1],
        window=tuple(producer.WINDOW.values()),
        rate_card=card,
        rate_sha256=sha256(card.read_bytes()).hexdigest(),
        inputs_sha256=sha256(canonical(manifest["inputs"])).hexdigest(),
        bundle_sha256=sha256(
            render_core_bundle(producer.export(repo, pair, card))
        ).hexdigest(),
    )


def read(repo, pin, key=producer.SECRET, project=producer.PROJECT):
    from aitm_agent_cost.cost import reconcile

    return reconcile(repo, project, {457}, [pin], key).direct[0]


@pytest.fixture
def selected(export_evidence):
    repo = export_evidence
    producer.exact_receipt(repo)
    producer.roster(repo)
    return repo, approve(repo, producer.artifact(repo))


def test_authenticated_report_matches_known_export(selected):
    repo, pin = selected
    assert pin.bundle_sha256 == KNOWN
    direct = read(repo, pin)
    assert direct.totals.tokens == (10, 90, 20)
    assert direct.totals.priced == 1
    value = direct.observation
    assert (value.availability, value.quantity) == ("estimated", 381000000)
    assert value.source_digest == KNOWN
    assert value.receipt_id == pin.report
    assert pin.rate_sha256 in str(value.proof_refs)
    for marker in (
        producer.ACTOR,
        producer.SECRET.decode(),
        str(repo),
        producer.ATTEMPT,
    ):
        assert marker not in value.model_dump_json()


@pytest.mark.parametrize(
    "field,value",
    [
        ("inputs_sha256", "0" * 64),
        ("bundle_sha256", "f" * 64),
        ("artifact", "0" * 39 + "2"),
        ("report", "2" * 64),
        ("rate_sha256", "3" * 64),
        ("window", ("x", "y", "z")),
        ("story", 458),
    ],
)
def test_unapproved_pin_refused(selected, field, value):
    repo, pin = selected
    with pytest.raises((ValueError, EffortError)):
        read(repo, replace(pin, **{field: value}))


def test_foreign_selection_and_scope_key_refused(selected):
    repo, pin = selected
    with pytest.raises((ValueError, EffortError)):
        read(repo, pin, key=b"x" * 32)
    with pytest.raises((ValueError, EffortError)):
        read(repo, pin, project=UUID(int=1))


@pytest.mark.parametrize("mode", ["unpriced", "missing", "pending", "mixed"])
def test_incomplete_is_never_qualified(export_evidence, mode):
    repo = export_evidence
    if mode != "missing":
        producer.exact_receipt(
            repo, model="gpt-6.2-astra" if mode == "unpriced" else "gpt-6.2-sol"
        )
    extra = ()
    if mode == "mixed":
        producer.add_receipt(repo, "b" * 64, attempt="6" * 64)
        extra = ({"attempt": "6" * 64, "state": "observed"},)
    producer.roster(
        repo, phase=None if mode == "pending" else "implement", additional=extra
    )
    result = read(repo, approve(repo, producer.artifact(repo)))
    if mode == "mixed":
        assert result.observation.availability == "partial"
        assert result.observation.quantity == 381000000
    else:
        assert result.observation.availability == "unknown"
        assert result.observation.quantity is None
    if mode == "unpriced":
        assert result.totals.unpriced == 1
        assert result.totals.tokens == (10, 90, 20)
    if mode == "pending":
        assert result.totals.held == 1


def test_inclusive_requires_exact_nonoverlapping_members(selected):
    from aitm_agent_cost.cost import reconcile

    repo, pin = selected
    for members, pins in [({457, 458}, [pin]), (set(), [pin]), ({457}, [pin, pin])]:
        with pytest.raises(ValueError):
            reconcile(repo, producer.PROJECT, members, pins, producer.SECRET)


@pytest.mark.parametrize(
    "mode",
    ["complete", "unpriced", "identity", "attempt", "missing-overlap", "overflow"],
)
def test_inclusive_distinct_stories(export_evidence, monkeypatch, mode):
    from functools import partial

    import test_effort_pinned_inputs as inputs

    from aitm_agent_cost.cost import reconcile

    repo = export_evidence
    fields = {}
    if mode == "overflow":
        counts = producer.TokenCounts(
            input_tokens=100,
            cached_input_tokens=10,
            output_tokens=500000000,
            total_tokens=500000100,
        )
        fields = dict(tokens=counts, rate_inputs=(counts,))
    producer.exact_receipt(repo, **fields)
    producer.roster(repo)
    pin = approve(repo, producer.artifact(repo))
    attempt = ("5" if mode in {"attempt", "missing-overlap"} else "6") * 64
    if mode == "identity":
        # Distinct planning pins can each claim the same identity in isolation.
        del repo.work[producer.receipt().path]
    monkeypatch.setattr(producer, "STORY_ID", 458)
    monkeypatch.setattr(producer, "STORY", ".aitm/stories/004/458")
    monkeypatch.setattr(producer, "ATTEMPT", attempt)
    monkeypatch.setattr(inputs, "receipt", partial(inputs.receipt, story=458))
    if mode == "missing-overlap":
        producer.roster(repo, state="missing")
    else:
        producer.exact_receipt(
            repo,
            **fields,
            identity=("a" if mode == "identity" else "b") * 64,
            attempt=attempt,
            model="gpt-6.2-astra" if mode == "unpriced" else "gpt-6.2-sol",
        )
        producer.roster(repo)
    other = approve(repo, producer.artifact(repo))
    args = (repo, producer.PROJECT, {457, 458}, [pin, other], producer.SECRET)
    if mode == "overflow":
        assert read(repo, pin).totals.picodollars == 5000000181000000
        with pytest.raises(ValueError, match="range"):
            reconcile(*args)
        return
    if mode in {"identity", "attempt", "missing-overlap"}:
        with pytest.raises(ValueError, match="Overlapping"):
            reconcile(*args)
        return
    total = reconcile(*args).inclusive
    assert total.tokens == (20, 180, 40)
    assert total.complete is (mode == "complete")
    assert total.picodollars == (762000000 if mode == "complete" else 381000000)
    assert total.unpriced == int(mode == "unpriced")


@pytest.mark.parametrize("amount", ["0.0000000000001", "9008"])
def test_never_round_into_core(amount):
    from aitm_agent_cost.cost import _ticks

    with pytest.raises(ValueError):
        _ticks(amount)


def test_missing_attempt_keeps_coverage_reason(export_evidence):
    repo = export_evidence
    producer.roster(repo, state="missing")
    result = read(repo, approve(repo, producer.artifact(repo)))
    assert result.coverage["missing"] == 1
    assert result.hold_reasons
    assert result.totals.picodollars is None


@pytest.mark.parametrize("minute", [10, 50])
def test_duration_does_not_price_tokens(export_evidence, monkeypatch, minute):
    repo = export_evidence
    start = producer.at(0, minute)
    producer.exact_receipt(repo, started_at=start)
    at = producer.at
    monkeypatch.setattr(
        producer, "at", lambda h, m=0: start if (h, m) == (0, 5) else at(h, m)
    )
    producer.roster(repo)
    pair = producer.artifact(repo)
    assert (
        json.loads(pair[2])["report"]["engagement_us"] == (60 - minute) * 60 * 1_000_000
    )
    assert read(repo, approve(repo, pair)).observation.quantity == 381000000

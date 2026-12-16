"""Consumer cases for the independent metrics v2 wire examples."""

import hashlib
import json
from pathlib import Path

import pytest

from aitm_core.metrics.codec import Rejected, TrustedPin, decode, encode
from aitm_core.metrics.contract import Measure, Quantity, Report

FIXTURES = Path(__file__).parents[1] / "fixtures" / "metrics"


def wire(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()


def pin(raw):
    digest = hashlib.sha256(wire(json.loads(raw)["report"])).hexdigest()
    return TrustedPin(
        project="sample",
        root=1,
        story=1,
        tree="a" * 64,
        version="aitm.metrics/v2",
        digest=digest,
    )


def golden(name="zero"):
    return (FIXTURES / f"{name}.json").read_bytes()


@pytest.mark.parametrize(
    ("name", "expected"),
    [
        ("zero", [0]),
        ("sequential", [6 * 3600000, 6 * 3600000]),
        ("pairs", [3 * 3600000, 6 * 3600000]),
        ("parallel", [3600000, 6 * 3600000]),
        ("coordinator", [3600000, 3600000, 6 * 3600000 + 1800000]),
        ("pause", [70 * 60000, 10 * 60000, 20 * 60000]),
        ("reopen", [20 * 60000, 10 * 60000]),
    ],
)
def test_pinned_report_is_lossless(name, expected):
    raw = golden(name)
    report = decode(raw, pin(raw))
    if name != "pause":
        expected = [*expected, 0, 0]
    if name in ("sequential", "pairs", "parallel"):
        expected.extend(
            {
                "sequential": [21600000, "1"],
                "pairs": [10800000, "2"],
                "parallel": [3600000, "6"],
            }[name]
        )
    assert [m.verified for m in report.measures] == expected
    assert encode(report) == raw


def test_missing_ack_cannot_prove_zero():
    raw = golden("missing-end")
    with pytest.raises(Rejected):
        decode(raw, pin(raw))


@pytest.mark.parametrize(
    "change",
    [
        {"project": "other"},
        {"story": 2},
        {"root": 2},
        {"tree": "b" * 64},
        {"version": "aitm.metrics/v1"},
        {"digest": "d" * 64},
    ],
)
def test_independent_authority_is_required(change):
    raw = golden()
    with pytest.raises(Rejected):
        decode(raw, pin(raw).model_copy(update=change))


@pytest.mark.parametrize(
    "change",
    [
        {"unit": "hours"},
        {"unit": "agent_ms"},
        {"verified": True},
        {"verified": -1},
        {"verified": 2**53},
        {"coverage": "partial", "reasons": ["gap"]},
        {"coverage": "unknown", "reasons": ["gap"]},
        {"verified": None},
        {"observed": 0},
        {"private": "canary"},
        {"cutoff_ms": 1},
    ],
)
def test_even_correctly_hashed_malformed_claims_fail(change):
    doc = json.loads(golden())
    doc["report"]["measures"][0].update(change)
    authority = pin(wire(doc))
    doc["digest"] = authority.digest
    with pytest.raises(Rejected):
        decode(wire(doc), authority)


@pytest.mark.parametrize(
    "parents", [[[2, 1], [2, 3], [3, 1]], [[2, 3], [3, 2]], [[1, 2], [2, 1]], [[2, 3]]]
)
def test_membership_must_be_one_rooted_tree(parents):
    body = json.loads(golden())["report"]
    body["scope"]["parents"] = parents
    with pytest.raises(ValueError):
        Report.model_validate_json(wire(body))


@pytest.mark.parametrize("start", ["2026-01-02T12:00:00", 1, False])
def test_naive_or_reversed_window_fails(start):
    body = json.loads(golden())["report"]
    body["cycles"][0]["pickup_ms"] = start
    with pytest.raises(ValueError):
        Report.model_validate_json(wire(body))


def test_noncanonical_or_self_inconsistent_bytes_fail():
    raw = golden()
    for bad in (
        raw + b" ",
        raw.replace(b'"root":1', b'"root":2,"root":1'),
        raw.replace(pin(raw).digest.encode(), b"a" * 64),
        b"invalid",
    ):
        with pytest.raises(Rejected):
            decode(bad, pin(raw))


def test_partial_keeps_only_observed_work():
    m = Measure.model_validate_json(
        b'{"basis":"effort","unit":"agent_ms","coverage":"partial","reasons":["gap"],"observed":15,"cutoff_ms":30,"view":"shared"}'
    )
    assert m.verified is None and m.observed == 15


def test_exact_cost_survives_round_trip():
    q = Quantity.model_validate_json(
        b'{"basis":"estimated","unit":"money","currency":"USD","value":"0.000020","price":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"}'
    )
    assert q.value == "0.000020"


@pytest.mark.parametrize("value", ["-1", "1e2", "0.5", "9" * 39, 5])
def test_token_quantities_require_bounded_integer_strings(value):
    with pytest.raises(ValueError):
        Quantity.model_validate_json(
            wire(dict(basis="output", unit="tokens", value=value))
        )


def test_additive_delivery_v1_is_rejected_by_v2():
    legacy = {
        "version": "aitm.delivery-time/v1",
        "actual_ms": 20,
        "coverage": "complete",
        "calendar_ms": 10,
        "backlog_ms": 0,
        "ready_ms": 0,
        "user_pause_ms": 0,
        "reviewer_ms": 0,
        "tool_ms": 0,
        "ci_ms": 0,
        "project": "sample",
        "pickup_ms": 0,
        "start_ms": 0,
        "cycles": ["first"],
        "cutoff_ms": 10,
        "reasons": [],
        "closes": ["close"],
        "evidence": [],
    }
    with pytest.raises(Rejected):
        decode(wire(legacy), pin(golden()))


def parallel_without_derived_measures():
    body = json.loads(golden("parallel"))["report"]
    body["measures"] = [
        m for m in body["measures"] if m["basis"] not in ("engaged_wall", "concurrency")
    ]
    return body


@pytest.mark.parametrize(
    ("name", "ratio"), [("zero", "0"), ("parallel", "5"), ("pause", "1")]
)
def test_ratio_requires_matching_complete_positive_delivery_and_effort(name, ratio):
    body = (
        parallel_without_derived_measures()
        if name == "parallel"
        else json.loads(golden(name))["report"]
    )
    body["measures"].append(
        dict(
            basis="concurrency",
            unit="ratio",
            coverage="complete",
            verified=ratio,
            cutoff_ms=body["cutoff_ms"],
        )
    )
    with pytest.raises(ValueError):
        Report.model_validate_json(wire(body))


def test_exact_ratio_and_independent_missing_and_partial_cost():
    body = json.loads(golden("coordinator"))["report"]
    body["pricing"] = "d" * 64
    body["measures"].extend(
        [
            dict(
                basis="concurrency",
                unit="ratio",
                coverage="complete",
                verified="6.5",
                cutoff_ms=body["cutoff_ms"],
            ),
            dict(
                basis="estimated",
                unit="money",
                currency="USD",
                coverage="partial",
                observed="0.000020",
                price="d" * 64,
                reasons=["missing-price"],
                cutoff_ms=15,
            ),
            dict(
                basis="billed",
                unit="money",
                currency="USD",
                coverage="unknown",
                reasons=["missing-bill"],
                cutoff_ms=15,
            ),
        ]
    )
    report = Report.model_validate_json(wire(body))
    assert decode(encode(report), pin(encode(report))).measures[-1].verified is None


@pytest.mark.parametrize("changes", [{"story": 8}, {"actor": "private/path"}])
def test_plan_rejects_outside_assignment_or_native_path(changes):
    from aitm_core.metrics.contract import PlanRevision

    assignment = dict(
        assignment="w", story=2, actor="a", role="worker", attempt="first"
    )
    plan = dict(
        scope=json.loads(golden())["report"]["scope"],
        cycle="first",
        revision="a" * 64,
        effective_ms=0,
        acknowledgment="b" * 64,
        clock="utc",
        producers=["host"],
        routes=["internal"],
        assignments=[assignment],
        integration_owner="a",
    )
    accepted = PlanRevision.model_validate_json(wire(plan))
    assert accepted.assignments[0].actor == "a"
    assignment.update(changes)
    with pytest.raises(ValueError):
        PlanRevision.model_validate_json(wire(plan))


def test_reversed_shared_slice_fails():
    from aitm_core.metrics.contract import Contribution

    item = dict(
        scope=json.loads(golden())["report"]["scope"],
        occurrence="shared",
        source="a" * 64,
        cycle="first",
        attempt="first",
        plan="b" * 64,
        kind="review",
        start_ms=1,
        end_ms=1,
        consumers=[2, 3],
    )
    assert Contribution.model_validate_json(wire(item)).consumers == (2, 3)
    with pytest.raises(ValueError):
        Contribution.model_validate_json(wire(item | {"end_ms": 0}))


@pytest.mark.parametrize(
    "fields",
    [
        {"basis": "estimated", "unit": "money", "currency": "USD", "value": "1"},
        {"basis": "reported", "unit": "money", "value": "1"},
        {"basis": "actual", "unit": "ms", "value": "1"},
    ],
)
def test_invalid_amounts_fail(fields):
    with pytest.raises(ValueError):
        Quantity.model_validate_json(wire(fields))


def test_missing_clock_stays_unknown():
    body = json.loads(golden("missing-end"))["report"]
    body["measures"] = [
        dict(
            basis="actual",
            unit="ms",
            coverage="unknown",
            reasons=["no-ack"],
            cutoff_ms=0,
        )
    ]
    report = Report.model_validate_json(wire(body))
    assert report.measures[0].verified is None


@pytest.mark.parametrize("pricing", [None, "c" * 64])
def test_estimate_is_bound_to_report_pricing(pricing):
    body = json.loads(golden())["report"]
    body["measures"].append(
        dict(
            basis="estimated",
            unit="money",
            currency="USD",
            price="d" * 64,
            coverage="complete",
            verified="0",
            cutoff_ms=0,
        )
    )
    if pricing:
        body["pricing"] = pricing
    with pytest.raises(ValueError):
        Report.model_validate_json(wire(body))


@pytest.mark.parametrize(
    "changes",
    [
        {"cutoff_ms": 0},
        {"view": "direct"},
        {"subject": "other"},
        {"coverage": "partial", "verified": None, "reasons": ["gap"]},
    ],
)
def test_mismatched_effort_cannot_support_ratio(changes):
    body = parallel_without_derived_measures()
    body["measures"][1].update(changes)
    body["measures"].append(
        dict(
            basis="concurrency",
            unit="ratio",
            coverage="complete",
            verified="6",
            cutoff_ms=body["cutoff_ms"],
        )
    )
    with pytest.raises(ValueError):
        Report.model_validate_json(wire(body))


def test_event_wire_is_independent_of_core_python_types():
    from aitm_core.metrics.codec import decode_record, encode_record
    from aitm_core.metrics.contract import Fact

    event = dict(
        scope=json.loads(golden())["report"]["scope"],
        plan="a" * 64,
        cycle="first",
        attempt="first",
        producer="observer",
        sequence=1,
        previous=None,
        event="pickup",
        occurrence="r1",
        source="b" * 64,
        payload="c" * 64,
        kind="pickup",
        at_ms=0,
        clock="utc",
        precision="ms",
    )
    raw = wire(dict(version="aitm.metrics/v2", kind="Fact", record=event))
    fact = decode_record(raw, Fact)
    assert fact.previous is None and fact.at_ms == 0
    assert encode_record(fact) == raw
    del event["previous"]
    with pytest.raises(Rejected):
        decode_record(
            wire(dict(version="aitm.metrics/v2", kind="Fact", record=event)), Fact
        )
    for bad in (
        raw + b" ",
        b"\xff",
        raw.replace(b"Fact", b"Checkpoint"),
        raw.replace(b"v2", b"v1"),
        raw.replace(b'"utc"', b'"/private/canary"'),
    ):
        with pytest.raises(Rejected):
            decode_record(bad, Fact)


def test_unpriced_usage_can_be_explicitly_unknown():
    m = Measure.model_validate_json(
        wire(
            dict(
                basis="estimated",
                unit="money",
                currency="USD",
                coverage="unknown",
                reasons=["no-price"],
                cutoff_ms=0,
            )
        )
    )
    assert m.price is None and m.verified is None


def test_unsupported_ratio_cannot_have_an_observed_subtotal():
    with pytest.raises(ValueError):
        Measure.model_validate_json(
            wire(
                dict(
                    basis="concurrency",
                    unit="ratio",
                    observed="1",
                    coverage="partial",
                    reasons=["gap"],
                    cutoff_ms=0,
                )
            )
        )


@pytest.mark.parametrize("name,value", [("zero", 1), ("reopen", 1800000)])
def test_actual_cannot_exceed_accepted_cycles(name, value):
    doc = json.loads(golden(name))["report"]
    doc["measures"][0]["verified"] = value
    with pytest.raises(ValueError):
        Report.model_validate_json(wire(doc))


@pytest.mark.parametrize("bad", [{"value": 2**53}, {"value": float("inf")}])
def test_invalid_wire_numbers_receive_typed_rejection(bad):
    from aitm_core.metrics.codec import decode_record

    with pytest.raises(Rejected):
        decode_record(wire({"record": bad}), Quantity)


@pytest.mark.parametrize(
    ("basis", "correct"), [("gross", 1800000), ("closed_gap", 600000)]
)
def test_calendar_claims_match_acknowledged_endpoints(basis, correct):
    doc = json.loads(golden("reopen"))["report"]
    metric = doc["measures"][1]
    metric.update(basis=basis, verified=correct)
    assert Report.model_validate_json(wire(doc)).measures[1].verified == correct
    metric["verified"] += 1
    with pytest.raises(ValueError):
        Report.model_validate_json(wire(doc))


def test_shared_batch_has_one_root_clock_and_no_copied_effort():
    raw = golden("shared-batch")
    report = decode(raw, pin(raw))
    root, *children = report.measures[:-2]
    assert (root.basis, root.verified) == ("actual", 3600000)
    assert [m.subject for m in children] == [f"child-{i}" for i in range(2, 8)]
    assert all(
        m.basis == "effort"
        and m.coverage == "unknown"
        and m.verified is None
        and m.observed is None
        for m in children
    )
    assert encode(report) == raw


@pytest.mark.parametrize(
    ("actual", "parked", "user_only"),
    [
        (100, 10, 20),
        (69, 10, 20),
        (69, 10, None),
        (69, None, 20),
        (99, None, None),
        (91, 10, None),
        (None, 81, 20),
        (100, None, 1),
        (None, 101, None),
        (None, None, 101),
    ],
)
def test_impossible_delivery_partitions_fail_even_with_valid_pins(
    actual, parked, user_only
):
    doc = json.loads(golden("pause"))
    body = doc["report"]
    body["measures"] = [
        m | {"verified": minutes * 60000}
        for m, minutes in zip(
            body["measures"], (actual, parked, user_only), strict=True
        )
        if minutes is not None
    ]
    authority = pin(wire(doc))
    doc["digest"] = authority.digest
    with pytest.raises(Rejected):
        decode(wire(doc), authority)


@pytest.mark.parametrize(
    "different", [{"view": "direct"}, {"subject": "other"}, {"cutoff_ms": 6000001}]
)
def test_verified_actual_cannot_escape_exclusions(different):
    body = json.loads(golden("pause"))["report"]
    body["cutoff_ms"] = 6000001
    body["measures"][0].update(verified=6000000, **different)
    with pytest.raises(ValueError):
        Report.model_validate_json(wire(body))


def test_one_millisecond_cannot_account_for_six_hours_without_exclusions():
    body = json.loads(golden("sequential"))["report"]
    body["measures"][0]["verified"] = 1
    with pytest.raises(ValueError):
        Report.model_validate_json(wire(body))


@pytest.mark.parametrize("index", [1, 2])
@pytest.mark.parametrize(
    "incomplete",
    [
        {"coverage": "unknown"},
        {"coverage": "partial"},
        {"coverage": "partial", "observed": 0},
        {"coverage": "partial", "observed": 60000},
    ],
)
def test_even_balanced_actual_rejects_incomplete_exclusions(index, incomplete):
    body = json.loads(golden("pause"))["report"]
    actual = body["measures"][0]
    sibling = body["measures"][index]
    actual["verified"] += sibling.pop("verified") - incomplete.get("observed", 0)
    sibling.update(reasons=["missing-release"], **incomplete)
    with pytest.raises(ValueError):
        Report.model_validate_json(wire(body))


@pytest.mark.parametrize("index", [1, 2])
def test_certified_partition_cannot_omit_even_a_zero_exclusion(index):
    body = json.loads(golden("pause"))["report"]
    body["measures"][0]["verified"] += body["measures"].pop(index)["verified"]
    with pytest.raises(ValueError):
        Report.model_validate_json(wire(body))


def test_partial_disjoint_subtotals_cannot_overrun_the_cycle():
    body = json.loads(golden("pause"))["report"]
    actual, parked, wait = body["measures"]
    for part in (actual, wait):
        part.update(
            coverage="partial",
            reasons=["missing-release"],
            observed=part.pop("verified"),
        )
    report = Report.model_validate_json(wire(body))
    assert [m.observed for m in report.measures] == [4200000, None, 1200000]
    assert report.measures[0].verified is None
    wait["observed"] += 1
    with pytest.raises(ValueError):
        Report.model_validate_json(wire(body))


@pytest.mark.parametrize("open_cycle", [False, True])
def test_partial_time_cannot_exceed_elapsed_windows_at_its_cutoff(open_cycle):
    body = json.loads(golden("reopen"))["report"]
    body["measures"] = body["measures"][:1]  # No closed-gap claim for an open cycle.
    body["cutoff_ms"] = 1500000
    body["cycles"][-1]["ack_ms"] = 1500000
    if open_cycle:
        del body["cycles"][-1]["ack_ms"]
    actual = body["measures"][0]
    del actual["verified"]
    actual.update(
        coverage="partial", observed=900000, cutoff_ms=1500000, reasons=["gap"]
    )
    assert Report.model_validate_json(wire(body)).measures[0].observed == 900000
    actual["observed"] += 1
    with pytest.raises(ValueError):
        Report.model_validate_json(wire(body))


@pytest.mark.parametrize(
    "basis", ["actual", "parked", "user_only", "gross", "closed_gap"]
)
@pytest.mark.parametrize(
    "change", [{"view": "direct"}, {"subject": "actor"}, {"cutoff_ms": 6000000}]
)
def test_clock_is_inclusive_and_current_even_when_numbers_balance(basis, change):
    body = json.loads(golden("pause"))["report"]
    body["cutoff_ms"] += 1
    for m in body["measures"]:
        m["cutoff_ms"] += 1
    body["measures"].extend(
        [
            dict(
                basis=b,
                unit="ms",
                verified=n,
                coverage="complete",
                cutoff_ms=body["cutoff_ms"],
            )
            for b, n in [("gross", 6000000), ("closed_gap", 0)]
        ]
    )
    next(m for m in body["measures"] if m["basis"] == basis).update(change)
    with pytest.raises(ValueError):
        Report.model_validate_json(wire(body))


def test_attributed_work_and_approval_ids_leave_clock_alone():
    body = json.loads(golden("pause"))["report"]
    body["measures"].extend(
        [
            dict(
                basis="approval",
                unit="ms",
                subject="grant-1",
                verified=300000,
                coverage="complete",
                cutoff_ms=6000000,
            ),
            dict(
                basis="effort",
                unit="agent_ms",
                view="direct",
                subject="reviewer",
                verified=100,
                coverage="complete",
                cutoff_ms=5000000,
            ),
        ]
    )
    assert Report.model_validate_json(wire(body)).measures[0].verified == 4200000


@pytest.mark.parametrize(
    ("wall", "effort"), [(3600001, 6000000), (3600000, 3599999), (0, 1)]
)
def test_engaged_wall_fits_delivery_and_same_population_effort(wall, effort):
    body = json.loads(golden("coordinator"))["report"]
    body["measures"][1]["verified"] = wall
    body["measures"][2]["verified"] = effort
    with pytest.raises(ValueError):
        Report.model_validate_json(wire(body))


def test_engagement_cannot_fill_excluded_time():
    body = json.loads(golden("pause"))["report"]
    body["measures"].append(
        dict(
            basis="engaged_wall",
            unit="ms",
            coverage="partial",
            observed=4200001,
            reasons=["gap"],
            cutoff_ms=6000000,
        )
    )
    with pytest.raises(ValueError):
        Report.model_validate_json(wire(body))


def test_positive_effort_cannot_fit_a_zero_delivery():
    body = json.loads(golden())["report"]
    body["measures"].append(
        dict(
            basis="effort",
            unit="agent_ms",
            coverage="complete",
            verified=1,
            cutoff_ms=0,
        )
    )
    with pytest.raises(ValueError):
        Report.model_validate_json(wire(body))


def test_second_exclusion_cannot_hide_in_another_view():
    body = parallel_without_derived_measures()
    body["measures"].append(
        dict(
            basis="parked",
            unit="ms",
            view="direct",
            verified=10,
            coverage="complete",
            cutoff_ms=3600000,
        )
    )
    with pytest.raises(ValueError):
        Report.model_validate_json(wire(body))


def test_overlap_reconciles_only_with_matching_effort_and_wall():
    body = json.loads(golden("coordinator"))["report"]
    body["measures"].append(
        dict(
            basis="overlap",
            unit="agent_ms",
            verified=19800000,
            coverage="complete",
            cutoff_ms=3600000,
        )
    )
    assert Report.model_validate_json(wire(body)).measures[-1].verified == 19800000
    body["measures"][-1]["verified"] -= 1
    with pytest.raises(ValueError):
        Report.model_validate_json(wire(body))


@pytest.mark.parametrize(
    ("basis", "limit"), [("gross", 1800000), ("closed_gap", 600000)]
)
def test_partial_calendar_subtotal_is_bounded_by_known_cycles(basis, limit):
    body = json.loads(golden("reopen"))["report"]
    metric = body["measures"][1]
    del metric["verified"]
    metric.update(basis=basis, coverage="partial", observed=limit, reasons=["gap"])
    assert Report.model_validate_json(wire(body)).measures[1].observed == limit
    metric["observed"] += 1
    with pytest.raises(ValueError):
        Report.model_validate_json(wire(body))


@pytest.mark.parametrize("basis", ["effort", "engaged_wall"])
def test_attribution_cannot_exceed_verified_inclusive_total(basis):
    body = json.loads(golden("coordinator"))["report"]
    metric = next(m for m in body["measures"] if m["basis"] == basis)
    metric["verified"] -= 1
    body["measures"].append(
        metric | {"view": "shared", "verified": metric["verified"] + 1}
    )
    with pytest.raises(ValueError):
        Report.model_validate_json(wire(body))


@pytest.mark.parametrize(
    ("effort", "overlap", "partial"), [(1, 1, False), (1, 1, True), (3600002, 1, False)]
)
def test_implied_wall_is_positive_and_fits_delivery(effort, overlap, partial):
    body = parallel_without_derived_measures()
    body["measures"][1]["verified"] = effort
    amount = (
        dict(coverage="partial", observed=overlap, reasons=["gap"])
        if partial
        else dict(coverage="complete", verified=overlap)
    )
    body["measures"].append(
        dict(basis="overlap", unit="agent_ms", cutoff_ms=3600000, **amount)
    )
    with pytest.raises(ValueError):
        Report.model_validate_json(wire(body))


def test_partial_effort_fits_complete_wall_plus_overlap():
    body = json.loads(golden("coordinator"))["report"]
    effort = body["measures"][2]
    del effort["verified"]
    effort.update(coverage="partial", observed=3600001, reasons=["gap"])
    body["measures"].append(
        dict(
            basis="overlap",
            unit="agent_ms",
            cutoff_ms=3600000,
            coverage="complete",
            verified=1,
        )
    )
    assert Report.model_validate_json(wire(body)).measures[2].observed == 3600001
    effort["observed"] += 1
    with pytest.raises(ValueError):
        Report.model_validate_json(wire(body))


def test_complete_overlap_bounds_partial_effort_even_without_wall():
    body = parallel_without_derived_measures()
    effort = body["measures"][1]
    del effort["verified"]
    effort.update(coverage="partial", observed=3600002, reasons=["gap"])
    body["measures"].append(
        dict(
            basis="overlap",
            unit="agent_ms",
            cutoff_ms=3600000,
            coverage="complete",
            verified=1,
        )
    )
    with pytest.raises(ValueError):
        Report.model_validate_json(wire(body))


def test_coordinator_cannot_have_zero_overlap_without_a_wall_row():
    body = json.loads(golden("coordinator"))["report"]
    body["measures"] = [m for m in body["measures"] if m["basis"] != "engaged_wall"]
    overlap = dict(
        basis="overlap",
        unit="agent_ms",
        cutoff_ms=3600000,
        coverage="complete",
        verified=19800000,
    )
    body["measures"].append(overlap)
    assert Report.model_validate_json(wire(body)).measures[-1].verified == 19800000
    overlap["verified"] = 0
    with pytest.raises(ValueError):
        Report.model_validate_json(wire(body))


def partial_clock(cycles, basis, observed):
    body = json.loads(golden("zero"))["report"]
    body["cycles"] = cycles
    body["cutoff_ms"] = 60000
    body["measures"] = [
        dict(
            basis=basis,
            unit="ms",
            coverage="partial",
            cutoff_ms=60000,
            observed=observed,
            reasons=["missing-boundary"],
        )
    ]
    return body


@pytest.mark.parametrize(
    "basis", ["actual", "parked", "user_only", "gross", "closed_gap"]
)
@pytest.mark.parametrize("observed", [0, 60000])
@pytest.mark.parametrize(
    "cycle", [{"cycle": "first"}, {"cycle": "first", "ack_ms": 60000}]
)
def test_missing_pickup_supports_no_clock_number(basis, observed, cycle):
    body = partial_clock([cycle], basis, observed)
    with pytest.raises(ValueError):
        Report.model_validate_json(wire(body))
    del body["measures"][0]["observed"]
    assert Report.model_validate_json(wire(body)).measures[0].observed is None


@pytest.mark.parametrize("basis", ["actual", "parked", "user_only", "gross"])
@pytest.mark.parametrize(
    "incomplete",
    [
        {"cycle": "first", "ack_ms": 20000},
        {"cycle": "first", "pickup_ms": 10000},
        {"cycle": "first"},
    ],
)
def test_only_independently_bounded_cycles_contribute_before_a_successor(
    basis, incomplete
):
    body = partial_clock(
        [incomplete, {"cycle": "second", "pickup_ms": 30000, "ack_ms": 40000}],
        basis,
        10000,
    )
    assert Report.model_validate_json(wire(body)).measures[0].observed == 10000
    body["measures"][0]["observed"] += 1
    with pytest.raises(ValueError):
        Report.model_validate_json(wire(body))


@pytest.mark.parametrize(
    ("basis", "limit"), [("actual", 20000), ("gross", 30000), ("closed_gap", 10000)]
)
def test_only_final_open_cycle_can_extend_to_cutoff(basis, limit):
    cycles = [
        dict(cycle="one", pickup_ms=30000, ack_ms=40000),
        dict(cycle="two", pickup_ms=50000),
    ]
    body = partial_clock(cycles, basis, limit)
    assert Report.model_validate_json(wire(body)).measures[0].observed == limit
    body["measures"][0]["observed"] += 1
    with pytest.raises(ValueError):
        Report.model_validate_json(wire(body))


def test_no_gap_inferred_through_unknown_cycle():
    body = partial_clock(
        [
            dict(cycle="one", pickup_ms=0, ack_ms=10000),
            dict(cycle="two"),
            dict(cycle="three", pickup_ms=40000, ack_ms=50000),
        ],
        "closed_gap",
        1,
    )
    with pytest.raises(ValueError):
        Report.model_validate_json(wire(body))

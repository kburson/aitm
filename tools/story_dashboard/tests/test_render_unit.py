"""Validate dashboard snapshot contracts with an in-memory planning tree."""

import pytest
from test_timing import tree

from tools.story_dashboard import render, snapshot


@pytest.fixture
def view():
    report = snapshot.build_snapshot(tree(states={186: "done"}, descendants={186: ()}))
    row = report["stories"][0]
    row["parent"] = None
    evidence = {"path": None, "url": None}
    timestamp = "2026-11-10T19:59:00Z"
    row["estimate"] = {
        "agent_hours": None,
        "size": None,
        "phase": None,
        "roles": None,
        "basis": None,
        "evidence": evidence,
        "hours": "4.0",
        "measure_basis": "clock",
    }
    clock = row["clock"]
    clock.update(
        engaged_ms=1_200_000,
        variance_ms=-1_800_000,
        idle=[{"milliseconds": 60_000, "reasons": ["user"]}],
        windows=[
            {
                "actor": "worker",
                "id": "initial",
                "opened_by": "clock-start",
                "start_utc": timestamp,
                "release_utc": None,
            }
        ],
        waits=[
            {
                "actor": "worker",
                "reason": "user",
                "start_utc": timestamp,
                "end_utc": None,
                "coverage": "partial",
            }
        ],
    )
    clock["cost"].update(kind="estimated", priced_usd="2.95", basis="api-equivalent")
    return report


def test_clock_snapshot_accepts_signed_variance_and_unresolved_endpoints(view):
    assert render._validate(view) == view["planning"]["commit"]


@pytest.mark.parametrize(
    "keys, value, reason",
    [
        pytest.param(
            ("clock", "engaged_ms"), -1, "clock duration", id="negative-duration"
        ),
        pytest.param(
            ("clock", "variance_ms"), "-1", "timing variance", id="noninteger-variance"
        ),
        pytest.param(("clock", "idle"), {}, "must be an array", id="idle-object"),
        pytest.param(
            ("clock", "idle", 0, "milliseconds"),
            -1,
            "idle duration",
            id="negative-idle",
        ),
        pytest.param(
            ("clock", "windows", 0, "opened_by"),
            [],
            "clock window",
            id="unknown-window-boundary",
        ),
        pytest.param(
            ("clock", "waits", 0, "end_utc"),
            "2026-02-30T01:00:00Z",
            "clock wait",
            id="impossible-calendar-day",
        ),
        pytest.param(
            ("clock", "cost", "kind"),
            "provider-unknown",
            "cost kind",
            id="unknown-cost-classification",
        ),
        pytest.param(
            ("clock", "cost", "priced_usd"),
            "-1.25",
            "nonnegative decimal",
            id="negative-cost",
        ),
        pytest.param(
            ("clock", "cost", "basis"), 1, "Cost basis", id="invalid-cost-basis"
        ),
        pytest.param(
            ("clock", "cost", "receipt_digests"),
            ["invalid"],
            "SHA-256 digests",
            id="invalid-receipt-digest",
        ),
        pytest.param(
            ("clock", "measure", "coverage"),
            "inferred",
            "measure coverage",
            id="unknown-evidence-coverage",
        ),
        pytest.param(
            ("clock", "measure", "milliseconds"),
            "1",
            "integer milliseconds",
            id="noninteger-measure",
        ),
        pytest.param(
            ("clock", "measure", "evidence_through_utc"),
            "2026-12-06T09:00:00-06:00",
            "evidence-through must be UTC",
            id="nonutc-evidence-timestamp",
        ),
        pytest.param(
            ("estimate", "size"), 3, "invalid estimate", id="invalid-estimate-size"
        ),
        pytest.param(
            ("estimate", "measure_basis"),
            "billable",
            "invalid estimate measure",
            id="unknown-estimate-basis",
        ),
        pytest.param(
            ("estimate", "evidence", "source_sha256"),
            "invalid",
            "evidence digest",
            id="invalid-estimate-source-digest",
        ),
        pytest.param(("state",), "frozen", "title and state", id="unknown-story-state"),
        pytest.param(
            ("timing", "calibration", "eligible"),
            "yes",
            "eligibility must be boolean",
            id="invalid-calibration-eligibility",
        ),
    ],
)
def test_dashboard_rejects_unusable_snapshot_fields(view, keys, value, reason):
    target = view["stories"][0]
    for key in keys[:-1]:
        target = target[key]
    target[keys[-1]] = value

    with pytest.raises(ValueError, match=reason):
        render._validate(view)

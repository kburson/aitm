import pytest
from aitm_github.source import ROOT
from test_history import CUT, END, raw

from aitm_history.intake import record
from aitm_history.normalize import Attestation, normalize

HEADER = "| Timestamp | Event | Active | Idle | Δ Words | Word Marker | Description |"
START = "| 2026-01-01 01:00:00 +00:00 | plan:start | 0 | 0 | 0 | 0 | x | <!-- row-sec: a=0 i=0 -->"
DONE = "| 2026-01-01 02:00:00 +00:00 | plan:done | 1h | 0 | 0 | 0 | x | <!-- row-sec: a=3600 i=0 -->"
LOG = (
    "⏱ Timing Log\n"
    + HEADER
    + "\n|---|---|---|---|---|---|---|\n"
    + START
    + "\n"
    + DONE
)


def pair(log=LOG, **changes):
    row = raw() | changes
    issue = record(row, 1, 101, False, CUT)
    note = record(
        dict(
            id=300,
            created_at=END,
            updated_at=END,
            issue_url=f"https://api.github.com{ROOT}/issues/1",
            html_url=row["html_url"] + "#issuecomment-300",
            body=log,
            user={"id": 7},
        ),
        1,
        101,
        True,
        CUT,
    )
    return issue, [note], Attestation(issue["digest"], note["digest"], 7, "plan", "one")


def test_independent_fixture_pair():
    issue, notes, authority = pair()
    result = normalize(issue, notes, authority=authority)
    assert result["eligible"] and result["actual_seconds"] == 3600
    assert result["estimates"][0]["hours"] == "2"
    for extra in (
        {},
        {"authority": authority, "drift": True},
        {"authority": Attestation("a" * 64, notes[0]["digest"], 7, "plan", "one")},
    ):
        row = normalize(issue, notes, **extra)
        assert not row["eligible"] and row["actual_seconds"] is None
    assert normalize(issue, [])["coverage"] == "unknown"
    assert normalize(issue, notes * 2)["coverage"] == "disputed"


@pytest.mark.parametrize(
    "changes",
    [
        dict(updated_at=END),
        dict(updated_at="2026-02-01T00:00:00Z"),
        dict(body="Plan Estimate: 2"),
        dict(body="Plan Estimate: published 2h\nPlan Estimate: 3h"),
        dict(state_reason="not_planned"),
        dict(user={"id": 9}),
    ],
)
def test_unqualified(changes):
    i, c, a = pair(**changes)
    assert not normalize(i, c, authority=a)["eligible"]


@pytest.mark.parametrize(
    "log",
    [
        LOG.replace("3600", "3601"),
        LOG.replace("02:00:00", "00:59:00"),
        LOG.replace("1h", "Unknown"),
        LOG.replace("a=3600", "a=NaN"),
        LOG.replace("plan:done", "close:done"),
        LOG.replace("Timestamp", "Other"),
        LOG.replace("01:00:00", "27:00:00"),
    ],
)
def test_invalid_clocks(log):
    i, c, a = pair(log)
    assert normalize(i, c, authority=a)["actual_seconds"] is None


@pytest.mark.parametrize("hours", ["20", "100"])
def test_decimal_hours(hours):
    i, c, a = pair(body=f"Plan Estimate: published {hours}h")
    assert normalize(i, c, authority=a)["estimates"][0]["hours"] == hours


def test_contradiction_disputed():
    i, c, a = pair(log=LOG.replace("1h", "2h"))
    assert normalize(i, c, authority=a)["coverage"] == "disputed"


def test_empty_display_with_zero_metadata_is_not_a_contradiction():
    i, c, _ = pair(LOG.replace("| 0 | 0 |", "|  |  |"))
    row = normalize(i, c)
    assert "unverified-duration" not in row["reasons"]
    assert row["actual_seconds"] is None
    i, c, _ = pair(LOG.replace("1h", ""))
    assert "unverified-duration" in normalize(i, c)["reasons"]

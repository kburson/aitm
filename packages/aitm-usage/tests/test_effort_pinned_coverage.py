from contextlib import nullcontext
from dataclasses import replace
from datetime import UTC, datetime
from types import SimpleNamespace
from uuid import UUID

import pytest
from test_effort_session import CHILD, OWNER, PROJECT, REMOTE, SESSION, layout
from test_effort_session import session_api as session_api
from test_ledger import _QueryRows

from aitm_usage.effort.pinned_coverage import (
    canonical,
    export_coverage,
    validate_coverage,
)
from aitm_usage.effort.receipts import (
    Enrollment,
    Outcome,
    Role,
    TimeBasis,
    UsageReceipt,
    UsageScope,
)
from aitm_usage.effort.session import SessionStore, validate_public_receipt
from aitm_usage.effort.store import EffortError
from aitm_usage.types import Availability, TokenCounts, _encode

WINDOW = {
    "window_start_utc": "2026-11-25T00:00:00Z",
    "window_end_utc": "2026-11-25T01:00:00Z",
    "cutoff_utc": "2026-11-25T02:00:00Z",
}


def authority(attempts, **changes):
    return {
        "schema": "aitm.story-effort-admission/v1",
        "project": str(PROJECT),
        "story": 457,
        "window": WINDOW,
        "sessions": [str(SESSION)],
        "attempts": [str(attempt) for attempt in attempts],
        "missing": [],
        "unattributed": 0,
        "verified_no_work": False,
        "source_sha256": "d" * 64,
    } | changes


def test_export_preserves_attempt_identity_through_story_switch(session_api, tmp_path):
    store, launch, turn = layout(session_api, tmp_path / "store.sqlite")
    store.bind(SESSION, CHILD, launch, turn)
    store.accept(
        SESSION,
        UsageReceipt(
            PROJECT,
            CHILD,
            turn,
            "a" * 64,
            datetime(2026, 11, 25, 1, tzinfo=UTC),
            1,
            Availability.COMPLETE,
            Outcome.COMPLETED,
            TokenCounts(
                input_tokens=0, cached_input_tokens=0, output_tokens=0, total_tokens=0
            ),
            scope=UsageScope.BOUNDED,
            started_at=datetime(2026, 11, 25, 0, 5, tzinfo=UTC),
            ended_at=datetime(2026, 11, 25, 0, 6, tzinfo=UTC),
            time_basis=TimeBasis.NATIVE,
        ),
    )
    store.select(SESSION, 458, REMOTE)
    reopened = SessionStore(tmp_path / "store.sqlite", PROJECT)
    raw = export_coverage(
        reopened, [SESSION], 457, WINDOW, "closed", authority([OWNER, CHILD])
    )
    data = validate_coverage(raw)
    with pytest.raises(EffortError, match="session"):
        export_coverage(reopened, [SESSION, UUID(int=5)], 457, WINDOW, "open")
    (public,) = reopened.public_receipts(SESSION)
    opaque = validate_public_receipt(public)["attempt"]
    assert {r["state"] for r in data["attempts"]} == {"pending-binding", "observed"}
    assert {"attempt": opaque, "state": "observed"} in data["attempts"]
    assert all(
        s.encode() not in raw for s in ("private-canary", str(SESSION), str(OWNER))
    )
    assert raw == export_coverage(
        reopened, [SESSION], 457, WINDOW, "closed", authority([OWNER, CHILD])
    )


def test_zero_length_at_window_open_is_an_enrolled_attempt(monkeypatch):
    from test_effort_trail import evidence

    store = SessionStore.__new__(SessionStore)
    store.project_id = PROJECT
    _, native = evidence("zero-window")
    start = datetime(2026, 11, 25, tzinfo=UTC)
    receipt = replace(
        native,
        project_id=PROJECT,
        attempt_id=CHILD,
        observed_at=datetime(2026, 11, 25, 1, tzinfo=UTC),
        tokens=TokenCounts(input_tokens=0),
        started_at=start,
        ended_at=start,
    )
    enrollment = Enrollment(PROJECT, SESSION, CHILD, Role.WORKER, 457)
    responses = {
        "session_selections": ((str(SESSION),), [(1,)]),
        "session_expectations": (
            (str(SESSION),),
            [
                (
                    str(CHILD),
                    _encode(receipt.turn, type(receipt.turn)),
                    _encode(enrollment, Enrollment),
                )
            ],
        ),
        "revisions": ((str(CHILD),), [(receipt.to_json(),)]),
        "conflicts": ((str(CHILD),), []),
        "pending": ((str(CHILD),), []),
        "scope_markers": ((str(CHILD),), []),
    }

    def execute(query, options):
        table = query.split(" FROM ", 1)[1].split()[0]
        expected, rows = responses[table]
        assert options == expected
        return _QueryRows(rows)

    monkeypatch.setattr(
        store, "_transaction", lambda: nullcontext(SimpleNamespace(execute=execute))
    )
    states, _ = store.coverage_snapshot([SESSION], 457, WINDOW)
    assert states[CHILD] == "observed"


class CoverageStore:
    project_id = PROJECT

    def __init__(self, attempts=None, unresolved=0):
        self.attempts = {} if attempts is None else attempts
        self.unresolved = unresolved

    def coverage_snapshot(self, sessions, story, window):
        if sessions != [SESSION]:
            raise EffortError("Unknown effort session")
        assert (story, window) == (457, WINDOW)
        return self.attempts.copy(), self.unresolved

    @staticmethod
    def public_attempt(attempt):
        return f"{attempt.int:064x}"


def test_closed_evidence_must_match_store_and_explicit_zero():
    store = CoverageStore()
    with pytest.raises(EffortError, match="admission"):
        export_coverage(store, [SESSION], 457, WINDOW, "closed")
    with pytest.raises(EffortError, match="no-work"):
        export_coverage(store, [SESSION], 457, WINDOW, "closed", authority([]))
    zero = export_coverage(
        store, [SESSION], 457, WINDOW, "closed", authority([], verified_no_work=True)
    )
    assert validate_coverage(zero)["attempts"] == []
    store = CoverageStore({OWNER: "pending-binding"})
    with pytest.raises(EffortError, match="attempt"):
        export_coverage(
            store,
            [SESSION],
            457,
            WINDOW,
            "closed",
            authority([], verified_no_work=True),
        )
    # An explicitly unselected session also makes the independently supplied
    # admission roster inapplicable.
    with pytest.raises(EffortError, match="scope"):
        export_coverage(
            store,
            [SESSION],
            457,
            WINDOW,
            "closed",
            authority([OWNER], sessions=[str(UUID(int=5))]),
        )


def test_explicit_missing_and_unassigned_remain_visible():
    store = CoverageStore({OWNER: "pending-binding", CHILD: "pending-binding"}, 1)
    open_record = validate_coverage(
        export_coverage(store, [SESSION], 457, WINDOW, "open")
    )
    assert open_record["unattributed"] == 1
    assert len(open_record["attempts"]) == 2
    closed = export_coverage(
        store,
        [SESSION],
        457,
        WINDOW,
        "closed",
        authority([OWNER, CHILD], missing=[str(CHILD)], unattributed=1),
    )
    assert {item["state"] for item in validate_coverage(closed)["attempts"]} == {
        "pending-binding",
        "missing",
    }
    tampered = validate_coverage(closed) | {"unexpected": "secret"}
    with pytest.raises(EffortError, match="coverage"):
        validate_coverage(canonical(tampered))


def test_scope_correction_and_conflict_are_not_complete(session_api):
    from test_effort_trail import evidence

    _, native = evidence("receipt-conflict")
    initial = replace(
        native, project_id=PROJECT, attempt_id=CHILD, coverage=Availability.PARTIAL
    )
    conflict = replace(initial, source_sha256="b" * 64)

    def execute(query, arguments):
        assert "FROM conflicts" in query and arguments == (str(CHILD),)
        return [(conflict.to_json(),)]

    state = session_api._coverage_state(
        SimpleNamespace(execute=execute), str(CHILD), initial.turn, initial, None
    )
    store = CoverageStore({OWNER: "pending-binding", CHILD: state})
    data = validate_coverage(export_coverage(store, [SESSION], 457, WINDOW, "open"))
    assert {row["state"] for row in data["attempts"]} == {"pending-binding", "disputed"}


@pytest.mark.parametrize(
    "changes",
    [
        pytest.param({"schema": "foreign/v2"}, id="foreign-schema"),
        pytest.param({"story": None}, id="missing-story"),
        pytest.param({"unattributed": -1}, id="negative-unattributed"),
        pytest.param({"verified_no_work": 1}, id="untyped-no-work"),
        pytest.param(
            {"attempts": [{"attempt": "a" * 64, "state": "unrecognized"}]},
            id="unknown-state",
        ),
        pytest.param(
            {"attempts": [{"attempt": "a" * 64, "state": "observed"}] * 2},
            id="duplicate-attempt",
        ),
        pytest.param({"admission": "closed"}, id="unattested-closed"),
        pytest.param(
            {"admission": "closed", "attestation_sha256": "a" * 64},
            id="empty-closed-without-no-work",
        ),
        pytest.param({"project": 1}, id="untyped-project"),
        pytest.param(
            {"project": "00000000-0000-0000-0000-00000000000A"},
            id="noncanonical-project",
        ),
    ],
)
def test_wire_coverage_cannot_claim_authority_or_attempts_outside_its_schema(changes):
    base = validate_coverage(
        export_coverage(CoverageStore(), [SESSION], 457, WINDOW, "open")
    )
    with pytest.raises(EffortError, match="Invalid story effort coverage record"):
        validate_coverage(canonical(base | changes))


@pytest.mark.parametrize("frozen", [b"", b" "], ids=["empty", "noncanonical"])
def test_coverage_admission_requires_canonical_wire_bytes(frozen):
    data = export_coverage(CoverageStore(), [SESSION], 457, WINDOW, "open")
    with pytest.raises(EffortError, match="Invalid story effort coverage record"):
        validate_coverage(data + frozen if frozen else b"")


@pytest.mark.parametrize(
    "changes,message",
    [
        ({"schema": "missing", "unexpected": "field"}, "admission evidence fields"),
        ({"sessions": "invalid"}, "explicit admission identifiers"),
        ({"sessions": [str(SESSION), str(SESSION)]}, "Duplicate explicit admission"),
        ({"missing": [str(OWNER)]}, "observed attempt cannot"),
        ({"unattributed": 0}, "understates unresolved"),
        ({"unattributed": 1, "verified_no_work": True}, "Invalid no-work declaration"),
        ({"unattributed": 1, "timing": {}}, "Invalid admission timing joins"),
        ({"unattributed": 1, "timing": [{}]}, "Invalid admission timing joins"),
    ],
)
def test_store_reconciliation_rejects_an_overstated_admission_claim(changes, message):
    store = CoverageStore({OWNER: "observed"}, unresolved=1)
    values = {"unattributed": 1} | changes
    with pytest.raises(EffortError, match=message):
        export_coverage(
            store, [SESSION], 457, WINDOW, "closed", authority([OWNER], **values)
        )


def test_verified_no_work_cannot_claim_an_open_window():
    with pytest.raises(EffortError, match="requires closed admission"):
        export_coverage(
            CoverageStore(),
            [SESSION],
            457,
            WINDOW,
            "open",
            authority([], verified_no_work=True),
        )


def test_coverage_joins_pin_public_attempt_and_distinct_waits():
    timing = {
        "attempt": str(OWNER),
        "path": "attachments/timing/direct.json",
        "sha256": "a" * 64,
        "project": "aitm",
        "clock": "b" * 64,
        "observation": "direct",
        "waits": ["later"],
    }
    store = CoverageStore({OWNER: "observed"})
    data = export_coverage(
        store, [SESSION], 457, WINDOW, "closed", authority([OWNER], timing=[timing])
    )
    decoded = validate_coverage(data)
    assert decoded["timing"] == [timing | {"attempt": store.public_attempt(OWNER)}]
    with pytest.raises(EffortError, match="Invalid story effort coverage record"):
        validate_coverage(
            canonical(
                decoded | {"timing": [decoded["timing"][0] | {"waits": ["direct"]}]}
            )
        )


@pytest.mark.parametrize(
    "window,message",
    [
        ({}, "complete UTC reporting window"),
        (WINDOW | {"window_start_utc": WINDOW["window_end_utc"]}, "start before end"),
        (WINDOW | {"window_start_utc": "2026-02-30T00:00:00Z"}, "exact UTC timestamp"),
    ],
)
def test_report_requires_possible_ordered_utc_window(window, message):
    with pytest.raises(EffortError, match=message):
        export_coverage(CoverageStore(), [SESSION], 457, window, "open")

"""Verify session policy with scripted store rows and capture adapters."""

import asyncio
from contextlib import nullcontext
from dataclasses import replace
from datetime import timedelta
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock
from uuid import UUID

import pytest
from test_effort_session import CHILD, OWNER, PROJECT, REMOTE, SESSION, STAMP
from test_effort_session_publication import receipt
from test_effort_trail import ref

from aitm_usage.effort import session as policy
from aitm_usage.effort.capture import CaptureGap, Observation
from aitm_usage.effort.receipts import (
    Enrollment,
    NativeTurn,
    Outcome,
    Role,
    TimeBasis,
    UsageReceipt,
    UsageScope,
)
from aitm_usage.effort.store import Disposition, EffortError
from aitm_usage.types import Availability, TokenCounts, _decode, _encode

STORY = 457
FRESH = UUID(int=45)
LAUNCH = ref("launch-fixture")
OTHER_LAUNCH = ref("other-launch-fixture")
TURN = NativeTurn(
    "codex",
    "0.171.0-alpha.13.2",
    "desktop",
    ref("account"),
    ref("session"),
    ref("turn"),
)
OTHER_TURN = replace(TURN, turn=ref("other-turn"))
OWNER_ENROLLMENT = Enrollment(PROJECT, SESSION, OWNER, Role.ORCHESTRATOR, STORY)
CHILD_ENROLLMENT = Enrollment(PROJECT, SESSION, CHILD, Role.WORKER)
BOUND = policy.Expectation(OWNER_ENROLLMENT, LAUNCH, TURN)
DEFERRED = policy.Expectation(CHILD_ENROLLMENT, LAUNCH, None)
USAGE = UsageReceipt(
    PROJECT,
    OWNER,
    TURN,
    "b" * 64,
    STAMP,
    1,
    Availability.COMPLETE,
    Outcome.COMPLETED,
    TokenCounts(input_tokens=1, output_tokens=2, total_tokens=3),
    scope=UsageScope.BOUNDED,
    started_at=STAMP,
    ended_at=STAMP + timedelta(seconds=30),
    time_basis=TimeBasis.NATIVE,
)


def _row(value):
    return SimpleNamespace(fetchone=lambda: value)


@pytest.fixture
def session_store(monkeypatch):
    store = policy.SessionStore.__new__(policy.SessionStore)
    store.project_id = PROJECT
    rows = Mock()
    transaction = Mock(side_effect=lambda **_: nullcontext(rows))
    monkeypatch.setattr(store, "_transaction", transaction)
    return store, rows, transaction


@pytest.mark.parametrize(
    ("changes", "message"),
    [
        ({"schema": "unknown"}, "receipt schema or provider"),
        ({"story": False}, "positive story and revision"),
        ({"revision": 2}, "revision lineage"),
        ({"model": "unknown"}, "provider model"),
        ({"rate_inputs": (TokenCounts(),)}, "require a verified model"),
        (
            {"usage_scope": UsageScope.UNKNOWN, "tokens": TokenCounts(input_tokens=1)},
            "coverage-only",
        ),
        (
            {"started_at": STAMP, "ended_at": STAMP - timedelta(seconds=1)},
            "observation interval",
        ),
        ({"started_at": STAMP}, "requires a time basis"),
        ({"reported_grok_usd_ticks": 4}, "reported Grok usage"),
    ],
)
def test_public_receipt_refuses_invalid_metadata_without_serializing(changes, message):
    valid = _decode(receipt().data, policy.PublicReceipt)
    with pytest.raises(EffortError, match=message):
        replace(valid, **changes)


def test_public_receipt_and_rate_payloads_require_bounded_canonical_content():
    valid = receipt().data
    with pytest.raises(EffortError, match="byte limit"):
        policy.validate_public_receipt(b"x" * (policy._MAX_PUBLIC_BYTES + 1))
    with pytest.raises(EffortError, match="canonical"):
        policy.validate_public_receipt(valid + b"\n")
    with pytest.raises(EffortError, match="metadata"):
        policy.RateEvidence("untrusted metadata")
    with pytest.raises(EffortError, match="at least one request"):
        policy.RateEvidence("valid", ())


@pytest.mark.parametrize("remote", [None, "", " /fixture/planning.git", "line\nbreak"])
def test_select_refuses_invalid_remote_without_mutating_project(session_store, remote):
    store, rows, _ = session_store
    with pytest.raises(EffortError, match="configured planning remote"):
        store.select(SESSION, STORY, remote)
    rows.execute.assert_not_called()


def test_remote_lookup_requires_existing_selection(session_store):
    store, rows, _ = session_store
    rows.execute.return_value = _row((None,))
    with pytest.raises(EffortError, match="No planning remote"):
        store.remote()
    rows.execute.return_value = _row((REMOTE,))
    assert store.remote() == REMOTE


@pytest.mark.parametrize(
    "condition", ["disallowed-defer", "unselected", "conflict", "already-enrolled"]
)
def test_expectation_refuses_unverified_or_conflicting_enrollment(
    session_store, monkeypatch, condition
):
    store, rows, transaction = session_store
    expected = Mock(return_value=BOUND)
    monkeypatch.setattr(store, "_expected", expected)
    enroll = Mock(return_value=Disposition.REPLAYED)
    monkeypatch.setattr(store, "_enroll", enroll)
    if condition == "disallowed-defer":
        with pytest.raises(EffortError, match="may defer"):
            store.expect(SESSION, OWNER, Role.ORCHESTRATOR, LAUNCH, defer_story=True)
        transaction.assert_not_called()
    else:
        if condition == "unselected":
            rows.execute.side_effect = [_row(None)]
            message = "Select a story"
        elif condition == "conflict":
            rows.execute.side_effect = [
                _row((STORY, None)),
                _row((str(SESSION), OTHER_LAUNCH.value, None)),
            ]
            message = "Conflicting attempt enrollment"
        else:
            rows.execute.side_effect = [_row((STORY, None)), _row(None)]
            message = "already belongs to another enrollment"
        with pytest.raises(EffortError, match=message):
            store.expect(SESSION, OWNER, Role.ORCHESTRATOR, LAUNCH)
    assert enroll.call_count == (condition == "already-enrolled")


@pytest.mark.parametrize(
    "condition", ["invalid-parent-role", "conflicting-parent", "already-attached"]
)
def test_parent_attachment_preserves_original_assignment(
    session_store, monkeypatch, condition
):
    store, rows, _ = session_store
    child = DEFERRED
    parent = BOUND
    prior = None
    if condition == "invalid-parent-role":
        parent = replace(BOUND, enrollment=replace(OWNER_ENROLLMENT, role=Role.WORKER))
    elif condition == "conflicting-parent":
        prior = (str(FRESH),)
    else:
        child = replace(
            DEFERRED,
            enrollment=replace(CHILD_ENROLLMENT, story=STORY, parent_attempt_id=OWNER),
        )
        prior = (str(OWNER),)
    monkeypatch.setattr(store, "_expected", Mock(side_effect=[child, parent]))
    rows.execute.return_value = _row(prior)
    if condition == "already-attached":
        store.attach_parent(SESSION, CHILD, OWNER)
        statements = [c.args[0] for c in rows.execute.call_args_list]
        assert len(statements) == 2 and "INSERT OR IGNORE" in statements[1]
        assert "UPDATE enrollments" not in statements[1]
    else:
        with pytest.raises(
            EffortError, match="enrolled role|Conflicting native parent"
        ):
            store.attach_parent(SESSION, CHILD, OWNER)
        assert rows.execute.call_count == (0 if prior is None else 1)


@pytest.mark.parametrize("condition", ["provider", "unassigned", "reused-native"])
def test_native_binding_requires_supported_provider_story_and_unique_turn(
    session_store, monkeypatch, condition
):
    store, rows, _ = session_store
    expected = DEFERRED if condition == "unassigned" else replace(BOUND, native=None)
    turn = replace(TURN, provider="fixture") if condition == "provider" else TURN
    monkeypatch.setattr(store, "_expected", Mock(return_value=expected))
    rows.execute.return_value = _row((1,))
    with pytest.raises(
        EffortError, match="Unsupported provider|verified story|another binding"
    ):
        store.bind(SESSION, OWNER, LAUNCH, turn)
    assert rows.execute.call_count == (condition == "reused-native")


def test_callback_retention_requires_existing_immutable_evidence(
    session_store, monkeypatch
):
    store, rows, _ = session_store
    monkeypatch.setattr(store, "_expected", Mock(return_value=BOUND))
    rows.execute.return_value = _row(None)
    with pytest.raises(EffortError, match="no retained"):
        store.codex_callback(SESSION, OWNER)
    rows.execute.return_value = _row(("earlier",))
    with pytest.raises(EffortError, match="Conflicting Codex"):
        store.retain_codex_callback(SESSION, OWNER, "replacement")
    assert store.codex_callback(SESSION, OWNER) == b"earlier"
    assert all("SELECT" in call.args[0] for call in rows.execute.call_args_list)


def test_receipt_rate_replay_does_not_replace_immutable_rate_evidence(
    session_store, monkeypatch
):
    store, rows, _ = session_store
    rates = policy.RateEvidence("gpt-6.2-sol", (USAGE.tokens,))
    monkeypatch.setattr(store, "_expected", Mock(return_value=BOUND))
    monkeypatch.setattr(store, "_ingest", Mock(return_value=Disposition.REPLAYED))
    rows.execute.return_value = _row(None)
    with pytest.raises(EffortError, match="Conflicting rate evidence"):
        store.accept(SESSION, USAGE, rates)
    rows.execute.return_value = _row((_encode(rates, policy.RateEvidence),))
    assert store.accept(SESSION, USAGE, rates) is Disposition.REPLAYED
    assert all("SELECT" in call.args[0] for call in rows.execute.call_args_list)


def test_settlement_does_not_invent_rates_for_missing_or_unqualified_model(
    session_store, monkeypatch
):
    store, _, _ = session_store
    accept = Mock()
    monkeypatch.setattr(store, "accept", accept)
    store._settle_capture(SESSION, Observation(gap=CaptureGap.MISSING))
    accept.assert_not_called()
    observed = Observation(Outcome.COMPLETED, USAGE, model="unqualified")
    store._settle_capture(SESSION, observed)
    accept.assert_called_once_with(SESSION, USAGE, None)
    observed = replace(observed, model="gpt-6.2-sol", request_usage=(USAGE.tokens,))
    store._settle_capture(SESSION, observed)
    accept.assert_called_with(
        SESSION, USAGE, policy.RateEvidence("gpt-6.2-sol", (USAGE.tokens,))
    )


@pytest.mark.parametrize(
    "condition", ["unassigned", "wrong-launch", "already-bound", "pending"]
)
def test_run_owned_validates_custody_before_dispatch_or_receipt(
    session_store, monkeypatch, condition
):
    store, rows, _ = session_store
    expected = DEFERRED if condition == "unassigned" else BOUND
    if condition == "pending":
        expected = replace(BOUND, native=None)
    monkeypatch.setattr(store, "_expected", Mock(return_value=expected))
    capture = AsyncMock(
        return_value=SimpleNamespace(observation=Observation(gap=CaptureGap.MISSING))
    )
    monkeypatch.setattr(policy, "capture", capture)
    settle = Mock()
    monkeypatch.setattr(store, "_settle_capture", settle)
    rows.execute.return_value = _row(None)
    launch = OTHER_LAUNCH if condition == "wrong-launch" else LAUNCH
    runner = store.run_owned(SESSION, OWNER, launch, object(), object())
    if condition == "pending":
        assert asyncio.run(runner) == capture.return_value
        capture.assert_awaited_once()
    else:
        with pytest.raises(
            EffortError, match="verified story|match the enrollment|already bound"
        ):
            asyncio.run(runner)
        capture.assert_not_awaited()
    settle.assert_not_called()


def test_recover_uses_exact_bound_turn_and_rejects_unbound_before_read(
    session_store, monkeypatch
):
    store, _, _ = session_store
    expected = Mock(side_effect=[replace(BOUND, native=None), BOUND])
    monkeypatch.setattr(store, "expected", expected)
    settle = Mock()
    monkeypatch.setattr(store, "_settle_capture", settle)
    observed = Observation(Outcome.COMPLETED, USAGE)

    def recover(adapter, *, enrollment, expected_turn, evidence, max_bytes):
        assert enrollment == OWNER_ENROLLMENT and expected_turn == TURN
        assert evidence.read() == b"exact"
        assert max_bytes == 5
        return observed

    adapter = object()
    monkeypatch.setattr(policy, "recover", Mock(side_effect=recover))
    with pytest.raises(EffortError, match="no exact native binding"):
        store.recover(SESSION, OWNER, adapter, b"private")
    policy.recover.assert_not_called()
    assert store.recover(SESSION, OWNER, adapter, b"exact") is observed
    settle.assert_called_once_with(SESSION, observed)


@pytest.mark.parametrize(
    "condition",
    [
        "invalid-sessions",
        "wrong-story",
        "unassigned",
        "outside",
        "pending",
        "withdrawn",
    ],
)
def test_coverage_snapshot_reports_only_exact_eligible_story_observations(
    session_store, condition
):
    store, rows, transaction = session_store
    assignment = OWNER_ENROLLMENT
    if condition == "wrong-story":
        assignment = replace(assignment, story=458)
    elif condition == "unassigned":
        assignment = CHILD_ENROLLMENT
    native = USAGE
    if condition == "withdrawn":
        native = replace(USAGE, scope=UsageScope.UNKNOWN)
    window = (
        {
            "window_start_utc": "2026-11-26T00:00:00Z",
            "window_end_utc": "2026-11-27T00:00:00Z",
            "cutoff_utc": "2026-11-27T00:00:00Z",
        }
        if condition == "outside"
        else None
    )

    def query(sql, params):
        if "FROM session_selections" in sql:
            return _row((1,))
        if "JOIN enrollments" in sql:
            return [(str(assignment.attempt_id), None, _encode(assignment, Enrollment))]
        if "FROM revisions" in sql or condition == "pending" and "FROM pending" in sql:
            return [(native.to_json(),)]
        return []

    rows.execute.side_effect = query
    if condition == "invalid-sessions":
        with pytest.raises(EffortError, match="distinct explicit"):
            store.coverage_snapshot([SESSION, SESSION], STORY)
        transaction.assert_not_called()
        return
    if condition in ("pending", "withdrawn"):
        assert store.coverage_snapshot([SESSION], STORY, window) == (
            {OWNER: "pending-evidence" if condition == "pending" else "withdrawn"},
            0,
        )
    else:
        assert store.coverage_snapshot([SESSION], STORY, window) == (
            {},
            int(condition == "unassigned"),
        )

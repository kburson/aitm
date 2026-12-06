"""Native Grok evidence replay and conservative failure cases."""

import json
from contextlib import contextmanager, nullcontext
from dataclasses import replace
from datetime import UTC, datetime
from io import BytesIO
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock
from uuid import UUID

import pytest
from test_monitor_adapters import Evidence

from aitm_usage import monitor_types
from aitm_usage.ledger import Ledger
from aitm_usage.monitor_registry import _ServiceEvidence
from aitm_usage.sources import adapter
from aitm_usage.types import (
    DiagnosticCode,
    Provider,
    ProviderCheckpoint,
    SourceCheckpoint,
    SourceCursor,
    SourceRef,
    _decode,
    _encode,
)

FIXTURES = Path(__file__).parent / "fixtures" / "grok"
SESSION = "10000000-0000-4000-8000-000000000115"
PROMPT_A = "20000000-0000-4000-8000-000000000001"
PROMPT_B = "20000000-0000-4000-8000-000000000002"
GROK_BINARY = "197c66a63e5ac46e07450b0ca21d141ce665050a412180f185dadfae1c7a5b2a"


@pytest.fixture
def grok_source(tmp_path, monkeypatch):
    monkeypatch.setattr("aitm_usage.ledger._control_root", lambda: tmp_path / "control")
    key = Ledger.initialize(tmp_path / "evidence", UUID(int=115))
    approved_root = tmp_path / "private-approved-root"
    directory = approved_root / SESSION
    directory.mkdir(parents=True)

    def disallow_project_access(*args):
        pytest.fail("adapter attempted destination access")

    monkeypatch.setattr(Ledger, "open", disallow_project_access)
    monkeypatch.setattr(Ledger, "writer", disallow_project_access)
    return _grok_inputs(key, approved_root)


@pytest.fixture
def grok_policy(monkeypatch):
    source = _grok_inputs(
        _ServiceEvidence(b"grok-adapter-policy-fixture"),
        Path("/fixture/private-approved-root"),
    )
    source.monkeypatch = monkeypatch
    return source


def _grok_inputs(key, approved_root):
    from aitm_usage.sources import grok

    checkout = key.pseudonymize("grok-checkout", "verified-checkout")
    origin = grok.GrokOrigin(
        session_id=SESSION,
        system="Darwin",
        architecture="arm64",
        version="1.0.77",
        build="50ca579fa996",
        executable_digest=GROK_BINARY,
        format_version=1,
        lineage_id=SESSION,
        incarnation=key.pseudonymize("grok-incarnation", "incarnation-1"),
        checkout=checkout,
    )
    root = adapter.SourceRoot(
        approved_root, datetime(2026, 1, 1, tzinfo=UTC), (), Evidence(key)
    )
    pending_receipts = {
        (SESSION, PROMPT_A, "synthetic-event-1"): key.pseudonymize("grok-receipt", "a"),
        (SESSION, PROMPT_B, "synthetic-event-7"): key.pseudonymize("grok-receipt", "b"),
    }
    rows = (FIXTURES / "updates.jsonl").read_bytes().splitlines(keepends=True)
    snapshot = json.loads((FIXTURES / "usage.json").read_text())
    headless = json.loads((FIXTURES / "headless.json").read_text())

    return SimpleNamespace(
        key=key,
        root=root,
        directory=approved_root / SESSION,
        origin=origin,
        rows=rows,
        snapshot=snapshot,
        headless=headless,
        pending_receipts=pending_receipts,
        module=grok,
        checkout=checkout,
    )


def _batch(
    source,
    rows,
    snapshot=None,
    cursor=None,
    *,
    origin=None,
    verifier=None,
    headless=None,
):
    (source.directory / "updates.jsonl").write_bytes(b"".join(rows))
    snapshot_path = source.directory / "usage.json"
    if snapshot is None:
        snapshot_path.unlink(missing_ok=True)
    else:
        snapshot_path.write_text(json.dumps(snapshot))
    reader = _reader(source, origin, verifier, headless)
    (locator,) = reader.discover(source.root)
    return reader.read_delta(locator, cursor)


def _reader(source, origin, verifier, headless):
    return source.module.GrokAdapter(
        lambda _: source.origin if origin is None else origin,
        verifier
        if verifier is not None
        else lambda *parts: source.pending_receipts.get(parts),
        headless,
    )


def _unit_batch(
    source,
    rows,
    snapshot=None,
    cursor=None,
    *,
    origin=None,
    verifier=None,
    headless=None,
):
    reader = _reader(source, origin, verifier, headless)
    with _policy_locator(source, rows, snapshot, origin) as locator:
        return reader.read_delta(locator, cursor)


@contextmanager
def _policy_locator(source, rows, snapshot, origin=None):
    path = source.directory / "updates.jsonl"
    identity = ((1, 2), (1, 3))
    origin = source.origin if origin is None else origin
    source_ref = source.root.evidence.pseudonymize("grok-stream", origin.lineage_id)
    locator = adapter.SourceLocator(
        adapter._GrokSource(
            path, origin, source.root, SimpleNamespace(identity=identity), source_ref
        )
    )
    with _policy_input_files(source, rows, snapshot, identity):
        yield locator


@contextmanager
def _policy_input_files(source, rows, snapshot, identity):
    path = source.directory / "updates.jsonl"
    contents = {path: b"".join(rows)}
    if snapshot is not None:
        contents[path.with_name("usage.json")] = json.dumps(snapshot).encode()

    def open_snapshot(file, *, identity_prefix):
        assert identity_prefix == (identity if file == path else identity[:-1])
        if file not in contents:
            raise FileNotFoundError(file)
        data = contents[file]
        return nullcontext(
            (BytesIO(data), SimpleNamespace(stat=SimpleNamespace(st_size=len(data))))
        )

    with source.monkeypatch.context() as patch:
        patch.setattr(source.module, "_open_snapshot", open_snapshot)
        patch.setattr(source.module, "_verify_snapshot", lambda *args: None)
        yield


def _set_usage(row, **values):
    envelope = json.loads(row)
    envelope["params"]["update"]["usage"].update(values)
    return json.dumps(envelope).encode() + b"\n"


def _second_snapshot(source):
    return {"sessionId": SESSION, "turns": [source.snapshot["turns"][1]]}


def _codes(batch):
    return {entry.code for entry in batch.diagnostics}


def test_grok_surface_is_separate_from_the_legacy_provider():
    assert getattr(monitor_types.MonitorProvider, "GROK", None) is not None
    with pytest.raises((ValueError, TypeError)):
        _decode('"grok"', Provider)


@pytest.mark.parametrize("provider", [Provider.CODEX, Provider.CLAUDE])
def test_pre_grok_stream_cursor_bytes_still_round_trip(grok_policy, provider):
    ref = grok_policy.key.pseudonymize("old-cursor", "fixture")
    checkpoint = SourceCheckpoint(
        SourceCursor(ref, ref, ref, 0, ref),
        ProviderCheckpoint(provider),
    )
    old = '{"checkpoint":' + _encode(checkpoint, SourceCheckpoint) + "}"
    decoded = _decode(old, adapter.StreamCursor)
    assert decoded == adapter.StreamCursor(checkpoint)
    assert _encode(decoded, adapter.StreamCursor) == old


def test_grok_observation_round_trips_in_the_versioned_payload(grok_policy):
    s = grok_policy
    first = _unit_batch(s, s.rows, s.snapshot).observations[0]
    revision = monitor_types.MonitorRevision(first.key, first.revision, first.usage)
    encoded = _encode(revision, monitor_types.MonitorRevision)
    assert _decode(encoded, monitor_types.MonitorRevision) == revision
    assert json.loads(encoded)["observation"]["provider"] == "grok"


def test_resume_and_snapshot_replay_count_two_distinct_turns(grok_policy):
    s = grok_policy
    single = _unit_batch(s, s.rows, s.snapshot)
    assert single.diagnostics == ()
    assert len(single.observations) == len(single.boundaries) == 2
    assert len({item.key for item in single.observations}) == 2
    assert single.observations[0].usage.observed_at == datetime.fromtimestamp(
        1793491200.010, UTC
    )
    first = _unit_batch(
        s, s.rows[:5], {"sessionId": SESSION, "turns": s.snapshot["turns"][:1]}
    )
    assert len(first.observations) == 1
    restored = _decode(
        _encode(first.cursor, adapter.StreamCursor), adapter.StreamCursor
    )
    second = _unit_batch(s, s.rows, s.snapshot, restored)
    assert (*first.observations, *second.observations) == single.observations
    assert second.observations[0].project_context == s.checkout
    repeat = _unit_batch(s, s.rows, s.snapshot, second.cursor)
    assert repeat.observations == repeat.diagnostics == ()
    assert repeat.cursor == second.cursor


def test_cold_restart_at_every_native_row_and_with_partial_tail(grok_policy):
    s = grok_policy
    complete = _unit_batch(s, s.rows, s.snapshot)
    for cut in range(len(s.rows) + 1):
        prior = _unit_batch(s, s.rows[:cut], s.snapshot)
        wire = adapter.StreamCursor | None
        restored = _decode(_encode(prior.cursor, wire), wire)
        later = _unit_batch(s, s.rows, s.snapshot, restored)
        assert (*prior.observations, *later.observations) == complete.observations
    partial = _unit_batch(s, [*s.rows[:4], s.rows[4][:20]], s.snapshot)
    assert not partial.observations and not partial.cursor


def test_grok_positions_match_the_marked_and_next_unmarked_completions(grok_policy):
    s = grok_policy
    first_hook = (SESSION, PROMPT_A, "synthetic-event-1")
    receipt = s.pending_receipts[first_hook]
    batch = _unit_batch(
        s,
        s.rows,
        s.snapshot,
        verifier=lambda *hook: receipt if hook == first_hook else None,
    )

    (marked, following) = batch.observations
    (linked,) = batch.boundaries
    boundary = linked.boundary
    checkpoint = batch.cursor.checkpoint
    session = s.key.pseudonymize("grok-session", SESSION)

    assert boundary.receipt_ref == receipt
    assert marked.position.session_ref == boundary.session_ref == session
    assert following.position.session_ref == session
    assert (
        marked.position.stream_ref
        == following.position.stream_ref
        == boundary.stream_ref
        == checkpoint.stream_ref
    )
    assert marked.position.ordinal == boundary.ordinal == len(b"".join(s.rows[:4]))
    assert following.position.ordinal == len(b"".join(s.rows[:9]))
    assert marked.position.ordinal < following.position.ordinal


def test_hookless_eligible_completion_keeps_native_interval(grok_policy):
    s = grok_policy
    result = _unit_batch(
        s, s.rows[1:5], {"sessionId": SESSION, "turns": s.snapshot["turns"][:1]}
    )
    (item,) = result.observations
    assert not result.boundaries
    assert item.time_basis is monitor_types.ObservationTimeBasis.NATIVE_COMPLETION
    assert item.project_context == s.checkout
    absent = _unit_batch(s, s.rows[1:5], origin=replace(s.origin, checkout=None))
    assert absent.observations[0].project_context is None


def test_fork_excludes_inherited_turns(grok_policy):
    s = grok_policy
    origin = replace(s.origin, inherited_prompt_ids=frozenset({PROMPT_A}))
    result = _unit_batch(s, s.rows, _second_snapshot(s), origin=origin)
    assert len(result.observations) == 1
    assert result.observations[0].usage.tokens.output_tokens == 38


@pytest.mark.parametrize("fork", [False, True])
def test_nearby_excluded_turn_does_not_dispute_an_eligible_turn(grok_policy, fork):
    s = grok_policy
    followup = []
    for row, tick in zip(s.rows[6:], (150, 160, 190, 200), strict=True):
        envelope = json.loads(row)
        meta = envelope["params"]["_meta"]
        meta["agentTimestampMs"] = 1793491200000 + tick
        envelope["timestamp"] = meta["agentTimestampMs"] // 1000
        followup.append(json.dumps(envelope).encode() + b"\n")
    s.snapshot["turns"][1]["endedAt"] = "2026-11-01T00:00:00.185000+00:00"
    if fork:
        s.origin = replace(s.origin, inherited_prompt_ids=frozenset({PROMPT_A}))
    else:
        s.root = replace(s.root, cutoff=datetime.fromtimestamp(1793491200.100, UTC))
    prefix = _unit_batch(s, s.rows[:5])
    assert not prefix.observations
    wire = adapter.StreamCursor
    prior = _decode(_encode(prefix.cursor, wire), wire)
    result = _unit_batch(s, [*s.rows[:5], *followup], s.snapshot, prior)
    (eligible,) = result.observations
    assert eligible.usage.tokens.output_tokens == 38
    assert DiagnosticCode.IDENTITY_CONFLICT not in _codes(result)


def test_late_folded_parent_never_adds_to_child(grok_policy):
    s = grok_policy
    child = _unit_batch(s, s.rows[:5])
    (prior,) = child.observations
    folded = _set_usage(s.rows[4], modelCalls=2)
    after = _unit_batch(s, [*s.rows[:5], folded], cursor=child.cursor)
    assert not after.observations and after.cursor == child.cursor
    (gap,) = after.diagnostics
    assert gap.code is DiagnosticCode.OVERLAP_UNVERIFIED
    assert gap.observation_key == prior.key


def test_snapshot_conflict_and_cache_categories(grok_policy):
    s = grok_policy
    result = _unit_batch(s, s.rows, s.snapshot)
    tokens = result.observations[0].usage.tokens
    assert (
        tokens.uncached_input_tokens,
        tokens.cache_read_tokens,
        tokens.cache_creation_tokens,
    ) == (12789, 1152, 0)
    changed = json.loads(json.dumps(s.snapshot))
    turn = changed["turns"][0]
    turn["inputTokens"] += 1
    turn["totalTokens"] += 1
    turn["modelUsage"]["grok-4.7-build"]["inputTokens"] += 1
    turn["modelUsage"]["grok-4.7-build"]["totalTokens"] += 1
    conflict = _unit_batch(s, s.rows, changed, result.cursor)
    assert not conflict.observations
    assert conflict.cursor.checkpoint.offset == result.cursor.checkpoint.offset
    assert conflict.cursor != result.cursor
    assert any(
        gap.code is DiagnosticCode.IDENTITY_CONFLICT
        and gap.observation_key == result.observations[0].key
        for gap in conflict.diagnostics
    )


def test_native_cache_creation_uses_its_own_bucket(grok_policy):
    s = grok_policy
    row = json.loads(s.rows[4])
    usage = row["params"]["update"]["usage"]
    usage["cacheCreationTokens"] = 120
    usage["modelUsage"]["grok-4.7-build"]["cacheCreationTokens"] = 120
    native = json.dumps(row).encode() + b"\n"
    result = _unit_batch(s, [*s.rows[:4], native])
    (item,) = result.observations
    assert item.usage.tokens.uncached_input_tokens == 12669
    assert item.usage.tokens.cache_read_tokens == 1152
    assert item.usage.tokens.cache_creation_tokens == 120
    assert item.usage.tokens.total_tokens == 14140


def test_internally_conflicting_snapshot_disputes_the_matched_turn(grok_policy):
    s = grok_policy
    before = _unit_batch(s, s.rows, s.snapshot)
    s.snapshot["turns"][0]["modelUsage"]["grok-4.7-build"]["costUsdTicks"] += 1
    cold = _unit_batch(s, s.rows, s.snapshot)
    resumed = _unit_batch(s, s.rows, s.snapshot, before.cursor)
    assert cold.observations == before.observations[1:]
    assert cold.boundaries == before.boundaries[1:]
    assert not resumed.observations and not resumed.boundaries
    for result in (cold, resumed):
        (dispute,) = result.diagnostics
        assert dispute.code is DiagnosticCode.IDENTITY_CONFLICT
        assert dispute.observation_key == before.observations[0].key
    assert resumed.cursor == cold.cursor


def test_retained_snapshot_dispute_allows_later_turns_and_cannot_clear_itself(
    grok_policy,
):
    s = grok_policy
    clean = _unit_batch(s, s.rows, s.snapshot)
    changed = json.loads(json.dumps(s.snapshot))
    changed["turns"][0]["costUsdTicks"] += 1
    first = _unit_batch(
        s, s.rows[:5], {"sessionId": SESSION, "turns": changed["turns"][:1]}
    )
    assert not first.observations and not first.boundaries
    wire = adapter.StreamCursor
    prior = _decode(_encode(first.cursor, wire), wire)
    second = _unit_batch(s, s.rows, changed, prior)
    assert second.observations == clean.observations[1:]
    assert second.boundaries == clean.boundaries[1:]
    assert second.cursor.checkpoint.offset > prior.checkpoint.offset
    assert second.diagnostics == first.diagnostics
    replay = _unit_batch(s, s.rows, s.snapshot, second.cursor)
    assert not replay.observations and not replay.boundaries
    assert replay.diagnostics == first.diagnostics
    assert replay.cursor == second.cursor


def test_duplicate_prompt_with_conflicting_verified_marker_disputes_after_restart(
    grok_policy,
):
    s = grok_policy
    before = _unit_batch(s, s.rows[:5])
    restored = _decode(
        _encode(before.cursor, adapter.StreamCursor), adapter.StreamCursor
    )
    hook = json.loads(s.rows[0])
    hook["params"]["_meta"]["eventId"] = "another-verified-marker"
    s.pending_receipts[(SESSION, PROMPT_A, "another-verified-marker")] = (
        s.key.pseudonymize("grok-receipt", "different-scope")
    )
    replay = [*s.rows[:5], json.dumps(hook).encode() + b"\n", *s.rows[1:5]]
    result = _unit_batch(s, replay, cursor=restored)
    assert not result.observations and not result.boundaries
    (dispute,) = result.diagnostics
    assert dispute.code is DiagnosticCode.IDENTITY_CONFLICT
    assert dispute.observation_key == before.observations[0].key
    assert result.cursor == restored


def test_late_hook_cannot_backdate_a_receipt(grok_policy):
    s = grok_policy
    before = _unit_batch(s, s.rows[1:5])
    late = _unit_batch(s, [*s.rows[1:5], s.rows[0], s.rows[4]], cursor=before.cursor)
    assert not late.observations and not late.boundaries and not late.diagnostics
    assert late.cursor.checkpoint.offset > before.cursor.checkpoint.offset


def test_duplicate_cannot_evade_dispute_by_crossing_the_cutoff(grok_policy):
    s = grok_policy
    s.root = replace(s.root, cutoff=datetime.fromtimestamp(1793491200, UTC))
    before = _unit_batch(s, s.rows[:5])
    duplicate = json.loads(s.rows[4])
    duplicate["timestamp"] -= 1
    duplicate["params"]["_meta"]["agentTimestampMs"] -= 1000
    revised = _unit_batch(
        s, [*s.rows[:5], json.dumps(duplicate).encode() + b"\n"], cursor=before.cursor
    )
    assert not revised.observations and revised.cursor == before.cursor
    (dispute,) = revised.diagnostics
    assert dispute.code is DiagnosticCode.IDENTITY_CONFLICT
    assert dispute.observation_key == before.observations[0].key


def test_bounded_snapshot_records_all_keyed_disputes(grok_policy):
    s = grok_policy
    before = _unit_batch(s, s.rows, s.snapshot)
    for row in s.snapshot["turns"]:
        row["costUsdTicks"] += 1
    replay = _unit_batch(s, s.rows, s.snapshot, before.cursor)
    assert not replay.observations
    assert replay.cursor.checkpoint.offset == before.cursor.checkpoint.offset
    assert replay.cursor != before.cursor
    assert {item.observation_key for item in replay.diagnostics} == {
        item.key for item in before.observations
    }
    assert _codes(replay) == {DiagnosticCode.IDENTITY_CONFLICT}
    held = _unit_batch(
        s, s.rows, {**s.snapshot, "padding": "x" * (2 * 1024 * 1024)}, before.cursor
    )
    assert not held.observations and held.cursor == before.cursor
    assert _codes(held) == {DiagnosticCode.COVERAGE_GAP}


def test_conflicting_native_turn_counts_hold_overlap(grok_policy):
    s = grok_policy
    native = _set_usage(s.rows[4], numTurns=1, turnCount=2)
    result = _unit_batch(s, [*s.rows[:4], native])
    assert not result.observations and not result.cursor
    assert _codes(result) == {DiagnosticCode.OVERLAP_UNVERIFIED}


def test_complete_native_only_counts_with_corroboration_gap(grok_policy):
    s = grok_policy
    result = _unit_batch(s, s.rows)
    assert len(result.observations) == 2
    assert _codes(result) == {DiagnosticCode.UNRECONCILED_USAGE}
    too_old = json.loads(json.dumps(s.snapshot))
    too_old["turns"][0]["endedAt"] = "2026-01-01T00:00:00+00:00"
    replay = _unit_batch(s, s.rows, too_old)
    assert replay.observations == result.observations
    assert DiagnosticCode.UNRECONCILED_USAGE in _codes(replay)
    assert DiagnosticCode.IDENTITY_CONFLICT not in _codes(replay)


def test_snapshot_only_does_not_charge(grok_policy):
    s = grok_policy
    result = _unit_batch(s, [], s.snapshot)
    assert not result.observations
    assert DiagnosticCode.UNRECONCILED_USAGE in _codes(result)


def test_headless_projection_is_only_corroboration(grok_policy):
    s = grok_policy
    verified = {entry["requestId"]: entry for entry in s.headless}
    baseline = _unit_batch(
        s, s.rows, s.snapshot, headless=lambda _session, prompt: verified[prompt]
    )
    assert len(baseline.observations) == 2 and not baseline.diagnostics
    verified[PROMPT_A]["usage"]["input_tokens"] += 1152
    forged = _unit_batch(
        s, s.rows, s.snapshot, headless=lambda _session, prompt: verified[prompt]
    )
    assert DiagnosticCode.IDENTITY_CONFLICT in _codes(
        forged
    ) or DiagnosticCode.MALFORMED_USAGE in _codes(forged)
    assert not any(
        item.key == baseline.observations[0].key for item in forged.observations
    )


@pytest.mark.parametrize(
    "changes",
    [
        {"system": "Linux"},
        {"architecture": "x86_64"},
        {"version": "1.0.78"},
        {"build": "unknown"},
        {"executable_digest": "a" * 64},
        {"format_version": 2},
    ],
)
def test_unsupported_source_never_emits_usage(grok_policy, changes):
    s = grok_policy
    result = _unit_batch(s, s.rows, s.snapshot, origin=replace(s.origin, **changes))
    assert not result.observations and not result.cursor
    assert _codes(result) == {DiagnosticCode.UNSUPPORTED_FORMAT}


def test_receipts_only_carry_verified_keyed_evidence(grok_policy):
    s = grok_policy
    baseline = _unit_batch(s, s.rows, s.snapshot)
    absent = _unit_batch(s, s.rows, s.snapshot, verifier=lambda *_: None)
    forged_ref = SourceRef("hmac-sha256:" + "0" * 64 + ":" + "0" * 64)
    forged = _unit_batch(s, s.rows, s.snapshot, verifier=lambda *_: forged_ref)
    assert not absent.boundaries
    assert absent.observations == baseline.observations
    assert forged == absent
    assert (
        baseline.boundaries[0].boundary.receipt_ref
        == s.pending_receipts[(SESSION, PROMPT_A, "synthetic-event-1")]
    )
    for evidence in baseline.cursor, *baseline.boundaries, *baseline.observations:
        encoded = _encode(evidence, type(evidence))
        assert not any(
            secret in encoded
            for secret in (
                SESSION,
                PROMPT_A,
                PROMPT_B,
                "private-approved-root",
                "synthetic-marker",
            )
        )


def test_cancellation_concurrent_turns_and_invalid_clock_fail_closed(grok_policy):
    s = grok_policy
    cancelled = json.loads(s.rows[4])
    cancelled["params"]["update"]["stop_reason"] = "cancelled"
    bad_clock = json.loads(s.rows[4])
    bad_clock["timestamp"] += 5
    for mutation in (
        [s.rows[0], json.dumps(cancelled).encode() + b"\n"],
        [s.rows[0], s.rows[6], s.rows[4]],
        [json.dumps(bad_clock).encode() + b"\n"],
    ):
        result = _unit_batch(s, mutation)
        assert not result.observations and not result.cursor


def test_rewind_and_copy_cannot_add_a_second_identity(grok_policy, monkeypatch):
    s = grok_policy
    directory = object()
    root_identity = ((1, 2),)
    file_identity = (*root_identity, (1, 3))
    monkeypatch.setattr(
        s.module, "_directory", lambda root: nullcontext((directory, root_identity, ()))
    )

    def locate(descriptor, root):
        assert (descriptor, root) == (directory, s.root.path)
        return iter((s.directory / "updates.jsonl",))

    monkeypatch.setattr(s.module, "_transcripts", locate)
    monkeypatch.setattr(
        s.module, "_probe", lambda path: SimpleNamespace(identity=file_identity)
    )

    def read(rows, snapshot=None, cursor=None, *, origin=None):
        reader = _reader(s, origin, None, None)
        with _policy_input_files(s, rows, snapshot, file_identity):
            (locator,) = reader.discover(s.root)
            return reader.read_delta(locator, cursor)

    first = read(s.rows[:5])
    assert len(first.observations) == 1
    wire = adapter.StreamCursor
    restored = _decode(_encode(first.cursor, wire), wire)
    resumed = read(s.rows, s.snapshot, restored)
    assert len(resumed.observations) == 1
    assert resumed.observations[0].key != first.observations[0].key
    rewind = read(s.rows[1:5], cursor=first.cursor)
    assert not rewind.observations and rewind.cursor == first.cursor
    assert DiagnosticCode.SOURCE_REPLACED in _codes(rewind)
    s.directory = s.root.path / "archive" / SESSION
    fresh = read(s.rows[:5])
    assert fresh.observations[0].key == first.observations[0].key
    unproven = read(s.rows[:5], origin=replace(s.origin, lineage_id=None))
    assert not unproven.observations and not unproven.cursor


def _row_change(raw, *, wrapper=None, params=None, update=None):
    row = json.loads(raw)
    row.update(wrapper or {})
    row["params"].update(params or {})
    row["params"]["update"].update(update or {})
    return json.dumps(row).encode() + b"\n"


@pytest.mark.parametrize(
    ("mutation", "expected"),
    [
        ("foreign-session", DiagnosticCode.BOUNDARY_UNVERIFIED),
        ("wrong-method", DiagnosticCode.MALFORMED_USAGE),
        ("unsupported-update", DiagnosticCode.UNSUPPORTED_FORMAT),
        ("unsupported-hook", DiagnosticCode.UNSUPPORTED_FORMAT),
        ("invalid-identifier", DiagnosticCode.MALFORMED_USAGE),
        ("different-prompt", DiagnosticCode.OVERLAP_UNVERIFIED),
        ("duplicate-input", DiagnosticCode.OVERLAP_UNVERIFIED),
        ("invalid-model", DiagnosticCode.MALFORMED_USAGE),
    ],
)
def test_native_reader_holds_unqualified_or_unbound_frames(
    grok_policy, mutation, expected
):
    s = grok_policy
    hook, user, _, _, completed = s.rows[:5]
    if mutation == "foreign-session":
        rows = [_row_change(hook, params={"sessionId": PROMPT_B})]
    elif mutation == "wrong-method":
        rows = [_row_change(user, wrapper={"method": "other"})]
    elif mutation == "unsupported-update":
        rows = [_row_change(hook, update={"sessionUpdate": "new_unqualified_frame"})]
    elif mutation == "unsupported-hook":
        rows = [_row_change(hook, update={"event_name": "post_turn"})]
    elif mutation == "invalid-identifier":
        rows = [_row_change(hook, update={"prompt_id": "invalid"})]
    elif mutation == "different-prompt":
        rows = [hook, _row_change(completed, update={"prompt_id": PROMPT_B})]
    elif mutation == "duplicate-input":
        rows = [user, user, completed]
    else:
        usage = json.loads(completed)["params"]["update"]["usage"]
        ((_, detail),) = usage["modelUsage"].items()
        rows = [hook, _set_usage(completed, modelUsage={"": detail}, primaryModelId="")]
    result = _unit_batch(s, rows)
    assert expected in _codes(result)
    assert result.observations == ()


@pytest.mark.parametrize("model", ["grok-4.7", "unknown-fixture-model"])
def test_native_model_and_missing_reasoning_preserve_qualified_fields(
    grok_policy, model
):
    s = grok_policy
    record = json.loads(s.rows[4])
    usage = record["params"]["update"]["usage"]
    ((_, model_usage),) = usage["modelUsage"].items()
    model_usage.pop("reasoningTokens")
    usage.update(modelUsage={model: model_usage}, primaryModelId=model)
    usage.pop("reasoningTokens")
    result = _unit_batch(s, [s.rows[0], json.dumps(record).encode() + b"\n"])
    (observed,) = result.observations
    assert observed.usage.model is (
        monitor_types.MonitorModel.GROK_4_7
        if model == "grok-4.7"
        else monitor_types.MonitorModel.UNKNOWN
    )
    assert observed.usage.tokens.reasoning_output_tokens is None


@pytest.mark.parametrize(
    ("change", "diagnostic"),
    [
        (None, None),
        ({"usage_is_incomplete": True, "usage": {}}, None),
        ({"cost_is_partial": "yes"}, DiagnosticCode.MALFORMED_USAGE),
        ({"requestId": PROMPT_B}, DiagnosticCode.IDENTITY_CONFLICT),
        ({"total_cost_usd_ticks": 1}, DiagnosticCode.IDENTITY_CONFLICT),
    ],
)
def test_headless_corroboration_is_optional_but_explicit_conflict_holds_turn(
    grok_policy, change, diagnostic
):
    s = grok_policy
    record = None if change is None else s.headless[0] | change
    result = _unit_batch(s, s.rows[:5], headless=Mock(return_value=record))
    if diagnostic is None:
        assert len(result.observations) == 1
    else:
        assert diagnostic in _codes(result)
        assert result.observations == ()


@pytest.mark.parametrize("value", [None, "2026-02-11T13:00:00", "2025-01-01T00:00:00Z"])
def test_snapshot_without_eligible_time_never_changes_native_accounting(
    grok_policy, value
):
    s = grok_policy
    changed = json.loads(json.dumps(s.snapshot))
    changed["turns"][0]["endedAt"] = value
    result = _unit_batch(s, s.rows, changed)
    assert len(result.observations) == 2
    assert DiagnosticCode.UNRECONCILED_USAGE in _codes(result)
    assert DiagnosticCode.IDENTITY_CONFLICT not in _codes(result)


@pytest.mark.parametrize(
    "condition", ["snapshot-overflow", "native-turn-overflow", "inherited-overflow"]
)
def test_native_replay_holds_when_inventory_exceeds_qualified_bound(
    grok_policy, monkeypatch, condition
):
    s = grok_policy
    max_turns = 1 if condition == "native-turn-overflow" else 0
    if condition == "snapshot-overflow":
        max_turns = 1
    monkeypatch.setattr(s.module, "_MAX_TURNS", max_turns)
    raw = s.rows[:5] if condition == "snapshot-overflow" else s.rows
    origin = (
        replace(s.origin, inherited_prompt_ids=(PROMPT_B,))
        if condition == "inherited-overflow"
        else s.origin
    )
    snapshot = s.snapshot if condition == "snapshot-overflow" else None
    result = _unit_batch(s, raw, snapshot, origin=origin)
    assert DiagnosticCode.COVERAGE_GAP in _codes(result)
    assert result.observations == ()


def test_retained_reader_rejects_truncated_snapshot_before_verification(
    grok_policy, monkeypatch
):
    s = grok_policy
    path = s.directory / "updates.jsonl"
    stream = BytesIO(b"short")
    open_snapshot = Mock(
        return_value=nullcontext(
            (stream, SimpleNamespace(stat=SimpleNamespace(st_size=10)))
        )
    )
    verify = Mock()
    monkeypatch.setattr(s.module, "_open_snapshot", open_snapshot)
    monkeypatch.setattr(s.module, "_verify_snapshot", verify)
    with pytest.raises(s.module._Held) as error:
        s.module._read_file(path, ((1, 1),), 15)
    assert error.value.code is DiagnosticCode.SOURCE_REPLACED
    open_snapshot.assert_called_once_with(path, identity_prefix=((1, 1),))
    verify.assert_not_called()


def test_discovery_only_accepts_grok_rollouts_with_current_root_ancestry(
    grok_policy, monkeypatch
):
    s = grok_policy
    good = s.directory / "updates.jsonl"
    wrong_name = s.directory / "unrelated.jsonl"
    vanished, outside = (
        s.directory / label / good.name for label in ("vanished", "moved")
    )
    identity = ((1, 2),)
    directory = object()
    open_directory = Mock(return_value=nullcontext((directory, identity, ())))
    paths = Mock(return_value=iter((wrong_name, vanished, outside, good)))
    probe = Mock(
        side_effect=[
            FileNotFoundError(),
            SimpleNamespace(identity=((1, 5),)),
            SimpleNamespace(identity=(*identity, (1, 3))),
        ]
    )
    verify = Mock(return_value=s.origin)
    monkeypatch.setattr(s.module, "_directory", open_directory)
    monkeypatch.setattr(s.module, "_transcripts", paths)
    monkeypatch.setattr(s.module, "_probe", probe)
    reader = s.module.GrokAdapter(verify)
    (locator,) = reader.discover(s.root)
    assert locator._source.path == good
    assert [call.args for call in probe.call_args_list] == [
        (vanished,),
        (outside,),
        (good,),
    ]
    verify.assert_called_once_with(good)
    open_directory.side_effect = OSError("fixture")
    assert list(reader.discover(s.root)) == []


def test_inventory_rejects_untyped_origin_and_rotates_parser_when_verifier_changes(
    grok_policy,
):
    s = grok_policy
    path = s.directory / "updates.jsonl"
    witness = s.key.pseudonymize("inventory", "fixture")
    reader = s.module.GrokAdapter(
        lambda _: s.origin, inventory_witness=lambda _: witness
    )
    former = reader._inventory_parser
    reader.verify_origin = Mock(return_value=object())

    def origins(root, evidence, identity, load, *, layout_name, witness):
        assert (root, layout_name) == (s.root.path, "updates.jsonl")
        assert identity[1] is not former and witness()
        return iter([(path, None, load(path, None))])

    inventory = SimpleNamespace(_origins=origins)
    with pytest.raises(s.module._InventoryUnavailable, match="origin is unavailable"):
        list(reader._inventory_discover(s.root, inventory, profile=object()))
    reader.verify_origin.assert_called_once_with(path)


@pytest.mark.parametrize(
    "condition", ["wrong-adapter", "unsupported", "replaced", "invalid-prefix"]
)
def test_capture_material_rechecks_native_origin_and_prefix_bounds(
    grok_policy, condition
):
    s = grok_policy
    reader = _reader(s, None, None, None)
    with _policy_locator(s, s.rows[:5], None) as locator:
        if condition == "wrong-adapter":
            locator = adapter.SourceLocator(object())
        elif condition == "unsupported":
            reader.verify_origin = Mock(return_value=None)
        elif condition == "replaced":
            reader.verify_origin = Mock(side_effect=[s.origin, None])
        if condition == "invalid-prefix":
            material = reader._capture_material(locator, reader.verify_receipt)
            assert isinstance(material.prefix(0), SourceRef)
            with pytest.raises(ValueError, match="outside the verified native file"):
                material.prefix(material.complete + 1)
        else:
            with pytest.raises(s.module._Held) as error:
                reader._capture_material(locator, reader.verify_receipt)
            expected = (
                DiagnosticCode.SOURCE_REPLACED
                if condition == "replaced"
                else DiagnosticCode.UNSUPPORTED_FORMAT
            )
            assert error.value.code is expected


@pytest.mark.parametrize(
    "condition", ["foreign-cursor", "out-of-range-limit", "naive-cutoff", "read-error"]
)
def test_incremental_native_reader_refuses_wrong_custody_and_bounds(
    grok_policy, condition
):
    s = grok_policy
    reader = _reader(s, None, None, None)
    with _policy_locator(s, s.rows[:5], None) as locator:
        cursor, kwargs = None, {}
        ref = s.key.pseudonymize("pre-grok", "fixture")
        expected = DiagnosticCode.SOURCE_REPLACED
        if condition == "foreign-cursor":
            legacy = SourceCheckpoint(
                SourceCursor(ref, ref, ref, 0, ref), ProviderCheckpoint(Provider.CODEX)
            )
            cursor = adapter.StreamCursor(legacy)
        elif condition == "out-of-range-limit":
            kwargs["_capture_limit"] = -1
        elif condition == "naive-cutoff":
            old = locator._source
            locator = adapter.SourceLocator(
                replace(old, root=replace(s.root, cutoff=datetime(2026, 1, 1)))
            )
            expected = DiagnosticCode.MALFORMED_USAGE
        elif condition == "read-error":
            s.monkeypatch.setattr(
                s.module, "_read_file", Mock(side_effect=OSError("fixture"))
            )
        result = reader.read_delta(locator, cursor, **kwargs)
    assert expected in _codes(result)
    assert result.observations == () and result.cursor == cursor

"""Qualify the pinned planning producer against the unchanged v1 receiver."""

import json
from hashlib import sha256
from importlib.resources import files
from io import BytesIO
from pathlib import Path
from uuid import UUID

import pytest
from fixtures.receiver import ImportInterrupted, Receiver, ReceiverConflict
from pinned_cli_fixture import pinned_cli as pinned_cli
from pinned_evidence_fixture import pinned_evidence as pinned_evidence
from test_effort_claude import ref as claude_ref
from test_effort_pinned_inputs import add_receipt, append, at, pin, write
from test_effort_session_publication import PROJECT, STORY, receipt

from aitm_usage.effort.adapters.claude import ClaudeAdapter
from aitm_usage.effort.capture import CaptureEvent
from aitm_usage.effort.cli import main
from aitm_usage.effort.pinned_amounts import load_comparison_rates
from aitm_usage.effort.pinned_coverage import canonical as canonical_record
from aitm_usage.effort.pinned_inputs import read_inputs
from aitm_usage.effort.pinned_report import (
    build_pinned_report,
    freeze_report,
    report_path,
    validate_envelope,
)
from aitm_usage.effort.receipts import Enrollment, Outcome, Role, UsageScope
from aitm_usage.effort.store import EffortError
from aitm_usage.types import Availability, TokenCounts

CARD = files("aitm_usage").joinpath("rates/effort/2026-11-25-sol-standard.json")
CLAUDE_CARD = files("aitm_usage").joinpath(
    "rates/effort/2026-12-07-codex-claude-standard-global.json"
)
STORY_ID = 457
SOURCE = "hmac-sha256:" + "a" * 64
ATTEMPT = "5" * 64
OPUS_ID = "b" * 64
OPUS_ATTEMPT = "6" * 64
UNPRICED_ID = "c" * 64
UNPRICED_ATTEMPT = "7" * 64
GROK_ID = "d" * 64
GROK_ATTEMPT = "8" * 64
SECRET = b"fixed-sensitive-core-fixture-key"
ACTOR = "ACTOR-PRIVATE-CANARY"
WINDOW = {
    "window_start_utc": "2026-11-25T00:00:00Z",
    "window_end_utc": "2026-11-25T01:00:00Z",
    "cutoff_utc": "2026-11-25T02:00:00Z",
}


def registration(repo, kind, relative, payload, stamp, **data):
    write(repo, f"{STORY}/{relative}", payload)
    fact = {
        "v": 0,
        "ts": stamp.isoformat(),
        "story": STORY_ID,
        "type": "core.evidence.recorded",
        "actor": {"kind": "agent"},
        "provenance": {"route": "manual-bootstrap", "runtime_transition": False},
        "data": {
            "kind": kind,
            "path": relative,
            "sha256": sha256(payload).hexdigest(),
            **data,
        },
    }
    append(repo, f"{STORY}/events.jsonl", canonical_record(fact) + b"\n")


def exact_receipt(repo, *, revision=1, previous=None, **overrides):
    tokens = TokenCounts(
        input_tokens=100,
        cached_input_tokens=10,
        output_tokens=20,
        reasoning_output_tokens=1,
        total_tokens=120,
    )
    fields = {
        "model": "gpt-6.2-sol",
        "rate_inputs": (tokens,),
        "tokens": tokens,
        "coverage": Availability.COMPLETE,
        "outcome": Outcome.COMPLETED,
        **overrides,
    }
    return add_receipt(repo, rev=revision, prev=previous, **fields)


def roster(
    repo,
    *,
    window=WINDOW,
    phase="implement",
    state="observed",
    admission="closed",
    supersedes=None,
    additional=(),
    ambiguous=False,
    additional_timing=(),
):
    scope = {"project": str(PROJECT), "story": STORY_ID}
    record = {
        "schema": "aitm.story-effort-coverage/v1",
        **scope,
        "window": window,
        "admission": admission,
        "attempts": [{"attempt": ATTEMPT, "state": state}, *additional],
        "unattributed": 0 if admission == "closed" else None,
        "verified_no_work": False,
        "supersedes": supersedes,
        "attestation_sha256": "2" * 64 if admission == "closed" else None,
    }
    if phase is not None:
        path = f"attachments/timing/fixture-{STORY_ID}.json"
        scoped_attempts = (ATTEMPT, *additional_timing)
        observations = {
            attempt: "fixture.turn" if attempt == ATTEMPT else f"fixture.{attempt[:8]}"
            for attempt in scoped_attempts
        }
        timing = canonical_record(
            {
                "schema": "aitm.story-timing-receipt/v1",
                "project": "aitm",
                "subject": STORY_ID,
                "batch": "fixture",
                "recorded_at_utc": at(1, 5).isoformat(),
                "source": {"ref": "manual:fixture"},
                "observations": [
                    {
                        "observation_id": observations[attempt],
                        "kind": "agent-turn",
                        "coverage": "complete",
                        "basis": "verified-turn-boundaries",
                        "actor": ACTOR,
                        "phase": phase,
                        "start_utc": at(0, 5).isoformat(),
                        "end_utc": at(1).isoformat(),
                    }
                    for attempt in scoped_attempts
                ],
            }
        )
        registration(
            repo,
            "story-timing-receipt",
            path,
            timing,
            at(1, 5),
            scope={"project": "aitm", "story": STORY_ID},
        )
        record["timing"] = [
            {
                "attempt": attempt,
                "path": path,
                "sha256": sha256(timing).hexdigest(),
                "project": "aitm",
                "observation": observations[attempt],
                "clock": "f" * 64 if attempt == ATTEMPT else attempt,
                "waits": [],
            }
            for attempt in scoped_attempts
        ]
    if ambiguous:
        record["timing"].append(record["timing"][0] | {"clock": "c" * 64})
    payload = canonical_record(record)
    digest = sha256(payload).hexdigest()
    registration(
        repo,
        "story-effort-coverage",
        f"attachments/effort/coverage/{digest}.json",
        payload,
        at(2, 10),
        scope=scope,
        window=window,
    )
    return digest


def artifact(repo, *, window=WINDOW, rate_card=CARD, forged=False, source_pin=None):
    source_pin = source_pin or pin(repo)
    rates = load_comparison_rates(rate_card, sha256(rate_card.read_bytes()).hexdigest())
    inputs = read_inputs(repo, PROJECT, STORY_ID, source_pin, window)
    raw = build_pinned_report(inputs, rates)
    value = validate_envelope(raw)
    if forged:
        raw = freeze_report(
            value["manifest"], value["report"] | {"api_estimate_usd": "99"}
        )
        value = validate_envelope(raw)
    report_id = value["report_id"]
    write(repo, report_path(STORY_ID, report_id), raw)
    return pin(repo), report_id, raw


def export(repo, pair, rate_card=CARD, key=SECRET):
    from aitm_usage.effort.core_export import build_core_export

    return build_core_export(repo, pair[0], PROJECT, STORY_ID, pair[1], rate_card, key)


def materialize(path, outputs):
    path.mkdir()
    for name in ("manifest.json", "usage.jsonl"):
        (path / name).write_bytes(outputs[name])
    return path


@pytest.fixture
def export_evidence(pinned_evidence):
    repo = pinned_evidence(STORY, STORY_ID)
    for story in (457, 458):
        repo.write(
            f".aitm/stories/004/{story}/story.md",
            f'---\nid: {story}\ntitle: "test"\n---\n'.encode(),
        )
    repo.pin()
    return repo


def test_core_export_derives_pinned_rows_and_provenance(export_evidence, tmp_path):
    repo = export_evidence
    receipt_digest = exact_receipt(repo)
    roster(repo)
    pair = artifact(repo)
    out = export(repo, pair)
    assert out == export(repo, pair)
    assert {b"\r\n" in raw for raw in out.values()} == {False}
    assert all(
        marker not in raw
        for raw in out.values()
        for marker in (ACTOR.encode(), SECRET, b"fixture.turn", str(repo).encode())
    )
    manifest = json.loads(out["manifest.json"])
    row = json.loads(out["usage.jsonl"])
    proof = json.loads(out["provenance.json"])
    assert manifest["schema"] == "aitm.usage.export/v1"
    assert manifest["cutoff"] == 1_795_572_000_000_000
    assert row["source"] == SOURCE and row["scope"]["phase"] == "development"
    assert row["model"] == row["client_version"] == "unknown"
    assert row["price"]["usd"] == "0.000381"
    assert proof["rows"][0]["receipt_sha256"] == receipt_digest
    assert proof["rows"][0]["model"] == "gpt-6.2-sol"
    assert proof["report_sha256"] == sha256(pair[2]).hexdigest()
    assert proof["cost_eligible"] is True
    assert proof["wire_sha256"]["usage.jsonl"] == sha256(out["usage.jsonl"]).hexdigest()
    snapshot = materialize(tmp_path / "snapshot", out)
    with Receiver(tmp_path / "receiver.db", PROJECT) as receiver:
        assert receiver.import_snapshot(snapshot) == "imported"
        assert receiver.accepted == {SOURCE: proof["rows"][0]["row_sha256"]}
        assert receiver.import_snapshot(snapshot) == "duplicate"


@pytest.mark.parametrize(
    "mode",
    [
        "unscoped",
        "unknown-phase",
        "ambiguous-scope",
        "partial",
        "inclusive",
        "grok",
        "disputed",
        "duplicate",
    ],
)
def test_core_export_preserves_held_evidence(pinned_evidence, request, mode):
    repo = pinned_evidence(STORY, STORY_ID)
    overrides = {}
    if mode == "partial":
        overrides = {"coverage": Availability.PARTIAL, "outcome": Outcome.INTERRUPTED}
    elif mode == "inclusive":
        overrides = {"usage_scope": UsageScope.INCLUSIVE}
    elif mode == "grok":
        overrides = {
            "provider": "grok",
            "version": "1.0.92",
            "surface": "usage",
            "model": "grok-4.7-build-fast",
            "rate_inputs": None,
        }
    exact_receipt(repo, **overrides)
    if mode == "duplicate":
        add_receipt(repo, "b" * 64)
    roster(
        repo,
        phase=None
        if mode in ("unscoped", "disputed")
        else "unknown-phase"
        if mode == "unknown-phase"
        else "implement",
        state="disputed" if mode == "disputed" else "observed",
        admission="open" if mode == "unscoped" else "closed",
        ambiguous=mode == "ambiguous-scope",
    )
    if mode == "duplicate":
        with pytest.raises(EffortError, match="Multiple pinned receipt identities"):
            artifact(repo)
        return
    tmp_path = request.getfixturevalue("tmp_path")
    out = export(repo, artifact(repo))
    proof = json.loads(out["provenance.json"])
    with Receiver(tmp_path / "receiver.db", PROJECT) as receiver:
        assert (
            receiver.import_snapshot(materialize(tmp_path / "snapshot", out))
            == "imported"
        )
        assert not receiver.accepted
        if mode in ("disputed", "grok"):
            assert not receiver.pending and not out["usage.jsonl"]
            assert proof["rows"][0]["status"] == "held"
        else:
            assert receiver.pending == {SOURCE}
            assert proof["rows"][0]["status"] == "pending"


def test_core_export_refuses_foreign_forged_and_wrong_rate(pinned_evidence, tmp_path):
    repo = pinned_evidence(STORY, STORY_ID)
    exact_receipt(repo)
    roster(repo)
    pair = artifact(repo)
    with pytest.raises(EffortError, match="report"):
        export(repo, (pair[0], "b" * 64, pair[2]))
    from aitm_usage.effort.core_export import build_core_export

    with pytest.raises(EffortError, match="report unavailable"):
        build_core_export(repo, pair[0], UUID(int=99), STORY_ID, pair[1], CARD, SECRET)
    with pytest.raises(EffortError, match="report unavailable"):
        build_core_export(repo, pair[0], PROJECT, STORY_ID + 1, pair[1], CARD, SECRET)
    with pytest.raises(EffortError, match="reproduce"):
        export(
            repo,
            artifact(
                repo,
                forged=True,
                source_pin=json.loads(pair[2])["manifest"]["planning_commit"],
            ),
        )
    other_rate = tmp_path / "other.json"
    other_rate.write_bytes(CARD.read_bytes().replace(b'"2"', b'"3"'))
    with pytest.raises(EffortError, match="rate card"):
        export(repo, pair, other_rate)
    with pytest.raises(EffortError, match="32 bytes"):
        export(repo, pair, key=SECRET + b"\n")


def test_fixture_reprices_and_refuses_scope_key_change_at_same_cutoff(
    export_evidence, tmp_path
):
    repo = export_evidence
    exact_receipt(repo)
    roster(repo)
    pair = artifact(repo)
    original = export(repo, pair)
    pinned = json.loads(pair[2])["manifest"]["planning_commit"]
    revised_rate = tmp_path / "rate.json"
    revised_rate.write_bytes(
        CARD.read_bytes().replace(
            b'"uncached_input_per_million":"2"', b'"uncached_input_per_million":"3"'
        )
    )
    repriced_pair = artifact(repo, source_pin=pinned, rate_card=revised_rate)
    repriced = export(repo, repriced_pair, revised_rate)
    assert json.loads(repriced["usage.jsonl"])["price"]["usd"] == "0.000471"
    different_key = export(repo, pair, key=b"c" * 32)
    assert json.loads(different_key["usage.jsonl"])["source"] == SOURCE
    assert (
        json.loads(different_key["usage.jsonl"])["scope"]
        != json.loads(original["usage.jsonl"])["scope"]
    )
    first = materialize(tmp_path / "first", original)
    second = materialize(tmp_path / "repriced", repriced)
    wrong = materialize(tmp_path / "wrong", different_key)
    with Receiver(tmp_path / "receiver.db", PROJECT) as receiver:
        assert receiver.import_snapshot(first) == "imported"
        accepted = receiver.accepted
        with pytest.raises(ReceiverConflict, match="projection"):
            receiver.import_snapshot(wrong)
        assert receiver.accepted == accepted and not receiver.reconciliation
        assert receiver.import_snapshot(second) == "imported"
        assert receiver.accepted == accepted and receiver.reconciliation == {SOURCE: 1}
        assert (
            receiver.import_snapshot(first)
            == receiver.import_snapshot(second)
            == "duplicate"
        )


def test_fixture_reconciles_correction_and_retains_acceptance_after_dispute(
    export_evidence, tmp_path
):
    repo = export_evidence
    digest = exact_receipt(repo)
    roster(repo)
    original = export(repo, artifact(repo))
    revision_window = WINDOW | {"cutoff_utc": "2026-11-25T02:05:00Z"}
    exact_receipt(repo, revision=2, previous=digest, observed_at=at(2, 5))
    late_attempt = "6" * 64
    add_receipt(repo, "b" * 64, attempt=late_attempt, observed_at=at(2, 5))
    roster(
        repo,
        window=revision_window,
        additional=({"attempt": late_attempt, "state": "observed"},),
    )
    revised = export(repo, artifact(repo, window=revision_window))
    rows = [json.loads(raw) for raw in revised["usage.jsonl"].splitlines()]
    assert rows[0]["source"] == SOURCE and rows[0]["observation_revision"] == 2
    assert any(
        row["source"] == "hmac-sha256:" + "b" * 64 and row["status"] == "pending"
        for row in json.loads(revised["provenance.json"])["rows"]
    )

    dispute_window = WINDOW | {"cutoff_utc": "2026-11-25T02:10:00Z"}
    roster(
        repo,
        window=dispute_window,
        state="disputed",
        phase=None,
        additional=({"attempt": late_attempt, "state": "observed"},),
    )
    disputed = export(repo, artifact(repo, window=dispute_window))
    assert any(
        row.get("reason") == "disputed"
        for row in json.loads(disputed["provenance.json"])["rows"]
    )
    initial = materialize(tmp_path / "first", original)
    with Receiver(tmp_path / "receiver.db", PROJECT) as receiver:
        assert receiver.import_snapshot(initial) == "imported"
        accepted = receiver.accepted
        assert (
            receiver.import_snapshot(materialize(tmp_path / "revised", revised))
            == "imported"
        )
        assert receiver.accepted == accepted and receiver.reconciliation == {SOURCE: 1}
        assert receiver.pending == {"hmac-sha256:" + "b" * 64}
        assert receiver.import_snapshot(initial) == "stale"
        assert (
            receiver.import_snapshot(materialize(tmp_path / "disputed", disputed))
            == "imported"
        )
        assert receiver.accepted == accepted and receiver.reconciliation == {SOURCE: 1}


def _fixture_readback(reader, source, expected_digest, *, controlled_rollback=False):
    if reader is None:
        return "held"
    accepted = reader.accepted
    if accepted.get(source) == expected_digest:
        return "accepted"
    if controlled_rollback and source not in accepted and source not in reader.pending:
        return "retry-eligible"
    return "held"


def test_fixture_proves_ambiguous_acceptance_or_absence_before_identical_retry(
    export_evidence, tmp_path
):
    repo = export_evidence
    exact_receipt(repo)
    roster(repo)
    pair = artifact(repo)
    original = export(repo, pair)
    row = original["usage.jsonl"].rstrip(b"\n")
    original_digest = sha256(row).hexdigest()
    snapshot = materialize(tmp_path / "snapshot", original)
    landed = tmp_path / "committed-before-lost-ack.db"
    with Receiver(landed, PROJECT) as receiver:
        receiver.import_snapshot(snapshot)
        # Simulate losing the response after the receiver committed.
    with Receiver(landed, PROJECT) as reopened:
        assert _fixture_readback(reopened, SOURCE, original_digest) == "accepted"
        assert _fixture_readback(None, SOURCE, original_digest) == "held"
        assert _fixture_readback(reopened, SOURCE, "9" * 64) == "held"
        assert reopened.ingest_usage(SOURCE, row) == "duplicate"
        altered = json.loads(row)
        altered["tokens"]["input_tokens"] += 1
        with pytest.raises(ReceiverConflict, match="source provenance"):
            reopened.ingest_usage(SOURCE, canonical_record(altered))
        assert reopened.accepted == {SOURCE: original_digest}

    rolled_back = tmp_path / "controlled-rollback.db"
    with Receiver(rolled_back, PROJECT) as receiver:
        with pytest.raises(ImportInterrupted):
            receiver.import_snapshot(snapshot, interrupt_after=1)
    with Receiver(rolled_back, PROJECT) as reopened:
        assert _fixture_readback(reopened, SOURCE, original_digest) == "held"
        assert (
            _fixture_readback(
                reopened, SOURCE, original_digest, controlled_rollback=True
            )
            == "retry-eligible"
        )
        assert reopened.watermark is None
        assert (retry := export(repo, pair)) == original
        assert (
            reopened.import_snapshot(materialize(tmp_path / "retry", retry))
            == "imported"
        )
        assert reopened.accepted == {SOURCE: original_digest}


def core_cli(repo, pair, key, rate_card=CARD):
    return [
        "--project",
        str(PROJECT),
        "story-core-export",
        str(STORY_ID),
        pair[1],
        "--repository",
        str(repo),
        "--artifact-commit",
        pair[0],
        "--rate-card",
        str(rate_card),
        "--scope-key",
        str(key),
    ]


def test_core_export_cli_emits_exact_files_and_sanitizes_key_errors(
    export_evidence, tmp_path, capsys, pinned_cli
):
    repo = export_evidence
    exact_receipt(repo)
    roster(repo)
    pair = artifact(repo)
    key = tmp_path / "KEY-PATH-PRIVATE-CANARY"
    args = core_cli(repo, pair, key)
    assert main(args) == 2
    capture = capsys.readouterr()
    assert (
        "scope key" in capture.err and key.name not in capture.err and not capture.out
    )
    key.write_bytes(SECRET + b"\n")
    assert main(args) == 2
    assert "32 bytes" in capsys.readouterr().err
    key.write_bytes(SECRET)
    assert main(core_cli(repo, (pair[0], "b" * 64), key)) == 2
    assert "report unavailable" in capsys.readouterr().err
    raw = pinned_cli(repo, *args)
    bundle = json.loads(raw)
    assert raw == pinned_cli(repo, *args) and raw.endswith(b"\n")
    assert bundle["schema"] == "aitm.story-core-export-bundle/v1"
    assert {
        name: rendered.encode() for name, rendered in bundle["files"].items()
    } == export(repo, pair)


def test_oversized_cli_bundle_writes_no_stdout(
    pinned_evidence, tmp_path, capsys, monkeypatch
):
    from aitm_usage.effort import core_export

    repo = pinned_evidence(STORY, STORY_ID)
    exact_receipt(repo)
    roster(repo)
    pair = artifact(repo)
    key = tmp_path / "key"
    key.write_bytes(SECRET)
    monkeypatch.setattr(core_export, "MAX_BUNDLE_BYTES", 1024)
    assert main(core_cli(repo, pair, key)) == 2
    output = capsys.readouterr()
    assert not output.out and "Core export bundle exceeds its byte limit" in output.err


def test_fixture_keeps_unpriced_complete_usage_and_partial_usage_separate(
    pinned_evidence, tmp_path
):
    repo = pinned_evidence(STORY, STORY_ID)
    exact_receipt(repo, model="gpt-6.2-astra")
    attempt = "6" * 64
    add_receipt(
        repo,
        "b" * 64,
        attempt=attempt,
        coverage=Availability.PARTIAL,
        outcome=Outcome.INTERRUPTED,
        tokens=TokenCounts(input_tokens=7),
    )
    roster(repo, additional=({"attempt": attempt, "state": "observed"},))
    packet = export(repo, artifact(repo))
    first, second = [json.loads(value) for value in packet["usage.jsonl"].splitlines()]
    assert (
        first["availability"] == "complete"
        and first["scope_availability"] == "complete"
    )
    assert first["price"]["availability"] == "unknown" and first["price"]["usd"] is None
    assert second["availability"] == "partial" and second["tokens"]["input_tokens"] == 7
    proof = json.loads(packet["provenance.json"])
    assert proof["api_estimate_usd"] is None and proof["cost_eligible"] is False
    assert proof["rows"][0]["price_gap"] == "unsupported-rate-model"
    pending = "hmac-sha256:" + "b" * 64
    with Receiver(tmp_path / "receiver.db", PROJECT) as receiver:
        assert (
            receiver.import_snapshot(materialize(tmp_path / "snapshot", packet))
            == "imported"
        )
        assert receiver.accepted == {SOURCE: proof["rows"][0]["row_sha256"]}
        assert receiver.pending == {pending}
        assert (
            _fixture_readback(
                receiver,
                pending,
                proof["rows"][1]["row_sha256"],
                controlled_rollback=True,
            )
            == "held"
        )


def add_opus_receipt(repo):
    # Preserve the measured request and terminal duplicate from the controlled
    # review. The stream witnesses and result are reconstructed from that
    # transcript and its published counters with synthetic identifiers.
    fixture = Path(__file__).with_name("fixtures") / "effort"
    sample = json.loads((fixture / "opus-5-5-standard-global-469.json").read_bytes())
    assert sample["captured_source_sha256"] == (
        "56e0725c185e007bab3af698a4fed96987ecadfbf556f4074be9a65ef54db6eb"
    )
    transcript = b"".join(canonical_record(row) + b"\n" for row in sample["transcript"])
    stream = b"".join(
        canonical_record(row) + b"\n" for row in sample["reconstructed_stream"]
    )
    enrollment = Enrollment(PROJECT, UUID(int=469), UUID(int=1), Role.REVIEWER)
    claude = ClaudeAdapter(
        enrollment,
        claude_ref("account", "fixture"),
        claude_ref,
        sample["transcript"][0]["sessionId"],
        open_transcript=lambda _: BytesIO(transcript),
        scope=UsageScope.BOUNDED,
    )
    observed = claude.observe(
        CaptureEvent(
            enrollment,
            stream,
            b"",
            frozenset(),
            first_party_claude_session=claude.session
            if sample["first_party_controlled_print"]
            else None,
        )
    )
    native = observed.receipt
    assert native is not None
    assert native.source_sha256 == sample["sanitized_source_sha256"]
    assert native.tokens == TokenCounts(651, 649, 0, 2581, 472, 291, 3704)
    assert observed.request_usage == (native.tokens,)
    assert observed.rate_route == "claude-api-standard-global"
    entry = receipt(OPUS_ID)
    add_receipt(
        repo,
        OPUS_ID,
        attempt=OPUS_ATTEMPT,
        role=Role.REVIEWER,
        provider=native.turn.provider,
        version=native.turn.version,
        surface=native.turn.surface,
        model=observed.model,
        started_at=native.started_at,
        ended_at=native.ended_at,
        evidence_sha256=native.source_sha256,
        coverage=native.coverage,
        outcome=native.outcome,
        tokens=native.tokens,
        rate_inputs=observed.request_usage,
    )
    value = json.loads(repo.work[entry.path])
    value["schema"] = "aitm.session-turn/v2"
    value["rate_route"] = observed.rate_route
    raw = canonical_record(value)
    write(repo, entry.path, raw)
    return sha256(raw).hexdigest()


def test_opus_repricing_reconciles_at_same_cutoff_without_duplicate_usage(
    pinned_evidence, pinned_cli, tmp_path
):
    receiver_file = Path(__file__).with_name("fixtures") / "receiver.py"
    assert sha256(receiver_file.read_bytes()).hexdigest() == (
        "eb1da4e1441bdad0d436b9282d5b67e1e6b3dad8e3215e77443de5e211b91c74"
    )
    repo = pinned_evidence(STORY, STORY_ID)
    sol_digest = exact_receipt(repo)
    opus_digest = add_opus_receipt(repo)
    unpriced_digest = add_receipt(
        repo,
        UNPRICED_ID,
        attempt=UNPRICED_ATTEMPT,
        coverage=Availability.PARTIAL,
        outcome=Outcome.INTERRUPTED,
        tokens=TokenCounts(input_tokens=7),
    )
    roster(
        repo,
        additional=(
            {"attempt": OPUS_ATTEMPT, "state": "observed"},
            {"attempt": UNPRICED_ATTEMPT, "state": "observed"},
        ),
        additional_timing=(OPUS_ATTEMPT,),
    )
    pinned = pin(repo)
    key = tmp_path / "scope-key"
    key.write_bytes(SECRET)
    packets = []
    for card in (CARD, CLAUDE_CARD):
        pair = artifact(repo, source_pin=pinned, rate_card=card)
        packet = export(repo, pair, card)
        args = core_cli(repo, pair, key, card)
        wire = pinned_cli(repo, *args)
        assert wire == pinned_cli(repo, *args)
        assert {
            name: raw.encode() for name, raw in json.loads(wire)["files"].items()
        } == packet
        packets.append(packet)

    first, second = packets
    first_rows, second_rows = (
        [json.loads(raw) for raw in packet["usage.jsonl"].splitlines()]
        for packet in packets
    )
    assert [
        {key: value for key, value in row.items() if key != "price"}
        for row in first_rows
    ] == [
        {key: value for key, value in row.items() if key != "price"}
        for row in second_rows
    ]
    assert [row["price"]["usd"] for row in first_rows] == ["0.000381", None, None]
    assert [row["price"]["usd"] for row in second_rows] == [
        "0.000381",
        "0.0302258",
        None,
    ]
    old_manifest, new_manifest = (
        json.loads(packet["manifest.json"]) for packet in packets
    )
    assert new_manifest["cutoff"] == old_manifest["cutoff"]
    digest = sha256(CLAUDE_CARD.read_bytes()).hexdigest()
    basis = f"standard-api-USD:2026-12-07:sha256:{digest}"
    assert new_manifest["rate_basis"] == basis
    assert all(row["price"]["rate_basis"] == basis for row in second_rows)
    proof = json.loads(second["provenance.json"])
    assert proof["rate_sha256"] == digest
    assert proof["cost_eligible"] is False
    assert [
        (row["status"], row["revision"], row["receipt_sha256"]) for row in proof["rows"]
    ] == [
        ("compatible", 1, sol_digest),
        ("compatible", 1, opus_digest),
        ("pending", 1, unpriced_digest),
    ]

    original, repriced = (
        materialize(tmp_path / name, packet)
        for name, packet in zip(("original", "repriced"), packets, strict=True)
    )
    opus_source = "hmac-sha256:" + OPUS_ID
    pending = "hmac-sha256:" + UNPRICED_ID
    add_receipt(
        repo,
        UNPRICED_ID,
        attempt=UNPRICED_ATTEMPT,
        coverage=Availability.PARTIAL,
        outcome=Outcome.INTERRUPTED,
        tokens=TokenCounts(input_tokens=8),
    )
    changed_pair = artifact(repo, rate_card=CLAUDE_CARD)
    changed = materialize(tmp_path / "changed", export(repo, changed_pair, CLAUDE_CARD))
    with Receiver(tmp_path / "receiver.db", PROJECT) as receiver:
        assert receiver.import_snapshot(original) == "imported"
        accepted = receiver.accepted
        assert set(accepted) == {SOURCE, opus_source}
        assert receiver.pending == {pending}
        assert receiver.import_snapshot(repriced) == "imported"
        assert receiver.accepted == accepted
        assert receiver.pending == {pending}
        assert receiver.reconciliation == {SOURCE: 1, opus_source: 1}
        with pytest.raises(ReceiverConflict, match="Different usage projection"):
            receiver.import_snapshot(changed)
        assert receiver.accepted == accepted
        assert receiver.pending == {pending}
        assert receiver.reconciliation == {SOURCE: 1, opus_source: 1}
        assert (
            receiver.import_snapshot(original)
            == receiver.import_snapshot(repriced)
            == "duplicate"
        )

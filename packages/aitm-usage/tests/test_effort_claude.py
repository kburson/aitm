import json
from dataclasses import replace
from hashlib import sha256
from io import BytesIO
from uuid import UUID

import pytest

from aitm_usage.effort import Enrollment, Outcome, Role
from aitm_usage.effort.adapters.claude import ClaudeAdapter
from aitm_usage.effort.capture import CaptureEvent, CaptureGap, recover
from aitm_usage.types import Availability, SourceRef, TokenCounts

SESSION = str(UUID(int=20))
PROMPT = str(UUID(int=21))
ROOT = str(UUID(int=22))
ASSISTANT = str(UUID(int=23))
INTERRUPTION = str(UUID(int=24))
ENROLLMENT = Enrollment(UUID(int=1), UUID(int=2), UUID(int=3), Role.WORKER)
VERSION = "2.1.331"
MODEL = "claude-sonnet-5-5"


def ref(namespace, value):
    digest = sha256(f"{namespace}:{value}".encode()).hexdigest()
    return SourceRef(f"hmac-sha256:{digest}:{'0' * 64}")


def lines(*rows):
    return b"".join(json.dumps(row).encode() + b"\n" for row in rows)


def user():
    return {
        "type": "user",
        "sessionId": SESSION,
        "version": VERSION,
        "entrypoint": "sdk-cli",
        "isSidechain": False,
        "uuid": ROOT,
        "parentUuid": None,
        "promptId": PROMPT,
        "turnPromptId": PROMPT,
        "timestamp": "2026-11-24T18:00:00Z",
    }


def assistant(*, identifier=ASSISTANT, output=11, stop="end_turn"):
    return {
        "type": "assistant",
        "sessionId": SESSION,
        "version": VERSION,
        "entrypoint": "sdk-cli",
        "isSidechain": False,
        "uuid": identifier,
        "parentUuid": ROOT,
        "timestamp": "2026-11-24T18:00:01Z",
        "requestId": "req_fixture",
        "message": {
            "id": "msg_fixture",
            "model": MODEL,
            "stop_reason": stop,
            "usage": {
                "input_tokens": 2,
                "cache_read_input_tokens": 658,
                "cache_creation_input_tokens": 2050,
                "cache_creation": {
                    "ephemeral_5m_input_tokens": 0,
                    "ephemeral_1h_input_tokens": 2050,
                },
                "output_tokens": output,
                "output_tokens_details": {"thinking_tokens": 0},
            },
        },
    }


def interruption():
    return {
        **user(),
        "uuid": INTERRUPTION,
        "parentUuid": ROOT,
        "turnPromptId": None,
        "message": {
            "content": [{"type": "text", "text": "[Request interrupted by user]"}]
        },
    }


def stream(*, row=None, terminal="completed", output=11, user_interrupt=False):
    row = row or assistant()
    witness = (
        {
            "type": "user",
            "session_id": SESSION,
            "uuid": INTERRUPTION,
            "parent_tool_use_id": None,
        }
        if user_interrupt
        else {
            "type": "assistant",
            "session_id": SESSION,
            "uuid": row["uuid"],
            "request_id": row["requestId"],
            "message": row["message"],
            "parent_tool_use_id": None,
        }
    )
    return lines(
        {
            "type": "system",
            "subtype": "init",
            "session_id": SESSION,
            "claude_code_version": VERSION,
        },
        witness,
        {
            "type": "result",
            "session_id": SESSION,
            "terminal_reason": terminal,
            "subtype": "success",
            "is_error": False,
            "usage": {"output_tokens": 0},
            "modelUsage": {MODEL: {"outputTokens": 999}},
            "model_usage_since_last_result": {
                MODEL: {
                    "inputTokens": 2,
                    "cacheReadInputTokens": 658,
                    "cacheCreationInputTokens": 2050,
                    "cacheCreationEphemeral5mInputTokens": 0,
                    "cacheCreationEphemeral1hInputTokens": 2050,
                    "outputTokens": output,
                    "thinkingTokens": 0,
                }
            },
        },
    )


def adapter(transcript):
    return ClaudeAdapter(
        ENROLLMENT,
        ref("account", "fixture"),
        ref,
        SESSION,
        open_transcript=lambda _: BytesIO(transcript),
    )


def observe(claude, stdout):
    return claude.observe(CaptureEvent(ENROLLMENT, stdout, b"", frozenset()))


def test_headless_per_result_and_exact_recovery_are_identical():
    earlier = assistant(identifier=str(UUID(int=30)), output=1, stop=None)
    retained = lines(user(), earlier, assistant())
    claude = adapter(retained)
    completed = observe(claude, stream(row=earlier))
    replay = recover(
        claude,
        enrollment=ENROLLMENT,
        expected_turn=claude.native_turn(PROMPT, surface="print"),
        evidence=BytesIO(retained),
    )

    assert completed == replay
    assert completed.model == MODEL
    assert completed.request_usage == (completed.receipt.tokens,)
    assert completed.outcome is Outcome.COMPLETED
    assert completed.gap is None
    assert completed.receipt.coverage is Availability.COMPLETE
    assert completed.receipt.tokens == TokenCounts(660, 658, 0, 2050, 11, 0, 2721)


def test_headless_cancelled_result_retains_partial_usage():
    retained = lines(user(), assistant(output=8, stop=None), interruption())
    cancelled = observe(
        adapter(retained),
        stream(terminal="aborted_streaming", output=8),
    )

    assert cancelled.gap is None
    assert cancelled.outcome is Outcome.INTERRUPTED
    assert cancelled.receipt.coverage is Availability.PARTIAL
    assert cancelled.receipt.tokens == TokenCounts(660, 658, 0, 2050, 8, 0, 2718)


def test_headless_result_rejects_disagreement_with_final_retained_request():
    observation = observe(adapter(lines(user(), assistant())), stream(output=12))

    assert observation.receipt is None
    assert observation.gap is CaptureGap.MALFORMED


def test_exact_recovery_refuses_an_unrelated_prompt():
    retained = lines(user(), assistant())
    claude = adapter(retained)
    observation = recover(
        claude,
        enrollment=ENROLLMENT,
        expected_turn=claude.native_turn(str(UUID(int=99)), surface="print"),
        evidence=BytesIO(retained),
    )

    assert observation.receipt is None
    assert observation.gap is CaptureGap.WRONG_TURN


def test_cancelled_result_with_no_retained_request_keeps_only_live_numbers():
    retained = lines(user(), interruption())
    claude = adapter(retained)
    live = observe(
        claude, stream(terminal="aborted_streaming", output=8, user_interrupt=True)
    )
    later = recover(
        claude,
        enrollment=ENROLLMENT,
        expected_turn=claude.native_turn(PROMPT, surface="print"),
        evidence=BytesIO(retained),
    )

    assert live.receipt.tokens == TokenCounts(660, 658, 0, 2050, 8, 0, 2718)
    assert later.outcome is Outcome.INTERRUPTED
    assert later.receipt is None
    assert later.gap is CaptureGap.MISSING


def test_headless_unfinished_earlier_request_cannot_make_a_complete_receipt():
    unfinished = assistant(identifier=str(UUID(int=30)), output=2, stop=None)
    unfinished["requestId"] = "req_unfinished"
    unfinished["message"]["id"] = "msg_unfinished"
    unfinished["message"]["usage"].update(
        input_tokens=0,
        cache_read_input_tokens=0,
        cache_creation_input_tokens=0,
        cache_creation={"ephemeral_5m_input_tokens": 0, "ephemeral_1h_input_tokens": 0},
    )
    observation = observe(
        adapter(lines(user(), unfinished, assistant())),
        stream(output=13),
    )

    assert observation.receipt is None
    assert observation.gap is CaptureGap.MALFORMED


def test_armed_adapter_refuses_another_attempt_in_the_same_project():
    claude = adapter(lines(user(), assistant()))
    other = replace(ENROLLMENT, attempt_id=UUID(int=4))
    event = CaptureEvent(other, stream(), b"", frozenset())

    assert claude.observe(event).gap is CaptureGap.WRONG_ATTEMPT


def test_configured_stop_binds_exact_prompt_and_matches_delayed_recovery():
    retained = lines(
        {
            **user(),
            "entrypoint": "cli",
            "turnPosition": {"promptIndex": 1, "turnIndex": 1},
        },
        {**assistant(), "entrypoint": "cli"},
    )
    claude = adapter(retained)
    turn = claude.native_turn(PROMPT, surface="cli")
    notification = json.dumps(
        {
            "hook_event_name": "Stop",
            "session_id": SESSION,
            "prompt_id": PROMPT,
            "stop_hook_active": False,
            "transcript_path": "private-sample-path",
        }
    ).encode()

    live = claude.observe_stop(
        ENROLLMENT, expected_turn=turn, notification=notification
    )
    later = recover(
        claude, enrollment=ENROLLMENT, expected_turn=turn, evidence=BytesIO(retained)
    )

    assert live == later
    assert live.receipt.tokens == TokenCounts(660, 658, 0, 2050, 11, 0, 2721)


def test_stop_for_an_earlier_prompt_cannot_claim_the_armed_prompt():
    claude = adapter(lines(user(), assistant()))
    notification = json.dumps(
        {
            "hook_event_name": "Stop",
            "session_id": SESSION,
            "prompt_id": str(UUID(int=99)),
            "stop_hook_active": False,
        }
    ).encode()

    live = claude.observe_stop(
        ENROLLMENT,
        expected_turn=claude.native_turn(PROMPT, surface="cli"),
        notification=notification,
    )

    assert live.receipt is None
    assert live.gap is CaptureGap.WRONG_TURN


def previous_turn(*, cross_surface=False, reuse_identity=False):
    prompt = str(UUID(int=31))
    root = str(UUID(int=32))
    message = assistant(identifier=str(UUID(int=33)), output=333)
    if not reuse_identity:
        message["requestId"] = "req_prior"
        message["message"]["id"] = "msg_prior"
    profile = {"entrypoint": "cli", "version": "2.1.330"} if cross_surface else {}
    root_record = (
        user() | {"uuid": root, "promptId": prompt, "turnPromptId": prompt} | profile
    )
    return root_record, message | {"parentUuid": root} | profile


def test_resume_counts_only_selected_prompt_in_mixed_native_history():
    prior, prior_result = previous_turn(cross_surface=True)
    target = user() | {"parentUuid": prior_result["uuid"]}
    retained = lines(prior, prior_result, target, assistant())
    claude = adapter(retained)

    live = observe(claude, stream())
    later = recover(
        claude,
        enrollment=ENROLLMENT,
        expected_turn=claude.native_turn(PROMPT, surface="print"),
        evidence=BytesIO(retained),
    )

    assert live == later
    assert later.gap is None
    assert later.receipt.tokens.output_tokens == 11


def test_exact_recovery_rejects_message_claimed_by_two_requests():
    second = assistant(identifier=str(UUID(int=30)))
    second["requestId"] = "req_second"
    retained = lines(user(), assistant(), second)
    claude = adapter(retained)

    result = recover(
        claude,
        enrollment=ENROLLMENT,
        expected_turn=claude.native_turn(PROMPT, surface="print"),
        evidence=BytesIO(retained),
    )

    assert result.receipt is None
    assert result.gap is CaptureGap.WRONG_TURN


def test_exact_recovery_rejects_request_reused_by_two_prompts():
    prior, prior_result = previous_turn(reuse_identity=True)
    retained = lines(prior, prior_result, user(), assistant())
    claude = adapter(retained)

    result = recover(
        claude,
        enrollment=ENROLLMENT,
        expected_turn=claude.native_turn(PROMPT, surface="print"),
        evidence=BytesIO(retained),
    )

    assert result.receipt is None
    assert result.gap is CaptureGap.WRONG_TURN


def test_cancelled_result_cannot_conflict_with_retained_completion():
    result = observe(
        adapter(lines(user(), assistant())), stream(terminal="aborted_streaming")
    )

    assert result.receipt is None
    assert result.gap is CaptureGap.MALFORMED


def _exact(claude, raw, *, prompt=PROMPT, surface="print"):
    from aitm_usage.effort.capture import ExactReference

    wanted = claude.native_turn(prompt, surface=surface)
    return claude.recover(ExactReference(ENROLLMENT, wanted, raw))


@pytest.mark.parametrize(
    ("raw", "gap"),
    [
        (b"[]\n", CaptureGap.MALFORMED),
        (b"{\n", CaptureGap.MALFORMED),
        (lines(user()).rstrip(b"\n"), CaptureGap.MALFORMED),
        (lines({**user(), "uuid": "short"}), CaptureGap.MALFORMED),
        (lines({**user(), "uuid": "g" * 36}), CaptureGap.MALFORMED),
        (
            lines({**user(), "uuid": "DEADBEEF-0000-0000-0000-000000000022"}),
            CaptureGap.MALFORMED,
        ),
        (lines({**user(), "timestamp": 3}, assistant()), CaptureGap.MALFORMED),
        (lines({**user(), "timestamp": "invalid"}, assistant()), CaptureGap.MALFORMED),
        (
            lines({**user(), "timestamp": "2026-11-24T18:00:02Z"}, assistant()),
            CaptureGap.MALFORMED,
        ),
        (lines(user(), {**assistant(), "requestId": ""}), CaptureGap.MALFORMED),
        (
            lines(user(), {**assistant(), "sessionId": str(UUID(int=40))}),
            CaptureGap.WRONG_TURN,
        ),
        (lines(user(), {**assistant(), "isSidechain": None}), CaptureGap.WRONG_TURN),
        (lines(user(), user(), assistant()), CaptureGap.WRONG_TURN),
        (
            lines(user(), {**user(), "uuid": str(UUID(int=40))}, assistant()),
            CaptureGap.WRONG_TURN,
        ),
        (
            lines(user(), {**assistant(), "entrypoint": "unknown"}),
            CaptureGap.UNEXPECTED_HARNESS,
        ),
        (lines(user(), assistant(stop=None)), CaptureGap.MISSING),
        (b"", CaptureGap.MISSING),
    ],
)
def test_exact_retained_transcript_refuses_untrusted_metadata(raw, gap):
    result = _exact(adapter(raw), raw)
    assert result.gap is gap
    assert result.receipt is None


@pytest.mark.parametrize(
    ("change", "value"),
    [
        ("thinking", 12),
        ("input_tokens", True),
        ("cache_creation_input_tokens", 2051),
    ],
)
def test_retained_transcript_rejects_inconsistent_usage(change, value):
    answer = assistant()
    wire = answer["message"]["usage"]
    if change == "thinking":
        wire["output_tokens_details"]["thinking_tokens"] = value
    else:
        wire[change] = value
    raw = lines(user(), answer)
    assert _exact(adapter(raw), raw).gap is CaptureGap.MALFORMED


def test_retain_ignores_unrelated_events_and_late_incomplete_or_duplicate_assistant_rows():
    completed = assistant()
    incomplete = assistant(identifier=str(UUID(int=30)), stop=None, output=1)
    duplicate = assistant(identifier=str(UUID(int=31)))
    sidechain = {**assistant(identifier=str(UUID(int=32))), "isSidechain": True}
    raw = lines(
        {"type": "metadata"}, user(), sidechain, completed, incomplete, duplicate
    )
    assert _exact(adapter(raw), raw) == _exact(adapter(raw), lines(user(), completed))


def test_retain_rejects_conflicting_completed_snapshots_for_same_request():
    conflicting = assistant(identifier=str(UUID(int=30)), output=12)
    raw = lines(user(), assistant(), conflicting)
    assert _exact(adapter(raw), raw).gap is CaptureGap.MALFORMED


def test_retain_rejects_duplicate_prompt_interruption():
    raw = lines(user(), interruption(), {**interruption(), "uuid": str(UUID(int=30))})
    assert _exact(adapter(raw), raw).gap is CaptureGap.WRONG_TURN


def test_retain_ignores_ordinary_user_followup_without_interrupt_marker():
    followup = {
        **interruption(),
        "message": {"content": [{"type": "text", "text": "ok"}]},
    }
    raw = lines(user(), assistant(), followup)
    assert _exact(adapter(raw), raw) == _exact(adapter(raw), lines(user(), assistant()))


@pytest.mark.parametrize(
    ("mutation", "gap"),
    [
        ("empty", CaptureGap.MISSING),
        ("truncated", CaptureGap.EVIDENCE_LIMIT),
        ("build", CaptureGap.UNEXPECTED_HARNESS),
        ("init-session", CaptureGap.WRONG_TURN),
        ("witness-session", CaptureGap.WRONG_TURN),
        ("duplicate-finish", CaptureGap.MALFORMED),
        ("no-finish", CaptureGap.MISSING),
        ("cache-write-total", CaptureGap.MALFORMED),
        ("unknown-witness", CaptureGap.WRONG_TURN),
        ("disputed-witness", CaptureGap.WRONG_TURN),
        ("no-witness", CaptureGap.WRONG_TURN),
    ],
)
def test_headless_rejects_unverified_session_terminal_or_witness(mutation, gap):
    init, witness, terminal = [json.loads(line) for line in stream().splitlines()]
    rows = [init, witness, terminal]
    truncated = frozenset()
    if mutation == "empty":
        rows.clear()
    elif mutation == "truncated":
        truncated = frozenset({1})
    elif mutation == "build":
        init["claude_code_version"] = "other"
    elif mutation == "init-session":
        init["session_id"] = str(UUID(int=40))
    elif mutation == "witness-session":
        witness["session_id"] = str(UUID(int=40))
    elif mutation == "duplicate-finish":
        rows.append(terminal)
    elif mutation == "no-finish":
        rows.pop()
    elif mutation == "cache-write-total":
        terminal["model_usage_since_last_result"][MODEL]["cacheCreationInputTokens"] = (
            2051
        )
    elif mutation == "unknown-witness":
        witness["uuid"] = str(UUID(int=41))
    elif mutation == "disputed-witness":
        witness["request_id"] = "disputed"
    elif mutation == "no-witness":
        rows.remove(witness)
    claude = adapter(lines(user(), assistant()))
    result = claude.observe(CaptureEvent(ENROLLMENT, lines(*rows), b"", truncated))
    assert result.gap is gap
    assert result.receipt is None


@pytest.mark.parametrize(
    ("mode", "gap"),
    [
        ("missing", CaptureGap.MISSING),
        ("read-failed", CaptureGap.MISSING),
        ("oversized", CaptureGap.EVIDENCE_LIMIT),
    ],
)
def test_headless_reports_transcript_reader_availability(mode, gap):
    def unavailable(_):
        raise OSError("transcript unavailable")

    readers = {
        "missing": None,
        "read-failed": unavailable,
        "oversized": lambda _: BytesIO(b"x" * 2049),
    }
    claude = replace(adapter(b""), max_bytes=2048, open_transcript=readers[mode])
    assert observe(claude, stream()).gap is gap


@pytest.mark.parametrize(
    ("condition", "gap"),
    [
        ("oversized", CaptureGap.EVIDENCE_LIMIT),
        ("not-stop", CaptureGap.MALFORMED),
        ("incomplete-native-outcome", CaptureGap.WRONG_TURN),
    ],
)
def test_stop_refuses_unqualified_or_noncompleted_witness(condition, gap):
    raw = lines(
        {**user(), "entrypoint": "cli"},
        {**assistant(), "entrypoint": "cli"},
        {**interruption(), "entrypoint": "cli"},
    )
    claude = replace(adapter(raw), max_bytes=2048)
    callback = {
        "hook_event_name": "Stop" if condition != "not-stop" else "Start",
        "prompt_id": PROMPT,
        "session_id": SESSION,
        "stop_hook_active": False,
    }
    data = b"x" * 2049 if condition == "oversized" else json.dumps(callback).encode()
    wanted = claude.native_turn(PROMPT, surface="cli")
    result = claude.observe_stop(ENROLLMENT, expected_turn=wanted, notification=data)
    assert result.gap is gap


def test_exact_recovery_checks_harness_and_byte_bound_before_reading():
    from aitm_usage.effort.capture import ExactReference

    claude = replace(adapter(b""), max_bytes=64)
    wanted = claude.native_turn(PROMPT, surface="print")
    unsupported = replace(wanted, version="older")
    wrong = claude.recover(ExactReference(ENROLLMENT, unsupported, b""))
    assert wrong.gap is CaptureGap.UNEXPECTED_HARNESS
    oversize = claude.recover(ExactReference(ENROLLMENT, wanted, b"x" * 65))
    assert oversize.gap is CaptureGap.EVIDENCE_LIMIT


def test_claude_usage_scope_requires_caller_authority():
    with pytest.raises(ValueError, match="caller-authorized usage scope"):
        replace(adapter(b""), scope="claimed")


@pytest.mark.parametrize(
    "proof,change,expected",
    [
        (True, {}, "claude-api-standard-global"),
        (False, {}, None),
        (True, {"speed": "fast"}, None),
        (True, {"service_tier": "priority"}, None),
        (True, {"inference_geo": "us"}, None),
        (True, {"inference_geo": None}, None),
    ],
)
def test_bounded_print_preserves_usage_and_requires_exact_rate_route(
    monkeypatch, proof, change, expected
):
    monkeypatch.setitem(globals(), "MODEL", "claude-opus-5-5")
    from aitm_usage.effort.receipts import UsageScope

    row = assistant()
    row["message"]["usage"].update(
        speed="standard", service_tier="standard", inference_geo="global"
    )
    row["message"]["usage"].update(change)
    claude = replace(adapter(lines(user(), row)), scope=UsageScope.BOUNDED)
    event = CaptureEvent(
        ENROLLMENT,
        stream(row=row),
        b"",
        frozenset(),
        first_party_claude_session=SESSION if proof else None,
    )
    result = claude.observe(event)
    assert result.receipt.tokens.cache_write_1h_tokens == 2050
    assert result.rate_route == expected


def test_conflicting_claude_route_snapshots_keep_usage_unpriced(monkeypatch):
    from aitm_usage.effort.receipts import UsageScope

    monkeypatch.setitem(globals(), "MODEL", "claude-opus-5-5")
    first = assistant()
    first["message"]["usage"].update(
        speed="standard", service_tier="standard", inference_geo="global"
    )
    second = assistant(identifier=str(UUID(int=31)))
    second["message"]["usage"].update(
        speed="fast", service_tier="standard", inference_geo="global"
    )
    claude = replace(adapter(lines(user(), first, second)), scope=UsageScope.BOUNDED)
    result = claude.observe(
        CaptureEvent(
            ENROLLMENT,
            stream(row=first),
            b"",
            frozenset(),
            first_party_claude_session=SESSION,
        )
    )
    assert result.receipt.tokens.output_tokens == 11
    assert result.rate_route is None


def test_claude_route_proof_must_match_native_session(monkeypatch):
    from aitm_usage.effort.receipts import UsageScope

    monkeypatch.setitem(globals(), "MODEL", "claude-opus-5-5")
    row = assistant()
    row["message"]["usage"].update(
        speed="standard", service_tier="standard", inference_geo="global"
    )
    claude = replace(adapter(lines(user(), row)), scope=UsageScope.BOUNDED)
    event = CaptureEvent(
        ENROLLMENT,
        stream(row=row),
        b"",
        frozenset(),
        first_party_claude_session=str(UUID(int=100)),
    )
    result = claude.observe(event)
    assert result.receipt.tokens.output_tokens == 11
    assert result.rate_route is None


def test_unrecognized_native_request_stop_remains_measured_without_route(monkeypatch):
    from aitm_usage.effort.receipts import UsageScope

    monkeypatch.setitem(globals(), "MODEL", "claude-opus-5-5")
    row = assistant(stop="unknown_stop")
    row["message"]["usage"].update(
        speed="standard", service_tier="standard", inference_geo="global"
    )
    claude = replace(
        adapter(lines(user(), row, interruption())), scope=UsageScope.BOUNDED
    )
    event = CaptureEvent(
        ENROLLMENT,
        stream(row=row, terminal="aborted_streaming", user_interrupt=True),
        b"",
        frozenset(),
        first_party_claude_session=SESSION,
    )
    result = claude.observe(event)
    assert result.receipt.tokens.output_tokens == 11
    assert result.rate_route is None


def test_owned_review_binds_preflight_to_enrolled_public_receipt(monkeypatch, tmp_path):
    import asyncio

    from aitm_usage.effort import capture, claude_review, session
    from aitm_usage.effort.receipts import UsageScope
    from aitm_usage.effort.store import EffortError

    monkeypatch.setitem(globals(), "MODEL", "claude-opus-5-5")
    database = tmp_path / "local.db"
    owner, attempt = UUID(int=90), UUID(int=91)
    store = session.SessionStore(database, UUID(int=1))
    store.select(owner, 469, "https://example.invalid/project.git")
    launch = store.reference("launch", "qualified")
    enrollment = store.expect(owner, attempt, Role.REVIEWER, launch).enrollment
    command = claude_review.claude_review_command(
        tmp_path / "claude", tmp_path, UUID(SESSION), "review"
    )
    row = assistant()
    row["message"]["usage"].update(
        speed="standard", service_tier="standard", inference_geo="global"
    )
    claude = replace(
        adapter(lines(user(), row)), enrollment=enrollment, scope=UsageScope.BOUNDED
    )
    launches = []

    class Native:
        async def run(self, configured, limits):
            launches.append(configured.argv[1:])
            output = (
                stream(row=row)
                if configured == command
                else b'{"loggedIn":true,"apiProvider":"firstParty","authMethod":"claude.ai","subscriptionType":"pro","email":"private-auth-canary"}'
            )
            return capture.CapturedStreams(
                capture.ProcessStatus(
                    capture.ProcessState.EXITED, 0, capture.DescendantState.UNKNOWN
                ),
                output,
            )

    async def capture_for_test(adapter, **options):
        return await capture.capture(adapter, process=Native(), **options)

    async def controlled_settings(cwd):
        return cwd == tmp_path

    monkeypatch.setattr(session, "capture", capture_for_test)
    monkeypatch.setattr(claude_review, "_controlled_settings", controlled_settings)
    with pytest.raises(EffortError, match="Launch does not match"):
        asyncio.run(
            store.run_owned(
                owner, attempt, store.reference("launch", "wrong"), claude, command
            )
        )
    assert launches == []
    asyncio.run(store.run_owned(owner, attempt, launch, claude, command))
    assert len(launches) == 2
    (public,) = store.public_receipts(owner)
    assert (
        session.validate_public_receipt(public)["rate_route"]
        == "claude-api-standard-global"
    )
    assert b"private-auth-canary" not in public
    assert b"private-auth-canary" not in database.read_bytes()

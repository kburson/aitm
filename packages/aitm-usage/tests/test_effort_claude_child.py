"""Claude Code 2.1.331 foreground Agent parent and child accounting.

The fixture mirrors the sanitized shape of the #467 native probe: the parent
transcript holds the Agent call and its completed result, the child transcript
sits beside it under the child's agentId, and the stream result aggregates both.
"""

import json
from dataclasses import replace
from hashlib import sha256
from io import BytesIO
from uuid import UUID

import pytest

from aitm_usage.effort import Enrollment, Outcome, Role
from aitm_usage.effort.adapters.claude import ClaudeAdapter
from aitm_usage.effort.capture import (
    CaptureEvent,
    CaptureGap,
    ExactReference,
    _checked_observation,
    recover,
)
from aitm_usage.effort.receipts import UsageScope
from aitm_usage.effort.store import Disposition, EffortError
from aitm_usage.types import Availability, SourceRef, TokenCounts

SESSION = str(UUID(int=0x467))
PROMPT = str(UUID(int=0x470))
ROOT = str(UUID(int=0x471))
CALL = str(UUID(int=0x472))
RESULT = str(UUID(int=0x473))
FINAL = str(UUID(int=0x474))
CHILD_PROMPT = str(UUID(int=0x480))
CHILD_CALL = str(UUID(int=0x481))
CHILD_RESULT = str(UUID(int=0x482))
CHILD_FINAL = str(UUID(int=0x483))
AGENT = "a0fixture467"
TOOL = "toolu_agent_fixture"
VERSION = "2.1.331"
MODEL = "claude-sonnet-5-5"
OWNER_ENROLLMENT = Enrollment(UUID(int=1), UUID(int=2), UUID(int=3), Role.ORCHESTRATOR)
CHILD_ENROLLMENT = Enrollment(UUID(int=1), UUID(int=2), UUID(int=4), Role.WORKER)


def ref(namespace, value):
    digest = sha256(f"{namespace}:{value}".encode()).hexdigest()
    return SourceRef(f"hmac-sha256:{digest}:{'0' * 64}")


def lines(*rows):
    return b"".join(json.dumps(row).encode() + b"\n" for row in rows)


def usage(uncached, read, write_5m, write_1h, output):
    return {
        "input_tokens": uncached,
        "cache_read_input_tokens": read,
        "cache_creation_input_tokens": write_5m + write_1h,
        "cache_creation": {
            "ephemeral_5m_input_tokens": write_5m,
            "ephemeral_1h_input_tokens": write_1h,
        },
        "output_tokens": output,
        "output_tokens_details": {"thinking_tokens": 0},
    }


PARENT_CALL = usage(2, 0, 0, 41789, 178)
PARENT_FINAL = usage(2, 41789, 0, 476, 5)
CHILD_READ = usage(2, 0, 32563, 0, 80)
CHILD_DONE = usage(2, 32563, 3879, 0, 5)


def base(uuid, parent, kind, second, *, child=False):
    row = {
        "type": kind,
        "sessionId": SESSION,
        "version": VERSION,
        "entrypoint": "sdk-cli",
        "isSidechain": child,
        "uuid": uuid,
        "parentUuid": parent,
        "timestamp": f"2026-12-07T12:00:{second:02d}Z",
    }
    if child:
        row["agentId"] = AGENT
    return row


def answer(
    uuid, parent, request, message, counts, stop, second, *, child=False, content=()
):
    return {
        **base(uuid, parent, "assistant", second, child=child),
        "requestId": request,
        "message": {
            "id": message,
            "model": MODEL,
            "stop_reason": stop,
            "content": list(content),
            "usage": counts,
        },
    }


def agent_call(**arguments):
    return {
        "type": "tool_use",
        "name": "Agent",
        "id": TOOL,
        "input": {
            "description": "fixture",
            "prompt": "fixture",
            "run_in_background": False,
            "subagent_type": "general-purpose",
            **arguments,
        },
    }


def parent_rows(
    *, reported=CHILD_DONE, status="completed", call=None, extra_call=False
):
    calls = [call or agent_call()]
    if extra_call:
        calls.append({**agent_call(), "id": "toolu_unresolved"})
    return [
        {"type": "session-owner", "sessionId": SESSION},
        {
            **base(ROOT, None, "user", 0),
            "promptId": PROMPT,
            "turnPromptId": PROMPT,
        },
        answer(
            CALL,
            ROOT,
            "req_parent_call",
            "msg_parent_call",
            PARENT_CALL,
            "tool_use",
            1,
            content=calls,
        ),
        {"type": "api-request", "sessionId": SESSION, "id": "ref"},
        {
            **base(RESULT, CALL, "user", 8),
            "promptId": PROMPT,
            "sourceToolAssistantUUID": CALL,
            "message": {
                "role": "user",
                "content": [{"type": "tool_result", "tool_use_id": TOOL}],
            },
            "toolUseResult": {
                "status": status,
                "agentId": AGENT,
                "totalTokens": 36449,
                "usage": reported,
            },
        },
        answer(
            FINAL,
            RESULT,
            "req_parent_final",
            "msg_parent_final",
            PARENT_FINAL,
            "end_turn",
            9,
        ),
        {"type": "cost-state", "sessionId": SESSION},
    ]


def child_rows(*, last=CHILD_DONE, agent=AGENT):
    rows = [
        {**base(CHILD_PROMPT, None, "user", 2, child=True), "promptId": PROMPT},
        {"type": "api-request", "sessionId": SESSION, "agentId": AGENT, "id": "ref"},
        answer(
            CHILD_CALL,
            CHILD_PROMPT,
            "req_child_read",
            "msg_child_read",
            CHILD_READ,
            "tool_use",
            3,
            child=True,
        ),
        {
            **base(CHILD_RESULT, CHILD_CALL, "user", 4, child=True),
            "promptId": PROMPT,
        },
        answer(
            CHILD_FINAL,
            CHILD_RESULT,
            "req_child_done",
            "msg_child_done",
            last,
            "end_turn",
            6,
            child=True,
        ),
    ]
    for row in rows:
        if "agentId" in row:
            row["agentId"] = agent
    return rows


def aggregate(*, extra_output=0):
    return {
        MODEL: {
            "inputTokens": 8,
            "outputTokens": 268 + extra_output,
            "cacheReadInputTokens": 74352,
            "cacheCreationInputTokens": 78707,
            "cacheCreationEphemeral5mInputTokens": 36442,
            "cacheCreationEphemeral1hInputTokens": 42265,
            "thinkingTokens": 0,
        }
    }


def stream(
    *,
    model_usage=None,
    child_request="req_child_read",
    child_agent=AGENT,
    child_uuid=CHILD_CALL,
):
    def streamed(row, parent_tool=None, **extra):
        # Streamed usage is a snapshot; only the retained transcript is final.
        message = {**row["message"], "stop_reason": None}
        message["usage"] = {**message["usage"], "output_tokens": 16}
        return {
            "type": "assistant",
            "session_id": SESSION,
            "uuid": row["uuid"],
            "request_id": row["requestId"],
            "message": message,
            "parent_tool_use_id": parent_tool,
            **extra,
        }

    parent = parent_rows()
    child = child_rows()
    child_answer = {**child[2], "requestId": child_request, "uuid": child_uuid}
    return lines(
        {
            "type": "system",
            "subtype": "init",
            "session_id": SESSION,
            "claude_code_version": VERSION,
        },
        streamed(parent[2]),
        {"type": "system", "subtype": "task_started", "session_id": SESSION},
        streamed(child_answer, TOOL, agent_id=child_agent),
        {
            "type": "user",
            "session_id": SESSION,
            "uuid": RESULT,
            "parent_tool_use_id": None,
        },
        streamed(parent[5]),
        {
            "type": "result",
            "session_id": SESSION,
            "terminal_reason": "completed",
            "subtype": "success",
            "is_error": False,
            "usage": PARENT_FINAL,
            "modelUsage": aggregate(),
            "model_usage_since_last_result": model_usage or aggregate(),
        },
    )


def adapter(parent, child, enrollment=OWNER_ENROLLMENT):
    children = {AGENT: child} if child is not None else {}

    def open_child(session, agent):
        assert session == SESSION
        if agent not in children:
            raise FileNotFoundError(agent)
        return BytesIO(children[agent])

    return ClaudeAdapter(
        enrollment,
        ref("account", "fixture"),
        ref,
        SESSION,
        open_transcript=lambda _: BytesIO(parent),
        open_child=open_child,
        scope=UsageScope.BOUNDED,
    )


def observe(claude, stdout):
    return claude.observe(CaptureEvent(claude.enrollment, stdout, b"", frozenset()))


def exact(claude, turn, evidence):
    if turn.surface == "agent":
        # A child recovers only with the parent proof from the same bytes.
        found, _ = claude.recover_child(
            ExactReference(claude.enrollment, turn, evidence)
        )
        return _checked_observation(found, claude.enrollment, turn)
    # A parent with Agent calls recovers through its own partial route.
    return _checked_observation(
        claude.recover_parent(ExactReference(claude.enrollment, turn, evidence)),
        claude.enrollment,
        turn,
    )


PARENT_TOKENS = TokenCounts(41793, 41789, 0, 42265, 183, 0, 84241)
CHILD_TOKENS = TokenCounts(32567, 32563, 36442, 0, 85, 0, 69094)


def test_parent_receipt_counts_only_its_own_requests_and_reconciles_the_aggregate():
    parent, child = lines(*parent_rows()), lines(*child_rows())
    claude = adapter(parent, child)
    observed = observe(claude, stream())

    assert observed.gap is None
    assert observed.outcome is Outcome.COMPLETED
    assert observed.receipt.coverage is Availability.COMPLETE
    assert observed.receipt.tokens == PARENT_TOKENS
    assert observed.request_usage == (
        TokenCounts(2, 0, 0, 41789, 178, 0, 41969),
        TokenCounts(41791, 41789, 0, 476, 5, 0, 42272),
    )
    # Only the live result proves the aggregate: a transcript-only replay
    # keeps the same counts but stays partial.
    turn = claude.native_turn(PROMPT, surface="print")
    replay = exact(adapter(parent, child), turn, parent)
    assert replay.receipt.tokens == observed.receipt.tokens
    assert replay.receipt.coverage is Availability.PARTIAL
    assert replay.receipt.digest != observed.receipt.digest


def test_child_receipt_is_its_own_turn_and_counts_each_request_once():
    parent, child = lines(*parent_rows()), lines(*child_rows())
    owner = adapter(parent, child)
    (turn,) = owner.child_turns(owner.native_turn(PROMPT, surface="print"), parent)
    assert turn.surface == "agent"
    assert turn.session == owner.native_turn(PROMPT, surface="print").session

    worker = adapter(parent, child, CHILD_ENROLLMENT)
    observed = exact(worker, turn, parent)
    assert observed.gap is None
    assert observed.receipt.coverage is Availability.COMPLETE
    assert observed.receipt.tokens == CHILD_TOKENS
    assert observed.model == MODEL
    assert len(observed.request_usage) == 2
    started, ended = observed.receipt.started_at, observed.receipt.ended_at
    assert (started.second, ended.second) == (2, 6)

    parent_total = observe(owner, stream()).receipt.tokens.total_tokens
    # The native aggregate (parent and child) is the sum of the two receipts.
    assert (
        parent_total + observed.receipt.tokens.total_tokens == 8 + 268 + 74352 + 78707
    )


def test_aggregate_that_does_not_reconcile_is_refused():
    parent, child = lines(*parent_rows()), lines(*child_rows())
    observed = observe(
        adapter(parent, child), stream(model_usage=aggregate(extra_output=1))
    )
    assert observed.receipt is None
    assert observed.gap is CaptureGap.MALFORMED


def test_streamed_child_request_must_belong_to_the_named_child():
    parent, child = lines(*parent_rows()), lines(*child_rows())
    observed = observe(adapter(parent, child), stream(child_request="req_other"))
    assert observed.gap is CaptureGap.WRONG_TURN


@pytest.mark.parametrize(
    "variant",
    [
        "missing",
        "reported",
        "agent",
        "background",
        "failed",
        "session",
        "ancestry",
        "root",
        "unclosed",
        "unresolved",
    ],
)
def test_missing_or_ambiguous_child_keeps_an_explicit_coverage_gap(variant):
    parent_kwargs, child = {}, lines(*child_rows())
    if variant == "missing":
        child = None
    elif variant == "reported":
        parent_kwargs["reported"] = CHILD_READ
    elif variant == "agent":
        child = lines(*child_rows(agent="a0other"))
    elif variant == "background":
        parent_kwargs["call"] = agent_call(run_in_background=True)
    elif variant == "failed":
        parent_kwargs["status"] = "failed"
    elif variant == "session":
        rows = child_rows()
        rows[2]["sessionId"] = str(UUID(int=0x999))
        child = lines(*rows)
    elif variant == "ancestry":
        rows = child_rows()
        rows[2]["parentUuid"] = str(UUID(int=0x998))
        child = lines(*rows)
    elif variant == "root":
        rows = child_rows()
        del rows[0]["promptId"]
        child = lines(*rows)
    elif variant == "unclosed":
        rows = child_rows()
        rows[4]["message"]["stop_reason"] = None
        child = lines(*rows)
    elif variant == "unresolved":
        parent_kwargs["extra_call"] = True
    parent = lines(*parent_rows(**parent_kwargs))
    owner = adapter(parent, child)
    turn = owner.native_turn(PROMPT, surface="print")
    complete = observe(adapter(lines(*parent_rows()), lines(*child_rows())), stream())

    observed = exact(owner, turn, parent)
    # The parent's own requests stay exact, but the turn is not fully covered.
    assert observed.receipt.tokens == PARENT_TOKENS
    assert observed.receipt.coverage is Availability.PARTIAL
    assert observed.receipt.digest != complete.receipt.digest
    live = observe(owner, stream())
    assert live.receipt.coverage is Availability.PARTIAL
    assert live.receipt.digest == observed.receipt.digest

    worker = adapter(parent, child, CHILD_ENROLLMENT)
    child_turn = worker.child_turn(PROMPT, AGENT)
    recovered = exact(worker, child_turn, parent)
    assert recovered.receipt is None
    if variant in ("background", "failed", "unresolved"):
        assert owner.child_turns(turn, parent) == ()


def test_child_recovery_refuses_wrong_parent_turn_and_unknown_agent():
    parent, child = lines(*parent_rows()), lines(*child_rows())
    worker = adapter(parent, child, CHILD_ENROLLMENT)
    assert (
        exact(worker, worker.child_turn(PROMPT, "a0unknown"), parent).gap
        is CaptureGap.WRONG_TURN
    )
    owner = adapter(parent, child)
    wrong = replace(owner.native_turn(PROMPT, surface="print"), version="2.1.300")
    assert owner.child_turns(wrong, parent) == ()


def test_duplicate_child_agent_or_request_collision_is_refused():
    parent = parent_rows()
    second = {**agent_call(), "id": "toolu_second"}
    parent[2]["message"]["content"].append(second)
    duplicate = {
        **parent[4],
        "uuid": str(UUID(int=0x475)),
        "message": {
            "role": "user",
            "content": [{"type": "tool_result", "tool_use_id": "toolu_second"}],
        },
    }
    parent.insert(5, duplicate)
    data = lines(*parent)
    owner = adapter(data, lines(*child_rows()))
    assert exact(owner, owner.native_turn(PROMPT, surface="print"), data).gap is (
        CaptureGap.WRONG_TURN
    )

    child = child_rows()
    child[2]["requestId"] = "req_parent_call"
    parent = lines(*parent_rows())
    assert (
        exact(
            adapter(parent, lines(*child), CHILD_ENROLLMENT),
            adapter(parent, None).child_turn(PROMPT, AGENT),
            parent,
        ).gap
        is CaptureGap.WRONG_TURN
    )


def _session(tmp_path):
    from aitm_usage.effort.session import SessionStore

    return SessionStore(tmp_path / "effort.db", UUID(int=1))


def test_supervised_parent_and_child_keep_dispatch_story_across_restart(tmp_path):
    from aitm_usage.effort.session import SessionStore
    from aitm_usage.effort.session_claude_child import (
        expect_claude_child,
        recover_claude_parent,
        settle_claude_child,
    )
    from aitm_usage.effort.store import Disposition

    session, owner, worker = UUID(int=2), UUID(int=3), UUID(int=4)
    remote = "https://example.invalid/owner/planning.git"
    store = _session(tmp_path)
    store.select(session, 467, remote, epic=297)
    launch = store.reference("launch", "parent-launch")
    owner_enrollment = store.expect(
        session, owner, Role.ORCHESTRATOR, launch
    ).enrollment
    expect_claude_child(store, session, worker, owner, "child-launch")
    child_enrollment = store.expected(session, worker).enrollment
    assert (child_enrollment.story, child_enrollment.parent_attempt_id) == (467, owner)

    parent, child = lines(*parent_rows()), lines(*child_rows())

    def claude(enrollment):
        return ClaudeAdapter(
            enrollment,
            store.reference("claude-account", "fixture"),
            store.reference,
            SESSION,
            open_transcript=lambda _: BytesIO(parent),
            open_child=lambda _, agent: BytesIO(child),
            scope=UsageScope.BOUNDED,
        )

    # The parent's own launch is not yet bound, so the child cannot settle.
    with pytest.raises(EffortError, match="exact parent binding"):
        settle_claude_child(
            store, session, worker, "child-launch", claude(child_enrollment), parent
        )
    parent_adapter = claude(owner_enrollment)
    store.bind(
        session, owner, launch, parent_adapter.native_turn(PROMPT, surface="print")
    )
    # The live result settles the parent, as run_owned does after launch.
    live = observe(parent_adapter, stream())
    assert live.receipt.coverage is Availability.COMPLETE
    store._settle_capture(session, live)
    with pytest.raises(EffortError, match="authorized dispatch"):
        settle_claude_child(
            store, session, worker, "other", claude(child_enrollment), parent
        )

    # Switch the active story, then recover both in a fresh process.
    store.select(session, 468, remote, epic=297)
    reopened = SessionStore(tmp_path / "effort.db", UUID(int=1))
    owner_enrollment = reopened.expected(session, owner).enrollment
    child_enrollment = reopened.expected(session, worker).enrollment
    assert (
        settle_claude_child(
            reopened, session, worker, "child-launch", claude(child_enrollment), parent
        )
        is Disposition.INSERTED
    )
    first = reopened.public_receipts(session)
    # Identical replay adds neither receipts nor usage.
    assert (
        settle_claude_child(
            reopened, session, worker, "child-launch", claude(child_enrollment), parent
        )
        is Disposition.REPLAYED
    )
    # A transcript-only replay cannot weaken or dispute the live revision.
    assert (
        recover_claude_parent(
            reopened, session, owner, claude(owner_enrollment), parent
        )
        is Disposition.REPLAYED
    )
    assert reopened.public_receipts(session) == first
    published = [json.loads(item) for item in first]
    assert {item["story"] for item in published} == {467}
    assert sorted(item["surface"] for item in published) == ["agent", "print"]
    assert sorted(item["role"] for item in published) == ["orchestrator", "worker"]
    assert sum(item["tokens"]["total_tokens"] for item in published) == (
        PARENT_TOKENS.total_tokens + CHILD_TOKENS.total_tokens
    )
    assert reopened.status(session) == {owner: "observed", worker: "observed"}


def test_child_settlement_leaves_ambiguous_lineage_pending(tmp_path):
    from aitm_usage.effort.session_claude_child import (
        expect_claude_child,
        settle_claude_child,
    )

    session, owner, worker = UUID(int=2), UUID(int=3), UUID(int=4)
    store = _session(tmp_path)
    store.select(session, 467, "https://example.invalid/planning.git")
    launch = store.reference("launch", "parent-launch")
    store.expect(session, owner, Role.ORCHESTRATOR, launch)
    expect_claude_child(store, session, worker, owner, "child-launch")
    parent = lines(*parent_rows(call=agent_call(run_in_background=True)))

    def claude(attempt):
        return ClaudeAdapter(
            store.expected(session, attempt).enrollment,
            store.reference("claude-account", "fixture"),
            store.reference,
            SESSION,
            open_child=lambda _, agent: BytesIO(lines(*child_rows())),
            scope=UsageScope.BOUNDED,
        )

    store.bind(
        session, owner, launch, claude(owner).native_turn(PROMPT, surface="print")
    )
    assert (
        settle_claude_child(
            store, session, worker, "child-launch", claude(worker), parent
        )
        is None
    )
    assert store.status(session)[worker] == "pending-binding"
    with pytest.raises(EffortError, match="enrolled owner"):
        expect_claude_child(store, session, UUID(int=9), worker, "nested")


def test_startup_hook_rows_before_init_are_accepted_for_the_same_session():
    parent, child = lines(*parent_rows()), lines(*child_rows())
    hook = {"type": "system", "subtype": "hook_started", "session_id": SESSION}
    answer_row = {**hook, "subtype": "hook_response", "outcome": "success"}
    hooked = lines(hook, answer_row) + stream()
    assert observe(adapter(parent, child), hooked) == observe(
        adapter(parent, child), stream()
    )
    foreign = lines({**hook, "session_id": str(UUID(int=0x999))}) + stream()
    assert observe(adapter(parent, child), foreign).gap is CaptureGap.WRONG_TURN
    only_hooks = lines(hook)
    assert observe(adapter(parent, child), only_hooks).gap is (
        CaptureGap.UNEXPECTED_HARNESS
    )


def test_closing_task_summary_after_the_result_is_accepted():
    parent, child = lines(*parent_rows()), lines(*child_rows())
    summary = {"type": "system", "subtype": "task_summary", "session_id": SESSION}
    closed = stream() + lines(summary)
    assert observe(adapter(parent, child), closed) == observe(
        adapter(parent, child), stream()
    )
    late = stream() + lines({"type": "assistant", "session_id": SESSION})
    assert observe(adapter(parent, child), late).gap is CaptureGap.MALFORMED


def test_a_second_result_for_one_agent_call_is_ambiguous():
    rows = parent_rows()
    rows.insert(5, {**rows[4], "uuid": str(UUID(int=0x476))})
    rows[5]["toolUseResult"] = {**rows[4]["toolUseResult"], "agentId": "a0other"}
    data = lines(*rows)
    owner = adapter(data, lines(*child_rows()))
    turn = owner.native_turn(PROMPT, surface="print")
    assert exact(owner, turn, data).gap is CaptureGap.WRONG_TURN
    assert owner.child_turns(turn, data) == ()


def test_more_than_one_child_is_outside_the_qualified_route():
    rows = parent_rows()
    second = {**agent_call(), "id": "toolu_second"}
    rows[2]["message"]["content"].append(second)
    result = {
        **rows[4],
        "uuid": str(UUID(int=0x477)),
        "message": {
            "role": "user",
            "content": [{"type": "tool_result", "tool_use_id": "toolu_second"}],
        },
        "toolUseResult": {**rows[4]["toolUseResult"], "agentId": "a0second"},
    }
    rows.insert(5, result)
    data = lines(*rows)
    owner = adapter(data, lines(*child_rows()))
    turn = owner.native_turn(PROMPT, surface="print")
    assert owner.child_turns(turn, data) == ()
    assert exact(owner, turn, data).receipt.coverage is Availability.PARTIAL
    worker = adapter(data, lines(*child_rows()), CHILD_ENROLLMENT)
    assert (
        exact(worker, worker.child_turn(PROMPT, AGENT), data).gap
        is CaptureGap.WRONG_TURN
    )


def test_partial_live_parent_replays_without_a_revision_conflict(tmp_path):
    from aitm_usage.effort.session_claude_child import (
        expect_claude_child,
        recover_claude_parent,
    )
    from aitm_usage.effort.store import Disposition

    session, owner, worker = UUID(int=2), UUID(int=3), UUID(int=4)
    store = _session(tmp_path)
    store.select(session, 467, "https://example.invalid/planning.git")
    launch = store.reference("launch", "parent-launch")
    enrollment = store.expect(session, owner, Role.ORCHESTRATOR, launch).enrollment
    expect_claude_child(store, session, worker, owner, "child-launch")
    parent = lines(*parent_rows())

    def claude(child):
        return ClaudeAdapter(
            enrollment,
            store.reference("claude-account", "fixture"),
            store.reference,
            SESSION,
            open_transcript=lambda _: BytesIO(parent),
            open_child=lambda _, agent: BytesIO(child),
            scope=UsageScope.BOUNDED,
        )

    store.bind(session, owner, launch, claude(b"").native_turn(PROMPT, surface="print"))
    # The child was unreadable when the live result arrived.
    partial = observe(claude(b""), stream())
    assert partial.receipt.coverage is Availability.PARTIAL
    store._settle_capture(session, partial)
    late = recover_claude_parent(
        store, session, owner, claude(lines(*child_rows())), parent
    )
    assert late is Disposition.REPLAYED
    assert store.status(session)[owner] == "observed"
    states, _ = store.coverage_snapshot([session], 467)
    assert states[owner] == "observed"
    (published,) = [
        json.loads(item)
        for item in store.public_receipts(session)
        if json.loads(item)["role"] == "orchestrator"
    ]
    assert (published["revision"], published["coverage"]) == (1, "partial")


def test_refused_dispatch_after_a_story_switch_leaves_no_enrollment(tmp_path):
    from aitm_usage.effort.session_claude_child import expect_claude_child

    session, owner, worker = UUID(int=2), UUID(int=3), UUID(int=4)
    store = _session(tmp_path)
    store.select(session, 467, "https://example.invalid/planning.git")
    store.expect(session, owner, Role.ORCHESTRATOR, store.reference("launch", "p"))
    store.select(session, 468, "https://example.invalid/planning.git")
    with pytest.raises(EffortError, match="owner's story"):
        expect_claude_child(store, session, worker, owner, "child-launch")
    with pytest.raises(EffortError, match="not enrolled"):
        store.expected(session, worker)
    assert worker not in store.status(session)


OTHER_PROMPT = str(UUID(int=0x490))


def other_turn(*, agent=None, request="req_other_turn", message="msg_other_turn"):
    """A later parent turn in the same session, optionally reusing child names."""
    rows = [
        {
            **base(str(UUID(int=0x491)), FINAL, "user", 20),
            "promptId": OTHER_PROMPT,
            "turnPromptId": OTHER_PROMPT,
        },
        answer(
            str(UUID(int=0x492)),
            str(UUID(int=0x491)),
            request,
            message,
            PARENT_FINAL,
            "end_turn",
            21,
        ),
    ]
    if agent is not None:
        rows.append(
            {
                **base(str(UUID(int=0x493)), str(UUID(int=0x492)), "user", 22),
                "promptId": OTHER_PROMPT,
                "toolUseResult": {"status": "completed", "agentId": agent},
            }
        )
    return rows


def test_child_turn_is_bound_to_its_parent_prompt():
    parent, child = lines(*parent_rows()), lines(*child_rows())
    worker = adapter(parent, child, CHILD_ENROLLMENT)
    assert worker.child_turn(PROMPT, AGENT) != worker.child_turn(OTHER_PROMPT, AGENT)
    observed = exact(worker, worker.child_turn(OTHER_PROMPT, AGENT), parent)
    assert observed.gap is CaptureGap.WRONG_TURN


def test_an_agent_reported_by_another_turn_is_ambiguous_lineage():
    data = lines(*parent_rows(), *other_turn(agent=AGENT))
    owner = adapter(data, lines(*child_rows()))
    turn = owner.native_turn(PROMPT, surface="print")
    assert owner.child_turns(turn, data) == ()
    assert exact(owner, turn, data).receipt.coverage is Availability.PARTIAL
    worker = adapter(data, lines(*child_rows()), CHILD_ENROLLMENT)
    assert exact(worker, worker.child_turn(PROMPT, AGENT), data).gap is (
        CaptureGap.WRONG_TURN
    )


@pytest.mark.parametrize("field", ["request", "message"])
def test_child_request_owned_by_another_parent_turn_is_refused(field):
    names = {"request": "req_child_done"} if field == "request" else {}
    if field == "message":
        names["message"] = "msg_child_done"
    data = lines(*parent_rows(), *other_turn(**names))
    worker = adapter(data, lines(*child_rows()), CHILD_ENROLLMENT)
    assert exact(worker, worker.child_turn(PROMPT, AGENT), data).gap is (
        CaptureGap.WRONG_TURN
    )
    owner = adapter(data, lines(*child_rows()))
    turn = owner.native_turn(PROMPT, surface="print")
    assert exact(owner, turn, data).receipt.coverage is Availability.PARTIAL


@pytest.mark.parametrize("variant", ["agent", "uuid"])
def test_streamed_child_row_must_be_a_retained_row_of_the_named_child(variant):
    parent, child = lines(*parent_rows()), lines(*child_rows())
    kwargs = (
        {"child_agent": "a0other"}
        if variant == "agent"
        else {"child_uuid": str(UUID(int=0x997))}
    )
    observed = observe(adapter(parent, child), stream(**kwargs))
    assert observed.gap is CaptureGap.WRONG_TURN


def test_malformed_lineage_types_are_gaps_not_errors():
    rows = parent_rows()
    rows[4]["message"]["content"][0]["tool_use_id"] = [TOOL]
    data = lines(*rows)
    owner = adapter(data, lines(*child_rows()))
    turn = owner.native_turn(PROMPT, surface="print")
    assert exact(owner, turn, data).gap is CaptureGap.WRONG_TURN
    assert owner.child_turns(turn, data) == ()
    assert owner.parent_proof(turn, data) is None

    parent = lines(*parent_rows())
    rows = child_rows()
    rows[2]["parentUuid"] = [CHILD_PROMPT]
    worker = adapter(parent, lines(*rows), CHILD_ENROLLMENT)
    assert exact(worker, worker.child_turn(PROMPT, AGENT), parent).receipt is None
    live = observe(adapter(parent, lines(*rows)), stream())
    assert live.receipt.coverage is Availability.PARTIAL


def _pair(tmp_path):
    """A dispatched owner bound to its turn and its enrolled child."""
    from aitm_usage.effort.session_claude_child import expect_claude_child

    session, owner, worker = UUID(int=2), UUID(int=3), UUID(int=4)
    store = _session(tmp_path)
    store.select(session, 467, "https://example.invalid/planning.git", epic=297)
    launch = store.reference("launch", "parent-launch")
    store.expect(session, owner, Role.ORCHESTRATOR, launch)
    expect_claude_child(store, session, worker, owner, "child-launch")

    def claude(attempt, parent, child, scope=UsageScope.BOUNDED):
        return ClaudeAdapter(
            store.expected(session, attempt).enrollment,
            store.reference("claude-account", "fixture"),
            store.reference,
            SESSION,
            open_transcript=lambda _: BytesIO(parent),
            open_child=lambda _, agent: BytesIO(child),
            scope=scope,
        )

    turn = claude(owner, b"", b"").native_turn(PROMPT, surface="print")
    store.bind(session, owner, launch, turn)
    return store, session, owner, worker, claude


def test_child_publishes_only_from_the_bytes_that_proved_the_parent(tmp_path):
    from aitm_usage.effort.session_claude_child import (
        recover_claude_parent,
        settle_claude_child,
    )

    store, session, owner, worker, claude = _pair(tmp_path)
    parent, child = lines(*parent_rows()), lines(*child_rows())
    live = observe(claude(owner, parent, child), stream())
    assert live.receipt.coverage is Availability.COMPLETE
    store._settle_capture(session, live)
    before = store.public_receipts(session)

    # Same counts, different child bytes: not the evidence that settled the parent.
    rows = child_rows()
    rows[4]["timestamp"] = "2026-12-07T12:00:07Z"
    changed = lines(*rows)
    assert (
        settle_claude_child(
            store,
            session,
            worker,
            "child-launch",
            claude(worker, parent, changed),
            parent,
        )
        is None
    )
    assert store.status(session)[worker] == "pending-binding"
    assert (
        recover_claude_parent(
            store, session, owner, claude(owner, parent, changed), parent
        )
        is None
    )
    assert store.public_receipts(session) == before

    assert (
        settle_claude_child(
            store,
            session,
            worker,
            "child-launch",
            claude(worker, parent, child),
            parent,
        ).value
        == "inserted"
    )


def test_child_is_not_published_beside_a_partial_parent(tmp_path):
    from aitm_usage.effort.session_claude_child import settle_claude_child

    store, session, owner, worker, claude = _pair(tmp_path)
    parent, child = lines(*parent_rows()), lines(*child_rows())
    partial = observe(claude(owner, parent, b""), stream())
    assert partial.receipt.coverage is Availability.PARTIAL
    store._settle_capture(session, partial)
    assert (
        settle_claude_child(
            store,
            session,
            worker,
            "child-launch",
            claude(worker, parent, child),
            parent,
        )
        is None
    )
    assert store.status(session)[worker] == "pending-binding"


def test_dispatch_refuses_a_child_already_enrolled_elsewhere(tmp_path):
    from aitm_usage.effort.session_claude_child import expect_claude_child

    session, owner, worker = UUID(int=2), UUID(int=3), UUID(int=4)
    store = _session(tmp_path)
    remote = "https://example.invalid/planning.git"
    store.select(session, 468, remote)
    store.expect(session, worker, Role.WORKER, store.reference("launch", "c"))
    store.select(session, 467, remote)
    store.expect(session, owner, Role.ORCHESTRATOR, store.reference("launch", "p"))
    with pytest.raises(EffortError):
        expect_claude_child(store, session, worker, owner, "c")
    assert store.expected(session, worker).enrollment.story == 468


def test_every_retained_child_row_is_part_of_the_parent_proof():
    parent = lines(*parent_rows())
    rows = child_rows()
    moved = str(UUID(int=0x996))
    rows[3]["uuid"], rows[4]["parentUuid"] = moved, moved
    worker = adapter(parent, lines(*child_rows()), CHILD_ENROLLMENT)
    other = adapter(parent, lines(*rows), CHILD_ENROLLMENT)
    turn = worker.child_turn(PROMPT, AGENT)
    first = worker.recover_child(ExactReference(CHILD_ENROLLMENT, turn, parent))
    second = other.recover_child(ExactReference(CHILD_ENROLLMENT, turn, parent))
    assert first[0].receipt.tokens == second[0].receipt.tokens
    assert first[1] != second[1]


def test_generic_recovery_never_publishes_a_child(tmp_path):
    store, session, owner, worker, claude = _pair(tmp_path)
    parent, child = lines(*parent_rows()), lines(*child_rows())
    live = observe(claude(owner, parent, child), stream())
    store._settle_capture(session, live)
    before = store.public_receipts(session)
    child_adapter = claude(worker, parent, child)
    turn = child_adapter.child_turn(PROMPT, AGENT)
    assert exact_generic(child_adapter, turn, parent).gap is (
        CaptureGap.UNEXPECTED_HARNESS
    )
    store.bind(session, worker, store.reference("launch", "child-launch"), turn)
    assert store.recover(session, worker, child_adapter, parent).receipt is None
    assert store.public_receipts(session) == before


def exact_generic(claude, turn, evidence):
    return recover(
        claude,
        enrollment=claude.enrollment,
        expected_turn=turn,
        evidence=BytesIO(evidence),
    )


def test_an_unrelated_earlier_turn_does_not_block_child_recovery():
    earlier = [
        {
            **base(str(UUID(int=0x4A1)), None, "user", 0),
            "version": "2.1.330",
            "promptId": OTHER_PROMPT,
            "turnPromptId": OTHER_PROMPT,
        }
    ]
    rows = parent_rows()
    data = lines(rows[0], *earlier, *rows[1:])
    worker = adapter(data, lines(*child_rows()), CHILD_ENROLLMENT)
    observed = exact(worker, worker.child_turn(PROMPT, AGENT), data)
    assert observed.gap is None
    assert observed.receipt.coverage is Availability.COMPLETE


def test_generic_recovery_never_disputes_a_live_parent(tmp_path):
    from aitm_usage.effort.session_claude_child import settle_claude_child

    store, session, owner, worker, claude = _pair(tmp_path)
    parent, child = lines(*parent_rows()), lines(*child_rows())
    owner_adapter = claude(owner, parent, child)
    store._settle_capture(session, observe(owner_adapter, stream()))
    before = store.public_receipts(session)
    turn = owner_adapter.native_turn(PROMPT, surface="print")
    assert exact_generic(owner_adapter, turn, parent).gap is (
        CaptureGap.UNEXPECTED_HARNESS
    )
    assert store.recover(session, owner, owner_adapter, parent).receipt is None
    assert store.status(session)[owner] == "observed"
    assert store.public_receipts(session) == before
    assert (
        settle_claude_child(
            store,
            session,
            worker,
            "child-launch",
            claude(worker, parent, child),
            parent,
        ).value
        == "inserted"
    )


def test_child_is_not_published_beside_a_disputed_parent(tmp_path):
    from aitm_usage.effort.session_claude_child import settle_claude_child

    store, session, owner, worker, claude = _pair(tmp_path)
    parent, child = lines(*parent_rows()), lines(*child_rows())
    owner_adapter = claude(owner, parent, child)
    live = observe(owner_adapter, stream())
    store._settle_capture(session, live)
    # A conflicting first revision of the same observation disputes it.
    conflicting = replace(live.receipt, source_sha256="0" * 64)
    assert store.accept(session, conflicting).value == "conflicted"
    states, _ = store.coverage_snapshot([session], 467)
    assert states[owner] == "disputed"
    assert (
        settle_claude_child(
            store,
            session,
            worker,
            "child-launch",
            claude(worker, parent, child),
            parent,
        )
        is None
    )
    assert store.status(session)[worker] == "pending-binding"


def test_a_malformed_claim_in_another_turn_does_not_block_the_child():
    rows = other_turn(agent=AGENT)
    rows[-1]["toolUseResult"]["agentId"] = ["not", "a", "name"]
    data = lines(*parent_rows(), *rows)
    worker = adapter(data, lines(*child_rows()), CHILD_ENROLLMENT)
    observed = exact(worker, worker.child_turn(PROMPT, AGENT), data)
    assert observed.receipt.coverage is Availability.COMPLETE


def test_open_child_is_keyword_only():
    # Existing positional callers keep their byte limit.
    claude = ClaudeAdapter(
        CHILD_ENROLLMENT, ref("account", "fixture"), ref, SESSION, None, 131072
    )
    assert claude.max_bytes == 131072
    assert claude.open_child is None


SECOND_PROMPT = str(UUID(int=0x4B0))


def second_turn(agent="a0second", *, status="completed"):
    """A later turn of the session with its own foreground Agent child."""
    root, call, result = (str(UUID(int=0x4B1 + i)) for i in range(3))
    tool = "toolu_second_turn"
    return [
        {
            **base(root, FINAL, "user", 30),
            "promptId": SECOND_PROMPT,
            "turnPromptId": SECOND_PROMPT,
        },
        answer(
            call,
            root,
            "req_second_call",
            "msg_second_call",
            PARENT_CALL,
            "tool_use",
            31,
            content=[{**agent_call(), "id": tool}],
        ),
        {
            **base(result, call, "user", 38),
            "promptId": SECOND_PROMPT,
            "sourceToolAssistantUUID": call,
            "message": {
                "role": "user",
                "content": [{"type": "tool_result", "tool_use_id": tool}],
            },
            "toolUseResult": {"status": status, "agentId": agent, "usage": CHILD_DONE},
        },
    ]


def second_child(*, shared=False):
    """The child file of ``second_turn``, under its own prompt.

    With ``shared`` it reuses the first child's request and message ids.
    """
    rows = child_rows(agent="a0second")
    for row in rows:
        if "promptId" in row:
            row["promptId"] = SECOND_PROMPT
        if "requestId" in row and not shared:
            row["requestId"] += "_second"
            row["message"]["id"] += "_second"
    return rows


def multi(parent, files, enrollment=CHILD_ENROLLMENT):
    def open_child(session, agent):
        if agent not in files:
            raise FileNotFoundError(agent)
        return BytesIO(files[agent])

    return ClaudeAdapter(
        enrollment,
        ref("account", "fixture"),
        ref,
        SESSION,
        open_transcript=lambda _: BytesIO(parent),
        open_child=open_child,
        scope=UsageScope.BOUNDED,
    )


def test_two_children_sharing_native_requests_are_refused():
    data = lines(*parent_rows(), *second_turn())
    duplicate = lines(*child_rows(agent="a0second"))
    worker = multi(data, {AGENT: lines(*child_rows()), "a0second": duplicate})
    assert exact(worker, worker.child_turn(PROMPT, AGENT), data).gap is (
        CaptureGap.WRONG_TURN
    )
    assert exact(worker, worker.child_turn(SECOND_PROMPT, "a0second"), data).gap is (
        CaptureGap.WRONG_TURN
    )
    # A later child under its own prompt recovers when its earlier sibling
    # is readable and disjoint, and refuses when they share request ids.
    later = lines(*second_child())
    files = {AGENT: lines(*child_rows()), "a0second": later}
    both = multi(data, files)
    turn = both.child_turn(SECOND_PROMPT, "a0second")
    assert exact(both, turn, data).receipt.coverage is Availability.COMPLETE
    shared = multi(data, {**files, "a0second": lines(*second_child(shared=True))})
    assert exact(shared, turn, data).gap is CaptureGap.WRONG_TURN
    # An unreadable earlier sibling cannot be shown disjoint, so it stays a gap.
    unread = multi(data, {"a0second": later})
    assert exact(unread, turn, data).gap is CaptureGap.MISSING


def test_an_unread_later_child_does_not_block_an_earlier_pair():
    # The earlier pair settled before the later child existed, so the later
    # child was never part of its proof (#1055).
    data = lines(*parent_rows(), *second_turn())
    worker = multi(data, {AGENT: lines(*child_rows())})
    observed = exact(worker, worker.child_turn(PROMPT, AGENT), data)
    assert observed.receipt.coverage is Availability.COMPLETE
    assert observed.receipt.tokens == CHILD_TOKENS
    parent = exact(worker, worker.native_turn(PROMPT, surface="print"), data)
    assert parent.receipt is not None
    # Readable later evidence is still compared, so a duplicate refuses.
    duplicate = lines(*second_child(shared=True))
    both = multi(data, {AGENT: lines(*child_rows()), "a0second": duplicate})
    assert exact(both, both.child_turn(PROMPT, AGENT), data).gap is (
        CaptureGap.WRONG_TURN
    )


def test_an_ambiguous_unrelated_agent_does_not_block_the_child():
    first, second = other_turn(agent="a0other"), second_turn("a0other")
    data = lines(*parent_rows(), *first, *second)
    other = child_rows(agent="a0other")
    for row in other:
        if "requestId" in row:
            row["requestId"] += "_other"
            row["message"]["id"] += "_other"
    files = {AGENT: lines(*child_rows()), "a0other": lines(*other)}
    worker = multi(data, files)
    observed = exact(worker, worker.child_turn(PROMPT, AGENT), data)
    assert observed.receipt.coverage is Availability.COMPLETE
    # Both claims are in later turns, so an unread copy no longer blocks it.
    del files["a0other"]
    observed = exact(worker, worker.child_turn(PROMPT, AGENT), data)
    assert observed.receipt.coverage is Availability.COMPLETE


def test_a_failed_unread_agent_elsewhere_does_not_block_the_child():
    data = lines(*parent_rows(), *second_turn("a0failed", status="failed"))
    worker = multi(data, {AGENT: lines(*child_rows())})
    observed = exact(worker, worker.child_turn(PROMPT, AGENT), data)
    assert observed.receipt.coverage is Availability.COMPLETE


def test_a_published_child_later_made_ambiguous_still_blocks_reuse():
    claim = other_turn(agent=AGENT)
    data = lines(*parent_rows(), *claim, *second_turn())
    files = {
        AGENT: lines(*child_rows()),
        "a0second": lines(*child_rows(agent="a0second")),
    }
    worker = multi(data, files)
    assert exact(worker, worker.child_turn(SECOND_PROMPT, "a0second"), data).gap is (
        CaptureGap.WRONG_TURN
    )


def test_an_agent_result_row_without_any_result_block_never_disputes(tmp_path):
    store, session, owner, worker, claude = _pair(tmp_path)
    parent, child = lines(*parent_rows()), lines(*child_rows())
    store._settle_capture(session, observe(claude(owner, parent, child), stream()))
    before = store.public_receipts(session)
    rows = parent_rows()
    rows[2]["message"]["content"] = []
    rows[4]["message"]["content"] = []
    broken = lines(*rows)
    assert store.recover(
        session, owner, claude(owner, broken, child), broken
    ).receipt is (None)
    states, _ = store.coverage_snapshot([session], 467)
    assert states[owner] == "observed"
    assert store.public_receipts(session) == before


def test_an_agent_result_without_its_call_never_disputes_the_parent(tmp_path):
    store, session, owner, worker, claude = _pair(tmp_path)
    parent, child = lines(*parent_rows()), lines(*child_rows())
    store._settle_capture(session, observe(claude(owner, parent, child), stream()))
    before = store.public_receipts(session)
    rows = parent_rows()
    rows[2]["message"]["content"] = []
    orphaned = lines(*rows)
    owner_adapter = claude(owner, orphaned, child)
    assert store.recover(session, owner, owner_adapter, orphaned).receipt is None
    states, _ = store.coverage_snapshot([session], 467)
    assert states[owner] == "observed"
    assert store.public_receipts(session) == before


def test_parent_replay_never_races_ahead_of_live_settlement(tmp_path):
    from aitm_usage.effort.session_claude_child import (
        recover_claude_parent,
        settle_claude_child,
    )

    store, session, owner, worker, claude = _pair(tmp_path)
    parent, child = lines(*parent_rows()), lines(*child_rows())
    # Bound but not yet settled, as between run_owned's bind and accept.
    assert (
        recover_claude_parent(
            store, session, owner, claude(owner, parent, child), parent
        )
        is None
    )
    assert not store.public_receipts(session)
    store._settle_capture(session, observe(claude(owner, parent, child), stream()))
    states, _ = store.coverage_snapshot([session], 467)
    assert states[owner] == "observed"
    assert (
        settle_claude_child(
            store,
            session,
            worker,
            "child-launch",
            claude(worker, parent, child),
            parent,
        ).value
        == "inserted"
    )


@pytest.mark.parametrize("variant", ["missing-uuid", "unrooted"])
def test_an_unlinked_agent_result_still_marks_the_turn(tmp_path, variant):
    store, session, owner, worker, claude = _pair(tmp_path)
    parent, child = lines(*parent_rows()), lines(*child_rows())
    store._settle_capture(session, observe(claude(owner, parent, child), stream()))
    before = store.public_receipts(session)
    rows = parent_rows()
    rows[2]["message"]["content"] = []
    rows[4]["message"]["content"] = []
    rows[5]["parentUuid"] = rows[2]["uuid"]
    if variant == "missing-uuid":
        del rows[4]["uuid"]
    else:
        rows[4]["parentUuid"] = None
    broken = lines(*rows)
    assert store.recover(
        session, owner, claude(owner, broken, child), broken
    ).receipt is (None)
    states, _ = store.coverage_snapshot([session], 467)
    assert states[owner] == "observed"
    assert store.public_receipts(session) == before


def test_a_later_parent_reusing_a_child_request_is_refused():
    names = {"request": "req_child_done", "message": "msg_child_done"}
    data = lines(*parent_rows(), *other_turn(**names))
    owner = adapter(data, lines(*child_rows()))
    later = owner.native_turn(OTHER_PROMPT, surface="print")
    assert exact_generic(owner, later, data).gap is CaptureGap.WRONG_TURN
    assert exact(owner, later, data).gap is CaptureGap.WRONG_TURN
    # Without the child's evidence the reuse cannot be ruled out either.
    unread = adapter(data, None)
    assert exact_generic(unread, later, data).receipt is None


def _unlinked_rows():
    rows = parent_rows()
    rows[2]["message"]["content"] = []
    rows[4]["message"]["content"] = []
    del rows[4]["uuid"]
    del rows[4]["promptId"]
    rows[5]["parentUuid"] = rows[2]["uuid"]
    return rows


def test_an_agent_result_linked_only_by_ancestry_still_marks_the_turn(tmp_path):
    store, session, owner, worker, claude = _pair(tmp_path)
    parent, child = lines(*parent_rows()), lines(*child_rows())
    store._settle_capture(session, observe(claude(owner, parent, child), stream()))
    before = store.public_receipts(session)
    broken = lines(*_unlinked_rows())
    assert store.recover(
        session, owner, claude(owner, broken, child), broken
    ).receipt is (None)
    states, _ = store.coverage_snapshot([session], 467)
    assert states[owner] == "observed"
    assert store.public_receipts(session) == before


def test_supervised_replay_refuses_unresolved_agent_evidence(tmp_path):
    from aitm_usage.effort.session_claude_child import recover_claude_parent

    store, session, owner, worker, claude = _pair(tmp_path)
    child = lines(*child_rows())
    rows = _unlinked_rows()
    rows[4]["promptId"] = PROMPT
    broken = lines(*rows)
    assert (
        recover_claude_parent(
            store, session, owner, claude(owner, broken, child), broken
        )
        is None
    )
    assert not store.public_receipts(session)
    parent = lines(*parent_rows())
    store._settle_capture(session, observe(claude(owner, parent, child), stream()))
    states, _ = store.coverage_snapshot([session], 467)
    assert states[owner] == "observed"


def test_a_later_parent_sees_an_earlier_claim_without_its_own_uuid():
    rows = parent_rows()
    del rows[4]["uuid"]
    del rows[4]["promptId"]
    names = {"request": "req_child_done", "message": "msg_child_done"}
    data = lines(*rows, *other_turn(**names))
    owner = adapter(data, lines(*child_rows()))
    later = owner.native_turn(OTHER_PROMPT, surface="print")
    assert exact_generic(owner, later, data).gap is CaptureGap.WRONG_TURN


def test_a_later_parent_claiming_the_same_agent_cannot_recount_its_requests():
    second = second_turn(AGENT)
    second[1]["requestId"] = "req_child_read"
    second[1]["message"]["id"] = "msg_child_read"
    second.append(
        {
            **answer(
                str(UUID(int=0x4C0)),
                second[2]["uuid"],
                "req_second_final",
                "msg_second_final",
                PARENT_FINAL,
                "end_turn",
                39,
            ),
        }
    )
    data = lines(*parent_rows(), *second)
    owner = multi(data, {AGENT: lines(*child_rows())}, OWNER_ENROLLMENT)
    later = owner.native_turn(SECOND_PROMPT, surface="print")
    assert exact(owner, later, data).gap is CaptureGap.WRONG_TURN


def test_a_parent_interrupted_after_its_child_replays_without_dispute(tmp_path):
    from aitm_usage.effort.session_claude_child import (
        recover_claude_parent,
        settle_claude_child,
    )

    store, session, owner, worker, claude = _pair(tmp_path)
    rows = parent_rows()
    rows[5] = {
        **base(FINAL, RESULT, "user", 9),
        "promptId": PROMPT,
        "message": {
            "role": "user",
            "content": [{"type": "text", "text": "[Request interrupted by user]"}],
        },
    }
    parent, child = lines(*rows), lines(*child_rows())
    events = stream().splitlines(keepends=True)
    result = json.loads(events[-1])
    result.update(
        terminal_reason="aborted_streaming",
        model_usage_since_last_result={
            MODEL: {
                "inputTokens": 6,
                "outputTokens": 263,
                "cacheReadInputTokens": 32563,
                "cacheCreationInputTokens": 78231,
                "cacheCreationEphemeral5mInputTokens": 36442,
                "cacheCreationEphemeral1hInputTokens": 41789,
                "thinkingTokens": 0,
            }
        },
    )
    # The interrupted parent never streams its final answer.
    interrupted = b"".join(events[:-2]) + lines(result)
    live = observe(claude(owner, parent, child), interrupted)
    assert live.outcome is Outcome.INTERRUPTED
    assert live.receipt.coverage is Availability.PARTIAL
    store._settle_capture(session, live)
    before = store.public_receipts(session)
    assert (
        recover_claude_parent(
            store, session, owner, claude(owner, parent, child), parent
        )
        is Disposition.REPLAYED
    )
    states, _ = store.coverage_snapshot([session], 467)
    assert states[owner] == "observed"
    assert store.public_receipts(session) == before
    # The child never settles beside a parent that did not complete.
    assert (
        settle_claude_child(
            store,
            session,
            worker,
            "child-launch",
            claude(worker, parent, child),
            parent,
        )
        is None
    )


def test_a_replay_under_another_scope_never_disputes_the_pair(tmp_path):
    from aitm_usage.effort.session_claude_child import (
        recover_claude_parent,
        settle_claude_child,
    )

    store, session, owner, worker, claude = _pair(tmp_path)
    parent, child = lines(*parent_rows()), lines(*child_rows())
    store._settle_capture(session, observe(claude(owner, parent, child), stream()))
    before = store.public_receipts(session)

    def settle(scope):
        adapter = claude(worker, parent, child, scope)
        return settle_claude_child(
            store, session, worker, "child-launch", adapter, parent
        )

    # The child keeps the scope its parent settled under (#1055).
    with pytest.raises(EffortError, match="scope"):
        settle(UsageScope.UNKNOWN)
    assert store.status(session)[worker] == "pending-binding"
    assert store.public_receipts(session) == before
    assert settle(UsageScope.BOUNDED) is Disposition.INSERTED
    settled = store.public_receipts(session)

    with pytest.raises(EffortError, match="scope"):
        settle(UsageScope.UNKNOWN)
    unknown = claude(owner, parent, child, UsageScope.UNKNOWN)
    with pytest.raises(EffortError, match="scope"):
        recover_claude_parent(store, session, owner, unknown, parent)
    assert store.public_receipts(session) == settled
    assert store.status(session)[worker] == "observed"
    assert store.status(session)[owner] == "observed"
    assert settle(UsageScope.BOUNDED) is Disposition.REPLAYED


@pytest.mark.parametrize("variant", ["smaller", "model"])
def test_a_partial_parent_above_the_aggregate_is_refused(variant):
    # Without the child file, the parent's own requests must still fit in
    # the reported aggregate for every model (#1055).
    reported = aggregate()
    if variant == "smaller":
        reported[MODEL]["outputTokens"] = 100
    else:
        reported = {"claude-other-model": reported[MODEL]}
    owner = adapter(lines(*parent_rows()), None)
    observed = observe(owner, stream(model_usage=reported))
    assert observed.receipt is None
    assert observed.gap is CaptureGap.MALFORMED
    # The reported aggregate itself still yields a partial parent.
    partial = observe(owner, stream())
    assert partial.receipt.coverage is Availability.PARTIAL
    assert partial.receipt.tokens == PARENT_TOKENS


def test_a_child_settled_before_the_scope_pin_replays_under_its_own_scope(
    tmp_path, monkeypatch
):
    from aitm_usage.effort import session_claude_child
    from aitm_usage.effort.session_claude_child import settle_claude_child

    store, session, owner, worker, claude = _pair(tmp_path)
    parent, child = lines(*parent_rows()), lines(*child_rows())
    store._settle_capture(session, observe(claude(owner, parent, child), stream()))

    def settle(scope):
        adapter = claude(worker, parent, child, scope)
        return settle_claude_child(
            store, session, worker, "child-launch", adapter, parent
        )

    # Before #1055 a child could settle under another scope than its parent.
    with monkeypatch.context() as patched:
        patched.setattr(session_claude_child, "_same_scope", lambda *_: None)
        assert settle(UsageScope.INCLUSIVE) is Disposition.INSERTED
    settled = store.public_receipts(session)

    assert settle(UsageScope.INCLUSIVE) is Disposition.REPLAYED
    with pytest.raises(EffortError, match="scope"):
        settle(UsageScope.BOUNDED)
    assert store.public_receipts(session) == settled
    assert store.status(session)[worker] == "observed"

import io
import json
from dataclasses import replace
from hashlib import sha256
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, call
from uuid import UUID

import pytest

from aitm_usage.effort import Enrollment, Outcome, Role, UsageScope
from aitm_usage.effort.capture import CaptureGap
from aitm_usage.effort.session_codex import (
    codex_child_parent_turn,
    parse_codex_hook,
    recover_codex_desktop,
)
from aitm_usage.types import Availability, SourceRef


def uid(value):
    return str(UUID(int=value))


SESSION, TURN, CHILD, CHILD_TURN, OTHER = map(uid, range(1, 6))
BUILD = "0.171.0-alpha.13.2"
MODEL = "gpt-6.2-sol"
ENROLLMENT = Enrollment(
    UUID(int=10), UUID(int=11), UUID(int=12), Role.ORCHESTRATOR, 457
)
WORKER = Enrollment(
    UUID(int=10),
    UUID(int=11),
    UUID(int=13),
    Role.WORKER,
    457,
    parent_attempt_id=ENROLLMENT.attempt_id,
)


def ref(namespace, text):
    digest = sha256(f"{namespace}:{text}".encode()).hexdigest()
    return SourceRef(f"hmac-sha256:{digest}:{'0' * 64}")


def event(kind, **payload):
    return {
        "type": "event_msg",
        "timestamp": "2026-11-25T18:01:00Z",
        "payload": {"type": kind, **payload},
    }


def frame(kind, **payload):
    return {"type": kind, "timestamp": "2026-11-25T18:00:00Z", "payload": payload}


def metadata(thread=SESSION, parent=None, *, root_source="user"):
    source = (
        "vscode"
        if parent is None
        else {"subagent": {"thread_spawn": {"parent_thread_id": parent, "depth": 1}}}
    )
    return frame(
        "session_meta",
        id=thread,
        session_id=thread if parent is None else parent,
        source=source,
        thread_source=root_source if parent is None else "subagent",
        cli_version=BUILD,
        originator="Codex Desktop",
    )


def tokens(multiplier):
    return {
        "input_tokens": 19 * multiplier,
        "cached_input_tokens": 12 * multiplier,
        "cache_write_input_tokens": 0,
        "output_tokens": 4 * multiplier,
        "reasoning_output_tokens": multiplier,
        "total_tokens": 23 * multiplier,
    }


def turn(
    id=TURN,
    thread=SESSION,
    parent=SESSION,
    root=None,
    *,
    terminal="task_complete",
    trigger="composer",
    parent_turn=None,
):
    root_id = root or id
    identity = {"turn_id": id, "root_turn_id": root_id}
    attribution = dict(
        identity, parent_turn_id=parent_turn or root, turn_trigger=trigger
    )
    start = event("task_started", **identity, turn_attribution=attribution)
    start["timestamp"] = "2026-11-25T18:00:00Z"
    first = frame(
        "token_usage_record",
        **identity,
        session_id=parent,
        thread_id=thread,
        response_id="private-response-01",
        usage=tokens(1),
        turn_token_usage=tokens(1),
        thread_token_usage=tokens(70),
    )
    duplicate_counter = event(
        "token_count",
        info={"last_token_usage": tokens(1), "total_token_usage": tokens(1)},
    )
    second = frame(
        "token_usage_record",
        **identity,
        session_id=parent,
        thread_id=thread,
        response_id="private-response-02",
        usage=tokens(1),
        turn_token_usage=tokens(2),
        thread_token_usage=tokens(71),
    )
    start_and_usage = [
        start,
        frame("turn_context", **identity, model=MODEL),
        first,
        duplicate_counter,
        second,
    ]
    return start_and_usage + ([] if terminal is None else [event(terminal, **identity)])


def transcript_bytes(rows):
    return b"".join(json.dumps(row).encode() + b"\n" for row in rows)


class MemoryTranscript:
    """An authorized exact file backed by a bounded reader over retained bytes."""

    def __init__(self, *rows, trailing=b""):
        self.data = transcript_bytes(rows) + trailing

    def is_absolute(self):
        return True

    def open(self, mode):
        assert mode == "rb"
        return io.BytesIO(self.data)


def recover(path, **kwargs):
    options = dict(
        enrollment=ENROLLMENT,
        account=ref("account", "fixture"),
        pseudonymize=ref,
        session_id=SESSION,
        turn_id=TURN,
        path=path,
    )
    return recover_codex_desktop(**(options | kwargs))


def test_hook_extracts_exact_private_binding_without_retaining_payload():
    secret = "a-private-prompt"
    exact = str(Path.cwd() / "private-exact.jsonl")
    parent = str(Path.cwd() / "private-parent.jsonl")
    raw = json.dumps(
        {
            "hook_event_name": "SubagentStop",
            "session_id": SESSION,
            "turn_id": TURN,
            "agent_id": CHILD,
            "agent_transcript_path": exact,
            "transcript_path": parent,
            "model": MODEL,
            "last_assistant_message": secret,
        }
    ).encode()
    hook = parse_codex_hook(raw)
    assert (hook.event, hook.session_id, hook.turn_id, hook.agent_id) == (
        "SubagentStop",
        SESSION,
        TURN,
        CHILD,
    )
    assert hook.transcript_path == exact
    assert secret not in repr(hook) and "private" not in repr(hook)
    with pytest.raises(ValueError, match="Invalid"):
        parse_codex_hook(raw.replace(b'"turn_id":', b'"turn_id":null,"turn_id":'))
    with pytest.raises(ValueError, match="Invalid"):
        parse_codex_hook(raw.replace(CHILD.encode(), b"unconfirmed-path"))


def test_subagent_start_and_stop_expose_the_same_child_path():
    owner = str(Path.cwd() / "private-owner.jsonl")
    child = str(Path.cwd() / "private-child.jsonl")
    common = {"session_id": SESSION, "turn_id": CHILD_TURN, "agent_id": CHILD}
    start = dict(common, hook_event_name="SubagentStart", transcript_path=child)
    stop = dict(
        common,
        hook_event_name="SubagentStop",
        transcript_path=owner,
        agent_transcript_path=child,
    )
    assert parse_codex_hook(json.dumps(start).encode()).transcript_path == child
    assert parse_codex_hook(json.dumps(stop).encode()).transcript_path == child


def test_exact_bound_owner_uses_request_evidence_and_counts_only_once():
    capture = recover(MemoryTranscript(metadata(), *turn()))
    receipt = capture.observation.receipt
    assert receipt.coverage == Availability.COMPLETE
    assert receipt.turn.surface == "desktop"
    assert receipt.scope == UsageScope.BOUNDED
    assert receipt.tokens.total_tokens == 46
    assert receipt.started_at < receipt.ended_at
    assert capture.model == MODEL
    assert [request.tokens.total_tokens for request in capture.requests] == [23, 23]
    assert "private-response" not in receipt.to_json()


def test_forked_child_discards_copied_parent_and_binds_exact_dispatch():
    path = MemoryTranscript(
        metadata(CHILD, SESSION),
        metadata(),
        *turn(),
        *turn(CHILD_TURN, CHILD, SESSION, TURN),
    )
    capture = recover(
        path,
        enrollment=WORKER,
        session_id=CHILD,
        turn_id=None,
        parent_session_id=SESSION,
        parent_turn_id=TURN,
    )
    receipt = capture.observation.receipt
    assert receipt.tokens.total_tokens == 46
    assert receipt.turn.surface == "desktop-subagent"
    assert receipt.turn.session == ref("codex-session", CHILD)
    assert receipt.turn.turn == ref("codex-turn", f"{CHILD}:{CHILD_TURN}")
    assert not recover(
        path,
        enrollment=WORKER,
        session_id=CHILD,
        turn_id=CHILD_TURN,
        parent_session_id=SESSION,
        parent_turn_id=OTHER,
    ).observation.receipt
    assert not recover(
        path,
        enrollment=WORKER,
        session_id=CHILD,
        turn_id=TURN,
        parent_session_id=SESSION,
        parent_turn_id=TURN,
    ).observation.receipt


def test_missing_terminal_is_pending_and_trailing_fragment_is_ignored():
    path = MemoryTranscript(metadata(), *turn(terminal=None), trailing=b'{"type":')
    result = recover(path).observation
    assert result.gap == CaptureGap.MISSING
    assert result.receipt is None


def test_interruption_keeps_observed_usage_as_partial():
    obs = recover(
        MemoryTranscript(metadata(), *turn(terminal="turn_aborted"))
    ).observation
    assert obs.outcome == Outcome.INTERRUPTED
    assert obs.receipt.coverage == Availability.PARTIAL
    assert obs.receipt.tokens.total_tokens == 46


def test_refuses_unsound_usage_and_wrong_exact_file():
    corrupt = turn()
    corrupt[-2]["payload"]["turn_token_usage"] = tokens(3)
    obs = recover(MemoryTranscript(metadata(), *corrupt)).observation
    assert obs.gap == CaptureGap.MALFORMED
    assert not obs.receipt
    obs = recover(MemoryTranscript(metadata(), *turn()), session_id=OTHER).observation
    assert obs.gap == CaptureGap.WRONG_TURN
    assert not obs.receipt
    obs = recover(MemoryTranscript(metadata(), *turn()), max_bytes=128).observation
    assert obs.gap == CaptureGap.EVIDENCE_LIMIT
    assert not obs.receipt


def test_refuses_ambiguous_child_history_without_explicit_turn():
    path = MemoryTranscript(
        metadata(CHILD, SESSION),
        metadata(),
        *turn(),
        *turn(CHILD_TURN, CHILD, SESSION, TURN),
        *turn(OTHER, CHILD, SESSION, TURN),
    )
    obs = recover(
        path,
        enrollment=WORKER,
        session_id=CHILD,
        turn_id=None,
        parent_session_id=SESSION,
        parent_turn_id=TURN,
    ).observation
    assert obs.gap == CaptureGap.WRONG_TURN
    assert not obs.receipt


def test_exact_child_parent_turn_is_available_before_completion():
    from aitm_usage.effort.session_codex import codex_child_parent_turn

    path = MemoryTranscript(
        metadata(CHILD, SESSION),
        metadata(),
        *turn(),
        turn(CHILD_TURN, CHILD, SESSION, TURN)[0],
    )
    args = dict(
        path=path, session_id=CHILD, turn_id=CHILD_TURN, parent_session_id=SESSION
    )
    assert codex_child_parent_turn(**args) == TURN
    assert codex_child_parent_turn(**(args | {"turn_id": OTHER})) is None
    with pytest.raises(ValueError, match="invalid"):
        codex_child_parent_turn(**(args | {"parent_session_id": OTHER}))
    with pytest.raises(ValueError, match="invalid"):
        codex_child_parent_turn(**(args | {"turn_id": TURN}))


def current_child_transcript(
    *,
    root=TURN,
    copied_owner=SESSION,
    copied_context_root=TURN,
    depth=1,
    metered=True,
    terminal_kind="task_complete",
    duplicate_usage=False,
):
    child = metadata(CHILD, SESSION)
    child["payload"]["cli_version"] = "0.174.0-alpha.17"
    child["payload"]["source"]["subagent"]["thread_spawn"]["depth"] = depth
    copied = metadata(copied_owner)
    prefix = turn(terminal="turn_aborted")
    prefix[1]["payload"]["root_turn_id"] = copied_context_root
    start, context, usage, mirror, _, terminal = turn(
        CHILD_TURN, CHILD, SESSION, root, parent_turn=TURN
    )
    counts = {
        "input_tokens": 67039,
        "cached_input_tokens": 66176,
        "cache_write_input_tokens": 0,
        "output_tokens": 13,
        "reasoning_output_tokens": 0,
        "total_tokens": 67052,
    }
    for key in ("usage", "turn_token_usage", "thread_token_usage"):
        usage["payload"][key] = counts
    mirror["payload"]["info"] = {
        "last_token_usage": counts,
        "total_token_usage": counts,
    }
    own = [start, context]
    if metered:
        own.append(usage)
    if duplicate_usage:
        own.append(usage)
    own.append(mirror)
    if terminal_kind is not None:
        terminal["payload"]["type"] = terminal_kind
        own.append(terminal)
    return MemoryTranscript(child, copied, prefix[0], prefix[1], prefix[-1], *own)


def recover_current_child(path, **kwargs):
    options = {
        "enrollment": WORKER,
        "session_id": CHILD,
        "turn_id": CHILD_TURN,
        "parent_session_id": SESSION,
        "parent_turn_id": TURN,
        "expected_root_turn_id": TURN,
    }
    return recover(path, **(options | kwargs))


def test_current_desktop_child_requires_exact_dispatch_root_and_keeps_native_version():
    path = current_child_transcript()
    result = recover_current_child(path)
    receipt = result.observation.receipt
    assert receipt is not None
    assert receipt.turn.version == "0.174.0-alpha.17"
    assert receipt.turn.surface == "desktop-subagent"
    assert receipt.tokens.total_tokens == 67052
    assert len(result.requests) == 1
    assert result.observation.gap is None
    assert (
        codex_child_parent_turn(
            path=path,
            session_id=CHILD,
            turn_id=CHILD_TURN,
            parent_session_id=SESSION,
            expected_root_turn_id=TURN,
        )
        == TURN
    )
    assert (
        recover_current_child(path, expected_root_turn_id=None).observation.receipt
        is None
    )


@pytest.mark.parametrize(
    "changes",
    [
        {"root": OTHER},
        {"copied_owner": OTHER},
        {"copied_context_root": OTHER},
        {"depth": 2},
    ],
    ids=["wrong-root", "wrong-copied-owner", "wrong-copied-context", "nested-child"],
)
def test_current_desktop_child_holds_unproven_root_or_copied_ancestry(changes):
    path = current_child_transcript(**changes)
    result = recover_current_child(path).observation
    assert result.receipt is None
    assert result.gap is CaptureGap.WRONG_TURN
    with pytest.raises(ValueError, match="invalid"):
        codex_child_parent_turn(
            path=path,
            session_id=CHILD,
            turn_id=CHILD_TURN,
            parent_session_id=SESSION,
            expected_root_turn_id=TURN,
        )


def test_current_desktop_child_legacy_mirror_without_native_usage_is_missing():
    result = recover_current_child(current_child_transcript(metered=False))
    assert result.requests == ()
    assert result.observation.gap is CaptureGap.MISSING
    assert result.observation.receipt.coverage is Availability.UNKNOWN


@pytest.mark.parametrize(
    "changes", [{"duplicate_usage": True}, {"terminal_kind": None}]
)
def test_current_desktop_child_requires_unique_usage_and_complete_terminal(changes):
    result = recover_current_child(current_child_transcript(**changes)).observation
    assert result.receipt is None


def test_current_desktop_child_interruption_preserves_partial_native_usage():
    result = recover_current_child(
        current_child_transcript(terminal_kind="turn_aborted")
    )
    assert result.observation.outcome is Outcome.INTERRUPTED
    assert result.observation.receipt.coverage is Availability.PARTIAL
    assert result.observation.receipt.tokens.total_tokens == 67052


def test_cli_callbacks_keep_dispatch_story_and_can_replay_after_restart(monkeypatch):
    import sys

    from aitm_usage.effort import session_cli
    from aitm_usage.effort.cli import main

    root = Path("/fixture-rollouts")
    database = root / "effort.db"
    project, session = UUID(int=31), UUID(int=32)
    owner_path, child_path = root / "owner.jsonl", root / "child.jsonl"

    class Rollout(MemoryTranscript):
        def __init__(self, path, *rows):
            super().__init__(*rows)
            self.path = path
            self.available = True

        def __str__(self):
            return str(self.path)

    owner_rollout = Rollout(
        owner_path,
        metadata(root_source="agent_created_thread"),
        *turn(root=OTHER, trigger="app_tool_send_message"),
    )
    child_rollout = Rollout(
        child_path,
        metadata(CHILD, SESSION),
        metadata(root_source="agent_created_thread"),
        *turn(root=OTHER, trigger="app_tool_send_message"),
        *turn(
            CHILD_TURN,
            CHILD,
            SESSION,
            OTHER,
            trigger="app_tool_send_message",
            parent_turn=TURN,
        ),
    )
    paths = {str(owner_path): owner_rollout, str(child_path): child_rollout}

    def resolve(rollout_root, path):
        assert rollout_root == root
        return paths[path]

    monkeypatch.setattr(
        session_cli,
        "CODEX_CALLBACK_FILES",
        SimpleNamespace(resolve=resolve, available=lambda path: path.available),
    )

    def reference(namespace, text):
        digest = sha256(f"{namespace}:{text}".encode()).hexdigest()
        return SourceRef(f"hmac-sha256:{'0' * 64}:{digest}")

    selected = 457
    enrollments, retained = {}, {}
    expected_opens = []
    attach = Mock()
    accept = Mock()
    bind = Mock()

    def expect(run, attempt, role, launch, *, defer_story):
        assert run == session and defer_story == (role is Role.WORKER)
        story = None if defer_story else selected
        enrollments[attempt] = Enrollment(project, session, attempt, role, story)

    def expected(run, attempt):
        assert run == session
        return SimpleNamespace(enrollment=enrollments[attempt])

    def attach_parent(run, child, parent):
        attach(run, child, parent)
        owner = enrollments[parent]
        enrollments[child] = replace(
            enrollments[child], story=owner.story, parent_attempt_id=owner.attempt_id
        )

    def retain(run, attempt, raw):
        assert run == session
        assert retained.setdefault(attempt, raw.encode()) == raw.encode()

    def open_store(path, project_id):
        assert (path, project_id) == (database, project)
        adapter = SimpleNamespace(
            reference=reference,
            expect=expect,
            expected=expected,
            attach_parent=attach_parent,
            retain_codex_callback=retain,
            codex_callback=lambda run, attempt: retained[attempt],
            bind=bind,
            accept=accept,
        )
        expected_opens.append(adapter)
        return adapter

    monkeypatch.setattr(session_cli, "SessionStore", open_store)
    args = [
        "--database",
        str(database),
        "--project",
        str(project),
        "session-codex-hook",
        str(session),
        SESSION,
        "configured",
        str(root),
    ]

    def hook(name, *, child=False, path=None):
        event = {
            "hook_event_name": name,
            "session_id": SESSION,
            "turn_id": CHILD_TURN if child else TURN,
        }
        if child:
            event.update(agent_id=CHILD)
        if path is not None:
            event["agent_transcript_path" if child else "transcript_path"] = str(path)
        monkeypatch.setattr(
            sys, "stdin", SimpleNamespace(buffer=io.BytesIO(json.dumps(event).encode()))
        )
        return main(args)

    assert hook("UserPromptSubmit") == 0
    selected = 458
    assert hook("SubagentStart", child=True) == 0
    owner, child = enrollments
    assert (enrollments[owner].story, enrollments[child].story) == (457, None)
    child_rollout.available = False
    assert hook("SubagentStop", child=True, path=child_path) == 3
    assert child in retained
    accept.assert_not_called()
    child_rollout.available = True
    assert main(args + ["--retry", str(child)]) == 0
    assert hook("Stop", path=owner_path) == 0
    assert hook("Stop", path=owner_path) == 0
    assert len(expected_opens) == 6
    attach.assert_called_once_with(session, child, owner)
    assert enrollments[child].story == 457
    first, second, duplicate = [entry.args for entry in accept.call_args_list]
    assert duplicate == second
    assert [value[1].attempt_id for value in (first, second)] == [child, owner]
    assert all(
        value[2].model == MODEL and len(value[2].requests) == 2
        for value in (first, second)
    )
    assert bind.call_args_list == [
        call(
            session,
            child,
            reference("launch", f"{SESSION}:{CHILD_TURN}:{CHILD}"),
            first[1].turn,
        ),
        call(session, owner, reference("launch", f"{SESSION}:{TURN}:"), second[1].turn),
        call(session, owner, reference("launch", f"{SESSION}:{TURN}:"), second[1].turn),
    ]


@pytest.mark.parametrize(
    "patch",
    [
        {"hook_event_name": "unsupported"},
        {"transcript_path": "relative/file"},
        {"transcript_path": "/fixture/\x00bad"},
        {"model": "not a model"},
    ],
)
def test_hook_refuses_untrusted_metadata_and_bounded_payload(patch):
    hook = {"hook_event_name": "Stop", "session_id": SESSION, "turn_id": TURN}
    with pytest.raises(ValueError, match="Invalid"):
        parse_codex_hook(json.dumps(hook | patch).encode())
    with pytest.raises(ValueError, match="Invalid"):
        parse_codex_hook(b"x" * ((1 << 20) + 1))


def test_callback_files_resolve_authorized_exact_file_and_refuse_replacement(
    monkeypatch,
):
    from aitm_usage.effort import session_codex
    from aitm_usage.effort.store import EffortError

    root = Path("/fixture/rollouts")
    exact = root / "exact.jsonl"
    link = root / "link.jsonl"
    outside = Path("/different/exact.jsonl")

    def resolve(path, *, strict=False):
        assert strict == (path == root)
        return exact if path == link else path

    monkeypatch.setattr(Path, "resolve", resolve)
    monkeypatch.setattr(Path, "is_file", lambda path: path == exact)
    files = session_codex.CODEX_CALLBACK_FILES
    assert files.resolve(root, str(exact)) == exact
    assert files.available(exact)
    assert not files.available(root / "missing")
    for path in (link, outside):
        with pytest.raises(EffortError, match="outside its authorized rollout root"):
            files.resolve(root, str(path))


@pytest.mark.parametrize(
    ("condition", "gap"),
    [
        ("no-header", CaptureGap.MALFORMED),
        ("unqualified-build", CaptureGap.UNEXPECTED_HARNESS),
        ("unqualified-origin", CaptureGap.UNEXPECTED_HARNESS),
        ("wrong-token-thread", CaptureGap.WRONG_TURN),
        ("wrong-turn-context", CaptureGap.WRONG_TURN),
        ("invalid-response-id", CaptureGap.MALFORMED),
        ("invalid-attribution", CaptureGap.WRONG_TURN),
        ("duplicated-header", CaptureGap.WRONG_TURN),
        ("duplicated-start", CaptureGap.WRONG_TURN),
        ("terminal-before-start", CaptureGap.MALFORMED),
    ],
)
def test_desktop_recovery_refuses_disputed_retained_owner_evidence(condition, gap):
    header = metadata()
    body = turn()
    if condition == "no-header":
        header = event("other")
    elif condition == "unqualified-build":
        header["payload"]["cli_version"] = "unqualified"
    elif condition == "unqualified-origin":
        header["payload"]["thread_source"] = "unqualified"
    elif condition == "wrong-token-thread":
        body[2]["payload"]["thread_id"] = OTHER
    elif condition == "wrong-turn-context":
        body[1]["payload"]["root_turn_id"] = OTHER
    elif condition == "invalid-response-id":
        body[2]["payload"]["response_id"] = ""
    elif condition == "invalid-attribution":
        body[0]["payload"]["turn_attribution"]["root_turn_id"] = OTHER
    elif condition == "duplicated-header":
        body.insert(0, metadata())
    elif condition == "duplicated-start":
        body.insert(1, body[0])
    elif condition == "terminal-before-start":
        body[-1]["timestamp"] = "2026-11-25T17:59:00Z"
    result = recover(MemoryTranscript(header, *body))
    assert result.observation.gap is gap
    assert result.observation.receipt is None


@pytest.mark.parametrize(
    ("fault", "gap"),
    [
        ("replaced-inode", CaptureGap.WRONG_TURN),
        ("rewritten-prefix", CaptureGap.WRONG_TURN),
        ("partial-line", CaptureGap.MISSING),
        ("file-unavailable", CaptureGap.MISSING),
        ("invalid-limit", CaptureGap.MALFORMED),
    ],
)
def test_desktop_recovery_requires_exact_readable_pinned_bytes(monkeypatch, fault, gap):
    from aitm_usage.effort import session_codex

    path = MemoryTranscript(metadata(), *turn())
    kwargs = {}
    if fault == "replaced-inode":
        with_identity = type("FixtureReader", (io.BytesIO,), {"fileno": lambda _: 6})
        monkeypatch.setattr(path, "open", lambda _: with_identity(path.data))
        inspect = Mock(return_value=SimpleNamespace(st_dev=7, st_ino=9))
        monkeypatch.setattr(session_codex, "fstat", inspect)
        kwargs["file_identity"] = (7, 8)
    elif fault == "rewritten-prefix":
        kwargs["initial_prefix"] = b"old evidence\n"
    elif fault == "partial-line":
        path.data = b"partial"
    elif fault == "file-unavailable":
        monkeypatch.setattr(path, "open", Mock(side_effect=FileNotFoundError))
    elif fault == "invalid-limit":
        kwargs["max_bytes"] = 0
    result = recover(path, **kwargs)
    assert result.observation.gap is gap
    assert result.observation.receipt is None
    if fault == "replaced-inode":
        inspect.assert_called_once_with(6)


def test_desktop_error_terminal_retains_only_authenticated_partial_usage():
    body = turn()
    body[-1]["payload"]["error"] = "fixture failure"
    result = recover(MemoryTranscript(metadata(), *body))
    assert result.observation.outcome is Outcome.FAILED
    assert result.observation.receipt.coverage is Availability.PARTIAL
    assert result.observation.receipt.tokens.total_tokens == 46


@pytest.mark.parametrize(
    "condition",
    ["source", "parent", "duplicate-start", "absent", "read-error", "relative"],
)
def test_exact_child_parent_turn_distinguishes_missing_and_conflicting_evidence(
    monkeypatch, condition
):
    header = metadata(CHILD, SESSION)
    start = turn(CHILD_TURN, CHILD, SESSION, TURN)[0]
    rows = [header, start]
    if condition == "source":
        header["payload"]["thread_source"] = "user"
    elif condition == "parent":
        header["payload"]["source"]["subagent"]["thread_spawn"]["parent_thread_id"] = (
            OTHER
        )
    elif condition == "duplicate-start":
        rows.append(start)
    path = MemoryTranscript(*rows)
    if condition in ("absent", "read-error"):
        error = FileNotFoundError if condition == "absent" else OSError
        monkeypatch.setattr(path, "open", Mock(side_effect=error))
    if condition == "relative":
        monkeypatch.setattr(path, "is_absolute", lambda: False)

    kwargs = dict(
        path=path, session_id=CHILD, turn_id=CHILD_TURN, parent_session_id=SESSION
    )
    if condition == "absent":
        assert codex_child_parent_turn(**kwargs) is None
    else:
        with pytest.raises(ValueError, match="parent-turn evidence is invalid"):
            codex_child_parent_turn(**kwargs)

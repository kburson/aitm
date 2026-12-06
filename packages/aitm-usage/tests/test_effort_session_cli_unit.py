"""Verify session command delegation without provider, filesystem, or Git effects."""

import json
from io import BytesIO
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock
from uuid import UUID

import pytest
from test_effort_session_publication import PROJECT, receipt

from aitm_usage.effort import (
    pinned_coverage,
    session_cli,
    session_codex_child,
    session_codex_restart,
    session_publication,
    session_watch,
)
from aitm_usage.effort.cli import main
from aitm_usage.types import SourceRef

SESSION = UUID(int=20)
ATTEMPT = UUID(int=21)
PARENT = UUID(int=22)
STORY = 457
DATABASE = Path("/fixture/effort.db")
REPOSITORY = Path("/fixture/project")
REMOTE = "/fixture/planning.git"
ROLLOUT = "/fixture/rollouts"
PREFIX = ["--database", str(DATABASE), "--project", str(PROJECT)]


@pytest.fixture
def command(monkeypatch):
    store = Mock(project_id=PROJECT)
    store.remote.return_value = REMOTE
    store.public_receipts.return_value = [receipt().data]
    store.managed_closeout_references.return_value = set()
    opened = Mock(return_value=store)
    monkeypatch.setattr(session_cli, "SessionStore", opened)

    def run(*args):
        code = main([*PREFIX, *map(str, args)])
        opened.assert_called_with(DATABASE, PROJECT)
        return code

    return store, run


def test_select_requires_explicit_watcher_authorization(command, capsys):
    store, run = command
    args = ["session-select", SESSION, STORY, REMOTE]
    assert run(*args, "--detach") == 2
    assert "Detached selection requires" in capsys.readouterr().err
    assert run(*args, "--watch-codex") == 2
    assert "requires --account and --rollout-root" in capsys.readouterr().err
    store.select.assert_not_called()


@pytest.mark.parametrize("epic", [None, 3])
def test_select_detached_binds_exact_story_and_watcher_options(
    command, monkeypatch, capsys, epic
):
    store, run = command
    launch = Mock(return_value="worker PID")
    monkeypatch.setattr(session_watch, "launch_detached_codex_worker", launch)
    selected = ["session-select", SESSION, STORY, REMOTE]
    options = [
        "--watch-codex",
        "--account",
        "private",
        "--rollout-root",
        ROLLOUT,
        "--working-directory",
        REPOSITORY,
        "--codex",
        "injected-codex",
        "--admission-seconds",
        "8",
    ]
    assert (
        run(*selected, *options, "--detach", *(["--epic", epic] if epic else [])) == 0
    )
    namespace, argv = launch.call_args.args
    assert namespace.project == PROJECT
    assert argv == [
        *map(str, selected),
        *map(str, options),
        *(["--epic", str(epic)] if epic else []),
    ]
    assert capsys.readouterr().out.strip() == "worker PID"
    store.select.assert_not_called()


def test_select_foreground_arms_watcher_for_the_selected_session(command, monkeypatch):
    store, run = command
    watch = Mock(return_value=3)
    monkeypatch.setattr(session_watch, "watch_composer", watch)
    assert (
        run(
            "session-select",
            SESSION,
            STORY,
            REMOTE,
            "--watch-codex",
            "--account",
            "private",
            "--rollout-root",
            ROLLOUT,
        )
        == 3
    )
    observed_store, args = watch.call_args.args
    assert observed_store is store and args.thread == str(SESSION)
    assert args.selection == (STORY, None)
    store.select.assert_not_called()


def test_child_expectation_is_bound_to_worker_and_exact_parent(
    command, monkeypatch, capsys
):
    store, run = command
    expect = Mock()
    monkeypatch.setattr(session_codex_child, "expect_supervised_child", expect)
    assert (
        run("session-expect", SESSION, ATTEMPT, "worker", "private", "--codex-child")
        == 2
    )
    assert "requires its bound parent" in capsys.readouterr().err
    assert (
        run("session-expect", SESSION, ATTEMPT, "worker", "private", "--review", "only")
        == 2
    )
    assert "Supply both review identity and round" in capsys.readouterr().err
    expect.assert_not_called()
    store.expect.assert_not_called()
    assert (
        run(
            "session-expect",
            SESSION,
            ATTEMPT,
            "worker",
            "private",
            "--codex-child",
            "--parent",
            PARENT,
        )
        == 0
    )
    expect.assert_called_once_with(store, SESSION, ATTEMPT, PARENT, "private")


def test_bound_child_and_recovery_commands_defer_to_explicit_dependencies(
    command, monkeypatch
):
    store, run = command
    expect = Mock()
    settle = Mock(return_value=3)
    recover = Mock(return_value=3)
    retry = Mock(return_value="already accepted")
    monkeypatch.setattr(session_codex_child, "expect_supervised_child", expect)
    monkeypatch.setattr(session_codex_child, "settle_supervised_child", settle)
    monkeypatch.setattr(session_watch, "recover_composer", recover)
    monkeypatch.setattr(session_watch, "retry_composer_publication", retry)

    assert run("session-expect-codex-child", SESSION, ATTEMPT, PARENT, "launch") == 0
    expect.assert_called_once_with(store, SESSION, ATTEMPT, PARENT, "launch")
    assert (
        run(
            "session-settle-codex-child",
            SESSION,
            ATTEMPT,
            "launch",
            PARENT,
            SESSION,
            ATTEMPT,
            ROLLOUT,
        )
        == 3
    )
    called_store, args = settle.call_args.args
    assert called_store is store
    assert (args.owner_turn, args.child, args.child_turn, args.rollout_root) == (
        PARENT,
        SESSION,
        ATTEMPT,
        Path(ROLLOUT),
    )
    assert run("session-recover-codex", SESSION, ATTEMPT, "--codex", "injected") == 3
    recover.assert_called_once_with(store, SESSION, ATTEMPT, "injected")
    assert run("session-retry-codex-publication", SESSION, ATTEMPT) == 0
    retry.assert_called_once_with(store, SESSION, ATTEMPT)


def test_restart_command_passes_exact_owner_through_inline_and_detached_routes(
    command, monkeypatch
):
    store, run = command
    recover = Mock(return_value=3)
    launch = Mock(return_value=42)
    monkeypatch.setattr(session_codex_restart, "recover_after_desktop_restart", recover)
    monkeypatch.setattr(session_watch, "launch_detached_codex_worker", launch)
    args = [
        "session-recover-codex-on-restart",
        SESSION,
        ATTEMPT,
        "--codex",
        "injected",
        "--desktop-executable",
        "/fixture/Codex",
        "--log-root",
        "/fixture/logs",
    ]
    assert run(*args) == 3
    observed_store, observed = recover.call_args.args
    assert observed_store is store
    assert observed.session == SESSION and observed.attempt == ATTEMPT
    assert run(*args, "--detach") == 0
    assert launch.call_args.args[1] == list(map(str, args))


def test_inline_watch_command_does_not_select_or_spawn_another_session(
    command, monkeypatch
):
    store, run = command
    watch = Mock(return_value=3)
    monkeypatch.setattr(session_watch, "watch_composer", watch)
    assert run("session-watch-codex", SESSION, PARENT, "private", ROLLOUT) == 3
    observed_store, args = watch.call_args.args
    assert observed_store is store
    assert (args.session, args.thread, args.rollout_root) == (
        SESSION,
        str(PARENT),
        Path(ROLLOUT),
    )
    store.select.assert_not_called()


def test_session_bind_and_settle_read_only_caller_selected_private_inputs(
    command, monkeypatch, capsys
):
    from test_effort_session_codex import (
        ENROLLMENT,
        MemoryTranscript,
        metadata,
        recover,
        turn,
    )

    store, run = command
    observed = recover(MemoryTranscript(metadata(), *turn())).observation.receipt
    assert observed.attempt_id == ENROLLMENT.attempt_id
    from aitm_usage.types import _encode

    native = _encode(observed.turn, session_cli.NativeTurn).encode()
    files = {
        Path("/fixture/native.json"): native,
        Path("/fixture/receipt.json"): observed.to_json().encode(),
    }

    def open_file(path, mode):
        assert mode == "rb"
        return BytesIO(files[path])

    monkeypatch.setattr(Path, "open", open_file)
    store.reference.return_value = "opaque-launch"
    store.accept.return_value = "accepted"
    assert run("session-bind", SESSION, ATTEMPT, "launch", "/fixture/native.json") == 0
    store.bind.assert_called_once_with(SESSION, ATTEMPT, "opaque-launch", observed.turn)
    assert run("session-settle", SESSION, "/fixture/receipt.json") == 0
    store.accept.assert_called_once_with(SESSION, observed)
    assert capsys.readouterr().out.strip() == "accepted"
    files[Path("/fixture/receipt.json")] = b"x" * ((2 << 20) + 1)
    assert run("session-settle", SESSION, "/fixture/receipt.json") == 2
    assert "byte limit" in capsys.readouterr().err
    assert store.accept.call_count == 1


@pytest.mark.parametrize("bounded", [False, True])
def test_coverage_export_passes_exact_window_and_optional_caller_evidence(
    command, monkeypatch, capsys, bounded
):
    store, run = command
    exporter = Mock(return_value=b"frozen coverage")
    monkeypatch.setattr(pinned_coverage, "export_coverage", exporter)
    read = Mock(return_value=b'{"explicit":true}')
    monkeypatch.setattr(session_cli, "_read", read)
    args = [
        "session-export-coverage",
        STORY,
        "--session",
        SESSION,
        "--window-start",
        "from",
        "--window-end",
        "until",
        "--cutoff",
        "cutoff",
        "--admission",
        "closed",
    ]
    if bounded:
        args.extend(["--admission-evidence", "/fixture/evidence.json"])
    assert run(*args) == 0
    evidence = {"explicit": True} if bounded else None
    exporter.assert_called_once_with(
        store,
        [SESSION],
        STORY,
        {"window_start_utc": "from", "window_end_utc": "until", "cutoff_utc": "cutoff"},
        "closed",
        evidence,
        None,
    )
    assert read.call_count == int(bounded)
    assert capsys.readouterr().out == "frozen coverage"


def test_frozen_batch_filters_story_and_rejects_foreign_and_managed_entries(
    command, monkeypatch, capsys
):
    store, run = command
    publish = Mock(return_value="published")
    monkeypatch.setattr(session_publication, "publish_receipts", publish)
    original = receipt()
    unrelated = receipt(story=458)
    store.public_receipts.return_value = [original.data, unrelated.data]
    assert run("session-export-batch", SESSION, STORY) == 0
    raw = capsys.readouterr().out.encode()
    frozen = json.loads(raw)
    assert frozen["receipts"] == [json.loads(original.data)]
    read = Mock(return_value=raw)
    monkeypatch.setattr(session_cli, "_read", read)
    args = ["session-publish-batch", STORY, REPOSITORY, "/fixture/batch.json"]
    assert run(*args) == 0
    publish.assert_called_once_with(REPOSITORY, REMOTE, PROJECT, [original])
    read.return_value = session_cli._canonical(
        frozen | {"receipts": [json.loads(unrelated.data)]}
    )
    assert run(*args) == 2
    assert "different story" in capsys.readouterr().err
    read.return_value = raw
    store.managed_closeout_references.return_value = {"5" * 64}
    assert run(*args) == 2
    assert "exact authorized closeout" in capsys.readouterr().err
    assert publish.call_count == 1


def test_publication_requires_exact_closeout_before_using_authority_options(
    command, monkeypatch, capsys
):
    store, run = command
    closeout = Mock()
    publish = Mock(return_value="published")
    monkeypatch.setattr(session_watch, "authorize_composer_closeout", closeout)
    monkeypatch.setattr(session_publication, "publish_receipts", publish)
    assert run("session-publish", SESSION, REPOSITORY, "--writer-actor", "fixture") == 2
    assert "must name its exact attempt" in capsys.readouterr().err
    closeout.assert_not_called()
    publish.assert_not_called()

    assert (
        run(
            "session-publish",
            SESSION,
            REPOSITORY,
            "--codex-attempt",
            ATTEMPT,
            "--writer-actor",
            "fixture",
            "--include-child",
            PARENT,
        )
        == 0
    )
    closeout.assert_called_once_with(
        store, SESSION, ATTEMPT, REPOSITORY, "fixture", [PARENT]
    )
    closeout.reset_mock()
    assert run("session-closeout-codex", SESSION, ATTEMPT, REPOSITORY) == 0
    closeout.assert_called_once_with(store, SESSION, ATTEMPT, REPOSITORY, None, [])
    assert run("session-publish", SESSION, REPOSITORY) == 0
    publish.assert_called_once_with(REPOSITORY, REMOTE, PROJECT, [receipt()])


@pytest.mark.parametrize(
    ("event", "path", "result"),
    [
        ("other-thread", None, 0),
        ("PreCompact", None, 0),
        ("Stop", None, 3),
        ("SubagentStop", "/fixture/rollouts/child.jsonl", 3),
        ("Interrupt", "/fixture/rollouts/owner.jsonl", 3),
    ],
)
def test_callback_path_and_identity_guard_precede_recovery(
    command, monkeypatch, event, path, result
):
    store, run = command
    recover = Mock(
        return_value=SimpleNamespace(observation=SimpleNamespace(receipt=None))
    )
    parent = Mock(return_value=None)
    path_files = SimpleNamespace(
        resolve=Mock(side_effect=lambda _, value: Path(value)),
        available=Mock(return_value=True),
    )
    monkeypatch.setattr(session_cli, "recover_codex_desktop", recover)
    monkeypatch.setattr(session_cli, "codex_child_parent_turn", parent)
    monkeypatch.setattr(session_cli, "CODEX_CALLBACK_FILES", path_files)
    store.reference.return_value = SourceRef(f"hmac-sha256:{'a' * 64}:{'b' * 64}")
    callback = {
        "hook_event_name": "Stop" if event == "other-thread" else event,
        "session_id": str(PARENT if event == "other-thread" else SESSION),
        "turn_id": str(ATTEMPT),
        "agent_id": str(PARENT) if event == "SubagentStop" else None,
        "agent_transcript_path": path,
        "transcript_path": path,
    }
    store.codex_callback.return_value = json.dumps(callback).encode()
    assert (
        run(
            "session-codex-hook",
            SESSION,
            SESSION,
            "fixture",
            ROLLOUT,
            "--retry",
            ATTEMPT,
        )
        == result
    )
    assert recover.call_count == int(event == "Interrupt")
    assert parent.call_count == int(event == "SubagentStop")
    assert store.retain_codex_callback.call_count == int(path is not None)
    store.accept.assert_not_called()


def test_callback_rejects_oversized_input_without_parsing_or_store_mutation(
    command, monkeypatch, capsys
):
    store, run = command
    reader = Mock(side_effect=session_cli.CallbackTooLarge)
    monkeypatch.setattr(session_cli, "CALLBACK_INPUT", SimpleNamespace(read=reader))
    monkeypatch.setattr(
        session_cli, "sys", SimpleNamespace(stdin=SimpleNamespace(buffer=BytesIO()))
    )
    assert run("session-codex-hook", SESSION, SESSION, "fixture", ROLLOUT) == 2
    assert "Invalid Codex lifecycle callback" in capsys.readouterr().err
    store.reference.assert_not_called()

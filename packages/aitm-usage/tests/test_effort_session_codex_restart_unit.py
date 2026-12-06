"""Exercise Desktop restart qualification without launching or reading a client."""

import plistlib
import subprocess
from datetime import UTC, datetime
from io import BytesIO, StringIO
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, call
from uuid import UUID

import pytest

from aitm_usage.effort import session_codex_restart as restart
from aitm_usage.effort.store import EffortError

SESSION = UUID("deadbeef-0000-0000-0000-000000000001")
LAUNCH = "deadbeef-0000-0000-0000-000000000002"
EXECUTABLE = Path("/fixture/Codex.app/Contents/MacOS/Codex")
LOG_ROOT = Path("/fixture/logs")
ARMED = datetime(2026, 12, 6, tzinfo=UTC)
FIELDS = f"conversationId={SESSION} method=thread/resume errorCode=null hadPending=true"
RESUME = f"{ARMED.isoformat()} response_routed {FIELDS}\n"


@pytest.mark.parametrize(
    "line",
    [
        f"{ARMED.isoformat()} unrelated {FIELDS}",
        f"{ARMED.isoformat()} response_routed {FIELDS} hadPending=true",
        RESUME.replace("errorCode=null", "errorCode=failed"),
        RESUME.replace(ARMED.isoformat(), "bad-timestamp"),
        RESUME.replace("+00:00", ""),
        RESUME.replace("2026-12-06", "2026-12-05"),
    ],
)
def test_resume_signal_requires_current_complete_success_for_armed_session(line):
    assert not restart.matching_resume(line, SESSION, ARMED.timestamp())


def test_resume_signal_accepts_exact_armed_timestamp():
    assert restart.matching_resume(RESUME, SESSION, ARMED.timestamp())


@pytest.mark.parametrize("result", ["matched", "timeout", "failed"])
def test_process_inspection_selects_exact_executable_and_bounds_io(monkeypatch, result):
    run = Mock()
    monkeypatch.setattr(restart.subprocess, "run", run)
    if result == "timeout":
        run.side_effect = subprocess.TimeoutExpired("ps", 4)
        with pytest.raises(EffortError, match="inspection timed out"):
            restart._desktop_processes(EXECUTABLE)
    elif result == "failed":
        run.return_value = SimpleNamespace(returncode=1)
        with pytest.raises(EffortError, match="inspection failed"):
            restart._desktop_processes(EXECUTABLE)
    else:
        run.return_value = SimpleNamespace(
            returncode=0,
            stdout=f"PID COMM\n 120 {EXECUTABLE}\n 130 {EXECUTABLE}-helper\n 140\n",
        )
        assert restart._desktop_processes(EXECUTABLE) == {120}
    run.assert_called_once_with(
        ["ps", "-axo", "pid,comm"],
        capture_output=True,
        text=True,
        timeout=4,
        check=False,
    )


def test_log_discovery_uses_both_calendar_days_and_excludes_symlink_and_shape(
    monkeypatch,
):
    local_day = datetime(2026, 12, 5)
    utc_day = ARMED
    archived = LOG_ROOT / "2026/12/05"
    current = LOG_ROOT / "2026/12/06"
    ordinary = archived / f"codex-desktop-{LAUNCH}-220-main.log"
    link = current / f"codex-desktop-{LAUNCH}-120-link.log"
    malformed = current / "codex-desktop-other.log"
    listings = {archived: [ordinary], current: [malformed, link]}

    def glob(directory, pattern):
        assert pattern == "codex-desktop-*.log"
        return iter(listings[directory])

    monkeypatch.setattr(Path, "glob", glob)
    monkeypatch.setattr(Path, "is_symlink", lambda path: path == link)
    monkeypatch.setattr(
        restart,
        "datetime",
        SimpleNamespace(now=lambda tz=None: utc_day if tz else local_day),
    )
    assert list(restart._log_paths(LOG_ROOT)) == [(ordinary, LAUNCH, 220)]


@pytest.fixture
def observer(monkeypatch):
    bundle_path = EXECUTABLE.parents[1] / "Info.plist"
    bundle = {
        "CFBundleIdentifier": "com.openai.codex",
        "CFBundleShortVersionString": restart._DESKTOP_BUILD,
    }
    open_bundle = Mock(side_effect=lambda: BytesIO(plistlib.dumps(bundle)))
    streams = {}
    opened = []

    def open_path(path, *args, **kwargs):
        if path == bundle_path:
            assert args == ("rb",)
            return open_bundle()
        assert kwargs == {"encoding": "utf-8", "errors": "replace"}
        opened.append(path)
        return StringIO(streams[path]())

    def resolve(path, *, strict):
        assert strict and path in (EXECUTABLE, LOG_ROOT)
        return path

    clock = [0.0]

    def sleep(seconds):
        assert seconds == 0.5
        clock[0] += seconds

    monkeypatch.setattr(Path, "open", open_path)
    monkeypatch.setattr(Path, "resolve", resolve)
    monkeypatch.setattr(restart, "sys", SimpleNamespace(platform="darwin"))
    monkeypatch.setattr(restart, "time", lambda: ARMED.timestamp())
    monkeypatch.setattr(restart, "monotonic", lambda: clock[0])
    monkeypatch.setattr(restart, "sleep", sleep)
    monkeypatch.setattr(restart, "_WINDOW", 3)
    processes = Mock(return_value={120})
    recover = Mock(side_effect=[3, 0])
    logs = Mock(return_value=[])
    monkeypatch.setattr(restart, "_desktop_processes", processes)
    monkeypatch.setattr(restart, "recover_composer", recover)
    monkeypatch.setattr(restart, "_log_paths", logs)
    store = SimpleNamespace(expected=Mock(return_value=SimpleNamespace(native="bound")))
    args = SimpleNamespace(
        session=SESSION,
        attempt="first",
        desktop_executable=EXECUTABLE,
        log_root=LOG_ROOT,
        codex="injected-codex",
    )
    return SimpleNamespace(
        store=store,
        args=args,
        processes=processes,
        recover=recover,
        logs=logs,
        streams=streams,
        opened=opened,
        bundle=bundle,
        open_bundle=open_bundle,
    )


@pytest.mark.parametrize(
    ("condition", "message"),
    [
        ("unsupported-platform", "qualified only on macOS"),
        ("unbound", None),
        ("indeterminate-bundle", "Could not verify"),
        ("unsupported-build", "outside the qualified build"),
        ("ambiguous-process", "Expected one running"),
    ],
)
def test_restart_setup_refuses_unqualified_or_unbound_desktop_before_observing(
    monkeypatch, observer, condition, message
):
    if condition == "unsupported-platform":
        monkeypatch.setattr(restart, "sys", SimpleNamespace(platform="linux"))
    elif condition == "unbound":
        observer.store.expected.return_value.native = None
    elif condition == "indeterminate-bundle":
        observer.open_bundle.side_effect = OSError("fixture")
    elif condition == "unsupported-build":
        observer.bundle["CFBundleShortVersionString"] = "older"
    else:
        observer.processes.return_value = {120, 121}

    if message is None:
        assert restart.recover_after_desktop_restart(observer.store, observer.args) == 3
    else:
        with pytest.raises(EffortError, match=message):
            restart.recover_after_desktop_restart(observer.store, observer.args)
    observer.logs.assert_not_called()
    observer.recover.assert_not_called()


def test_restart_observer_times_out_with_original_process(observer):
    assert restart.recover_after_desktop_restart(observer.store, observer.args) == 3
    observer.logs.assert_not_called()
    observer.recover.assert_not_called()


def test_restart_reads_only_new_launch_and_waits_for_complete_matching_line(observer):
    observer.processes.side_effect = [{120}, set(), {220}, {220}, {220}]
    stale = LOG_ROOT / "stale.log"
    early = LOG_ROOT / "early.log"
    app = LOG_ROOT / "application.log"
    observer.logs.return_value = [
        (stale, str(SESSION), 120),
        (early, LAUNCH, 220),
        (app, LAUNCH, 220),
    ]
    artifacts = [
        "noise\n" * 4000 + "complete after batch\n",
        RESUME.rstrip("\n"),
        RESUME,
    ]
    # The first two reads leave an unterminated tail, then the same offset sees its newline.
    observer.streams[early] = lambda: artifacts[0]
    observer.streams[app] = Mock(side_effect=artifacts[1:] + artifacts[2:])

    assert restart.recover_after_desktop_restart(observer.store, observer.args) == 0
    assert observer.opened == [early, app, early, app]
    assert observer.recover.call_args_list == [
        call(observer.store, SESSION, "first", "injected-codex"),
        call(observer.store, SESSION, "first", "injected-codex"),
    ]

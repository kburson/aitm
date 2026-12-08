"""Check process identity and denied cleanup without launching a process."""

from contextlib import ExitStack
from io import BytesIO
from types import SimpleNamespace

import pytest

from aitm_core.verification import process as adapter


def running_process(monkeypatch, events):
    def signal(group, _signal):
        events.append(("signal", group))
        raise PermissionError("group cleanup was denied")

    monkeypatch.setattr(adapter.os, "killpg", signal)
    resources = ExitStack()
    resources.callback(events.append, "closed")
    process = SimpleNamespace(
        pid=42,
        returncode=0,
        wait=lambda *, timeout: events.append("wait"),
    )
    return adapter._RunningProcess(process, resources, BytesIO(), BytesIO(), 30, 8)


def test_missing_waitable_leader_prevents_group_signal(monkeypatch):
    events = []
    running = running_process(monkeypatch, events)

    def missing(pid):
        assert pid == 42
        raise ChildProcessError("already reaped")

    monkeypatch.setattr(adapter, "_exited", missing)
    with pytest.raises(adapter.ProcessCleanupUnconfirmed, match="already reaped"):
        running.discard()
    with pytest.raises(adapter.ProcessCleanupUnconfirmed, match="already reaped"):
        running.discard()
    assert events == ["closed"]


def test_darwin_permission_error_with_live_group_prevents_success(monkeypatch):
    events = []
    running = running_process(monkeypatch, events)
    monkeypatch.setattr(running, "_capture", lambda: None)
    monkeypatch.setattr(adapter, "_exited", lambda _pid: True)
    monkeypatch.setattr(adapter, "sys", SimpleNamespace(platform="darwin"))
    monkeypatch.setattr(adapter, "_darwin_group_empty", lambda _pid: False)

    with pytest.raises(
        adapter.ProcessCleanupUnconfirmed, match="group cleanup was denied"
    ):
        running.finish()
    with pytest.raises(
        adapter.ProcessCleanupUnconfirmed, match="group cleanup was denied"
    ):
        running.discard()
    assert events == [("signal", 42), "closed"]


def test_cleanup_observes_quiescence_before_reaping_leader(monkeypatch):
    events = []
    running = running_process(monkeypatch, events)
    monkeypatch.setattr(adapter, "_exited", lambda _pid: True)
    monkeypatch.setattr(adapter.os, "killpg", lambda *_: events.append("signal"))
    monkeypatch.setattr(adapter, "sleep", lambda _: None)
    observations = iter([False, False, True])

    def observe(*_):
        empty = next(observations)
        events.append(("quiescent", empty))
        return empty

    monkeypatch.setattr(adapter, "_group_empty", observe)
    running.discard()
    running.discard()
    assert events == [
        "signal",
        ("quiescent", False),
        ("quiescent", False),
        ("quiescent", True),
        "wait",
        "closed",
    ]


def test_cleanup_deadline_preserves_unconfirmed_outcome_without_reaping(monkeypatch):
    events = []
    running = running_process(monkeypatch, events)
    monkeypatch.setattr(adapter, "_exited", lambda _pid: True)
    monkeypatch.setattr(adapter.os, "killpg", lambda *_: events.append("signal"))
    clock = iter((0, 5))
    monkeypatch.setattr(adapter, "monotonic", lambda: next(clock))
    monkeypatch.setattr(adapter, "_group_empty", lambda *_: False)

    for _ in range(2):
        with pytest.raises(adapter.ProcessCleanupUnconfirmed, match="did not stop"):
            running.discard()
    assert events == ["signal", "closed"]


def test_waitid_observes_without_reaping_the_process_group_leader(monkeypatch):
    values = iter((None, object()))

    def waitid(kind, pid, options):
        assert kind == adapter.os.P_PID and pid == 42
        assert options == adapter.os.WEXITED | adapter.os.WNOHANG | adapter.os.WNOWAIT
        return next(values)

    monkeypatch.setattr(adapter.os, "waitid", waitid)
    assert not adapter._exited(42)
    assert adapter._exited(42)


@pytest.mark.parametrize(
    ("pids", "forced_size", "errno", "groups", "expected"),
    [
        ((), 1, 0, {}, False),
        ((), 0, 5, {}, False),
        ((0,), None, 0, {}, False),
        ((42,), None, 0, {42: 7}, False),
        ((43,), None, 0, {43: PermissionError}, False),
        ((44, 45), None, 0, {44: ProcessLookupError, 45: 9}, True),
    ],
)
def test_darwin_cleanup_distinguishes_live_members_from_stale_process_entries(
    pids, forced_size, errno, groups, expected, monkeypatch
):
    def list_pids(category, group, members, capacity):
        assert (category, group, capacity) == (2, 7, adapter.ctypes.sizeof(members))
        members[: len(pids)] = pids
        adapter.ctypes.set_errno(errno)
        return (
            forced_size
            if forced_size is not None
            else len(pids) * adapter.ctypes.sizeof(adapter.ctypes.c_int)
        )

    def group(pid):
        result = groups[pid]
        if isinstance(result, type):
            raise result
        return result

    monkeypatch.setattr(
        adapter.ctypes,
        "CDLL",
        lambda *_args, **_kw: SimpleNamespace(proc_listpids=list_pids),
    )
    monkeypatch.setattr(adapter.os, "getpgid", group)
    try:
        assert adapter._darwin_group_empty(7) is expected
    finally:
        adapter.ctypes.set_errno(0)


def test_darwin_cleanup_cannot_confirm_group_when_libproc_is_unavailable(monkeypatch):
    def unavailable(*_args, **_kwargs):
        raise OSError("library unavailable")

    monkeypatch.setattr(adapter.ctypes, "CDLL", unavailable)
    assert not adapter._darwin_group_empty(7)


def _fake_proc(monkeypatch, cases, *, namespace="42", now=0):
    from contextlib import nullcontext
    from pathlib import PurePosixPath

    class ProcPath(PurePosixPath):
        def readlink(self):
            assert str(self) == "/proc/self"
            return PurePosixPath(namespace)

        def read_bytes(self):
            assert self.name == "stat"
            raw = cases[self.parent.name][1]
            if isinstance(raw, type):
                raise raw
            return raw

    def group(pid):
        value = cases[str(pid)][0]
        if isinstance(value, type):
            raise value
        return value

    def entries(path):
        assert str(path) == "/proc"
        return nullcontext(
            iter(SimpleNamespace(name=name, path=f"/proc/{name}") for name in cases)
        )

    monkeypatch.setattr(adapter, "Path", ProcPath)
    monkeypatch.setattr(adapter.os, "getpid", lambda: 42)
    monkeypatch.setattr(adapter.os, "scandir", entries)
    monkeypatch.setattr(adapter.os, "getpgid", group)
    monkeypatch.setattr(adapter, "monotonic", lambda: now)


def _proc_status(state, group, threads):
    fields = [state, b"0", str(group).encode(), *([b"0"] * 14), str(threads).encode()]
    return b"42 (fixture process) " + b" ".join(fields)


def test_linux_cleanup_excludes_unrelated_exited_and_vanished_members(monkeypatch):
    _fake_proc(
        monkeypatch,
        {
            "self": (0, None),
            "٤٢": (0, None),
            "32": (8, None),
            "33": (ProcessLookupError, None),
            "34": (7, FileNotFoundError),
            "35": (7, _proc_status(b"Z", 7, 1)),
            "36": (7, _proc_status(b"R", 8, 3)),
        },
    )
    monkeypatch.setattr(adapter, "sys", SimpleNamespace(platform="linux"))
    assert adapter._group_empty(7, 1)


@pytest.mark.parametrize(("state", "threads"), [(b"R", 1), (b"Z", 2)])
def test_linux_cleanup_reports_live_process_or_exited_leader_with_live_threads(
    state, threads, monkeypatch
):
    _fake_proc(monkeypatch, {"41": (7, _proc_status(state, 7, threads))})
    assert not adapter._linux_group_empty(7, 1)


def test_linux_cleanup_cannot_qualify_foreign_pid_namespace(monkeypatch):
    _fake_proc(monkeypatch, {}, namespace="41")
    with pytest.raises(OSError, match="does not represent the current PID namespace"):
        adapter._linux_group_empty(7, 1)


def test_linux_cleanup_respects_deadline_and_rejects_malformed_stat(monkeypatch):
    cases = {"41": (7, b"unparseable membership")}
    _fake_proc(monkeypatch, cases, now=2)
    assert not adapter._linux_group_empty(7, 2)
    with pytest.raises(OSError, match="Could not read verification process group"):
        adapter._linux_group_empty(7, 3)


@pytest.mark.parametrize(
    "kwargs", [{"timeout": float("inf")}, {"timeout": 0}, {"stream_limit": 0}]
)
def test_native_verification_rejects_unbounded_process_limits(kwargs):
    with pytest.raises(ValueError, match="positive and finite"):
        adapter.NativeVerificationProcess(**kwargs)


@pytest.mark.parametrize("argv", [(), ("python",)])
def test_native_verification_requires_exact_absolute_executable(argv, monkeypatch):
    from pathlib import Path

    monkeypatch.setattr(adapter, "sys", SimpleNamespace(platform="linux"))
    with pytest.raises(ValueError, match="explicitly selected executable"):
        adapter.NativeVerificationProcess().start(
            adapter.ProcessLaunch(argv, Path("/source"), {}), None, None
        )


def test_native_verification_refuses_platform_without_waitid_before_opening_logs(
    monkeypatch,
):
    from pathlib import Path

    monkeypatch.setattr(adapter, "sys", SimpleNamespace(platform="unsupported"))
    with pytest.raises(OSError, match="requires macOS or Linux"):
        adapter.NativeVerificationProcess().start(
            adapter.ProcessLaunch(("/bin/tool",), Path("/source"), {}), None, None
        )


class _Log(BytesIO):
    def open(self, mode):
        assert mode == "xb"
        return self


class _Stream(BytesIO):
    def __init__(self, descriptor):
        super().__init__()
        self.descriptor = descriptor


class _Selector(ExitStack):
    def __init__(self):
        super().__init__()
        self.registered = {}

    def register(self, stream, event, destination):
        assert event == adapter.selectors.EVENT_READ
        self.registered[stream] = SimpleNamespace(
            fileobj=stream, fd=stream.descriptor, data=destination
        )

    def get_map(self):
        return self.registered

    def select(self, timeout):
        assert timeout > 0
        return tuple(
            (key, adapter.selectors.EVENT_READ) for key in self.registered.values()
        )

    def unregister(self, stream):
        del self.registered[stream]


def test_bounded_capture_terminates_at_stream_limit_and_keeps_independent_logs(
    monkeypatch,
):
    from pathlib import Path
    from unittest.mock import Mock

    streams = (_Stream(10), _Stream(11))
    launched = SimpleNamespace(
        pid=42, stdout=streams[0], stderr=streams[1], returncode=-9, wait=Mock()
    )
    launch = adapter.ProcessLaunch(
        ("/fake/python", "-u"), Path("/fake/source"), {"MODE": "verification"}
    )
    popen = Mock(return_value=launched)
    monkeypatch.setattr(adapter, "sys", SimpleNamespace(platform="linux"))
    monkeypatch.setattr(adapter.subprocess, "Popen", popen)
    monkeypatch.setattr(adapter, "monotonic", lambda: 0)
    monkeypatch.setattr(adapter, "_exited", lambda _: True)
    monkeypatch.setattr(adapter, "_group_empty", lambda *_: True)
    monkeypatch.setattr(adapter.os, "killpg", Mock(side_effect=ProcessLookupError))
    monkeypatch.setattr(adapter.selectors, "DefaultSelector", _Selector)
    chunks = {10: iter((b"123", b"456")), 11: iter((b"e",))}
    monkeypatch.setattr(adapter.os, "read", lambda fd, limit: next(chunks[fd])[:limit])

    stdout, stderr = _Log(), _Log()
    running = adapter.NativeVerificationProcess(timeout=10, stream_limit=5).start(
        launch, stdout, stderr
    )
    assert running._capture() == "output-limit"
    assert stdout.getvalue() == b"12345" and stderr.getvalue() == b"e"
    popen.assert_called_once_with(
        launch.argv,
        cwd=launch.cwd,
        env=launch.environment,
        stdin=adapter.subprocess.DEVNULL,
        stdout=adapter.subprocess.PIPE,
        stderr=adapter.subprocess.PIPE,
        start_new_session=True,
    )
    running.discard()
    launched.wait.assert_called_once()
    assert all(stream.closed for stream in streams)
    with pytest.raises(ValueError, match="already closed"):
        running.finish()


def test_capture_finishes_on_end_of_both_streams_and_waits_for_leader(monkeypatch):
    from unittest.mock import Mock

    streams = (_Stream(10), _Stream(11))
    process = SimpleNamespace(
        pid=42, stdout=streams[0], stderr=streams[1], returncode=0, wait=Mock()
    )
    stdout, stderr = BytesIO(), BytesIO()
    monkeypatch.setattr(adapter, "monotonic", lambda: 0)
    monkeypatch.setattr(adapter.selectors, "DefaultSelector", _Selector)
    chunks = {10: iter((b"ok", b"")), 11: iter((b"",))}
    monkeypatch.setattr(adapter.os, "read", lambda fd, limit: next(chunks[fd])[:limit])
    poll = iter((False, True, True, True))
    monkeypatch.setattr(adapter, "_exited", lambda _: next(poll))
    monkeypatch.setattr(adapter, "_group_empty", lambda *_: True)
    slept = Mock()
    monkeypatch.setattr(adapter, "sleep", slept)
    monkeypatch.setattr(adapter.os, "killpg", Mock())
    result = adapter._RunningProcess(
        process, ExitStack(), stdout, stderr, 30, 8
    ).finish()
    assert result == adapter.ProcessResult(0)
    assert stdout.getvalue() == b"ok" and stderr.getvalue() == b""
    slept.assert_called_once_with(0.01)


def test_finish_reports_timeout_when_streams_close_before_leader_wait(monkeypatch):
    running = running_process(monkeypatch, [])
    monkeypatch.setattr(running, "_capture", lambda: None)
    cleanup = []
    monkeypatch.setattr(running, "discard", lambda: cleanup.append("discarded"))
    monkeypatch.setattr(adapter, "_exited", lambda _: False)
    monkeypatch.setattr(adapter, "monotonic", lambda: 30)
    assert running.finish() == adapter.ProcessResult(0, "timeout")
    assert cleanup == ["discarded"]

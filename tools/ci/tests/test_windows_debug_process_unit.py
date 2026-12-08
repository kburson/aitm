"""Verify the owned debugger loop with simulated Win32 events and OS handles."""

import hashlib
import sys
from io import BytesIO
from types import SimpleNamespace
from unittest.mock import Mock, call

import pytest

from tools.ci import windows_debug_process as debug

ROOT = 10
IMAGE = debug.Image(r"C:\Git\git.exe", "a" * 64)


@pytest.fixture
def debugger(monkeypatch):
    kernel, ntdll = Mock(), Mock()
    dll = Mock(side_effect=[kernel, ntdll])
    os_port = SimpleNamespace(name="nt", O_RDONLY=0, O_BINARY=0x8000, fdopen=Mock())
    monkeypatch.setattr(debug, "os", os_port)
    monkeypatch.setattr(debug.ctypes, "WinDLL", dll, raising=False)
    monkeypatch.setattr(
        debug.ctypes, "get_last_error", lambda: debug.ERROR_SEM_TIMEOUT, raising=False
    )
    tree = debug.DebugTree()
    assert dll.call_args_list == [call("kernel32", use_last_error=True), call("ntdll")]
    assert tree.wait.argtypes == (debug.ctypes.POINTER(debug._DebugEvent), debug.DWORD)
    assert tree.query is ntdll.NtQueryInformationProcess
    return tree, os_port


def test_debugger_refuses_non_windows_without_loading_native_libraries(monkeypatch):
    dll = Mock()
    monkeypatch.setattr(debug, "os", SimpleNamespace(name="posix"))
    monkeypatch.setattr(debug.ctypes, "WinDLL", dll, raising=False)
    with pytest.raises(
        debug.ObservationUnavailable, match="Win32 debugging is unavailable"
    ):
        debug.DebugTree()
    dll.assert_not_called()


@pytest.mark.parametrize("micros", [None, 3456])
def test_process_creation_requires_a_valid_timestamp(debugger, micros):
    tree, _ = debugger

    def fill(handle, created, *_unused):
        assert handle == 20
        raw = 0 if micros is None else debug._FILETIME_EPOCH + 10 * micros
        created._obj.low = raw & 0xFFFFFFFF
        created._obj.high = raw >> 32
        return True

    tree.times.side_effect = fill
    if micros is None:
        with pytest.raises(
            debug.ObservationUnavailable, match="missing Windows process timestamp"
        ):
            tree._creation_time(20)
    else:
        assert tree._creation_time(20) == micros


def test_failed_time_read_reports_only_the_selected_debugger_error(debugger):
    tree, _ = debugger
    tree.times.return_value = False
    with pytest.raises(
        debug.ObservationUnavailable, match="read owned process timestamps.*121"
    ):
        tree._creation_time(20)


@pytest.mark.parametrize(
    "failure", [None, "wrong-size", "other-process", "provider-status"]
)
def test_process_parent_requires_exact_handle_reply(debugger, failure):
    tree, _ = debugger

    def query(handle, information_class, info, size, length):
        assert handle == 20 and information_class == 0
        assert size == debug.ctypes.sizeof(debug._ProcessInfo)
        info._obj.pid = ROOT if failure != "other-process" else ROOT + 1
        info._obj.parent = 9
        length._obj.value = size if failure != "wrong-size" else 1
        return 1 if failure == "provider-status" else 0

    tree.query.side_effect = query
    if failure:
        with pytest.raises(
            debug.ObservationUnavailable, match="parent identity unavailable"
        ):
            tree._parent(20, ROOT)
    else:
        assert tree._parent(20, ROOT) == 9


@pytest.mark.parametrize(
    ("path", "length", "refusal"),
    [
        (r"\\?\C:\bin\tool.exe", None, None),
        ("", 0, "identify the loaded executable"),
        (r"\\?\UNC\share\tool.exe", None, "unresolved Windows executable path"),
        (r"C:\bin\tool.exe", None, "unresolved Windows executable path"),
    ],
)
def test_image_binds_digest_to_the_actual_executable_handle(
    debugger, monkeypatch, path, length, refusal
):
    tree, os_port = debugger
    open_handle = Mock(return_value=40)
    monkeypatch.setitem(
        sys.modules, "msvcrt", SimpleNamespace(open_osfhandle=open_handle)
    )

    def path_by_handle(handle, destination, size, flags):
        assert handle == 30 and size > len(path) and flags == 0
        destination.value = path
        return len(path) if length is None else length

    tree.final_path.side_effect = path_by_handle
    if refusal:
        with pytest.raises(debug.ObservationUnavailable, match=refusal):
            tree._image(30)
        tree.close.assert_called_once_with(30)
        open_handle.assert_not_called()
    else:
        body = b"observed executable"
        stream = BytesIO(body)
        os_port.fdopen.return_value = stream

        assert tree._image(30) == debug.Image(
            r"C:\bin\tool.exe", hashlib.sha256(body).hexdigest()
        )

        open_handle.assert_called_once_with(30, os_port.O_RDONLY | os_port.O_BINARY)
        os_port.fdopen.assert_called_once_with(40, "rb")
        assert stream.closed
        tree.close.assert_not_called()


def test_missing_image_handle_never_attempts_a_native_read(debugger, monkeypatch):
    tree, _ = debugger
    monkeypatch.setitem(sys.modules, "msvcrt", SimpleNamespace())
    with pytest.raises(debug.ObservationUnavailable, match="no executable handle"):
        tree._image(None)
    tree.final_path.assert_not_called()


def event(code, *, pid=ROOT, image_handle=30, process_handle=20):
    observed = debug._DebugEvent(code=code, pid=pid, tid=11)
    if code == 3:
        observed.data.create_process.file = image_handle
        observed.data.create_process.process = process_handle
    elif code == 5:
        observed.data.exit_process.code = 4
    elif code == 6:
        observed.data.dll_file = 41
    elif code == 1:
        observed.data.exception.record.code = debug.EXCEPTION_BREAKPOINT
        observed.data.exception.first_chance = 1
    return observed


@pytest.fixture
def controlled_process(debugger, monkeypatch):
    tree, _ = debugger
    process = Mock(pid=ROOT)
    process.poll.return_value = None
    start = Mock(return_value=process)
    monkeypatch.setattr(debug, "subprocess", SimpleNamespace(Popen=start))
    monkeypatch.setattr(debug, "monotonic", lambda: 0)
    monkeypatch.setattr(debug, "time_ns", lambda: 300000)
    tree._image = Mock(return_value=IMAGE)
    tree._parent = Mock(return_value=9)
    tree._creation_time = Mock(return_value=100)
    tree.continue_event.return_value = True
    tree.kill_on_exit.return_value = True
    return tree, start, process


def feed(tree, *events):
    pending = iter(events)

    def wait(pointer, _milliseconds):
        message = next(pending, None)
        if message is None:
            return False
        observed = pointer._obj
        observed.code, observed.pid, observed.tid = (
            message.code,
            message.pid,
            message.tid,
        )
        observed.data = message.data
        return True

    tree.wait.side_effect = wait


def run(tree):
    return tree.run(
        ["python.exe", "-m", "pytest"],
        cwd="checkout",
        environment={"PATH": "test"},
        timeout=2,
    )


def test_drained_debug_tree_reports_owned_images_exits_and_original_breakpoints(
    controlled_process,
):
    tree, start, process = controlled_process
    feed(tree, event(3), event(1), event(1), event(6), event(7), event(5))

    assert run(tree) == (
        ROOT,
        [debug.Spawn(ROOT, 9, 100, IMAGE), debug.Exit(ROOT, 300, 4)],
    )

    start.assert_called_once_with(
        ["python.exe", "-m", "pytest"],
        cwd="checkout",
        env={"PATH": "test"},
        creationflags=debug.DEBUG_PROCESS,
    )
    assert [args.args[-1] for args in tree.continue_event.call_args_list] == [
        debug.DBG_CONTINUE,
        debug.DBG_CONTINUE,
        debug.DBG_EXCEPTION_NOT_HANDLED,
        debug.DBG_CONTINUE,
        debug.DBG_CONTINUE,
        debug.DBG_CONTINUE,
    ]
    assert tree.wait.call_args.args[1] == 50
    tree.close.assert_called_once_with(41)
    tree.terminate.assert_not_called()
    process.kill.assert_not_called()


@pytest.mark.parametrize(
    ("failure", "reason", "owns_handle"),
    [
        ("cleanup-policy", "enforce owned process cleanup", False),
        ("deadline", "process tree did not drain", False),
        ("drain", "drain the owned process tree", True),
        ("duplicate-lifetime", "ambiguous Windows process lifetime", True),
        ("no-process-handle", "ambiguous Windows process lifetime", False),
        ("unexpected-process", "unattributed Windows debugger event", False),
        ("unknown-event", "unsupported Windows debugger event", True),
        ("continue", "continue an owned debug event", True),
        ("event-limit", "debugger event limit exceeded", True),
    ],
)
def test_debugger_failure_does_not_return_partial_records_and_terminates_only_owned_handles(
    controlled_process, monkeypatch, failure, reason, owns_handle
):
    tree, _, process = controlled_process
    if failure == "cleanup-policy":
        tree.kill_on_exit.return_value = False
    elif failure == "deadline":
        monkeypatch.setattr(debug, "monotonic", Mock(side_effect=[0, 3]))
        process.poll.return_value = 0
    elif failure == "drain":
        feed(tree, event(3))
    elif failure == "duplicate-lifetime":
        feed(tree, event(3), event(3, image_handle=31))
    elif failure == "no-process-handle":
        feed(tree, event(3, process_handle=0))
    elif failure == "unexpected-process":
        feed(tree, event(5, pid=ROOT + 1))
    elif failure == "unknown-event":
        feed(tree, event(3), event(99))
    elif failure == "continue":
        feed(tree, event(3))
        tree.continue_event.return_value = False
    else:
        feed(tree, event(3))
        monkeypatch.setattr(
            debug, "range", lambda _event_budget: range(1), raising=False
        )

    with pytest.raises(debug.ObservationUnavailable, match=reason):
        run(tree)

    if owns_handle:
        tree.terminate.assert_called_once_with(20, 1)
    else:
        tree.terminate.assert_not_called()
    if failure == "deadline":
        process.kill.assert_not_called()
    else:
        process.kill.assert_called_once_with()
    if failure in {"no-process-handle", "duplicate-lifetime"}:
        tree.close.assert_called_once_with(30 if failure == "no-process-handle" else 31)

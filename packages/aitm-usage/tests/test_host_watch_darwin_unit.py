"""Exercise FSEvents ownership and delivery with an inert native runtime.

The fake Thread runs the owner synchronously. The macOS native tests
`test_darwin_last_lost_root_retires_native_owner_without_waiting_for_close` and
`test_darwin_join_timeout_keeps_callback_until_verified_close` exercise
retirement and close with a live owner thread.
"""

import ctypes as ct
from contextlib import nullcontext
from pathlib import Path
from threading import Thread
from types import SimpleNamespace
from unittest.mock import Mock, call

import pytest

from aitm_usage import host_watch
from aitm_usage.host_watch import WatchError, WatchRoot
from aitm_usage.types import SourceRef

_ROOTS = (
    WatchRoot(
        SourceRef(f"hmac-sha256:{'a' * 64}:{'b' * 64}"), Path("/watch/first"), (1, 2)
    ),
    WatchRoot(
        SourceRef(f"hmac-sha256:{'a' * 64}:{'c' * 64}"), Path("/watch/second"), (1, 3)
    ),
)
_CORE_FOUNDATION = (
    ("CFRunLoopGetCurrent", 10),
    ("CFRunLoopWakeUp", None),
    ("CFRunLoopRunInMode", None),
    ("CFRetain", 10),
    ("CFRelease", None),
    ("CFStringCreateWithCString", 101),
    ("CFArrayCreate", 201),
)
_CORE_SERVICES = (
    ("FSEventStreamCreate", 301),
    ("FSEventStreamScheduleWithRunLoop", None),
    ("FSEventStreamStart", True),
    ("FSEventStreamStop", None),
    ("FSEventStreamInvalidate", None),
    ("FSEventStreamRelease", None),
)


@pytest.fixture
def darwin(monkeypatch):
    native = Mock()

    def library(symbols):
        exports = SimpleNamespace()
        for name, result in symbols:
            spy = Mock(return_value=result)
            native.attach_mock(spy, name)
            setattr(exports, name, spy)
        return exports

    libraries = {
        "CoreFoundation": library(_CORE_FOUNDATION),
        "CoreServices": library(_CORE_SERVICES),
    }
    load = Mock(side_effect=libraries.__getitem__)
    mode = Mock(return_value=20)

    class CFPointer(ct.c_void_p):
        @classmethod
        def in_dll(cls, library, symbol):
            return mode(library, symbol)

    monkeypatch.setattr(
        host_watch, "find_library", lambda name: name if name in libraries else None
    )
    monkeypatch.setattr(
        host_watch,
        "ct",
        SimpleNamespace(**(vars(ct) | {"CDLL": load, "c_void_p": CFPointer})),
    )

    ready_wait = Mock()
    thread = Mock(spec_set=Thread)
    thread.is_alive.return_value = False

    def make_thread(*, target, **_):
        ready = target.__self__.ready
        ready_wait.side_effect = lambda _timeout: ready.is_set()
        monkeypatch.setattr(ready, "wait", ready_wait)
        return thread

    thread_factory = Mock(side_effect=make_thread)

    def target():
        return thread_factory.call_args.kwargs["target"]

    def owner():
        return target().__self__

    thread.start.side_effect = lambda: target()()
    monkeypatch.setattr(host_watch, "Thread", thread_factory)

    def run_once(observe=None):
        def tick(*_):
            stop = owner().stop
            if stop.is_set():
                pytest.fail("FSEvents owner ran again after stop was requested")
            if observe is not None:
                observe()
            stop.set()

        native.CFRunLoopRunInMode.side_effect = tick

    run_once()

    chains = {root.path: ((1, 1, 0), (*root.identity, 0)) for root in _ROOTS}
    monkeypatch.setattr(
        host_watch, "_directory", lambda path: nullcontext((90, chains[path], ()))
    )
    roots = {root.key: host_watch._Root(root, chains[root.path]) for root in _ROOTS}
    receive = Mock()

    def start(*keys):
        # Construct the backend directly so missing native symbols fail startup.
        return host_watch._Darwin({key: roots[key] for key in keys}, receive)

    return SimpleNamespace(
        native=native,
        libraries=libraries,
        load=load,
        mode=mode,
        pointer=CFPointer,
        thread=thread,
        thread_factory=thread_factory,
        ready_wait=ready_wait,
        owner=owner,
        chains=chains,
        receive=receive,
        start=start,
        run_once=run_once,
    )


def _retire_stream(stream, array, path):
    return [
        call.FSEventStreamStop(stream),
        call.FSEventStreamInvalidate(stream),
        call.FSEventStreamRelease(stream),
        call.CFRelease(array),
        call.CFRelease(path),
    ]


@pytest.mark.parametrize("library", ["CoreFoundation", "CoreServices"])
def test_missing_runtime_fails_before_loading_native_code(darwin, library):
    del darwin.libraries[library]

    with pytest.raises(OSError, match="FSEvents runtime is unavailable"):
        darwin.start(_ROOTS[0].key)

    darwin.load.assert_not_called()
    darwin.thread_factory.assert_not_called()


def test_missing_export_fails_before_starting_owner(darwin):
    del darwin.libraries["CoreServices"].FSEventStreamStart

    with pytest.raises(AttributeError, match="FSEventStreamStart"):
        darwin.start(_ROOTS[0].key)

    darwin.thread_factory.assert_not_called()


def test_stream_watches_authorized_root_and_releases_native_custody(darwin):
    owner = darwin.start(_ROOTS[0].key)
    native = darwin.native

    assert darwin.load.call_args_list == [call("CoreFoundation"), call("CoreServices")]
    darwin.mode.assert_called_once_with(
        darwin.libraries["CoreFoundation"], "kCFRunLoopDefaultMode"
    )
    # ABI pin for the configured ctypes signatures.
    assert native.CFRetain.restype is darwin.pointer
    assert native.FSEventStreamCreate.argtypes == (
        darwin.pointer,
        host_watch._CALLBACK,
        darwin.pointer,
        darwin.pointer,
        ct.c_uint64,
        ct.c_double,
        ct.c_uint32,
    )
    assert native.FSEventStreamStart.restype is ct.c_bool
    native.CFRetain.assert_called_once_with(10)
    native.CFStringCreateWithCString.assert_called_once_with(
        None, b"/watch/first", 0x08000100
    )
    allocator, paths, count, callbacks = native.CFArrayCreate.call_args.args
    assert (allocator, [pointer.value for pointer in paths], count, callbacks) == (
        None,
        [101],
        1,
        None,
    )
    allocator, callback, context, array, from_id, latency, flags = (
        native.FSEventStreamCreate.call_args.args
    )
    assert (allocator, context, array, from_id, latency, flags) == (
        None,
        None,
        201,
        0xFFFFFFFFFFFFFFFF,
        0.05,
        0x14,
    )
    assert isinstance(callback, host_watch._CALLBACK)
    assert native.mock_calls[-9:] == [
        call.FSEventStreamScheduleWithRunLoop(301, 10, 20),
        call.FSEventStreamStart(301),
        call.CFRunLoopRunInMode(20, 0.05, False),
        *_retire_stream(301, 201, 101),
        call.CFRelease(10),
    ]
    assert owner.started
    assert not owner.alive()
    darwin.receive.assert_not_called()


@pytest.mark.parametrize(
    ("count", "flags", "expected"),
    [
        pytest.param(0, (), [], id="empty-batch"),
        pytest.param(2, (0x100, 0x400), [0x500], id="combined-flags"),
        pytest.param(1, (), [0x0F], id="null-flags"),
        pytest.param(4096, (0x100,), [0x100], id="largest-valid-batch"),
        pytest.param(4097, (0x100,), [0x0F], id="oversized-batch"),
    ],
)
def test_native_callback_delivers_one_bounded_hint(darwin, count, flags, expected):
    def deliver():
        callback = darwin.native.FSEventStreamCreate.call_args.args[1]
        native_flags = (ct.c_uint32 * count)(*flags) if flags else None
        callback(301, None, count, None, native_flags, None)

    darwin.run_once(deliver)
    key = _ROOTS[0].key

    darwin.start(key)

    assert darwin.receive.call_args_list == [call(key, flags) for flags in expected]


@pytest.mark.parametrize(
    "retry_failure", [False, True], ids=["recovers", "retry-fails"]
)
@pytest.mark.filterwarnings("error::pytest.PytestUnraisableExceptionWarning")
def test_native_callback_reconciles_if_consumer_raises(darwin, retry_failure):
    def deliver():
        callback = darwin.native.FSEventStreamCreate.call_args.args[1]
        callback(301, None, 1, None, (ct.c_uint32 * 1)(0x100), None)

    darwin.run_once(deliver)
    darwin.receive.side_effect = [
        ValueError("consumer failed"),
        OSError("retry failed") if retry_failure else None,
    ]
    key = _ROOTS[0].key

    darwin.start(key)

    assert darwin.receive.call_args_list == [call(key, 0x100), call(key, 0x0F)]


@pytest.mark.parametrize(
    ("symbol", "released"),
    [
        pytest.param("CFStringCreateWithCString", [], id="string"),
        pytest.param("CFArrayCreate", [call.CFRelease(101)], id="array"),
        pytest.param(
            "FSEventStreamCreate",
            [call.CFRelease(201), call.CFRelease(101)],
            id="stream",
        ),
        pytest.param(
            "FSEventStreamStart", _retire_stream(301, 201, 101)[1:], id="start"
        ),
    ],
)
def test_failed_stream_setup_reconciles_and_releases_acquired_resources(
    darwin, symbol, released
):
    getattr(darwin.native, symbol).return_value = 0
    keys = tuple(root.key for root in _ROOTS)

    with pytest.raises(WatchError, match="FSEvents did not start"):
        darwin.start(*keys)

    assert darwin.receive.call_args_list == [call(key, 0x0F) for key in keys]
    failure = next(
        index
        for index, interaction in enumerate(darwin.native.mock_calls)
        if interaction[0] == symbol
    )
    assert darwin.native.mock_calls[failure + 1 :] == [*released, call.CFRelease(10)]
    darwin.thread.join.assert_called_once_with(2)


@pytest.mark.parametrize(
    "symbol", ["CFRunLoopGetCurrent", "CFRetain"], ids=["no-loop", "no-retain"]
)
def test_owner_cannot_start_without_retained_run_loop(darwin, symbol):
    getattr(darwin.native, symbol).return_value = 0

    with pytest.raises(WatchError, match="FSEvents did not start"):
        darwin.start(_ROOTS[0].key)

    darwin.native.FSEventStreamCreate.assert_not_called()
    darwin.native.CFRelease.assert_not_called()
    darwin.thread.join.assert_called_once_with(2)


def test_changed_root_during_startup_reconciles_and_retires_stream(darwin):
    first, second = _ROOTS
    darwin.chains[first.path] = ((1, 1, 0), (1, 4, 0))

    with pytest.raises(WatchError, match="FSEvents did not start"):
        darwin.start(first.key, second.key)

    assert darwin.receive.call_args_list == [
        call(first.key, 0x0F),
        call(second.key, 0x0F),
    ]
    assert darwin.native.mock_calls[-6:] == [
        *_retire_stream(301, 201, 101),
        call.CFRelease(10),
    ]
    darwin.native.CFRunLoopRunInMode.assert_not_called()


def test_startup_timeout_requests_shutdown_and_joins_owner(darwin):
    darwin.thread.start.side_effect = None

    with pytest.raises(WatchError, match="FSEvents did not start"):
        darwin.start(_ROOTS[0].key)

    darwin.ready_wait.assert_called_once_with(2)
    assert darwin.owner().stop.is_set()
    darwin.thread.join.assert_called_once_with(2)
    assert not darwin.native.mock_calls


def test_drop_wakes_owner_and_retires_only_the_requested_stream(darwin):
    first, second = _ROOTS
    native = darwin.native
    native.CFStringCreateWithCString.side_effect = [101, 102]
    native.CFArrayCreate.side_effect = [201, 202]
    native.FSEventStreamCreate.side_effect = [301, 302]

    pending_drops = iter(((first.key,), (first.key, second.key)))

    def run_step(*_):
        owner = darwin.owner()
        for key in next(pending_drops):
            owner.drop(key)

    native.CFRunLoopRunInMode.side_effect = run_step

    darwin.start(first.key, second.key)

    assert native.mock_calls[-16:] == [
        call.CFRunLoopRunInMode(20, 0.05, False),
        call.CFRunLoopWakeUp(10),
        *_retire_stream(301, 201, 101),
        call.CFRunLoopRunInMode(20, 0.05, False),
        call.CFRunLoopWakeUp(10),
        call.CFRunLoopWakeUp(10),
        *_retire_stream(302, 202, 102),
        call.CFRelease(10),
    ]


def test_run_loop_failure_reconciles_and_retires_existing_stream(darwin):
    darwin.native.CFRunLoopRunInMode.side_effect = ValueError("loop failed")
    key = _ROOTS[0].key

    darwin.start(key)

    darwin.receive.assert_called_once_with(key, 0x0F)
    assert darwin.native.mock_calls[-6:] == [
        *_retire_stream(301, 201, 101),
        call.CFRelease(10),
    ]


def test_close_preserves_callbacks_until_owner_has_joined(darwin):
    owner = darwin.start(_ROOTS[0].key)
    callback = darwin.native.FSEventStreamCreate.call_args.args[1]
    owner.stop.clear()
    darwin.thread.is_alive.return_value = True

    with pytest.raises(WatchError, match="owner did not retire"):
        owner.close()

    assert owner.stop.is_set()
    assert owner.alive()
    assert owner._callbacks == [callback]

    darwin.thread.is_alive.return_value = False
    owner.close()

    assert darwin.thread.join.call_args_list == [call(2), call(2)]
    assert not owner.alive()
    assert not owner._callbacks
    darwin.native.CFRunLoopWakeUp.assert_not_called()

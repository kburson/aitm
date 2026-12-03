"""Exercise watch parsing and dispatch with recorded inputs and inert handles."""

import errno
import struct
from contextlib import nullcontext
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from host_watch_cases import _observed_watch

from aitm_usage import host_watch
from aitm_usage.host_watch import WatchError, WatchEvent, WatchKind, WatchRoot, WatchSet
from aitm_usage.types import SourceRef


def _linux_record(descriptor, flags, name=b""):
    return struct.pack("=iIII", descriptor, flags, 0, len(name)) + name


def _read_linux_observation(monkeypatch, observation):
    watcher = object.__new__(host_watch._Linux)
    watcher.fd = 30
    monkeypatch.setattr(
        host_watch, "os", SimpleNamespace(read=Mock(side_effect=[observation]))
    )
    return watcher.read()


def test_linux_read_decodes_ordered_records(monkeypatch):
    data = _linux_record(7, 0x02, b"x\0\0\0") + _linux_record(9, 0x04)

    assert _read_linux_observation(monkeypatch, data) == ((7, 0x02), (9, 0x04))


def test_linux_read_would_block_has_no_event(monkeypatch):
    assert _read_linux_observation(monkeypatch, BlockingIOError()) == ()


@pytest.mark.parametrize(
    "data",
    [
        pytest.param(b"", id="eof"),
        pytest.param(_linux_record(7, 0x02) + b"\0", id="short-header"),
        pytest.param(
            _linux_record(7, 0x02) + struct.pack("=iIII", 9, 0x04, 0, 4) + b"x",
            id="truncated-name",
        ),
        pytest.param(
            _linux_record(7, 0x02) + _linux_record(-1, 0x4000),
            id="overflow-flag",
        ),
    ],
)
def test_linux_read_incomplete_or_lost_batch_requires_reconciliation(monkeypatch, data):
    assert _read_linux_observation(monkeypatch, data) == ((-1, 0x4000),)


_WATCH_ROOTS = (
    WatchRoot(
        SourceRef(f"hmac-sha256:{'a' * 64}:{'b' * 64}"), Path("/watch/a"), (1, 2)
    ),
    WatchRoot(
        SourceRef(f"hmac-sha256:{'a' * 64}:{'c' * 64}"), Path("/watch/b"), (1, 3)
    ),
)


@pytest.fixture
def watch_directories(monkeypatch):
    directories = {root.path: ((1, 1, 0), (*root.identity, 0)) for root in _WATCH_ROOTS}

    def directory(path):
        observation = directories[path]
        if isinstance(observation, OSError):
            raise observation
        return nullcontext((90, observation, ()))

    monkeypatch.setattr(host_watch, "_directory", directory)
    return directories


@pytest.fixture
def linux_io(monkeypatch):
    poller = SimpleNamespace(
        register=Mock(),
        poll=Mock(return_value=((30, 1),)),
    )
    os = SimpleNamespace(
        O_NONBLOCK=1,
        O_CLOEXEC=2,
        pipe2=lambda _flags: (31, 32),
        write=Mock(),
        close=Mock(),
    )
    monkeypatch.setattr(host_watch, "platform", SimpleNamespace(system=lambda: "Linux"))
    monkeypatch.setattr(
        host_watch, "select", SimpleNamespace(poll=lambda: poller, POLLIN=1)
    )
    monkeypatch.setattr(host_watch, "os", os)
    return poller, os


@pytest.fixture
def observed_linux(monkeypatch, watch_directories, linux_io):
    roots = _WATCH_ROOTS
    native = SimpleNamespace(
        fd=30,
        watches={7: (roots[0].key,), 9: (roots[1].key,)},
        fallback=set(),
        read=Mock(),
        enroll=Mock(),
        rebuild=Mock(),
        drop=Mock(),
        close=Mock(),
    )
    monkeypatch.setattr(host_watch, "_Linux", lambda *_: native)
    monkeypatch.setattr(host_watch, "monotonic", lambda: 0.0)
    with WatchSet(roots, fallback_interval=2) as watches:
        assert watches._linux is native and not native.fallback
        assert watches.events(0) == tuple(
            WatchEvent(root.key, WatchKind.RECONCILE, "startup") for root in roots
        )
        yield watches, native


def test_linux_watch_dispatch_routes_change_and_enrollment(observed_linux):
    watches, native = observed_linux
    changed, enrolled = _WATCH_ROOTS
    native.read.return_value = ((7, 0x02), (9, 0x40000100), (99, 0x04))

    assert watches.events(0) == (
        WatchEvent(enrolled.key, WatchKind.RECONCILE, "enrollment"),
        WatchEvent(changed.key, WatchKind.CHANGED),
    )
    native.enroll.assert_called_once_with(enrolled.key)
    native.rebuild.assert_not_called()


@pytest.mark.parametrize(
    "observation",
    [
        pytest.param(((-1, 0x4000),), id="overflow"),
        pytest.param(OSError("read failed"), id="read-error"),
    ],
)
def test_linux_watch_dispatch_reconciles_all_roots_on_loss(observed_linux, observation):
    watches, native = observed_linux
    first, second = _WATCH_ROOTS
    native.read.side_effect = [observation]

    assert watches.events(0) == (
        WatchEvent(first.key, WatchKind.RECONCILE, "overflow"),
        WatchEvent(second.key, WatchKind.RECONCILE, "overflow"),
    )
    native.rebuild.assert_called_once_with()
    native.enroll.assert_not_called()


@pytest.mark.parametrize(
    ("flags", "kind", "reason"),
    [
        pytest.param(0, WatchKind.CHANGED, None, id="normal"),
        pytest.param(0x02, WatchKind.RECONCILE, "native-rescan", id="known-loss"),
        pytest.param(0x01, WatchKind.RECONCILE, "native-rescan", id="must-scan"),
        pytest.param(0x04, WatchKind.RECONCILE, "native-rescan", id="kernel-drop"),
        pytest.param(0x08, WatchKind.RECONCILE, "native-rescan", id="event-wrap"),
        pytest.param(0x20, WatchKind.RECONCILE, "native-rescan", id="root-changed"),
        pytest.param(0x40, WatchKind.RECONCILE, "native-rescan", id="mount"),
        pytest.param(0x80, WatchKind.RECONCILE, "native-rescan", id="unmount"),
        pytest.param(
            0x80000000, WatchKind.RECONCILE, "native-rescan", id="unknown-bit"
        ),
    ],
)
def test_darwin_hint_preserves_changed_and_rescan_meanings(
    monkeypatch, flags, kind, reason
):
    observed = _observed_watch(monkeypatch, "root")
    key = observed.roots[0].key
    with observed.watches as watches:
        assert watches.events(0) == (WatchEvent(key, WatchKind.RECONCILE, "startup"),)

        observed.notify(key, flags)

        assert watches.events(0) == (WatchEvent(key, kind, reason),)


def test_bounded_queue_preserves_existing_hint_and_marks_extra_root(monkeypatch):
    observed = _observed_watch(monkeypatch, "first", "extra", max_events=1)
    first, extra = (root.key for root in observed.roots)

    with observed.watches as watches:
        assert watches.events(0) == (
            WatchEvent(first, WatchKind.RECONCILE, "startup"),
            WatchEvent(extra, WatchKind.RECONCILE, "startup"),
        )

        observed.notify(first, 0)
        observed.notify(first, 0)
        observed.notify(extra, 0)

        assert watches.events(0) == (
            WatchEvent(extra, WatchKind.RECONCILE, "queue-bound"),
            WatchEvent(first, WatchKind.CHANGED),
        )
        assert watches.events(0) == ()


def test_watch_root_refuses_relative_path():
    with pytest.raises(WatchError, match="Invalid authorized watch root"):
        replace(_WATCH_ROOTS[0], path=Path("relative"))


@pytest.mark.parametrize("roots", [(), list(_WATCH_ROOTS)], ids=["empty", "mutable"])
def test_watch_set_refuses_invalid_root_collection(roots):
    with pytest.raises(WatchError, match="Expected bounded authorized watch roots"):
        WatchSet(roots)


@pytest.mark.parametrize(
    ("observation", "reason"),
    [
        pytest.param(((1, 1, 0), (1, 99, 0)), "identity changed", id="replaced"),
        pytest.param(
            FileNotFoundError(errno.ENOENT, "missing"), "unavailable", id="missing"
        ),
    ],
)
def test_watch_set_refuses_unavailable_or_replaced_root(
    monkeypatch, watch_directories, observation, reason
):
    root = _WATCH_ROOTS[0]
    watch_directories[root.path] = observation
    select_platform = Mock(
        side_effect=AssertionError("unapproved root reached a backend")
    )
    monkeypatch.setattr(host_watch, "platform", SimpleNamespace(system=select_platform))

    with pytest.raises(WatchError, match=reason):
        WatchSet((root,))


_WATCH_LIMITS = (
    ("max_events", 256),
    ("max_directories_per_root", 1024),
    ("max_directories", 4096),
    ("max_scan_entries", 32768),
)


@pytest.mark.parametrize(
    "options",
    [
        pytest.param({"max_events": 0}, id="zero-queue"),
        pytest.param({"max_directories": 4097}, id="oversized-descriptor-budget"),
        pytest.param({"fallback_interval": float("nan")}, id="invalid-fallback-clock"),
        *(
            pytest.param({name: value}, id=f"{name}-{case}")
            for name, cap in _WATCH_LIMITS
            for case, value in (
                ("zero", 0),
                ("too-large", cap + 1),
                ("bool", True),
                ("float", 1.0),
            )
            if (name, case)
            not in {("max_events", "zero"), ("max_directories", "too-large")}
        ),
        *(
            pytest.param({"fallback_interval": value}, id=f"fallback-{case}")
            for case, value in (
                ("zero", 0),
                ("negative", -1),
                ("over-cap", 30.0001),
                ("infinite", float("inf")),
                ("string", "1"),
            )
        ),
    ],
)
def test_watch_set_refuses_invalid_resource_limits(monkeypatch, options):
    directory = Mock(side_effect=AssertionError("invalid limits reached admission"))
    monkeypatch.setattr(host_watch, "_directory", directory)

    with pytest.raises(WatchError, match="Invalid watch resource bounds"):
        WatchSet(_WATCH_ROOTS, **options)

    directory.assert_not_called()


def test_watch_set_refuses_unsupported_platform(monkeypatch, watch_directories):
    monkeypatch.setattr(host_watch, "platform", SimpleNamespace(system=lambda: "Other"))

    with pytest.raises(WatchError, match="Native watch platform is unsupported"):
        WatchSet(_WATCH_ROOTS)


def test_linux_startup_releases_both_wake_descriptors_on_failure(
    monkeypatch, watch_directories, linux_io
):
    _, os = linux_io
    error = WatchError("watch enrollment failed")
    monkeypatch.setattr(host_watch, "_Linux", Mock(side_effect=error))

    with pytest.raises(WatchError, match="watch enrollment failed") as exc:
        WatchSet(_WATCH_ROOTS)

    assert exc.value is error
    os.write.assert_called_once_with(32, b"\0")
    assert [entry.args for entry in os.close.call_args_list] == [(31,), (32,)]


def test_darwin_unavailable_runtime_switches_to_periodic_reconciliation(
    monkeypatch, watch_directories
):
    clock = Mock(return_value=0.0)
    monkeypatch.setattr(host_watch, "monotonic", clock)
    monkeypatch.setattr(
        host_watch, "platform", SimpleNamespace(system=lambda: "Darwin")
    )
    monkeypatch.setattr(
        host_watch, "_Darwin", Mock(side_effect=OSError("missing runtime"))
    )

    with WatchSet(_WATCH_ROOTS, fallback_interval=2) as watches:
        assert watches.events(0) == tuple(
            WatchEvent(root.key, WatchKind.RECONCILE, "startup")
            for root in _WATCH_ROOTS
        )
        clock.return_value = 1.99
        assert watches.events(0) == ()
        clock.return_value = 2.0
        assert set(watches.events(0)) == {
            WatchEvent(root.key, WatchKind.RECONCILE, "fallback")
            for root in _WATCH_ROOTS
        }
        assert watches.events(0) == ()
        clock.return_value = 4.0
        assert set(watches.events(0)) == {
            WatchEvent(root.key, WatchKind.RECONCILE, "fallback")
            for root in _WATCH_ROOTS
        }


def test_darwin_stopped_backend_reconciles_surviving_roots(monkeypatch):
    clock = Mock(return_value=0.0)
    monkeypatch.setattr(host_watch, "monotonic", clock)
    observed = _observed_watch(monkeypatch, "lost", "healthy")
    lost, healthy = observed.roots
    with observed.watches as watches:
        assert len(watches.events(0)) == 2
        clock.return_value = 1.0
        observed.native.alive.return_value = False
        observed.directories[lost.path] = FileNotFoundError(errno.ENOENT, "root moved")

        assert watches.events(0) == (
            WatchEvent(lost.key, WatchKind.ROOT_LOST),
            WatchEvent(healthy.key, WatchKind.RECONCILE, "fallback"),
        )


def test_callback_contention_preserves_reconcile_and_replaces_ordinary_hints(
    monkeypatch,
):
    observed = _observed_watch(monkeypatch, "rescan", "ordinary")
    rescan, ordinary = (root.key for root in observed.roots)
    with observed.watches as watches:
        assert len(watches.events(0)) == 2
        observed.notify(rescan, 0x02)
        observed.notify(rescan, 0)
        observed.notify(ordinary, 0)
        with monkeypatch.context() as patches:
            busy = Mock(return_value=False)
            patches.setattr(watches._condition, "acquire", busy)
            observed.notify(ordinary, 0)
            busy.assert_called_once_with(blocking=False)

        assert watches.events(0) == (
            WatchEvent(rescan, WatchKind.RECONCILE, "native-rescan"),
            WatchEvent(ordinary, WatchKind.RECONCILE, "callback-pressure"),
        )
        assert watches.events(0) == ()


def test_linux_terminal_root_is_retired_before_pending_watch_read(
    observed_linux, watch_directories
):
    watches, native = observed_linux
    lost = _WATCH_ROOTS[0]
    native.read.return_value = ((7, 0x02),)
    watch_directories[lost.path] = FileNotFoundError(errno.ENOENT, "root moved")

    assert watches.events(0) == (WatchEvent(lost.key, WatchKind.ROOT_LOST),)
    native.drop.assert_called_once_with(lost.key)
    native.read.assert_not_called()


@pytest.mark.parametrize("state", ["wake-only", "no-descriptor", "closing"])
def test_linux_wait_ignores_non_native_readiness(observed_linux, linux_io, state):
    watches, native = observed_linux
    poller, _ = linux_io

    def poll(_timeout):
        if state == "closing":
            watches._closing.set()
        return ((30 if state == "closing" else 31, 1),)

    poller.poll.side_effect = poll
    if state == "no-descriptor":
        native.fd = -1

    assert watches.events(0) == ()
    native.read.assert_not_called()
    assert [entry.args[0] for entry in poller.register.call_args_list] == (
        [31] if state == "no-descriptor" else [31, 30]
    )


def test_events_refuse_invalid_timeout_and_stay_empty_after_close(monkeypatch):
    observed = _observed_watch(monkeypatch, "root")
    with observed.watches as watches:
        with pytest.raises(WatchError, match="Invalid watch wait"):
            watches.events(-1)
        assert len(watches.events(0)) == 1
    wake_consumer = Mock()
    monkeypatch.setattr(watches._condition, "notify_all", wake_consumer)

    observed.notify(observed.roots[0].key, 0)

    wake_consumer.assert_not_called()
    assert watches.events(0) == ()


@pytest.mark.parametrize(
    "changes",
    [
        pytest.param({"path": Path("/watch/../elsewhere")}, id="parent-traversal"),
        pytest.param({"path": Path("/watch/invalid\0name")}, id="nul"),
        pytest.param({"identity": (-1, 2)}, id="negative-device"),
        pytest.param({"identity": (1,)}, id="short-identity"),
        pytest.param({"identity": (1, 2, 3)}, id="long-identity"),
        pytest.param({"identity": (1, True)}, id="bool-inode"),
        pytest.param({"identity": (1, 2.0)}, id="noninteger-inode"),
        pytest.param({"identity": [1, 2]}, id="mutable-identity"),
        pytest.param({"key": _WATCH_ROOTS[0].key.value}, id="untyped-key"),
        pytest.param({"path": "/watch/a"}, id="untyped-path"),
    ],
)
def test_watch_root_refuses_each_invalid_coordinate(changes):
    with pytest.raises(WatchError, match="Invalid authorized watch root"):
        replace(_WATCH_ROOTS[0], **changes)


def test_watch_set_refuses_duplicate_key_for_distinct_roots(
    monkeypatch, watch_directories
):
    first, second = _WATCH_ROOTS
    select_platform = Mock(
        side_effect=AssertionError("duplicate key reached a backend")
    )
    monkeypatch.setattr(host_watch, "platform", SimpleNamespace(system=select_platform))

    with pytest.raises(WatchError, match="Duplicate or invalid authorized watch root"):
        WatchSet((first, replace(second, key=first.key)))

    select_platform.assert_not_called()


def test_watch_set_rejects_more_than_32_roots_before_reading_directories(monkeypatch):
    roots = tuple(
        WatchRoot(
            SourceRef(f"hmac-sha256:{'a' * 64}:{index:064x}"),
            Path(f"/watch/root-{index}"),
            (1, index),
        )
        for index in range(1, 34)
    )
    directory = Mock(side_effect=AssertionError("too many roots reached admission"))
    monkeypatch.setattr(host_watch, "_directory", directory)

    with pytest.raises(WatchError, match="Expected bounded authorized watch roots"):
        WatchSet(roots)

    directory.assert_not_called()


@pytest.mark.parametrize(
    ("name", "cap"),
    (*_WATCH_LIMITS, ("fallback_interval", 30)),
    ids=[name for name, _ in _WATCH_LIMITS] + ["fallback_interval"],
)
def test_watch_set_accepts_exact_resource_limits(
    monkeypatch, watch_directories, name, cap
):
    native = Mock()
    native.alive.return_value = True
    monkeypatch.setattr(host_watch, "_Darwin", Mock(return_value=native))
    monkeypatch.setattr(
        host_watch, "platform", SimpleNamespace(system=lambda: "Darwin")
    )

    with WatchSet((_WATCH_ROOTS[0],), **{name: cap}) as watches:
        assert watches._darwin is native and not watches._fallback
        assert watches.events(0) == (
            WatchEvent(_WATCH_ROOTS[0].key, WatchKind.RECONCILE, "startup"),
        )


@pytest.mark.parametrize(
    "timeout",
    [
        pytest.param(float("nan"), id="nan"),
        pytest.param(float("inf"), id="infinite"),
        pytest.param(-0.001, id="negative"),
        pytest.param("1", id="string"),
        pytest.param(True, id="bool"),
    ],
)
def test_events_refuse_invalid_wait_before_polling(observed_linux, linux_io, timeout):
    watches, _ = observed_linux
    poller, _ = linux_io

    with pytest.raises(WatchError, match="Invalid watch wait"):
        watches.events(timeout)

    poller.poll.assert_not_called()


def test_pending_reconcile_suppresses_a_later_change_without_callback_pressure(
    monkeypatch,
):
    observed = _observed_watch(monkeypatch, "root")
    key = observed.roots[0].key
    with observed.watches as watches:
        assert watches.events(0) == (WatchEvent(key, WatchKind.RECONCILE, "startup"),)

        observed.notify(key, 0x02)
        observed.notify(key, 0)

        assert watches.events(0) == (
            WatchEvent(key, WatchKind.RECONCILE, "native-rescan"),
        )
        assert watches.events(0) == ()


def test_root_lost_before_first_drain_has_no_startup_hint(monkeypatch):
    observed = _observed_watch(monkeypatch, "lost", "healthy")
    lost, healthy = observed.roots
    with observed.watches as watches:
        observed.directories[lost.path] = FileNotFoundError(errno.ENOENT, "root moved")

        assert watches.events(0) == (
            WatchEvent(healthy.key, WatchKind.RECONCILE, "startup"),
            WatchEvent(lost.key, WatchKind.ROOT_LOST),
        )
        observed.native.drop.assert_called_once_with(lost.key)


def test_root_replaced_by_nondirectory_emits_replacement(monkeypatch):
    observed = _observed_watch(monkeypatch, "root")
    root = observed.roots[0]
    with observed.watches as watches:
        assert watches.events(0) == (
            WatchEvent(root.key, WatchKind.RECONCILE, "startup"),
        )
        observed.directories[root.path] = NotADirectoryError(
            errno.ENOTDIR, "not a directory"
        )

        assert watches.events(0) == (WatchEvent(root.key, WatchKind.ROOT_REPLACED),)
        assert watches.events(0) == ()


@pytest.mark.parametrize(
    ("mask", "kind", "reason"),
    [
        pytest.param(0x100, WatchKind.CHANGED, None, id="file-create"),
        pytest.param(0x80, WatchKind.CHANGED, None, id="file-move-in"),
        *(
            pytest.param(mask, WatchKind.RECONCILE, "enrollment", id=name)
            for mask, name in (
                (0x40000100, "directory-create"),
                (0x40000080, "directory-move-in"),
                (0x40000040, "directory-move-out"),
                (0x40000200, "directory-delete"),
                (0x400, "delete-self"),
                (0x800, "move-self"),
                (0x2000, "unmount"),
                (0x8000, "ignored"),
            )
        ),
    ],
)
def test_linux_dispatch_enrolls_only_directory_or_root_changes(
    observed_linux, mask, kind, reason
):
    watches, native = observed_linux
    key = _WATCH_ROOTS[0].key
    native.read.return_value = ((7, mask),)

    assert watches.events(0) == (WatchEvent(key, kind, reason),)
    if kind is WatchKind.RECONCILE:
        native.enroll.assert_called_once_with(key)
    else:
        native.enroll.assert_not_called()


def test_linux_rechecks_root_after_read_before_dispatching_stale_hint(
    monkeypatch, observed_linux, watch_directories
):
    watches, native = observed_linux
    lost, healthy = _WATCH_ROOTS

    def read():
        watch_directories[lost.path] = FileNotFoundError(errno.ENOENT, "root moved")
        return ((7, 0x02), (9, 0x02))

    def retire(key):
        assert key == lost.key
        del native.watches[7]

    native.read.side_effect = read
    native.drop.side_effect = retire
    enqueue = Mock(wraps=watches._enqueue)
    monkeypatch.setattr(watches, "_enqueue", enqueue)

    assert watches.events(0) == (
        WatchEvent(lost.key, WatchKind.ROOT_LOST),
        WatchEvent(healthy.key, WatchKind.CHANGED),
    )
    # The later public recheck can remove an already queued stale CHANGED.
    assert [entry.args[0] for entry in enqueue.call_args_list] == [
        WatchEvent(lost.key, WatchKind.ROOT_LOST),
        WatchEvent(healthy.key, WatchKind.CHANGED),
    ]
    native.drop.assert_called_once_with(lost.key)


def test_darwin_rechecks_root_after_wait_without_a_native_hint(monkeypatch):
    clock = Mock(return_value=0.0)
    monkeypatch.setattr(host_watch, "monotonic", clock)
    observed = _observed_watch(monkeypatch, "lost")
    (lost,) = observed.roots

    def wait(_timeout):
        watch_error = FileNotFoundError(errno.ENOENT, "root moved")
        observed.directories[lost.path] = watch_error
        clock.return_value = 0.1

    with observed.watches as watches:
        assert watches.events(0) == (
            WatchEvent(lost.key, WatchKind.RECONCILE, "startup"),
        )
        wait_spy = Mock(side_effect=wait)
        monkeypatch.setattr(watches._condition, "wait", wait_spy)

        assert watches.events(0.1) == (WatchEvent(lost.key, WatchKind.ROOT_LOST),)
        wait_spy.assert_called_once_with(0.1)
        observed.native.drop.assert_called_once_with(lost.key)


@pytest.mark.parametrize(
    ("timeout", "fallback", "milliseconds"),
    [
        pytest.param(0, False, 0, id="zero"),
        pytest.param(0.0004, False, 1, id="round-up"),
        pytest.param(3600, False, 30000, id="hard-cap"),
        pytest.param(10, True, 2000, id="fallback-cap"),
    ],
)
def test_linux_wait_honors_requested_and_fallback_deadlines(
    observed_linux, linux_io, timeout, fallback, milliseconds
):
    watches, native = observed_linux
    poller, _ = linux_io
    poller.poll.return_value = ()
    if fallback:
        native.fallback.add(_WATCH_ROOTS[0].key)

    assert watches.events(timeout) == ()

    poller.poll.assert_called_once_with(milliseconds)
    native.read.assert_not_called()


def test_closing_linux_watch_set_retires_backend_and_wake_handles(
    observed_linux, linux_io
):
    watches, native = observed_linux
    _, os = linux_io

    watches.close()

    native.close.assert_called_once_with()
    os.write.assert_called_once_with(32, b"\0")
    assert [entry.args for entry in os.close.call_args_list] == [(31,), (32,)]


def test_explicit_linux_backend_ignores_ambient_platform(
    monkeypatch, watch_directories, linux_io
):
    from aitm_usage.host_watch import WatchPlatform

    def ambient():
        pytest.fail("explicit backend queried ambient platform")

    monkeypatch.setattr(host_watch, "platform", SimpleNamespace(system=ambient))
    native = SimpleNamespace(fd=-1, fallback=set(), drop=Mock(), close=Mock())
    selected = Mock(return_value=native)
    monkeypatch.setattr(host_watch, "_Linux", selected)
    with WatchSet((_WATCH_ROOTS[0],), backend=WatchPlatform.LINUX) as watches:
        assert watches.events(0)[0].reason == "startup"
    selected.assert_called_once()
    native.close.assert_called_once()
    assert linux_io[1].close.call_count == 2


def test_explicit_linux_backend_requires_wake_pipe(
    monkeypatch, watch_directories, linux_io
):
    from aitm_usage.host_watch import WatchPlatform

    monkeypatch.delattr(linux_io[1], "pipe2")
    selected = Mock()
    monkeypatch.setattr(host_watch, "_Linux", selected)
    with pytest.raises(WatchError, match="wake pipe"):
        WatchSet((_WATCH_ROOTS[0],), backend=WatchPlatform.LINUX)
    selected.assert_not_called()

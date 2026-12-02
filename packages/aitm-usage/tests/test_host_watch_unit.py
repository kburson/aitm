"""Exercise watch parsing and dispatch with recorded inputs and inert handles."""

import struct
from contextlib import nullcontext
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from test_host_watch import _observed_watch

from aitm_usage import host_watch
from aitm_usage.host_watch import WatchEvent, WatchKind, WatchRoot, WatchSet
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


@pytest.fixture
def observed_linux(monkeypatch):
    roots = (
        WatchRoot(
            SourceRef(f"hmac-sha256:{'a' * 64}:{'b' * 64}"), Path("/watch/a"), (1, 2)
        ),
        WatchRoot(
            SourceRef(f"hmac-sha256:{'a' * 64}:{'c' * 64}"), Path("/watch/b"), (1, 3)
        ),
    )
    directories = {root.path: ((1, 1, 0), (*root.identity, 0)) for root in roots}
    native = SimpleNamespace(
        fd=30,
        watches={7: (roots[0].key,), 9: (roots[1].key,)},
        fallback=set(),
        read=Mock(),
        enroll=Mock(),
        rebuild=Mock(),
        close=Mock(),
    )
    poller = SimpleNamespace(
        register=Mock(),
        poll=Mock(return_value=((30, 1),)),
    )
    monkeypatch.setattr(
        host_watch, "_directory", lambda path: nullcontext((90, directories[path], ()))
    )
    monkeypatch.setattr(host_watch, "_Linux", lambda *_: native)
    monkeypatch.setattr(host_watch, "monotonic", lambda: 0.0)
    monkeypatch.setattr(host_watch, "platform", SimpleNamespace(system=lambda: "Linux"))
    monkeypatch.setattr(
        host_watch, "select", SimpleNamespace(poll=lambda: poller, POLLIN=1)
    )
    monkeypatch.setattr(
        host_watch,
        "os",
        SimpleNamespace(
            O_NONBLOCK=1,
            O_CLOEXEC=2,
            pipe2=lambda _flags: (31, 32),
            write=Mock(),
            close=Mock(),
        ),
    )
    with WatchSet(roots) as watches:
        assert watches.events(0) == tuple(
            WatchEvent(root.key, WatchKind.RECONCILE, "startup") for root in roots
        )
        yield watches, roots, native


def test_linux_watch_dispatch_routes_change_and_enrollment(observed_linux):
    watches, (changed, enrolled), native = observed_linux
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
    watches, (first, second), native = observed_linux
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

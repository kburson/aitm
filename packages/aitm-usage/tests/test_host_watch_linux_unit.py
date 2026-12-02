"""Exercise Linux watch enrollment and custody without native resources."""

import ctypes
import errno
import os
from contextlib import nullcontext
from dataclasses import dataclass
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, call, patch

import pytest

from aitm_usage import host_watch
from aitm_usage.host_watch import WatchRoot
from aitm_usage.types import SourceRef


@dataclass(frozen=True)
class Directory:
    root: WatchRoot
    chain: tuple[tuple[int, int, int], ...]
    fd: int
    watch: int


class _NativeBindings(SimpleNamespace):
    def __getattr__(self, name):
        raise AssertionError(f"Native fixture has no stub for {name}")


@pytest.fixture(scope="module")
def topology():
    parent = Directory(
        WatchRoot(
            SourceRef(f"hmac-sha256:{'a' * 64}:{'b' * 64}"), Path("/watch"), (1, 2)
        ),
        ((1, 1, 0), (1, 2, 0)),
        90,
        7,
    )
    child = Directory(
        WatchRoot(
            SourceRef(f"hmac-sha256:{'a' * 64}:{'c' * 64}"),
            Path("/watch/nested"),
            (1, 3),
        ),
        (*parent.chain, (1, 3, 0)),
        91,
        8,
    )
    return parent, child


@pytest.fixture
def native(monkeypatch, topology):
    parent, child = topology
    paths = {item.root.path: item for item in topology}
    proc_paths = {os.fsencode(f"/proc/self/fd/{item.fd}"): item for item in topology}
    file_entry = SimpleNamespace(name="note", is_dir=Mock(return_value=False))
    dir_entry = SimpleNamespace(name="nested", is_dir=Mock(return_value=True))
    entries = {parent.fd: (file_entry, dir_entry), child.fd: ()}

    def snapshot(path):
        item = paths[path]
        return nullcontext((item.fd, item.chain, ()))

    def scan(fd):
        return nullcontext(entries[fd])

    native = SimpleNamespace(
        inotify_init1=Mock(side_effect=(30, 31)),
        inotify_add_watch=Mock(
            side_effect=lambda _fd, path, _mask: proc_paths[path].watch
        ),
        inotify_rm_watch=Mock(return_value=0),
        directory=Mock(side_effect=snapshot),
        scandir=Mock(side_effect=scan),
        close=Mock(),
        clock=Mock(return_value=0.0),
        get_errno=Mock(return_value=errno.EIO),
        file_entry=file_entry,
        dir_entry=dir_entry,
    )
    native.library = Mock(
        return_value=_NativeBindings(
            inotify_init1=native.inotify_init1,
            inotify_add_watch=native.inotify_add_watch,
            inotify_rm_watch=native.inotify_rm_watch,
        )
    )
    monkeypatch.setattr(
        host_watch,
        "ct",
        _NativeBindings(
            CDLL=native.library,
            c_int=ctypes.c_int,
            c_char_p=ctypes.c_char_p,
            c_uint32=ctypes.c_uint32,
            get_errno=native.get_errno,
        ),
    )
    monkeypatch.setattr(
        host_watch,
        "os",
        _NativeBindings(
            O_NONBLOCK=os.O_NONBLOCK,
            O_CLOEXEC=os.O_CLOEXEC,
            fsencode=os.fsencode,
            scandir=native.scandir,
            close=native.close,
        ),
    )
    monkeypatch.setattr(host_watch, "_directory", native.directory)
    monkeypatch.setattr(host_watch, "monotonic", native.clock)
    return native


def _start(*directories, per_root=2, directory_limit=2, entry_limit=2):
    roots = {
        item.root.key: host_watch._Root(item.root, item.chain) for item in directories
    }
    return host_watch._Linux(roots, per_root, directory_limit, entry_limit)


def test_enrolls_nested_roots_at_capacity_and_closes_once(native, topology):
    parent, child = topology
    watcher = _start(parent, child)

    assert watcher.fallback == set()
    assert watcher.watches == {
        7: {parent.root.key: (1, 2, 0)},
        8: {parent.root.key: (1, 3, 0), child.root.key: (1, 3, 0)},
    }
    native.inotify_init1.assert_called_once_with(os.O_NONBLOCK | os.O_CLOEXEC)
    assert native.inotify_add_watch.call_args_list == [
        call(30, b"/proc/self/fd/90", 0x0100AFCE),
        call(30, b"/proc/self/fd/91", 0x0100AFCE),
        call(30, b"/proc/self/fd/91", 0x0100AFCE),
    ]
    native.file_entry.is_dir.assert_called_once_with(follow_symlinks=False)
    native.dir_entry.is_dir.assert_called_once_with(follow_symlinks=False)

    watcher.close()
    watcher.close()

    native.close.assert_called_once_with(30)
    assert (watcher.fd, watcher.watches, watcher.identities) == (-1, {}, set())


def test_missing_native_symbol_reconciles_all_roots(native, topology):
    native.library.return_value = SimpleNamespace(
        inotify_init1=native.inotify_init1,
        inotify_add_watch=native.inotify_add_watch,
    )

    watcher = _start(*topology)

    assert watcher.fallback == {item.root.key for item in topology}
    assert watcher.fd == -1
    native.inotify_init1.assert_not_called()
    native.directory.assert_not_called()


def test_failed_native_init_and_explicit_retry_use_fallback(native, topology):
    parent, child = topology
    native.inotify_init1.side_effect = (-1,)

    watcher = _start(parent, child)
    watcher.enroll(parent.root.key)

    assert watcher.fallback == {parent.root.key, child.root.key}
    assert watcher.fd == -1
    native.directory.assert_not_called()


def test_unexpected_startup_failure_closes_open_descriptor(native, topology):
    native.directory.side_effect = RuntimeError("directory fixture interrupted")

    with pytest.raises(RuntimeError, match="interrupted"):
        _start(*topology)

    native.close.assert_called_once_with(30)


@pytest.mark.parametrize("remove_result", [0, -1], ids=["removed", "already-gone"])
def test_drop_releases_private_watch_and_preserves_shared_watch(
    native, topology, remove_result
):
    parent, child = topology
    watcher = _start(parent, child)
    native.inotify_rm_watch.return_value = remove_result
    native.get_errno.return_value = errno.EINVAL

    watcher.drop(parent.root.key)
    watcher.drop(parent.root.key)

    native.inotify_rm_watch.assert_called_once_with(30, 7)
    native.close.assert_not_called()
    assert watcher.watches == {8: {child.root.key: (1, 3, 0)}}
    assert watcher.identities == {(1, 3, 0)}
    assert watcher.fallback == set()


def test_drop_removal_error_closes_descriptor_and_falls_back_for_all(native, topology):
    parent, child = topology
    watcher = _start(parent, child)
    native.inotify_rm_watch.return_value = -1

    watcher.drop(parent.root.key)

    native.inotify_rm_watch.assert_called_once_with(30, 7)
    native.close.assert_called_once_with(30)
    assert (watcher.fd, watcher.watches, watcher.identities) == (-1, {}, set())
    assert watcher.fallback == {parent.root.key, child.root.key}


def test_rebuild_replaces_descriptor_and_keeps_fallback_root_unenrolled(
    native, topology
):
    parent, child = topology
    watcher = _start(parent, child, per_root=1)
    native.inotify_add_watch.reset_mock()

    watcher.rebuild()

    native.close.assert_called_once_with(30)
    assert watcher.fd == 31
    assert watcher.fallback == {parent.root.key}
    assert watcher.watches == {8: {child.root.key: (1, 3, 0)}}
    assert native.inotify_add_watch.call_args_list == [
        call(31, b"/proc/self/fd/91", 0x0100AFCE)
    ]


def test_startup_budget_leaves_unvisited_root_in_fallback(native, topology):
    parent, child = topology
    scan = native.scandir.side_effect

    def finish_walk(fd):
        if fd == child.fd:
            native.clock.return_value = 2.0
        return scan(fd)

    native.scandir.side_effect = finish_walk

    with patch.object(
        host_watch._Linux, "enroll", autospec=True, side_effect=host_watch._Linux.enroll
    ) as enroll:
        watcher = _start(parent, child)

    assert watcher.fallback == {child.root.key}
    assert watcher.watches[8] == {parent.root.key: (1, 3, 0)}
    enroll.assert_called_once_with(watcher, parent.root.key, deadline=2.0)


@pytest.mark.parametrize("limit", ["directory_limit", "entry_limit"])
def test_enrollment_limit_releases_partial_root(native, topology, limit):
    parent, child = topology

    watcher = _start(parent, child, **{limit: 1})

    assert watcher.fallback == {parent.root.key}
    assert watcher.watches == {8: {child.root.key: (1, 3, 0)}}
    native.inotify_rm_watch.assert_called_once_with(30, 7)


def test_enrollment_rejects_directory_outside_the_admitted_chain(native, topology):
    parent, child = topology
    snapshot = native.directory.side_effect
    replacement = (child.fd, ((2, 1, 0), (1, 3, 0)), ())
    native.directory.side_effect = lambda path: (
        nullcontext(replacement) if path == child.root.path else snapshot(path)
    )

    watcher = _start(parent)

    assert watcher.fallback == {parent.root.key}
    assert watcher.watches == {}
    native.inotify_rm_watch.assert_called_once_with(30, 7)
    native.inotify_add_watch.assert_called_once()


def test_enrollment_retires_watch_if_directory_moves_during_install(native, topology):
    parent, _ = topology
    native.directory.side_effect = (
        nullcontext((parent.fd, parent.chain, ())),
        nullcontext((parent.fd, ((1, 1, 0), (1, 4, 0)), ())),
    )

    watcher = _start(parent)

    assert watcher.fallback == {parent.root.key}
    assert watcher.watches == {}
    native.inotify_rm_watch.assert_called_once_with(30, 7)
    native.scandir.assert_not_called()


def test_enrollment_add_failure_leaves_no_watch(native, topology):
    parent, _ = topology
    native.inotify_add_watch.side_effect = (-1,)

    watcher = _start(parent)

    assert watcher.fallback == {parent.root.key}
    assert watcher.watches == {}
    native.scandir.assert_not_called()


def test_expired_enrollment_deadline_leaves_no_watch(native, topology):
    parent, _ = topology
    watcher = _start(parent)
    native.inotify_add_watch.reset_mock()
    native.clock.return_value = 1.0

    watcher.enroll(parent.root.key, deadline=1.0)

    assert watcher.fallback == {parent.root.key}
    assert watcher.watches == {}
    native.inotify_add_watch.assert_not_called()


def test_enrollment_timeout_during_entry_scan_releases_watch(native, topology):
    parent, _ = topology
    scan = native.scandir.side_effect

    def slow_scan(fd):
        native.clock.return_value = 0.5
        return scan(fd)

    native.scandir.side_effect = slow_scan

    watcher = _start(parent)

    assert watcher.fallback == {parent.root.key}
    assert watcher.watches == {}
    native.inotify_rm_watch.assert_called_once_with(30, 7)
    native.file_entry.is_dir.assert_not_called()

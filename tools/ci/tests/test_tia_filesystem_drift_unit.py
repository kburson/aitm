"""Exercise checked-tree races using injected directory and descriptor responses."""

import os
import stat
from contextlib import nullcontext
from io import BytesIO
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from tools.ci.tia import filesystem


def metadata(mode=stat.S_IFDIR, *, inode=1, size=0):
    return SimpleNamespace(
        st_dev=1, st_ino=inode, st_mode=mode, st_size=size, st_mtime_ns=0, st_ctime_ns=0
    )


@pytest.fixture
def checked_tree(monkeypatch):
    port = Mock(spec=os)
    port.fsencode = os.fsencode
    port.fstat.return_value = metadata()
    for flag in ("O_RDONLY", "O_DIRECTORY", "O_NOFOLLOW", "O_NONBLOCK"):
        setattr(port, flag, getattr(os, flag))
    port.open.return_value = 9
    monkeypatch.setattr(filesystem, "os", port)
    return filesystem._CheckedTree(Path("/checkout"), 5, 2, 4), port


@pytest.mark.parametrize("changed", [True, False])
def test_listing_fails_closed_on_drift_and_excess_entries(checked_tree, changed):
    tree, port = checked_tree
    port.listdir.return_value = ["one", "two"] if changed else ["one", "two", "three"]
    if changed:
        port.fstat.side_effect = [metadata(), metadata(), metadata(inode=2)]

    with pytest.raises(
        filesystem.SnapshotUncertain,
        match="observation_drift" if changed else "output_limit",
    ):
        tree.catalog(set(), set())

    assert tree.names == {}
    port.listdir.assert_called_once_with(5)


@pytest.mark.parametrize(
    ("entries", "response", "reason"),
    [
        (["component"], FileNotFoundError, "observation_drift"),
        (["Component"], metadata(stat.S_IFREG), "unsafe_path"),
    ],
)
def test_refuses_vanished_exact_entries_and_unlisted_aliases(
    checked_tree, entries, response, reason
):
    tree, port = checked_tree
    port.listdir.return_value = entries
    if isinstance(response, type):
        port.stat.side_effect = response
    else:
        port.stat.return_value = response

    with pytest.raises(filesystem.SnapshotUncertain, match=reason):
        tree.read(b"component")

    port.stat.assert_called_once_with(b"component", dir_fd=5, follow_symlinks=False)
    port.open.assert_not_called()


@pytest.mark.parametrize(
    "stage", ["special-object", "opened-directory", "confirmed-directory", "remembered"]
)
def test_directory_walk_detects_raced_and_unsupported_parent_components(
    checked_tree, stage
):
    tree, port = checked_tree
    directory = metadata(inode=2)
    changed = metadata(inode=3)
    item = metadata(stat.S_IFDIR, inode=4)
    port.listdir.side_effect = lambda fd: ["parent"] if fd == 5 else ["entry"]
    port.fstat.side_effect = lambda fd: (
        metadata()
        if fd == 5
        else (changed if stage == "opened-directory" else directory)
    )
    parent = directory if stage != "special-object" else metadata(stat.S_IFIFO, inode=2)
    port.stat.side_effect = [parent, item, item, changed]
    if stage == "remembered":
        tree.accessed[b"parent"] = filesystem._witness(changed)

    reason = "unsafe_path" if stage == "special-object" else "observation_drift"
    with pytest.raises(filesystem.SnapshotUncertain, match=reason):
        tree.read(b"parent/entry")

    if stage in {"opened-directory", "confirmed-directory"}:
        port.close.assert_called_once_with(9)
    else:
        port.open.assert_not_called()


@pytest.mark.parametrize(
    "stage", ["size-limit", "replaced", "short-read", "final-stat", "special-object"]
)
def test_file_read_refuses_incoherent_entries_and_releases_its_descriptor(
    checked_tree, stage
):
    tree, port = checked_tree
    item = metadata(stat.S_IFREG, inode=2, size=3 if stage != "size-limit" else 5)
    if stage == "special-object":
        item.st_mode = stat.S_IFIFO
    changed = metadata(stat.S_IFREG, inode=3, size=3)
    port.listdir.return_value = ["entry"]
    port.stat.side_effect = [item, changed]
    port.fstat.side_effect = lambda fd: (
        metadata() if fd == 5 else (changed if stage == "replaced" else item)
    )
    stream = BytesIO(b"ab" if stage == "short-read" else b"abc")
    port.fdopen.return_value = stream
    reason = {"size-limit": "output_limit", "special-object": "unsupported_object"}.get(
        stage, "observation_drift"
    )

    with pytest.raises(filesystem.SnapshotUncertain, match=reason):
        tree.read(b"entry")

    if stage in {"size-limit", "special-object"}:
        port.open.assert_not_called()
        stream.close()
    else:
        port.fdopen.assert_called_once_with(9, "rb")
        assert stream.closed


def test_catalog_refuses_to_walk_a_directory_that_became_a_regular_file(
    checked_tree, monkeypatch
):
    tree, port = checked_tree
    original = tree._directory
    monkeypatch.setattr(
        tree,
        "_directory",
        lambda path: nullcontext(None) if path == b"gone" else original(path),
    )
    port.listdir.return_value = ["gone"]
    port.stat.return_value = metadata(stat.S_IFDIR, inode=2)

    with pytest.raises(filesystem.SnapshotUncertain, match="observation_drift"):
        tree.catalog(set(), set())

    port.stat.assert_called_once_with(b"gone", dir_fd=5, follow_symlinks=False)

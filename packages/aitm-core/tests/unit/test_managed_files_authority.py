"""Distinguish confined managed-file changes from unconfirmed durability."""

import os
import stat
from contextlib import nullcontext
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace

import pytest

from aitm_core.store import managed_files as managed

_PATH = Path("/fixture/hooks/pre-push")
_ENTRY = managed.ManagedEntry(b"old", 0o750, True, 10, 20, 1, ())


@pytest.mark.parametrize("path", ["relative/file", "/fixture/../hook"])
def test_managed_file_rejects_paths_outside_normalized_absolute_coordinates(
    path, monkeypatch
):
    fs = managed.PosixManagedFiles()
    monkeypatch.setattr(
        fs, "_open_root", lambda _: pytest.fail("path reached descriptor open")
    )
    with pytest.raises(ValueError, match="absolute|normalized"):
        fs.snapshot(Path(path))


def _metadata(*, inode=20, mode=stat.S_IFREG | 0o640):
    return SimpleNamespace(
        st_dev=10,
        st_ino=inode,
        st_mode=mode,
        st_size=8,
        st_ctime_ns=100,
        st_mtime_ns=101,
        st_nlink=1,
    )


@pytest.mark.parametrize(
    "case", ["permission denied", "opened directory", "replaced file", "regular file"]
)
def test_managed_snapshot_rechecks_open_file_and_literal_name(case, monkeypatch):
    fs = managed.PosixManagedFiles()
    opened = _metadata(mode=stat.S_IFDIR) if case == "opened directory" else _metadata()
    checked = _metadata(inode=21) if case == "replaced file" else opened
    stream = SimpleNamespace(fileno=lambda: 42, read=lambda: b"contents")

    def open_file(name, flags, *, dir_fd):
        assert (name, dir_fd) == (_PATH.name, 5)
        assert flags == os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK
        if case == "permission denied":
            raise PermissionError("file cannot be opened")
        return 42

    def stat_file(name, *, dir_fd, follow_symlinks):
        assert (name, dir_fd, follow_symlinks) == (_PATH.name, 5, False)
        return checked

    monkeypatch.setattr(
        managed,
        "os",
        SimpleNamespace(
            O_RDONLY=os.O_RDONLY,
            O_NOFOLLOW=os.O_NOFOLLOW,
            O_NONBLOCK=os.O_NONBLOCK,
            X_OK=os.X_OK,
            open=open_file,
            stat=stat_file,
            fstat=lambda _: opened,
            fdopen=lambda *_: nullcontext(stream),
            access=lambda *_: False,
        ),
    )
    monkeypatch.setattr(fs, "_parent", lambda *_: nullcontext((5, _PATH.name)))
    monkeypatch.setattr(fs, "_verify_parent", lambda *_: None)
    errors = {
        "permission denied": PermissionError,
        "opened directory": managed.NotRegularFile,
        "replaced file": managed.FileChanged,
    }
    if case in errors:
        with pytest.raises(errors[case]):
            fs.snapshot(_PATH)
    else:
        result = fs.snapshot(_PATH)
        assert result.content == b"contents" and result.mode == 0o640
        assert not result.executable and result.inode == 20


@pytest.mark.parametrize(
    "case", ["preserved", "different bytes", "sync failure", "link failure"]
)
def test_managed_replacement_distinguishes_before_and_after_publication_failure(
    case, monkeypatch
):
    fs = managed.PosixManagedFiles()
    observed = None if case == "link failure" else _ENTRY
    steps = []

    def stage(directory, body, mode):
        assert (directory, body, mode) == (5, b"new", 0o750)
        return nullcontext("staged")

    def replace_file(staged, name, *, src_dir_fd, dst_dir_fd):
        assert (staged, name, src_dir_fd, dst_dir_fd) == ("staged", _PATH.name, 5, 5)
        steps.append("replace")

    def link(staged, name, *, src_dir_fd, dst_dir_fd, follow_symlinks):
        assert not follow_symlinks and case == "link failure"
        steps.append("link-attempt")
        raise OSError("unable to link")

    def sync(directory):
        assert directory == 5
        steps.append("sync")
        if case == "sync failure":
            raise OSError("unable to sync")

    def snapshot(*_):
        if observed is None:
            raise FileNotFoundError(_PATH)
        return (
            replace(_ENTRY, content=b"different")
            if case == "different bytes"
            else _ENTRY
        )

    monkeypatch.setattr(fs, "_parent", lambda *_, **__: nullcontext((5, _PATH.name)))
    monkeypatch.setattr(fs, "_verify_parent", lambda *_: steps.append("parent"))
    monkeypatch.setattr(fs, "_stage", stage)
    monkeypatch.setattr(fs, "_snapshot_at", snapshot)
    monkeypatch.setattr(
        managed, "os", SimpleNamespace(replace=replace_file, fsync=sync, link=link)
    )
    contexts = {
        "preserved": nullcontext(),
        "different bytes": pytest.raises(managed.FileChanged, match="File changed"),
        "sync failure": pytest.raises(
            managed.PublicationUnconfirmed, match="Cannot confirm the publication"
        ),
        "link failure": pytest.raises(OSError, match="unable to link"),
    }
    with contexts[case]:
        fs.publish(_PATH, b"new", 0o750, observed=observed)
    expected = {
        "preserved": ["parent", "replace", "sync"],
        "different bytes": [],
        "sync failure": ["parent", "replace", "sync"],
        "link failure": ["parent", "link-attempt"],
    }
    assert steps == expected[case]


@pytest.mark.parametrize("case", ["other directory", "changed inode", "exact backup"])
def test_managed_backup_is_confined_and_rechecks_current_and_saved_identity(
    case, monkeypatch
):
    fs = managed.PosixManagedFiles()
    destination = (
        Path("/unrelated/backup")
        if case == "other directory"
        else _PATH.with_name("pre-push.bak")
    )
    updates = []
    pinned = replace(_ENTRY, links=2)

    def snapshot(directory, name, path):
        assert directory == 5 and name == path.name
        if path == _PATH:
            return pinned
        return replace(pinned, inode=21) if case == "changed inode" else pinned

    def link(name, backup, *, src_dir_fd, dst_dir_fd, follow_symlinks):
        assert (name, backup, src_dir_fd, dst_dir_fd, follow_symlinks) == (
            _PATH.name,
            destination.name,
            5,
            5,
            False,
        )
        updates.append("link")

    monkeypatch.setattr(fs, "_parent", lambda *_: nullcontext((5, _PATH.name)))
    monkeypatch.setattr(
        fs, "_expect", lambda directory, name, path, observed: updates.append("checked")
    )
    monkeypatch.setattr(fs, "_verify_parent", lambda *_: updates.append("parent"))
    monkeypatch.setattr(fs, "_snapshot_at", snapshot)
    monkeypatch.setattr(
        managed,
        "os",
        SimpleNamespace(link=link, fsync=lambda _: updates.append("sync")),
    )
    if case == "other directory":
        with pytest.raises(ValueError, match="original directory"):
            fs.backup(_PATH, destination, observed=_ENTRY)
        assert not updates
    elif case == "changed inode":
        with pytest.raises(managed.FileChanged, match="File changed"):
            fs.backup(_PATH, destination, observed=_ENTRY)
        assert updates == ["checked", "parent", "link"]
    else:
        assert fs.backup(_PATH, destination, observed=_ENTRY) == pinned
        assert updates == ["checked", "parent", "link", "sync"]


def test_stage_directory_uses_current_parent_and_private_mode(monkeypatch):
    fs = managed.PosixManagedFiles()
    root, directory = _PATH.parent, 5
    name = "backup-fixed"
    updates = []

    def parent(top, relative, *, create, directory_mode):
        assert (top, relative) == (Path("/"), f"fixture/hooks/{name}")
        assert create and directory_mode == 0o700
        return nullcontext((directory, name))

    monkeypatch.setattr(managed, "uuid4", lambda: SimpleNamespace(hex="fixed"))
    monkeypatch.setattr(fs, "_parent", parent)
    monkeypatch.setattr(fs, "_verify_parent", lambda *args: updates.append(args))
    monkeypatch.setattr(
        managed,
        "os",
        SimpleNamespace(
            mkdir=lambda name, mode, *, dir_fd: updates.append((name, mode, dir_fd))
        ),
    )
    assert fs.stage_directory(root, "backup-") == root / name
    assert updates == [
        (Path("/"), f"fixture/hooks/{name}", directory),
        (name, 0o700, directory),
    ]

import ctypes
import errno
import os
import sys
from contextlib import nullcontext
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, call

import pytest

from aitm_usage import backup, export, host_fs, scopes
from aitm_usage.ledger import LedgerError, _pin_directory


@pytest.mark.parametrize("directory", [False, True], ids=["file", "directory"])
def test_existing_destination_survives_noreplace(request, monkeypatch, directory):
    if directory:
        # JournalStore also exercises a real competing directory at publication.
        def occupied(*args):
            ctypes.set_errno(errno.EEXIST)
            return -1

        rename = Mock(side_effect=occupied)
        resolve_rename = Mock(return_value=rename)
        monkeypatch.setattr(host_fs, "_native_rename", resolve_rename)
        monkeypatch.setattr(host_fs, "os", SimpleNamespace(fsencode=os.fsencode))
        assert not host_fs.publish_noreplace(11, "source", 12, "destination")
        symbol = "renameatx_np" if sys.platform == "darwin" else "renameat2"
        flags = 0x4 if sys.platform == "darwin" else 0x1
        resolve_rename.assert_called_once_with(symbol)
        rename.assert_called_once_with(11, b"source", 12, b"destination", flags)
        return

    tmp_path = request.getfixturevalue("tmp_path")
    source = tmp_path / "source"
    destination = tmp_path / "destination"
    source.write_bytes(b"source")
    destination.write_bytes(b"destination")
    source_before = source.stat()
    destination_before = destination.stat()
    adapter = host_fs.PrivateFilesystem()
    published = tmp_path / "published"
    with _pin_directory(tmp_path) as parent:
        assert not adapter.publish_noreplace(
            parent.fd, source.name, parent.fd, destination.name
        )
        assert adapter.publish_noreplace(
            parent.fd, source.name, parent.fd, published.name
        )
    assert set(tmp_path.iterdir()) == {published, destination}
    assert os.path.samestat(source_before, published.stat())
    assert os.path.samestat(destination_before, destination.stat())
    assert published.read_bytes() == b"source"
    assert destination.read_bytes() == b"destination"


@pytest.mark.skipif(sys.platform not in {"darwin", "linux"}, reason="POSIX exchange")
def test_native_directory_exchange_preserves_exact_entries(tmp_path):
    adapter = host_fs.PrivateFilesystem()
    source, destination = tmp_path / "candidate", tmp_path / "live"
    source.mkdir(mode=0o700)
    destination.mkdir(mode=0o700)
    (source / "identity").write_bytes(b"candidate\x00\n")
    (destination / "identity").write_bytes(b"live\xff\n")
    original = source.stat(), destination.stat()
    parent = adapter.open_directory(tmp_path)
    try:
        adapter.exchange_entries(parent, source.name, parent, destination.name)
        adapter.sync(parent)
    finally:
        adapter.close(parent)
    assert os.path.samestat(original[0], destination.stat())
    assert os.path.samestat(original[1], source.stat())
    assert (source / "identity").read_bytes() == b"live\xff\n"
    assert (destination / "identity").read_bytes() == b"candidate\x00\n"


def test_directory_exchange_and_durability(monkeypatch):
    project = SimpleNamespace(fd=11)
    staged = SimpleNamespace(fd=12)
    live_entry = (project.fd, b"state")
    candidate_entry = (staged.fd, b"state")
    directories = {live_entry: "live directory", candidate_entry: "candidate directory"}

    def rename(source_fd, source, destination_fd, destination, flags):
        assert (source_fd, source) == candidate_entry
        assert (destination_fd, destination) == live_entry
        assert flags == 0x2
        directories[live_entry], directories[candidate_entry] = (
            directories[candidate_entry],
            directories[live_entry],
        )
        return 0

    def sync(_fd):
        assert directories == {
            live_entry: "candidate directory",
            candidate_entry: "live directory",
        }

    resolve_rename = Mock(return_value=rename)
    fsync = Mock(side_effect=sync)
    monkeypatch.setattr(host_fs, "_native_rename", resolve_rename)
    monkeypatch.setattr(
        backup, "_filesystem", Mock(wraps=backup._filesystem, sync=fsync)
    )

    backup._swap_store(project, staged, ((1, 1), (1, 2)))

    symbol = "renameatx_np" if sys.platform == "darwin" else "renameat2"
    resolve_rename.assert_called_once_with(symbol)
    assert fsync.call_args_list == [call(staged.fd), call(project.fd)]


@pytest.mark.parametrize("rollback", ["restored", "exchange-fails", "sync-fails"])
def test_exchange_reports_failed_parent_sync(tmp_path, monkeypatch, rollback):
    original = ((1, 1), (1, 2))
    project = SimpleNamespace(fd=11, check=Mock())
    entries = {11: original[0], 12: original[1]}
    exchanges = []
    failure = OSError(errno.EIO, "directory fsync failed")
    filesystem = Mock(wraps=host_fs.PrivateFilesystem())
    filesystem.sync.side_effect = (
        [failure, failure] if rollback == "sync-fails" else [failure, None, None]
    )

    def exchange(source, src_name, destination, dst_name):
        assert (source, src_name, destination, dst_name) == (12, "state", 11, "state")
        exchanges.append((source, destination))
        if len(exchanges) > 1 and rollback == "exchange-fails":
            raise host_fs.HostFilesystemError("exchange unavailable")
        entries[source], entries[destination] = entries[destination], entries[source]
        stage.joinpath("retained").write_bytes(
            b"prior" if entries[source] == original[0] else b"candidate"
        )

    filesystem.exchange_entries.side_effect = exchange
    filesystem.directory_entry_identity.side_effect = lambda fd, name: entries[fd]
    monkeypatch.setattr(backup, "_filesystem", filesystem)
    with pytest.raises(
        backup.BackupError, match="previous store was restored|retained"
    ):
        with backup._restore_staging(tmp_path) as stage:
            staged = SimpleNamespace(fd=12, path=stage, check=Mock())
            backup._swap_store(project, staged, original)

    assert len(exchanges) == 2
    if rollback == "exchange-fails":
        assert (entries[11], entries[12]) == original[::-1]
        assert stage.joinpath("retained").read_bytes() == b"prior"
    else:
        assert (entries[11], entries[12]) == original
        if rollback == "restored":
            assert not stage.exists()
        else:
            assert stage.joinpath("retained").read_bytes() == b"candidate"


def test_interrupted_exchange_retains_private_restore_stage(tmp_path, monkeypatch):
    filesystem = Mock(wraps=host_fs.PrivateFilesystem())
    filesystem.exchange_entries.return_value = None
    filesystem.sync.side_effect = KeyboardInterrupt
    monkeypatch.setattr(backup, "_filesystem", filesystem)
    with pytest.raises(KeyboardInterrupt):
        with backup._restore_staging(tmp_path) as stage:
            (stage / "retained").write_bytes(b"recoverable prior bytes")
            backup._swap_store(
                SimpleNamespace(fd=11),
                SimpleNamespace(fd=12, path=stage),
                ((1, 1), (1, 2)),
            )
    assert (stage / "retained").read_bytes() == b"recoverable prior bytes"
    filesystem.exchange_entries.assert_called_once()


@pytest.mark.parametrize(
    "failure", [errno.ENOTSUP, errno.ENOSYS, errno.EINVAL, errno.EACCES]
)
def test_unsupported_primitive_fails_without_replacement(monkeypatch, failure):
    def refused(*args):
        ctypes.set_errno(failure)
        return -1

    rename = Mock(side_effect=refused)
    monkeypatch.setattr(host_fs, "_native_rename", lambda symbol: rename)

    # Any fallback through os.rename/os.replace must fail this test.
    monkeypatch.setattr(host_fs, "os", SimpleNamespace(fsencode=os.fsencode))
    fsync = Mock(side_effect=AssertionError("refused rename reached fsync"))
    monkeypatch.setattr(
        backup, "_filesystem", Mock(wraps=backup._filesystem, sync=fsync)
    )
    live = SimpleNamespace(fd=11)
    candidate = SimpleNamespace(fd=12)
    with pytest.raises(host_fs.HostFilesystemError, match="rename private entries"):
        host_fs.publish_noreplace(candidate.fd, "state", live.fd, "state")
    with pytest.raises(backup.BackupError, match="replace the private store"):
        backup._swap_store(live, candidate, ((1, 1), (1, 2)))
    assert rename.call_args_list == [
        call(
            candidate.fd,
            b"state",
            live.fd,
            b"state",
            0x4 if sys.platform == "darwin" else 0x1,
        ),
        call(candidate.fd, b"state", live.fd, b"state", 0x2),
    ]
    fsync.assert_not_called()


@pytest.mark.parametrize("platform", ["darwin", "linux", "freebsd"])
def test_unavailable_native_binding_fails_closed(monkeypatch, platform):
    load_native = Mock(return_value=object())
    monkeypatch.setattr(host_fs, "sys", SimpleNamespace(platform=platform))
    monkeypatch.setattr(host_fs, "_native_rename", host_fs._native_rename.__wrapped__)
    monkeypatch.setattr(ctypes, "CDLL", load_native)
    with pytest.raises(host_fs.HostFilesystemError, match="rename is unavailable"):
        host_fs.publish_noreplace(11, "source", 11, "missing")
    if platform == "freebsd":
        load_native.assert_not_called()
    else:
        load_native.assert_called_once_with(None, use_errno=True)


@pytest.mark.parametrize("target", ["", "..", "child/new", "/untrusted", "new\0suffix"])
def test_publication_requires_leaf_names(monkeypatch, target):
    resolve_rename = Mock(
        side_effect=AssertionError("invalid entry reached native rename")
    )
    monkeypatch.setattr(host_fs, "_native_rename", resolve_rename)
    with pytest.raises(
        host_fs.HostFilesystemError, match="rename requires entry names"
    ):
        host_fs.publish_noreplace(11, "source", 11, target)
    resolve_rename.assert_not_called()


def test_native_installer_link_read_is_relative_and_no_follow(tmp_path):
    target = tmp_path / "pinned interpreter"
    target.write_bytes(b"interpreter fixture")
    target.chmod(0o600)
    link = tmp_path / "python"
    link.symlink_to(target.name)
    filesystem = host_fs.PrivateFilesystem()

    with _pin_directory(tmp_path) as directory:
        assert filesystem.entry_link_at(directory.fd, link.name) == target.name
        with pytest.raises(OSError) as error:
            filesystem.open_read_at(directory.fd, link.name)
        assert error.value.errno == errno.ELOOP
        assert not filesystem.is_executable(target)
        target.chmod(0o700)
        assert filesystem.is_executable(target)


def test_scoped_receipt_operations_require_leaf_names_before_io(monkeypatch):
    def unexpected_io(*args, **kwargs):
        pytest.fail("unconfined entry reached native filesystem")

    operations = {
        operation: unexpected_io
        for operation in ("open", "stat", "mkdir", "replace", "unlink", "readlink")
    }
    monkeypatch.setattr(host_fs, "os", SimpleNamespace(**operations))
    filesystem = host_fs.PrivateFilesystem()
    for name in ("", ".", "..", "/foreign", "child/entry", "foo\0bar"):
        for operation in (
            filesystem.open_read_at,
            filesystem.create_file_at,
            filesystem.entry_info,
            filesystem.entry_link_at,
            filesystem.make_directory_at,
            filesystem.unlink_entry_at,
        ):
            with pytest.raises(ValueError, match="entry name"):
                operation(11, name)
        with pytest.raises(ValueError, match="entry name"):
            filesystem.replace_entry_at(11, "staged", name)
        with pytest.raises(ValueError, match="entry name"):
            filesystem.replace_entry_at(11, name, "destination")


def test_publication_failure_preserves_caller_errors_and_cleans_stage(monkeypatch):
    def refused(*args):
        ctypes.set_errno(errno.EACCES)
        return -1

    rename = Mock(side_effect=refused)
    monkeypatch.setattr(host_fs, "_native_rename", lambda symbol: rename)
    parent = SimpleNamespace(fd=11, path=Path("/fixture"), check=Mock())
    file = Mock()
    unlink = Mock()
    open_stage = Mock(return_value=12)
    monkeypatch.setattr(scopes, "_private", Mock())
    monkeypatch.setattr(scopes, "_check_acl", Mock())
    monkeypatch.setattr(
        host_fs,
        "os",
        SimpleNamespace(
            **(
                vars(os)
                | dict(
                    open=open_stage,
                    fdopen=Mock(return_value=nullcontext(file)),
                    fchmod=Mock(),
                    fstat=Mock(),
                    fsync=Mock(),
                    unlink=unlink,
                )
            )
        ),
    )
    with pytest.raises(LedgerError, match="Unable to publish private inbox file"):
        scopes._publish(parent, "inbox-entry", b"new")
    staging = open_stage.call_args.args[0]
    file.write.assert_called_once_with(b"new")
    unlink.assert_called_once_with(staging, dir_fd=parent.fd)

    def occupied(*args):
        ctypes.set_errno(errno.EEXIST)
        return -1

    rename.side_effect = occupied
    unlink.reset_mock()
    assert scopes._publish(parent, "inbox-entry", b"new") is False
    unlink.assert_called_once_with(open_stage.call_args.args[0], dir_fd=parent.fd)
    rename.side_effect = refused

    container = SimpleNamespace(
        fd=13, path=parent.path / ".export", identities=((1, 1), (1, 2))
    )
    staged = SimpleNamespace(fd=14)
    private_child = Mock(return_value=nullcontext(staged))
    write_snapshot = Mock()
    monkeypatch.setattr(export, "_new_private_child", private_child)
    monkeypatch.setattr(export, "_write_snapshot", write_snapshot)
    unlink.reset_mock()
    monkeypatch.setattr(
        export, "_filesystem", Mock(wraps=export._filesystem, unlink_entry_at=unlink)
    )
    files = {"manifest.json": b"data"}
    with pytest.raises(export.ExportError, match="Unable to publish export snapshot"):
        export._publish_staged(
            container,
            parent.fd,
            parent.path / "snapshot",
            ((1, 1),),
            files,
            filesystem=export._filesystem,
        )
    private_child.assert_called_once_with(
        container.fd,
        container.path / "snapshot",
        container.identities,
        filesystem=export._filesystem,
    )
    write_snapshot.assert_called_once_with(staged, files)
    unlink.assert_called_once_with(staged.fd, "manifest.json")
    assert rename.call_count == 3

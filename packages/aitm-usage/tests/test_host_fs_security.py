import errno
import os
import pwd
import stat
import sys
from contextlib import contextmanager
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from aitm_usage import host_fs, ledger

ACCESS_ACL = "system.posix_acl_access"
DEFAULT_ACL = "system.posix_acl_default"
# POSIX ACL granting rwx to the owner and to one named user through the mask.
NAMED_ACL = bytes.fromhex(
    "02000000 01000700ffffffff 02000700fdff0000 04000000ffffffff"
    " 10000700ffffffff 20000000ffffffff"
)


@pytest.fixture
def private_path_metadata(monkeypatch):
    uid = 501

    class ObservedPath(type(Path())):
        def lstat(self):
            if str(self) == "/fixture/private":
                mode, inode = stat.S_IFREG | 0o600, 4
            else:
                directories = {"/": 1, "/fixture": 2, "/fixture/project": 3}
                if str(self) not in directories:
                    raise FileNotFoundError(self)
                mode, inode = stat.S_IFDIR | 0o700, directories[str(self)]
            return os.stat_result((mode, inode, 1, 1, uid, 0, 0, 0, 0, 0))

    filesystem = Mock(wraps=ledger._filesystem)
    filesystem.effective_uid.return_value = uid
    monkeypatch.setattr(ledger, "_filesystem", filesystem)
    return ObservedPath("/fixture")


@pytest.mark.parametrize(
    ("result", "message"),
    [
        (errno.ENODATA, None),
        (NAMED_ACL, "Unsafe private ACL"),
        (b"", "Unsafe private ACL"),
        (errno.EOPNOTSUPP, "Unable to validate private ACL"),
        (errno.EACCES, "Unable to validate private ACL"),
        (errno.ENOENT, "Unable to validate private ACL"),
    ],
    ids=["absent", "default-acl", "empty", "unsupported", "unreadable", "vanished"],
)
def test_private_acl_rejects_linux_default_acl_and_unknown_enforcement(
    private_path_metadata, monkeypatch, result, message
):
    directory = private_path_metadata / "project"

    def getxattr(target, name, *, follow_symlinks=True):
        assert not follow_symlinks
        assert name in (ACCESS_ACL, DEFAULT_ACL)
        if target == directory and name == DEFAULT_ACL:
            if isinstance(result, bytes):
                return result
            raise OSError(result, "test xattr result")
        raise OSError(errno.ENODATA, "test xattr absence")

    monkeypatch.setattr(sys, "platform", "linux")
    monkeypatch.setattr(os, "getxattr", getxattr, raising=False)
    if message is None:
        ledger.validate_private_path(directory, directory=True)
    else:
        with pytest.raises(ledger.LedgerError, match=message):
            ledger.validate_private_path(directory, directory=True)
        # Default ACLs on an ancestor can propagate into new private state.
        with pytest.raises(ledger.LedgerError, match=message):
            ledger.validate_private_path(directory / "future", allow_missing=True)


@pytest.mark.parametrize(
    "text",
    [
        b"!#acl 1\n",
        b"!#acl 1\ngroup:ABCDEFAB-CDEF-ABCD-EFAB-CDEF0000000C:everyone:12:allow:read\n",
    ],
    ids=["empty", "grant"],
)
def test_darwin_acl_reader_refuses_a_grant(
    private_path_metadata, monkeypatch, mac_acl_text, text
):
    directory = private_path_metadata / "project"
    mac_acl_text(directory, text)
    monkeypatch.setattr(sys, "platform", "darwin")
    if text == b"!#acl 1\n":
        ledger.validate_private_path(directory, directory=True)
    else:
        with pytest.raises(ledger.LedgerError, match="Unsafe private ACL"):
            ledger.validate_private_path(directory / "future", allow_missing=True)


def test_linux_without_xattr_api_refuses_state_admission(
    private_path_metadata, monkeypatch
):
    directory = private_path_metadata / "project"
    monkeypatch.setattr(sys, "platform", "linux")
    monkeypatch.delattr(os, "getxattr", raising=False)
    with pytest.raises(
        ledger.LedgerError, match="Private ACL validation is unavailable"
    ):
        ledger.validate_private_path(directory, directory=True)


@pytest.mark.parametrize("name", [ACCESS_ACL, DEFAULT_ACL])
def test_linux_pinned_directory_refuses_acl_on_its_descriptor(
    private_path_metadata, monkeypatch, name
):
    directory = private_path_metadata / "project"
    identity = directory.lstat()
    open_directory = Mock(return_value=11)
    descriptor_info = Mock(return_value=identity)
    close_directory = Mock()
    filesystem = Mock(wraps=ledger._filesystem)
    filesystem.open_directory = open_directory
    filesystem.descriptor_info = descriptor_info
    filesystem.close = close_directory
    monkeypatch.setattr(ledger, "_filesystem", filesystem)

    descriptor_lookups = []

    def getxattr(target, attribute, *, follow_symlinks=True):
        if isinstance(target, int):
            assert follow_symlinks
            assert os.path.samestat(filesystem.descriptor_info(target), identity)
            descriptor_lookups.append(attribute)
            if attribute == name:
                return NAMED_ACL
        else:
            assert not follow_symlinks
        raise OSError(errno.ENODATA, "test xattr absence")

    monkeypatch.setattr(sys, "platform", "linux")
    monkeypatch.setattr(
        host_fs, "os", SimpleNamespace(fstat=descriptor_info, getxattr=getxattr)
    )
    with pytest.raises(ledger.LedgerError, match="Unsafe private ACL"):
        with ledger._pin_directory(directory):
            pytest.fail("admitted a directory with an ACL on its descriptor")
    expected = [ACCESS_ACL] if name == ACCESS_ACL else [ACCESS_ACL, DEFAULT_ACL]
    assert descriptor_lookups == expected
    open_directory.assert_called_once_with(directory)
    close_directory.assert_called_once_with(11)


def test_linux_private_regular_file_checks_only_access_acl(
    private_path_metadata, monkeypatch
):
    path = private_path_metadata / "private"

    def getxattr(target, name, *, follow_symlinks=True):
        assert not follow_symlinks
        if target == path:
            assert name == ACCESS_ACL
        raise OSError(errno.ENODATA, "test xattr absence")

    monkeypatch.setattr(sys, "platform", "linux")
    monkeypatch.setattr(os, "getxattr", getxattr, raising=False)
    ledger.validate_private_path(path)


def test_unsupported_platform_refuses_acl_admission(private_path_metadata, monkeypatch):
    directory = private_path_metadata / "project"
    monkeypatch.setattr(sys, "platform", "freebsd")
    with pytest.raises(
        ledger.LedgerError, match="Private ACL validation is unavailable"
    ):
        ledger.validate_private_path(directory, directory=True)
    with pytest.raises(ledger.LedgerError, match="Unable to resolve private account"):
        ledger._control_root()


def test_pinned_path_rejects_symlink_and_wrong_owner(tmp_path, monkeypatch):
    directory = tmp_path / "project"
    directory.mkdir(mode=0o700)
    real_fstat = os.fstat
    with ledger._pin_directory(directory) as pinned:
        moved = directory.rename(tmp_path / "moved")
        directory.symlink_to(moved, target_is_directory=True)
        with pytest.raises(ledger.LedgerError, match="Unsafe private ledger path"):
            pinned.check()
        directory.unlink()
        moved.rename(directory)

        def foreign_fstat(fd):
            info = real_fstat(fd)
            if fd == pinned.fd:
                fields = list(info)
                fields[stat.ST_UID] = os.geteuid() + 1
                return os.stat_result(fields)
            return info

        monkeypatch.setattr(os, "fstat", foreign_fstat)
        with pytest.raises(ledger.LedgerError, match="Unsafe private ledger path"):
            pinned.check()


@pytest.mark.parametrize(
    ("platform", "guard_suffix"),
    [
        ("linux", ".local/state/aitm-usage-control"),
        ("darwin", "Library/Application Support/aitm-usage-control"),
    ],
)
def test_uid_guard_ignores_home_override(monkeypatch, platform, guard_suffix):
    root = Path("/fixture")
    account = root / "account"
    uid = 65534

    def getpwuid(requested_uid):
        assert requested_uid == uid
        return SimpleNamespace(pw_dir=str(account))

    monkeypatch.setattr(sys, "platform", platform)
    monkeypatch.setattr(os, "geteuid", lambda: uid)
    monkeypatch.setattr(pwd, "getpwuid", getpwuid)
    expected = account / guard_suffix
    assert ledger._control_root() == expected
    monkeypatch.setenv("HOME", str(root / "wrong-home"))
    monkeypatch.setenv("XDG_STATE_HOME", str(root / "wrong-state"))
    assert ledger._control_root() == expected


@pytest.mark.parametrize("home", [None, "", "relative/home"])
def test_linux_guard_refuses_unknown_or_nonabsolute_account_home(monkeypatch, home):
    def getpwuid(uid):
        if home is None:
            raise KeyError(uid)
        return SimpleNamespace(pw_dir=home)

    monkeypatch.setattr(sys, "platform", "linux")
    monkeypatch.setattr(pwd, "getpwuid", getpwuid)
    with pytest.raises(ledger.LedgerError, match="Unable to resolve private account"):
        ledger._control_root()


def test_private_filesystem_explicitly_refuses_unsupported_host(monkeypatch):
    root = Path("/fixture")
    adapter = host_fs.PrivateFilesystem(platform="freebsd")
    native_open = Mock(side_effect=AssertionError("unsupported host reached open"))
    monkeypatch.setattr(host_fs.os, "open", native_open)
    with pytest.raises(host_fs.HostFilesystemError, match="Private ACL validation"):
        adapter.check_acl(root)
    with pytest.raises(host_fs.HostFilesystemError, match="Private filesystem"):
        adapter.open_read(root / "key")
    native_open.assert_not_called()


if sys.platform == "linux":

    def test_linux_private_tree_removal_checks_selected_inode_and_never_follows_links(
        tmp_path, monkeypatch
    ):
        filesystem = host_fs.PrivateFilesystem()
        versions = tmp_path / "versions"
        versions.mkdir(mode=0o700)
        external = tmp_path / "external"
        external.mkdir(mode=0o700)
        (external / "retained").write_bytes(b"external evidence")
        parent = filesystem.open_directory(versions)
        try:
            filesystem.make_directory_at(parent, "selected")
            filesystem.make_directory_at(parent, "sibling")
            selected = versions / "selected"
            sibling = versions / "sibling"
            (sibling / "keep").write_bytes(b"sibling")
            (selected / "nested").mkdir()
            (selected / "nested" / "wheel").write_bytes(b"selected")
            (selected / "external-link").symlink_to(external, target_is_directory=True)
            fd = filesystem.open_directory(selected)
            try:
                with pytest.raises(host_fs.HostFilesystemError):
                    filesystem.remove_tree_at(parent, "sibling", fd)

                displaced = versions / "displaced"
                competing = b"competing directory"
                publish = filesystem.publish_noreplace

                def replace_before_detach(source_fd, name, target_fd, target):
                    if (source_fd, name) == (parent, "selected"):
                        selected.rename(displaced)
                        selected.mkdir(mode=0o700)
                        (selected / "keep").write_bytes(competing)
                    return publish(source_fd, name, target_fd, target)

                with monkeypatch.context() as mutation:
                    mutation.setattr(
                        filesystem, "publish_noreplace", replace_before_detach
                    )
                    with pytest.raises(host_fs.HostFilesystemError):
                        filesystem.remove_tree_at(parent, "selected", fd)
                assert (selected / "keep").read_bytes() == competing
                assert (displaced / "nested" / "wheel").read_bytes() == b"selected"
                competitor = versions / "competitor"
                selected.rename(competitor)
                displaced.rename(selected)

                retire = filesystem._retiring_directory

                @contextmanager
                def replace_after_detach(parent_fd, name, selected_fd):
                    with retire(parent_fd, name, selected_fd) as custody:
                        (quarantine,) = versions.glob(".retiring-*")
                        entry = quarantine / "entry"
                        entry.rename(quarantine / "detached")
                        entry.mkdir(mode=0o700)
                        (entry / "keep").write_bytes(competing)
                        yield custody

                with monkeypatch.context() as mutation:
                    mutation.setattr(
                        filesystem, "_retiring_directory", replace_after_detach
                    )
                    with pytest.raises(host_fs.HostFilesystemError):
                        filesystem.remove_tree_at(parent, "selected", fd)
                (quarantine,) = versions.glob(".retiring-*")
                assert (quarantine / "entry" / "keep").read_bytes() == competing
                detached = quarantine / "detached"
                assert (detached / "nested" / "wheel").read_bytes() == b"selected"
                assert (detached / "external-link").is_symlink()
                assert not selected.exists()
                detached.rename(selected)
                (quarantine / "entry").rename(versions / "post-detach-competitor")
                quarantine.rmdir()

                def interrupted_clear(directory):
                    assert directory == fd
                    filesystem.unlink_entry_at(directory, "partial")
                    raise PermissionError("fixture cleanup interruption")

                (selected / "partial").write_bytes(b"unfinished")
                with monkeypatch.context() as mutation:
                    mutation.setattr(
                        filesystem, "_clear_staging_contents", interrupted_clear
                    )
                    with pytest.raises(
                        PermissionError, match="fixture cleanup interruption"
                    ):
                        filesystem.remove_tree_at(parent, "selected", fd)
                assert os.path.samestat(selected.stat(), filesystem.descriptor_info(fd))
                assert not (selected / "partial").exists()
                assert not list(versions.glob(".retiring-*"))

                def occupied_during_clear(directory):
                    selected.mkdir(mode=0o700)
                    (selected / "keep").write_bytes(competing)
                    interrupted_clear(directory)

                (selected / "partial").write_bytes(b"unfinished")
                with monkeypatch.context() as mutation:
                    mutation.setattr(
                        filesystem, "_clear_staging_contents", occupied_during_clear
                    )
                    with pytest.raises(
                        host_fs.HostFilesystemError, match="retained in quarantine"
                    ):
                        filesystem.remove_tree_at(parent, "selected", fd)
                (quarantine,) = versions.glob(".retiring-*")
                entry = quarantine / "entry"
                assert os.path.samestat(entry.stat(), filesystem.descriptor_info(fd))
                assert (entry / "nested" / "wheel").read_bytes() == b"selected"
                assert (selected / "keep").read_bytes() == competing
                selected.rename(versions / "recovery-competitor")
                entry.rename(selected)
                quarantine.rmdir()

                filesystem.remove_tree_at(parent, "selected", fd)
                filesystem.sync(parent)
            finally:
                filesystem.close(fd)
        finally:
            filesystem.close(parent)
        assert {entry.name for entry in versions.iterdir()} == {
            "competitor",
            "post-detach-competitor",
            "recovery-competitor",
            "sibling",
        }
        assert (competitor / "keep").read_bytes() == competing
        assert (versions / "post-detach-competitor" / "keep").read_bytes() == competing
        assert (sibling / "keep").read_bytes() == b"sibling"
        assert (external / "retained").read_bytes() == b"external evidence"

    def test_linux_native_private_acl_and_confined_read(tmp_path):
        adapter = host_fs.PrivateFilesystem(platform="linux")
        parent = tmp_path / "private"
        parent.mkdir(mode=0o700)
        key = parent / "key"
        key.touch(mode=0o600)
        key.write_bytes(b"private bytes")
        alias = parent / "link"
        alias.symlink_to(key)
        with pytest.raises(OSError) as denied:
            adapter.open_read(alias)
        assert denied.value.errno == errno.ELOOP
        alias_directory = tmp_path / "alias"
        alias_directory.symlink_to(parent, target_is_directory=True)
        with pytest.raises(OSError) as denied:
            adapter.open_read(alias_directory / key.name)
        assert denied.value.errno in {errno.ELOOP, errno.ENOTDIR}
        with os.fdopen(adapter.open_read(key), "rb") as handle:
            assert handle.read() == b"private bytes"
            adapter.check_acl(handle.fileno())
            # A zero ACL mask keeps the mode private while retaining a named entry.
            masked_access = bytes.fromhex(
                "02000000 01000600ffffffff 02000400fdff0000 04000000ffffffff"
                " 10000000ffffffff 20000000ffffffff"
            )
            os.setxattr(key, ACCESS_ACL, masked_access, follow_symlinks=False)
            assert stat.S_IMODE(key.stat().st_mode) == 0o600
            with pytest.raises(host_fs.HostFilesystemError, match="Unsafe private ACL"):
                adapter.check_acl(handle.fileno())
        os.setxattr(parent, DEFAULT_ACL, NAMED_ACL, follow_symlinks=False)
        with pytest.raises(host_fs.HostFilesystemError, match="Unsafe private ACL"):
            adapter.check_acl(parent, ancestor=True)


def test_ledger_uses_one_adapter_for_account_uid_and_acl(
    private_path_metadata, monkeypatch
):
    root = private_path_metadata / "project"
    account = private_path_metadata / "account"
    filesystem = Mock(wraps=ledger._filesystem)
    filesystem.effective_uid.return_value = root.lstat().st_uid + 1
    filesystem.account_control_root.return_value = account
    filesystem.check_acl.side_effect = host_fs.HostFilesystemError(
        "selected ACL refusal"
    )
    monkeypatch.setattr(ledger, "_filesystem", filesystem)

    with pytest.raises(ledger.LedgerError, match="Unsafe private ledger path"):
        ledger._private(root.lstat(), directory=True)
    filesystem.check_acl.assert_not_called()
    filesystem.effective_uid.return_value = root.lstat().st_uid

    assert ledger._control_root() == account
    filesystem.account_control_root.assert_called_once_with(root.lstat().st_uid)
    with pytest.raises(ledger.LedgerError, match="selected ACL refusal"):
        ledger.validate_private_path(root, directory=True)
    assert filesystem.effective_uid.call_count >= 2
    filesystem.check_acl.assert_called_once_with(root.parents[-1], ancestor=True)

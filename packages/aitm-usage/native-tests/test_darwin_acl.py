"""Opt-in checks of the real Darwin ACL reader."""

import errno
import os
import subprocess
import sys
from pathlib import Path

import pytest

from aitm_usage.host_fs import HostFilesystemError, PrivateFilesystem
from aitm_usage.ledger import validate_private_path

pytestmark = pytest.mark.skipif(sys.platform != "darwin", reason="requires macOS ACLs")


@pytest.mark.parametrize("directory", [True, False], ids=["ancestor", "file"])
def test_native_grant_is_refused(tmp_path, directory):
    adapter = PrivateFilesystem(platform="darwin")
    private = tmp_path / "private"
    if directory:
        private.mkdir(mode=0o700)
        target = private / "future"
        grant = "everyone allow list,read,file_inherit,directory_inherit"
    else:
        private.touch(mode=0o600)
        private.write_bytes(b"private bytes")
        target = private
        grant = "everyone allow read"
    validate_private_path(target, directory=False, allow_missing=directory)
    adapter.check_acl(private, ancestor=directory)
    if not directory:
        alias = tmp_path / "alias"
        alias.symlink_to(private)
        with pytest.raises(OSError) as denied:
            adapter.open_read(alias)
        assert denied.value.errno == errno.ELOOP
        alias_parent = tmp_path / "alias-parent"
        alias_parent.symlink_to(tmp_path, target_is_directory=True)
        with pytest.raises(OSError) as denied:
            adapter.open_read(alias_parent / private.name)
        assert denied.value.errno in {errno.ELOOP, errno.ENOTDIR}
        with os.fdopen(adapter.open_read(private), "rb") as handle:
            assert handle.read() == b"private bytes"
            adapter.check_acl(handle.fileno())
    subprocess.run(["/bin/chmod", "+a", grant, private], check=True)
    try:
        with pytest.raises(HostFilesystemError, match="Unsafe private ACL"):
            adapter.check_acl(private, ancestor=directory)
        if not directory:
            with os.fdopen(adapter.open_read(private), "rb") as handle:
                with pytest.raises(HostFilesystemError, match="Unsafe private ACL"):
                    adapter.check_acl(handle.fileno())
    finally:
        subprocess.run(["/bin/chmod", "-N", private], check=True)


def test_native_home_ancestry_retains_standard_deny_delete_behavior():
    parent = Path.home() / "Library" / "Application Support"
    validate_private_path(
        parent / "aitm-usage-ancestry-probe", directory=True, allow_missing=True
    )

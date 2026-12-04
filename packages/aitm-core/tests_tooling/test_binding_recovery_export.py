"""Prove only the selected binding recovery export directory contract."""

import os
import stat
import sys

import pytest

from aitm_core.store.workspace_filesystem import PosixWorkspaceFilesystem


@pytest.mark.skipif(sys.platform != "linux", reason="native Linux directory modes")
def test_recovery_export_honors_existing_parents_modes_and_destination_type(tmp_path):
    filesystem = PosixWorkspaceFilesystem()
    root = tmp_path / "bindings"
    identity = root / "recovery" / "binding"
    generation = identity / "3"
    export = generation / "export"
    old_umask = os.umask(0o027)
    try:
        filesystem.provision_recovery_export(export, reuse=False)
        for directory in (root, root / "recovery", identity, generation, export):
            assert stat.S_IMODE(directory.stat().st_mode) == 0o750
        export.chmod(0o711)
        payload = export / "retained"
        payload.write_bytes(b"retained\x00bytes\n")
        inode = export.stat().st_ino
        filesystem.provision_recovery_export(export, reuse=True)
        assert stat.S_IMODE(export.stat().st_mode) == 0o711
        assert export.stat().st_ino == inode
        with pytest.raises(FileExistsError):
            filesystem.provision_recovery_export(export, reuse=False)
        assert payload.read_bytes() == b"retained\x00bytes\n"

        occupied = generation / "file"
        occupied.write_bytes(b"obstruction")
        with pytest.raises(FileExistsError):
            filesystem.provision_recovery_export(occupied, reuse=True)
        assert occupied.read_bytes() == b"obstruction"
    finally:
        os.umask(old_umask)

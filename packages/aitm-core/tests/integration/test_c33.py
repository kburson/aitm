"""Qualify confined bundle files against the native filesystem."""

import os
import stat
import sys

import pytest

from aitm_core.store.bundle_filesystem import PosixBundleFilesystem

pytestmark = pytest.mark.skipif(
    sys.platform not in {"darwin", "linux"}, reason="POSIX bundle filesystem"
)


def test_bundle_confines_reads_and_seals_independent_exact_mode_copies(tmp_path):
    fs = PosixBundleFilesystem()
    checkout = tmp_path / "checkout"
    checkout.mkdir()
    original = checkout / "file"
    original.write_bytes(b"exact\x00\xff\r\n")
    original.chmod(0o755)
    with fs.open(checkout) as source:
        pinned = source.read("file")
        assert pinned.data == b"exact\x00\xff\r\n"
        assert stat.S_IMODE(pinned.info.mode) == 0o755
        with pytest.raises(OSError, match="file"):
            source.read("file", nonexecutable=True)
    with pytest.raises(ValueError, match="reader is closed"):
        source.read("file")

    directory = fs.create_capture(tmp_path)
    export = directory / "source"
    try:
        fs.write(export, "bin/check", pinned.data, mode=0o555)
        fs.write(export, "data.txt", pinned.data, mode=0o444)
        assert (export / "bin/check").stat().st_ino != original.stat().st_ino
        with pytest.raises(FileExistsError):
            fs.write(export, "bin/check", b"different", mode=0o444)
        original.write_bytes(b"live edit")
        fs.seal(export)
        with fs.open(export) as bundle:
            assert stat.S_IMODE(bundle.info.mode) == 0o555
            assert bundle.read("bin/check").data == pinned.data
            assert bundle.read("bin/check").info.links == 1
            assert stat.S_IMODE(bundle.read("bin/check").info.mode) == 0o555
            assert stat.S_IMODE(bundle.read("data.txt").info.mode) == 0o444
            assert stat.S_IMODE(bundle.inventory()["bin"].mode) == 0o555

        foreign = tmp_path / "foreign"
        foreign.mkdir()
        (foreign / "file").write_bytes(b"outside")
        alias = tmp_path / "alias"
        alias.symlink_to(foreign, target_is_directory=True)
        (checkout / "parent").symlink_to(foreign, target_is_directory=True)
        (checkout / "leaf").symlink_to(foreign / "file")
        with pytest.raises(OSError):
            with fs.open(alias):
                pytest.fail("symbolic root was opened")
        with fs.open(checkout) as source:
            for path in ("leaf", "parent/file"):
                with pytest.raises(OSError):
                    source.read(path)
        with pytest.raises(OSError):
            fs.write(checkout, "parent/copy", b"outside write", mode=0o444)
        assert not (foreign / "copy").exists()

        export.chmod(0o755)
        os.link(export / "data.txt", export / "alias")
        with fs.open(export) as bundle:
            assert bundle.read("data.txt").info.links == 2
    finally:
        fs.discard(directory)
    assert not directory.exists()

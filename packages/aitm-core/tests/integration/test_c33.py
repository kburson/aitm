"""Qualify confined bundle files against the native filesystem."""

import os
import stat
import sys
from pathlib import Path

import pytest

from aitm_core.store.bundle_filesystem import PosixBundleFilesystem

pytestmark = pytest.mark.skipif(
    sys.platform not in {"darwin", "linux"}, reason="POSIX bundle filesystem"
)


def test_bundle_confines_reads_and_seals_independent_exact_mode_copies(
    tmp_path, monkeypatch
):
    fs = PosixBundleFilesystem()
    mkdir = Path.mkdir

    def refuse_source(path, *args, **kwargs):
        if path.name == "source":
            raise PermissionError("injected source creation failure")
        return mkdir(path, *args, **kwargs)

    with monkeypatch.context() as failed_stage:
        failed_stage.setattr(Path, "mkdir", refuse_source)
        with pytest.raises(PermissionError, match="injected source creation failure"):
            fs.create_capture(tmp_path)
    assert not list(tmp_path.iterdir())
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


@pytest.mark.parametrize("changed", ["root", "parent", "during-removal"])
def test_bundle_discard_refuses_changed_directory_without_touching_replacement(
    tmp_path, monkeypatch, changed
):
    import shutil
    from types import SimpleNamespace

    from aitm_core.store import bundle_filesystem

    filesystem = PosixBundleFilesystem()
    parent = tmp_path / "live-parent"
    parent.mkdir()
    directory = filesystem.create_capture(parent)
    filesystem.write(directory / "source", "retained.txt", b"owned", mode=0o444)
    filesystem.seal(directory / "source")
    pinned = directory.stat()

    standby = tmp_path / "standby"
    replacement = standby / directory.name
    replacement.mkdir(parents=True)
    canary = replacement / "unrelated.txt"
    canary.write_bytes(b"preserve replacement")
    original_mode = replacement.stat().st_mode
    moved = False

    def substitute_directory():
        nonlocal moved
        if moved:
            return
        moved = True
        retired = tmp_path / "retired"
        if changed == "parent":
            parent.rename(retired)
            standby.rename(parent)
        else:
            directory.rename(retired)
            replacement.rename(directory)

    def move_after_chmod(descriptor, mode):
        os.fchmod(descriptor, mode)
        if changed != "during-removal" and os.path.samestat(
            os.fstat(descriptor), pinned
        ):
            substitute_directory()

    def move_after_unlink(name, *, dir_fd):
        os.unlink(name, dir_fd=dir_fd)
        if changed == "during-removal":
            substitute_directory()

    def refuse_path_cleanup(*args, **kwargs):
        pytest.fail("discard attempted an unpinned pathname cleanup")

    native = SimpleNamespace(
        **(vars(os) | {"fchmod": move_after_chmod, "unlink": move_after_unlink})
    )
    with monkeypatch.context() as inject:
        inject.setattr(bundle_filesystem, "os", native)
        inject.setattr(shutil, "rmtree", refuse_path_cleanup)
        with pytest.raises(OSError, match="Bundle directory changed"):
            filesystem.discard(directory)

    assert moved
    assert (directory / canary.name).read_bytes() == b"preserve replacement"
    assert directory.stat().st_mode == original_mode
    if changed == "during-removal":
        assert not list((tmp_path / "retired").iterdir())

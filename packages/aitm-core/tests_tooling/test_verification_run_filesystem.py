"""Exercise the native verification artifact operations outside the Core roster."""

import os
import stat

import pytest


def test_run_directories_and_manifest_keep_native_modes_and_exclusivity(
    tmp_path, monkeypatch
):
    from aitm_core.verification import run_filesystem

    selected = run_filesystem.RUN_FILESYSTEM
    runs = tmp_path / "verification" / "runs"
    run = runs / "exact-run"
    manifest = run / "manifest.json"
    content = b"exact manifest bytes\0\xff\n"
    synced = []

    def observe_sync(fd):
        assert os.fstat(fd).st_size == len(content)
        assert manifest.read_bytes() == content
        os.fsync(fd)
        synced.append(manifest)

    monkeypatch.setattr(run_filesystem, "fsync", observe_sync)
    mask = os.umask(0o027)
    try:
        selected.ensure_runs(runs)
        selected.ensure_runs(runs)
        selected.create_run(run)
        selected.retain_manifest(manifest, content)
    finally:
        os.umask(mask)

    assert stat.S_IMODE(runs.parent.stat().st_mode) == 0o750
    assert (
        stat.S_IMODE(runs.stat().st_mode) == stat.S_IMODE(run.stat().st_mode) == 0o700
    )
    assert stat.S_IMODE(manifest.stat().st_mode) == 0o640
    with pytest.raises(FileExistsError):
        selected.create_run(run)
    with pytest.raises(FileExistsError):
        selected.retain_manifest(manifest, b"must not replace existing bytes")
    assert manifest.read_bytes() == content
    assert synced == [manifest]

"""Explicitly verify and test an already published wheel."""

import hashlib
from pathlib import Path

import pytest

from tests.packaging.release_checker import (
    CheckHeld,
    install_staged,
    request_file,
    stage,
)


def test_exact_published_core(request, tmp_path):
    manifest = request.config.getoption("--release-manifest")
    report = request.config.getoption("--release-report")
    if not manifest or not report:
        pytest.fail(
            "supply --release-manifest and --release-report for published Core qualification"
        )
    try:
        approval = request_file(Path(manifest))
        controller = request.config.getoption("--release-controller") or approval.source
        directory = tmp_path / "verified"
        stage(approval, directory, controller)
        staging_hash = hashlib.sha256(
            (directory / "verified-release.json").read_bytes()
        ).hexdigest()
        install_staged(
            approval,
            directory,
            Path(report),
            controller,
            staging_hash,
            reference_laptop=request.config.getoption("--release-reference-laptop"),
        )
    except CheckHeld as error:
        pytest.fail(str(error))

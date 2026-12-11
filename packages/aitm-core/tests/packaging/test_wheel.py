"""Verify the C5 wheel contract and qualify a supplied artifact when requested."""

import json
import os
import sys
from hashlib import sha256
from pathlib import Path

import pytest

from tests.packaging.installed_runner import (
    PACKAGE,
    QualificationError,
    WheelArtifact,
    _environment,
    _execute_suite,
    load_manifest,
    qualify_wheel,
    read_artifact,
    stage_harness,
)


def test_wheel_digest_is_checked_before_install(tmp_path):
    artifact = tmp_path / "aitm_core-0.1.0-py3-none-any.whl"
    artifact.write_bytes(b"unexpected wheel")
    request = WheelArtifact(artifact, "0" * 64, "a" * 40, tmp_path / "requirements.txt")
    with pytest.raises(QualificationError, match="wheel SHA-256 differs"):
        qualify_wheel(request, "darwin")


def test_manifest_cannot_omit_required_platform_lane(tmp_path):
    manifest = json.loads((PACKAGE / "tests/packaging/suite_manifest.json").read_text())
    del manifest["linux"]
    bad_manifest = tmp_path / "manifest.json"
    bad_manifest.write_text(json.dumps(manifest))
    with pytest.raises(QualificationError, match="required suite groups"):
        load_manifest(bad_manifest)


def test_manifest_cannot_duplicate_or_escape_selected_tests(tmp_path):
    manifest = json.loads((PACKAGE / "tests/packaging/suite_manifest.json").read_text())
    manifest["native"].append("../outside/test_other.py")
    bad_manifest = tmp_path / "manifest.json"
    bad_manifest.write_text(json.dumps(manifest))
    with pytest.raises(QualificationError, match="invalid test selector"):
        load_manifest(bad_manifest)


def test_staged_harness_preserves_only_pytest_configuration(tmp_path):
    harness = stage_harness(tmp_path)
    assert harness == tmp_path.resolve() / "packages/aitm-core"
    assert (harness / "tests/unit/conftest.py").read_bytes() == (
        PACKAGE / "tests/unit/conftest.py"
    ).read_bytes()
    assert (harness / "tests/support/__init__.py").is_file()
    assert (harness / "tests/integration/__init__.py").is_file()
    config = (harness / "pyproject.toml").read_text()
    assert "[project]" not in config
    assert "--import-mode=importlib" in config
    assert "post_release" in config


def test_artifact_manifest_rejects_source_and_dependency_substitution(tmp_path):
    artifact = tmp_path / "aitm_core-0.1.0-py3-none-any.whl"
    artifact.write_bytes(b"fixture wheel")
    requirements = tmp_path / "requirements.txt"
    requirements.write_bytes(b"lock-derived requirements")
    path = tmp_path / "artifact.json"
    path.write_text(
        json.dumps(
            {
                "source": "a" * 40,
                "wheel": artifact.name,
                "sha256": sha256(artifact.read_bytes()).hexdigest(),
                "requirements_sha256": sha256(requirements.read_bytes()).hexdigest(),
            }
        )
    )
    manifest_hash = sha256(path.read_bytes()).hexdigest()
    assert read_artifact(path, manifest_hash, "a" * 40).path == artifact
    with pytest.raises(QualificationError, match="manifest source differs"):
        read_artifact(path, manifest_hash, "b" * 40)
    requirements.write_bytes(b"changed requirements")
    with pytest.raises(QualificationError, match="requirements SHA-256 differs"):
        read_artifact(path, manifest_hash, "a" * 40)


def test_required_installed_node_cannot_be_skipped(tmp_path):
    harness = stage_harness(tmp_path)
    selected = "tests/integration/c59_skip_probe.py"
    (harness / selected).write_text(
        "import pytest\n\ndef test_required():\n    pytest.skip('unexpected denial')\n"
    )
    interpreter = Path(sys.executable)
    with pytest.raises(QualificationError, match="incomplete installed suite: denial"):
        _execute_suite(
            interpreter,
            harness,
            _environment(interpreter, False),
            tmp_path,
            "denial",
            [selected],
        )


def test_parallel_native_workers_execute_the_complete_inventory(tmp_path):
    harness = stage_harness(tmp_path)
    paths = [f"tests/integration/c59_native_{name}.py" for name in ("left", "right")]
    for relative_path in paths:
        (harness / relative_path).write_text(
            "def test_first(): pass\n\ndef test_second(): pass\n"
        )
    interpreter = Path(sys.executable)
    report = _execute_suite(
        interpreter,
        harness,
        _environment(interpreter, False),
        tmp_path,
        "native",
        paths,
        workers=2,
    )
    assert set(report["nodes"]) == {
        f"{path}::{test}" for path in paths for test in ("test_first", "test_second")
    }
    assert report["workers"] == 2


def test_installed_matrix():
    manifest = os.environ.get("AITM_C59_ARTIFACT_MANIFEST")
    if manifest is None:
        assert not os.getenv("AITM_REQUIRE_C59_WHEEL"), (
            "required candidate manifest is absent"
        )
        pytest.skip("requires an exact wheel manifest")
    request = read_artifact(
        Path(manifest), os.getenv("AITM_C59_MANIFEST_SHA256"), os.getenv("GITHUB_SHA")
    )
    report = qualify_wheel(
        request,
        sys.platform,
        reference_laptop=os.getenv("AITM_C52_REFERENCE_LAPTOP") == "1",
    )
    output = os.environ.get("AITM_C59_REPORT")
    assert output, "exact wheel report destination is required"
    Path(output).write_text(report.to_json() + "\n")

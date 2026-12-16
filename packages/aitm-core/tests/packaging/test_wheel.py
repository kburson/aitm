"""Verify the C5 wheel contract and qualify a supplied artifact when requested."""

import json
import os
import sys
from hashlib import sha256
from pathlib import Path
from shutil import rmtree
from zipfile import ZipFile

import pytest

from tests.packaging import installed_runner
from tests.packaging.installed_runner import (
    IDENTITY_PROBE,
    PACKAGE,
    QualificationError,
    WheelArtifact,
    _environment,
    _execute_suite,
    _run,
    _verify_harness,
    load_manifest,
    qualify_wheel,
    read_artifact,
    stage_harness,
    verify_matrix_reports,
)


def test_wheel_digest_is_checked_before_install(tmp_path):
    artifact = tmp_path / "aitm_core-0.1.0-py3-none-any.whl"
    artifact.write_bytes(b"unexpected wheel")
    request = WheelArtifact(artifact, "0" * 64, "a" * 40, tmp_path / "requirements.txt")
    with pytest.raises(QualificationError, match="wheel SHA-256 differs"):
        qualify_wheel(request, "darwin")


def test_unsupported_host_is_refused_before_install(tmp_path):
    artifact = tmp_path / "aitm_core-0.1.0-py3-none-any.whl"
    artifact.write_bytes(b"wheel fixture")
    request = WheelArtifact(
        artifact,
        sha256(artifact.read_bytes()).hexdigest(),
        "a" * 40,
        tmp_path / "requirements.txt",
    )
    with pytest.raises(QualificationError, match="unsupported qualification platform"):
        qualify_wheel(request, "unsupported")
    assert not request.requirements.exists()


@pytest.mark.parametrize(
    ("fault", "expected_error"),
    [
        ("stale", "installed Core payload differs"),
        ("editable", "editable Core install"),
    ],
)
def test_installed_payload_probe_refuses_stale_or_editable_core(
    tmp_path, fault, expected_error
):
    consumer = tmp_path / "consumer"
    interpreter = consumer / "bin/python"
    env = _environment(interpreter, False)
    _run(("uv", "venv", "--python", sys.executable, consumer), cwd=tmp_path, env=env)
    site = Path(
        _run(
            (
                interpreter,
                "-I",
                "-c",
                "import sysconfig; print(sysconfig.get_path('purelib'))",
            ),
            cwd=tmp_path,
            env=env,
        ).strip()
    )
    module = site / "aitm_core/__init__.py"
    module.parent.mkdir()
    module.write_bytes(b"# original installed fixture\n")
    launcher = interpreter.with_name("aitm")
    launcher.write_text("# fixture launcher\n")
    metadata = site / "aitm_core-0.1.0.dist-info"
    metadata.mkdir()
    (metadata / "METADATA").write_text("Name: aitm-core\nVersion: 0.1.0\n")
    (metadata / "RECORD").write_text(
        "aitm_core/__init__.py,,\n" + os.path.relpath(launcher, site) + ",,\n"
    )
    wheel = tmp_path / "aitm_core-0.1.0-py3-none-any.whl"
    with ZipFile(wheel, "w") as archive:
        archive.write(module, "aitm_core/__init__.py")
    probe = (interpreter, "-I", "-c", IDENTITY_PROBE, wheel)
    assert json.loads(_run(probe, cwd=tmp_path, env=env))["matched_product_files"] == 1
    if fault == "stale":
        module.write_bytes(b"# stale installed file\n")
    else:
        (metadata / "direct_url.json").write_text('{"dir_info":{"editable":true}}')
    with pytest.raises(QualificationError, match=expected_error):
        _run(probe, cwd=tmp_path, env=env)


def test_manifest_cannot_omit_required_platform_lane(tmp_path):
    manifest = json.loads((PACKAGE / "tests/packaging/suite_manifest.json").read_text())
    del manifest["linux"]
    bad_manifest = tmp_path / "manifest.json"
    bad_manifest.write_text(json.dumps(manifest))
    with pytest.raises(QualificationError, match="required suite groups"):
        load_manifest(bad_manifest)


def test_manifest_cannot_duplicate_or_escape_selected_tests(tmp_path):
    manifest = json.loads((PACKAGE / "tests/packaging/suite_manifest.json").read_text())
    manifest["installed_cli"].append("../outside/test_other.py")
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


@pytest.mark.parametrize(
    ("option", "target", "failed_check"),
    [
        ("--rootdir", "..", "required selector did not collect"),
        ("--confcutdir", "..", 'pytestconfig.getoption("confcutdir")'),
        ("-c", "pyproject.toml", "pytestconfig.inipath == root"),
        ("--import-mode", "prepend", 'pytestconfig.getoption("importmode")'),
    ],
)
def test_run_rejects_wrong_effective_pytest_configuration(
    tmp_path, monkeypatch, option, target, failed_check
):
    harness = stage_harness(tmp_path)
    interpreter = Path(sys.executable)
    make_command = installed_runner._pytest

    def substitute(executable, package, receipt, options=()):
        command = list(make_command(executable, package, receipt, options))
        if option == "--import-mode":
            command[command.index("--import-mode=importlib")] = f"{option}={target}"
        else:
            command[command.index(option) + 1] = target
        return tuple(command)

    monkeypatch.setattr(installed_runner, "_pytest", substitute)
    with pytest.raises(QualificationError) as error:
        _verify_harness(
            interpreter, harness, _environment(interpreter, False), tmp_path
        )
    assert failed_check in str(error.value)


def test_run_rejects_missing_copied_helper(tmp_path):
    harness = stage_harness(tmp_path)
    rmtree(harness / "tests/support")
    interpreter = Path(sys.executable)
    with pytest.raises(QualificationError, match="No module named 'tests.support'"):
        _verify_harness(
            interpreter, harness, _environment(interpreter, False), tmp_path
        )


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


def test_required_installed_node_cannot_be_omitted_at_collection(tmp_path):
    harness = stage_harness(tmp_path)
    fixture = harness / "tests/integration/c59-omission"
    fixture.mkdir()
    (fixture / "conftest.py").write_text(
        "def pytest_collection_modifyitems(items):\n"
        "    items[:] = [item for item in items if item.name != 'test_required']\n"
    )
    probe = fixture / "test_selection.py"
    probe.write_text("def test_kept(): pass\n\ndef test_required(): pass\n")
    selected = probe.relative_to(harness).as_posix()
    interpreter = Path(sys.executable)
    with pytest.raises(QualificationError, match="required selector did not collect"):
        _execute_suite(
            interpreter,
            harness,
            _environment(interpreter, False),
            tmp_path,
            "omission",
            [selected + "::test_kept", selected + "::test_required"],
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


def _matrix_reports(root, profiles):
    for host, profile in zip(
        ("linux", "darwin")[: len(profiles)], profiles, strict=True
    ):
        suites = {"installed_cli", host, "smoke"}
        if profile == "full":
            suites |= {"guarded_contracts", "transition", "performance", "native"}
        report = {
            "source": "a" * 40,
            "wheel_sha256": "b" * 64,
            "requirements_sha256": "c" * 64,
            "suite_manifest_sha256": "d" * 64,
            "harness_sha256": "e" * 64,
            "profile": profile,
            "suites": dict.fromkeys(suites, {}),
        }
        folder = root / f"core-wheel-report-{host}"
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "report.json").write_text(json.dumps(report))


@pytest.mark.parametrize("profile", ["pr", "full"])
def test_matrix_accepts_each_complete_profile(tmp_path, profile):
    _matrix_reports(tmp_path, (profile, profile))
    verify_matrix_reports(tmp_path, "a" * 40, profile)


def test_matrix_refuses_mixed_or_unexpected_profiles(tmp_path):
    _matrix_reports(tmp_path, ("pr", "full"))
    with pytest.raises(QualificationError, match="disagree"):
        verify_matrix_reports(tmp_path, "a" * 40)
    _matrix_reports(tmp_path, ("pr", "pr"))
    with pytest.raises(QualificationError, match="not the full profile"):
        verify_matrix_reports(tmp_path, "a" * 40, "full")


def test_full_profile_requires_performance_suites(tmp_path):
    _matrix_reports(tmp_path, ("pr", "pr"))
    for host in ("linux", "darwin"):
        path = tmp_path / f"core-wheel-report-{host}/report.json"
        report = json.loads(path.read_text())
        report["profile"] = "full"
        path.write_text(json.dumps(report))
    with pytest.raises(QualificationError, match="incomplete for linux"):
        verify_matrix_reports(tmp_path, "a" * 40, "full")


def test_unknown_profile_is_refused_before_install(tmp_path):
    artifact = tmp_path / "aitm_core-0.1.0-py3-none-any.whl"
    artifact.write_bytes(b"wheel fixture")
    request = WheelArtifact(
        artifact,
        sha256(artifact.read_bytes()).hexdigest(),
        "a" * 40,
        tmp_path / "requirements.txt",
    )
    with pytest.raises(QualificationError, match="unknown qualification profile"):
        qualify_wheel(request, sys.platform, profile="quick")
    assert not request.requirements.exists()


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
        profile=os.getenv("AITM_C59_PROFILE", "full"),
    )
    output = os.environ.get("AITM_C59_REPORT")
    assert output, "exact wheel report destination is required"
    Path(output).write_text(report.to_json() + "\n")


def test_story_requires_complete_linux_report_and_full_still_needs_darwin(tmp_path):
    _matrix_reports(tmp_path, ("pr",))
    verify_matrix_reports(tmp_path, "a" * 40, "pr", story=True)
    with pytest.raises(FileNotFoundError):
        verify_matrix_reports(tmp_path, "a" * 40, "full")
    with pytest.raises(QualificationError, match="story"):
        verify_matrix_reports(tmp_path, "a" * 40, "full", story=True)
    with pytest.raises(QualificationError, match="incomplete"):
        verify_matrix_reports(tmp_path, "b" * 40, "pr", story=True)


def test_committed_manifest_assigns_cli_once():
    manifest = load_manifest(installed_runner.MANIFEST)
    assert manifest["installed_cli"] == ["tests/integration/test_cli_surface.py"]


@pytest.mark.parametrize("story", [True, False])
def test_missing_digest_fails_even_when_reports_agree(tmp_path, story):
    profile = "pr" if story else "full"
    _matrix_reports(tmp_path, (profile, profile))
    for path in tmp_path.glob("*/report.json"):
        report = json.loads(path.read_text())
        del report["wheel_sha256"]
        path.write_text(json.dumps(report))
    with pytest.raises(QualificationError, match="digest"):
        verify_matrix_reports(tmp_path, "a" * 40, profile, story=story)

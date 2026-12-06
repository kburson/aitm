"""Verify the profile generator's path contracts without using host services."""

import subprocess
import sys
from pathlib import Path

import pytest

from aitm_core.cli import doctor as doctor_cli
from aitm_core.setup import doctor
from aitm_core.verification import containment_macos
from aitm_core.verification.containment_macos import macos_profile, probe_macos
from aitm_core.verification.lanes import ContainmentCapability
from tests.integration.test_c11 import policy_inputs as policy_inputs
from tests.support.c35 import captured_authority as captured_authority
from tests.support.native_containment import (
    cli,
    qualify_bootstrap,
    use_contained_policy,
)
from tests.unit.test_c32 import execution_boundary as execution_boundary


def test_profile_limits_write_access_to_the_output_root():
    profile = macos_profile(
        (Path("/captured/source"), Path("/locked/environment")),
        Path("/test/output"),
        (Path("/tool/uv"),),
    )
    assert '(allow file-write* (subpath "/test/output"))' in profile
    assert '(subpath "/captured/source")' in profile
    assert '(subpath "/locked/environment")' in profile
    assert '(literal "/tool/uv")' in profile
    assert "(deny network*)" in profile
    assert "(deny default)" in profile
    assert '(allow file-read-data (literal "/"))' in profile
    assert '(subpath "/")' not in profile


@pytest.mark.parametrize(
    "inputs,output",
    [
        (("/private/source",), "/private/source/output"),
        (("/private/output/source",), "/private/output"),
        (("/private/output",), "/private/output"),
        (("relative/source",), "/private/output"),
        (("/private/source",), "/"),
        (("/private/source",), "/private/elsewhere/../output"),
    ],
)
def test_profile_refuses_unbounded_or_overlapping_paths(inputs, output):
    with pytest.raises(ValueError, match="containment"):
        macos_profile(tuple(map(Path, inputs)), Path(output), (Path("/tool/uv"),))


def test_profile_quotes_paths_without_creating_rules():
    profile = macos_profile(
        (Path('/source/quote"here'),),
        Path("/scratch/with space"),
        (Path("/tool/back\\slash"),),
    )
    assert r'(subpath "/source/quote\"here")' in profile
    assert '(subpath "/scratch/with space")' in profile
    assert r'(literal "/tool/back\\slash")' in profile


def test_probe_reports_when_the_helper_is_missing(monkeypatch):
    monkeypatch.setattr(sys, "platform", "darwin")
    monkeypatch.setattr(containment_macos.os, "access", lambda _path, _mode: False)
    capability = probe_macos()
    assert capability.assurance is None
    assert "missing" in capability.reason


def test_probe_is_unavailable_off_macos(monkeypatch):
    monkeypatch.setattr(sys, "platform", "linux")
    capability = probe_macos()
    assert capability.assurance is None
    assert "requires an actual macOS host" in capability.reason


def test_selected_helper_uses_its_capability_without_export_fallback():
    from unittest.mock import Mock

    from aitm_core.verification.containment_macos import MacOSLane
    from aitm_core.verification.lanes import ContainmentCapability

    helper = Path("/fixture/system/sandbox-exec")
    capability = ContainmentCapability(None, "fixture helper unavailable")
    probe = Mock(return_value=capability)
    selected = MacOSLane(helper, capability_probe=probe)

    assert selected.probe() == capability
    probe.assert_called_once_with(helper)


def test_doctor_and_bootstrap_project_selected_capability_without_native_launch(
    captured_authority, policy_inputs, tmp_path, monkeypatch
):
    authority = use_contained_policy(captured_authority)
    evidence = "fixture macOS capability qualified"
    standard = doctor.select_lane

    def selected(assurance):
        if assurance != "contained":
            return standard(assurance)
        return containment_macos.MacOSLane(
            capability_probe=lambda _: ContainmentCapability("contained", evidence)
        )

    def forbid_process(*args, **kwargs):
        pytest.fail("doctor workflow reached a real process")

    monkeypatch.setattr(subprocess, "Popen", forbid_process)
    monkeypatch.setattr(doctor, "select_lane", selected)
    monkeypatch.setattr(doctor_cli, "select_lane", selected)
    result = cli(authority.root, "doctor")
    assert "lane-probe" not in result["pending"]
    assert evidence in result["evidence"]
    qualify_bootstrap(tmp_path / "bootstrap", policy_inputs, evidence, monkeypatch)


@pytest.mark.parametrize(
    ("case", "assurance", "reason"),
    [
        ("qualified", "contained", "qualified"),
        ("helper failed", None, "probe failed (exit 12)"),
        ("proof changed", None, "probe failed (exit 0)"),
        ("process cancelled", None, "probe unavailable: TimeoutExpired"),
    ],
)
def test_native_probe_qualifies_only_when_helper_succeeds_and_writes_exact_proof(
    case, assurance, reason, monkeypatch
):
    from contextlib import nullcontext
    from types import SimpleNamespace

    private = Path("/fixture/probe")
    tools = Path("/fixture/tools")
    python = tools / "bin/python"
    created, written = [], []
    monkeypatch.setattr(
        containment_macos,
        "sys",
        SimpleNamespace(
            platform="darwin",
            executable=str(python),
            base_prefix=str(tools),
        ),
    )
    monkeypatch.setattr(containment_macos.os, "access", lambda *_: True)
    monkeypatch.setattr(
        containment_macos, "TemporaryDirectory", lambda **_: nullcontext(private)
    )
    monkeypatch.setattr(Path, "resolve", lambda self, **_: self)
    monkeypatch.setattr(Path, "mkdir", lambda self: created.append(self))
    monkeypatch.setattr(
        Path, "write_text", lambda self, text: written.append((self, text))
    )
    monkeypatch.setattr(
        Path,
        "read_text",
        lambda _: "sandbox-active" if case == "qualified" else "changed proof",
    )
    helper = Path("/fixture/sandbox-exec")
    output = private / "output"
    external = private / "private.txt"

    def run(argv, *, cwd, env, capture_output, timeout, check):
        assert argv[:2] == (helper, "-p")
        assert '(allow file-write* (subpath "/fixture/probe/output"))' in argv[2]
        assert argv[3:] == (
            python,
            "-B",
            "-c",
            containment_macos.PROBE,
            output / "proof",
            external,
        )
        assert (
            cwd == output
            and env["HOME"] == str(output)
            and env["TMPDIR"] == str(output)
        )
        assert capture_output and timeout == 10 and not check
        if case == "process cancelled":
            raise subprocess.TimeoutExpired(argv, timeout)
        return subprocess.CompletedProcess(argv, 12 if case == "helper failed" else 0)

    monkeypatch.setattr(containment_macos.subprocess, "run", run)
    observed = probe_macos(helper)
    assert observed.assurance == assurance
    assert reason in observed.reason
    assert created == [output]
    assert written == [(external, "outside the permitted roots")]


def test_sandbox_adapter_uses_the_captured_working_directory_as_a_read_root(
    monkeypatch,
):
    from types import SimpleNamespace

    from aitm_core.verification.lanes import LaunchResources

    assert isinstance(containment_macos.adapter(), containment_macos.MacOSLane)
    with pytest.raises(ValueError, match="absolute sandbox helper"):
        containment_macos.MacOSLane(Path("relative-helper"))
    source = Path("/fixture/source")
    output = Path("/fixture/output")
    runtime = SimpleNamespace(
        directory=Path("/fixture/runtime"),
        receipt=SimpleNamespace(
            identity=SimpleNamespace(
                tools=SimpleNamespace(
                    python="/fixture/locked/bin/python",
                    installer="/fixture/tool/uv",
                )
            )
        ),
    )
    resources = LaunchResources(
        SimpleNamespace(source_directory=source), runtime, output, "uv run pytest -q"
    )
    monkeypatch.setattr(Path, "resolve", lambda self, *, strict: self)
    helper = Path("/fixture/sandbox-exec")
    plan = containment_macos.MacOSLane(helper).command(resources)
    assert plan.argv[:2] == (str(helper), "-p")
    assert '(subpath "/fixture/source")' in plan.argv[2]
    assert '(subpath "/fixture/runtime")' in plan.argv[2]
    assert '(allow file-write* (subpath "/fixture/output"))' in plan.argv[2]
    assert plan.argv[3] == "/fixture/tool/uv"
    assert plan.argv[-3:] == ("--", "pytest", "-q")
    assert plan.cwd == source and plan.environment["HOME"] == str(output)

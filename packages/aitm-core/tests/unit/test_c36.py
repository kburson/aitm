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

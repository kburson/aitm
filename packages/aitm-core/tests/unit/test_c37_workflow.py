"""Check contained verification and readiness decisions using a fake lane."""

from dataclasses import replace
from json import loads
from pathlib import Path
from types import SimpleNamespace

import pytest

from aitm_core.cli import doctor as doctor_cli
from aitm_core.setup import doctor
from aitm_core.verification import run
from aitm_core.verification.lanes import CapturedExport, ContainmentCapability
from tests.integration.test_c11 import policy_inputs as policy_inputs
from tests.support.c35 import captured_authority as captured_authority
from tests.support.native_containment import (
    cli,
    qualify_bootstrap,
    use_contained_policy,
)
from tests.unit.test_c32 import execution_boundary as execution_boundary
from tests.unit.test_c35_workflow import VERIFY
from tests.unit.test_c35_workflow import captured_processes as captured_processes
from tests.unit.test_c35_workflow import failed_process as failed_process


@pytest.fixture
def set_linux_capability(monkeypatch):
    def set_capability(assurance, reason, *, command=None):
        def select(requested):
            if requested == "captured-export":
                return CapturedExport()
            assert requested == "contained"
            return SimpleNamespace(
                probe=lambda: ContainmentCapability(assurance, reason),
                command=command,
            )

        for module in (doctor, doctor_cli, run):
            monkeypatch.setattr(module, "select_lane", select)

    return set_capability


@pytest.mark.parametrize("available", [True, False], ids=["qualified", "unavailable"])
def test_doctor_reports_contained_lane_capability(
    captured_authority, set_linux_capability, available
):
    authority = use_contained_policy(captured_authority)
    reason = "fixture Bubblewrap " + ("qualified" if available else "unavailable")
    set_linux_capability("contained" if available else None, reason)

    diagnosis = cli(authority.root, "doctor")
    assert ("lane-probe" not in diagnosis["pending"]) == available
    assert reason in diagnosis["evidence"]


def test_unavailable_linux_lane_refuses_before_capture_and_preserves_revision(
    captured_authority, set_linux_capability, monkeypatch
):
    authority = use_contained_policy(captured_authority)
    reason = "fixture Bubblewrap unavailable"
    set_linux_capability(None, reason)
    before = authority.repo.tip()

    def unexpected(*_args, **_kwargs):
        pytest.fail("unavailable lane reached capture or process runtime")

    monkeypatch.setattr(run, "capture_inputs", unexpected)
    monkeypatch.setattr(run, "NativeVerificationProcess", unexpected)
    result = cli(authority.root, "test", *authority.args)

    assert result["local"] == "unavailable"
    assert result["pending"] == ["lane-probe"]
    assert reason in result["evidence"]
    assert authority.repo.tip() == before


def test_bootstrap_reports_selected_contained_lane(
    tmp_path, policy_inputs, monkeypatch, set_linux_capability
):
    reason = "fixture Bubblewrap qualified"
    set_linux_capability("contained", reason)
    qualify_bootstrap(tmp_path / "bootstrap", policy_inputs, reason, monkeypatch)


def test_contained_receipt_records_source_assurance_command_and_output(
    captured_authority, captured_processes, set_linux_capability, monkeypatch
):
    authority = use_contained_policy(captured_authority)
    verify, _, events = captured_processes
    helper = "/fixture/selected-bwrap"
    source = authority.install_tree(
        authority.repo.branch,
        "d" * 40,
        {
            "pyproject.toml": b'[project]\nname = "fixture"\n',
            "uv.lock": b"version = 1\n",
            "verify.py": VERIFY,
        },
    )

    def command(resources):
        launch = CapturedExport().command(resources)
        return replace(launch, argv=(helper, *launch.argv))

    fake_process = run.NativeVerificationProcess

    class Process:
        def start(self, launch, stdout, stderr):
            assert launch.argv[0] == helper
            return fake_process().start(
                replace(launch, argv=launch.argv[1:]), stdout, stderr
            )

    monkeypatch.setattr(run, "NativeVerificationProcess", Process)
    set_linux_capability("contained", "fixture Bubblewrap qualified", command=command)
    prepared = cli(authority.root, "test", "prepare", *authority.args)
    assert prepared["local"] == "completed", prepared["evidence"]

    result = cli(authority.root, "test", *authority.args)
    assert result["local"] == "completed", result["evidence"]
    receipt_path = Path(loads(result["evidence"][0])["receipt"])
    receipt = loads(receipt_path.read_bytes())
    assert receipt["selected_assurance"] == receipt["proven_assurance"] == "contained"
    assert receipt["source"] == source
    assert receipt["command"] == [helper, *verify]
    assert (
        receipt_path.with_name("stdout.log").read_bytes() == b"captured dependency 41\n"
    )
    assert events.count("start") == 1

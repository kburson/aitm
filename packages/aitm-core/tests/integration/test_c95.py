"""Prove capture-bound selection through the actual Git and uv managed runner."""

from json import dumps, loads
from os import getenv
from pathlib import Path

from aitm_core.models.common import LocalOutcome
from aitm_core.models.operations import story_event_path
from aitm_core.models.selection import SelectorProof
from aitm_core.services import ServicePorts, preflight_policy
from aitm_core.verification.receipts import VerificationReceipt
from aitm_core.verification.run import run_verification
from tests.integration.test_c08 import DEFAULT, commit_file, configured_settings, git
from tests.integration.test_c08 import topology as topology
from tests.integration.test_c16 import cli
from tests.integration.test_c32 import installed_attempt
from tests.integration.test_c34 import captured_project
from tests.integration.test_c34 import wheel_origin as wheel_origin
from tests.unit.test_c95 import provider


def _receipt(evidence):
    path = Path(loads(evidence[0])["receipt"])
    return (
        VerificationReceipt.model_validate_json(path.read_bytes()),
        (path.parent / "stdout.log").read_text(),
    )


def test_managed_selection_uses_exact_capture_without_successful_fallback_laundering(
    topology, tmp_path, wheel_origin
):
    installation, binding = installed_attempt(topology)
    root = Path(binding.worktree)
    git(root, "switch", "-q", "verification")
    _, wheel_url, _ = wheel_origin
    captured_project(root, tmp_path, wheel_url)
    runner = b"""\
import runpy
import sys

import fixture_dep

assert fixture_dep.VALUE == 41
if len(sys.argv) == 1:
    print("baseline runner")
else:
    assert len(sys.argv) == 3 and sys.argv[1] == "--", sys.argv
    runpy.run_path(sys.argv[2], run_name="__main__")
"""
    commit_file(root, "verify.py", runner)
    commit_file(root, "test_selected.py", b'print("selected runner")\n')
    source = commit_file(
        root, "test_failure.py", b'print("selected failure")\nraise SystemExit(7)\n'
    )
    assurance = getenv("AITM_TEST_SELECTOR_ASSURANCE", "captured-export")
    assert assurance in ("captured-export", "contained")
    config = (
        configured_settings(topology.genesis)
        .replace("uv run pytest", "uv run python verify.py")
        .replace('assurance = "captured-export"', f'assurance = "{assurance}"')
        .replace("enabled = []", 'enabled = ["fixture"]')
        .replace('prepare_network = "deny"', 'prepare_network = "allow"')
        + '\n[test.selection]\nstrategy = "fixture"\non_unavailable = "baseline"\n'
    )
    commit_file(topology.code, ".aitm.toml", config.encode())
    git(topology.code, "push", "-q", "origin", f"HEAD:{DEFAULT}")
    policy = preflight_policy(installation).policy
    assert policy is not None and policy.config.test.selection.strategy == "fixture"
    binding_args = (
        "16",
        "--binding",
        binding.identity,
        "--generation",
        str(binding.generation),
        "--session",
        binding.session,
    )
    prepared = cli(root, "test", "prepare", *binding_args)
    assert prepared["local"] == "completed", prepared["evidence"]

    seen = []

    def run_selected(path):
        def choose(request):
            seen.append(request)
            return SelectorProof(
                request=request.digest,
                outcome="selected",
                obligations=(path,),
                reason="captured fixture obligation",
            )

        return run_verification(
            installation,
            16,
            binding.identity,
            binding.generation,
            binding.session,
            ports=ServicePorts(extension_declarations=(provider(choose),)),
        )

    selected = run_selected("test_selected.py")
    assert selected.local == LocalOutcome.COMPLETED, selected.evidence
    receipt, output = _receipt(selected.evidence)
    assert output == "selected runner\n"
    assert receipt.source.commit == source
    assert receipt.proven_assurance == assurance
    assert receipt.selection.mode == "selected"
    assert (
        receipt.selection.capture_manifest
        == receipt.capture_manifest
        == seen[0].manifest.digest
    )
    assert (
        receipt.selection.policy_digest == receipt.policy_digest == policy.source.digest
    )
    assert receipt.selection.request_digest == seen[0].digest
    assert receipt.selection.base == binding.source
    assert receipt.selection.provider == "fixture.select"
    assert receipt.selection.obligations == ("test_selected.py",)
    legacy = receipt.model_dump(mode="json", by_alias=True)
    legacy.pop("selection")
    assert VerificationReceipt.model_validate_json(dumps(legacy)).selection is None

    fallback = cli(root, "test", *binding_args)
    assert fallback["local"] == "completed", fallback["evidence"]
    baseline, output = _receipt(fallback["evidence"])
    assert output == "baseline runner\n"
    assert baseline.proven_assurance == assurance
    assert baseline.selection.mode == "baseline" and baseline.selection.fallback
    assert "not installed" in baseline.selection.reason
    assert baseline.capture_manifest == receipt.capture_manifest

    failed = run_selected("test_failure.py")
    assert failed.local == LocalOutcome.REFUSED, failed.evidence
    failure, output = _receipt(failed.evidence)
    assert output == "selected failure\n"
    assert failure.result == "failed" and failure.exit_code == 7
    assert failure.selection.mode == "selected" and not failure.selection.fallback

    repo = installation.repository
    before = repo.tip()
    invalid = run_verification(
        installation,
        16,
        binding.identity,
        binding.generation,
        binding.session,
        ports=ServicePorts(
            extension_declarations=(
                provider(
                    lambda _: SelectorProof(
                        request="0" * 64, outcome="unavailable", reason="stale proof"
                    ),
                ),
            )
        ),
    )
    assert invalid.local == LocalOutcome.REFUSED, invalid.evidence
    assert loads(invalid.evidence[0])["mode"] == "failed"
    assert repo.tip() == before

    commit_file(
        topology.code,
        ".aitm.toml",
        config.replace(
            'on_unavailable = "baseline"', 'on_unavailable = "hold"'
        ).encode(),
    )
    git(topology.code, "push", "-q", "origin", f"HEAD:{DEFAULT}")
    held = cli(root, "test", *binding_args)
    assert held["local"] == "unavailable" and "test-selection" in held["pending"]
    assert loads(held["evidence"][0])["mode"] == "hold"
    assert repo.tip() == before
    path = story_event_path(16)
    events = map(loads, repo.read_blobs(before.tree, (path,))[path].splitlines())
    assert (
        sum(
            event["type"] == "core.execution.recorded"
            and event["data"]["phase"] == "started"
            for event in events
        )
        == 3
    )

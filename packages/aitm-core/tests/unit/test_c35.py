"""Protect the verification command and assurance boundaries."""

import os
from pathlib import Path

import pytest

from aitm_core.verification.lanes import capture_command, select_lane


def test_uv_run_uses_pinned_installer_and_offline_no_sync():
    installer = Path("/trusted/bin/uv")
    assert capture_command("uv run python 'check inputs.py'", installer) == (
        os.fspath(installer),
        "--no-config",
        "run",
        "--no-sync",
        "--offline",
        "--no-python-downloads",
        "--",
        "python",
        "check inputs.py",
    )


@pytest.mark.parametrize(
    "command", ["sh -c 'echo test'", "uv sync", "uv run", "uv run --online x"]
)
def test_unmanaged_command_cannot_bypass_the_locked_launcher(command):
    with pytest.raises(ValueError, match="verification command"):
        capture_command(command, Path("/trusted/bin/uv"))


def test_contained_never_uses_export_adapter_on_unknown_platform():
    assert select_lane("contained", "unsupported").probe().assurance is None
    assert (
        select_lane("captured-export", "unsupported").probe().assurance
        == "captured-export"
    )


def test_pre_review_requires_an_exact_hosted_candidate():
    from aitm_core.models.attempts import ExecutionCandidate, SourceSnapshot
    from aitm_core.verification.guards import (
        HostedCandidate,
        LocalCandidateProof,
        VerificationBasis,
        candidate_guard,
    )

    source = SourceSnapshot(commit="a" * 40, tree="b" * 40)
    tested = SourceSnapshot(commit="c" * 40, tree="d" * 40)
    candidate = ExecutionCandidate(source=source, capture_manifest="e" * 64)
    basis = VerificationBasis(
        story=42,
        attempt="attempt-1",
        generation=1,
        candidate=candidate,
        policy="f" * 64,
        source_proof="story-tagged",
        expansion_resolved=True,
        hosted=HostedCandidate(
            "owner/repo", 601, "refs/heads/trunk", "1" * 40, source, tested
        ),
    )
    calls = []

    def local(current):
        return LocalCandidateProof(
            current.story,
            current.attempt,
            current.generation,
            current.candidate,
            current.policy,
            "passed",
        )

    def hosted(stale):
        def read(target):
            calls.append(target)
            return (stale, "passed")

        return read

    assert candidate_guard(basis, local, hosted(basis.hosted)).status == "pass"
    from dataclasses import replace

    stale = replace(basis.hosted, base="2" * 40)
    assert candidate_guard(basis, local, hosted(stale)).status == "blocked"
    assert candidate_guard(basis, local, None).status == "unavailable"
    assert (
        candidate_guard(
            replace(basis, expansion_resolved=False), local, hosted(stale)
        ).status
        == "blocked"
    )
    assert calls == [basis.hosted, basis.hosted]


def test_recording_an_unknown_launch_does_not_report_verification_complete():
    from aitm_core.execution.executor import ExecutionResult
    from aitm_core.models.common import CommandResult, LocalOutcome, PublicationOutcome
    from aitm_core.verification.run import verification_command

    observed = ExecutionResult(
        CommandResult(
            operation_id="execution",
            local=LocalOutcome.COMPLETED,
            publication=PublicationOutcome.VERIFIED,
        ),
    )
    result = verification_command(observed, None)
    assert result.local == LocalOutcome.UNAVAILABLE
    assert result.publication == PublicationOutcome.VERIFIED


def test_configured_candidate_guard_retains_code_and_story_read():
    from datetime import datetime
    from hashlib import sha256

    from aitm_core.events import core_reducers, fold
    from aitm_core.machine.guards import GuardCall, core_guard
    from aitm_core.machine.profile import WorkflowEdge
    from aitm_core.models.attempts import (
        AttemptStarted,
        ClockChanged,
        ExecutionCandidate,
        SourceSnapshot,
    )
    from aitm_core.models.operations import ReadExpectation, story_event_path
    from aitm_core.relationships import EventContext
    from aitm_core.rules.trips import _append
    from aitm_core.services import ServicePorts
    from aitm_core.store.memory_backend import MemoryBackend
    from aitm_core.verification.guards import (
        CandidateVerification,
        HostedCandidate,
        LocalCandidateProof,
        VerificationBasis,
    )
    from tests.unit.test_c15 import OWNER, STAMP, graduated

    policy = "f" * 64
    source = SourceSnapshot(commit="a" * 40, tree="b" * 40)
    candidate = ExecutionCandidate(source=source, capture_manifest="e" * 64)
    tested = SourceSnapshot(commit="c" * 40, tree="d" * 40)
    target = HostedCandidate(
        "owner/repo", 601, "refs/heads/trunk", "1" * 40, source, tested
    )
    raw = graduated()
    reducers = core_reducers()
    state = fold([raw], reducers)
    attempt = AttemptStarted(
        attempt="attempt-1",
        generation=1,
        plan_generation=1,
        source=source,
        binding="binding-1",
        allowance_millis=1000,
    )
    clock = ClockChanged(
        attempt=attempt.attempt,
        generation=attempt.generation,
        cause_event_id="attempt-open:started:16",
        **{"from": None, "to": "active"},
        observed_at=datetime.fromisoformat(STAMP),
        used_millis=0,
    )
    appended = _append(
        EventContext("attempt-open", OWNER, STAMP, policy),
        state,
        raw,
        [
            ("core.attempt.started", attempt, "started"),
            ("core.attempt.clock.changed", clock, "clock"),
        ],
        include_null_data=True,
    )
    raw += b"".join(record + b"\n" for record in appended.records)
    path = story_event_path(16)
    backend = MemoryBackend({path: raw})
    lifecycle = fold(raw.splitlines(keepends=True), reducers).domains["lifecycle"]
    call = GuardCall(
        "core.dev.review-candidate-current",
        1,
        "onEnter",
        backend.snapshot(),
        lifecycle,
        WorkflowEdge.model_validate({"from": "dev", "to": "review"}),
        {path: raw},
        policy,
    )

    port = CandidateVerification(
        basis=lambda _: VerificationBasis(
            16,
            attempt.attempt,
            attempt.generation,
            candidate,
            policy,
            "story-tagged",
            True,
            target,
        ),
        local=lambda _: LocalCandidateProof(
            16, attempt.attempt, attempt.generation, candidate, policy, "passed"
        ),
        hosted=lambda observed: (observed, "passed"),
    )
    kind, exit_guard = ServicePorts(candidate_verification=port).workflow_guard_ports(
        source
    )
    result = core_guard(
        call, leaf_hours=4, kind_requirements=kind, story_exit_guards=exit_guard
    )
    assert (result.status, result.code) == (
        "pass",
        "exact-candidate-verification-current",
    )
    assert result.reads == (ReadExpectation(path=path, digest=sha256(raw).hexdigest()),)


@pytest.mark.parametrize("assurance", ["fake", "replay"])
def test_production_config_refuses_nonproduction_assurance(assurance):
    from pydantic import ValidationError

    from aitm_core.models.config import TestConfig

    with pytest.raises(ValidationError, match="assurance"):
        TestConfig.model_validate(
            {
                "command": "uv run python verify.py",
                "inputs": [],
                "assurance": assurance,
                "prepare_network": "deny",
            }
        )


def test_weaker_capability_never_reaches_workspace_or_process(monkeypatch):
    from types import SimpleNamespace

    from aitm_core.models.common import LocalOutcome
    from aitm_core.verification import run

    policy = SimpleNamespace(
        config=SimpleNamespace(test=SimpleNamespace(assurance="contained"))
    )
    checked = SimpleNamespace(outcome=LocalOutcome.COMPLETED, policy=policy)
    monkeypatch.setattr(run, "preflight_policy", lambda *a, **kw: checked)

    def probe():
        return SimpleNamespace(assurance="captured-export", reason="lower assurance")

    def refuse(*args, **kwargs):
        pytest.fail("weaker capability reached workspace or subprocess")

    monkeypatch.setattr(run, "select_lane", lambda _: SimpleNamespace(probe=probe))
    monkeypatch.setattr(run, "Workspace", refuse)
    monkeypatch.setattr(run, "NativeVerificationProcess", refuse)
    result = run.run_verification(None, 16, "binding-1", 1, "test-session")
    assert result.local == LocalOutcome.UNAVAILABLE
    assert result.pending == ("lane-probe",)


def test_contained_lane_import_refuses_absent_module_but_propagates_missing_dependency(
    monkeypatch,
):
    from aitm_core.verification import lanes

    module = "aitm_core.verification.containment_linux"

    def missing(name):
        assert name == module
        raise ModuleNotFoundError(name=name)

    monkeypatch.setattr(lanes, "import_module", missing)
    lane = select_lane("contained", "linux")
    assert lane.probe().assurance is None
    with pytest.raises(ValueError, match="unavailable on linux"):
        lane.command(None)

    def missing_dependency(_):
        raise ModuleNotFoundError(name="dependency")

    monkeypatch.setattr(lanes, "import_module", missing_dependency)
    with pytest.raises(ModuleNotFoundError, match="^$") as error:
        select_lane("contained", "linux")
    assert error.value.name == "dependency"


def test_locked_workspace_options_stay_before_the_command_boundary():
    installer = Path("/trusted/bin/uv")
    args = capture_command(
        "uv run --locked --all-packages python -m pytest packages/aitm-core/tests/unit",
        installer,
    )
    assert args[3:] == (
        "--no-sync",
        "--offline",
        "--no-python-downloads",
        "--locked",
        "--all-packages",
        "--",
        "python",
        "-m",
        "pytest",
        "packages/aitm-core/tests/unit",
    )


@pytest.mark.parametrize("suffix", ["", " --online python", " --env-file .env python"])
def test_locked_workspace_requires_a_command_without_more_uv_flags(suffix):
    with pytest.raises(ValueError, match="verification command"):
        capture_command("uv run --locked --all-packages" + suffix, Path("/trusted/uv"))

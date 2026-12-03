"""Hook, initialization and doctor decisions without shell or Git execution."""

from io import BytesIO
from pathlib import Path
from subprocess import CompletedProcess
from types import SimpleNamespace
from unittest.mock import MagicMock, Mock

import pytest

from aitm_core.models.common import LocalOutcome
from aitm_core.providers.githost import ProtectResult
from aitm_core.services import ServicePorts
from aitm_core.setup import doctor, hooks
from aitm_core.setup import init as bootstrap
from aitm_core.store.git_backend import ValidationRejected

CODE = "refs/heads/trunk"
PLAN = "refs/heads/planning"
REVIEW = "refs/heads/review"
OID = "a" * 40


def test_guard_refuses_planning_commits_and_allows_review_commits():
    head = Mock(return_value=CompletedProcess((), 0, PLAN.encode() + b"\n", b""))
    installation = SimpleNamespace(
        repository=SimpleNamespace(_run=head),
        store=SimpleNamespace(planning_ref=PLAN),
    )
    with pytest.raises(ValidationRejected, match="Ordinary commits"):
        hooks._guard(installation, "pre-commit", b"")
    head.return_value = CompletedProcess((), 0, REVIEW.encode() + b"\n", b"")
    hooks._guard(installation, "pre-commit", b"")
    assert head.call_count == 2


@pytest.mark.parametrize(
    "target,valid,chained",
    [(PLAN, False, False), (PLAN, True, True), (REVIEW, False, True)],
)
def test_pre_push_guards_only_planning_updates_before_chaining(
    monkeypatch, target, valid, chained
):
    repository = SimpleNamespace(oid_length=40)
    installation = SimpleNamespace(
        repository=repository,
        store=SimpleNamespace(planning_ref=PLAN),
        validated_code_ref=None,
    )
    directory = MagicMock()
    directory.__truediv__.return_value.exists.return_value = True
    monkeypatch.setattr(hooks, "state_directory", lambda _: directory)
    monkeypatch.setattr(hooks, "Repository", lambda *_: repository)
    monkeypatch.setattr(
        bootstrap, "_active_installation", lambda _: (installation, None)
    )
    observed = Mock(
        return_value=SimpleNamespace(
            outcome=LocalOutcome.COMPLETED if valid else LocalOutcome.UNAVAILABLE,
            reason="invalid fixture history",
        )
    )
    monkeypatch.setattr(hooks, "validate_history", observed)
    raw = f"{REVIEW} {OID} {target} {'0' * 40}\n".encode()
    monkeypatch.setattr(
        hooks, "sys", SimpleNamespace(stdin=SimpleNamespace(buffer=BytesIO(raw)))
    )
    wrapper = Path("/fixture/custom hooks/pre-push")
    runner = Mock()
    runner.run.return_value = 17
    if chained:
        assert (
            hooks._execute("pre-push", wrapper, ["origin", "fixture"], runner=runner)
            == 17
        )
        runner.run.assert_called_once_with(
            hooks._backup(wrapper), ["origin", "fixture"], raw
        )
    else:
        with pytest.raises(ValidationRejected, match="Invalid planning ref update"):
            hooks._execute("pre-push", wrapper, ["origin", "fixture"], runner=runner)
        runner.run.assert_not_called()
    if target == PLAN:
        observed.assert_called_once_with(installation.store, OID, repository=repository)
    else:
        observed.assert_not_called()


def test_hook_initializer_reports_landing_only_until_ignore_is_committed(monkeypatch):
    code = CompletedProcess((), 0, CODE.encode() + b"\n", b"")
    repo = SimpleNamespace(
        root=Path("/fixture/worktree"),
        _run=Mock(return_value=code),
        _git=Mock(return_value=OID.encode() + b"\n"),
        read_tree=lambda _: SimpleNamespace(tree="b" * 40),
        read_blobs=Mock(return_value={".gitignore": b"keep-this\n.aitm/\n"}),
    )
    installation = SimpleNamespace(
        repository=repo, store=SimpleNamespace(code_default_ref=CODE)
    )
    report = hooks.HookReport(Path("/fixture/custom hooks"), hooks.NAMES, ("pre-push",))
    install = Mock(return_value=report)
    prepare = Mock()
    prepared_ignore = b"keep-this\n.aitm/\n/.aitm/\n"
    files = SimpleNamespace(
        snapshot=Mock(return_value=SimpleNamespace(content=prepared_ignore))
    )
    monkeypatch.setattr(hooks, "install_hooks", install)
    monkeypatch.setattr(hooks, "prepare_ignore", prepare)
    original_landing = hooks.ignore_landing_commands
    monkeypatch.setattr(
        hooks,
        "ignore_landing_commands",
        lambda repo: original_landing(repo, files=files),
    )

    pending = hooks.GitHooks().install(installation)
    assert "git add -- .gitignore" in pending
    assert "Chained existing pre-push hook." in pending
    prepare.assert_called_once_with(repo)
    repo.read_blobs.return_value = {".gitignore": prepared_ignore}
    assert "git add -- .gitignore" not in hooks.GitHooks().install(installation)
    repo._run.return_value = CompletedProcess((), 0, REVIEW.encode() + b"\n", b"")
    prepare.reset_mock()
    assert "git add -- .gitignore" not in hooks.GitHooks().install(installation)
    prepare.assert_not_called()


def test_doctor_reports_legacy_ignore_checkout_and_manual_protection(monkeypatch):
    planning_repository = "fixture/records"
    repo = SimpleNamespace(
        root=Path("/fixture/worktree"),
        _run=Mock(return_value=CompletedProcess((), 0, REVIEW.encode() + b"\n", b"")),
        read_blobs=Mock(return_value={".gitignore": b".aitm/\n/.aitm/\n"}),
    )
    installation = SimpleNamespace(
        planning_repository=planning_repository,
        repository=repo,
        store=SimpleNamespace(
            code_default_ref=CODE, planning_ref=PLAN, planning_remote="origin"
        ),
    )
    preflight = SimpleNamespace(
        evidence=(),
        outcome=LocalOutcome.COMPLETED,
        policy=SimpleNamespace(tree="b" * 40),
        views=SimpleNamespace(
            planning=SimpleNamespace(observed_commit=OID),
            shared=SimpleNamespace(fences_shared=False),
        ),
    )
    protection = ProtectResult(
        target=doctor.protection_target(installation),
        rules=doctor.ProtectionRules(),
        status="manual",
        instructions=("Disable force pushes on the planning ref.",),
        settings_url="https://fixture.invalid/settings/branches",
    )
    monkeypatch.setattr(
        doctor, "preflight_policy", lambda context, *, cached: preflight
    )
    monkeypatch.setattr(doctor, "_worktrees", lambda *_: ("/fixture/occupied",))
    monkeypatch.setattr(
        doctor,
        "inspect_hooks",
        lambda _: hooks.HookReport(Path("/fixture/hooks"), hooks.NAMES, ("pre-push",)),
    )
    monkeypatch.setattr(
        doctor,
        "validate_history",
        lambda *_, **__: SimpleNamespace(outcome=LocalOutcome.COMPLETED, reason=None),
    )
    monkeypatch.setattr(
        doctor,
        "_protection_receipt",
        lambda *_: SimpleNamespace(
            read_bytes=lambda: protection.model_dump_json().encode()
        ),
    )
    result = doctor.doctor(installation, ServicePorts(lane_selection=None))
    assert set(result.pending) == {"checkout", "protection", "lane-probe"}
    assert protection.settings_url in result.evidence
    assert "Retained hosted branch protection status is manual." in result.evidence
    assert any("unanchored .aitm/" in line for line in result.evidence)
    assert "Chained existing pre-push hook." in result.evidence

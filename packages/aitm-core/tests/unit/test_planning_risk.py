"""Planning risk belongs to one user, store and provider."""

from types import SimpleNamespace as NS
from unittest.mock import Mock

import pytest

from aitm_core.models.config import EnforcementConfig
from aitm_core.providers.githost import ProtectionRules, ProtectResult, RemoteRef
from aitm_core.services import ServicePorts
from aitm_core.setup import protection as risk
from aitm_core.setup.init import _readiness
from aitm_core.store.refs import RefIdentity

TIP = "a" * 40
TARGET = RemoteRef(
    repository="owner/project", ref=RefIdentity("refs/heads/planning"), remote="origin"
)
GAP = dict(
    provider="other",
    host="git.example",
    actor="7",
    repository_id="1",
    visibility="private",
    missing=("deletion", "non_fast_forward", "required_linear_history"),
    reason="plan",
    tip=TIP,
    authorized=True,
    remaining_verified=True,
)


def observed(**changes):
    return ProtectResult(
        target=TARGET,
        rules=ProtectionRules(),
        status="unsupported",
        limitation=GAP | changes,
        instructions=("Provider guidance",),
    )


def test_required_by_default():
    assert EnforcementConfig(mode="enforce").planning_protection == "required"
    with pytest.raises(ValueError):
        EnforcementConfig(mode="enforce", planning_protection="ignore")
    assert EnforcementConfig(
        mode="enforce", planning_protection="allow_acknowledgement"
    )


def test_only_positive_evidence_is_eligible():
    assert observed().limitation.actor == "7"
    for change in [
        dict(authorized=False),
        dict(authorized=1),
        dict(remaining_verified=1),
        dict(remaining_verified=False),
        dict(missing=()),
        dict(missing=("deletion", "deletion")),
        dict(missing=("unknown",)),
        dict(actor=""),
    ]:
        with pytest.raises(ValueError):
            observed(**change)
    for status in ["manual", "pending", "already-protected"]:
        with pytest.raises(ValueError):
            ProtectResult(
                target=TARGET,
                rules=ProtectionRules(),
                status=status,
                limitation=GAP,
                evidence=("proof",),
                instructions=("verify",),
            )


@pytest.fixture
def ctx(tmp_path):
    return NS(
        repository=NS(common_directory=lambda: tmp_path, tip=lambda: NS(revision=TIP)),
        planning_repository=TARGET.repository,
        store=NS(
            store_uuid="store", planning_remote="origin", planning_ref=TARGET.ref.name
        ),
    )


@pytest.fixture
def host():
    return NS(
        inspect_protection=Mock(return_value=observed()),
        protect_branch=Mock(side_effect=AssertionError("write")),
    )


def check(ctx, host, confirm=None, **options):
    return risk.assess(ctx, host, provider="other", confirm=confirm, **options)


def yes(*_):
    return True


def test_accept_persist_and_revoke(ctx, host):
    messages, pending = check(ctx, host)
    assert pending and "force push" in str(messages) and "delete" in str(messages)
    assert check(ctx, host, lambda *_: False)[1]
    assert not risk.path(ctx).exists()
    assert not check(ctx, host, yes)[1]
    raw = risk.path(ctx).read_bytes()
    assert b'"accepted"' in raw and b'"other"' in raw and TIP.encode() not in raw
    assert "risk accepted" in str(check(ctx, host)[0])
    assert host.inspect_protection.call_count == 5
    assert risk.path(ctx).read_bytes() == raw
    risk.revoke(ctx)
    assert check(ctx, host)[1]
    host.protect_branch.assert_not_called()


@pytest.mark.parametrize(
    "change",
    [
        dict(actor="8"),
        dict(host="git.new"),
        dict(repository_id="99"),
        dict(missing=("deletion",)),
        dict(visibility="public"),
        dict(reason="tier"),
        dict(provider="alien"),
    ],
)
def test_changed_scope_invalidates(ctx, host, change):
    assert not check(ctx, host, yes)[1]
    host.inspect_protection.return_value = observed(**change)
    assert check(ctx, host)[1]
    host.inspect_protection.return_value = observed()
    assert check(ctx, host)[1]


def test_unknown_and_recovered(ctx, host):
    assert not check(ctx, host, yes)[1]
    host.inspect_protection.side_effect = TimeoutError("secret")
    messages, held = check(ctx, host)
    assert held and "secret" not in str(messages)
    host.inspect_protection.side_effect = None
    assert not check(ctx, host)[1]
    host.inspect_protection.return_value = ProtectResult(
        target=TARGET,
        rules=ProtectionRules(),
        status="pending",
        invalidate_acceptance=True,
    )
    assert check(ctx, host)[1]
    assert not risk.path(ctx).exists()


def test_no_mutating_fallback_and_protection_restored(ctx, host):
    assert check(ctx, NS(protect_branch=host.protect_branch), yes)[1]
    assert not check(ctx, host, yes)[1]
    host.inspect_protection.return_value = ProtectResult(
        target=TARGET,
        rules=ProtectionRules(),
        status="already-protected",
        evidence=("verified",),
    )
    assert not check(ctx, host)[1]
    assert not risk.path(ctx).exists()
    host.inspect_protection.return_value = ProtectResult(
        target=TARGET,
        rules=ProtectionRules(),
        status="applied",
        evidence=("untrusted",),
    )
    assert check(ctx, host, yes)[1]
    host.protect_branch.assert_not_called()


def test_recheck_and_tip(ctx, host):
    host.inspect_protection.side_effect = [observed(), observed(actor="8")]
    assert check(ctx, host, yes)[1]
    assert not risk.path(ctx).exists()
    host.inspect_protection.side_effect = None
    host.inspect_protection.return_value = observed(tip="c" * 40)
    assert check(ctx, host, yes)[1]


def test_record_and_policy(ctx, host):
    assert not check(ctx, host, yes)[1]
    risk.path(ctx).write_bytes(b"{}")
    assert check(ctx, host)[1]
    risk.revoke(ctx)
    assert not check(ctx, host, yes)[1]
    ctx.store.store_uuid = "different"
    assert check(ctx, host)[1]


def test_init_port(ctx, host):
    config = NS(
        providers=NS(githost="other"),
        enforcement=EnforcementConfig(
            mode="enforce", planning_protection="allow_acknowledgement"
        ),
    )
    ports = ServicePorts(init_git_host=host, confirm_planning_risk=yes)
    messages, pending = _readiness(ctx, ports, config)
    assert set(pending) == {"init_hooks", "init_doctor", "init_provider"}
    assert "risk accepted" in str(messages)
    host.protect_branch.assert_not_called()
    assert host.inspect_protection.call_count == 2
    config.enforcement = EnforcementConfig(mode="enforce")
    assert "init_git_host" in _readiness(ctx, ports, config)[1]
    assert not risk.path(ctx).exists()
    host.protect_branch.assert_not_called()


def test_doctor_must_reobserve_without_prompt(ctx, host):
    from aitm_core.setup.doctor import _planning_status

    config = NS(
        providers=NS(githost="other"),
        enforcement=EnforcementConfig(
            mode="enforce", planning_protection="allow_acknowledgement"
        ),
    )
    policy = NS(config=config)
    ports = ServicePorts(init_git_host=host, confirm_planning_risk=yes)
    assert _planning_status(ctx, policy, ports)[1]
    assert not risk.path(ctx).exists()
    assert not check(ctx, host, yes)[1]
    assert not _planning_status(ctx, policy, ports)[1]
    host.inspect_protection.return_value = observed(actor="8")
    assert _planning_status(ctx, policy, ports)[1]
    assert not risk.path(ctx).exists()
    host.protect_branch.assert_not_called()


def test_interactive_choice_only(monkeypatch):
    from io import StringIO

    from aitm_core.cli import setup

    text = StringIO()
    monkeypatch.setattr(setup, "stderr", text)
    for line in ["", "yes", "wrong", "owner/repo refs/heads/planning"]:
        stream = StringIO(line)
        stream.isatty = lambda: True
        monkeypatch.setattr(setup, "stdin", stream)
        assert setup._confirm(
            "owner/repo refs/heads/planning", ("Loss warning",)
        ) == line.startswith("owner/")
    assert "Loss warning" in text.getvalue()
    for args, output in [
        (("--accept-planning-risk",), True),
        (("--accept-planning-risk", "--local"), False),
        (("--revoke-planning-risk", "--accept-planning-risk"), False),
    ]:
        result = setup.handle(("init",), args, json_output=output)
        assert result.exit_code != 0


def test_no_reuse_after_confirmed_change(ctx, host):
    assert not check(ctx, host, yes)[1]
    host.inspect_protection.return_value = observed(tip="d" * 40)
    ctx.repository.tip = lambda: NS(revision="d" * 40)
    assert not check(ctx, host)[1]
    ctx.planning_repository = "another/project"
    assert check(ctx, host)[1]
    assert not risk.path(ctx).exists()


def test_doctor_registered_host_and_missing_session(ctx, host):
    from aitm_core.ext.api import Extension
    from aitm_core.setup.doctor import _planning_status

    config = NS(
        providers=NS(githost="other"),
        extensions=NS(enabled=("other",)),
        enforcement=EnforcementConfig(
            mode="enforce", planning_protection="allow_acknowledgement"
        ),
    )
    policy = NS(config=config, writes_fenced=False)

    def factory():
        if not available:
            raise RuntimeError("secret")
        return host

    manifest = Extension(
        name="other",
        namespace="other",
        version="0.1",
        requires_core=">=0.1,<0.2",
        githost_factory=factory,
    )
    ports = ServicePorts(extension_declarations=(manifest,))
    assert not check(ctx, host, yes)[1]
    available = True
    assert not _planning_status(ctx, policy, ports)[1]
    available = False
    messages, pending = _planning_status(ctx, policy, ports)
    assert pending and "secret" not in str(messages)
    assert risk.path(ctx).exists()
    config.enforcement = EnforcementConfig(mode="enforce")
    assert _planning_status(ctx, policy, ports)[1]
    assert not risk.path(ctx).exists()


def test_offline_revocation_and_no_bootstrap_consent(ctx, host, monkeypatch):
    from aitm_core.cli import setup

    assert not check(ctx, host, yes)[1]
    monkeypatch.setattr(setup, "Repository", lambda *_: ctx.repository)
    assert setup.handle(("init",), ("--revoke-planning-risk",)).exit_code == 0
    assert not risk.path(ctx).exists()
    monkeypatch.setattr(setup, "stdin", NS(isatty=lambda: False))
    assert not setup._confirm("name", ())
    monkeypatch.setattr(setup, "stdin", NS(isatty=lambda: True))
    assert "before accepting" in str(
        setup.handle(("init",), ("--accept-planning-risk",)).evidence
    )


def test_unavailable_in_setup_keeps_all_pending(ctx, host):
    config = NS(
        providers=NS(githost="other"),
        enforcement=EnforcementConfig(
            mode="enforce", planning_protection="allow_acknowledgement"
        ),
    )
    messages, pending = _readiness(ctx, ServicePorts(init_git_host=host), config)
    assert "init_git_host" in pending and "force push" in str(messages)
    config.enforcement = EnforcementConfig(mode="enforce")
    legacy = NS(protect_branch=lambda *_: observed())
    messages, pending = _readiness(ctx, ServicePorts(init_git_host=legacy), config)
    assert "init_git_host" in pending and "allow_acknowledgement" in str(messages)


def test_embedded_doctor_does_not_repeat_or_override_init(ctx, host, monkeypatch):
    from aitm_core.models.common import LocalOutcome
    from aitm_core.setup import doctor

    config = NS(
        providers=NS(githost="other"),
        enforcement=EnforcementConfig(
            mode="enforce", planning_protection="allow_acknowledgement"
        ),
        test=NS(assurance="captured-export"),
    )
    policy = NS(config=config, tree="tree")
    preflight = NS(
        outcome=LocalOutcome.COMPLETED,
        policy=policy,
        views=NS(planning=NS(observed_commit=None), shared=None),
        evidence=(),
    )
    monkeypatch.setattr(doctor, "preflight_policy", lambda *_a, **_k: preflight)
    monkeypatch.setattr(doctor, "_worktrees", lambda *_: ())
    monkeypatch.setattr(
        doctor,
        "inspect_hooks",
        lambda _: NS(installed=doctor.NAMES, chained=(), path="hooks"),
    )
    ctx.repository.root = ctx.repository.common_directory()
    ctx.repository._run = lambda *_: NS(stdout=b"refs/heads/trunk")
    ctx.repository.read_blobs = lambda *_: {".gitignore": b"/.aitm/\n"}
    ctx.store.code_default_ref = "refs/heads/trunk"
    host.inspect_protection.side_effect = [observed(), observed(), observed(actor="22")]
    ports = ServicePorts(
        init_git_host=host,
        init_doctor=doctor.InstallationDoctor(),
        confirm_planning_risk=yes,
    )
    messages, pending = _readiness(ctx, ports, config)
    assert "init_git_host" not in pending and "risk accepted" in str(messages)
    assert "cannot be used" not in str(messages)
    assert host.inspect_protection.call_count == 2
    assert "protection" in doctor.doctor(ctx, ports).pending
    assert not risk.path(ctx).exists()


@pytest.mark.parametrize("failure", ["read", "remove", "local"])
def test_consent_io_failure_holds_setup_and_doctor(ctx, host, monkeypatch, failure):
    from aitm_core.setup.doctor import _planning_status

    assert not check(ctx, host, yes)[1]
    config = NS(
        providers=NS(githost="other"),
        enforcement=EnforcementConfig(
            mode="enforce",
            planning_protection="required"
            if failure == "remove"
            else "allow_acknowledgement",
        ),
    )
    if failure == "local":
        ctx.store.planning_remote = None
    ports = ServicePorts(init_git_host=host)

    def fail(*args, **kwargs):
        raise PermissionError("private path")

    monkeypatch.setattr(
        type(risk.STATE_FILESYSTEM), "read" if failure == "read" else "remove", fail
    )
    messages, pending = _readiness(ctx, ports, config)
    assert "init_git_host" in pending
    assert {"init_hooks", "init_doctor", "init_provider"} <= set(pending)
    detail, held = _planning_status(ctx, NS(config=config), ports)
    assert held
    for lines in (messages, detail):
        assert "repair" in str(lines) and "private path" not in str(lines)

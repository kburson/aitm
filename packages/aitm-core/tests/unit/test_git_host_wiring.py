"""Verify Git host selection and workflow dispatch with inert provider ports."""

import sys
from json import dumps
from types import SimpleNamespace

import pytest

from aitm_core.ext.api import Extension
from aitm_core.ext.registry import RegistryStatus, load_extensions
from aitm_core.models.config import ExtensionConfig, ProviderConfig
from aitm_core.providers.githost import ProtectionRules, ProtectResult, RemoteRef
from aitm_core.providers.managed import ManagedProviderRegistration, resolve_managed
from aitm_core.services import ServicePorts
from aitm_core.setup import doctor
from aitm_core.setup.init import _init_provider_ports, _readiness
from aitm_core.store.gate import RefIdentity
from tests.unit.test_c80 import qualification, request


@pytest.fixture(autouse=True)
def no_host_transport():
    active = True

    def audit(event, _arguments):
        if active and event in {
            "socket.connect",
            "socket.getaddrinfo",
            "socket.gethostbyname",
            "socket.gethostbyname_ex",
            "socket.gethostbyaddr",
            "socket.sendto",
            "urllib.Request",
            "subprocess.Popen",
            "os.exec",
            "os.fork",
            "os.posix_spawn",
            "os.system",
        }:
            pytest.fail(f"Fake-backed provider workflow used transport: {event}")

    sys.addaudithook(audit)
    try:
        yield
    finally:
        active = False


def configured(*, enabled=("fixture",), selected="fixture", **providers):
    policy = SimpleNamespace(
        config=SimpleNamespace(
            extensions=ExtensionConfig(enabled=enabled),
            providers=ProviderConfig(
                backlog="local",
                backlog_repository="issues",
                numbering_namespace="fixture",
                githost=selected,
            ),
        ),
        routing=SimpleNamespace(code_repository="org/project"),
        writes_fenced=False,
    )
    manifest = Extension(
        name="fixture",
        namespace="fixture",
        version="0.1",
        requires_core=">=0.1,<0.2",
        **providers,
    )
    return policy, load_extensions(policy, (manifest,))


def test_host_factory_is_lazy_and_workflow_uses_typed_branch_protection(monkeypatch):
    calls = []
    target = RemoteRef(
        repository="org/records",
        ref=RefIdentity("refs/heads/planning"),
        remote="planning",
    )
    installation = SimpleNamespace(
        planning_repository=target.repository,
        store=SimpleNamespace(
            planning_ref=target.ref.name, planning_remote=target.remote
        ),
    )
    result = ProtectResult(
        target=target,
        rules=ProtectionRules(),
        status="applied",
        evidence=("provider receipt",),
    )

    class ProtectionOnly:
        def protect_branch(self, branch, rules):
            calls.append((branch, rules))
            return result

    def build():
        calls.append("construct")
        return ProtectionOnly()

    policy, registry = configured(githost_factory=build)
    selected = registry.git_host_factory("fixture")
    assert selected.status is RegistryStatus.ENABLED and selected.registration is build
    assert not calls

    ports, missing = _init_provider_ports(
        ServicePorts(), policy.config.providers, registry
    )
    assert not missing and calls == ["construct"]
    monkeypatch.setattr(
        doctor,
        "retain_protection",
        lambda actual, receipt: calls.append((actual, receipt)),
    )

    evidence, pending = _readiness(installation, ports)
    assert "provider receipt" in evidence
    assert "init_git_host" not in pending
    assert calls == ["construct", (target, ProtectionRules()), (installation, result)]


def test_manual_branch_protection_stays_pending_and_retains_instructions(monkeypatch):
    installation = SimpleNamespace(
        planning_repository="org/records",
        store=SimpleNamespace(
            planning_ref="refs/heads/planning", planning_remote="planning"
        ),
    )
    target = doctor.protection_target(installation)
    url = "https://fixture.invalid/settings/branches"
    instructions = "Disable force pushes on the planning ref."

    def protect(branch, rules):
        assert branch == target and rules == ProtectionRules()
        return ProtectResult(
            target=branch,
            rules=rules,
            status="manual",
            instructions=(instructions,),
            settings_url=url,
        )

    payload = []
    receipt = SimpleNamespace(read_bytes=lambda: payload[0])
    monkeypatch.setattr(doctor, "_protection_receipt", lambda *_: receipt)
    monkeypatch.setattr(
        doctor,
        "_atomic_write",
        lambda _path, value: payload.append(dumps(value).encode()),
    )
    messages, pending = _readiness(
        installation,
        ServicePorts(init_git_host=SimpleNamespace(protect_branch=protect)),
    )

    assert "init_git_host" in pending
    observed, uncertain = doctor._diagnose_protection(installation)
    assert uncertain
    assert url in messages and url in observed
    assert instructions in observed
    assert any("manual" in line for line in observed)


@pytest.mark.parametrize(
    ("enabled", "selected", "override"),
    [
        ((), "fixture", False),
        (("fixture",), "missing", False),
        (("fixture",), "none", False),
        (("fixture",), "fixture", True),
    ],
)
def test_disabled_unknown_or_overridden_host_stays_inactive(
    enabled, selected, override
):
    def forbidden():
        pytest.fail("unselected host factory ran")

    policy, registry = configured(
        enabled=enabled, selected=selected, githost_factory=forbidden
    )
    explicit = SimpleNamespace(protect_branch=forbidden) if override else None
    ports = ServicePorts(init_git_host=explicit)
    actual, missing = _init_provider_ports(ports, policy.config.providers, registry)
    assert actual is ports
    if override or selected == "none":
        assert missing == {}
    else:
        reason = "disabled" if not enabled else "not installed"
        assert reason in missing["init_git_host"]


def test_ordinary_and_managed_provider_registrations_do_not_substitute_for_each_other():
    def forbidden():
        pytest.fail("unavailable host factory ran")

    intent = request("observe")
    proof = qualification(intent)
    policy, registry = configured(githost_factory=forbidden)
    assert (
        resolve_managed(policy, registry, intent, proof).reason
        == "managed Git host is unsupported"
    )

    managed = ManagedProviderRegistration(
        factory=forbidden, capabilities=((intent.operation, 1),)
    )
    policy, registry = configured(managed_provider=managed)
    selected = registry.git_host_factory("fixture")
    assert (
        selected.registration is None
        and selected.reason == "no registered githost_factory"
    )
    ports, missing = _init_provider_ports(
        ServicePorts(), policy.config.providers, registry
    )
    assert (
        ports.init_git_host is None
        and "no registered githost_factory" in missing["init_git_host"]
    )
    assert resolve_managed(policy, registry, intent, proof).factory is forbidden

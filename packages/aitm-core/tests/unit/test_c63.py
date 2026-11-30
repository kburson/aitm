"""Verify extension discovery and lazy selection at the entry-point boundary."""

from types import SimpleNamespace

import pytest
import typer

from aitm_core.ext import discovery
from aitm_core.ext.registry import RegistrationError, RegistryStatus
from tests.unit.test_c13 import extension, policy, slot


@pytest.fixture
def entries(monkeypatch):
    discovery.installed_declarations.cache_clear()

    def install(*registrations):
        def entry_points(*, group):
            assert group == "aitm.extensions"
            return [
                SimpleNamespace(name=name, load=lambda factory=factory: factory)
                for name, factory in registrations
            ]

        monkeypatch.setattr(discovery, "entry_points", entry_points)

    yield install
    discovery.installed_declarations.cache_clear()


def test_discovery_reports_every_state_without_running_command_factories(entries):
    calls = []

    def command():
        calls.append("command")
        return typer.Typer()

    supported = extension(
        "supported", capabilities=(slot("supported.guard"),), cli_factory=command
    )
    disabled = extension(
        "disabled", cli_factory=lambda: pytest.fail("disabled factory ran")
    )
    incompatible = extension(
        "incompatible",
        requires_core=">=9",
        cli_factory=lambda: pytest.fail("incompatible factory ran"),
    )
    entries(
        *(
            (item.name, lambda item=item: item)
            for item in (supported, disabled, incompatible)
        )
    )

    registry = discovery.discover_installed(
        policy("supported", "incompatible", "missing")
    )
    assert tuple(item.name for item in registry.ordered) == ("supported",)
    assert registry.extension_status("missing").status is RegistryStatus.MISSING
    assert registry.extension_status("disabled").status is RegistryStatus.DISABLED
    assert (
        registry.extension_status("incompatible").status is RegistryStatus.INCOMPATIBLE
    )
    assert (
        registry.resolve("supported.guard", version=2).status
        is RegistryStatus.INCOMPATIBLE
    )
    assert (
        registry.resolve("supported.guard", placement="action").status
        is RegistryStatus.INCOMPATIBLE
    )
    assert calls == []
    assert (
        discovery.mount_extension_command(registry, "disabled").status
        is RegistryStatus.DISABLED
    )
    assert isinstance(
        discovery.mount_extension_command(registry, "supported").registration,
        typer.Typer,
    )
    assert calls == ["command"]


@pytest.mark.parametrize("manifest", [lambda: object(), lambda: extension("other")])
def test_discovery_rejects_untyped_or_mismatched_manifests(entries, manifest):
    entries(("declared", manifest))
    with pytest.raises(RegistrationError, match="declared"):
        discovery.discover_installed(policy("declared"))


def test_extension_command_cannot_claim_a_core_route(entries):
    entries(
        (
            "init",
            lambda: extension(
                "init", cli_factory=lambda: pytest.fail("shadowed factory ran")
            ),
        )
    )
    with pytest.raises(RegistrationError, match="Core CLI.*init"):
        discovery.discover_installed(policy("init"))


def test_disabled_required_provider_cannot_bind_either_init_port(entries):
    from aitm_core.services import ServicePorts
    from aitm_core.setup.init import _init_provider_ports

    def forbidden():
        pytest.fail("disabled provider factory ran")

    entries(
        (
            "fixture",
            lambda: extension(
                "fixture", backlog_factory=forbidden, githost_factory=forbidden
            ),
        )
    )
    registry = discovery.discover_installed(policy())
    original = ServicePorts()
    ports, missing = _init_provider_ports(
        original, SimpleNamespace(backlog="fixture", githost="fixture"), registry
    )

    assert ports is original
    assert set(missing) == {"init_provider", "init_git_host"}
    assert all("disabled" in reason for reason in missing.values())

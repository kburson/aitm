"""Verify extension discovery and lazy selection at the entry-point boundary."""

import json
from collections import defaultdict
from types import SimpleNamespace

import pytest
import typer
from typer.testing import CliRunner

from aitm_core.cli import setup
from aitm_core.cli.app import build_cli
from aitm_core.ext import discovery
from aitm_core.ext.registry import RegistrationError, RegistryStatus
from aitm_core.setup import init as bootstrap
from aitm_core.store import objects
from tests.integration.test_c11 import policy_inputs as policy_inputs
from tests.support.extensions import ExtensionRepository
from tests.support.fixture_extension import manifest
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

        def version(distribution_name):
            assert distribution_name == "aitm-core"
            return "0.1.0"

        source = SimpleNamespace(entry_points=entry_points, version=version)
        monkeypatch.setattr(
            discovery, "PYTHON_ENTRY_POINTS", discovery.PythonEntryPoints(source)
        )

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


def test_discovery_uses_selected_runtime_for_declarations_and_core_version():
    class SelectedRuntime:
        def declarations(self):
            return (
                extension("selected", requires_core=">=9"),
                extension("incompatible", requires_core="<9"),
            )

        def core_version(self):
            return "9.2.0"

    registry = discovery.discover_installed(
        policy("selected", "incompatible"), runtime=SelectedRuntime()
    )
    assert tuple(item.name for item in registry.ordered) == ("selected",)
    assert (
        registry.extension_status("incompatible").status is RegistryStatus.INCOMPATIBLE
    )


def test_committed_extension_policy_controls_command_and_provider_effects(
    tmp_path, policy_inputs, monkeypatch, entries
):
    effects = defaultdict(list)
    entries(("fixture", lambda: manifest(effects)))

    writer = ExtensionRepository(tmp_path / "repository")
    repository = writer.root
    views = {repository: writer}

    def open_repository(root, ref):
        return views[root.resolve()].at_ref(ref)

    for module in (objects, setup, bootstrap):
        monkeypatch.setattr(module, "Repository", open_repository)

    def command(*args, repo=writer):
        with monkeypatch.context() as patch:
            patch.chdir(repo.root)
            result = CliRunner().invoke(build_cli(), args)
        if result.exception and not isinstance(result.exception, SystemExit):
            raise result.exception
        return result

    def land(repo, subject, *files):
        repo.commit_code(
            {name: (repo.root / name).read_bytes() for name in files}, subject
        )

    init = ("init", "--json", "--local", "--default-branch", "trunk")
    proposed = command(*init, *policy_inputs)
    assert "committed-bootstrap-policy" in json.loads(proposed.stdout)["pending"]
    land(writer, "Land disabled extension policy", ".aitm.toml", "aitm-workflow.toml")
    adopted = command(*init)
    assert adopted.exit_code == 0, adopted.stdout + adopted.stderr
    assert effects[repository] == []

    policy = repository / ".aitm.toml"
    policy.write_text(
        policy.read_text()
        .replace("enabled = []", 'enabled = ["fixture"]')
        .replace('githost = "none"', 'githost = "fixture"')
    )
    disabled = command("--json", "fixture", "probe")
    assert disabled.exit_code != 0
    assert "disabled" in disabled.stdout, disabled.stdout + disabled.stderr
    assert effects[repository] == []

    land(writer, "Enable the installed fixture", ".aitm.toml")
    enabled = command(*init)
    assert enabled.exit_code == 0, enabled.stdout + enabled.stderr
    assert "installed extension initialized" in enabled.stdout
    assert effects[repository] == ["host-factory", "initialize-extension"]

    routed = command("fixture", "probe")
    assert routed.exit_code == 0, routed.stdout + routed.stderr
    assert (
        "installed extension command accepted its owned write and refused the Core path"
        in routed.stdout
    )
    assert effects[repository][-1] == "command"
    planning = "refs/heads/planning"
    path = ".aitm/stories/000/9/fixture/record.json"
    assert (
        writer.read_blobs(writer.tip_at(planning).tree, (path,))[path]
        == b'{"valid":true}'
    )

    worker = writer.clone_local(tmp_path / "fresh", planning)
    clone = worker.root
    views[clone] = worker
    assert worker.state != writer.state and not worker.state.exists()
    assert effects[clone] == []
    clone_policy = clone / ".aitm.toml"
    clone_policy.write_text(
        clone_policy.read_text().replace('backlog = "local"', 'backlog = "fixture"')
    )
    land(worker, "Select installed backlog before adoption", ".aitm.toml")
    selected = command(*init, repo=worker)
    assert selected.exit_code == 0, selected.stdout + selected.stderr
    assert "installed backlog provider initialized" in selected.stdout
    assert "init_provider" not in json.loads(selected.stdout)["pending"]
    assert [effect for effect in effects[clone] if effect.startswith("backlog")] == [
        "backlog-factory",
        "backlog-initialize",
    ]

    effects[repository].clear()
    policy.write_text(
        policy.read_text()
        .replace('enabled = ["fixture"]', 'enabled = ["missing"]')
        .replace('githost = "fixture"', 'githost = "missing"')
    )
    land(writer, "Require an unavailable provider", ".aitm.toml")
    missing = command(*init)
    state = json.loads(missing.stdout)
    assert "init_git_host" in state["pending"]
    assert any(
        "missing" in line and "unavailable" in line for line in state["evidence"]
    )
    assert effects[repository] == []

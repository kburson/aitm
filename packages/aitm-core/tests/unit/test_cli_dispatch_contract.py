"""Qualify lazy route loading and result rendering without installing commands."""

from types import SimpleNamespace

import pytest
from typer.testing import CliRunner

from aitm_core.cli import app
from aitm_core.ext import discovery
from aitm_core.ext.registry import RegistrationError, RegistryStatus
from aitm_core.models.common import CommandResult, LocalOutcome


@pytest.mark.parametrize(
    ("case", "outcome", "message", "exit_code"),
    [
        ("selected handler", LocalOutcome.COMPLETED, "route evidence", 0),
        ("empty evidence", LocalOutcome.COMPLETED, "completed", 0),
        (
            "no default handler",
            LocalOutcome.UNAVAILABLE,
            "Core route is unavailable: review",
            5,
        ),
        ("child dependency missing", None, None, None),
    ],
)
def test_dispatch_uses_only_the_selected_route_and_renders_plain_results(
    case, outcome, message, exit_code, monkeypatch
):
    selected = "fixture.routes.import_review"
    routes = {("review", "import"): selected}
    imports = []

    def lookup(module):
        assert module == selected
        imports.append(module)
        if case == "child dependency missing":
            raise ModuleNotFoundError("missing nested dependency", name="dependency")

        def handle(route, arguments):
            assert route == ("review", "import") and arguments == ("fixture-folder",)
            return CommandResult(
                operation_id="route-result",
                local=outcome,
                evidence=() if case == "empty evidence" else (message,),
            )

        return SimpleNamespace(handle=handle)

    monkeypatch.setattr(app, "import_module", lookup)
    arguments = (
        ["review"]
        if case == "no default handler"
        else ["review", "import", "fixture-folder"]
    )
    result = CliRunner().invoke(app.build_cli(routes), arguments)
    if case == "child dependency missing":
        assert isinstance(result.exception, ModuleNotFoundError)
        assert result.exception.name == "dependency"
    else:
        assert result.exit_code == exit_code
        assert message in result.output
    assert imports == ([] if case == "no default handler" else [selected])


@pytest.mark.parametrize(
    ("condition", "message"),
    [
        ("installation unknown", "No such command"),
        ("policy unqualified", "committed extension policy is unavailable"),
        ("extension absent", "No such command"),
        ("extension registration error", "conflicting extension registrations"),
    ],
)
def test_unknown_command_respects_installation_and_registered_extension_authority(
    condition, message, monkeypatch
):
    from aitm_core import services
    from aitm_core.setup import init
    from aitm_core.store import objects
    from aitm_core.store.fetch import Freshness

    monkeypatch.setattr(objects, "Repository", lambda *_: object())

    def installation(_):
        if condition == "installation unknown":
            raise OSError("installation not available")
        return object(), None

    policy = SimpleNamespace(
        config=SimpleNamespace(extensions=SimpleNamespace(enabled=()))
    )
    basis = SimpleNamespace(
        outcome=LocalOutcome.COMPLETED,
        policy=policy,
        views=SimpleNamespace(code_freshness=Freshness.FRESH),
    )
    if condition == "policy unqualified":
        basis.policy = None

    def discover(loaded):
        assert loaded is policy
        if condition == "extension registration error":
            raise RegistrationError("conflicting extension registrations")
        return SimpleNamespace(
            extension_status=lambda _: SimpleNamespace(status=RegistryStatus.MISSING)
        )

    monkeypatch.setattr(init, "_active_installation", installation)
    monkeypatch.setattr(services, "preflight_policy", lambda _: basis)
    monkeypatch.setattr(discovery, "discover_installed", discover)
    result = CliRunner().invoke(app.build_cli({("route",): "fixture.route"}), ["extra"])
    assert result.exit_code != 0
    assert message in result.output


@pytest.mark.parametrize("status", [None, 7, "nonnumeric exit"])
def test_main_preserves_the_installed_command_exit_contract(status, monkeypatch):
    def CLI():
        if status is not None:
            raise SystemExit(status)

    monkeypatch.setattr(app, "build_cli", lambda: CLI)
    if isinstance(status, str):
        with pytest.raises(SystemExit) as error:
            app.main()
        assert error.value.code == status
    else:
        assert app.main() == (0 if status is None else status)

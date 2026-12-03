"""Check CLI and result contracts without building or installing wheels."""

import json

import pytest
from typer.testing import CliRunner

from aitm_core.cli import app
from aitm_core.models.common import CommandResult, LocalOutcome, PublicationOutcome
from aitm_core.services import ServicePorts, UnavailablePort


def test_core_help_lists_routes_without_importing_handlers(monkeypatch):
    def unexpected_import(module):
        pytest.fail(f"help imported a route handler: {module}")

    monkeypatch.setattr(app, "import_module", unexpected_import)
    result = CliRunner().invoke(app.build_cli(), ["--help"])
    assert result.exit_code == 0
    assert "promote" in result.stdout and "decompose" in result.stdout


def test_result_schema_and_exit_codes():
    results = [
        CommandResult(operation_id="op", local=local, publication=publication)
        for local, publication in (
            ("completed", "not-applicable"),
            ("refused", "not-applicable"),
            ("conflict", "not-applicable"),
            ("integrity-error", "not-applicable"),
            ("completed", "pending"),
        )
    ]
    assert LocalOutcome.REFUSED == "refused"
    assert PublicationOutcome.PENDING == "pending"
    for expected, result in enumerate(results):
        assert CommandResult.model_validate_json(result.model_dump_json()) == result
        assert result.exit_code == expected

    assert json.loads(results[0].model_dump_json()) == {
        "schema": "aitm.command-result/v1",
        "operation_id": "op",
        "local": "completed",
        "publication": "not-applicable",
        "pending": [],
        "evidence": [],
        "recovery": None,
    }
    assert json.loads(results[-1].model_dump_json())["local"] == "completed"
    assert json.loads(results[-1].model_dump_json())["publication"] == "pending"


def test_missing_route_declines_without_loading_a_real_module(monkeypatch):
    def missing_module(name):
        assert name == "fixture.unavailable"
        raise ModuleNotFoundError(name=name)

    monkeypatch.setattr(app, "import_module", missing_module)
    result = CliRunner().invoke(
        app.build_cli({("probe",): "fixture.unavailable"}), ["--json", "probe"]
    )
    assert result.exit_code != 0
    assert json.loads(result.stdout)["local"] == "unavailable"


def test_unconfigured_service_ports_decline_with_the_port_name():
    ports = ServicePorts(aggregate_evidence=None)
    for name in (
        "policy_resolution",
        "policy_refresh",
        "validation_gate",
        "write_authorization",
        "attempt_preflight",
        "init_hooks",
        "action_retry",
        "lane_selection",
        "kind_requirements",
        "aggregate_evidence",
        "story_exit_guards",
    ):
        with pytest.raises(UnavailablePort) as error:
            ports.require(name)
        assert error.value.port == name

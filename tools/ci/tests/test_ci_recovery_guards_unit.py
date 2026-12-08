"""Verify live CI recovery decisions using fake provider and store ports."""

import json
import runpy
import sys
from contextlib import nullcontext
from pathlib import Path
from unittest.mock import Mock

import ci_recovery as recovery
import pytest
from test_ci_incident import decision
from test_ci_recovery import green

TOKEN = "a" * 64


@pytest.fixture
def live_store():
    store = Mock(provenance="live")
    transaction = Mock()
    store.transaction.return_value = nullcontext(transaction)
    return store, transaction


@pytest.mark.parametrize("failure", [None, "evidence", "observation"])
def test_live_reconciliation_binds_reads_to_transaction(
    live_store, monkeypatch, failure
):
    store, transaction = live_store
    observation = decision()
    authenticated = {"pr": 15}
    verify = Mock(
        return_value=authenticated,
        side_effect=ValueError("invalid repair") if failure == "evidence" else None,
    )
    observe = Mock(
        return_value=observation,
        side_effect=OSError("provider unavailable")
        if failure == "observation"
        else None,
    )
    reconcile = Mock(return_value=TOKEN if failure is None else None)
    provider = Mock()
    monkeypatch.setattr(recovery, "EvidenceGitHub", provider)
    monkeypatch.setattr(recovery, "verify_repair", verify)
    monkeypatch.setattr(recovery.intake, "observe_live", observe)
    monkeypatch.setattr(recovery, "_reconcile", reconcile)
    evidence = ("plan-ref", "receipt", "delivery-digest", "review-digest")

    result = recovery.live_reconcile(store, 1, evidence, actor="operator", token=TOKEN)

    assert (
        result
        == {
            None: (TOKEN, None),
            "evidence": (None, "invalid repair"),
            "observation": (None, "provider unavailable"),
        }[failure]
    )
    store.transaction.assert_called_once_with()
    observe.assert_called_once_with()
    verify.assert_called_once_with(provider.return_value, *evidence)
    reconcile.assert_called_once_with(
        store,
        transaction,
        1,
        None if failure == "observation" else observation,
        None if failure == "evidence" else authenticated,
        "operator",
        TOKEN,
        evidence_ok=failure is None,
    )


@pytest.mark.parametrize(
    ("command", "suffix", "token", "status"),
    [
        ("check", [], TOKEN, "ready"),
        ("check", [], None, "held"),
        ("acknowledge", ["operator", TOKEN], TOKEN, "acknowledged"),
    ],
)
def test_cli_routes_recovery_check_and_acknowledgement(
    monkeypatch, capsys, command, suffix, token, status
):
    factory = Mock()
    problem = "provider unavailable" if token is None else None
    reconcile = Mock(return_value=(token, problem))
    monkeypatch.setattr(recovery, "Store", factory)
    monkeypatch.setattr(recovery, "live_reconcile", reconcile)
    evidence = ["plan-ref", "receipt", "delivery-digest", "review-digest"]

    assert recovery.main(
        [
            "--database",
            "incident.db",
            command,
            "3",
            *suffix,
            "--repair-evidence",
            *evidence,
        ]
    ) == (2 if token is None else 0)

    factory.assert_called_once_with("incident.db", "live")
    actor, supplied = tuple(suffix) if suffix else (None, None)
    reconcile.assert_called_once_with(
        factory.return_value, 3, evidence, actor=actor, token=supplied
    )
    assert json.loads(capsys.readouterr().out) == {
        "status": status,
        "token": token,
        "problem": problem,
    }


def test_cli_relays_only_explicit_live_infrastructure_confirmation(monkeypatch, capsys):
    factory, confirm = Mock(), Mock()
    monkeypatch.setattr(recovery, "Store", factory)
    monkeypatch.setattr(recovery, "confirm_infrastructure", confirm)

    assert (
        recovery.main(
            [
                "--database",
                "incident.db",
                "confirm-infrastructure",
                "3",
                "operator",
                "runner outage",
            ]
        )
        == 0
    )

    confirm.assert_called_once_with(
        factory.return_value, 3, "operator", "runner outage", live=True
    )
    assert json.loads(capsys.readouterr().out) == {"status": "confirmed"}


def test_cli_rejects_bad_ack_token_before_provider_reads(monkeypatch, capsys):
    factory, reconcile = Mock(), Mock()
    monkeypatch.setattr(recovery, "Store", factory)
    monkeypatch.setattr(recovery, "live_reconcile", reconcile)
    assert (
        recovery.main(
            [
                "--database",
                "incident.db",
                "acknowledge",
                "3",
                "operator",
                "invalid",
            ]
        )
        == 2
    )
    assert "invalid recovery token" in capsys.readouterr().err
    reconcile.assert_not_called()


def test_module_entrypoint_refuses_invalid_version_without_opening_a_store(
    monkeypatch, capsys
):
    monkeypatch.setattr(
        sys, "argv", ["ci_recovery", "--database", "incident.db", "check", "0"]
    )

    with pytest.raises(SystemExit) as result:
        runpy.run_path(str(Path(recovery.__file__)), run_name="__main__")

    assert result.value.code == 2
    assert "invalid incident version" in capsys.readouterr().err


@pytest.mark.parametrize(
    "failure",
    [
        "incident-version",
        "observation",
        "pending-ref",
        "artifact",
        "repair",
        "infrastructure",
    ],
)
def test_proof_refuses_stale_or_incomplete_evidence(failure):
    initial = decision()
    next_green = green()
    incident = {
        "key": recovery.identity(initial, "shadow"),
        "started_at": initial["started_at"],
        "version": 1,
        "active": True,
        "nomination": None,
    }
    state = {
        "incident": incident,
        "latest": {"key": recovery.identity(next_green, "shadow"), "status": "green"},
        "pending_sha": "0" * 40 if failure == "pending-ref" else None,
    }
    version = 2 if failure == "incident-version" else 1
    observation = None if failure == "observation" else next_green
    if failure == "artifact":
        next_green["artifact"]["policy_result"]["passed"] = False
    repair = {"pr": 18} if failure == "repair" else None
    database = Mock()

    assert (
        recovery.proposed_recovery(
            Mock(provenance="shadow"), database, state, version, observation, repair
        )
        is None
    )

    database.execute.assert_not_called()


def test_known_failure_returns_from_in_memory_state_before_database_read():
    database = Mock()
    assert recovery.known_failures(database, {"failures": ["failure"]}) is True
    database.execute.assert_not_called()

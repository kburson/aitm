"""Exercise hosted evidence and incident routing without external providers."""

import json
import runpy
import sys
from contextlib import nullcontext
from datetime import UTC, datetime
from pathlib import Path
from types import SimpleNamespace

import ci_incident as incident
import ci_scheduled_shadow as shadow
import pytest
from verify_pr import Hold


def _profile_receipt(node, children):
    collected = {
        "schema": "aitm.pytest-evidence/v1",
        "exit_code": 0,
        "deselected": [],
        "collected": [node],
        "reports": [],
    }
    return {
        "collection": collected,
        "execution": collected
        | {
            "reports": [
                {"nodeid": node, "when": phase, "outcome": "passed", "wasxfail": False}
                for phase in ("setup", "call", "teardown")
            ],
            "children": children,
        },
    }


@pytest.mark.parametrize("child_exit", [0, 1])
def test_schedule_receipt_requires_exact_green_native_child(child_exit):
    commit = "a" * 40
    product = "packages/aitm-usage/tests/test_product.py::test_expected"
    helper = "tools/ci/tests/test_qualification.py::test_evidence"
    run = {"event": "schedule", "head_sha": commit, "id": 81, "run_attempt": 4}
    receipt = {
        "schema": shadow.SCHEMA,
        "binding": {
            "repository_id": shadow.REPO_ID,
            "event": "schedule",
            "sha": commit,
            "run_id": 81,
            "attempt": 4,
            "ref": "refs/heads/trunk",
        },
        "profiles": {
            "product": _profile_receipt(product, []),
            "helpers": _profile_receipt(
                helper, [{"label": "observer", "returncode": child_exit}]
            ),
        },
    }
    policy = {
        "optional_skips": {},
        "required_tests": [product, helper],
        "required_children": ["observer"],
    }
    if child_exit:
        with pytest.raises(Hold, match="missing or failed scheduled native child"):
            shadow.verify_document(receipt, run, policy)
    else:
        assert shadow.verify_document(receipt, run, policy) == {
            "product": 1,
            "helpers": 1,
        }


@pytest.mark.parametrize(
    ("flags", "event", "expected"),
    [
        ([], "schedule", None),
        (
            ["--dispatch-diagnostic", "--expect", "17", "2"],
            "workflow_dispatch",
            (17, 2),
        ),
    ],
)
def test_scheduled_shadow_cli_reports_exact_requested_observation(
    monkeypatch, capsys, flags, event, expected
):
    provider = object()
    monkeypatch.setattr(shadow, "EvidenceGitHub", lambda repo: provider)

    def inspect(selected, *, event, expected):
        assert selected is provider
        return {"source": event, "expected": expected}

    monkeypatch.setattr(shadow, "inspect", inspect)
    assert shadow.main(flags) == 0
    assert json.loads(capsys.readouterr().out) == {
        "source": event,
        "expected": list(expected) if expected is not None else None,
    }


def _in_memory_incident_store(state, monkeypatch):
    store = incident.Store.__new__(incident.Store)
    monkeypatch.setattr(store, "transaction", lambda: nullcontext(object()))
    monkeypatch.setattr(store, "_load", lambda _: state)
    writes = []
    monkeypatch.setattr(
        store, "_save", lambda _, next_state: writes.append(next_state.copy())
    )
    return store, writes


@pytest.mark.parametrize(
    ("incoming", "state", "verdict"),
    [
        (
            {"status": "unverified", "current_verified": False},
            {"latest": None, "pending_sha": None, "incident": None},
            "unverified",
        ),
        (
            {"status": "pending", "current_verified": True, "sha": "a" * 40},
            {"latest": None, "pending_sha": "a" * 40, "incident": None},
            "duplicate",
        ),
        (
            {"status": "pending", "current_verified": True, "sha": "b" * 40},
            {"latest": None, "pending_sha": None, "incident": None},
            "pending",
        ),
        (
            {"status": "pending", "current_verified": True, "sha": "c" * 40},
            {"latest": None, "pending_sha": None, "incident": {"active": False}},
            "pending",
        ),
    ],
)
def test_unbound_observation_only_records_a_new_verified_pending_target(
    monkeypatch, incoming, state, verdict
):
    store, writes = _in_memory_incident_store(state, monkeypatch)
    assert store._observe_without_run(object(), state, incoming) == verdict
    if verdict == "pending":
        assert state["pending_sha"] == incoming["sha"] and len(writes) == 1
    else:
        assert not writes


def test_identical_repair_nomination_is_an_idempotent_retry(monkeypatch):
    state = {
        "incident": {
            "active": True,
            "version": 4,
            "nomination": {"owner": "operator", "pr": 3},
        },
        "latest": {"status": "red"},
        "pending_sha": None,
    }
    store, writes = _in_memory_incident_store(state, monkeypatch)
    store.nominate(4, "operator", 3)
    assert not writes


def test_warning_delivery_with_no_incident_binds_sink_without_publishing(monkeypatch):
    store, writes = _in_memory_incident_store(
        {"incident": None, "warning_directory": None}, monkeypatch
    )
    monkeypatch.setattr(Path, "resolve", lambda selected: selected)
    sink = SimpleNamespace(
        directory=Path("/fixture/warnings"),
        ensure_private=lambda: None,
        publish=lambda *args: pytest.fail("published without an active incident"),
    )
    selected = "/fixture/warnings"
    assert store.deliver(sink, directory=Path(selected)) == 0
    assert writes[-1]["warning_directory"] == selected


@pytest.mark.parametrize(
    ("args", "expected"),
    [
        (["status"], {"state": "red"}),
        (["nominate", "11", "operator", "--pr", "42"], {"state": "green"}),
        (["deliver", "/controlled"], {"delivered": 2}),
    ],
)
def test_incident_cli_observes_store_command_results(
    monkeypatch, capsys, args, expected
):
    class Store:
        state = "red"

        def status(self):
            return {"state": self.state}

        def nominate(self, version, owner, pr):
            assert (version, owner, pr) == (11, "operator", 42)
            self.state = "green"

        def deliver(self, sink):
            assert sink == Path("/controlled")
            return 2

    monkeypatch.setattr(incident, "Store", lambda path, provenance: Store())
    monkeypatch.setattr(incident, "DirectorySink", lambda path: path)
    assert incident.main(["--database", "/fixture/incident.db", *args]) == 0
    assert json.loads(capsys.readouterr().out) == expected


def test_incident_cli_propagates_argument_refusal_exit(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["ci_incident.py", "status"])
    with pytest.raises(SystemExit) as failure:
        runpy.run_module("ci_incident", run_name="__main__")
    assert failure.value.code == 2
    assert "--database" in capsys.readouterr().err


def test_scheduled_shadow_missed_deadline_is_incomplete(monkeypatch):
    monkeypatch.setattr(shadow, "current_target", lambda provider: ("a" * 40, 12))
    monkeypatch.setattr(shadow, "latest", lambda *args: None)
    result = shadow.inspect(object(), now=datetime(2026, 12, 6, 4, 33, tzinfo=UTC))
    assert result["status"] == "incomplete"
    assert result["gaps"] == ["no run for the current schedule slot"]
    assert "observed_run" not in result


def test_scheduled_shadow_invalidated_readback_cannot_leave_green(monkeypatch):
    commit = "a" * 40
    timestamp = "2026-12-06T03:48:00Z"
    run = {
        "id": 123,
        "run_number": 51,
        "run_attempt": 1,
        "check_suite_id": 22,
        "head_sha": commit,
        "status": "completed",
        "conclusion": "success",
        "run_started_at": timestamp,
        "created_at": timestamp,
    }
    states = iter([(commit, 12), Hold("repository unavailable")])

    def target(provider):
        observation = next(states)
        if isinstance(observation, Hold):
            raise observation
        return observation

    provider = SimpleNamespace(attempt=lambda run_id, attempt: run)
    monkeypatch.setattr(shadow, "current_target", target)
    monkeypatch.setattr(shadow, "latest", lambda *args: run)
    monkeypatch.setattr(shadow, "validate_run", lambda *args: None)
    monkeypatch.setattr(
        shadow,
        "exact_job",
        lambda *args: (
            {"status": "completed", "conclusion": "success"},
            {"status": "completed", "conclusion": "success"},
        ),
    )
    monkeypatch.setattr(shadow, "verify_artifact", lambda *args: {"id": 24})
    result = shadow.inspect(provider, now=datetime.fromisoformat(timestamp))
    assert result["status"] == "incomplete" and result["artifact"] is None
    assert result["gaps"] == ["current scheduled attempt could not be reverified"]
    assert result["current_verified"] is False


def test_scheduled_shadow_cli_exposes_invalid_argument_exit(monkeypatch, capsys):
    monkeypatch.setattr(
        sys, "argv", ["ci_scheduled_shadow.py", "--expect", "invalid", "1"]
    )
    with pytest.raises(SystemExit) as error:
        runpy.run_module("ci_scheduled_shadow", run_name="__main__")
    assert error.value.code == 2
    assert "invalid int value" in capsys.readouterr().err

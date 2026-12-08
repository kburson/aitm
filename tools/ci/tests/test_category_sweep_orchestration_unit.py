"""Verify category sweep policy and command routing using injected collaborators."""

import json
import sys
from contextlib import nullcontext
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from tools.ci import category_sweep as sweep


@pytest.mark.parametrize(
    ("host", "node", "skip"),
    [
        (
            "linux",
            "packages/aitm-core/tests/integration/test_c36.py::test_macos_containment",
            "requires actual macOS sandbox",
        ),
        (
            "darwin",
            "packages/aitm-core/tests/integration/test_c37.py::test_linux_containment",
            "requires actual Linux namespaces",
        ),
        (
            "darwin",
            sweep.PROFILES["product"]
            + "/test_grok_scope_receipts.py::test_linux_scope_staging_and_hook_recheck_external_process_incarnation[provider]",
            "Requires the Linux proc filesystem",
        ),
        (
            "linux",
            sweep.PROFILES["native"] + "/test_darwin_acl.py::test_acl",
            "requires macOS ACLs",
        ),
        (
            "linux",
            sweep.PROFILES["native"] + "/test_darwin_watch.py::test_watch",
            "requires FSEvents",
        ),
        (
            "linux",
            sweep.PROFILES["ci"]
            + "/test_tia_snapshot.py::test_local_git_config_and_path_identity",
            "filesystem has no normalization aliases",
        ),
        (
            "linux",
            sweep.PROFILES["dashboard"]
            + "/test_planning_checkout.py::test_dashboard_make_keeps_fetch_output_and_stops_before_snapshot_on_failure",
            "requires make",
        ),
    ],
)
def test_skips_are_bound_to_an_exact_host_and_test(host, node, skip):
    other = "darwin" if host == "linux" else "linux"
    assert sweep.expected_skip(node, host) == skip
    assert sweep.expected_skip(node, other) is None


def test_an_expected_setup_skip_allows_no_call_phase():
    profile = sweep.PROFILES["native"]
    node = f"{profile}/test_darwin_watch.py::test_watch"
    evidence = {
        "schema": sweep.PYTEST_SCHEMA,
        "exit_code": 0,
        "collected": [node],
        "deselected": [],
        "reports": [
            {
                "nodeid": node,
                "when": "setup",
                "outcome": "skipped",
                "wasxfail": False,
                "skip_reason": "requires FSEvents",
            },
            {
                "nodeid": node,
                "when": "teardown",
                "outcome": "passed",
                "wasxfail": False,
            },
        ],
        "children": [],
    }
    assert sweep.validate(evidence, {node}, "linux") == {}
    evidence["reports"].insert(
        1, {"nodeid": node, "when": "call", "outcome": "passed", "wasxfail": False}
    )
    with pytest.raises(sweep.Refusal, match="incomplete phases"):
        sweep.validate(evidence, {node}, "linux")


def test_worker_cli_dispatches_with_the_plan_and_scoped_output(monkeypatch):
    plan = {"lanes": {"fast-unit": {"ci": ["test_x.py::test_x"]}}}
    reader, worker = Mock(return_value=plan), Mock()
    monkeypatch.setattr(sweep, "read", reader)
    monkeypatch.setattr(sweep, "run_worker", worker)
    monkeypatch.setattr(
        sys,
        "argv",
        ["sweep", "worker", "/repo", "/scratch", "/short", "/output", "fast-unit"],
    )

    assert sweep.main() == 0

    reader.assert_called_once_with(Path("/output/plan.json"))
    worker.assert_called_once_with(
        Path("/repo"),
        Path("/scratch"),
        Path("/short"),
        Path("/output/fast-unit"),
        plan,
        "fast-unit",
    )


@pytest.mark.parametrize("under_checkout", [False, True])
def test_run_cli_writes_success_outside_checkout_and_refuses_inside(
    monkeypatch, capsys, under_checkout
):
    repository = Path("/repo")
    output = repository / "receipts" if under_checkout else Path("/receipts")
    create, write = Mock(), Mock()
    run_sweep = Mock(return_value={"status": "pass", "tested": 42})
    monkeypatch.setattr(Path, "resolve", lambda self: self)
    monkeypatch.setattr(
        sweep, "checkout_git", SimpleNamespace(root=Mock(return_value=repository))
    )
    monkeypatch.setattr(sweep, "scratch_filesystem", SimpleNamespace(create=create))
    monkeypatch.setattr(sweep, "receipt_filesystem", SimpleNamespace(write=write))
    monkeypatch.setattr(sweep, "sweep", run_sweep)
    monkeypatch.setattr(
        sys, "argv", ["sweep", "run", "--output", str(output), "--serial"]
    )

    if under_checkout:
        assert sweep.main() == 1
        assert "output must be outside the source checkout" in capsys.readouterr().err
        create.assert_not_called()
        run_sweep.assert_not_called()
        write.assert_not_called()
    else:
        assert sweep.main() == 0
        create.assert_called_once_with(output)
        run_sweep.assert_called_once_with(repository, output, serial=True)
        assert write.call_args.args[0] == output / "result.json"
        assert json.loads(write.call_args.args[1]) == {"status": "pass", "tested": 42}
        assert "Passed full sweep of 42 tests" in capsys.readouterr().out


def test_serial_sweep_uses_one_unsharded_worker_and_verifies_its_plan(monkeypatch):
    repo, out, scratch, short = map(Path, ("/repo", "/out", "/scratch", "/short"))
    source = {"commit": "commit", "tree": "tree"}
    node = sweep.PROFILES["ci"] + "/test_sample.py::test_example"
    collections = {"ci": [node]}
    verify = Mock(return_value={"status": "pass", "tested": 1})
    write = Mock()
    supervisor = Mock()
    supervisor.run.return_value = []
    supervisor_factory = Mock(return_value=supervisor)
    monkeypatch.setattr(sweep, "identity", Mock(return_value=source))
    monkeypatch.setattr(sweep, "isolated_roots", lambda: nullcontext((scratch, short)))
    monkeypatch.setattr(sweep, "read_catalog", Mock(return_value={node: "fast-unit"}))
    monkeypatch.setattr(sweep, "collect_profiles", Mock(return_value=collections))
    monkeypatch.setattr(sweep, "verify", verify)
    monkeypatch.setattr(sweep, "receipt_filesystem", SimpleNamespace(write=write))
    monkeypatch.setattr(sweep, "NativeWorkerSupervisor", supervisor_factory)
    monkeypatch.setattr(sweep, "environment", Mock(return_value={"PATH": "/test"}))

    assert sweep.sweep(repo, out, serial=True) == {"status": "pass", "tested": 1}

    plan = json.loads(write.call_args.args[1])
    assert write.call_args.args[0] == out / "plan.json"
    assert plan["lanes"] == {"serial": collections}
    assert plan["source"] == source
    verify.assert_called_once_with(plan, out)
    supervisor_factory.assert_called_once_with(sys.executable)
    (worker,) = supervisor.run.call_args.args[0]
    assert worker == sweep.WorkerInvocation(
        out / "serial.log",
        (
            "-m",
            "tools.ci.category_sweep",
            "worker",
            str(repo),
            str(scratch),
            str(short),
            str(out),
            "serial",
        ),
    )
    assert supervisor.run.call_args.kwargs == {
        "cwd": repo,
        "environment": {"PATH": "/test"},
    }


@pytest.mark.parametrize("receipt_valid", [True, False])
def test_collection_binds_all_profiles_to_the_checked_out_source(
    monkeypatch, receipt_valid
):
    repo, scratch, short = map(Path, ("/repo", "/scratch", "/short"))
    source = {"commit": "commit", "tree": "tree"}
    checkout = scratch / "collect" / "checkout"
    fixture_dir = scratch / "collect" / "fixtures"
    env = {"PATH": "/test"}
    collections = {
        profile: [f"{path}/test_sample.py::test_collected"]
        for profile, path in sweep.PROFILES.items()
    }

    def launch(repository, temp, environment, output, profile, path, *, collect):
        assert (repository, temp, environment) == (checkout, fixture_dir, env)
        assert collect and output == scratch / "observations"
        assert path == sweep.PROFILES[profile]
        return {
            "schema": sweep.PYTEST_SCHEMA,
            "exit_code": 0 if receipt_valid else 1,
            "deselected": [],
            "collected": collections[profile],
        }

    collect = Mock(side_effect=launch)
    identity = Mock(return_value=source)
    monkeypatch.setattr(sweep, "workspace", Mock(return_value=(env, fixture_dir)))
    monkeypatch.setattr(sweep, "scratch_filesystem", SimpleNamespace(create=Mock()))
    monkeypatch.setattr(sweep, "pytest_profile", collect)
    monkeypatch.setattr(sweep, "identity", identity)

    if receipt_valid:
        assert sweep.collect_profiles(repo, source, scratch, short) == collections
        identity.assert_called_once_with(checkout)
    else:
        with pytest.raises(sweep.Refusal, match="invalid collection receipt"):
            sweep.collect_profiles(repo, source, scratch, short)
        assert collect.call_count == 1
        identity.assert_not_called()


def test_serial_worker_runs_the_profile_directory_without_a_selection_file(monkeypatch):
    repo, scratch, short, output = map(Path, ("/repo", "/scratch", "/short", "/out"))
    checkout = scratch / "serial" / "checkout"
    env, fixtures = {"PATH": "/test"}, scratch / "serial" / "fixtures"
    source = {"commit": "commit", "tree": "tree"}
    plan = {
        "source": source,
        "lanes": {"serial": {"ci": [sweep.PROFILES["ci"] + "/test_x.py::test_x"]}},
    }
    profile, selection, seal = Mock(), Mock(), Mock()
    monkeypatch.setattr(sweep, "monotonic", Mock(side_effect=[5, 7, 12]))
    monkeypatch.setattr(sweep, "workspace", Mock(return_value=(env, fixtures)))
    monkeypatch.setattr(sweep, "scratch_filesystem", SimpleNamespace(create=Mock()))
    monkeypatch.setattr(
        sweep, "receipt_filesystem", SimpleNamespace(write_selection=selection)
    )
    monkeypatch.setattr(sweep, "identity", Mock(return_value=source))
    monkeypatch.setattr(sweep, "pytest_profile", profile)
    monkeypatch.setattr(sweep, "seal", seal)

    assert sweep.run_worker(repo, scratch, short, output, plan, "serial") == (2, 5)

    assert sweep.workspace.call_args.args == (repo, checkout, source, short / "serial")
    profile.assert_called_once_with(
        checkout, fixtures, env, output, "ci", sweep.PROFILES["ci"]
    )
    seal.assert_called_once_with(plan, "serial", output)
    selection.assert_not_called()

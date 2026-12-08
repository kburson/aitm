"""Exercise Core shard routing with injected checkout and receipt ports."""

import json
import runpy
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

from tools.ci import category_sweep as sweep
from tools.ci import core_shards

_BASE = "1" * 40
_HEAD = "2" * 40
_SOURCE = {"commit": "3" * 40, "tree": "4" * 40, "parents": [_BASE, _HEAD]}
_NODE = "packages/aitm-core/tests/unit/test_example.py::test_isolated"


@pytest.mark.parametrize("drift", [False, True])
def test_core_checkout_identity_binds_both_exact_hosted_merge_parents(
    monkeypatch, capsys, drift
):
    checkout = Path("/fixture/checkout")

    def identity(root):
        assert root == checkout
        return {k: _SOURCE[k] for k in ("commit", "tree")}

    monkeypatch.setattr(sweep, "identity", identity)
    monkeypatch.setattr(
        sweep,
        "checkout_git",
        SimpleNamespace(head_parents=lambda directory: [_BASE, _HEAD]),
    )
    monkeypatch.setattr(
        core_shards,
        "os",
        SimpleNamespace(
            environ={
                "GITHUB_ACTIONS": "true",
                "GITHUB_SHA": _SOURCE["commit"],
                "PR_BASE": _BASE,
                "PR_HEAD": "5" * 40 if drift else _HEAD,
            }
        ),
    )
    if drift:
        with pytest.raises(
            sweep.Refusal, match="differs from exact PR merge candidate"
        ):
            core_shards.source_identity(checkout)
        assert capsys.readouterr().out == ""
    else:
        assert core_shards.source_identity(checkout) == _SOURCE
        log = capsys.readouterr().out
        assert f"Base: {_BASE}" in log and f"Head: {_HEAD}" in log


def _main_source(monkeypatch, args):
    monkeypatch.setattr(sys, "argv", ["core_shards", *args])
    monkeypatch.setattr(Path, "resolve", lambda path: path)
    monkeypatch.setattr(core_shards, "source_identity", lambda root: _SOURCE)


def test_core_plan_writes_the_exact_independent_collection(monkeypatch):
    manifest = Path("/fixture/plan.json")
    _main_source(monkeypatch, ["plan", str(manifest)])
    units = [_NODE + f"[unit{index}]" for index in range(50)]
    boundary_nodes = [
        f"packages/aitm-core/tests/integration/test_group_{index}.py::test_contract"
        for index in range(4)
    ]

    def collect(root, package, profile):
        assert package == "aitm-core" and profile == ["packages/aitm-core/tests"]
        return units + boundary_nodes

    records = {}
    monkeypatch.setattr(core_shards.floor, "collect", collect)
    monkeypatch.setattr(core_shards, "read_durations", lambda path: {})
    monkeypatch.setattr(
        sweep,
        "receipt_filesystem",
        SimpleNamespace(
            write=lambda path, body: records.update({path: json.loads(body)})
        ),
    )
    core_shards.main()
    assert records[manifest] == {
        "schema": sweep.PLAN_SCHEMA,
        "source": _SOURCE,
        "host": sys.platform,
        "lanes": {
            "unit": {"pytest": sorted(units)},
            **{
                f"git-{index + 1}": {"pytest": [node]}
                for index, node in enumerate(boundary_nodes)
            },
        },
    }


def test_core_run_launches_only_selected_lane_and_manifest(monkeypatch):
    _main_source(
        monkeypatch,
        ["run", "/fixture/plan.json", "--lane", "unit", "--output", "/fixture/out"],
    )
    manifest = {"source": _SOURCE}
    selected = []
    monkeypatch.setattr(sweep, "read", lambda path: manifest)
    monkeypatch.setattr(
        core_shards,
        "run_lane",
        lambda root, observed, lane, output, source: selected.append(
            (observed["source"], lane, output, source)
        ),
    )
    core_shards.main()
    assert selected == [(_SOURCE, "unit", Path("/fixture/out"), _SOURCE)]


def test_core_reconcile_reports_the_independent_verdict(monkeypatch, capsys):
    _main_source(
        monkeypatch, ["reconcile", "/fixture/plan.json", "--output", "/fixture/out"]
    )
    monkeypatch.setattr(sweep, "read", lambda path: {"source": _SOURCE})
    monkeypatch.setattr(core_shards.floor, "collect", lambda *args: [_NODE])

    def reconcile(observed, directory, nodes, source):
        assert observed.get("source") == source == _SOURCE
        assert nodes == [_NODE]
        assert directory == Path("/fixture/out")
        return {"status": "pass", "tested": 1}

    monkeypatch.setattr(core_shards, "reconcile", reconcile)
    core_shards.main()
    assert "'tested': 1" in capsys.readouterr().out


@pytest.mark.parametrize("mode", ["run", "reconcile"])
def test_core_shard_cli_fails_before_identity_without_output(monkeypatch, capsys, mode):
    monkeypatch.setattr(sys, "argv", ["core_shards", mode, "/fixture/plan.json"])
    monkeypatch.delitem(sys.modules, "tools.ci.core_shards")
    with pytest.raises(SystemExit) as result:
        runpy.run_module("tools.ci.core_shards", run_name="__main__")
    assert result.value.code == 2
    assert "requires --" in capsys.readouterr().err


def test_core_unit_lane_disables_slow_integration_report_and_seals_receipt(
    monkeypatch,
):
    source = _SOURCE
    manifest = {
        "schema": sweep.PLAN_SCHEMA,
        "source": source,
        "host": sys.platform,
        "lanes": {"unit": {"pytest": [_NODE]}},
    }
    checkout, output = Path("/fixture/checkout"), Path("/fixture/output")
    directory = output / "unit"
    receipt = directory / "pytest.json"
    records = {}
    monkeypatch.setattr(
        sweep,
        "scratch_filesystem",
        SimpleNamespace(create_nested_lane=lambda path: records.update({path: None})),
    )
    monkeypatch.setattr(
        sweep,
        "receipt_filesystem",
        SimpleNamespace(
            write_selection=lambda path, body: records.update({path: body})
        ),
    )
    monkeypatch.setattr(sweep, "read", lambda path: records[path])
    monkeypatch.setattr(
        core_shards,
        "os",
        SimpleNamespace(environ={"AITM_CI_SLOW_INTEGRATION_REPORT": "stale"}),
    )

    class Runtime:
        def __init__(self, root, *, config, cwd, clear_addopts):
            assert root == cwd == checkout
            assert config == checkout / "packages/aitm-core/pyproject.toml"
            assert clear_addopts is True

        def run(self, targets, selected, *, environment, options):
            assert targets == () and selected == receipt
            assert "AITM_CI_SLOW_INTEGRATION_REPORT" not in environment
            assert records[options.selection_file] == _NODE + "\n"
            records[selected] = {
                "schema": sweep.PYTEST_SCHEMA,
                "exit_code": 0,
                "collected": [_NODE],
                "deselected": [],
                "children": [],
                "reports": [
                    {
                        "nodeid": _NODE,
                        "when": when,
                        "outcome": "passed",
                        "wasxfail": False,
                    }
                    for when in ("setup", "call", "teardown")
                ],
            }

    def seal(observed, lane, sealed):
        assert observed is manifest and lane == "unit" and sealed == directory
        assert records[receipt]["collected"] == [_NODE]
        records[sealed / "worker.json"] = "sealed"

    monkeypatch.setattr(core_shards, "PytestRuntime", Runtime)
    monkeypatch.setattr(sweep, "seal", seal)
    core_shards.run_lane(checkout, manifest, "unit", output, source)
    assert records[directory / "worker.json"] == "sealed"

"""Protect the exact hosted Core test assignment and identity checks."""

import json
from pathlib import Path

import pytest
from tools.ci import category_sweep as sweep
from tools.ci import core_shards

ROOT = "packages/aitm-core/tests/"
SOURCE = {"commit": "a" * 40, "tree": "b" * 40, "parents": ["c" * 40, "d" * 40]}


def collection():
    units = [f"{ROOT}unit/test_example.py::test_{index}" for index in range(130)]
    integration = [
        f"{ROOT}integration/test_c{number}.py::test_{index}"
        for number, count in ((32, 2), (38, 1), (95, 1), (595, 1), (30, 1), (29, 2))
        for index in range(count)
    ]
    return units + integration


def test_all_nodes_assigned_once_and_heavy_modules_split():
    nodes = collection()
    lanes = core_shards.assign(nodes)
    assert list(lanes) == ["unit", "git-1", "git-2", "git-3", "git-4", "git-5"]
    assert lanes["unit"] == sorted(nodes[:130])
    assert sorted(node for shard in lanes.values() for node in shard) == sorted(nodes)
    assert all(lanes.values())
    locations = {}
    for shard, selected in lanes.items():
        for node in selected:
            file = node.partition("::")[0]
            assert locations.setdefault(file, shard) == shard
    assert (
        len(
            {
                locations[f"{ROOT}integration/test_c{n}.py"]
                for n in (32, 38, 95, 595, 30)
            }
        )
        == 5
    )
    assert lanes == core_shards.assign(list(reversed(nodes)))


def test_rejects_duplicate_and_exact_eight_percent():
    nodes = collection()
    with pytest.raises(sweep.Refusal, match="duplicate"):
        core_shards.plan(nodes + nodes[:1], SOURCE)
    units = nodes[:92]
    with pytest.raises(sweep.Refusal, match="integration.*below 8%"):
        core_shards.plan(units + nodes[130:], SOURCE)


def write_shards(path: Path, plan):
    for lane, profiles in plan["lanes"].items():
        (path / lane).mkdir()
        nodes = profiles["pytest"]
        evidence = {
            "schema": sweep.PYTEST_SCHEMA,
            "exit_code": 0,
            "collected": nodes,
            "deselected": [],
            "reports": [
                {"nodeid": node, "when": when, "outcome": "passed", "wasxfail": False}
                for node in nodes
                for when in ("setup", "call", "teardown")
            ],
            "children": [],
        }
        (path / lane / "pytest.json").write_bytes(sweep.encoded(evidence))
        sweep.seal(plan, lane, path / lane)


def test_reconcile_rejects_missing_shard_and_wrong_tree(tmp_path):
    nodes = collection()
    plan = core_shards.plan(nodes, SOURCE)
    write_shards(tmp_path, plan)
    assert core_shards.reconcile(plan, tmp_path, nodes, SOURCE)["tested"] == len(nodes)
    with pytest.raises(sweep.Refusal, match="source|plan"):
        core_shards.reconcile(plan, tmp_path, nodes, SOURCE | {"tree": "e" * 40})
    receipt = tmp_path / "git-1" / "worker.json"
    seal = json.loads(receipt.read_bytes())
    seal["source"]["tree"] = "e" * 40
    receipt.write_bytes(sweep.encoded(seal))
    with pytest.raises(sweep.Refusal, match="stale"):
        core_shards.reconcile(plan, tmp_path, nodes, SOURCE)
    receipt.unlink()
    with pytest.raises(sweep.Refusal, match="missing"):
        core_shards.reconcile(plan, tmp_path, nodes, SOURCE)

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


def test_weighted_assignment_keeps_unit_and_integration_separate():
    nodes = collection()
    weights = {node: 20_000 for node in nodes[130:133]}
    weights.update({node: 2_000 for node in nodes[133:]})
    lanes = core_shards.assign(nodes, weights)
    assert list(lanes) == ["unit", "git-1", "git-2", "git-3", "git-4"]
    assert lanes["unit"] == sorted(nodes[:130])
    assert sorted(node for shard in lanes.values() for node in shard) == sorted(nodes)
    assert all(lanes.values())
    assert all(
        "/integration/" in node
        for name, lane in lanes.items()
        if name != "unit"
        for node in lane
    )
    assert nodes[130] in lanes["git-1"] and nodes[131] in lanes["git-2"]
    assert lanes == core_shards.assign(list(reversed(nodes)), weights)


def test_module_fixture_setup_keeps_c01_cases_together():
    nodes = collection()
    shared = [
        f"{ROOT}integration/test_c01.py::test_first",
        f"{ROOT}integration/test_c01.py::test_second",
    ]
    nodes += shared
    weights = {node: 12_000 for node in nodes[130:]}
    lanes = core_shards.assign(nodes, weights)
    assert sum(set(shared).issubset(lane) for lane in lanes.values()) == 1


def duration_document(weights):
    unsigned = {
        "schema": "aitm.core-integration-timings/v1",
        "source": {
            "platform": "linux",
            "runner": "ubuntu-24.04",
            "git": "git version 2.53.0",
            "python": "Python 3.13.9",
            "run_id": 12,
            "run_attempt": 1,
            "commit": "a" * 40,
            "tree": "b" * 40,
        },
        "milliseconds": weights,
    }
    return unsigned | {"sha256": sweep.digest(sweep.encoded(unsigned))}


def test_weights_verify_digest_and_kind_without_contributing_extra_nodes(tmp_path):
    current = collection()
    stale = f"{ROOT}integration/test_removed.py::test_old"
    known = current[130]
    weights = {known: 2_005, stale: 45_000}
    path = tmp_path / "durations.json"
    path.write_bytes(sweep.encoded(duration_document(weights)))
    assert core_shards.read_durations(path) == weights
    lanes = core_shards.assign(current, weights)
    assert stale not in {node for lane in lanes.values() for node in lane}

    path.write_bytes(sweep.encoded(duration_document(weights) | {"sha256": "0" * 64}))
    with pytest.raises(sweep.Refusal, match="digest"):
        core_shards.read_durations(path)

    for invalid in ({current[0]: 2}, {known: -1}, {known: True}):
        path.write_bytes(sweep.encoded(duration_document(invalid)))
        with pytest.raises(sweep.Refusal, match="integration|duration"):
            core_shards.read_durations(path)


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


def test_linux_containment_is_assigned_once_and_requires_its_own_receipt(tmp_path):
    witness = f"{ROOT}integration/test_c37.py::test_linux_containment"
    nodes = collection() + [witness]
    plan = core_shards.plan(nodes, SOURCE)
    assert plan["lanes"]["linux-containment"] == {"pytest": [witness]}
    assert all(
        witness not in profile["pytest"]
        for lane, profile in plan["lanes"].items()
        if lane != "linux-containment"
    )

    write_shards(tmp_path, plan)
    assert core_shards.reconcile(plan, tmp_path, nodes, SOURCE)["tested"] == len(nodes)
    (tmp_path / "linux-containment" / "worker.json").unlink()
    with pytest.raises(sweep.Refusal, match="missing worker seal: linux-containment"):
        core_shards.reconcile(plan, tmp_path, nodes, SOURCE)


def test_containment_lane_launches_only_its_witness_and_seals_after_validation(
    tmp_path, monkeypatch
):
    witness = core_shards.CONTAINMENT_NODE
    lane = core_shards.LINUX_CONTAINMENT
    planned = core_shards.plan(collection() + [witness], SOURCE)
    destination = tmp_path / lane
    launches = []

    class Runtime:
        def __init__(self, root, *, config, cwd, clear_addopts):
            assert root == cwd == tmp_path and clear_addopts is True
            assert config == tmp_path / "packages/aitm-core/pyproject.toml"

        def run(self, targets, receipt, *, environment, options):
            assert targets == () and options.workers == 0
            assert options.selection_file.read_text() == f"{witness}\n"
            assert options.junit == destination / "junit.xml"
            assert environment["AITM_REQUIRE_LINUX_CONTAINMENT"] == "1"
            assert environment["AITM_CI_SLOW_INTEGRATION_REPORT"] == str(
                destination / "slow-integration.json"
            )
            assert not (destination / "worker.json").exists()
            launches.append(receipt)
            receipt.write_bytes(
                sweep.encoded(
                    {
                        "schema": sweep.PYTEST_SCHEMA,
                        "exit_code": 0,
                        "collected": [witness],
                        "deselected": [],
                        "reports": [
                            {
                                "nodeid": witness,
                                "when": phase,
                                "outcome": "passed",
                                "wasxfail": False,
                            }
                            for phase in ("setup", "call", "teardown")
                        ],
                        "children": [],
                    }
                )
            )

    monkeypatch.setenv("AITM_REQUIRE_LINUX_CONTAINMENT", "1")
    monkeypatch.setattr(core_shards, "PytestRuntime", Runtime)
    core_shards.run_lane(tmp_path, planned, lane, tmp_path, SOURCE)
    receipt = destination / "pytest.json"
    assert launches == [receipt]
    assert (destination / "worker.json").is_file()


def test_core_lane_directory_creates_parents_and_preserves_existing_evidence(tmp_path):
    lane = tmp_path / "nested" / "shards" / "unit"
    filesystem = sweep.CategoryScratchFilesystem()

    filesystem.create_nested_lane(lane)
    existing = lane / "worker.json"
    existing.write_bytes(b"existing evidence\n")

    with pytest.raises(FileExistsError):
        filesystem.create_nested_lane(lane)

    assert existing.read_bytes() == b"existing evidence\n"

import json
import os
import subprocess
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from tools.ci.pytest_launcher import PytestOptions, PytestRuntime

CI_ROOT = Path(__file__).resolve().parents[1]


def observe(tmp_path, target, *, collect=False, expression=None, workers=0):
    evidence = tmp_path / ("collection.json" if collect else "evidence.json")
    env = dict(
        os.environ,
        PYTHONPATH=str(CI_ROOT),
        PYTEST_DISABLE_PLUGIN_AUTOLOAD="1",
        PYTEST_ADDOPTS="-k never_selected_by_the_observer_fixture",
    )
    env.pop("AITM_CI_CHILD_EVIDENCE", None)
    runtime = PytestRuntime(
        tmp_path, cwd=tmp_path, observer="pytest_evidence", clear_addopts=True
    )
    launch = runtime.collect if collect else runtime.run
    result = launch(
        (target,),
        evidence,
        environment=env,
        options=PytestOptions(
            workers=workers,
            expression=expression,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            check=False,
            timeout=45,
        ),
    )
    assert evidence.is_file(), result.stdout
    return result, json.loads(evidence.read_bytes())


def test_base_records_actual_phase_outcomes_and_deselection(tmp_path):
    (tmp_path / "test_sample.py").write_text(
        """\
import pytest

@pytest.mark.parametrize("value", [1, 2])
def test_pass(value):
    assert value > 0

def test_fail():
    assert False

@pytest.mark.skip(reason="host capability missing")
def test_skip():
    pass

@pytest.mark.xfail(reason="known failure")
def test_xfail():
    assert False

def test_deselect():
    assert False
""",
        encoding="utf-8",
    )
    result, evidence = observe(tmp_path, "test_sample.py", expression="not deselect")
    selected = [
        "test_sample.py::test_pass[1]",
        "test_sample.py::test_pass[2]",
        "test_sample.py::test_fail",
        "test_sample.py::test_skip",
        "test_sample.py::test_xfail",
    ]
    assert result.returncode == evidence["exit_code"] == 1
    assert evidence["schema"] == "aitm.pytest-evidence/v1"
    assert evidence["collected"] == selected
    assert evidence["deselected"] == ["test_sample.py::test_deselect"]
    assert evidence["children"] == []
    reports = {(item["nodeid"], item["when"]): item for item in evidence["reports"]}
    assert len(reports) == len(evidence["reports"]) == 14
    for nodeid in selected:
        assert reports[nodeid, "teardown"]["outcome"] == "passed"
    assert reports[selected[0], "call"]["outcome"] == "passed"
    assert reports[selected[2], "call"]["outcome"] == "failed"
    assert reports[selected[3], "setup"] == {
        "nodeid": selected[3],
        "when": "setup",
        "outcome": "skipped",
        "wasxfail": False,
        "skip_reason": "host capability missing",
    }
    assert (selected[3], "call") not in reports
    assert reports[selected[4], "call"]["wasxfail"] is True
    assert reports[selected[4], "call"]["outcome"] == "skipped"

    collected, inventory = observe(tmp_path, "test_sample.py", collect=True)
    assert collected.returncode == inventory["exit_code"] == 0
    assert inventory["collected"] == [*selected, "test_sample.py::test_deselect"]
    assert (
        inventory["deselected"] == inventory["reports"] == inventory["children"] == []
    )


def test_observer_retains_duplicate_phase_reports(tmp_path):
    from tools.ci.pytest_evidence import EvidenceObserver

    observer = EvidenceObserver(tmp_path / "unused.json")
    for phase in ("setup", "call", "call", "teardown"):
        observer.pytest_runtest_logreport(
            SimpleNamespace(
                nodeid="test_sample.py::test_pass",
                when=phase,
                outcome="passed",
                skipped=False,
            )
        )
    assert [report["when"] for report in observer.reports] == [
        "setup",
        "call",
        "call",
        "teardown",
    ]


def test_xdist_records_worker_inventory_phases_and_actual_child_exits(tmp_path):
    from tools.ci.pytest_evidence import reconcile_workers

    (tmp_path / "test_workers.py").write_text(
        """import subprocess
import sys

import pytest

from pytest_evidence import record_child

@pytest.mark.parametrize("label", ["child-a", "child-b"])
def test_records_child(pytestconfig, label):
    with subprocess.Popen([sys.executable, "-c", "pass"]) as child:
        record_child(pytestconfig, label, child.pid, child.wait())
""",
        encoding="utf-8",
    )
    result, controller = observe(tmp_path, "test_workers.py", workers=2)
    assert result.returncode == controller["exit_code"] == 0, result.stdout
    assert controller["collected"] == controller["children"] == []
    assert {item.name for item in tmp_path.glob("evidence-gw*.json")} == {
        "evidence-gw0.json",
        "evidence-gw1.json",
    }
    evidence = reconcile_workers(tmp_path / "evidence.json", 2)
    assert evidence["collected"] == [
        f"test_workers.py::test_records_child[{label}]"
        for label in ("child-a", "child-b")
    ]
    assert [
        [report["when"] for report in evidence["reports"] if report["nodeid"] == node]
        for node in evidence["collected"]
    ] == [["setup", "call", "teardown"], ["setup", "call", "teardown"]]
    children = evidence["children"]
    assert {child["label"] for child in children} == {"child-a", "child-b"}
    assert len(children) == len({child["pid"] for child in children}) == 2
    assert all(type(child["pid"]) is int and child["pid"] > 0 for child in children)
    assert all(child["returncode"] == 0 for child in children)


@pytest.mark.parametrize(
    ("fault", "message"),
    [
        ("missing", "worker receipts"),
        ("extra", "worker receipts"),
        ("collection", "worker inventory"),
        ("deselection", "worker inventory"),
        ("failed", "worker inventory"),
        ("phase", "phase reports"),
        ("controller", "controller evidence"),
    ],
)
def test_reconcile_workers_rejects_incomplete_or_inconsistent_evidence(
    tmp_path, fault, message
):
    from pytest_evidence import PytestReceiptFilesystem, reconcile_workers

    node = "test_example.py::test_value"
    report = {"nodeid": node, "when": "call", "outcome": "passed"}
    controller = {
        "schema": "aitm.pytest-evidence/v1",
        "exit_code": 0,
        "collected": [],
        "deselected": [],
        "reports": [report],
        "children": [],
    }
    worker = dict(controller, collected=[node])
    records = {
        "evidence.json": controller,
        "evidence-gw0.json": worker.copy(),
        "evidence-gw1.json": dict(worker, reports=[]),
    }
    if fault == "missing":
        del records["evidence-gw1.json"]
    elif fault == "extra":
        records["evidence-gw2.json"] = worker
    elif fault == "collection":
        records["evidence-gw1.json"]["collected"] = ["test_other.py::test_value"]
    elif fault == "deselection":
        records["evidence-gw1.json"]["deselected"] = [node]
    elif fault == "failed":
        records["evidence-gw1.json"]["exit_code"] = 1
    elif fault == "phase":
        records["evidence-gw1.json"]["reports"] = [report]
    else:
        controller["collected"] = [node]

    class ReceiptFilesystem(PytestReceiptFilesystem):
        def read(self, path):
            assert path.parent == tmp_path
            return json.dumps(records[path.name]).encode("utf-8")

        def worker_paths(self, destination):
            assert destination == tmp_path / "evidence.json"
            return {
                tmp_path / name for name in records if name.startswith("evidence-gw")
            }

    with pytest.raises(ValueError, match=message):
        reconcile_workers(tmp_path / "evidence.json", 2, filesystem=ReceiptFilesystem())


@pytest.mark.parametrize("collect", [True, False], ids=["collection", "execution"])
def test_snapshot_pytest_launch_keeps_exact_command_and_cooperative_receipt(
    monkeypatch, tmp_path, collect
):
    python = tmp_path / "env/bin/python"
    root = tmp_path / "captured source"
    config = root / "project/pyproject.toml"
    receipt = tmp_path / "receipt.json"
    fixtures = tmp_path / "fixtures"
    environment = {
        "PYTHONPATH": "/fixture/observer",
        "PYTEST_DISABLE_PLUGIN_AUTOLOAD": "1",
    }
    if not collect:
        environment["AITM_CI_CHILD_EVIDENCE"] = "1"
    target = "-literal::test_case"
    observed = subprocess.CompletedProcess([], 7, b"stdout", b"stderr")
    process = Mock(return_value=observed)
    monkeypatch.setattr(subprocess, "run", process)
    launcher = PytestRuntime(
        root, observer="pytest_evidence", cwd=root, config=config, executable=python
    )

    assert (
        launcher.run_snapshot(
            (target,),
            receipt,
            fixtures=fixtures,
            collect=collect,
            environment=environment,
        )
        is observed
    )

    process.assert_called_once_with(
        [
            str(python),
            "-P",
            "-m",
            "pytest",
            "-q",
            "-p",
            "pytest_evidence",
            "-p",
            "no:cacheprovider",
            "-c",
            str(config),
            "-o",
            "addopts=",
            "--rootdir",
            str(root),
            "--confcutdir",
            str(root),
            "--basetemp",
            str(fixtures),
            *(("--collect-only",) if collect else ()),
            "--",
            target,
        ],
        cwd=root,
        env=environment | {"AITM_CI_PYTEST_EVIDENCE": str(receipt)},
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=False,
        check=False,
        timeout=None,
    )
    assert "AITM_CI_PYTEST_EVIDENCE" not in environment

import copy
import json
from pathlib import Path
from unittest.mock import Mock

import pytest
import python_gate as gate
from python_gate import check_jobs, evaluate, main


def evidence(*ids):
    return {
        "schema": "aitm.pytest-evidence/v1",
        "exit_code": 0,
        "collected": list(ids),
        "deselected": [],
        "reports": [
            {"nodeid": node, "when": phase, "outcome": "passed", "wasxfail": False}
            for node in ids
            for phase in ("setup", "call", "teardown")
        ],
        "children": [],
    }


def coverage(files, covered=9, total=10):
    return {
        "files": {
            name: {"summary": {"covered_lines": covered, "num_statements": total}}
            for name in files
        }
    }


@pytest.fixture
def inputs():
    identity = {
        "base": "a" * 40,
        "tree": "b" * 40,
        "observer": "c" * 64,
        "policy": "d" * 64,
        "lock": "e" * 64,
        "configuration": "f" * 64,
        "runtime": "3.13.9",
        "image": "ubuntu24:20261118.1",
        "runner": "ubuntu-24.04",
    }
    policy = {
        "schema": "aitm.ci-policy/v1",
        "line_floor": 90,
        "package": "aitm-usage",
        "product_root": "src/aitm_usage",
        "helpers": ["tools/ci/python_gate.py", "tools/ci/pytest_evidence.py"],
        "required_tests": ["tests/test_core.py::test_keeps_state"],
        "optional_skips": {"tests/test_core.py::test_alias": "unavailable alias"},
        "required_children": ["cli-help", "service-one-shot"],
        "pr_jobs": ["python-base", "python", "quality"],
        "push_jobs": ["python", "quality"],
    }
    values = {
        "policy": policy,
        "candidate": evidence(
            "tests/test_core.py::test_keeps_state", "tests/test_core.py::test_alias"
        ),
        "product": coverage(["src/aitm_usage/state.py"]),
        "product_inventory": ["src/aitm_usage/state.py"],
        "helpers": coverage(policy["helpers"]),
        "child": {
            "schema": "aitm.ci-child-evidence/v1",
            "children": [
                {"label": "cli-help", "pid": 10, "returncode": 0, "covered_lines": 1},
                {
                    "label": "service-one-shot",
                    "pid": 11,
                    "returncode": 0,
                    "covered_lines": 10,
                },
            ],
        },
        "capability": {
            "os": "Linux",
            "runtime": "3.13.9",
            "image": identity["image"],
            "runner": identity["runner"],
        },
        "base_runner": {
            "schema": "aitm.path-selection-skip/v1",
            "platform": {key: identity[key] for key in ("runner", "image", "runtime")},
        },
        "base": {
            "identity": identity,
            "evidence": evidence("tests/test_core.py::test_keeps_state"),
        },
        "expected_base": identity.copy(),
        "base_policy": copy.deepcopy(policy),
    }

    values["candidate"]["children"] = [
        {"label": "cli-help", "pid": 10, "returncode": 0},
        {"label": "service-one-shot", "pid": 11, "returncode": 0},
    ]
    return values


def test_exact_floor_accepts_behavior_and_counts(inputs):
    result = evaluate(**inputs)
    assert result["passed"]
    assert result["coverage"] == {
        "product": {"covered_lines": 9, "num_statements": 10},
        "helpers": {"covered_lines": 18, "num_statements": 20},
    }

    for release in ("24", "26"):
        changed = copy.deepcopy(inputs)
        actual = changed["base"]["identity"]
        expected = changed["expected_base"]
        candidate = changed["capability"]
        for lane in (actual, expected, candidate):
            lane["runner"] = f"ubuntu-{release}.04"
        actual["image"] = f"ubuntu{release}:20261116.376.1"
        expected["image"] = candidate["image"] = f"ubuntu{release}:20261116.133.1"
        assert evaluate(**changed)["passed"]

        for field in (
            "runner",
            "image",
            "runtime",
            "base",
            "tree",
            "observer",
            "policy",
            "lock",
            "configuration",
        ):
            incomplete = copy.deepcopy(changed)
            del incomplete["base"]["identity"][field]
            assert not evaluate(**incomplete)["passed"]

        for field, value in (
            ("runner", "ubuntu-22.04"),
            ("image", "ubuntu22:20261116.133.1"),
            ("runtime", "3.13.8"),
        ):
            invalid = copy.deepcopy(changed)
            invalid["base"]["identity"][field] = value
            assert not evaluate(**invalid)["passed"]


@pytest.mark.parametrize(
    ("change", "reason"),
    [
        (lambda x: x.update(policy=None), "policy"),
        (lambda x: x["policy"].update(line_floor=89), "policy"),
        (lambda x: x["policy"].update(package="unknown"), "package"),
        (lambda x: x["policy"].update(helpers=["tools/ci/absent.py"]), "helper"),
        (
            lambda x: x.update(product=coverage(["src/aitm_usage/state.py"], 179, 200)),
            "product",
        ),
        (
            lambda x: x.update(helpers=coverage(x["policy"]["helpers"], 179, 200)),
            "helpers",
        ),
        (lambda x: x.update(product=coverage(["unrelated.py"])), "product"),
        (lambda x: x["candidate"].update(exit_code=1), "pytest"),
        (lambda x: x["candidate"].update(collected=[]), "inventory"),
        (
            lambda x: x["candidate"]["collected"].append(
                x["candidate"]["collected"][0]
            ),
            "inventory",
        ),
        (lambda x: x["candidate"]["reports"][0].update(outcome="failed"), "setup"),
        (lambda x: x["candidate"]["reports"][1].update(outcome="failed"), "call"),
        (lambda x: x["candidate"]["reports"][2].update(outcome="failed"), "teardown"),
        (lambda x: x["candidate"]["reports"][1].update(wasxfail=True), "xfail"),
        (lambda x: x["candidate"]["reports"].pop(1), "call"),
        (
            lambda x: x["candidate"]["reports"].append(
                copy.copy(x["candidate"]["reports"][1])
            ),
            "duplicate",
        ),
        (
            lambda x: x["candidate"]["reports"][1].update(
                outcome="skipped", skip_reason="no"
            ),
            "skip",
        ),
        (lambda x: x["candidate"]["deselected"].append("old-test"), "deselected"),
        (lambda x: x["base"]["evidence"]["collected"].append("removed-test"), "base"),
        (lambda x: x["base"]["identity"].pop("observer"), "base"),
        (lambda x: x["base"]["identity"].update(observer="0" * 64), "base"),
        (lambda x: x["expected_base"].update(tree="0" * 40), "base"),
        (lambda x: x["child"]["children"].pop(), "child"),
        (lambda x: x["child"]["children"][0].update(covered_lines=0), "child"),
        (lambda x: x["child"]["children"][0].update(returncode=-9), "child"),
        (lambda x: x["child"]["children"][0].update(pid=11), "child"),
        (lambda x: x["capability"].update(os="Darwin"), "platform"),
        (lambda x: x["capability"].update(runtime="3.13.8"), "platform"),
        (lambda x: x["capability"].update(image=""), "platform"),
    ],
)
def test_green_unrelated_evidence_cannot_mask_refusal(inputs, change, reason):
    change(inputs)
    result = evaluate(**inputs)
    assert not result["passed"]
    assert any(reason in failure for failure in result["failures"])


def test_only_exact_documented_optional_capability_skip_is_allowed(inputs):
    inputs["candidate"]["reports"][4].update(
        outcome="skipped", skip_reason="unavailable alias"
    )
    assert evaluate(**inputs)["passed"]
    inputs["base"]["evidence"] = evidence(*inputs["candidate"]["collected"])
    assert not evaluate(**inputs)["passed"]


@pytest.mark.parametrize("result", ["failure", "skipped", "cancelled", "neutral", None])
def test_required_jobs_do_not_inherit_a_pass(inputs, result):
    needs = {"python": {"result": "success"}, "quality": {"result": "success"}}
    if result is not None:
        needs["python-base"] = {"result": result}
    assert not check_jobs(inputs["policy"], needs, "pr")["passed"]
    assert check_jobs(inputs["policy"], needs, "push")["passed"]


def test_real_needs_predicate_and_cli_reject_malformed_policy(tmp_path, inputs, capsys):
    policy = tmp_path / "policy.json"
    needs = tmp_path / "needs.json"
    policy.write_text(json.dumps(inputs["policy"]))
    needs.write_text(
        json.dumps(
            {name: {"result": "success"} for name in inputs["policy"]["pr_jobs"]}
        )
    )
    args = ["--policy", str(policy), "--needs", str(needs), "--mode", "pr"]
    assert main(args) == 0
    assert json.loads(capsys.readouterr().out)["passed"]
    policy.write_text("{")
    assert main(args) == 1
    assert "policy" in capsys.readouterr().out


def test_child_shards_use_exact_process_and_product_lines(tmp_path):
    from coverage import CoverageData
    from python_gate import collect_child_coverage

    payload = evidence("test_cli")
    payload["children"] = [
        {"label": "cli-help", "pid": 10, "returncode": 0},
        {"label": "service-one-shot", "pid": 11, "returncode": 0},
    ]
    prefix = tmp_path / ".coverage"
    for pid, files in (
        (10, {"src/aitm_usage/cli.py": [1, 2]}),
        (110, {"src/aitm_usage/service.py": [1, 2, 3]}),
        (11, {"tests/fixture.py": [1, 2, 3]}),
    ):
        data = CoverageData(basename=f"{prefix}.runner.host.pid{pid}.Xsuffix.1")
        data.add_lines(files)
        data.write()
    result = collect_child_coverage(payload, prefix)
    assert [(x["label"], x["covered_lines"]) for x in result["children"]] == [
        ("cli-help", 2),
        ("service-one-shot", 0),
    ]


def test_cli_checks_identity_and_supplies_exit_code(
    tmp_path, inputs, capsys, monkeypatch
):
    names = {
        "policy": "policy",
        "inventory": "candidate",
        "outcomes": "candidate",
        "coverage": "product",
        "product-inventory": "product_inventory",
        "helpers": "helpers",
        "child-evidence": "child",
        "capability": "capability",
        "base-evidence": "base",
        "base-policy": "base_policy",
        "expected-base": "expected_base",
    }
    from hashlib import sha256

    selected = Mock(wraps=gate.PythonGateFilesystem())
    monkeypatch.setattr(gate, "_FILESYSTEM", selected)
    policy_bytes = json.dumps(inputs["base_policy"]).encode()
    policy_digest = sha256(policy_bytes).hexdigest()
    inputs["base"]["identity"]["policy"] = policy_digest
    inputs["expected_base"]["policy"] = policy_digest
    args = ["--mode", "pr"]
    for flag, key in names.items():
        path = tmp_path / flag
        path.write_text(json.dumps(inputs[key]))
        args.extend([f"--{flag}", str(path)])
    assert main(args) == 0
    assert (
        json.loads(capsys.readouterr().out)["coverage"]["product"]["covered_lines"] == 9
    )
    base_policy = tmp_path / "base-policy"
    selected.read_policy_bytes.assert_called_once_with(base_policy)
    assert base_policy in [
        call.args[0] for call in selected.read_input_text.call_args_list
    ]

    base_policy.write_bytes(policy_bytes + b"\n")
    assert json.loads(base_policy.read_text()) == inputs["base_policy"]
    assert main(args) == 1
    assert (
        "base policy digest disagrees with trusted identity" in capsys.readouterr().out
    )
    base_policy.write_bytes(policy_bytes)

    (tmp_path / "inventory").write_text('{"collected":[]}')
    assert main(args) == 1
    assert "disagree" in capsys.readouterr().out

    selected.reset_mock()
    (tmp_path / "policy").write_text('{"same":1,"same":2}')
    assert main(args) == 1
    assert "invalid policy: duplicate JSON object member" in capsys.readouterr().out
    selected.read_input_text.assert_called_once_with(tmp_path / "policy")
    selected.read_policy_bytes.assert_not_called()

    selected.reset_mock()
    with pytest.raises(ValueError, match="required input is absent"):
        gate._read(None)
    selected.read_input_text.assert_not_called()


def test_an_omitted_product_module_cannot_raise_coverage(inputs):
    inputs["product_inventory"].append("src/aitm_usage/unimported.py")
    result = evaluate(**inputs)
    assert not result["passed"]
    assert "inventory" in result["failures"][-1]


def test_baseline_cannot_borrow_candidates_skip_allowance(inputs):
    node = "tests/test_core.py::test_alias"
    base = evidence(*inputs["candidate"]["collected"])
    base["reports"][4].update(outcome="skipped", skip_reason="unavailable alias")
    inputs["base"]["evidence"] = base
    inputs["base_policy"]["optional_skips"].pop(node)
    result = evaluate(**inputs)
    assert not result["passed"]
    assert any(
        "base:" in failure and "skip" in failure for failure in result["failures"]
    )


@pytest.mark.parametrize(
    "mismatch", [None, {"pid": 14}, {"returncode": 1}, {"label": "wrong"}]
)
def test_separate_child_coverage_cannot_replace_observer_receipts(inputs, mismatch):
    if mismatch is None:
        inputs["candidate"]["children"] = []
    else:
        inputs["candidate"]["children"][0].update(mismatch)
    result = evaluate(**inputs)
    assert not result["passed"]
    assert any("observer child" in failure for failure in result["failures"])


def test_needs_cli_refuses_duplicate_job_keys(tmp_path, inputs, capsys):
    policy = tmp_path / "policy.json"
    needs = tmp_path / "needs.json"
    policy.write_text(json.dumps(inputs["policy"]))
    needs.write_text('{"python":{"result":"failure"},"python":{"result":"success"}}')
    assert main(["--policy", str(policy), "--needs", str(needs), "--mode", "push"]) == 1
    assert "duplicate JSON" in capsys.readouterr().out
    assert not check_jobs(inputs["policy"], {}, "unknown")["passed"]


def test_missing_or_malformed_documents_have_blocked_dispositions(inputs):
    inputs.update(
        candidate={}, product={"files": {"src/aitm_usage/state.py": {}}}, child={}
    )
    result = evaluate(**inputs)
    assert not result["passed"]
    assert "invalid pytest evidence" in result["failures"]
    assert "product: malformed line counts" in result["failures"]
    assert "invalid child coverage evidence" in result["failures"]


@pytest.mark.parametrize("mode", ["pr", "push"])
@pytest.mark.parametrize("unavailable", ["missing", "skipped"])
def test_shipped_policy_requires_file_checks_when_other_lanes_pass(mode, unavailable):
    policy_path = Path(__file__).resolve().parents[1] / "policy.json"
    policy = json.loads(policy_path.read_text(encoding="utf-8"))
    lanes = {"python": {"result": "success"}, "quality": {"result": "success"}}
    if mode == "pr":
        lanes["python-base"] = {"result": "success"}
    if unavailable == "skipped":
        lanes["file-checks"] = {"result": "skipped"}

    held = check_jobs(policy, lanes, mode)
    assert held["passed"] is False
    assert held["failures"] == [f"required job file-checks: {unavailable}"]

    lanes["file-checks"] = {"result": "success"}
    assert check_jobs(policy, lanes, mode)["passed"] is True


def _selection(mode, tests):
    return {
        "schema": "aitm.path-selection/v1",
        "mode": mode,
        "tests": tests,
        "key": "full" if mode == "full" else "ab" * 32,
        "source": "base" if mode != "full" else "absent",
        "children": {
            "cli-help": "tools/ci/tests/test_cli_evidence.py",
            "service-one-shot": "packages/aitm-usage/tests/test_service.py",
        },
    }


def _without_children(inputs):
    inputs["candidate"]["children"] = []
    inputs["child"] = {"schema": "aitm.ci-child-evidence/v1", "children": []}


def test_mapped_selection_waives_base_floor_and_unselected_requirements(inputs):
    _without_children(inputs)
    inputs["selection"] = _selection("mapped", ["tests/test_core.py"])
    inputs["product"] = {"files": {}}
    inputs["policy"]["required_tests"].append("tests/test_other.py::test_outside")
    inputs["base"] = None
    result = evaluate(**inputs)
    assert result["passed"] is True
    assert result["baseline_tests"] == 0
    assert result["tests"] == 2
    assert result["coverage"]["product"] == {"covered_lines": 0, "num_statements": 0}

    inputs["candidate"]["reports"][1]["outcome"] = "failed"
    assert evaluate(**inputs)["passed"] is False


def test_checks_selection_accepts_an_empty_product_suite(inputs):
    inputs["selection"] = _selection("checks", [])
    inputs["candidate"] = {
        "schema": "aitm.pytest-evidence/v1",
        "exit_code": 1,
        "collected": [],
        "deselected": ["ignored"],
        "reports": [],
        "children": [],
    }
    inputs["child"] = {"schema": "aitm.ci-child-evidence/v1", "children": []}
    inputs["product"] = {"files": {}}
    inputs["helpers"] = coverage(inputs["policy"]["helpers"], 1, 10)
    result = evaluate(**inputs)
    assert result["passed"] is False
    assert any("helpers" in failure for failure in result["failures"])
    inputs["helpers"] = coverage(inputs["policy"]["helpers"])
    result = evaluate(**inputs)
    assert result["passed"] is True
    assert result["tests"] == 0
    assert result["baseline_tests"] == 0


def test_full_selection_keeps_the_base_and_coverage_floor(inputs):
    inputs["selection"] = _selection("full", [])
    assert evaluate(**inputs)["passed"] is True
    inputs["selection"] = {
        "schema": "aitm.path-selection/v1",
        "mode": "mapped",
        "tests": [],
    }
    assert any("selection" in failure for failure in evaluate(**inputs)["failures"])


def test_mapped_cli_does_not_read_base_evidence(tmp_path, inputs, capsys):
    _without_children(inputs)
    inputs["selection"] = _selection("mapped", ["tests/test_core.py"])
    inputs["product"] = {"files": {}}

    def write(name, value):
        path = tmp_path / name
        path.write_text(json.dumps(value), encoding="utf-8")
        return str(path)

    args = [
        "--policy",
        write("policy", inputs["policy"]),
        "--mode",
        "pr",
        "--inventory",
        write("inventory", inputs["candidate"]),
        "--outcomes",
        write("outcomes", inputs["candidate"]),
        "--coverage",
        write("coverage", inputs["product"]),
        "--product-inventory",
        write("product", inputs["product_inventory"]),
        "--helpers",
        write("helpers", inputs["helpers"]),
        "--child-evidence",
        write("children", inputs["child"]),
        "--capability",
        write("capability", inputs["capability"]),
        "--base-runner",
        write("base-runner", inputs["base_runner"]),
        "--selection",
        write("selection", inputs["selection"]),
    ]
    assert main(args) == 0
    assert json.loads(capsys.readouterr().out)["passed"] is True


def test_mapped_evidence_requires_calls_in_every_selected_module(inputs):
    inputs["policy"]["required_tests"] = ["unrelated.py::test_required"]
    inputs["child"]["children"] = []
    inputs["selection"] = {
        "schema": "aitm.path-selection/v2",
        "mode": "mapped",
        "tests": ["tests/test_alias.py", "tests/test_core.py"],
        "children": {"cli-help": "cli.py", "service-one-shot": "service.py"},
    }
    inputs["candidate"] = evidence("tests/test_core.py::test_run[one]")
    result = evaluate(**inputs)
    assert not result["passed"]
    assert any("tests/test_alias.py" in problem for problem in result["failures"])

    inputs["candidate"] = evidence(
        "tests/test_core.py::test_run[one]", "tests/test_alias.py::test_alias"
    )
    result = evaluate(**inputs)
    assert result["passed"]
    assert result["executed_test_ids"] == [
        "tests/test_alias.py::test_alias",
        "tests/test_core.py::test_run[one]",
    ]

    inputs["candidate"] = evidence(
        "tests/test_core.py::test_run[one]",
        "tests/test_alias.py::test_alias",
        "tests/test_other.py::test_unrelated",
    )
    assert not evaluate(**inputs)["passed"]


def test_v2_checks_mode_requires_a_valid_empty_receipt(inputs):
    inputs["selection"] = {
        "schema": "aitm.path-selection/v2",
        "mode": "checks",
        "tests": [],
        "children": {"cli-help": "cli.py", "service-one-shot": "service.py"},
    }
    inputs["child"]["children"] = []
    inputs["candidate"] = evidence()
    assert evaluate(**inputs)["passed"]
    inputs["candidate"]["exit_code"] = 1
    assert not evaluate(**inputs)["passed"]

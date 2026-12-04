"""Fail closed on incomplete Python validation evidence."""

import argparse
import json
import re
from hashlib import sha256
from pathlib import Path

if __package__:
    from .path_map import SELECTION_SCHEMA
else:
    from path_map import SELECTION_SCHEMA

PHASES = ("setup", "call", "teardown")
IDENTITY_DIGESTS = {
    "base": 40,
    "tree": 40,
    "observer": 64,
    "policy": 64,
    "lock": 64,
    "configuration": 64,
}

RUNNER_RECEIPT_SCHEMA = "aitm.ci-candidate/v3"


class PythonGateFilesystem:
    """Read gate inputs as text and provide exact bytes for policy identity checks."""

    def read_input_text(self, path: Path) -> str:
        return path.read_text()

    def read_policy_bytes(self, path: Path) -> bytes:
        return path.read_bytes()


_FILESYSTEM = PythonGateFilesystem()


def linux_runner_pair(base, candidate):
    runner = base.get("runner")
    if not isinstance(runner, str) or runner != candidate.get("runner"):
        return False
    release = re.fullmatch(r"ubuntu-([1-9][0-9]*)\.[0-9]{2}", runner)
    if release is None:
        return False
    image = rf"ubuntu{release[1]}:[A-Za-z0-9][A-Za-z0-9._-]*"
    return all(
        lane.get("runtime") == "3.13.9"
        and isinstance(lane.get("image"), str)
        and re.fullmatch(image, lane["image"])
        for lane in (base, candidate)
    )


def _unique_names(values):
    return (
        isinstance(values, list)
        and bool(values)
        and all(isinstance(item, str) and item for item in values)
        and len(values) == len(set(values))
    )


def _policy_error(policy):
    if not isinstance(policy, dict) or policy.get("schema") != "aitm.ci-policy/v1":
        return "missing or malformed policy"
    if policy.get("package") != "aitm-usage":
        return "unknown required package"
    if policy.get("line_floor") != 90 or policy.get("product_root") != "src/aitm_usage":
        return "invalid coverage policy"
    for key in (
        "helpers",
        "required_tests",
        "required_children",
        "pr_jobs",
        "push_jobs",
    ):
        if not _unique_names(policy.get(key)):
            return f"invalid policy {key}"
    optional = policy.get("optional_skips")
    if not isinstance(optional, dict) or any(
        not isinstance(reason, str) or not reason or node in policy["required_tests"]
        for node, reason in optional.items()
    ):
        return "invalid policy optional skips"
    return None


def _disposition(failures, **data):
    return {"passed": not failures, "failures": failures, **data}


def check_jobs(policy, needs, mode):
    """The same predicate receives actual workflow dependency results."""
    if problem := _policy_error(policy):
        return _disposition([problem])
    if mode not in {"pr", "push"} or not isinstance(needs, dict):
        return _disposition(["invalid workflow job evidence"])
    results = {}
    for job in policy[f"{mode}_jobs"]:
        entry = needs.get(job)
        results[job] = (
            entry.get("result", "missing") if isinstance(entry, dict) else "missing"
        )
    failures = [
        f"required job {job}: {result}"
        for job, result in results.items()
        if result != "success"
    ]
    return _disposition(failures, jobs=results)


def _outcomes(document, optional_skips):
    if (
        not isinstance(document, dict)
        or document.get("schema") != "aitm.pytest-evidence/v1"
    ):
        return {}, ["invalid pytest evidence"]
    if not _unique_names(document.get("collected")):
        return {}, ["empty, malformed or duplicate test inventory"]
    failures = []
    if type(document.get("exit_code")) is not int or document["exit_code"] != 0:
        failures.append("nonzero or missing pytest exit")
    if document.get("deselected") != []:
        failures.append("unexpected deselected tests")
    reports = document.get("reports")
    if not isinstance(reports, list):
        return {}, [*failures, "missing pytest reports"]
    grouped = {node: {} for node in document["collected"]}
    for report in reports:
        if not isinstance(report, dict):
            failures.append("invalid pytest phase report")
            continue
        node, phase = report.get("nodeid"), report.get("when")
        if not isinstance(node, str) or node not in grouped or phase not in PHASES:
            failures.append("unknown node or phase in pytest reports")
            continue
        if phase in grouped[node]:
            failures.append(f"duplicate {phase} report for {node}")
            continue
        grouped[node][phase] = report

    outcomes = {}
    for node, phases in grouped.items():
        for phase, report in phases.items():
            if report.get("wasxfail") is not False:
                failures.append(f"unexpected xfail at {phase} for {node}")
            if report.get("outcome") not in {"passed", "skipped"}:
                failures.append(f"failed or invalid {phase} for {node}")
        setup = phases.get("setup", {})
        call = phases.get("call", {})
        teardown = phases.get("teardown", {})
        if teardown.get("outcome") != "passed":
            failures.append(f"teardown did not pass for {node}")
        if setup.get("outcome") == "passed" and call.get("outcome") == "passed":
            outcomes[node] = "passed"
        elif (
            (setup.get("outcome") == "skipped" and "call" not in phases)
            or (setup.get("outcome") == "passed" and call.get("outcome") == "skipped")
        ) and node in optional_skips:
            skipped = setup if setup.get("outcome") == "skipped" else call
            if skipped.get("skip_reason") == optional_skips[node]:
                outcomes[node] = "skipped"
            else:
                failures.append(f"unexpected skip reason for {node}")
        else:
            failures.append(f"missing or unexpected setup/call/skip for {node}")
    return outcomes, failures


def _line_totals(document, *, root=None, names):
    files = document.get("files") if isinstance(document, dict) else None
    if not isinstance(files, dict) or not files:
        raise ValueError("missing line coverage")
    if root is not None:
        if (
            not _unique_names(names)
            or any(not name.startswith(root + "/") for name in names)
            or set(files) != set(names)
        ):
            raise ValueError(
                "product coverage does not match the tracked source inventory"
            )
    elif any(name not in files for name in names):
        raise ValueError("missing helper in coverage denominator")

    covered = total = 0
    for name in names:
        try:
            summary = files[name]["summary"]
            file_covered = summary["covered_lines"]
            file_total = summary["num_statements"]
        except (KeyError, TypeError) as exc:
            raise ValueError("malformed line counts") from exc
        if (
            type(file_covered) is not int
            or type(file_total) is not int
            or not 0 <= file_covered <= file_total
        ):
            raise ValueError("invalid raw line counts")
        covered += file_covered
        total += file_total
    if not total:
        raise ValueError("empty line denominator")
    return {"covered_lines": covered, "num_statements": total}


def _trusted_identity(actual, expected, capability):
    if (
        not isinstance(actual, dict)
        or not isinstance(expected, dict)
        or not isinstance(capability, dict)
        or actual.keys() != IDENTITY_DIGESTS.keys() | {"runner", "image", "runtime"}
        or expected.keys() != actual.keys()
        or any(
            expected[key] != capability.get(key)
            for key in ("runner", "image", "runtime")
        )
        or not linux_runner_pair(actual, expected)
    ):
        return False
    for key, length in IDENTITY_DIGESTS.items():
        value = actual.get(key)
        if (
            not isinstance(value, str)
            or expected[key] != value
            or re.fullmatch(f"[0-9a-f]{{{length}}}", value) is None
        ):
            return False
    return True


def _child_errors(document, observed, required):
    if (
        not isinstance(document, dict)
        or document.get("schema") != "aitm.ci-child-evidence/v1"
    ):
        return ["invalid child coverage evidence"]
    children = document.get("children")
    if not isinstance(children, list):
        return ["missing child coverage evidence"]
    labels, pids = set(), set()
    errors = []
    receipts = []
    for row in children:
        if not isinstance(row, dict):
            errors.append("invalid child receipt")
            continue
        label, pid = row.get("label"), row.get("pid")
        count = row.get("covered_lines")
        if (
            label not in required
            or label in labels
            or type(pid) is not int
            or pid <= 0
            or pid in pids
            or type(row.get("returncode")) is not int
            or row["returncode"] != 0
            or type(count) is not int
            or count <= 0
        ):
            errors.append("invalid or duplicate normal child coverage receipt")
            continue
        labels.add(label)
        pids.add(pid)
        receipts.append({"label": label, "pid": pid, "returncode": row["returncode"]})
    if (
        not isinstance(observed, list)
        or len(observed) != len(receipts)
        or any(receipt not in observed for receipt in receipts)
    ):
        errors.append("observer child receipts do not match raw coverage evidence")
    if labels != set(required):
        errors.append("missing required normal child coverage")
    return errors


def collect_child_coverage(evidence, prefix):
    """Read product line receipts from raw coverage.py files before combining."""
    from coverage import CoverageData

    directory = Path(prefix).parent
    name = Path(prefix).name
    result = []
    for child in evidence["children"]:
        executed = {}
        pid = child["pid"]
        for shard in directory.glob(f"{name}.*.pid{pid}.*"):
            data = CoverageData(basename=str(shard))
            data.read()
            for filename in data.measured_files():
                if filename.startswith("src/aitm_usage/"):
                    executed.setdefault(filename, set()).update(
                        data.lines(filename) or ()
                    )
        result.append({**child, "covered_lines": sum(map(len, executed.values()))})
    return {"schema": "aitm.ci-child-evidence/v1", "children": result}


def _narrowed(selection):
    return isinstance(selection, dict) and selection.get("mode") in {"mapped", "checks"}


def _selection_error(selection):
    if selection is None:
        return None
    tests = selection.get("tests") if isinstance(selection, dict) else None
    mode = selection.get("mode") if isinstance(selection, dict) else None
    if (
        not isinstance(selection, dict)
        or selection.get("schema") not in {"aitm.path-selection/v1", SELECTION_SCHEMA}
        or mode not in {"full", "mapped", "checks"}
        or not isinstance(tests, list)
        or any(type(item) is not str or not item for item in tests)
        or (not tests if mode == "mapped" else tests != [])
    ):
        return "invalid path selection"
    if mode == "full":
        return None
    children = selection.get("children")
    if (
        not isinstance(children, dict)
        or not children
        or any(
            type(label) is not str or type(path) is not str or not label or not path
            for label, path in children.items()
        )
    ):
        return "invalid path selection"
    return None


def _node_selected(node, selection):
    if not _narrowed(selection):
        return True
    return any(
        node == path or node.startswith(f"{path}::") for path in selection["tests"]
    )


def selected_execution_errors(selection, passed, skipped, optional_skips):
    """Require current call evidence in each selected module."""
    modules = set(selection["tests"])
    exercised = {node.partition("::")[0] for node in passed}
    problems = [
        f"selected module has no passing call: {path}"
        for path in sorted(modules - exercised)
    ]
    for node in [*passed, *skipped]:
        path, separator, test = node.partition("::")
        if not separator or not test or path not in modules:
            problems.append(f"unexpected selected test ID: {node}")
    if set(skipped) - optional_skips.keys():
        problems.append("unexpected selected test skip")
    return problems


def _required_children(policy, selection):
    required = policy["required_children"]
    if not _narrowed(selection):
        return required
    selected = set(selection["tests"])
    return [label for label in required if selection["children"].get(label) in selected]


def evaluate(
    policy,
    candidate,
    product,
    product_inventory,
    helpers,
    child,
    capability,
    base=None,
    expected_base=None,
    base_policy=None,
    mode="pr",
    selection=None,
    base_runner=None,
):
    if problem := _policy_error(policy):
        return _disposition([problem])
    if mode not in {"pr", "push"}:
        return _disposition(["unknown validation mode"])
    if problem := _selection_error(selection):
        return _disposition([problem])

    failures = []
    narrowed = _narrowed(selection)
    if (
        not isinstance(capability, dict)
        or capability.get("os") != "Linux"
        or not linux_runner_pair(capability, capability)
    ):
        failures.append("required Linux platform evidence is absent")
    elif mode == "pr" and narrowed:
        if (
            not isinstance(base_runner, dict)
            or base_runner.get("schema") != "aitm.path-selection-skip/v1"
            or not isinstance(base_runner.get("platform"), dict)
            or base_runner["platform"].keys() != {"runner", "image", "runtime"}
            or not linux_runner_pair(base_runner["platform"], capability)
        ):
            failures.append("required trusted base runner evidence is absent")
    if narrowed and selection["mode"] == "checks":
        actual = {}
    else:
        actual, errors = _outcomes(candidate, policy["optional_skips"])
        failures.extend(errors)
    selected_execution = {}
    if narrowed and selection.get("schema") == SELECTION_SCHEMA:
        passed = sorted(node for node, status in actual.items() if status == "passed")
        skipped = sorted(set(actual) - set(passed))
        failures.extend(
            selected_execution_errors(
                selection, passed, skipped, policy["optional_skips"]
            )
        )
        selected_execution = {"executed_test_ids": passed, "skipped_test_ids": skipped}
        if selection["mode"] == "checks" and (
            not isinstance(candidate, dict)
            or candidate.get("schema") != "aitm.pytest-evidence/v1"
            or type(candidate.get("exit_code")) is not int
            or candidate["exit_code"] != 0
            or any(
                candidate.get(key) != []
                for key in ("collected", "deselected", "reports")
            )
        ):
            failures.append("unexpected pytest evidence for checks-only mode")
    for node in policy["required_tests"]:
        if not _node_selected(node, selection):
            continue
        if actual.get(node) != "passed":
            failures.append(f"required test did not pass: {node}")

    baseline = {}
    if mode == "pr" and not narrowed:
        if not isinstance(base, dict) or not _trusted_identity(
            base.get("identity"), expected_base, capability
        ):
            failures.append("missing or drifted trusted base identity")
        elif problem := _policy_error(base_policy):
            failures.append(f"base: {problem}")
        else:
            baseline, errors = _outcomes(
                base.get("evidence"), base_policy["optional_skips"]
            )
            failures.extend(f"base: {error}" for error in errors)
            for node in base_policy["required_tests"]:
                if baseline.get(node) != "passed":
                    failures.append(f"required base test did not pass: {node}")
            for node, status in baseline.items():
                if node not in actual or (
                    status == "passed" and actual[node] != "passed"
                ):
                    failures.append(
                        f"required base outcome removed or degraded: {node}"
                    )
    observed_children = (
        candidate.get("children") if isinstance(candidate, dict) else None
    )
    failures.extend(
        _child_errors(child, observed_children, _required_children(policy, selection))
    )

    counts = {}
    for name, document, scope in (
        (
            "product",
            product,
            {"root": policy["product_root"], "names": product_inventory},
        ),
        ("helpers", helpers, {"names": policy["helpers"]}),
    ):
        if narrowed and name == "product":
            try:
                counts[name] = _line_totals(document, **scope)
            except ValueError:
                counts[name] = {"covered_lines": 0, "num_statements": 0}
            continue
        try:
            counts[name] = totals = _line_totals(document, **scope)
        except ValueError as exc:
            failures.append(f"{name}: {exc}")
            continue
        if (
            totals["covered_lines"] * 100
            < policy["line_floor"] * totals["num_statements"]
        ):
            failures.append(f"{name}: raw line coverage below 90%")
    return _disposition(
        failures,
        coverage=counts,
        tests=len(actual),
        baseline_tests=len(baseline),
        **selected_execution,
    )


def _read(path):
    def object_without_duplicates(pairs):
        result = dict(pairs)
        if len(result) != len(pairs):
            raise ValueError("duplicate JSON object member")
        return result

    if path is None:
        raise ValueError("required input is absent")
    return json.loads(
        _FILESYSTEM.read_input_text(Path(path)),
        object_pairs_hook=object_without_duplicates,
    )


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--policy", required=True)
    parser.add_argument("--mode", choices=("pr", "push"), required=True)
    for field in (
        "inventory",
        "outcomes",
        "coverage",
        "product-inventory",
        "helpers",
        "child-evidence",
        "capability",
        "base-evidence",
        "base-policy",
        "base-runner",
        "expected-base",
        "needs",
        "selection",
    ):
        parser.add_argument(f"--{field}")
    args = parser.parse_args(argv)
    try:
        policy = _read(args.policy)
    except (OSError, ValueError) as exc:
        result = _disposition([f"invalid policy: {exc}"])
    else:
        try:
            if args.needs:
                result = check_jobs(policy, _read(args.needs), args.mode)
            else:
                candidate = _read(args.outcomes)
                if _read(args.inventory) != candidate:
                    raise ValueError("inventory and outcome records disagree")
                selection = _read(args.selection) if args.selection else None
                narrowed = _narrowed(selection)
                expected_base = (
                    _read(args.expected_base)
                    if args.mode == "pr" and not narrowed
                    else None
                )
                base_policy = None
                if args.mode == "pr" and not narrowed:
                    base_policy = _read(args.base_policy)
                    if not isinstance(expected_base, dict) or sha256(
                        _FILESYSTEM.read_policy_bytes(Path(args.base_policy))
                    ).hexdigest() != expected_base.get("policy"):
                        raise ValueError(
                            "base policy digest disagrees with trusted identity"
                        )
                result = evaluate(
                    policy,
                    candidate,
                    _read(args.coverage),
                    _read(args.product_inventory),
                    _read(args.helpers),
                    _read(args.child_evidence),
                    _read(args.capability),
                    _read(args.base_evidence)
                    if args.mode == "pr" and not narrowed
                    else None,
                    expected_base,
                    base_policy,
                    args.mode,
                    selection,
                    _read(args.base_runner) if args.mode == "pr" and narrowed else None,
                )
        except (OSError, ValueError) as exc:
            result = _disposition([f"invalid evidence: {exc}"])
    print(json.dumps(result, sort_keys=True))
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())

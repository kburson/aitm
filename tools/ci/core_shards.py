"""Run and reconcile the full hosted Core test collection on an exact PR merge."""

import argparse
import json
import os
import re
import sys
from collections import defaultdict
from pathlib import Path

from tools.ci import category_sweep as sweep
from tools.ci import unit_test_floor as floor
from tools.ci.pytest_launcher import PytestOptions, PytestRuntime

SHARDS = tuple(f"git-{index}" for index in range(1, 5))
LINUX_CONTAINMENT = "linux-containment"
CONTAINMENT_NODE = f"{floor.CORE_TESTS}/integration/test_c37.py::test_linux_containment"
DURATIONS_PATH = Path(__file__).with_name("core_integration_durations.json")
DURATION_SCHEMA = "aitm.core-integration-timings/v1"
UNMEASURED_MS = 4_000
# C01 shares an installed wheel environment. The G03 and G11 pairs share
# their transport fixtures, which are counted once per named witness.
SHARED_SETUP = {
    "packages/aitm-core/tests/integration/test_c01.py",
    "packages/aitm-core/tests/integration/test_git_remote_adapter.py",
}


def unique_fields(pairs):
    fields = dict(pairs)
    sweep.require(len(fields) == len(pairs), "duplicate integration duration field")
    return fields


def read_durations(path):
    document = json.loads(
        sweep.receipt_filesystem.read(path), object_pairs_hook=unique_fields
    )
    sweep.require(
        isinstance(document, dict)
        and set(document) == {"schema", "source", "milliseconds", "sha256"}
        and document["schema"] == DURATION_SCHEMA,
        "unknown integration duration schema",
    )
    signature = document.pop("sha256")
    sweep.require(
        signature == sweep.digest(sweep.encoded(document)),
        "integration duration digest mismatch",
    )
    source = document["source"]
    sweep.require(
        isinstance(source, dict)
        and source.get("platform") == "linux"
        and source.get("runner") == "ubuntu-24.04"
        and all(
            isinstance(source.get(key), str)
            and source[key].startswith(prefix)
            and len(source[key]) > len(prefix)
            for key, prefix in (("git", "git version "), ("python", "Python "))
        )
        and all(
            isinstance(source.get(key), str)
            and re.fullmatch(r"[0-9a-f]{40}", source[key])
            for key in ("commit", "tree")
        )
        and all(
            type(source.get(key)) is int and source[key] > 0
            for key in ("run_id", "run_attempt")
        ),
        "invalid hosted integration duration source",
    )
    weights = document["milliseconds"]
    sweep.require(
        isinstance(weights, dict)
        and weights
        and all(type(value) is int and value > 0 for value in weights.values()),
        "invalid integration duration values",
    )
    sweep.require(
        set(floor.core_categories(list(weights))) == {"local-integration"},
        "duration inventory contains a non-integration node",
    )
    return weights


def assign(nodes, weights, *, shards=SHARDS):
    categories = floor.core_categories(nodes)
    unit = []
    containment = []
    groups = defaultdict(list)
    for node, category in zip(nodes, categories, strict=True):
        if category == "fast-unit":
            unit.append(node)
        elif node == CONTAINMENT_NODE:
            containment.append(node)
        else:
            module = node.partition("::")[0]
            groups[module if module in SHARED_SETUP else node].append(node)

    def weight(group):
        return sum(weights.get(node, UNMEASURED_MS) for node in groups[group])

    loads = dict.fromkeys(shards, 0)
    lanes = {name: [] for name in shards}
    for group in sorted(groups, key=lambda key: (-weight(key), key)):
        lane = min(loads, key=loads.__getitem__)
        lanes[lane].extend(groups[group])
        loads[lane] += weight(group)
    sweep.require(bool(unit) and all(lanes.values()), "empty Core test shard")
    assignment = {
        "unit": sorted(unit),
        **{lane: sorted(nodes) for lane, nodes in lanes.items()},
    }
    if containment:
        assignment[LINUX_CONTAINMENT] = containment
    return assignment


def plan(nodes, source):
    unit, integration = floor.count_categories(floor.core_categories(nodes))
    total = unit + integration
    print(
        f"aitm-core ({sys.platform}) full collection: {unit} unit, "
        f"{integration} integration, {total} total. Unit floor: {floor.FLOOR}%.",
        flush=True,
    )
    sweep.require(floor.meets_floor(unit, integration), "unit-test floor not met")
    sweep.require(
        100 * integration < 8 * total, "integration share must be strictly below 8%"
    )
    return {
        "schema": sweep.PLAN_SCHEMA,
        "source": source,
        "host": sys.platform,
        "lanes": {
            lane: {"pytest": tests}
            for lane, tests in assign(nodes, read_durations(DURATIONS_PATH)).items()
        },
    }


def reconcile(observed, directory, nodes, source):
    sweep.require(
        observed == plan(nodes, source),
        "Core shard plan or source differs from independent collection",
    )
    return sweep.verify(observed, directory, require_children=False)


def source_identity(root):
    source = sweep.identity(root)
    parents = sweep.checkout_git.head_parents(root)
    if os.environ.get("GITHUB_ACTIONS") == "true":
        sweep.require(
            source["commit"] == os.environ["GITHUB_SHA"]
            and parents == [os.environ["PR_BASE"], os.environ["PR_HEAD"]],
            "Core checkout differs from exact PR merge candidate",
        )
    print(
        f"Base: {parents[0]}\nHead: {parents[1]}\nMerge: {source['commit']}\nTree: {source['tree']}"
        if len(parents) == 2
        else source,
        flush=True,
    )
    return {**source, "parents": parents}


def run_lane(root, observed, lane, output, source):
    sweep.require(
        observed["schema"] == sweep.PLAN_SCHEMA
        and observed["source"] == source
        and observed["host"] == sys.platform,
        "Core shard plan targets another checkout or runner",
    )
    nodes = observed["lanes"][lane]["pytest"]
    directory = output / lane
    sweep.scratch_filesystem.create_nested_lane(directory)
    arguments = directory / "nodes.txt"
    sweep.receipt_filesystem.write_selection(
        arguments, "".join(f"{node}\n" for node in nodes)
    )
    receipt = directory / "pytest.json"
    environment = dict(os.environ)
    environment.pop("AITM_CI_SLOW_INTEGRATION_REPORT", None)
    if lane != "unit":
        environment["AITM_CI_SLOW_INTEGRATION_REPORT"] = str(
            directory / "slow-integration.json"
        )
    runtime = PytestRuntime(
        root,
        config=root / "packages/aitm-core/pyproject.toml",
        cwd=root,
        clear_addopts=True,
    )
    runtime.run(
        (),
        receipt,
        environment=environment,
        options=PytestOptions(
            verbose=True,
            durations=0,
            junit=directory / "junit.xml",
            selection_file=arguments,
        ),
    )
    sweep.validate(sweep.read(receipt), set(nodes), sys.platform)
    sweep.seal(observed, lane, directory)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("plan", "run", "reconcile"))
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--lane", choices=("unit", *SHARDS, LINUX_CONTAINMENT))
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.mode == "run" and (args.lane is None or args.output is None):
        parser.error("run requires --lane and --output")
    if args.mode == "reconcile" and args.output is None:
        parser.error("reconcile requires --output")
    root = Path(__file__).resolve().parents[2]
    source = source_identity(root)
    if args.mode == "run":
        run_lane(root, sweep.read(args.manifest), args.lane, args.output, source)
        return
    nodes = floor.collect(root, "aitm-core", [floor.CORE_TESTS])
    if args.mode == "plan":
        sweep.receipt_filesystem.write(
            args.manifest, sweep.encoded(plan(nodes, source))
        )
    else:
        print(
            reconcile(sweep.read(args.manifest), args.output, nodes, source), flush=True
        )


if __name__ == "__main__":
    main()

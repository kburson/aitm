"""Run and reconcile the full hosted Core test collection on an exact PR merge."""

import argparse
import os
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

from tools.ci import category_sweep as sweep
from tools.ci import unit_test_floor as floor

SHARDS = tuple(f"git-{index}" for index in range(1, 6))
# Rounded module costs from a locked macOS run on the EP14 candidate. Use
# hosted timings to rebalance these weights after the first matrix runs.
MODULE_SECONDS = {
    "c09": 81,
    "c10": 18,
    "c11": 34,
    "c16": 20,
    "c17": 56,
    "c18": 11,
    "c19": 129,
    "c20": 113,
    "c21": 118,
    "c22": 126,
    "c25": 27,
    "c26": 79,
    "c28": 39,
    "c29": 42,
}


def assign(nodes):
    categories = floor.core_categories(nodes)
    unit = []
    modules = defaultdict(list)
    for node, category in zip(nodes, categories, strict=True):
        if category == "fast-unit":
            unit.append(node)
        else:
            modules[node.partition("::")[0]].append(node)

    def weight(module):
        return MODULE_SECONDS.get(
            Path(module).stem.removeprefix("test_"), 5 * len(modules[module])
        )

    loads = dict.fromkeys(SHARDS, 0)
    lanes = {name: [] for name in SHARDS}
    for module in sorted(modules, key=lambda path: (-weight(path), path)):
        lane = min(loads, key=loads.__getitem__)
        lanes[lane].extend(modules[module])
        loads[lane] += weight(module)
    sweep.require(bool(unit) and all(lanes.values()), "empty Core test shard")
    return {
        "unit": sorted(unit),
        **{lane: sorted(nodes) for lane, nodes in lanes.items()},
    }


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
        "lanes": {lane: {"pytest": tests} for lane, tests in assign(nodes).items()},
    }


def reconcile(observed, directory, nodes, source):
    sweep.require(
        observed == plan(nodes, source),
        "Core shard plan or source differs from independent collection",
    )
    return sweep.verify(observed, directory, require_children=False)


def source_identity(root):
    source = sweep.identity(root)
    parents = sweep.git(root, "show", "-s", "--format=%P", "HEAD").split()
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
    directory.mkdir(parents=True)
    arguments = directory / "nodes.txt"
    arguments.write_text("".join(f"{node}\n" for node in nodes), encoding="utf-8")
    receipt = directory / "pytest.json"
    environment = dict(os.environ, AITM_CI_PYTEST_EVIDENCE=str(receipt))
    environment.pop("PYTEST_ADDOPTS", None)
    subprocess.run(
        [
            sys.executable,
            "-m",
            "pytest",
            "-p",
            "tools.ci.pytest_evidence",
            "-p",
            "no:cacheprovider",
            "--rootdir",
            str(root),
            "-c",
            str(root / "packages/aitm-core/pyproject.toml"),
            "-v",
            "--durations=0",
            f"--junitxml={directory / 'junit.xml'}",
            f"@{arguments}",
        ],
        cwd=root,
        env=environment,
        check=True,
    )
    sweep.validate(sweep.read(receipt), set(nodes), sys.platform)
    sweep.seal(observed, lane, directory)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("plan", "run", "reconcile"))
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--lane", choices=("unit", *SHARDS))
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
        args.manifest.write_bytes(sweep.encoded(plan(nodes, source)))
    else:
        print(
            reconcile(sweep.read(args.manifest), args.output, nodes, source), flush=True
        )


if __name__ == "__main__":
    main()

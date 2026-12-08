"""Execute trusted test selections in separate category-specific pytest runs."""

import argparse
import json
import os
import subprocess
import sys
from collections import Counter
from pathlib import Path
from time import monotonic
from xml.etree import ElementTree

from tools.ci import category_sweep as sweep
from tools.ci.coverage_runtime import CoverageRuntime
from tools.ci.pytest_evidence import reconcile_workers
from tools.ci.pytest_launcher import PytestOptions, PytestRuntime


class ProductShardFilesystem:
    """Own the selected pytest shard paths and exact evidence bytes."""

    def prepare(self, observer: Path, evidence: Path, fixtures: Path) -> None:
        for folder in (observer, evidence, fixtures):
            folder.mkdir(parents=True, exist_ok=True)

    def make_lane(self, folder: Path) -> None:
        folder.mkdir()

    def write_selection(self, path: Path, contents: str) -> None:
        path.write_text(contents, encoding="utf-8")

    def coverage_files(self, folder: Path, pattern: str) -> set[Path]:
        return set(folder.glob(pattern))

    def read_junit(self, path: Path) -> ElementTree.Element:
        return ElementTree.parse(path).getroot()

    def write_junit(self, path: Path, suites: ElementTree.Element) -> None:
        ElementTree.ElementTree(suites).write(
            path, encoding="utf-8", xml_declaration=True
        )

    def write_receipt(self, path: Path, contents: bytes) -> None:
        path.write_bytes(contents)


def partition(collected, catalog):
    if len(collected) != len(catalog) or set(collected) != set(catalog):
        missing = sorted(set(catalog) - set(collected))
        extra = sorted(set(collected) - set(catalog))
        raise sweep.Refusal(
            f"product collection differs from catalog; missing={missing[:8]} extra={extra[:8]}"
        )
    lanes = {lane: [] for lane in sweep.CATEGORIES}
    for node in collected:
        lanes[catalog[node]].append(node)
    return {lane: nodes for lane, nodes in lanes.items() if nodes}


def merge_receipts(collected, lanes, receipts):
    if set(lanes) != set(receipts):
        raise sweep.Refusal("missing or unexpected product shard receipts")
    result = {
        "schema": sweep.PYTEST_SCHEMA,
        "exit_code": 0,
        "collected": collected,
        "deselected": [],
        "reports": [],
        "children": [],
    }
    for lane, nodes in lanes.items():
        receipt = receipts[lane]
        try:
            sweep.validate(receipt, set(nodes), sys.platform)
        except sweep.Refusal as exc:
            raise sweep.Refusal(f"{lane}: {exc}") from exc
        for field in ("reports", "children"):
            result[field].extend(receipt[field])
    return result


def write_shard_coverage(raw_files, data_file, report, *, runtime=None):
    """Report only this shard while keeping raw evidence for the union and children."""
    selected = CoverageRuntime() if runtime is None else runtime
    selected.write_report(raw_files, data_file, report)
    totals = sweep.read(report)["totals"]
    return {key: totals[key] for key in ("covered_lines", "covered_branches")}


def run(
    output,
    root,
    fixtures,
    targets,
    workers,
    *,
    coverage,
    label,
    shard_coverage=False,
    coverage_runtime: CoverageRuntime | None = None,
    filesystem: ProductShardFilesystem | None = None,
):
    started_run = monotonic()
    root = root.resolve()
    selectors = tuple(Path(target).resolve().relative_to(root) for target in targets)
    catalog = {
        node: category
        for node, category in sweep.read_catalog(
            root / sweep.CATALOG, sys.platform
        ).items()
        if any(Path(node.partition("::")[0]).is_relative_to(path) for path in selectors)
    }
    observer = output / "observer"
    evidence = output / "evidence"
    selected = ProductShardFilesystem() if filesystem is None else filesystem
    selected.prepare(observer, evidence, fixtures)
    runtime = PytestRuntime(root, observer="pytest_evidence")
    collection_path = observer / "collection.json"
    started = monotonic()
    runtime.collect(
        targets, collection_path, options=PytestOptions(stdout=subprocess.DEVNULL)
    )
    collection_seconds = round(monotonic() - started, 3)
    collection = sweep.read(collection_path)
    if (
        collection["schema"] != sweep.PYTEST_SCHEMA
        or collection["exit_code"] != 0
        or any(collection[key] for key in ("deselected", "reports", "children"))
    ):
        raise sweep.Refusal("inconsistent product collection receipt")
    collected = collection["collected"]
    lanes = partition(collected, catalog)
    receipts = {}
    timings = []
    raw_by_shard = {}
    if shard_coverage:
        prefix = Path(os.environ.get("COVERAGE_FILE", ".coverage")).resolve()
        raw_glob = f"{prefix.name}.*"
        previous_raw = selected.coverage_files(prefix.parent, raw_glob)
    junit = ElementTree.Element("testsuites")
    for index, (lane, nodes) in enumerate(lanes.items()):
        folder = observer / lane
        selected.make_lane(folder)
        receipt_path = folder / "pytest.json"
        junit_path = evidence / f"product-{lane}.xml"
        node_file = folder / "tests.txt"
        selected.write_selection(
            node_file, "".join(f"{root / node}\n" for node in nodes)
        )
        env = dict(os.environ)
        env.pop("AITM_CI_SLOW_INTEGRATION_REPORT", None)
        if lane in {"local-integration", "systems-integration"}:
            env["AITM_CI_SLOW_INTEGRATION_REPORT"] = str(evidence / f"slow-{lane}.json")
        print(f"Running product shard {lane} ({len(nodes)} tests)", flush=True)
        started = monotonic()
        runtime.run(
            (),
            receipt_path,
            environment=env,
            options=PytestOptions(
                workers=workers,
                coverage=coverage,
                fixtures=fixtures / str(index),
                junit=junit_path,
                junit_prefix=lane,
                durations=15,
                selection_file=node_file,
            ),
        )
        seconds = round(monotonic() - started, 3)
        if shard_coverage:
            current_raw = selected.coverage_files(prefix.parent, raw_glob)
            raw_by_shard[lane] = sorted(current_raw - previous_raw)
            if not raw_by_shard[lane]:
                raise sweep.Refusal(f"missing raw product coverage for {lane}")
            previous_raw = current_raw
        receipt = reconcile_workers(receipt_path, workers)
        receipts[lane] = receipt
        calls = Counter(
            report["outcome"]
            for report in receipt["reports"]
            if report["when"] == "call"
        )
        worker_tests = []
        for worker in range(workers):
            raw = sweep.read(folder / f"pytest-gw{worker}.json")
            worker_tests.append(
                sum(report["when"] == "setup" for report in raw["reports"])
            )
        timing = {
            "category": lane,
            "tests": len(nodes),
            "passed": calls["passed"],
            "skipped": len(nodes) - calls["passed"],
            "seconds": seconds,
            "worker_tests": worker_tests,
        }
        timings.append(timing)
        print(
            "product-shard-evidence",
            json.dumps({"selection": label, **timing}, sort_keys=True),
            flush=True,
        )
        junit.extend(selected.read_junit(junit_path))
    selected.write_receipt(
        evidence / "pytest.json",
        sweep.encoded(merge_receipts(collected, lanes, receipts)),
    )
    selected.write_junit(evidence / "product-junit.xml", junit)
    report = {
        "selection": label,
        "collection_seconds": collection_seconds,
        "total_seconds": round(monotonic() - started_run, 3),
    }
    for timing in timings:
        lane = timing["category"]
        if shard_coverage:
            coverage_counts = write_shard_coverage(
                raw_by_shard[lane],
                observer / f".coverage-{lane}",
                evidence / f"product-coverage-{lane}.json",
                runtime=coverage_runtime,
            )
            timing.update(coverage_counts)
            print(
                "product-shard-coverage",
                json.dumps(
                    {"category": lane, "selection": label, **coverage_counts},
                    sort_keys=True,
                ),
                flush=True,
            )
    selected.write_receipt(
        evidence / "product-shards.json", sweep.encoded({**report, "shards": timings})
    )
    print("product-shard-summary", json.dumps(report, sort_keys=True), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--fixtures", type=Path, required=True)
    parser.add_argument("--workers", type=int, default=3)
    parser.add_argument("--coverage", action="store_true")
    parser.add_argument("--shard-coverage", action="store_true")
    parser.add_argument("--label", required=True)
    parser.add_argument("targets", nargs="+")
    args = parser.parse_args()
    if args.workers < 1:
        parser.error("--workers must be positive")
    if args.shard_coverage and not args.coverage:
        parser.error("--shard-coverage requires --coverage")
    run(
        args.output,
        args.root,
        args.fixtures,
        args.targets,
        args.workers,
        coverage=args.coverage,
        label=args.label,
        shard_coverage=args.shard_coverage,
    )


if __name__ == "__main__":
    main()

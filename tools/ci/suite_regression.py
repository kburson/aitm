"""Enforce the full-suite integration cap and the coverage floor from #1045."""

import argparse
import csv
import json
from collections.abc import Callable
from hashlib import sha256
from pathlib import Path

from tools.ci.category_sweep import CATEGORIES
from tools.ci.coverage_site import _COMMIT, ReportFilesystem, _inventory, _report

# SHA-256 of the component/path columns from the #1045 landed coverage inventory.
TARGETS_SHA256 = "bafbaa82346b942b9371a8fc33e23dbf44d6a1fe11ff0688561a46e05446fb96"
HOSTS = ("darwin", "linux")
COMPONENTS = ("core", "usage", "tooling")
GROUPS = ("catalog", "core", "core-tooling", "boundary")
INTEGRATION = {"local-integration", "systems-integration"}
METRICS = (
    ("line", "covered_lines", "num_statements"),
    ("branch", "covered_branches", "num_branches"),
)


def coverage_failures(targets, reports):
    failures = []
    for component, path in targets:
        record = reports[component].get(path)
        if record is None:
            failures.append(f"{path} has no measured coverage")
            continue
        for metric, counted, eligible in METRICS:
            covered, total = record.summary[counted], record.summary[eligible]
            if total and 10 * covered <= 9 * total:
                failures.append(f"{path} {metric} coverage {covered}/{total}")
    return failures


def integration_failure(integration, total):
    if 100 * integration > 8 * total:
        return f"Integration share exceeds 8% ({integration}/{total})"
    return None


def _verify_ids(actual, expected, label):
    missing, extra = sorted(expected - actual), sorted(actual - expected)
    if missing or extra:
        raise ValueError(
            f"{label} collection drift. Missing {missing[:8]}. Extra {extra[:8]}."
        )


def suite_counts(collections, catalogs, core_tooling, *, hosts=HOSTS):
    suite = {}
    tooling_seen = set()
    for host in hosts:
        groups = collections[host]
        catalog = catalogs[host]
        _verify_ids(set(groups["catalog"]), set(catalog), host)
        for group in GROUPS:
            seen = set()
            for node in groups[group]:
                if node in seen or "::" not in node or "\n" in node or "\r" in node:
                    raise ValueError(
                        f"{host} {group} has an invalid or duplicate node ID: {node}"
                    )
                seen.add(node)
                if group == "catalog":
                    category = catalog[node]
                elif group == "core-tooling":
                    if node not in core_tooling:
                        raise ValueError(f"unclassified Core tooling test: {node}")
                    category = core_tooling[node]
                    tooling_seen.add(node)
                elif group == "core":
                    if node.startswith("packages/aitm-core/tests/unit/"):
                        category = "fast-unit"
                    elif node.startswith("packages/aitm-core/tests/integration/"):
                        category = "systems-integration"
                    else:
                        raise ValueError(f"unclassified Core test: {node}")
                else:
                    category = "systems-integration"
                if suite.setdefault(node, category) != category:
                    raise ValueError(f"inconsistent integration classification: {node}")
    _verify_ids(tooling_seen, set(core_tooling), "Core tooling")
    if not suite:
        raise ValueError("full suite is empty")
    return sum(category in INTEGRATION for category in suite.values()), len(suite)


def story_counts(linux, catalogs, core_tooling):
    """Charge native-only integration tests without unverified denominator credit."""
    integration, total = suite_counts(
        {"linux": linux}, catalogs, core_tooling, hosts=("linux",)
    )
    native = catalogs["darwin"].keys() - catalogs["linux"].keys()
    additional = sum(catalogs["darwin"][node] in INTEGRATION for node in native)
    return integration + additional, total + additional


def _classifications(raw, *, catalog):
    fields = ["nodeid", "category", *HOSTS] if catalog else ["nodeid", "category"]
    reader = csv.DictReader(raw.decode().splitlines(), delimiter="\t")
    if reader.fieldnames != fields:
        raise ValueError("unexpected classification columns")
    rows = {}
    for row in reader:
        node = row["nodeid"]
        if (
            None in row
            or not node
            or node in rows
            or row["category"] not in CATEGORIES
            or (
                catalog
                and (
                    any(row[host] not in {"yes", "no"} for host in HOSTS)
                    or all(row[host] == "no" for host in HOSTS)
                )
            )
        ):
            raise ValueError(f"invalid test classification: {node}")
        rows[node] = row
    return rows


def _protected_paths(raw):
    if sha256(raw).hexdigest() != TARGETS_SHA256:
        raise ValueError("coverage targets do not match the pinned #1045 inventory")
    return [
        (row["component"], row["path"])
        for row in csv.DictReader(raw.decode().splitlines())
    ]


def _collections(directory, source, read, hosts=HOSTS):
    results = {host: dict.fromkeys(GROUPS, ()) for host in hosts}
    for host, groups in results.items():
        for name, group in (
            ("product", "catalog"),
            ("ci", "catalog"),
            ("board", "catalog"),
            ("dashboard", "catalog"),
            ("native", "catalog"),
            ("core", "core"),
            ("core-tooling", "core-tooling"),
            ("boundary", "boundary"),
        ):
            receipt = json.loads(
                read(directory / f"suite-inventory-{host}-{source}-pr" / f"{name}.json")
            )
            items = receipt["collected"]
            if (
                receipt["schema"] != "aitm.pytest-evidence/v1"
                or receipt["exit_code"] != 0
                or receipt["deselected"]
                or not isinstance(items, list)
                or not items
                or not all(isinstance(node, str) for node in items)
            ):
                raise ValueError(f"invalid collection evidence for {host} {name}")
            groups[group] += tuple(items)
    return results


def main(argv=None, *, read: Callable[[Path], bytes] | None = None):
    parser = argparse.ArgumentParser(description=__doc__)
    for option in (
        "inventory",
        "targets",
        "catalog",
        "core-tooling",
        "collections",
        *COMPONENTS,
    ):
        parser.add_argument(f"--{option}", type=Path, required=True)
    parser.add_argument("--source", required=True)
    parser.add_argument("--story", action="store_true")
    args = parser.parse_args(argv)
    if read is None:
        read = ReportFilesystem().input
    try:
        if not _COMMIT.fullmatch(args.source):
            raise ValueError("expected the full test source commit")
        inventory = _inventory(read(args.inventory))
        targets = _protected_paths(read(args.targets))
        reports = {
            component: _report(read(getattr(args, component)), component, inventory)[0]
            for component in COMPONENTS
        }
        failures = coverage_failures(targets, reports)
        catalog = _classifications(read(args.catalog), catalog=True)
        tooling = _classifications(read(args.core_tooling), catalog=False)
        catalogs = {
            host: {
                node: row["category"]
                for node, row in catalog.items()
                if row[host] == "yes"
            }
            for host in HOSTS
        }
        categories = {node: row["category"] for node, row in tooling.items()}
        hosts = ("linux",) if args.story else HOSTS
        receipts = _collections(args.collections, args.source, read, hosts)
        if args.story:
            integration, total = story_counts(receipts["linux"], catalogs, categories)
            label = "Story"
        else:
            integration, total = suite_counts(receipts, catalogs, categories)
            label = "Full-suite"
        print(
            f"{label} integration: {integration}/{total} ({100 * integration / total:.2f}%)"
        )
        cap = integration_failure(integration, total)
        if cap:
            failures.append(cap)
    except (OSError, TypeError, ValueError, KeyError) as error:
        print(f"Cannot verify suite regression thresholds: {error}")
        return 1
    for failure in failures:
        print(failure)
    if failures:
        return 1
    print(f"All {len(targets)} protected files exceed 90% on applicable metrics.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

"""Run the reviewed category inventory in isolated pytest processes."""

import argparse
import csv
import hashlib
import json
import os
import secrets
import subprocess
import sys
from collections import Counter, defaultdict
from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic

from tools.ci.category_worker_runtime import (
    NativeWorkerSupervisor,
    WorkerInvocation,
    WorkerSupervisor,
)
from tools.ci.pytest_launcher import PytestOptions, PytestRuntime
from tools.ci.tia.process import UvRuntime

PROFILES = {
    "product": "packages/aitm-usage/tests",
    "ci": "tools/ci/tests",
    "board": "tools/board_sync/tests",
    "dashboard": "tools/story_dashboard/tests",
    "native": "packages/aitm-usage/native-tests",
}
CATEGORIES = ("fast-unit", "slow-unit", "local-integration", "systems-integration")
CATALOG = "tools/ci/category_sweep_catalog.tsv"
CONFIG = "packages/aitm-usage/pyproject.toml"
PLAN_SCHEMA = "aitm.category-sweep-plan/v1"
PYTEST_SCHEMA = "aitm.pytest-evidence/v1"
HISTORICAL_PIN = "17761cc1928fd916cf32a9c078d4a742bfcb32b8"
REQUIRED_CHILDREN = Counter({"cli-help": 1, "service-one-shot": 1})
workspace_uv = UvRuntime()


class Refusal(ValueError):
    """The sweep lacks evidence required for a pass."""


def require(condition, message):
    if not condition:
        raise Refusal(message)


def assign(collections, catalog):
    lanes = {category: {} for category in CATEGORIES}
    all_ids = [node for ids in collections.values() for node in ids]
    observed = set(all_ids)
    require(len(observed) == len(all_ids), "duplicate collected test")
    missing = sorted(set(catalog) - observed)
    extra = sorted(observed - set(catalog))
    require(
        not missing and not extra,
        f"collection drift; missing={missing[:8]} extra={extra[:8]}",
    )
    for profile, ids in collections.items():
        require(profile in PROFILES, f"unknown profile {profile}")
        for node in ids:
            require(
                node.startswith(PROFILES[profile] + "/")
                and "::" in node
                and "\n" not in node
                and "\r" not in node,
                f"invalid node ID for {profile}: {node}",
            )
            category = catalog[node]
            require(category in lanes, f"unsupported category: {category}")
            lanes[category].setdefault(profile, []).append(node)
    return lanes


def expected_skip(node, host):
    core = "packages/aitm-core/tests/integration/"
    if host == "linux" and node == core + "test_c36.py::test_macos_containment":
        return "requires actual macOS sandbox"
    if host == "darwin" and node == core + "test_c37.py::test_linux_containment":
        return "requires actual Linux namespaces"
    if host == "darwin" and node.startswith(
        PROFILES["product"]
        + "/test_grok_scope_receipts.py::test_linux_scope_staging_and_hook_recheck_external_process_incarnation["
    ):
        return "Requires the Linux proc filesystem"
    if host == "linux" and node.startswith(
        PROFILES["native"] + "/test_darwin_acl.py::"
    ):
        return "requires macOS ACLs"
    if host == "linux" and node.startswith(
        PROFILES["native"] + "/test_darwin_watch.py::"
    ):
        return "requires FSEvents"
    if host == "linux" and node == (
        PROFILES["ci"]
        + "/test_tia_snapshot.py::test_local_git_config_and_path_identity"
    ):
        return "filesystem has no normalization aliases"
    if host == "linux" and node == (
        PROFILES["dashboard"]
        + "/test_planning_checkout.py::"
        + "test_dashboard_make_keeps_fetch_output_and_stops_before_snapshot_on_failure"
    ):
        return "requires make"
    return None


def validate(evidence, expected, host):
    require(evidence["schema"] == PYTEST_SCHEMA, "unknown pytest evidence schema")
    require(
        type(evidence["exit_code"]) is int and evidence["exit_code"] == 0,
        "pytest failed",
    )
    collected = evidence["collected"]
    require(
        not evidence["deselected"]
        and len(collected) == len(expected)
        and set(collected) == set(expected),
        "pytest assignment differs from plan",
    )
    phases = defaultdict(Counter)
    for report in evidence["reports"]:
        node, phase, outcome = (report[key] for key in ("nodeid", "when", "outcome"))
        require(
            node in expected and phase in {"setup", "call", "teardown"},
            "unexpected phase report",
        )
        require(
            not report["wasxfail"] and outcome in {"passed", "skipped"},
            f"failed phase: {node}",
        )
        if outcome == "skipped":
            require(
                expected_skip(node, host) is not None
                and report["skip_reason"] == expected_skip(node, host)
                and phase in {"setup", "call"},
                f"unexpected skip: {node}",
            )
        phases[node][phase] += 1
        if outcome == "skipped" and phase == "setup":
            phases[node]["setup-skip"] += 1
    for node in expected:
        counts = phases[node]
        require(
            counts["setup"] == counts["teardown"] == 1
            and (counts["call"] == 0 if counts["setup-skip"] else counts["call"] >= 1),
            f"incomplete phases: {node}",
        )
    children = Counter()
    for entry in evidence["children"]:
        require(
            entry["label"] in REQUIRED_CHILDREN
            and type(entry["pid"]) is int
            and entry["pid"] > 0
            and type(entry["returncode"]) is int
            and entry["returncode"] == 0,
            "unexpected or failed child process",
        )
        children[entry["label"]] += 1
    return children


class CategoryReceiptFilesystem:
    """Own selected category evidence paths and exact seal bytes."""

    def read(self, path: Path) -> bytes:
        return path.read_bytes()

    def write(self, path: Path, contents: bytes) -> None:
        path.write_bytes(contents)

    def write_selection(self, path: Path, contents: str) -> None:
        path.write_text(contents, encoding="utf-8")

    def worker_directories(self, output: Path) -> set[str]:
        return {folder.name for folder in output.iterdir() if folder.is_dir()}

    def has_seal(self, path: Path) -> bool:
        return path.is_file()


receipt_filesystem = CategoryReceiptFilesystem()


class CategoryScratchFilesystem:
    """Provision private category scratch, fixture and worker directories."""

    def cache_root(self) -> Path:
        return Path.home() / ".cache" / "aitm-category-sweep"

    def prepare_cache_root(self, path: Path) -> None:
        path.mkdir(mode=0o700, parents=True, exist_ok=True)

    def create(self, path: Path) -> None:
        path.mkdir(mode=0o700)

    def create_nested_lane(self, path: Path) -> None:
        """Create the evidence lane and missing parents, refusing an existing lane."""
        path.mkdir(parents=True)

    def temporary_directory(
        self, *, prefix: str, parent: Path
    ) -> TemporaryDirectory[str]:
        return TemporaryDirectory(prefix=prefix, dir=parent)

    def physical_path(self, directory: str) -> Path:
        return Path(directory).resolve()


scratch_filesystem = CategoryScratchFilesystem()


def read(path):
    return json.loads(receipt_filesystem.read(path))


def encoded(data):
    return (json.dumps(data, sort_keys=True, indent=2) + "\n").encode()


def digest(data):
    return hashlib.sha256(data).hexdigest()


def seal(plan, lane, folder):
    files = {
        profile: digest(receipt_filesystem.read(folder / f"{profile}.json"))
        for profile in plan["lanes"][lane]
    }
    result = {
        "lane": lane,
        "source": plan["source"],
        "plan_sha256": digest(encoded(plan)),
        "profiles": files,
    }
    receipt_filesystem.write(folder / "worker.json", encoded(result))


def verify(plan, output, *, require_children=True):
    require(plan["schema"] == PLAN_SCHEMA, "unknown plan schema")
    lanes = plan["lanes"]
    active = {lane for lane, profiles in lanes.items() if profiles}
    actual = receipt_filesystem.worker_directories(output)
    require(
        actual == active,
        f"missing or unexpected worker output: {sorted(active ^ actual)}",
    )
    children = Counter()
    tested = 0
    for lane in sorted(active):
        folder = output / lane
        metadata = folder / "worker.json"
        require(receipt_filesystem.has_seal(metadata), f"missing worker seal: {lane}")
        receipt = read(metadata)
        require(
            receipt.get("plan_sha256") == digest(encoded(plan))
            and receipt.get("lane") == lane
            and receipt.get("source") == plan["source"]
            and set(receipt["profiles"]) == set(lanes[lane]),
            f"stale or incomplete worker seal: {lane}",
        )
        for profile, expected in lanes[lane].items():
            contents = receipt_filesystem.read(folder / f"{profile}.json")
            require(
                digest(contents) == receipt["profiles"][profile],
                "pytest receipt digest mismatch",
            )
            children.update(validate(json.loads(contents), expected, plan["host"]))
            tested += len(expected)
    if require_children:
        require(
            children == REQUIRED_CHILDREN,
            "required child results are missing or duplicated",
        )
    return {
        "status": "pass",
        "tested": tested,
        "children": dict(children),
        "plan_sha256": digest(encoded(plan)),
    }


def environment():
    return {
        key: value
        for key, value in os.environ.items()
        if not key.startswith(
            ("PYTEST_", "PYTHON", "UV_", "GIT_", "AITM_CI_", "COVERAGE_")
        )
        and key
        not in {"VIRTUAL_ENV", "__PYVENV_LAUNCHER__", "GH_TOKEN", "GITHUB_TOKEN"}
    }


class CategoryCheckoutGit:
    """Materialize and inspect the sweep's standalone local checkout."""

    def clone(self, repository: Path, target: Path) -> None:
        subprocess.run(
            [
                "git",
                "clone",
                "--quiet",
                "--local",
                "--no-hardlinks",
                "--no-checkout",
                "--",
                repository,
                target,
            ],
            env=environment(),
            check=True,
        )

    def _capture(self, repository: Path, *args: str) -> str:
        return subprocess.check_output(
            ["git", "-C", repository, *args], env=environment(), text=True
        ).strip()

    def detached_checkout(self, repository: Path, commit: str) -> None:
        self._capture(repository, "checkout", "--quiet", "--detach", commit)

    def head_identity(self, repository: Path) -> tuple[str, str]:
        commit, tree = self._capture(
            repository, "rev-parse", "HEAD", "HEAD^{tree}"
        ).splitlines()
        return commit, tree

    def tracked_status(self, repository: Path) -> str:
        return self._capture(
            repository, "status", "--porcelain", "--untracked-files=no"
        )

    def root(self, repository: Path) -> Path:
        return Path(self._capture(repository, "rev-parse", "--show-toplevel"))

    def head_parents(self, repository: Path) -> list[str]:
        return self._capture(repository, "show", "-s", "--format=%P", "HEAD").split()

    def objects_directory(self, repository: Path) -> Path:
        return Path(
            self._capture(
                repository,
                "rev-parse",
                "--path-format=absolute",
                "--git-path",
                "objects",
            )
        )

    def is_unshallow(self, repository: Path) -> bool:
        return (
            self._capture(repository, "rev-parse", "--is-shallow-repository") == "false"
        )

    def object_kind(self, repository: Path, revision: str) -> str:
        return self._capture(repository, "cat-file", "-t", revision)


checkout_git = CategoryCheckoutGit()


def identity(repository):
    commit, tree = checkout_git.head_identity(repository)
    require(
        not checkout_git.tracked_status(repository),
        "the tracked checkout is dirty",
    )
    return {"commit": commit, "tree": tree}


def workspace(repository, target, source, short_temp, *, scratch):
    checkout_git.clone(repository, target)
    checkout_git.detached_checkout(target, source["commit"])
    require(identity(target) == source, "worker checkout differs from source")
    objects = checkout_git.objects_directory(target)
    require(
        checkout_git.is_unshallow(target)
        and not (objects / "info/alternates").exists()
        and not any((objects / "pack").glob("*.promisor")),
        "the sweep needs standalone, complete Git history",
    )
    require(
        checkout_git.object_kind(target, HISTORICAL_PIN) == "commit",
        "historical planning object is missing",
    )
    temp = target.parent / "fixtures"
    scratch_filesystem.create(temp)
    env = environment() | {
        "TMPDIR": str(short_temp),
        "TMP": str(short_temp),
        "TEMP": str(short_temp),
        "UV_CACHE_DIR": str(temp / "uv"),
        "PYTEST_DISABLE_PLUGIN_AUTOLOAD": "1",
    }
    if sys.platform == "linux":
        # The hosted runner home can carry ACLs that custody checks refuse.
        env["UV_PYTHON_INSTALL_DIR"] = str(scratch / "python")
        env["UV_MANAGED_PYTHON"] = "1"
    workspace_uv.sync_locked_workspace(
        target, Path("packages/aitm-usage"), "3.13.9", environment=env
    )
    return env, temp


def pytest_profile(repository, temp, env, output, profile, target, *, collect=False):
    paths = [repository, repository / "tools/ci"]
    if profile == "native":
        paths.append(repository / PROFILES["product"])
    receipt = output / f"{profile}.json"
    runtime = PytestRuntime(
        repository,
        observer="pytest_evidence",
        config=CONFIG,
        cwd=repository,
        executable=repository / "packages/aitm-usage/.venv/bin/python",
    )
    launch = runtime.collect if collect else runtime.run
    with (output / f"{profile}.log").open("wb") as log:
        process = launch(
            (target,),
            receipt,
            environment=env
            | {
                "PYTHONPATH": os.pathsep.join(map(str, paths)),
                "AITM_CI_CHILD_EVIDENCE": "0" if collect else "1",
            },
            options=PytestOptions(
                fixtures=temp / profile,
                stdout=log,
                stderr=subprocess.STDOUT,
                check=False,
            ),
        )
    require(process.returncode == 0, f"pytest failed: {output / (profile + '.log')}")
    return read(receipt)


def run_worker(repository, scratch, short_scratch, output, plan, lane):
    started = monotonic()
    target = scratch / lane / "checkout"
    scratch_filesystem.create(output)
    env, temp = workspace(
        repository, target, plan["source"], short_scratch / lane, scratch=scratch
    )
    prepared = monotonic()
    assigned = plan["lanes"][lane]
    for profile in PROFILES:
        if profile not in assigned:
            continue
        nodes = assigned[profile]
        if lane == "serial":
            argument = PROFILES[profile]
        else:
            selection = output / f"{profile}.ids"
            receipt_filesystem.write_selection(selection, "\n".join(nodes) + "\n")
            argument = "@" + str(selection)
        pytest_profile(target, temp, env, output, profile, argument)
    require(
        identity(target) == plan["source"], "worker source changed during execution"
    )
    seal(plan, lane, output)
    return prepared - started, monotonic() - prepared


def read_catalog(path, host):
    require(host in {"darwin", "linux"}, f"unsupported host: {host}")
    result = {}
    with path.open(newline="", encoding="utf-8") as stream:
        for row in csv.DictReader(stream, delimiter="\t"):
            node = row["nodeid"]
            require(row[host] in {"yes", "no"}, f"invalid host assignment: {node}")
            if row[host] == "yes":
                require(
                    node not in result and row["category"] in CATEGORIES,
                    f"invalid catalog entry: {node}",
                )
                result[node] = row["category"]
    return result


@contextmanager
def isolated_roots():
    if sys.platform == "linux":
        parent = Path("/var/tmp")
    else:
        parent = scratch_filesystem.cache_root()
        scratch_filesystem.prepare_cache_root(parent)
    with (
        scratch_filesystem.temporary_directory(
            prefix="as-", parent=parent
        ) as directory,
        scratch_filesystem.temporary_directory(
            prefix="at-", parent=Path("/tmp")
        ) as short_directory,
    ):
        scratch = scratch_filesystem.physical_path(directory)
        short_scratch = scratch_filesystem.physical_path(short_directory)
        # Establish the common ancestor before source readers start.
        if sys.platform == "linux":
            scratch_filesystem.create(scratch / "python")
        for lane in ("collect", "serial", *CATEGORIES):
            scratch_filesystem.create(scratch / lane)
            scratch_filesystem.create(short_scratch / lane)
        yield scratch, short_scratch


def collect_profiles(repository, source, scratch, short_scratch):
    collector = scratch / "collect" / "checkout"
    env, temp = workspace(
        repository, collector, source, short_scratch / "collect", scratch=scratch
    )
    collect_out = scratch / "observations"
    scratch_filesystem.create(collect_out)
    collections = {}
    for profile, path in PROFILES.items():
        data = pytest_profile(
            collector, temp, env, collect_out, profile, path, collect=True
        )
        require(
            data["schema"] == PYTEST_SCHEMA
            and data["exit_code"] == 0
            and not data["deselected"],
            f"invalid collection receipt: {profile}",
        )
        collections[profile] = data["collected"]
    require(identity(collector) == source, "collection source changed")
    return collections


def sweep(
    repository, output, *, serial=False, supervisor: WorkerSupervisor | None = None
):
    if supervisor is None:
        supervisor = NativeWorkerSupervisor(sys.executable)
    source = identity(repository)
    host = sys.platform
    with isolated_roots() as (scratch, short_scratch):
        catalog = read_catalog(repository / CATALOG, host)
        collections = collect_profiles(repository, source, scratch, short_scratch)
        lanes = assign(collections, catalog)
        if serial:
            lanes = {"serial": collections}
        plan = {
            "schema": PLAN_SCHEMA,
            "source": source,
            "run": secrets.token_hex(16),
            "host": host,
            "lanes": lanes,
        }
        receipt_filesystem.write(output / "plan.json", encoded(plan))
        workers = tuple(
            WorkerInvocation(
                output / f"{lane}.log",
                (
                    "-m",
                    "tools.ci.category_sweep",
                    "worker",
                    str(repository),
                    str(scratch),
                    str(short_scratch),
                    str(output),
                    lane,
                ),
            )
            for lane, profiles in lanes.items()
            if profiles
        )
        failed = supervisor.run(workers, cwd=repository, environment=environment())
        require(not failed, "worker failed; see " + ", ".join(map(str, failed)))
    return verify(plan, output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    run = commands.add_parser("run")
    run.add_argument(
        "--output", type=Path, required=True, help="new directory for local receipts"
    )
    run.add_argument(
        "--serial", action="store_true", help="run the unsharded full reference"
    )
    worker = commands.add_parser("worker", help=argparse.SUPPRESS)
    for name in ("repository", "scratch", "short_scratch", "output"):
        worker.add_argument(name, type=Path)
    worker.add_argument("lane", choices=(*CATEGORIES, "serial"))
    args = parser.parse_args()
    try:
        if args.command == "worker":
            plan = read(args.output / "plan.json")
            run_worker(
                args.repository,
                args.scratch,
                args.short_scratch,
                args.output / args.lane,
                plan,
                args.lane,
            )
        else:
            output = args.output.resolve()
            repository = checkout_git.root(Path.cwd())
            require(
                not output.is_relative_to(repository),
                "output must be outside the source checkout",
            )
            scratch_filesystem.create(output)
            result = sweep(repository, output, serial=args.serial)
            receipt_filesystem.write(output / "result.json", encoded(result))
            print(
                f"Passed full sweep of {result['tested']} tests. Receipts at {output}."
            )
    except (
        ValueError,
        KeyError,
        TypeError,
        OSError,
        subprocess.CalledProcessError,
    ) as exc:
        print(f"Category sweep failed: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

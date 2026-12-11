"""Explicit C52 qualification for the installed Core distribution."""

import os
import shutil
import subprocess
import sys
from dataclasses import asdict, dataclass
from importlib.metadata import distribution
from json import dumps, loads
from pathlib import Path
from platform import mac_ver, machine, python_version, system
from random import Random
from statistics import median
from tempfile import TemporaryDirectory
from time import perf_counter_ns

import pytest
import xdist

from aitm_core.models.binding import Binding
from tests.integration.test_c08 import git
from tests.integration.test_c11 import policy_inputs as policy_inputs
from tests.integration.test_c61 import AUTHOR, EXECUTABLE, PLANNING, _coords
from tests.integration.test_core_walk import FixturePolicy, LocalWalk, _isolated_git

PACKAGE_ROOT = Path(__file__).resolve().parents[2]
LIMITS_MS = {"show": 1200, "list": 1100, "explain": 2200}
SAMPLES = 5
_TRANSITION_PROBE = """from functools import wraps
from json import dumps
from os import environ
from pathlib import Path
from time import perf_counter_ns
import atexit

from aitm_core.machine import transitions
from aitm_core.store.git_backend import GitBackend

spans = {}

def timed(func):
    @wraps(func)
    def observe(*args, **kwargs):
        start = perf_counter_ns()
        try:
            return func(*args, **kwargs)
        finally:
            spans.setdefault(func.__name__, []).append((perf_counter_ns() - start) / 1e6)
    return observe

transitions._evaluate = timed(transitions._evaluate)
GitBackend.transact = timed(GitBackend.transact)

@atexit.register
def retain():
    Path(environ["AITM_C52_SPANS"]).write_text(dumps(spans), encoding="utf-8")
"""


@dataclass(frozen=True)
class BenchmarkFixture:
    backlog: LocalWalk
    development: LocalWalk


@dataclass(frozen=True)
class BudgetReport:
    index_rebuild_ms: dict[str, float]
    samples_ms: dict[str, list[float]]


def _elapsed(start):
    return (perf_counter_ns() - start) / 1e6


def _cli(walk, *args, env=None):
    start = perf_counter_ns()
    result = subprocess.run(
        (EXECUTABLE, "--json", *map(str, args)),
        cwd=walk.root,
        env=env,
        capture_output=True,
        text=True,
        check=True,
    )
    elapsed = _elapsed(start)
    payload = loads(result.stdout)
    assert payload["local"] == "completed", payload
    return elapsed, payload


def _observe_reads(walk, routes, samples):
    rebuild_ms, result = _cli(walk, "index", "rebuild", *walk.read_flags)
    pinned = result["read"]["tree"]
    schedule = list(routes) * SAMPLES
    Random(68).shuffle(schedule)
    for route in schedule:
        args = (route,) if route == "list" else (route, walk.story)
        elapsed, result = _cli(walk, *args, *walk.read_flags)
        read = result["read"]
        assert read["tree"] == pinned and read["source"] == "index"
        assert [item["story_id"] for item in read["rows"]] == [walk.story]
        if route == "explain" and len(routes) == 1:
            transition = read["transition"]
            assert (
                transition["source"],
                transition["target"],
                transition["outcome"],
            ) == ("dev", "review", "refused")
            assert [guard["status"] for guard in transition["guards"]] == [
                "unknown",
                "unknown",
            ]
        samples[route].append(elapsed)
    return rebuild_ms


def measure_entrypoint(fixture: BenchmarkFixture) -> BudgetReport:
    samples = {name: [] for name in LIMITS_MS}
    rebuilds = {
        "backlog": _observe_reads(fixture.backlog, ("show", "list"), samples),
        "development": _observe_reads(fixture.development, ("explain",), samples),
    }
    return BudgetReport(rebuilds, samples)


@pytest.fixture(scope="module")
def reference_laptop():
    if os.environ.get("AITM_C52_REFERENCE_LAPTOP") != "1":
        return False
    assert (system(), machine(), mac_ver()[0], python_version()) == (
        "Darwin",
        "arm64",
        "26.6.2",
        "3.13.9",
    ), "the timed C52 lane requires the declared reference laptop"
    chip = subprocess.check_output(
        ("sysctl", "-n", "machdep.cpu.brand_string"), text=True
    )
    assert chip.strip() == "Apple M1 Max"
    return True


def _walk(root, review):
    root.mkdir()
    return LocalWalk(FixturePolicy("default", Path(review)), root)


def test_installed_read_regression(
    tmp_path, monkeypatch, policy_inputs, reference_laptop
):
    _isolated_git(monkeypatch)
    backlog = _walk(tmp_path / "backlog", policy_inputs[1])
    development = _walk(tmp_path / "development", policy_inputs[1])
    development.pickup()
    report = measure_entrypoint(BenchmarkFixture(backlog, development))
    print(dumps({"read_budgets": asdict(report)}))
    if reference_laptop:
        for command, values in report.samples_ms.items():
            assert median(values) <= LIMITS_MS[command], (command, values)


def test_local_transition_budget(
    tmp_path, monkeypatch, policy_inputs, reference_laptop
):
    _isolated_git(monkeypatch)
    walk = _walk(tmp_path / "transition", policy_inputs[1])
    binding = Binding.model_validate_json(
        walk.command(
            "bind",
            walk.story,
            "--session",
            AUTHOR,
            "--path",
            walk.design,
            "--path",
            walk.plan,
        )["evidence"][0]
    )
    original = git(walk.root, "rev-parse", PLANNING)
    probe = tmp_path / "phase-observer"
    probe.mkdir()
    (probe / "sitecustomize.py").write_text(_TRANSITION_PROBE, encoding="utf-8")
    spans_file = probe / "spans.json"
    env = {**os.environ, "PYTHONPATH": str(probe), "AITM_C52_SPANS": str(spans_file)}
    if reference_laptop:
        selected = subprocess.check_output(
            ("xcrun", "--find", "git"), text=True
        ).strip()
        bin_dir = tmp_path / "selected-git"
        bin_dir.mkdir()
        (bin_dir / "git").symlink_to(Path(selected))
        env["PATH"] = f"{bin_dir}{os.pathsep}{env['PATH']}"
    version = subprocess.check_output(("git", "--version"), env=env, text=True).strip()
    if reference_laptop:
        assert version == "git version 2.54.0 (Apple Git-157)"
    load = getattr(os, "getloadavg", lambda: None)
    initial_load = load()
    trials = []
    for _ in range(SAMPLES if reference_laptop else 1):
        wall, result = _cli(
            walk,
            "promote",
            walk.story,
            "--target",
            "design",
            *_coords(binding),
            env=env,
        )
        assert result["publication"] == "not-applicable"
        committed = git(walk.root, "rev-parse", PLANNING)
        read = walk.command("show", walk.story, *walk.read_flags)["read"]
        assert committed != original and read["commit"] == committed
        assert read["rows"][0]["state"] == "design"
        spans = loads(spans_file.read_text(encoding="utf-8"))
        (evaluation,) = spans["_evaluate"]
        (commit,) = spans["transact"]
        trials.append(
            {"wall_ms": wall, "evaluation_ms": evaluation, "commit_ms": commit}
        )
        git(walk.root, "update-ref", PLANNING, original, committed)
    print(
        dumps(
            {
                "git": version,
                "local_transition": trials,
                "load_before": initial_load,
                "load_after": load(),
            }
        )
    )
    if reference_laptop:
        assert all(
            trial["evaluation_ms"] + trial["commit_ms"] < 1000 for trial in trials
        ), trials


def _unit_env():
    return {
        key: value
        for key, value in os.environ.items()
        if key
        not in {
            "PYTHONPATH",
            "PYTEST_ADDOPTS",
            "PYTEST_PLUGINS",
            "AITM_CI_PYTEST_EVIDENCE",
        }
    }


def _unit_receive(destination, *options):
    command = (
        sys.executable,
        "-m",
        "pytest",
        "-q",
        "-p",
        "tests.performance.unit_receipt",
        "--c52-unit-receipt",
        str(destination),
        *options,
        "tests/unit",
    )
    start = perf_counter_ns()
    process = subprocess.run(
        command,
        cwd=PACKAGE_ROOT,
        env=_unit_env(),
        capture_output=True,
        text=True,
        check=False,
    )
    elapsed = _elapsed(start)
    assert process.returncode == 0, process.stdout + process.stderr
    receipt = loads(destination.read_text(encoding="utf-8"))
    assert receipt["exitstatus"] == 0 and not receipt["unsuccessful"], receipt[
        "unsuccessful"
    ]
    return elapsed, receipt


def test_complete_guarded_unit_budget(tmp_path, reference_laptop):
    _, baseline = _unit_receive(tmp_path / "inventory.json", "--collect-only")
    expected = baseline["collections"]["local"]
    assert expected and len(set(expected)) == len(expected)
    node_calls = dict.fromkeys(expected, 1)
    options = ("-n", "8", "--dist=worksteal") if reference_laptop else ()
    workers = {f"gw{i}" for i in range(8)} if reference_laptop else {"local"}

    def run_complete_suite(name):
        elapsed, receipt = _unit_receive(tmp_path / f"unit-{name}.json", *options)
        collections = receipt["collections"]
        assert set(collections) == workers
        assert all(items == expected for items in collections.values())
        assert receipt["calls"] == node_calls
        return elapsed

    setup_ms = run_complete_suite("setup") if reference_laptop else None
    times = [
        run_complete_suite(trial) for trial in range(SAMPLES if reference_laptop else 1)
    ]
    print(
        dumps(
            {
                "unit_count": len(expected),
                "unit_setup_ms": setup_ms,
                "unit_wall_ms": times,
            }
        )
    )
    if reference_laptop:
        assert all(value < 10_000 for value in times) and median(times) <= 9000, times


def test_workers_preserve_unit_guards():
    with TemporaryDirectory(prefix="aitm-c52-unit-guards-") as temporary:
        root = Path(temporary)
        unit = root / "unit"
        unit.mkdir()
        shutil.copyfile(PACKAGE_ROOT / "tests/unit/conftest.py", unit / "conftest.py")
        (unit / "test_guard_probes.py").write_text(
            "import socket\nimport subprocess\nimport sys\n\n"
            "def test_network():\n    socket.socket()\n\n"
            "def test_process():\n"
            "    subprocess.run([sys.executable, '-c', 'open(\\\"unexpected\\\", \\\"w\\\")'], check=True)\n",
            encoding="utf-8",
        )
        result = subprocess.run(
            (
                sys.executable,
                "-m",
                "pytest",
                "-q",
                "-n",
                "2",
                "--dist=worksteal",
                str(unit),
            ),
            cwd=root,
            env=_unit_env(),
            capture_output=True,
            text=True,
            check=False,
        )
        assert result.returncode == 1, result.stdout + result.stderr
        assert "network forbidden in unit tests" in result.stdout
        assert "subprocess forbidden in unit tests" in result.stdout
        assert "2 failed" in result.stdout
        assert not (root / "unexpected").exists()


def test_installed_distribution_and_test_only_xdist(tmp_path):
    installed = distribution("aitm-core")
    assert xdist.__version__ == "3.8.0"
    assert all(
        not item.lower().startswith("pytest-xdist") for item in installed.requires
    )
    probe = """
from hashlib import sha256
from importlib.metadata import distribution
from json import dumps, loads
from pathlib import Path
import sys
import aitm_core

data = distribution("aitm-core")
module = Path(aitm_core.__file__).resolve()
prefix = Path(sys.prefix).resolve()
launcher = Path(sys.argv[1]).resolve()
assert module.is_relative_to(prefix) and launcher.is_relative_to(prefix)
assert module == data.locate_file("aitm_core/__init__.py").resolve()
assert {module, launcher} <= {data.locate_file(path).resolve() for path in data.files}
assert not loads(data.read_text("direct_url.json") or "{}").get("dir_info", {}).get("editable")
record = data.read_text("RECORD")
assert record
print(dumps({"version": data.version, "record_sha256": sha256(record.encode()).hexdigest(),
             "launcher_sha256": sha256(launcher.read_bytes()).hexdigest()}))
"""
    process = subprocess.run(
        (sys.executable, "-I", "-c", probe, str(EXECUTABLE)),
        cwd=tmp_path,
        env=_unit_env(),
        capture_output=True,
        text=True,
        check=True,
    )
    print(process.stdout.strip())

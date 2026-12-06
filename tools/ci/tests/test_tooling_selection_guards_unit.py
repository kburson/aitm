"""Exercise bound Git reads and product receipt assembly through fake ports."""

import json
import runpy
import subprocess
import sys
from contextlib import nullcontext
from pathlib import Path
from types import SimpleNamespace
from xml.etree import ElementTree

import pytest

from tools.ci import category_sweep as sweep
from tools.ci import path_map, product_shards


@pytest.mark.parametrize(
    ("mode", "message"),
    [
        ("not-readable", "timed out"),
        ("over-limit", "exceeded its limit"),
        ("read-error", "could not complete"),
        ("failed-process", "read failed"),
    ],
)
def test_trusted_git_refuses_incomplete_bounded_reads(monkeypatch, mode, message):
    checkout = Path("/fixture/checkout")
    git = path_map.TrustedGit(checkout, executable=Path("/fixture/trusted-git"))
    killed = []
    process = SimpleNamespace(
        stdout=SimpleNamespace(fileno=lambda: 19),
        poll=lambda: 1 if mode == "failed-process" else None,
        wait=lambda *, timeout: 1,
        kill=lambda: killed.append(True),
    )

    def popen(argv, *, cwd, env, stdin, stdout, stderr):
        assert argv[0] == Path("/fixture/trusted-git") and cwd == checkout
        assert env["GIT_ALLOW_PROTOCOL"] == "" and env["GIT_NO_LAZY_FETCH"] == "1"
        return nullcontext(process)

    def read(fd, size):
        assert fd == 19
        if mode == "read-error":
            raise OSError("controlled read refusal")
        return b"abc" if mode == "over-limit" else b""

    monkeypatch.setattr(
        path_map,
        "subprocess",
        SimpleNamespace(
            Popen=popen,
            DEVNULL=subprocess.DEVNULL,
            PIPE=subprocess.PIPE,
            TimeoutExpired=subprocess.TimeoutExpired,
        ),
    )
    monkeypatch.setattr(
        path_map,
        "read_ready",
        lambda fds, *_: ([] if mode == "not-readable" else fds, [], []),
    )
    monkeypatch.setattr(path_map, "os", SimpleNamespace(read=read))
    with pytest.raises(path_map.TrustedGitError, match=message):
        git._read("ls-files", maximum=2)
    assert killed == ([] if mode == "failed-process" else [True])


def test_trusted_git_requires_system_executable(monkeypatch):
    monkeypatch.setattr(
        path_map, "shutil", SimpleNamespace(which=lambda tool, *, path: None)
    )
    with pytest.raises(path_map.TrustedGitError, match="absolute trusted Git"):
        path_map.TrustedGit(Path("/fixture/checkout"))


@pytest.mark.parametrize(
    ("method", "args", "response", "error"),
    [
        ("tree", ("HEAD",), b"", "exact Git revision"),
        ("head", (), b"forged\n", "invalid object ID"),
        ("entries", ("a" * 40,), b"partial", "incomplete tree entries"),
        (
            "tracked_paths",
            (),
            b"true\nsubdirectory/\n",
            "must be the Git repository root",
        ),
        ("private_commit", ("refs/heads/planning",), b"", "private planning fetch ref"),
    ],
)
def test_trusted_git_rejects_unbound_metadata(
    monkeypatch, method, args, response, error
):
    git = path_map.TrustedGit(
        Path("/fixture/checkout"), executable=Path("/fixture/git")
    )
    monkeypatch.setattr(git, "_read", lambda *argv, **options: response)
    with pytest.raises(path_map.TrustedGitError, match=error):
        getattr(git, method)(*args)


def test_trusted_git_reads_only_the_bound_private_fetch_ref(monkeypatch):
    git = path_map.TrustedGit(
        Path("/fixture/checkout"), executable=Path("/fixture/git")
    )
    private = "refs/aitm/board-fetch/" + "a" * 32

    def read(*argv, maximum):
        assert argv == ("rev-parse", "--verify", private + "^{commit}")
        assert maximum == 4096
        return b"b" * 40 + b"\n"

    monkeypatch.setattr(git, "_read", read)
    assert git.private_commit(private) == "b" * 40


def _path_map_document():
    return {
        "schema": path_map.MAP_SCHEMA,
        "full_prefixes": [],
        "full_names": [],
        "children": {"cli-help": "tools/cli.py"},
        "rules": [{"prefix": "guide.md", "reason": "docs", "tests": []}],
    }


@pytest.mark.parametrize("invalid", ["full_names", "children", "rules"])
def test_malformed_path_map_cannot_narrow_checks(invalid):
    edits = {
        "full_names": "config.toml",
        "children": {},
        "rules": [{"prefix": "guide.md", "reason": "", "tests": ["../outside"]}],
    }
    selection = path_map.select(
        ["guide.md"], _path_map_document() | {invalid: edits[invalid]}
    )
    assert selection["mode"] == "full"
    assert selection["reason"] == "invalid trusted path map"


def test_nonobject_compare_file_cannot_supply_paths():
    assert (
        path_map.paths_from_compare({"files": [{"filename": "guide.md"}, "unexpected"]})
        is None
    )


def test_check_only_candidate_keys_contain_reviewed_base_control_identity():
    def entry(value):
        return {"mode": "100644", "type": "blob", "sha": value * 40}

    base = {
        "guide.md": entry("a"),
        path_map.MAP_PATH: entry("b"),
        path_map.SELECTOR_PATH: entry("c"),
    }
    candidate = base | {"guide.md": entry("d")}
    approved = path_map.select_candidate(
        "e" * 40, 10, base, candidate, _path_map_document()
    )
    rerun = path_map.select_candidate(
        "f" * 40, 10, base, candidate, _path_map_document()
    )
    assert approved["mode"] == "checks"
    assert approved["cache_key"].startswith("pr-10-full-v2-" + "e" * 40)
    assert approved["cache_key"] != rerun["cache_key"]


_ROOT = Path("/fixture/checkout")
_OUTPUT = Path("/fixture/output")
_FIXTURES = Path("/fixture/fixtures")
_TARGET = _ROOT / "tests"
_NODE = "tests/test_fixture.py::test_result"
_RECEIPT = {
    "schema": sweep.PYTEST_SCHEMA,
    "exit_code": 0,
    "collected": [_NODE],
    "deselected": [],
    "reports": [],
    "children": [],
}


@pytest.mark.parametrize(
    "fault", ["none", "collection", "missing-cov", "without-per-shard"]
)
def test_product_shard_requires_exact_collection_and_per_lane_coverage(
    monkeypatch, fault
):
    monkeypatch.setattr(Path, "resolve", lambda selected: selected)
    monkeypatch.setattr(
        sweep,
        "read_catalog",
        lambda path, platform: {
            _NODE: "fast-unit",
            "elsewhere/test_other.py::test_excluded": "fast-unit",
        },
    )
    receipt_paths = {}
    writes = {}
    raw = Path("/fixture/data/.coverage.raw")

    class Runtime:
        def __init__(self, root, *, observer):
            assert root == _ROOT and observer == "pytest_evidence"

        def collect(self, targets, output, *, options):
            assert targets == (_TARGET,)
            receipt = _RECEIPT | {"exit_code": 1} if fault == "collection" else _RECEIPT
            receipt_paths[output] = receipt

        def run(self, targets, output, *, environment, options):
            assert targets == () and options.coverage is True
            assert options.workers == 1 and options.junit_prefix == "fast-unit"
            assert options.fixtures == _FIXTURES / "0"
            assert writes[options.selection_file] == str(_ROOT / _NODE) + "\n"
            reports = [
                {"nodeid": _NODE, "when": phase, "outcome": "passed", "wasxfail": False}
                for phase in ("setup", "call", "teardown")
            ]
            receipt_paths[output] = _RECEIPT | {"reports": reports}
            receipt_paths[output.with_name("pytest-gw0.json")] = {"reports": reports}

    class Filesystem:
        def __init__(self):
            self.raw_files = iter([set(), {raw} if fault == "none" else set()])

        def prepare(self, observer, evidence, fixtures):
            assert (observer, evidence, fixtures) == (
                _OUTPUT / "observer",
                _OUTPUT / "evidence",
                _FIXTURES,
            )

        def make_lane(self, folder):
            assert folder == _OUTPUT / "observer/fast-unit"

        def write_selection(self, path, selection):
            writes[path] = selection

        def coverage_files(self, folder, pattern):
            assert pattern == ".coverage.*"
            return next(self.raw_files)

        def read_junit(self, path):
            assert path.name == "product-fast-unit.xml"
            result = ElementTree.Element("testsuites")
            ElementTree.SubElement(result, "testsuite", {"name": "fixture"})
            return result

        def write_junit(self, path, suites):
            assert path.name == "product-junit.xml"
            assert [suite.attrib for suite in suites] == [{"name": "fixture"}]

        def write_receipt(self, path, body):
            writes[path] = json.loads(body)

    class Coverage:
        def write_report(self, raw_files, data, report):
            assert raw_files == [raw]
            assert data == _OUTPUT / "observer/.coverage-fast-unit"
            assert report == _OUTPUT / "evidence/product-coverage-fast-unit.json"
            receipt_paths[report] = {
                "totals": {"covered_lines": 52, "covered_branches": 17}
            }

    monkeypatch.setattr(product_shards, "PytestRuntime", Runtime)
    monkeypatch.setattr(
        product_shards, "reconcile_workers", lambda path, workers: receipt_paths[path]
    )
    monkeypatch.setattr(
        product_shards,
        "os",
        SimpleNamespace(environ={"COVERAGE_FILE": "/fixture/data/.coverage"}),
    )
    monkeypatch.setattr(sweep, "read", lambda path: receipt_paths[path])
    monkeypatch.setattr(product_shards, "monotonic", lambda: 1)

    def run():
        product_shards.run(
            _OUTPUT,
            _ROOT,
            _FIXTURES,
            (_TARGET,),
            1,
            coverage=True,
            label="fixture",
            shard_coverage=fault != "without-per-shard",
            coverage_runtime=Coverage(),
            filesystem=Filesystem(),
        )

    if fault in {"collection", "missing-cov"}:
        detail = (
            "inconsistent product collection"
            if fault == "collection"
            else "missing raw"
        )
        with pytest.raises(sweep.Refusal, match=detail):
            run()
        assert _OUTPUT / "evidence/product-shards.json" not in writes
        return
    run()
    aggregate = writes[_OUTPUT / "evidence/product-shards.json"]
    expected = [
        {
            "category": "fast-unit",
            "tests": 1,
            "passed": 1,
            "skipped": 0,
            "seconds": 0,
            "worker_tests": [1],
            "covered_lines": 52,
            "covered_branches": 17,
        }
    ]
    if fault == "without-per-shard":
        del expected[0]["covered_lines"], expected[0]["covered_branches"]
    assert aggregate["selection"] == "fixture" and aggregate["shards"] == expected


@pytest.mark.parametrize(
    ("args", "message"),
    [
        (["--workers", "0"], "--workers must be positive"),
        (["--shard-coverage"], "--shard-coverage requires --coverage"),
    ],
)
def test_product_shard_cli_refuses_invalid_run_policy(
    monkeypatch, capsys, args, message
):
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "product_shards",
            "--root",
            str(_ROOT),
            "--output",
            str(_OUTPUT),
            "--fixtures",
            str(_FIXTURES),
            "--label",
            "fixture",
            str(_TARGET),
            *args,
        ],
    )
    monkeypatch.delitem(sys.modules, "tools.ci.product_shards")
    with pytest.raises(SystemExit) as error:
        runpy.run_module("tools.ci.product_shards", run_name="__main__")
    assert error.value.code == 2 and message in capsys.readouterr().err

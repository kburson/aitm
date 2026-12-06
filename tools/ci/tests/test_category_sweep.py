import json
import os
import signal
import sys
from contextlib import nullcontext
from pathlib import Path
from subprocess import CalledProcessError
from types import SimpleNamespace
from unittest.mock import Mock, call
from xml.etree import ElementTree

import pytest

from tools.ci import category_sweep as sweep
from tools.ci import coverage_runtime, product_shards
from tools.ci.category_worker_runtime import NativeWorkerSupervisor, WorkerInvocation

UNIT = "packages/aitm-usage/tests/test_fixture.py::test_unit"
SYSTEM = "packages/aitm-usage/tests/test_fixture.py::test_system"


def test_partition_preserves_collection_order_and_empty_categories():
    lanes = sweep.assign(
        {"product": [SYSTEM, UNIT]}, {UNIT: "fast-unit", SYSTEM: "systems-integration"}
    )
    assert lanes == {
        "fast-unit": {"product": [UNIT]},
        "slow-unit": {},
        "local-integration": {},
        "systems-integration": {"product": [SYSTEM]},
    }


def test_inventory_drift_or_duplicate_refuses():
    for inventory in ([UNIT], [UNIT, SYSTEM, UNIT], [UNIT, SYSTEM, "extra"]):
        with pytest.raises(sweep.Refusal):
            sweep.assign(
                {"product": inventory},
                {UNIT: "fast-unit", SYSTEM: "systems-integration"},
            )


def test_product_shards_assign_exact_selection_and_keep_cli_separate():
    cli = "tools/ci/tests/test_cli_evidence.py::test_usage_console_help"
    catalog = {
        UNIT: "fast-unit",
        SYSTEM: "local-integration",
        cli: "systems-integration",
    }
    assert product_shards.partition([SYSTEM, cli, UNIT], catalog) == {
        "fast-unit": [UNIT],
        "local-integration": [SYSTEM],
        "systems-integration": [cli],
    }
    assert product_shards.partition([UNIT], {UNIT: "fast-unit"}) == {
        "fast-unit": [UNIT]
    }
    for collected in ([UNIT], [UNIT, SYSTEM, cli, UNIT], [UNIT, SYSTEM, "extra"]):
        with pytest.raises(sweep.Refusal, match="product collection"):
            product_shards.partition(collected, catalog)


def test_product_shard_receipt_preserves_phases_and_child_proofs():
    collection = [SYSTEM, UNIT]
    lanes = {"fast-unit": [UNIT], "systems-integration": [SYSTEM]}
    unit = stock()
    system = stock(SYSTEM)
    system["children"] = [{"label": "cli-help", "pid": 434, "returncode": 0}]
    combined = product_shards.merge_receipts(
        collection, lanes, {"fast-unit": unit, "systems-integration": system}
    )
    assert combined["collected"] == collection
    assert combined["reports"] == unit["reports"] + system["reports"]
    assert combined["children"] == system["children"]
    with pytest.raises(sweep.Refusal, match="shard receipts"):
        product_shards.merge_receipts(collection, lanes, {"fast-unit": unit})
    with pytest.raises(sweep.Refusal, match="systems-integration"):
        product_shards.merge_receipts(
            collection, lanes, {"fast-unit": unit, "systems-integration": unit}
        )


def test_product_uses_typed_pytest_and_keeps_exact_shard_receipts(
    tmp_path, monkeypatch
):
    out, fixtures = tmp_path / "out", tmp_path / "fixtures"
    (tmp_path / sweep.CATALOG).parent.mkdir(parents=True)
    (tmp_path / sweep.CATALOG).write_text(
        "nodeid\tcategory\tdarwin\tlinux\n"
        f"{UNIT}\tfast-unit\tyes\tyes\n"
        f"{SYSTEM}\tsystems-integration\tyes\tyes\n"
    )
    targets = [str(tmp_path / "packages/aitm-usage/tests")]
    collected = [SYSTEM, UNIT]
    launched = []
    coverage_calls = []
    writes = {}
    junit_suites = {}
    prefix = tmp_path / ".product"
    monkeypatch.setenv("COVERAGE_FILE", str(prefix))
    expected_counts = {
        "fast-unit": {"covered_lines": 2, "covered_branches": 1},
        "systems-integration": {"covered_lines": 4, "covered_branches": 2},
    }

    class Coverage:
        def write_report(self, raw_files, data_file, report):
            lane = report.stem.removeprefix("product-coverage-")
            assert raw_files == [tmp_path / f".product.{lane}"]
            assert data_file == out / "observer" / f".coverage-{lane}"
            assert report == out / "evidence" / f"product-coverage-{lane}.json"
            report.write_bytes(
                sweep.encoded(
                    {"totals": {**expected_counts[lane], "num_statements": 6}}
                )
            )
            coverage_calls.append(lane)

    class ShardFilesystem(product_shards.ProductShardFilesystem):
        def prepare(self, observer, evidence, fixture_root):
            for folder in (observer, evidence, fixture_root):
                folder.mkdir(parents=True, exist_ok=True)

        def make_lane(self, folder):
            folder.mkdir()

        def write_selection(self, path, contents):
            writes[path] = contents

        def coverage_files(self, folder, pattern):
            assert folder == tmp_path and pattern == ".product.*"
            return {tmp_path / ".product.prior"} | {
                tmp_path / f".product.{lane}" for lane in launched
            }

        def read_junit(self, path):
            suites = ElementTree.Element("testsuites")
            ElementTree.SubElement(suites, "testsuite", name=path.stem)
            return suites

        def write_junit(self, path, suites):
            junit_suites[path] = [suite.attrib["name"] for suite in suites]

        def write_receipt(self, path, contents):
            writes[path] = contents

    class Runtime:
        def __init__(self, root, *, observer):
            assert root == tmp_path and observer == "pytest_evidence"

        def collect(self, selected, receipt, *, options):
            assert selected == targets and options.workers == 0
            receipt.write_bytes(
                sweep.encoded(stock() | {"collected": collected, "reports": []})
            )

        def run(self, selected, receipt, *, environment, options):
            assert selected == () and options.workers == 2
            assert options.coverage
            lane = receipt.parent.name
            node = UNIT if lane == "fast-unit" else SYSTEM
            assert writes[options.selection_file] == f"{tmp_path / node}\n"
            assert options.junit_prefix == lane and options.durations == 15
            assert options.junit == out / "evidence" / f"product-{lane}.xml"
            assert options.fixtures == fixtures / str(len(launched))
            assert ("AITM_CI_SLOW_INTEGRATION_REPORT" in environment) == (
                node == SYSTEM
            )
            observed = stock(node)
            for filename, document in (
                ("pytest.json", observed | {"collected": []}),
                ("pytest-gw0.json", observed),
                ("pytest-gw1.json", observed | {"reports": []}),
            ):
                receipt.with_name(filename).write_bytes(sweep.encoded(document))
            launched.append(lane)

    monkeypatch.setattr(product_shards, "PytestRuntime", Runtime)
    product_shards.run(
        out,
        tmp_path,
        fixtures,
        targets,
        2,
        coverage=True,
        label="fixture",
        shard_coverage=True,
        coverage_runtime=Coverage(),
        filesystem=ShardFilesystem(),
    )
    assert launched == ["fast-unit", "systems-integration"]
    combined = json.loads(writes[out / "evidence/pytest.json"])
    assert combined["collected"] == collected
    assert combined["reports"] == stock(UNIT)["reports"] + stock(SYSTEM)["reports"]
    assert coverage_calls == launched
    assert junit_suites == {
        out / "evidence/product-junit.xml": [
            "product-fast-unit",
            "product-systems-integration",
        ]
    }
    for shard in json.loads(writes[out / "evidence/product-shards.json"])["shards"]:
        assert {key: shard[key] for key in ("covered_lines", "covered_branches")} == (
            expected_counts[shard["category"]]
        )
        assert "num_statements" not in shard


def test_coverage_runtime_binds_exact_arguments_and_stops_after_combine_failure(
    tmp_path, monkeypatch
):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("COVERAGE_FILE", "ambient data")
    monkeypatch.setenv("COVERAGE_RCFILE", "ambient config")
    runtime = coverage_runtime.CoverageRuntime(tmp_path / "selected Python")
    raw_files = [Path("raw b"), Path("raw a")]
    data_file, report = Path("shard data"), Path("report file")
    prefix = [str(runtime.executable), "-m", "coverage"]
    combine = [*prefix, "combine", "--quiet", "--keep", "raw b", "raw a"]
    emit = [*prefix, "json", "--quiet", "-o", str(report)]
    failure = CalledProcessError(7, combine)
    calls = []
    fail = False

    def run(argv, *, env, check):
        assert Path.cwd() == tmp_path
        assert env == dict(os.environ, COVERAGE_FILE=str(data_file))
        assert check is True
        calls.append(argv)
        if fail:
            raise failure

    monkeypatch.setattr(coverage_runtime, "subprocess", SimpleNamespace(run=run))
    runtime.write_report(raw_files, data_file, report)
    assert calls == [combine, emit]
    calls.clear()
    fail = True
    with pytest.raises(CalledProcessError) as error:
        runtime.write_report(raw_files, data_file, report)
    assert error.value is failure
    assert calls == [combine]


def test_product_shard_coverage_keeps_originals_and_excludes_other_shards(
    tmp_path, monkeypatch
):
    from coverage import CoverageData

    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("COVERAGE_RCFILE", raising=False)
    source = tmp_path / "example_module.py"
    source.write_text("if __name__:\n    a = 1\nelse:\n    a = 2\n", encoding="utf-8")
    first, other = tmp_path / ".product.first", tmp_path / ".product.other"
    for path, line in ((first, 2), (other, 4)):
        data = CoverageData(basename=str(path))
        data.add_arcs({str(source): {(-1, 1), (1, line), (line, -1)}})
        data.write()

    originals = (first.read_bytes(), other.read_bytes())
    report = tmp_path / "unit.json"
    coverage_runtime.CoverageRuntime().write_report([first], tmp_path / ".unit", report)
    result = sweep.read(report)
    assert result["totals"]["covered_lines"] == 2
    assert result["totals"]["covered_branches"] == 1
    assert result["files"]["example_module.py"]["executed_lines"] == [1, 2]
    assert (first.read_bytes(), other.read_bytes()) == originals


@pytest.mark.parametrize("host", ["linux", "darwin"])
def test_workspace_uses_private_platform_roots(tmp_path, monkeypatch, host):
    monkeypatch.setattr(sweep, "sys", SimpleNamespace(platform=host))
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.delenv("UV_PYTHON_INSTALL_DIR", raising=False)
    monkeypatch.delenv("UV_MANAGED_PYTHON", raising=False)
    source = {"commit": "commit", "tree": "tree"}
    monkeypatch.setattr(sweep, "identity", lambda _: source)
    scratch_filesystem = Mock(wraps=sweep.scratch_filesystem)
    monkeypatch.setattr(sweep, "scratch_filesystem", scratch_filesystem)
    operations = []

    class CheckoutGit:
        def clone(self, repository, target):
            operations.append(("clone", repository, target))
            target.mkdir(parents=True)

        def detached_checkout(self, repository, commit):
            operations.append(("detached_checkout", repository, commit))

        def objects_directory(self, repository):
            operations.append(("objects_directory", repository))
            return tmp_path

        def is_unshallow(self, repository):
            operations.append(("is_unshallow", repository))
            return True

        def object_kind(self, repository, revision):
            operations.append(("object_kind", repository, revision))
            return "commit"

    monkeypatch.setattr(sweep, "checkout_git", CheckoutGit())

    def sync(root, project, python, *, environment):
        assert (root, project, python) == (
            target,
            Path("packages/aitm-usage"),
            "3.13.9",
        )
        for variable in ("TMPDIR", "TMP", "TEMP"):
            assert environment[variable] == str(short_scratch / "collect")
        assert environment["UV_CACHE_DIR"] == str(target.parent / "fixtures" / "uv")
        if host == "linux":
            managed_python = Path(environment["UV_PYTHON_INSTALL_DIR"])
            assert managed_python == scratch / "python"
            assert managed_python.stat().st_mode & 0o777 == 0o700
            assert environment["UV_MANAGED_PYTHON"] == "1"
        else:
            assert "UV_PYTHON_INSTALL_DIR" not in environment
            assert "UV_MANAGED_PYTHON" not in environment

    runtime = Mock()
    runtime.sync_locked_workspace.side_effect = sync
    monkeypatch.setattr(sweep, "workspace_uv", runtime)
    with sweep.isolated_roots() as (scratch, short_scratch):
        parent = (
            Path("/var/tmp")
            if host == "linux"
            else tmp_path / ".cache/aitm-category-sweep"
        )
        assert scratch.parent == parent.resolve()
        assert scratch.stat().st_mode & 0o777 == 0o700
        assert short_scratch.parent == Path("/tmp").resolve()
        target = scratch / "collect" / "nested" / "checkout"
        sweep.workspace(
            tmp_path, target, source, short_scratch / "collect", scratch=scratch
        )
        assert runtime.sync_locked_workspace.call_count == 1
        assert operations == [
            ("clone", tmp_path, target),
            ("detached_checkout", target, "commit"),
            ("objects_directory", target),
            ("is_unshallow", target),
            ("object_kind", target, sweep.HISTORICAL_PIN),
        ]
        assert scratch_filesystem.temporary_directory.call_args_list == [
            call(prefix="as-", parent=parent),
            call(prefix="at-", parent=Path("/tmp")),
        ]
        expected_directories = [call(scratch / "python")] if host == "linux" else []
        for lane in ("collect", "serial", *sweep.CATEGORIES):
            expected_directories.extend(
                (call(scratch / lane), call(short_scratch / lane))
            )
        expected_directories.append(call(target.parent / "fixtures"))
        assert scratch_filesystem.create.call_args_list == expected_directories
        if host == "linux":
            scratch_filesystem.prepare_cache_root.assert_not_called()
        else:
            scratch_filesystem.prepare_cache_root.assert_called_once_with(parent)
    assert not scratch.exists() and not short_scratch.exists()


def stock(node=UNIT, *, outcome="passed", exit_code=0):
    return {
        "schema": "aitm.pytest-evidence/v1",
        "exit_code": exit_code,
        "collected": [node],
        "deselected": [],
        "reports": [
            {
                "nodeid": node,
                "when": phase,
                "outcome": outcome if phase == "call" else "passed",
                "wasxfail": False,
                "skip_reason": None,
            }
            for phase in ("setup", "call", "teardown")
        ],
        "children": [],
    }


def test_failed_and_missing_pytest_reports_refuse():
    with pytest.raises(sweep.Refusal):
        sweep.validate(stock(outcome="failed", exit_code=1), [UNIT], "darwin")
    evidence = stock()
    evidence["reports"].pop()
    with pytest.raises(sweep.Refusal):
        sweep.validate(evidence, [UNIT], "darwin")


def test_unexpected_skip_refuses_even_with_pytest_exit_zero():
    receipt = stock()
    receipt["reports"][1].update(outcome="skipped", skip_reason="some reason")
    with pytest.raises(sweep.Refusal, match="skip"):
        sweep.validate(receipt, [UNIT], "darwin")


def test_reconciliation_requires_exact_worker_and_run_binding(tmp_path, monkeypatch):
    plan = {
        "schema": "aitm.category-sweep-plan/v1",
        "source": {"commit": "source", "tree": "tree"},
        "run": "this-run",
        "host": "darwin",
        "lanes": {"fast-unit": {"product": [UNIT]}},
    }
    receipts = tmp_path / "fast-unit"
    product = receipts / "product.json"
    seal = receipts / "worker.json"
    files = {product: sweep.encoded(stock())}
    directories = {"fast-unit", "unexpected"}

    class ReceiptFilesystem(sweep.CategoryReceiptFilesystem):
        def read(self, path):
            return files[path]

        def write(self, path, contents):
            files[path] = contents

        def worker_directories(self, output):
            assert output == tmp_path
            return directories

        def has_seal(self, path):
            return path in files

    monkeypatch.setattr(sweep, "receipt_filesystem", ReceiptFilesystem())
    with pytest.raises(sweep.Refusal, match="unexpected worker output"):
        sweep.verify(plan, tmp_path, require_children=False)
    directories.remove("unexpected")
    with pytest.raises(sweep.Refusal, match="missing worker seal"):
        sweep.verify(plan, tmp_path, require_children=False)
    files[seal] = sweep.encoded(
        {"run": "previous-run", "source": plan["source"], "lane": "fast-unit"}
    )
    with pytest.raises(sweep.Refusal, match="stale or incomplete worker seal"):
        sweep.verify(plan, tmp_path, require_children=False)
    sweep.seal(plan, "fast-unit", receipts)
    assert sweep.verify(plan, tmp_path, require_children=False)["tested"] == 1
    files[product] = sweep.encoded(stock(SYSTEM))
    with pytest.raises(sweep.Refusal, match="receipt digest mismatch"):
        sweep.verify(plan, tmp_path, require_children=False)


def test_category_sweep_routes_nonempty_workers_through_selected_supervisor(
    tmp_path, monkeypatch
):
    repository = tmp_path / "repo"
    output = tmp_path / "output"
    output.mkdir()
    scratch = tmp_path / "scratch"
    short_scratch = tmp_path / "short"
    source = {"commit": "commit", "tree": "tree"}
    monkeypatch.setattr(sweep, "identity", lambda _: source)
    monkeypatch.setattr(
        sweep, "isolated_roots", lambda: nullcontext((scratch, short_scratch))
    )
    monkeypatch.setattr(sweep, "read_catalog", lambda *_: {UNIT: "fast-unit"})
    monkeypatch.setattr(sweep, "collect_profiles", lambda *_: {"product": [UNIT]})
    monkeypatch.setattr(sweep, "environment", lambda: {"FIXTURE": "worker"})
    writes = {}
    selected_fs = Mock()

    def write(path, contents):
        writes[path] = contents

    selected_fs.write.side_effect = write
    selected_fs.write_selection.side_effect = write
    monkeypatch.setattr(sweep, "receipt_filesystem", selected_fs)
    fixtures = scratch / "fixtures"
    monkeypatch.setattr(sweep, "workspace", lambda *_, **__: ({}, fixtures))
    seal = Mock()
    monkeypatch.setattr(sweep, "seal", seal)

    def run_profile(checkout, temp, env, receipts, profile, selection):
        assert checkout == scratch / "fast-unit" / "checkout"
        assert temp == fixtures and env == {}
        assert receipts == output / "fast-unit" and profile == "product"
        assert selection == "@" + str(receipts / "product.ids")
        assert writes[receipts / "product.ids"] == UNIT + "\n"

    monkeypatch.setattr(sweep, "pytest_profile", run_profile)

    class FakeSupervisor:
        def run(self, workers, *, cwd, environment):
            assert cwd == repository
            assert environment == {"FIXTURE": "worker"}
            (worker,) = workers
            assert worker.log == output / "fast-unit.log"
            assert worker.arguments == (
                "-m",
                "tools.ci.category_sweep",
                "worker",
                str(repository),
                str(scratch),
                str(short_scratch),
                str(output),
                "fast-unit",
            )
            plan = json.loads(writes[output / "plan.json"])
            assert plan["source"] == source
            assert plan["lanes"] == {
                "fast-unit": {"product": [UNIT]},
                "slow-unit": {},
                "local-integration": {},
                "systems-integration": {},
            }
            sweep.run_worker(
                repository,
                scratch,
                short_scratch,
                output / "fast-unit",
                plan,
                "fast-unit",
            )
            seal.assert_called_once_with(plan, "fast-unit", output / "fast-unit")
            return (worker.log,)

    with pytest.raises(sweep.Refusal, match=r"worker failed; see .*/fast-unit[.]log"):
        sweep.sweep(repository, output, supervisor=FakeSupervisor())


def test_worker_preserves_default_sigint_in_the_service_process(tmp_path):
    log = tmp_path / "signal.log"
    runtime = NativeWorkerSupervisor(sys.executable)
    worker = WorkerInvocation(
        log,
        (
            "-c",
            "import signal; assert signal.getsignal(signal.SIGINT) == signal.default_int_handler",
        ),
    )
    assert runtime.run((worker,), cwd=tmp_path, environment=os.environ.copy()) == ()
    assert signal.getsignal(signal.SIGINT) != signal.SIG_IGN


def test_supervisor_surfaces_real_child_failure(tmp_path):
    runtime = NativeWorkerSupervisor(sys.executable)
    log = tmp_path / "red.log"
    worker = WorkerInvocation(log, ("-c", "raise SystemExit(1)"))
    assert runtime.run((worker,), cwd=tmp_path, environment=dict(os.environ)) == (log,)


def test_unit_floor_counts_both_unit_lanes_at_exact_boundary():
    from tools.ci import unit_test_floor as floor

    counts = floor.count_categories(
        ["fast-unit"] * 22 + ["slow-unit", "local-integration", "systems-integration"]
    )
    assert counts == (23, 2)
    assert floor.meets_floor(*counts)
    assert not floor.meets_floor(22, 3)
    assert not floor.meets_floor(0, 0)


@pytest.mark.parametrize("returncode", [0, 3], ids=["success", "failed-collection"])
def test_unit_floor_reads_only_successful_collection_receipt(
    tmp_path, monkeypatch, returncode
):
    from tools.ci import unit_test_floor as floor

    receipt_filesystem = Mock()
    receipt_filesystem.read.return_value = json.dumps(
        {
            "schema": "aitm.pytest-evidence/v1",
            "exit_code": 0,
            "collected": [UNIT],
            "deselected": [],
            "reports": [],
            "children": [],
        }
    ).encode()
    runtime = Mock()
    runtime.collect.return_value = SimpleNamespace(
        returncode=returncode, stdout="collection diagnostic"
    )
    monkeypatch.setattr(sweep, "receipt_filesystem", receipt_filesystem)
    monkeypatch.setattr(floor, "PytestRuntime", Mock(return_value=runtime))

    if returncode:
        with pytest.raises(sweep.Refusal, match="collection diagnostic"):
            floor.collect(tmp_path, "aitm-usage", [sweep.PROFILES["product"]])
        receipt_filesystem.read.assert_not_called()
    else:
        assert floor.collect(tmp_path, "aitm-usage", [sweep.PROFILES["product"]]) == [
            UNIT
        ]
        receipt_filesystem.read.assert_called_once_with(
            runtime.collect.call_args.args[1]
        )


def test_unit_floor_classifies_exact_core_inventory():
    from tools.ci import unit_test_floor as floor

    unit = "packages/aitm-core/tests/unit/test_sample.py::test_unit"
    integration = "packages/aitm-core/tests/integration/test_sample.py::test_real"
    assert floor.core_categories([unit, integration]) == [
        "fast-unit",
        "local-integration",
    ]
    for inventory in (
        [unit, unit],
        ["packages/aitm-core/tests/test_sample.py::test_unclassified"],
        ["packages/aitm-core/tests/platform/test_sample.py::test_unclassified"],
    ):
        with pytest.raises(sweep.Refusal):
            floor.core_categories(inventory)


def test_unit_floor_checks_usage_catalog_and_explicit_cli_smoke(tmp_path):
    from tools.ci import unit_test_floor as floor

    catalog = tmp_path / "catalog.tsv"
    catalog.write_text(
        "nodeid\tcategory\tdarwin\tlinux\n"
        f"{UNIT}\tslow-unit\tyes\tyes\n"
        f"{floor.CLI_SMOKE}\tsystems-integration\tyes\tyes\n"
        "tools/ci/tests/test_other.py::test_helper\tfast-unit\tyes\tyes\n"
        "packages/aitm-usage/native-tests/test_other.py::test_native\tfast-unit\tyes\tyes\n",
        encoding="utf-8",
    )
    assert floor.usage_categories([UNIT], catalog, "darwin") == ["slow-unit"]
    assert floor.usage_categories([UNIT, floor.CLI_SMOKE], catalog, "linux") == [
        "slow-unit",
        "systems-integration",
    ]
    for inventory in ([UNIT], [UNIT, UNIT], [floor.CLI_SMOKE]):
        with pytest.raises(sweep.Refusal):
            floor.usage_categories(inventory, catalog, "linux")
    catalog.write_text(
        catalog.read_text(encoding="utf-8") + f"{UNIT}\tlocal-integration\tyes\tyes\n",
        encoding="utf-8",
    )
    with pytest.raises(sweep.Refusal, match="invalid catalog entry"):
        floor.usage_categories([UNIT], catalog, "darwin")


def test_unit_floor_refuses_unclassified_category():
    from tools.ci import unit_test_floor as floor

    with pytest.raises(floor.sweep.Refusal, match="unknown category: unclassified"):
        floor.count_categories(["fast-unit", "unclassified"])


def test_unit_floor_cli_reports_core_and_fails_below_limit(monkeypatch, capsys):
    import sys
    from unittest.mock import Mock

    from tools.ci import unit_test_floor as floor

    unit = f"{floor.CORE_TESTS}/unit/test_example.py::test_case"
    integration = f"{floor.CORE_TESTS}/integration/test_boundary.py::test_case"
    collect = Mock(side_effect=[[unit], [unit, integration]])
    monkeypatch.setattr(floor, "collect", collect)
    monkeypatch.setattr(sys, "argv", ["unit_test_floor", "aitm-core"])

    floor.main()
    assert "1 unit, 0 integration, 1 total" in capsys.readouterr().out
    assert collect.call_args.args[1:] == ("aitm-core", [floor.CORE_TESTS])
    with pytest.raises(SystemExit) as refusal:
        floor.main()
    assert refusal.value.code == 1
    report = capsys.readouterr()
    assert "1 unit, 1 integration, 2 total" in report.out
    assert "unit-test floor not met" in report.err


@pytest.mark.parametrize("host", ["darwin", "linux"])
def test_unit_floor_cli_collects_installed_smoke_on_linux_only(
    monkeypatch, capsys, host
):
    from types import SimpleNamespace
    from unittest.mock import Mock

    from tools.ci import unit_test_floor as floor

    nodeids = [
        f"{floor.USAGE_TESTS}/test_example.py::test_{index}" for index in range(12)
    ]
    catalog = dict.fromkeys(nodeids, "fast-unit")
    collection = nodeids.copy()
    expected = [floor.USAGE_TESTS]
    if host == "linux":
        catalog[floor.CLI_SMOKE] = "systems-integration"
        collection.append(floor.CLI_SMOKE)
        expected.append(floor.CLI_TEST)
    monkeypatch.setattr("sys.argv", ["unit_test_floor", "aitm-usage"])
    monkeypatch.setattr(floor, "sys", SimpleNamespace(platform=host))
    monkeypatch.setattr(floor.sweep, "read_catalog", lambda path, host: catalog)
    collect = Mock(return_value=collection)
    monkeypatch.setattr(floor, "collect", collect)

    floor.main()

    assert collect.call_args.args[1:] == ("aitm-usage", expected)
    report = capsys.readouterr().out
    assert ("Installed CLI smoke counted" in report) == (host == "linux")
    assert "12 unit" in report

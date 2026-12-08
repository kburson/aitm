"""Exercise advisory report policy, committed evidence and CLI custody."""

import json
import os
import subprocess
import sys
import tracemalloc
from hashlib import sha1, sha256
from pathlib import Path
from unittest.mock import Mock, call

import pytest
from tia_git_fixture import TiaRepository, guard_processes
from tia_report_cli_fixture import ReportCli, seed_history

from tools.ci import path_map
from tools.ci.tia import snapshot as report_snapshot
from tools.ci.tia import working_tree_report as report

ROOT = Path(__file__).resolve().parents[3]
SOURCE = "packages/aitm-usage/src/aitm_usage/sources/grok_scope_hook.py"
MODULE = "packages/aitm-usage/tests/test_grok_scope_receipts.py"
ANCHOR = "8799c5a445dd4b51d499132e9a314b64796ae918"
SUPERVISOR_ANCHOR = "4ae28dba1493c2171bd8097e58195198c4001a51"
INVENTORY_SHA = "812bc918dd9da7b413786454906d2ec8f486b5624bc8d1deecf9d546928d48e6"
HISTORICAL_SELECTOR_SHA = (
    "39bbbe45018fec922a304ae8fcf50bc452f5f28e2c6acc19870adaa0319c03ed"
)
TOOL_FILES = (
    "tools/ci/tia/working_tree_report.py",
    "tools/ci/tia/working_tree_obligations.json",
    "tools/ci/tests/test_tia_working_tree_report.py",
)


def write(repo, path, data):
    target = repo / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(data)
    return target


def local_blob_id(path):
    data = path.read_bytes()
    return sha1(f"blob {len(data)}\0".encode() + data).hexdigest()


def seed_sandbox(repo, blob_id):
    write(repo, SOURCE, b"LIMIT = 10\n")
    write(repo, MODULE, b"def test_pinned():\n    assert True\n")
    write(repo, "docs/ci.md", b"# Fixtures\n")
    write(repo, "unrelated.txt", b"original\n")
    selector = Path(path_map.__file__).read_bytes()
    write(repo, path_map.SELECTOR_PATH, selector)
    module = {"mode": "100644", "type": "blob", "sha": blob_id(MODULE)}
    rules = {
        "schema": path_map.MAP_SCHEMA,
        "full_names": [],
        "full_prefixes": [],
        "children": {"cli-help": MODULE},
        "rules": [
            {
                "prefix": SOURCE,
                "reason": "Reviewed fixture declaration",
                "tests": [MODULE],
                "consumer_digest": path_map.consumer_digest(
                    {MODULE: module}, SOURCE, []
                ),
            }
        ],
    }
    map_bytes = json.dumps(rules).encode()
    write(repo, path_map.MAP_PATH, map_bytes)
    return map_bytes, selector


def bind_sandbox(monkeypatch, anchor, tree, map_bytes, selector):
    monkeypatch.setattr(report, "_ANCHOR_COMMIT", anchor)
    monkeypatch.setattr(report, "_ANCHOR_TREE", tree)
    monkeypatch.setattr(report, "_MAP_SHA256", sha256(map_bytes).hexdigest())
    monkeypatch.setattr(report, "_SELECTOR_SHA256", sha256(selector).hexdigest())


@pytest.fixture
def sandbox(tmp_path, monkeypatch, request):
    request.addfinalizer(guard_processes())
    repo = tmp_path / "repo"
    repo.mkdir()
    repository = TiaRepository(repo, monkeypatch, git_module=report_snapshot)
    map_bytes, selector = seed_sandbox(repo, lambda name: local_blob_id(repo / name))
    anchor = repository.commit()
    bind_sandbox(monkeypatch, anchor, repository.tree(anchor), map_bytes, selector)
    return repository, anchor


@pytest.fixture
def cli_sandbox(tmp_path, monkeypatch, request):
    cli = ReportCli(
        tmp_path / "repo", tmp_path / "report-state.json", monkeypatch, request
    )
    repo = cli.fixture.root
    map_bytes, selector = seed_sandbox(repo, lambda name: local_blob_id(repo / name))
    anchor = cli.fixture.commit()
    bind_sandbox(monkeypatch, anchor, cli.fixture.tree(anchor), map_bytes, selector)
    return cli, anchor


@pytest.fixture
def historical_cli(tmp_path, monkeypatch, request):
    return ReportCli(
        tmp_path / "target", tmp_path / "report-state.json", monkeypatch, request
    )


def append(repo, suffix, *, path=SOURCE):
    with (repo / path).open("ab") as stream:
        stream.write(suffix)


def unavailable(result, reason):
    assert result == {
        "schema": "aitm.tia-working-tree-report/v1",
        "mode": "unavailable",
        "reason": reason,
        "node_ids": [],
    }


@pytest.mark.parametrize("stage", ["unstaged", "staged", "mixed"])
def test_audited_comment_report_binds_effective_bytes(sandbox, stage):
    repository, base = sandbox
    repo = repository.root
    append(repo, b" \t\n\t# local note\n")
    if stage != "unstaged":
        repository.stage(SOURCE)
    if stage == "mixed":
        append(repo, b"# worktree-only note\n")

    result = report.build_report(repo, base)
    assert result["mode"] == "pinned-mapped-obligations"
    assert (result["base_commit"], result["base_tree"]) == (
        base,
        repository.tree(base),
    )
    assert result["path"] == SOURCE and result["file_mode"] == "100644"
    assert result["content_sha256"] == sha256((repo / SOURCE).read_bytes()).hexdigest()
    assert (
        result["module"] == MODULE
        and result["consumer_reason"] == "Reviewed fixture declaration"
    )
    assert (
        result["candidate_inventory"] == result["impact_completeness"] == "unqualified"
    )
    assert len(result["node_ids"]) == len(set(result["node_ids"])) == 30
    assert result["node_ids"] == sorted(result["node_ids"])
    assert result["inventory_sha256"] == INVENTORY_SHA
    assert result["authority"]["anchor_commit"] == base
    assert result["authority"]["repository"] == "kburson/aitm"


@pytest.mark.parametrize(
    "suffix",
    [
        b"# comment\rpass\n",
        b"# comment\r\n",
        b"# comment\0\n",
        b"# comment\x0c\n",
        b"# comment\x0b\n",
        b"# comment\x7f\n",
        b"# comment\xc3\xa9\n",
        b"# missing newline",
        b"\n\t  \n",
        b"# title\nLIMIT = 11\n",
    ],
)
def test_nonqualifying_suffix_never_reports_ids(sandbox, suffix):
    repository, base = sandbox
    repo = repository.root
    append(repo, suffix)
    unavailable(report.build_report(repo, base), "unsupported-change")


def test_multiline_comment_validation_limits_temporary_memory():
    base = b"LIMIT = 10\n"
    content = base + b"# local note\n\n" * 2048
    tracemalloc.start()
    try:
        assert report._matches_comment_suffix(content, len(base))
        _, peak = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()
    assert peak < 128 * 1024


def test_base_without_lf_refuses_comment_suffix(sandbox, monkeypatch):
    repository, _ = sandbox
    repo = repository.root
    write(repo, SOURCE, b"LIMIT = 10")
    base = repository.commit()
    monkeypatch.setattr(report, "_ANCHOR_COMMIT", base)
    monkeypatch.setattr(report, "_ANCHOR_TREE", repository.tree(base))
    append(repo, b"\n# would append a new line\n")
    unavailable(report.build_report(repo, base), "unsupported-change")


def test_remote_url_does_not_supply_authority_or_change_snapshot(sandbox):
    repository, base = sandbox
    repo = repository.root
    append(repo, b"# working\n")
    initial = report.build_report(repo, base)
    write(
        repo,
        ".git/config",
        b'[remote "origin"]\n    url = https://example.test/other/project.git\n',
    )
    assert report.build_report(repo, base) == initial


@pytest.mark.parametrize(
    "change", ["extra-untracked", "index-only", "rename", "delete", "symlink", "mode"]
)
def test_unqualified_changed_scope_refuses(sandbox, change):
    repository, base = sandbox
    repo = repository.root
    append(repo, b"# working\n")
    if change == "extra-untracked":
        write(repo, "extra.txt", b"new\n")
    elif change == "index-only":
        write(repo, "unrelated.txt", b"staged new value\n")
        repository.stage("unrelated.txt")
        write(repo, "unrelated.txt", b"original\n")
    elif change == "rename":
        (repo / SOURCE).rename(repo / "renamed.py")
    elif change == "delete":
        (repo / SOURCE).unlink()
    elif change == "symlink":
        (repo / SOURCE).unlink()
        (repo / SOURCE).symlink_to(repo / MODULE)
    else:
        (repo / SOURCE).chmod(0o755)
    result = report.build_report(repo, base)
    assert result["mode"] == "unavailable" and not result["node_ids"]
    assert result["reason"] in {"unsupported-change", "snapshot-unavailable"}


def test_baseline_and_clean_refusals(sandbox):
    repository, base = sandbox
    repo = repository.root
    unavailable(report.build_report(repo, "HEAD"), "invalid-arguments")
    unavailable(report.build_report(repo, "0" * 40), "unqualified-base")
    unavailable(report.build_report(repo, base), "no-local-change")
    write(repo, "unrelated.txt", b"new committed value\n")
    unrelated = repository.commit()
    append(repo, b"# working\n")
    unavailable(report.build_report(repo, base), "unqualified-base")
    unavailable(report.build_report(repo, unrelated), "unqualified-base")


def test_report_works_on_qualified_delivery_tree(sandbox):
    repository, anchor = sandbox
    repo = repository.root
    for path in TOOL_FILES:
        write(repo, path, b"# Fixture file; candidate tooling stays unread\n")
    append(repo, b"\nQualified additions.\n", path="docs/ci.md")
    base = repository.commit()
    append(repo, b"# working\n")
    result = report.build_report(repo, base)
    assert result["mode"] == "pinned-mapped-obligations"
    assert result["base_commit"] == base
    assert result["authority"]["anchor_commit"] == anchor
    append(repo, b"# Unadmitted current change\n", path=TOOL_FILES[0])
    unavailable(report.build_report(repo, base), "unsupported-change")


def test_drift_refuses_after_initial_snapshot(sandbox, monkeypatch):
    repository, base = sandbox
    repo = repository.root
    append(repo, b"# working\n")
    resolve = report.resolve

    def change_after_resolve(*args):
        result = resolve(*args)
        append(repo, b"# callback drift\n")
        return result

    monkeypatch.setattr(report, "resolve", change_after_resolve)
    unavailable(report.build_report(repo, base), "snapshot-drift")


def test_inventory_and_selector_custody(sandbox, monkeypatch, tmp_path):
    repository, base = sandbox
    repo = repository.root
    append(repo, b"# working\n")
    selected = report.WorkingTreeReportFilesystem()
    filesystem = Mock(wraps=selected)
    monkeypatch.setattr(report, "_FILESYSTEM", filesystem)
    selector = Path(path_map.__file__)

    fixture = tmp_path / "exact-bytes"
    payload = b"exact\x00\xff\r\n"
    fixture.write_bytes(payload)
    assert selected.read(fixture) == payload
    assert report.build_report(repo, base)["mode"] == "pinned-mapped-obligations"
    assert filesystem.read.call_args_list == [
        call(selector),
        call(report._INVENTORY_PATH),
    ]

    malformed = tmp_path / "invalid-inventory.json"
    malformed.write_bytes(b'["unexpected"]\r\n')
    with monkeypatch.context() as context:
        context.setattr(report, "_INVENTORY_PATH", malformed)
        context.setattr(
            report, "_INVENTORY_SHA256", sha256(malformed.read_bytes()).hexdigest()
        )
        filesystem.reset_mock()
        unavailable(report.build_report(repo, base), "inventory-unavailable")
        assert filesystem.read.call_args_list == [call(selector), call(malformed)]

    filesystem.reset_mock()
    filesystem.read.return_value = selector.read_bytes() + b"\n"
    unavailable(report.build_report(repo, base), "selector-unavailable")
    filesystem.read.assert_called_once_with(selector)

    filesystem.reset_mock()
    monkeypatch.setattr(report, "_SELECTOR_SHA256", "0" * 64)
    unavailable(report.build_report(repo, base), "selector-unavailable")
    filesystem.read.assert_not_called()


def run_cli(*args, tracing=False, cwd=ROOT):
    flags = ["-X", "importtime"] if tracing else []
    return subprocess.run(
        [
            sys.executable,
            "-B",
            "-E",
            "-s",
            *flags,
            "-m",
            "tools.ci.tia.working_tree_report",
            *args,
        ],
        cwd=cwd,
        env=os.environ | {"PYTHONPATH": "/unqualified-pythonpath"},
        capture_output=True,
        text=True,
        check=False,
    )


@pytest.mark.parametrize(
    "args", [(), ("--repo", "."), ("--base", "HEAD"), ("--unknown",)]
)
def test_usage_errors_are_structured(args):
    child = run_cli(*args)
    assert child.returncode == 2
    unavailable(json.loads(child.stdout), "invalid-arguments")


def assert_report_imports(trace):
    modules = {
        line.rsplit("|", 1)[-1].strip()
        for line in trace.stderr.splitlines()
        if line.startswith("import time:")
    }
    assert "tools.ci.tia.snapshot" in modules
    for name in ("pytest", "aitm_usage", "path_map", "tools.ci.tia.local"):
        assert not any(
            module == name or module.startswith(name + ".") for module in modules
        )


def test_exact_cli_has_no_public_fixture_seam(cli_sandbox):
    cli, base = cli_sandbox
    repo = cli.fixture.root
    args = ["--repo", str(repo), "--base", base]
    child = cli.run(*args)
    assert child.returncode == 2
    unavailable(json.loads(child.stdout), "snapshot-unavailable")

    trace = cli.run(*args, tracing=True)
    assert trace.returncode == 2
    assert_report_imports(trace)


def test_help_is_human_readable():
    child = run_cli("--help")
    assert child.returncode == 0
    assert "--repo CHECKOUT" in child.stdout


def test_cli_startup_leaves_a_fresh_tooling_checkout_unchanged(tmp_path):
    for path in (
        "tools/ci/path_map.py",
        "tools/ci/tia/filesystem.py",
        "tools/ci/tia/snapshot.py",
        "tools/ci/tia/working_tree_report.py",
    ):
        write(tmp_path, path, (ROOT / path).read_bytes())
    before = {path.relative_to(tmp_path) for path in tmp_path.rglob("*")}

    child = run_cli("--help", cwd=tmp_path)

    assert child.returncode == 0
    assert {path.relative_to(tmp_path) for path in tmp_path.rglob("*")} == before


def test_exact_cli_on_production_anchor(historical_cli):
    fixture = historical_cli.fixture
    target = fixture.root
    seed_history(fixture, (ANCHOR, SUPERVISOR_ANCHOR), ANCHOR)
    reader = report_snapshot.GitReader(target, "local")
    args = ["--repo", str(target), "--base", ANCHOR]
    bad_base = historical_cli.run("--repo", str(target), "--base", "0" * 40)
    assert bad_base.returncode == 2
    unavailable(json.loads(bad_base.stdout), "unqualified-base")
    initial = historical_cli.run(*args)
    assert initial.returncode == 2
    unavailable(json.loads(initial.stdout), "no-local-change")

    append(target, b"\n# Scratch-only local selection probe for #352.\n")
    before = reader.run("status", "--porcelain").decode().strip()
    body = (target / SOURCE).read_bytes()
    if (
        sha256(Path(path_map.__file__).read_bytes()).hexdigest()
        != HISTORICAL_SELECTOR_SHA
    ):
        child = historical_cli.run(*args)
        assert child.returncode == 2
        unavailable(json.loads(child.stdout), "selector-unavailable")
    child = historical_cli.run(*args, historical_selector=HISTORICAL_SELECTOR_SHA)
    assert child.returncode == 0, child.stderr
    result = json.loads(child.stdout)
    assert result["mode"] == "pinned-mapped-obligations"
    assert result["inventory_sha256"] == INVENTORY_SHA
    assert len(result["node_ids"]) == 30
    assert all(node.startswith(MODULE + "::") for node in result["node_ids"])
    assert result["authority"]["anchor_commit"] == ANCHOR
    trace = historical_cli.run(
        *args, tracing=True, historical_selector=HISTORICAL_SELECTOR_SHA
    )
    assert trace.returncode == 0 and json.loads(trace.stdout) == result
    assert_report_imports(trace)
    assert reader.run("rev-parse", "--verify", "HEAD").decode().strip() == ANCHOR
    assert (
        reader.run("status", "--porcelain").decode().strip() == before == f"M {SOURCE}"
    )
    assert (target / SOURCE).read_bytes() == body


def test_exact_cli_qualifies_post_supervisor_anchor(historical_cli):
    fixture = historical_cli.fixture
    target = fixture.root
    anchor = SUPERVISOR_ANCHOR
    seed_history(fixture, (ANCHOR, SUPERVISOR_ANCHOR), anchor)

    append(target, b"\n# Requalification probe.\n")
    child = historical_cli.run(
        "--repo",
        str(target),
        "--base",
        anchor,
        historical_selector=HISTORICAL_SELECTOR_SHA,
    )
    assert child.returncode == 0, child.stdout
    result = json.loads(child.stdout)
    assert result["authority"]["anchor_commit"] == anchor
    assert result["authority"]["consumer_sha256"] == (
        "709aa6dce1bd3f25d169b8cbde4af009275cfe226e9a752c0260ea8e58e8560f"
    )
    assert len(result["node_ids"]) == (38 if sys.platform == "linux" else 36)
    assert all(node.startswith(MODULE + "::") for node in result["node_ids"])

    write(target, "unrelated.txt", b"Not part of the qualified release.\n")
    fixture.stage("unrelated.txt")
    fixture.head = fixture.commit_tree(
        fixture.write_tree(), (anchor,), "Unrelated committed path"
    )
    child = historical_cli.run("--repo", str(target), "--base", fixture.head)
    assert child.returncode == 2
    unavailable(json.loads(child.stdout), "unqualified-base")


def test_probe_delivery_shape_preserves_pinned_advisory_admission():
    from tools.ci.tia.snapshot import Change, Entry

    new_files = {
        b"tools/ci/tia/probe.py",
        b"tools/ci/tests/test_tia_probe.py",
        b"tools/ci/tests/test_tia_probe_snapshots.py",
    }
    changes = [
        Change("A", None, Entry(path, "100644", "0" * 40))
        for path in sorted(report._CURRENT_ADDITIONS | new_files)
    ]
    changes.extend(
        Change("M", Entry(path, "100644", "0" * 40), Entry(path, "100644", "1" * 40))
        for path in sorted(
            report._PORTABLE_MODIFICATIONS | {b"tools/ci/tia/selection.py"}
        )
    )
    assert report._delivery_tree(changes, current=True)
    assert not report._delivery_tree(changes[:-1], current=True)
    extra = Change("A", None, Entry(b"unrelated.py", "100644", "0" * 40))
    assert not report._delivery_tree([*changes, extra], current=True)

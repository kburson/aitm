"""Exact-input advisory CLI controls using seeded Git responses."""

import json
import subprocess
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, call

import pytest
from tia_git_fixture import TiaRepository, guard_processes

from tools.ci.tia import local, probe, snapshot


@pytest.fixture
def git_checkout(tmp_path, monkeypatch, request):
    request.addfinalizer(guard_processes())
    repo = tmp_path / "repo"
    repo.mkdir()
    fixture = TiaRepository(repo, monkeypatch, git_module=snapshot)
    source = repo / "example.py"
    source.write_text("VALUE = 1\n")
    return fixture, source, fixture.commit()


def argv(repo, base, kind):
    return ["--repo", str(repo), "--parent", base, "--input", kind]


@pytest.mark.parametrize("kind, extra", [("pr", []), ("head", ["--pr-head", "0" * 40])])
def test_ambiguous_input_options_are_unavailable(git_checkout, capsys, kind, extra):
    fixture, _, base = git_checkout
    repo = fixture.root
    assert probe.main(argv(repo, base, kind) + extra) == 2
    plan = json.loads(capsys.readouterr().out)["plan"]
    assert plan["mode"] == "unavailable"
    assert plan["selected"] == []


def test_cli_reports_exact_index_identity(git_checkout, monkeypatch, capsys):
    fixture, source, base = git_checkout
    repo = fixture.root
    source.write_text("VALUE = 2\n")
    fixture.stage("example.py")
    source.write_text("VALUE = 3\n")
    (repo / "untracked.py").touch()

    def inspect(before, after, private, *, inspected_checkout):
        assert inspected_checkout == repo.resolve()
        assert not private.is_relative_to(inspected_checkout)
        assert after.read_content(b"example.py") == b"VALUE = 2\n"
        assert [entry.path for entry in after.entries] == [b"example.py"]
        return {
            "mode": "selected",
            "selected": [],
            "snapshot": local._snapshot_data(before, after),
        }, None

    monkeypatch.setattr(probe, "_capabilities", lambda _: None)
    monkeypatch.setattr(probe, "_plan", inspect)
    assert probe.main(argv(repo, base, "index")) == 0
    result = json.loads(capsys.readouterr().out)
    assert result["schema"] == "aitm.tia-advisory-probe/v1"
    assert result["provenance"] == "local_advisory"
    identity = result["plan"]["snapshot"]
    assert identity["input"] == "index"
    assert identity["base"] == base
    assert len(identity["endpoint"]["index_digest"]) == 64


def test_endpoint_drift_discards_the_planned_assignment(
    git_checkout, monkeypatch, capsys
):
    fixture, _, base = git_checkout
    repo = fixture.root

    def move_head(*args, **kwargs):
        fixture.commit("moved")
        return {"mode": "selected", "selected": [{"nodeid": "discard-me"}]}, None

    monkeypatch.setattr(probe, "_capabilities", lambda _: None)
    monkeypatch.setattr(probe, "_plan", move_head)
    assert probe.main(argv(repo, base, "head")) == 2
    plan = json.loads(capsys.readouterr().out)["plan"]
    assert plan["mode"] == "unavailable"
    assert plan["selected"] == []
    assert "snapshot-drift" in plan["reasons"][0]


def test_missing_candidate_inventory_never_returns_a_list(
    git_checkout, monkeypatch, capsys
):
    fixture, _, base = git_checkout
    repo = fixture.root

    def refuse(*args, **kwargs):
        raise local.Refusal("fixture inventory absent")

    monkeypatch.setattr(probe, "_capabilities", lambda _: None)
    monkeypatch.setattr(local, "_collect", refuse)
    assert probe.main(argv(repo, base, "head")) == 2
    plan = json.loads(capsys.readouterr().out)["plan"]
    assert plan["mode"] == "unavailable"
    assert plan["selected"] == []
    assert "candidate-inventory" in plan["reasons"][0]


def test_probe_worker_uses_private_temporary_directories(tmp_path, monkeypatch):
    import os

    inspected = tmp_path / "inspected"
    inspected.mkdir()
    keys = ("TMPDIR", "TMP", "TEMP")
    for key in keys:
        monkeypatch.setenv(key, str(inspected))

    def freeze(snapshot, root):
        observer = SimpleNamespace(path=os.fsencode(local._OBSERVER), mode="100644")
        return local._FILESYSTEM.freeze(
            SimpleNamespace(entries=(observer,), read_content=lambda path: b""), root
        )

    runtime_dir = tmp_path / "runtime"

    def cache_directory(source, *, environment):
        assert source == runtime_dir / "source"
        assert all(environment[key] == str(runtime_dir) for key in keys)
        return subprocess.CompletedProcess([], 0, os.fsencode(inspected) + b"\n", b"")

    def prepare_locked(source, project, python, *, environment):
        assert project == source / "packages/aitm-usage" and python == "3.13.9"
        assert environment["UV_CACHE_DIR"] == str(runtime_dir / "uv-cache")
        assert environment["UV_PROJECT_ENVIRONMENT"] == str(runtime_dir / "venv")
        assert environment["UV_PYTHON_DOWNLOADS"] == "never"
        return subprocess.CompletedProcess([], 0, b"", b"")

    def run_snapshot(self, targets, receipt, *, fixtures, collect, environment):
        task = runtime_dir / "collect-/product-cli"
        assert self.cwd == runtime_dir / "source"
        assert self.executable == runtime_dir / "venv/bin/python"
        assert (targets, receipt, fixtures, collect) == (
            ("product",),
            task / "receipt.json",
            task / "fixtures",
            True,
        )
        assert all(environment[key] == str(task / "temp") for key in keys)
        assert "AITM_CI_CHILD_EVIDENCE" not in environment
        return subprocess.CompletedProcess([], 0, b"", b"")

    uv = SimpleNamespace(cache_directory=cache_directory, prepare_locked=prepare_locked)
    monkeypatch.setattr(local.UvRuntime, "installed", lambda: uv)
    monkeypatch.setattr(local.PytestRuntime, "run_snapshot", run_snapshot)
    monkeypatch.setattr(local, "_freeze", freeze)
    monkeypatch.setattr(local._Runtime, "verify", lambda self: None)
    runtime = local._prepare(
        object(), tmp_path / "runtime", inspected_checkout=inspected
    )
    runtime.pytest("product-cli", ("product",), collect=True)


def test_tia_uv_operations_keep_selected_program_and_locked_project(
    monkeypatch, tmp_path
):
    executable = Path("/fixture/tools/uv")
    source = tmp_path / "frozen source"
    project = source / "packages/aitm-usage"
    env = {"UV_PROJECT_ENVIRONMENT": str(tmp_path / "venv")}
    cache = subprocess.CompletedProcess([], 0, b"/fixture/cache\n", b"")
    failure = subprocess.CompletedProcess([], 6, b"", b"fixture error")
    launched = Mock(side_effect=[cache, failure])
    monkeypatch.setattr(subprocess, "run", launched)
    selected = local.UvRuntime(executable)

    assert selected.cache_directory(source, environment=env) is cache
    assert (
        selected.prepare_locked(source, project, "3.13.9", environment=env) is failure
    )
    assert launched.call_args_list == [
        call(
            [str(executable), "cache", "dir", "--no-config"],
            cwd=source,
            env=env,
            capture_output=True,
            check=False,
        ),
        call(
            [
                str(executable),
                "sync",
                "--no-config",
                "--locked",
                "--python",
                "3.13.9",
                "--project",
                str(project),
            ],
            cwd=source,
            env=env,
            capture_output=True,
            check=False,
        ),
    ]


def test_workspace_uv_uses_child_path_and_inherits_output_on_failure(tmp_path, capfd):
    root = tmp_path.resolve() / "checkout"
    tools = root / "selected tools"
    tools.mkdir(parents=True)
    executable = tools / "uv"
    executable.write_text(
        "#!/bin/sh\n"
        'printf "%s\\n" "$PWD" "$UV_PROJECT_ENVIRONMENT" "$@"\n'
        'printf "%s\\n" "$WORKSPACE_DIAGNOSTIC" >&2\n'
        "exit 7\n"
    )
    executable.chmod(0o700)
    project = Path("relative/project with spaces")
    environment = {
        "PATH": tools.name,
        "UV_PROJECT_ENVIRONMENT": "fixture venv",
        "WORKSPACE_DIAGNOSTIC": "native uv diagnostic",
    }

    with pytest.raises(subprocess.CalledProcessError) as failure:
        local.UvRuntime().sync_locked_workspace(
            root, project, "3.13.9", environment=environment
        )

    assert failure.value.returncode == 7
    assert failure.value.stdout is None and failure.value.stderr is None
    output = capfd.readouterr()
    assert output.out.splitlines() == [
        str(root),
        "fixture venv",
        "sync",
        "--locked",
        "--python",
        "3.13.9",
        "--project",
        str(project),
    ]
    assert output.err == "native uv diagnostic\n"

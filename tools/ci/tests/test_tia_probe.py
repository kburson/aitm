"""Exact-input advisory CLI controls using seeded Git responses."""

import json
import subprocess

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
    from types import SimpleNamespace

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

    def capture(args, *, cwd, env):
        if list(args[1:3]) == ["cache", "dir"]:
            return subprocess.CompletedProcess(
                args, 0, os.fsencode(inspected) + b"\n", b""
            )
        if "-m" in args:
            for key in keys:
                assert env[key] == str(tmp_path / "runtime/collect-/product-cli/temp")
        return subprocess.CompletedProcess(args, 0, b"", b"")

    monkeypatch.setattr(local, "_freeze", freeze)
    monkeypatch.setattr(local, "_capture", capture)
    monkeypatch.setattr(local._Runtime, "verify", lambda self: None)
    runtime = local._prepare(
        object(), tmp_path / "runtime", inspected_checkout=inspected
    )
    runtime.pytest("product-cli", ("product",), collect=True)

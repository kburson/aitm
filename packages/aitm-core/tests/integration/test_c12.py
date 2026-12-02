"""Exercise the installed initialization, doctor and real Git hook contract."""

import json
import os
import subprocess
import sys
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace

from typer.testing import CliRunner

from aitm_core.cli import doctor as doctor_cli
from aitm_core.cli import setup
from aitm_core.cli.app import build_cli
from aitm_core.providers.githost import ProtectResult
from aitm_core.services import ServicePorts
from aitm_core.setup import init as bootstrap
from aitm_core.setup.doctor import doctor
from aitm_core.setup.init import _readiness
from tests.integration.test_c11 import policy_inputs as policy_inputs
from tests.support.c07 import DEFAULT
from tests.support.c11 import RECORDS
from tests.support.hook_chain import PROCESS_EVENTS, HookRepository


def test_hook_chain(policy_inputs, tmp_path, monkeypatch, request):
    root = tmp_path / "repository"
    hook_dir = root / "custom hooks"
    repo = HookRepository(root, hook_dir)
    hook_dir.mkdir()
    foreign = (
        b'#!/bin/sh\nprintf "foreign:%s\n" "$1" >&2\n'
        b'IFS= read -r update\nprintf "%s\n" "$update" > "$AITM_TEST_HOOK_INPUT"\n'
        b"exit 17\n"
    )
    original = hook_dir / "pre-push"
    original.write_bytes(foreign)
    original.chmod(0o755)
    (root / ".gitignore").write_bytes(b"keep-this\n.aitm/\n")

    def repository(path, ref):
        assert path.resolve() == root
        assert ref in {
            RECORDS,
            "refs/heads/aitm-bootstrap-probe",
            "refs/heads/aitm-doctor-probe",
        }
        return repo.at_ref(ref)

    for module in (setup, doctor_cli, bootstrap):
        monkeypatch.setattr(module, "Repository", repository)

    def cli(*arguments):
        with monkeypatch.context() as patch:
            patch.chdir(root)
            result = CliRunner().invoke(build_cli(), ["--json", *arguments])
        if not result.stdout:
            raise AssertionError(result.output) from result.exception
        return result.exit_code, json.loads(result.stdout)

    child = tmp_path / "child"
    child.mkdir()
    (child / "sitecustomize.py").write_text(
        "import os, traceback\n"
        "try:\n"
        "    from tests.support.hook_chain import install_child\n"
        "    install_child()\n"
        "except BaseException:\n"
        "    traceback.print_exc()\n"
        "    os._exit(97)\n"
    )
    facts = child / "facts.json"
    received = child / "received"
    pythonpath = os.pathsep.join((str(child), str(Path(__file__).resolve().parents[2])))
    env = dict(
        os.environ,
        PYTHONPATH=pythonpath,
        AITM_TEST_HOOK_FACTS=str(facts),
        AITM_TEST_HOOK_INPUT=str(received),
    )
    allowed = None
    active = True

    def guard(event, body):
        if active and event in PROCESS_EVENTS:
            if (
                event == "subprocess.Popen"
                and allowed is not None
                and (body[0], tuple(body[1]), body[2]) == allowed
            ):
                return
            raise AssertionError(f"Unexpected process in hook-chain fixture: {event}")

    def deactivate():
        nonlocal active
        active = False

    sys.addaudithook(guard)
    request.addfinalizer(deactivate)

    def hook(selected, name, *arguments, data=None):
        nonlocal allowed
        facts.write_text(json.dumps(selected.child_facts()))
        received.unlink(missing_ok=True)
        executable = str(hook_dir / name)
        argv = (executable, *arguments)
        allowed = executable, argv, str(selected.root)
        try:
            return subprocess.run(
                argv,
                cwd=str(selected.root),
                input=data,
                env=env,
                capture_output=True,
                check=False,
            )
        finally:
            allowed = None

    args = (
        "--local",
        "--default-branch",
        "trunk",
        "--planning-branch",
        "project/records",
    )
    _, prepared = cli("init", *args, *policy_inputs)
    assert prepared["publication"] == "pending", prepared
    assert (root / ".gitignore").read_bytes() == b"keep-this\n.aitm/\n/.aitm/\n"
    assert "git add -- .gitignore" in prepared["evidence"]
    repo.land("Land ignore independently", ".gitignore")
    _, resumed = cli("init")
    assert "git add -- .gitignore" not in resumed["evidence"], resumed
    repo.land("Land bootstrap", ".aitm.toml", "aitm-workflow.toml")
    _, ready = cli("init")
    assert ready["local"] == "completed", ready
    assert "init_hooks" not in ready["pending"], ready
    assert any("force pushes" in line for line in ready["evidence"]), ready
    assert (hook_dir / ".pre-push.aitm-original").read_bytes() == foreign
    assert all(
        os.access(hook_dir / name, os.X_OK)
        for name in ("pre-commit", "pre-merge-commit", "pre-push")
    )
    assert repo._git("rev-parse", "--path-format=absolute", "--git-path", "hooks") == (
        os.fsencode(hook_dir) + b"\n"
    )

    repo.switch(RECORDS)
    _, checked_out = cli("doctor")
    assert "checkout" in checked_out["pending"]
    blocked = hook(repo, "pre-commit")
    assert blocked.returncode == 1
    assert b"planning ref" in blocked.stderr
    review_ref = "refs/heads/review-ref"
    repo.refs[review_ref] = repo.refs[RECORDS]
    repo.switch(review_ref)
    assert hook(repo, "pre-commit").returncode == 0
    repo.land("Review branch commit")
    good = repo.refs[RECORDS]
    code = repo.refs[DEFAULT]
    zero = "0" * len(good)

    def push_hook(revision, target):
        data = f"{review_ref} {revision} {target} {zero}\n".encode()
        result = hook(repo, "pre-push", "origin", "fixture", data=data)
        if result.returncode == 17:
            assert received.read_bytes() == data
        else:
            assert not received.exists()
        return result

    refused = push_hook(code, RECORDS)
    assert refused.returncode and refused.returncode != 17
    assert b"foreign:" not in refused.stderr
    chained = push_hook(good, RECORDS)
    assert chained.returncode == 17
    assert b"foreign:origin" in chained.stderr
    assert push_hook(code, "refs/heads/review-ref").returncode == 17
    before = (hook_dir / "pre-push").read_bytes()
    _, rerun = cli("init")
    assert rerun["local"] == "completed", rerun
    assert (hook_dir / "pre-push").read_bytes() == before
    assert push_hook(good, RECORDS).returncode == 17

    _, report = cli("doctor")
    assert report["local"] == "completed", report
    assert any("unanchored .aitm/" in line for line in report["evidence"]), report

    repo.switch(DEFAULT)
    (root / ".gitignore").write_bytes(b"keep-this\n.aitm/\n")
    _, upgraded = cli("init")
    assert upgraded["local"] == "completed", upgraded
    assert (root / ".gitignore").read_bytes() == b"keep-this\n.aitm/\n/.aitm/\n"

    installation, _ = bootstrap._active_installation(repo.at_ref(RECORDS))
    missing_probe = doctor(installation, ServicePorts(lane_selection=None))
    assert "lane-probe" in missing_probe.pending
    hosted = replace(
        installation,
        store=installation.store.model_copy(update={"planning_remote": "origin"}),
    )

    def protect(target, rules):
        return ProtectResult(
            target=target,
            rules=rules,
            status="manual",
            instructions=("Disable force pushes on the planning ref.",),
            settings_url="https://fixture.invalid/settings/branches",
        )

    _readiness(
        hosted, ServicePorts(init_git_host=SimpleNamespace(protect_branch=protect))
    )
    manual = doctor(hosted)
    assert "protection" in manual.pending
    assert "https://fixture.invalid/settings/branches" in manual.evidence
    assert any("manual" in line for line in manual.evidence)

    unrelated = HookRepository(tmp_path / "unrelated", hook_dir)
    unrelated.refs["refs/heads/main"] = unrelated.refs[DEFAULT]
    unrelated.switch("refs/heads/main")
    assert not (unrelated.state / "installation.json").exists()
    assert hook(unrelated, "pre-commit").returncode == 0
    unrelated.land("Same configured hooks directory")

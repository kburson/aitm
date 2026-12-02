"""Qualify isolated locked provisioning and the installed offline prepare route."""

import sys
from dataclasses import replace
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from json import dumps, loads
from pathlib import Path
from shutil import which
from subprocess import run
from sys import executable
from threading import Thread
from zipfile import ZipFile

import pytest
from typer.testing import CliRunner

from aitm_core.cli import test_prepare
from aitm_core.cli.app import build_cli
from aitm_core.models.binding import Binding, StoryRef
from aitm_core.services import preflight_policy
from aitm_core.setup import init
from aitm_core.setup.journal import state_directory
from aitm_core.store.workspace import Workspace
from aitm_core.verification import provision as provision_module
from aitm_core.verification.capture import capture_inputs
from aitm_core.verification.provision import provision, validate_environment
from tests.integration.test_c08 import (
    CODE_REMOTE,
    PLANNING_REMOTE,
    configured_settings,
    git,
)
from tests.support.c07 import DEFAULT, PLANNING, WORKFLOW, WORKFLOW_BYTES, installation
from tests.support.c34 import CapturedRepository


@pytest.fixture
def wheel_origin(tmp_path):
    wheels = tmp_path / "http-wheel"
    wheels.mkdir()
    wheel = wheels / "fixture_dep-1.0.0-py3-none-any.whl"
    info = "fixture_dep-1.0.0.dist-info"
    with ZipFile(wheel, "w") as archive:
        archive.writestr("fixture_dep.py", "VALUE = 41\n")
        archive.writestr(
            f"{info}/METADATA",
            "Metadata-Version: 2.1\nName: fixture-dep\nVersion: 1.0.0\n",
        )
        archive.writestr(
            f"{info}/WHEEL",
            "Wheel-Version: 1.0\nRoot-Is-Purelib: true\nTag: py3-none-any\n",
        )
        archive.writestr(
            f"{info}/RECORD",
            f"fixture_dep.py,,\n{info}/METADATA,,\n{info}/WHEEL,,\n{info}/RECORD,,\n",
        )
    hits = []

    class Handler(SimpleHTTPRequestHandler):
        def log_message(self, _format, *_arguments):
            pass

        def do_GET(self):
            hits.append(self.path)
            super().do_GET()

    server = ThreadingHTTPServer(
        ("127.0.0.1", 0), partial(Handler, directory=str(wheels))
    )
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield server, f"http://127.0.0.1:{server.server_port}/{wheel.name}", hits
    finally:
        if thread.is_alive():
            server.shutdown()
        server.server_close()
        thread.join()


def captured_project(root, tmp_path, wheel_url):
    project = root / "pyproject.toml"
    project.write_text(f"""[project]
name = "capture-fixture"
version = "1.0.0"
requires-python = ">=3.13"
dependencies = ["fixture-dep @ {wheel_url}"]
""")
    locked = run(
        (
            "uv",
            "lock",
            "--no-index",
            "--no-python-downloads",
            "--cache-dir",
            str(tmp_path / "test-uv-cache"),
            "--python",
            executable,
        ),
        cwd=root,
        capture_output=True,
        text=True,
        check=False,
    )
    assert locked.returncode == 0, locked.stderr
    git(root, "add", "pyproject.toml", "uv.lock")
    git(
        root,
        "commit",
        "-qm",
        "Capture a dependency locked to the fixture wheel endpoint",
    )


def seed_capture_authority(root, *, declared=()):
    repo = CapturedRepository(root)
    genesis = repo.genesis.revision
    settings = configured_settings(genesis)
    if declared:
        settings = settings.replace("inputs = []", f"inputs = {dumps(declared)}")
    code = repo.create_commit(
        repo.tip_at(DEFAULT),
        {".aitm.toml": settings.encode(), WORKFLOW: WORKFLOW_BYTES},
        "Captured verification policy",
    )
    repo.refs[DEFAULT] = code.revision
    repo.anchor_remote(CODE_REMOTE, DEFAULT)
    repo.anchor_remote(PLANNING_REMOTE, PLANNING)
    repo.head = "refs/heads/verification"
    repo.refs[repo.head] = repo.parents[code.revision]
    repo.checkouts[repo.root] = repo.head
    current = installation(repo, genesis)
    anchor = replace(
        current,
        store=current.store.model_copy(update={"planning_remote": PLANNING_REMOTE}),
        code_remote=CODE_REMOTE,
        code_remote_ref=DEFAULT,
    )
    init._record_installation(anchor, code.revision)
    baseline = repo.tip()
    source = repo.tip_at(repo.head)
    binding = Binding(
        identity="c34-provisioning",
        generation=1,
        anchor=anchor.store,
        scope=StoryRef(story=16),
        purpose="implementation",
        session="writer",
        attempt="c34-attempt",
        branch=repo.head,
        worktree=str(repo.root),
        git_directory=str(repo.common),
        planning={"commit": baseline.revision, "tree": baseline.tree},
        source={"commit": source.revision, "tree": source.tree},
        paths=(),
    )
    Workspace(anchor).persist(binding)
    return anchor, binding


@pytest.fixture
def provision_authority(tmp_path, monkeypatch):
    anchor, binding = seed_capture_authority(tmp_path / "worktree")
    repo = anchor.repository

    def repository(path, ref):
        assert path == repo.root and ref in {PLANNING, "refs/heads/aitm-prepare-probe"}
        return repo

    monkeypatch.setattr(init, "Repository", repository)
    monkeypatch.setattr(test_prepare, "Repository", repository)
    monkeypatch.chdir(repo.root)
    return anchor, binding


@pytest.fixture
def prepare_processes(tmp_path):
    selected = which("uv")
    assert selected is not None
    uv = str(Path(selected).resolve(strict=True))
    lock = (
        uv,
        "--no-config",
        "lock",
        "--no-index",
        "--no-python-downloads",
        "--cache-dir",
        str(tmp_path / "test-uv-cache"),
        "--python",
        executable,
    )
    sync = (
        uv,
        "--no-config",
        "sync",
        "--locked",
        "--no-build",
        "--no-install-workspace",
        "--no-editable",
        "--no-python-downloads",
        "--link-mode",
        "copy",
        "--python",
        str(Path(executable).resolve()),
    )
    interpreters = set()
    active = True

    def guard(event, args):
        if not active:
            return
        if event == "subprocess.Popen":
            binary, argv, cwd, env = args
            argv = tuple(argv)
            if argv == lock:
                assert binary == uv and Path(cwd) == tmp_path / "worktree"
            elif argv in (sync, (*sync, "--offline")):
                assert binary == uv
                exported = Path(cwd)
                assert exported.name == "source"
                assert exported.parent.name.startswith("aitm-capture-")
                assert env is not None and env["HOME"] == env["TMPDIR"]
                assert not Path(env["TMPDIR"]).is_relative_to(exported)
            elif binary in interpreters:
                assert argv == (
                    binary,
                    "-I",
                    "-B",
                    "-c",
                    "import fixture_dep; assert fixture_dep.VALUE == 41",
                )
            else:
                assert binary == uv and argv == (uv, "--version") and cwd is None, argv
        elif event in {
            "os.exec",
            "os.fork",
            "os.forkpty",
            "os.posix_spawn",
            "os.spawn",
            "os.system",
        }:
            raise AssertionError(f"Unexpected C34 process event: {event}")

    sys.addaudithook(guard)
    try:
        yield lock, interpreters
    finally:
        active = False


def test_provision_policy(
    prepare_processes, provision_authority, tmp_path, monkeypatch, wheel_origin
):
    installation, binding = provision_authority
    repo = installation.repository
    root = repo.root
    server, wheel_url, hits = wheel_origin
    lock, interpreters = prepare_processes
    project = root / "pyproject.toml"
    project.write_text(f"""[project]
name = "capture-fixture"
version = "1.0.0"
requires-python = ">=3.13"
dependencies = ["fixture-dep @ {wheel_url}"]
""")
    locked = run(lock, cwd=root, capture_output=True, text=True, check=False)
    assert locked.returncode == 0, locked.stderr
    lockfile = root / "uv.lock"
    repo.land_source(
        {"pyproject.toml": project.read_bytes(), "uv.lock": lockfile.read_bytes()}
    )
    assert preflight_policy(installation).policy is not None
    planning = repo.tip()
    new_shared = repo.publish(
        PLANNING_REMOTE, PLANNING, {".aitm/README.md": b"Concurrent planning bytes.\n"}
    )
    arguments = (
        "test",
        "prepare",
        "16",
        "--binding",
        binding.identity,
        "--generation",
        str(binding.generation),
        "--session",
        binding.session,
    )

    def cli(exit_code, *args):
        result = CliRunner().invoke(build_cli(), ["--json", *args])
        assert result.exit_code == exit_code, (result.stdout, result.exception)
        return loads(result.stdout)

    denied = cli(5, *arguments)
    assert denied["local"] == "unavailable", denied
    assert any("aitm test prepare 16" in item for item in denied["evidence"])
    assert repo.tip() == planning and new_shared != planning.revision
    assert repo.remotes[repo.routes[PLANNING_REMOTE]][PLANNING] == new_shared
    receipts = state_directory(repo) / "verification" / "environments"
    assert not list(receipts.glob("*.json"))

    allow = configured_settings(repo.genesis.revision).replace(
        'prepare_network = "deny"', 'prepare_network = "allow"'
    )
    allow_revision = repo.publish(CODE_REMOTE, DEFAULT, {".aitm.toml": allow.encode()})
    policy = preflight_policy(installation).policy
    assert policy is not None and policy.config.test.prepare_network == "allow"
    assert policy.revision == allow_revision
    planning = repo.tip()
    assert planning.revision == new_shared
    inputs = capture_inputs(installation, binding, policy, parent=tmp_path)
    offline = cli(5, *arguments, "--offline")
    assert offline["local"] == "unavailable", offline
    assert any("--offline" in item for item in offline["evidence"])

    def interrupted(_tools, _inputs, environment, _scratch, *, offline):
        assert not offline
        environment.mkdir()
        (environment / "partial.txt").write_text("Incomplete install")
        raise OSError("Interrupted fixture installer")

    with monkeypatch.context() as patch:
        patch.setattr(provision_module, "_sync", interrupted)
        result = provision(installation, binding, policy, inputs)
    assert result.status == "unavailable" and result.prepared is None
    assert not list(receipts.glob("*.json"))

    atomic = provision_module._atomic_write

    def fail_environment(path, value):
        if path.parent.name == "environments":
            raise OSError("Interrupted environment receipt publication")
        return atomic(path, value)

    with monkeypatch.context() as patch:
        patch.setattr(provision_module, "_atomic_write", fail_environment)
        result = provision(installation, binding, policy, inputs)
    assert result.status == "unavailable" and result.prepared is None
    assert not list(receipts.glob("*.json"))
    assert not list((receipts.parent / "installer").glob("*.json"))

    downloads = len(hits)
    result = provision(installation, binding, policy, inputs)
    assert result.status == "ready", result
    assert len(hits) > downloads
    server.shutdown()
    server.server_close()
    prepared = result.prepared
    assert prepared is not None
    interpreter = str(prepared.directory / "bin/python")
    interpreters.add(interpreter)
    installed = run(
        (
            interpreter,
            "-I",
            "-B",
            "-c",
            "import fixture_dep; assert fixture_dep.VALUE == 41",
        ),
        capture_output=True,
        text=True,
        check=False,
    )
    assert installed.returncode == 0, installed.stderr
    assert not (root / ".venv").exists()
    assert (
        validate_environment(installation, binding, policy, inputs, prepared).status
        == "ready"
    )
    offline_hits = len(hits)
    offline = cli(0, *arguments, "--offline")
    assert offline["local"] == "completed", offline
    assert loads(offline["evidence"][0])["identity"] == prepared.receipt.identity.digest
    assert len(hits) == offline_hits
    assert len(list(receipts.glob("*.json"))) == 1 and repo.tip() == planning

    tools = provision_module._tools()
    changed_tools = tools.model_copy(update={"installer_digest": "f" * 64})
    with monkeypatch.context() as patch:
        patch.setattr(
            provision_module,
            "_tools",
            lambda: changed_tools,
        )
        assert (
            validate_environment(installation, binding, policy, inputs, prepared).status
            == "stale"
        )

    previous_cache = provision_module._cached
    with monkeypatch.context() as patch:

        def changes_during_readback(cache, identity):
            prepared = previous_cache(cache, identity)
            patch.setattr(provision_module, "_tools", lambda: changed_tools)
            return prepared

        patch.setattr(provision_module, "_cached", changes_during_readback)
        assert (
            provision(installation, binding, policy, inputs, offline=True).status
            == "unavailable"
        )

    dependency = next(prepared.directory.rglob("fixture_dep.py"))
    dependency.chmod(0o644)
    dependency.write_text("VALUE = 99\n")
    dependency.chmod(0o444)
    assert (
        validate_environment(installation, binding, policy, inputs, prepared).status
        == "stale"
    )
    deny_revision = repo.publish(
        CODE_REMOTE,
        DEFAULT,
        {".aitm.toml": configured_settings(repo.genesis.revision).encode()},
    )
    deny_policy = preflight_policy(installation).policy
    assert deny_policy is not None and deny_policy.config.test.prepare_network == "deny"
    assert deny_policy.revision == deny_revision
    assert (
        validate_environment(installation, binding, policy, inputs, prepared).status
        == "stale"
    )
    deny_inputs = capture_inputs(installation, binding, deny_policy, parent=tmp_path)
    copied = provision(installation, binding, deny_policy, deny_inputs, offline=True)
    assert copied.status == "ready", copied
    assert (
        copied.prepared is not None and copied.prepared.directory != prepared.directory
    )
    assert copied.prepared.receipt.identity.policy_digest == deny_policy.source.digest
    installer = next(
        (state_directory(repo) / "verification" / "installer").glob("*.json")
    )
    installer.write_text("{}")
    copied_dependency = next(copied.prepared.directory.rglob("fixture_dep.py"))
    copied_dependency.chmod(0o644)
    copied_dependency.write_text("VALUE = 99\n")
    copied_dependency.chmod(0o444)
    assert (
        provision(installation, binding, deny_policy, deny_inputs, offline=True).status
        == "unavailable"
    )

    lockfile.write_bytes(lockfile.read_bytes() + b"\n# new lock\n")
    repo.land_source({"uv.lock": lockfile.read_bytes()})
    assert (
        validate_environment(
            installation, binding, deny_policy, deny_inputs, copied.prepared
        ).status
        == "stale"
    )
    assert repo.tip() == planning
    assert len(hits) == offline_hits

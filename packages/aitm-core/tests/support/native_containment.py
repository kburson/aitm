"""Share seeded authority and real tool checks across native containment cases."""

import os
import sys
from json import loads
from pathlib import Path
from shutil import which
from subprocess import run
from types import SimpleNamespace

import pytest
from typer.testing import CliRunner

from aitm_core.cli import setup
from aitm_core.cli.app import build_cli
from aitm_core.services import preflight_policy
from aitm_core.setup import doctor, init
from aitm_core.store.validation import validate_history
from tests.support.c07 import DEFAULT
from tests.support.c11 import BootstrapRepository


def cli(root, *arguments):
    with pytest.MonkeyPatch.context() as patch:
        patch.chdir(root)
        result = CliRunner().invoke(build_cli(), ["--json", *arguments])
    if not result.stdout:
        raise AssertionError(result.output) from result.exception
    return loads(result.stdout)


def use_contained_policy(captured_authority):
    root, repo, request, install_tree, settings, policy = captured_authority
    contained = settings.replace(
        'assurance = "captured-export"', 'assurance = "contained"'
    ).replace('prepare_network = "deny"', 'prepare_network = "allow"')
    admitted = policy("2" * 40, contained)
    assert admitted.config.test.assurance == "contained"
    args = (
        str(request.story),
        "--binding",
        request.binding,
        "--generation",
        str(request.generation),
        "--session",
        request.session,
    )
    return SimpleNamespace(root=root, repo=repo, install_tree=install_tree, args=args)


def stage_captured_source(authority, lock, wheel_url, script):
    root = authority.root
    project = root / "pyproject.toml"
    project.write_text(f"""[project]
name = "capture-fixture"
version = "1.0.0"
requires-python = ">=3.13"
dependencies = ["fixture-dep @ {wheel_url}"]
""")
    result = run(lock, cwd=root, capture_output=True, text=True, check=False)
    assert result.returncode == 0, result.stderr
    verify = root / "verify.py"
    verify.write_text(script)
    return authority.install_tree(
        authority.repo.branch,
        "d" * 40,
        {file.name: file.read_bytes() for file in (project, root / "uv.lock", verify)},
    )


def qualify_bootstrap(root, policy_inputs, evidence, monkeypatch):
    repo = BootstrapRepository(root)
    ignored = root / ".gitignore"
    ignored.write_bytes(b"/.aitm/\n")
    before = repo.tip_at(DEFAULT)
    seeded = repo.create_commit(before, {ignored.name: ignored.read_bytes()}, "Ignore")
    repo.refs[DEFAULT] = seeded.revision
    capture_repository = init.Repository
    capture_preflight = doctor.preflight_policy
    capture_history = doctor.validate_history

    views = {}

    def repository(path, ref):
        if path != root:
            return capture_repository(path, ref)
        if ref not in views:
            views[ref] = repo.at_ref(ref)
        return views[ref]

    def preflight(anchor, **options):
        checker = (
            preflight_policy if anchor.repository.root == root else capture_preflight
        )
        return checker(anchor, **options)

    def history(store, revision, *, repository):
        checker = validate_history if repository.root == root else capture_history
        return checker(store, revision, repository=repository)

    with monkeypatch.context() as patch:
        patch.setattr(setup, "Repository", repository)
        patch.setattr(init, "Repository", repository)
        patch.setattr(doctor, "preflight_policy", preflight)
        patch.setattr(doctor, "validate_history", history)
        proposed = cli(
            root, "init", "--local", "--default-branch", "trunk", *policy_inputs
        )
        assert proposed["publication"] == "pending", proposed["evidence"]
        repo.land_policy()
        ready = cli(root, "init", "--local")
        assert ready["local"] == "completed", ready["evidence"]

        config = root / ".aitm.toml"
        original = config.read_bytes()
        contained = original.replace(
            b'assurance = "captured-export"', b'assurance = "contained"'
        )
        assert contained != original
        config.write_bytes(contained)
        repo.land_policy()
        initialized = cli(root, "init", "--local")
        assert initialized["local"] == "completed", initialized["evidence"]
        assert any(evidence in row for row in initialized["evidence"])


@pytest.fixture
def native_processes(tmp_path):
    selected = which("uv")
    assert selected is not None
    uv = str(Path(selected).resolve(strict=True))
    python = str(Path(sys.executable).resolve(strict=True))
    native = "/usr/bin/sandbox-exec" if sys.platform == "darwin" else "/usr/bin/bwrap"
    lock = (
        uv,
        "--no-config",
        "lock",
        "--no-index",
        "--no-python-downloads",
        "--cache-dir",
        str(tmp_path / "lock-cache"),
        "--python",
        sys.executable,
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
        python,
    )
    checks = []
    active = True

    def guard(event, args):
        if not active:
            return
        if event == "subprocess.Popen":
            binary, arguments, cwd, env = args
            binary = os.fsdecode(binary)
            argv = tuple(map(os.fsdecode, arguments))
            if argv == lock:
                assert binary == uv and Path(cwd) == tmp_path / "worktree"
            elif argv == sync:
                assert binary == uv and Path(cwd).name == "source"
                assert Path(cwd).parent.name.startswith("aitm-capture-")
                assert env is not None and env["HOME"] == env["TMPDIR"]
            elif binary == native:
                assert argv[0] == native and env is not None
                assert env["HOME"] == env["TMPDIR"]
                if sys.platform == "darwin":
                    assert argv[1] == "-p" and argv[2].startswith("(version 1)")
                    command = argv[3:]
                else:
                    assert argv[1] == "--unshare-user"
                    assert argv[argv.index("--chdir") + 1] == os.fsdecode(cwd)
                    command = argv[argv.index("--") + 1 :]
                if command[0] == python:
                    assert command[1:3] == ("-B", "-c")
                    checks.append("probe")
                else:
                    assert command == (
                        uv,
                        "--no-config",
                        "run",
                        "--no-sync",
                        "--offline",
                        "--no-python-downloads",
                        "--",
                        "python",
                        "verify.py",
                    )
                    checks.append("verify")
            else:
                assert binary == uv and argv == (uv, "--version") and cwd is None, argv
        elif event == "os.posix_spawn":
            binary, arguments, _env = args
            assert os.fsdecode(binary) == uv
            assert tuple(map(os.fsdecode, arguments)) == (uv, "--version")
        elif event in {
            "os.exec",
            "os.fork",
            "os.forkpty",
            "os.spawn",
            "os.system",
        }:
            raise AssertionError(f"Unexpected native test process event: {event}")

    sys.addaudithook(guard)
    try:
        yield lock, checks
    finally:
        active = False

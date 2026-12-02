"""Exercise installed distribution discovery, CLI dispatch and committed init."""

import json
import shutil
import subprocess
import sys
from functools import cache
from pathlib import Path
from zipfile import ZipFile

import pytest
from typer.testing import CliRunner

from aitm_core.cli import setup
from aitm_core.cli.app import build_cli
from aitm_core.ext import discovery
from aitm_core.setup import init as bootstrap
from aitm_core.store import objects
from tests.integration.test_c11 import policy_inputs as policy_inputs
from tests.support.extensions import ExtensionRepository

PACKAGE = Path(__file__).resolve().parents[1] / "fixtures" / "extension-package"


@pytest.fixture
def boundary(tmp_path_factory, monkeypatch):
    scratch = tmp_path_factory.mktemp("extension")
    wheel = scratch / "fixture_extension-1.0.0-py3-none-any.whl"
    target = scratch / "installed"
    uv = shutil.which("uv")
    assert uv is not None
    install = (
        uv,
        "pip",
        "install",
        "--offline",
        "--no-deps",
        "--target",
        str(target),
        str(wheel),
    )
    active = True

    def guard(event, args):
        if not active:
            return
        if event == "subprocess.Popen" and args[:3] == (
            uv,
            list(install),
            str(scratch),
        ):
            return
        if event in {
            "subprocess.Popen",
            "os.exec",
            "os.posix_spawn",
            "os.spawn",
            "os.system",
            "os.fork",
            "os.forkpty",
        }:
            raise AssertionError(f"Unexpected process launch in C63: {event}")

    sys.addaudithook(guard)
    try:
        yield scratch, wheel, install, target
    finally:
        active = False


def test_installed_extension_composes_only_under_committed_policy(
    boundary, policy_inputs, monkeypatch
):
    scratch, wheel, install, target = boundary
    metadata = "fixture_extension-1.0.0.dist-info"
    with ZipFile(wheel, "w") as archive:
        archive.write(PACKAGE / "fixture_extension.py", "fixture_extension.py")
        archive.writestr(
            f"{metadata}/METADATA",
            "Metadata-Version: 2.1\nName: fixture-extension\nVersion: 1.0.0\n",
        )
        archive.writestr(
            f"{metadata}/WHEEL",
            "Wheel-Version: 1.0\nRoot-Is-Purelib: true\nTag: py3-none-any\n",
        )
        archive.writestr(
            f"{metadata}/entry_points.txt",
            "[aitm.extensions]\nfixture = fixture_extension:manifest\n",
        )
        archive.writestr(f"{metadata}/RECORD", "")
    installed = subprocess.run(
        install, cwd=str(scratch), capture_output=True, text=True, check=False
    )
    assert installed.returncode == 0, installed.stderr

    writer = ExtensionRepository(scratch / "repository")
    repository = writer.root
    views = {repository: writer}

    def open_repository(root, ref):
        return views[root.resolve()].at_ref(ref)

    for module in (objects, setup, bootstrap):
        monkeypatch.setattr(module, "Repository", open_repository)
    monkeypatch.syspath_prepend(str(target))

    def command(*args, repo=writer):
        with monkeypatch.context() as patch:
            patch.chdir(repo.root)
            patch.setattr(
                discovery,
                "installed_declarations",
                cache(discovery.installed_declarations.__wrapped__),
            )
            patch.delitem(sys.modules, "fixture_extension", raising=False)
            try:
                result = CliRunner().invoke(build_cli(), args)
            finally:
                sys.modules.pop("fixture_extension", None)
        if result.exception and not isinstance(result.exception, SystemExit):
            raise result.exception
        return result

    def land(repo, subject, *files):
        repo.commit_code(
            {name: (repo.root / name).read_bytes() for name in files}, subject
        )

    init = ("init", "--json", "--local", "--default-branch", "trunk")
    proposed = command(*init, *policy_inputs)
    assert "committed-bootstrap-policy" in json.loads(proposed.stdout)["pending"]
    land(writer, "Land disabled extension policy", ".aitm.toml", "aitm-workflow.toml")
    adopted = command(*init)
    assert adopted.exit_code == 0, adopted.stdout + adopted.stderr
    assert not (repository / "extension-init.marker").exists()
    assert not (repository / "extension-host.marker").exists()
    assert not (repository / "extension-backlog.marker").exists()

    policy = repository / ".aitm.toml"
    policy.write_text(
        policy.read_text()
        .replace("enabled = []", 'enabled = ["fixture"]')
        .replace('githost = "none"', 'githost = "fixture"')
    )
    disabled = command("--json", "fixture", "probe")
    assert disabled.exit_code != 0
    assert "disabled" in disabled.stdout, disabled.stdout + disabled.stderr
    assert not (repository / "extension-command.marker").exists()

    land(writer, "Enable the installed fixture", ".aitm.toml")
    enabled = command(*init)
    assert enabled.exit_code == 0, enabled.stdout + enabled.stderr
    assert "installed extension initialized" in enabled.stdout
    assert (repository / "extension-init.marker").is_file()
    assert (repository / "extension-host.marker").read_text() == "factory\n"

    routed = command("fixture", "probe")
    assert routed.exit_code == 0, routed.stdout + routed.stderr
    assert (
        "installed extension command accepted its owned write and refused the Core path"
        in routed.stdout
    )
    assert (repository / "extension-command.marker").is_file()
    planning = "refs/heads/planning"
    path = ".aitm/stories/000/9/fixture/record.json"
    assert (
        writer.read_blobs(writer.tip_at(planning).tree, (path,))[path]
        == b'{"valid":true}'
    )

    worker = writer.clone_local(scratch / "fresh", planning)
    clone = worker.root
    views[clone] = worker
    assert worker.state != writer.state and not worker.state.exists()
    assert not (clone / "extension-backlog.marker").exists()
    clone_policy = clone / ".aitm.toml"
    clone_policy.write_text(
        clone_policy.read_text().replace('backlog = "local"', 'backlog = "fixture"')
    )
    land(worker, "Select installed backlog before adoption", ".aitm.toml")
    selected = command(*init, repo=worker)
    assert selected.exit_code == 0, selected.stdout + selected.stderr
    assert "installed backlog provider initialized" in selected.stdout
    assert "init_provider" not in json.loads(selected.stdout)["pending"]
    assert (clone / "extension-backlog.marker").read_text() == "factory\ninitialize\n"

    (repository / "extension-init.marker").unlink()
    (repository / "extension-host.marker").unlink()
    policy.write_text(
        policy.read_text()
        .replace('enabled = ["fixture"]', 'enabled = ["missing"]')
        .replace('githost = "fixture"', 'githost = "missing"')
    )
    land(writer, "Require an unavailable provider", ".aitm.toml")
    missing = command(*init)
    state = json.loads(missing.stdout)
    assert "init_git_host" in state["pending"]
    assert any(
        "missing" in line and "unavailable" in line for line in state["evidence"]
    )
    assert not (repository / "extension-init.marker").exists()
    assert not (repository / "extension-host.marker").exists()

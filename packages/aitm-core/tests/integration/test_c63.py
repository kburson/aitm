"""Exercise installed distribution discovery, CLI dispatch and committed init."""

import json
import os
from pathlib import Path
from sys import executable
from zipfile import ZipFile

from tests.integration.test_c01 import invoke
from tests.integration.test_c11 import git
from tests.integration.test_c11 import policy_inputs as policy_inputs
from tests.integration.test_c11 import repository as repository

PACKAGE = Path(__file__).resolve().parents[1] / "fixtures" / "extension-package"


def test_installed_extension_composes_only_under_committed_policy(
    repository, policy_inputs, tmp_path_factory
):
    scratch = tmp_path_factory.mktemp("extension")
    wheel = scratch / "fixture_extension-1.0.0-py3-none-any.whl"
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
    target = scratch / "installed"
    installed = invoke(
        "uv",
        "pip",
        "install",
        "--offline",
        "--no-deps",
        "--target",
        target,
        wheel,
        cwd=scratch,
    )
    assert installed.returncode == 0, installed.stderr

    env = {**os.environ, "PYTHONPATH": str(target)}
    cli = Path(executable).with_name("aitm")

    def command(*args):
        return invoke(cli, *args, cwd=repository, env=env)

    init = ("init", "--json", "--local", "--default-branch", "trunk")
    proposed = command(*init, *policy_inputs)
    assert "committed-bootstrap-policy" in json.loads(proposed.stdout)["pending"]
    git(repository, "add", ".aitm.toml", "aitm-workflow.toml")
    git(repository, "commit", "-qm", "Land disabled extension policy")
    adopted = command(*init)
    assert adopted.returncode == 0, adopted.stdout + adopted.stderr
    assert not (repository / "extension-init.marker").exists()

    policy = repository / ".aitm.toml"
    policy.write_text(
        policy.read_text().replace("enabled = []", 'enabled = ["fixture"]')
    )
    disabled = command("--json", "fixture", "probe")
    assert disabled.returncode != 0
    assert "disabled" in disabled.stdout, disabled.stdout + disabled.stderr
    assert not (repository / "extension-command.marker").exists()

    git(repository, "add", ".aitm.toml")
    git(repository, "commit", "-qm", "Enable the installed fixture")
    enabled = command(*init)
    assert enabled.returncode == 0, enabled.stdout + enabled.stderr
    assert "installed extension initialized" in enabled.stdout
    assert (repository / "extension-init.marker").is_file()

    routed = command("fixture", "probe")
    assert routed.returncode == 0, routed.stdout + routed.stderr
    assert "installed extension command" in routed.stdout
    assert (repository / "extension-command.marker").is_file()

    (repository / "extension-init.marker").unlink()
    policy.write_text(
        policy.read_text()
        .replace('enabled = ["fixture"]', 'enabled = ["missing"]')
        .replace('githost = "none"', 'githost = "missing"')
    )
    git(repository, "add", ".aitm.toml")
    git(repository, "commit", "-qm", "Require an unavailable provider")
    missing = command(*init)
    state = json.loads(missing.stdout)
    assert "init_git_host" in state["pending"]
    assert any(
        "missing" in line and "unavailable" in line for line in state["evidence"]
    )
    assert not (repository / "extension-init.marker").exists()

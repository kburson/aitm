"""Qualify installed Linux containment, including unsupported runner behavior."""

import os
import sys
from json import loads
from pathlib import Path
from urllib.parse import urlsplit

import pytest

from aitm_core.services import preflight_policy
from aitm_core.verification.lanes import select_lane
from tests.integration.test_c08 import (
    DEFAULT,
    commit_file,
    configured_settings,
    git,
    identify,
)
from tests.integration.test_c08 import topology as topology
from tests.integration.test_c11 import init
from tests.integration.test_c11 import policy_inputs as policy_inputs
from tests.integration.test_c16 import cli
from tests.integration.test_c32 import installed_attempt
from tests.integration.test_c34 import captured_project
from tests.integration.test_c34 import wheel_origin as wheel_origin


@pytest.mark.skipif(sys.platform != "linux", reason="requires actual Linux namespaces")
def test_linux_containment(topology, tmp_path, wheel_origin, policy_inputs):
    installation, binding = installed_attempt(topology)
    root = Path(binding.worktree)
    git(root, "switch", "-q", "verification")
    config = (
        configured_settings(topology.genesis)
        .replace("uv run pytest", "uv run python verify.py")
        .replace('assurance = "captured-export"', 'assurance = "contained"')
        .replace('prepare_network = "deny"', 'prepare_network = "allow"')
    )
    commit_file(topology.code, ".aitm.toml", config.encode())
    git(topology.code, "push", "-q", "origin", f"HEAD:{DEFAULT}")
    assert preflight_policy(installation).policy.config.test.assurance == "contained"
    args = (
        "16",
        "--binding",
        binding.identity,
        "--generation",
        str(binding.generation),
        "--session",
        binding.session,
    )
    doctor = cli(root, "doctor")
    capability = select_lane("contained").probe()
    if capability.assurance is None:
        assert not os.getenv("AITM_REQUIRE_LINUX_CONTAINMENT"), capability.reason
        assert "lane-probe" in doctor["pending"], doctor["evidence"]
        before = installation.repository.tip()
        pending = cli(root, "test", *args)
        assert pending["local"] == "unavailable" and "lane-probe" in pending["pending"]
        assert installation.repository.tip() == before
        return

    assert "lane-probe" not in doctor["pending"], doctor["evidence"]
    assert any("Linux Bubblewrap qualified" in item for item in doctor["evidence"])
    bootstrap = tmp_path / "bootstrap"
    bootstrap.mkdir()
    git(bootstrap, "init", "-q", "-b", "trunk")
    identify(bootstrap)
    commit_file(bootstrap, ".gitignore", b"/.aitm/\n")
    _, proposed = init(
        bootstrap, "--local", "--default-branch", "trunk", *policy_inputs
    )
    assert proposed["publication"] == "pending", proposed["evidence"]
    git(bootstrap, "add", ".aitm.toml", "aitm-workflow.toml")
    git(bootstrap, "commit", "-qm", "Land bootstrap policy")
    _, ready = init(bootstrap, "--local")
    assert ready["local"] == "completed", ready["evidence"]
    committed = (bootstrap / ".aitm.toml").read_bytes()
    commit_file(
        bootstrap,
        ".aitm.toml",
        committed.replace(b'assurance = "captured-export"', b'assurance = "contained"'),
    )
    _, initialized = init(bootstrap, "--local")
    assert initialized["local"] == "completed", initialized["evidence"]
    assert any("Linux Bubblewrap qualified" in item for item in initialized["evidence"])

    _, wheel_url, _ = wheel_origin
    captured_project(root, tmp_path, wheel_url)
    outside = tmp_path / "undeclared.txt"
    outside.write_text("private to the fixture")
    outer_namespaces = tuple(
        os.readlink(f"/proc/self/ns/{name}") for name in ("user", "mnt", "net", "pid")
    )
    code = f"""\
import errno
import os
import socket
import subprocess
import sys
from pathlib import Path
import fixture_dep

assert fixture_dep.VALUE == 41
outer = {outer_namespaces!r}
inside = tuple(os.readlink("/proc/self/ns/" + name) for name in ("user", "mnt", "net", "pid"))
assert all(first != second for first, second in zip(outer, inside))
scratch = Path(os.environ["TMPDIR"])
(scratch / "allowed").write_text("yes")
outside = Path({str(outside)!r})
assert not outside.exists()
for path in (Path(__file__), Path(fixture_dep.__file__)):
    try:
        path.chmod(0o644)
    except OSError as error:
        assert error.errno == errno.EROFS, error
    else:
        raise AssertionError("source or dependency mount became writable")
with socket.socket() as client:
    client.settimeout(2)
    assert client.connect_ex(("127.0.0.1", {urlsplit(wheel_url).port})) != 0
assert subprocess.run(("/usr/bin/mount", "-o", "remount,rw", str(Path.cwd())), capture_output=True).returncode
assert subprocess.run(("/usr/bin/unshare", "--user", "--map-root-user", "--", "/usr/bin/true"), capture_output=True).returncode
check = "from pathlib import Path; assert not Path(" + repr(str(outside)) + ").exists()"
subprocess.run((sys.executable, "-Bc", check), check=True)
print("contained descendant")
"""
    commit_file(root, "verify.py", code.encode())
    prepared = cli(root, "test", "prepare", *args)
    assert prepared["local"] == "completed", prepared["evidence"]
    result = cli(root, "test", *args)
    assert result["local"] == "completed", result["evidence"]
    path = Path(loads(result["evidence"][0])["receipt"])
    receipt = loads(path.read_bytes())
    assert receipt["proven_assurance"] == "contained"
    assert receipt["command"][0] == "/usr/bin/bwrap"
    assert (path.parent / "stdout.log").read_bytes() == b"contained descendant\n"
    assert outside.read_text() == "private to the fixture"

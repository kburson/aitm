"""Qualify the installed contained lane against the real macOS sandbox."""

import sys
from json import loads
from pathlib import Path
from urllib.parse import urlsplit

import pytest

from tests.integration.test_c11 import policy_inputs as policy_inputs
from tests.integration.test_c34 import wheel_origin as wheel_origin
from tests.integration.test_c35 import captured_authority as captured_authority
from tests.support.native_containment import (
    cli,
    qualify_bootstrap,
    stage_captured_source,
    use_contained_policy,
)
from tests.support.native_containment import native_processes as native_processes
from tests.unit.test_c32 import execution_boundary as execution_boundary


@pytest.mark.skipif(sys.platform != "darwin", reason="requires actual macOS sandbox")
def test_macos_containment(
    native_processes,
    captured_authority,
    tmp_path,
    wheel_origin,
    policy_inputs,
    monkeypatch,
):
    lock, checks = native_processes
    authority = use_contained_policy(captured_authority)
    root = authority.root
    _, wheel_url, _ = wheel_origin
    outside = tmp_path / "undeclared.txt"
    outside.write_text("private to the fixture")
    code = f"""\
import errno
import os
import socket
import subprocess
import sys
from pathlib import Path

import fixture_dep

assert fixture_dep.VALUE == 41
scratch = Path(os.environ["TMPDIR"])
(scratch / "allowed").write_text("yes")
outside = Path({str(outside)!r})
def denied(action):
    try:
        action()
    except OSError as error:
        assert error.errno in (errno.EPERM, errno.EACCES), error
    else:
        raise AssertionError("sandbox allowed a forbidden operation")

denied(outside.read_bytes)
denied(outside.stat)
denied(lambda: outside.write_text("changed"))
denied(lambda: Path(__file__).chmod(0o644))
denied(lambda: Path(fixture_dep.__file__).chmod(0o644))
denied(lambda: socket.create_connection(("127.0.0.1", {urlsplit(wheel_url).port})))
check = "from pathlib import Path; Path(" + repr(str(outside)) + ").read_bytes()"
result = subprocess.run((sys.executable, "-Bc", check), capture_output=True)
assert result.returncode and b"PermissionError" in result.stderr, result
print("contained descendant")
"""
    source = stage_captured_source(authority, lock, wheel_url, code)
    doctor = cli(root, "doctor")
    assert "lane-probe" not in doctor["pending"], doctor["evidence"]
    assert any("macOS sandbox-exec qualified" in item for item in doctor["evidence"])
    qualify_bootstrap(
        tmp_path / "bootstrap",
        policy_inputs,
        "macOS sandbox-exec qualified",
        monkeypatch,
    )

    prepared = cli(root, "test", "prepare", *authority.args)
    assert prepared["local"] == "completed", prepared["evidence"]
    result = cli(root, "test", *authority.args)
    assert result["local"] == "completed", result["evidence"]
    path = Path(loads(result["evidence"][0])["receipt"])
    receipt = loads(path.read_bytes())
    assert receipt["proven_assurance"] == "contained"
    assert receipt["source"] == source
    assert checks.count("verify") == 1 and "probe" in checks
    assert receipt["command"][0] == "/usr/bin/sandbox-exec"
    assert (path.parent / "stdout.log").read_bytes() == b"contained descendant\n"
    assert outside.read_text() == "private to the fixture"

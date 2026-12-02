"""Qualify installed Linux containment, including unsupported runner behavior."""

import os
import sys
from json import loads
from pathlib import Path
from urllib.parse import urlsplit

import pytest

from aitm_core.verification.lanes import select_lane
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


@pytest.mark.skipif(sys.platform != "linux", reason="requires actual Linux namespaces")
def test_linux_containment(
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
    doctor = cli(root, "doctor")
    capability = select_lane("contained").probe()
    if capability.assurance is None:
        assert not os.getenv("AITM_REQUIRE_LINUX_CONTAINMENT"), capability.reason
        assert "lane-probe" in doctor["pending"], doctor["evidence"]
        before = authority.repo.tip()
        pending = cli(root, "test", *authority.args)
        assert pending["local"] == "unavailable" and "lane-probe" in pending["pending"]
        assert authority.repo.tip() == before
        assert checks and set(checks) == {"probe"}
        return

    assert "lane-probe" not in doctor["pending"], doctor["evidence"]
    assert any("Linux Bubblewrap qualified" in item for item in doctor["evidence"])
    qualify_bootstrap(
        tmp_path / "bootstrap", policy_inputs, "Linux Bubblewrap qualified", monkeypatch
    )

    _, wheel_url, _ = wheel_origin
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
    source = stage_captured_source(authority, lock, wheel_url, code)
    prepared = cli(root, "test", "prepare", *authority.args)
    assert prepared["local"] == "completed", prepared["evidence"]
    result = cli(root, "test", *authority.args)
    assert result["local"] == "completed", result["evidence"]
    path = Path(loads(result["evidence"][0])["receipt"])
    receipt = loads(path.read_bytes())
    assert receipt["proven_assurance"] == "contained"
    assert receipt["source"] == source
    assert checks.count("verify") == 1 and "probe" in checks
    assert receipt["command"][0] == "/usr/bin/bwrap"
    assert (path.parent / "stdout.log").read_bytes() == b"contained descendant\n"
    assert outside.read_text() == "private to the fixture"

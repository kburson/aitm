"""Exercise the native macOS adapter with a fixed contained child."""

import os
import sys
from pathlib import Path

import pytest

from aitm_core.verification.containment_macos import MacOSLane
from aitm_core.verification.lanes import ProcessLaunch
from aitm_core.verification.process import NativeVerificationProcess, ProcessResult

CHILD = r"""
import errno
import os
import socket
import subprocess
import sys
from pathlib import Path

outside, runtime = map(Path, sys.argv[1:])
scratch = Path(os.environ["TMPDIR"])
known_input = Path.cwd() / "protected.txt"
assert known_input.read_bytes() == b"captured input"
assert runtime.read_bytes() == b"prepared fixture"
(scratch / "allowed").write_bytes(b"scratch bytes")

def denied(operation):
    try:
        operation()
    except OSError as error:
        assert error.errno in (errno.EPERM, errno.EACCES)
    else:
        raise AssertionError("sandbox permitted the denied operation")

denied(outside.read_bytes)
denied(outside.stat)
denied(lambda: outside.write_bytes(b"unexpected"))
denied(lambda: known_input.chmod(0o600))
denied(lambda: runtime.chmod(0o600))

with socket.socket() as sock:
    denied(lambda: sock.bind(("127.0.0.1", 0)))

check = "from pathlib import Path; import sys; Path(sys.argv[1]).read_bytes()"
descendant = subprocess.run(
    (sys.executable, "-IBc", check, str(outside)), capture_output=True
)
assert descendant.returncode and b"PermissionError" in descendant.stderr
print("contained descendant")
"""


@pytest.mark.skipif(sys.platform != "darwin", reason="requires actual macOS sandbox")
def test_macos_containment(tmp_path):
    root = tmp_path.resolve()
    source, runtime, scratch = (
        root / label for label in ("source", "runtime", "scratch")
    )
    for path in (source, runtime, scratch):
        path.mkdir()
    (source / "protected.txt").write_bytes(b"captured input")
    dependency = runtime / "installed.txt"
    dependency.write_bytes(b"prepared fixture")
    outside = root / "outside.txt"
    outside.write_bytes(b"private fixture")
    python = Path(sys.executable).resolve(strict=True)
    library = Path(sys.base_prefix).resolve(strict=True)
    launch = ProcessLaunch(
        (str(python), "-IBc", CHILD, str(outside), str(dependency)),
        source,
        {"HOME": str(scratch), "TMPDIR": str(scratch), "PATH": os.defpath},
    )
    lane = MacOSLane()
    selected = lane.contain(launch, (source, runtime, library), scratch, (python,))
    stdout, stderr = root / "stdout.log", root / "stderr.log"
    running = NativeVerificationProcess(timeout=15).start(selected, stdout, stderr)
    try:
        assert running.finish() == ProcessResult(0), stderr.read_bytes()
    finally:
        running.discard()

    assert stdout.read_bytes() == b"contained descendant\n"
    assert (scratch / "allowed").read_bytes() == b"scratch bytes"
    assert outside.read_bytes() == b"private fixture"

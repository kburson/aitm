"""Exercise the selected process runtime without AITM workflow setup."""

import os
import sys
from pathlib import Path

import pytest

from aitm_core.verification.lanes import ProcessLaunch
from aitm_core.verification.process import NativeVerificationProcess, ProcessResult

pytestmark = pytest.mark.skipif(os.name != "posix", reason="POSIX process adapter")


def test_native_process_preserves_cwd_environment_streams_and_exit(
    tmp_path, monkeypatch
):
    monkeypatch.setenv("AITM_AMBIENT", "ambient")
    child = (
        "import os, sys; "
        "assert os.getcwd() == sys.argv[1]; "
        "assert os.environ['AITM_CHILD'] == 'selected'; "
        "assert 'AITM_AMBIENT' not in os.environ; "
        "assert sys.stdin.buffer.read() == b''; "
        "sys.stdout.buffer.write(b'out\\x00\\xff'); "
        "sys.stderr.buffer.write(b'err\\r\\n'); "
        "raise SystemExit(7)"
    )
    cwd = tmp_path.resolve()
    launch = ProcessLaunch(
        (sys.executable, "-c", child, str(cwd)), cwd, {"AITM_CHILD": "selected"}
    )
    stdout, stderr = cwd / "stdout", cwd / "stderr"

    result = NativeVerificationProcess().start(launch, stdout, stderr)()

    assert result == ProcessResult(7)
    assert stdout.read_bytes() == b"out\x00\xff"
    assert stderr.read_bytes() == b"err\r\n"


@pytest.mark.parametrize(
    ("child", "timeout", "expected", "expected_stdout"),
    [
        ("import time; time.sleep(30)", 0.2, "timeout", b""),
        ("import os; os.write(1, b'x' * 8192)", 5, "output-limit", b"x" * 4),
    ],
)
def test_native_process_reaps_on_timeout_and_caps_output(
    tmp_path: Path, child, timeout, expected, expected_stdout
):
    launch = ProcessLaunch((sys.executable, "-c", child), tmp_path, {})
    stdout, stderr = tmp_path / "stdout", tmp_path / "stderr"

    result = NativeVerificationProcess(timeout=timeout, stream_limit=4).start(
        launch, stdout, stderr
    )()

    assert result.failure == expected
    assert result.returncode != 0 or expected == "output-limit"
    assert stdout.read_bytes() == expected_stdout
    assert stderr.read_bytes() == b""

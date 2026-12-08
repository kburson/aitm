"""Exercise the selected process runtime without AITM workflow setup."""

import os
import sys
from contextlib import suppress
from pathlib import Path
from time import monotonic, sleep

import pytest

from aitm_core.verification.lanes import ProcessLaunch
from aitm_core.verification.process import NativeVerificationProcess, ProcessResult

pytestmark = pytest.mark.skipif(
    os.name != "posix" or not hasattr(os, "waitid") or not hasattr(os, "WNOWAIT"),
    reason="POSIX process adapter needs waitid with WNOWAIT",
)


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

    result = NativeVerificationProcess().start(launch, stdout, stderr).finish()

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

    result = (
        NativeVerificationProcess(timeout=timeout, stream_limit=4)
        .start(launch, stdout, stderr)
        .finish()
    )

    assert result.failure == expected
    assert result.returncode != 0 or expected == "output-limit"
    assert stdout.read_bytes() == expected_stdout
    assert stderr.read_bytes() == b""


@pytest.mark.parametrize("complete", [True, False], ids=["finish", "abandon"])
def test_native_process_kills_descendant_after_leader_exits_and_pipes_close(
    tmp_path, complete
):
    child = """
import os, time
from pathlib import Path

if os.fork():
    os._exit(0)
os.close(1)
os.close(2)
Path('starting').write_text(f'{os.getpid()} {os.getpgrp()}')
Path('starting').replace('ready')
deadline = time.monotonic() + 5
while time.monotonic() < deadline:
    if Path('release').exists():
        Path('survived').touch()
        break
    time.sleep(.01)
os._exit(0)
"""
    launch = ProcessLaunch((sys.executable, "-c", child), tmp_path, {})
    running = NativeVerificationProcess().start(
        launch, tmp_path / "stdout", tmp_path / "stderr"
    )

    try:
        ready = tmp_path / "ready"
        deadline = monotonic() + 3
        while not ready.exists() and monotonic() < deadline:
            sleep(0.01)
        assert ready.exists()
        pid, group = map(int, ready.read_text().split())
        if complete:
            assert running.finish() == ProcessResult(0)
    finally:
        running.discard()
    running.discard()

    with suppress(FileNotFoundError, ProcessLookupError):
        if os.getpgid(pid) == group:
            assert sys.platform == "linux"
            statuses = Path(f"/proc/{pid}/status").read_text().splitlines()
            assert any(
                line.startswith("State:") and line.split()[1] in {"Z", "X"}
                for line in statuses
            )

    (tmp_path / "release").touch()
    marker = tmp_path / "survived"
    deadline = monotonic() + 0.3
    while not marker.exists() and monotonic() < deadline:
        sleep(0.01)
    assert not marker.exists()

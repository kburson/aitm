"""Controlled absolute, rejected, non-Git and late Windows process fixtures."""

import json
import os
import subprocess
import sys
from pathlib import Path
from time import monotonic, sleep

import pytest

from tools.ci.windows_git_observer import CALIBRATION_GIT, CALIBRATION_NEGATIVE

GIT = os.environ[CALIBRATION_GIT]
LATE = """
import ctypes
import os
import subprocess
import sys
from pathlib import Path

pid, git, ready = sys.argv[1:]
kernel = ctypes.WinDLL("kernel32", use_last_error=True)
kernel.OpenProcess.argtypes = (ctypes.c_uint32, ctypes.c_int, ctypes.c_uint32)
kernel.OpenProcess.restype = ctypes.c_void_p
kernel.WaitForSingleObject.argtypes = (ctypes.c_void_p, ctypes.c_uint32)
kernel.WaitForSingleObject.restype = ctypes.c_uint32
kernel.CloseHandle.argtypes = (ctypes.c_void_p,)
handle = kernel.OpenProcess(0x00100000, 0, int(pid))
if not handle:
    raise SystemExit(7)
Path(ready).touch()
try:
    if kernel.WaitForSingleObject(handle, 30000) != 0:
        raise SystemExit(8)
finally:
    kernel.CloseHandle(handle)
subprocess.run([git, "--version"], env={"SYSTEMROOT": os.environ["SYSTEMROOT"]}, check=True)
"""


def git_version():
    subprocess.run([GIT, "--version"], check=True, capture_output=True)


git_version()


@pytest.fixture
def phases():
    git_version()
    yield
    git_version()


def test_absolute_refused_and_late_images(phases, tmp_path):
    trace = tmp_path / "must-not-exist"
    control_environment = {**os.environ, "GIT_TRACE2_EVENT": str(trace)}
    subprocess.run(
        [GIT, "--version"],
        env={"SYSTEMROOT": control_environment["SYSTEMROOT"]},
        check=True,
        capture_output=True,
    )
    assert not trace.exists()
    subprocess.run(
        [os.environ["COMSPEC"], "/d", "/c", "exit", "0"],
        check=True,
        capture_output=True,
    )
    with pytest.raises(FileNotFoundError) as rejected:
        subprocess.run([str(tmp_path / "missing.exe")], check=True)
    assert rejected.value.winerror == 2
    Path(os.environ[CALIBRATION_NEGATIVE]).write_text(
        json.dumps({"winerror": rejected.value.winerror}), encoding="utf-8"
    )

    ready = tmp_path / "child-ready"
    child = subprocess.Popen(
        [sys._base_executable, "-c", LATE, str(os.getpid()), GIT, str(ready)],
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    until = monotonic() + 10
    while not ready.exists():
        assert child.poll() is None and monotonic() < until
        sleep(0.01)

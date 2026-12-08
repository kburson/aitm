"""Controlled pytest process tree for Linux Git observer calibration."""

import os
import subprocess
import sys

import pytest

from tools.ci.linux_git_observer import NATIVE, SELECTED_GIT

GIT = os.environ[SELECTED_GIT]
LATE = """
import os
import sys
import time

parent, git = int(sys.argv[1]), sys.argv[2]
until = time.monotonic() + 5
while os.getppid() == parent:
    if time.monotonic() > until:
        raise SystemExit(7)
    time.sleep(0.01)
os.execve(git, [git, "--version"], {})
"""
CHILDREN = []


def _git():
    subprocess.run([GIT, "--version"], check=True, capture_output=True)


_git()


@pytest.fixture
def phase_execs():
    _git()
    yield
    _git()


def test_phase_execs(phase_execs, tmp_path):
    subprocess.run(
        ["/usr/bin/env", "-i", GIT, "--version"],
        env={**os.environ, "GIT_TRACE2_EVENT": str(tmp_path / "must-not-exist")},
        check=True,
        capture_output=True,
    )
    assert not (tmp_path / "must-not-exist").exists()
    with pytest.raises(FileNotFoundError):
        subprocess.run([str(tmp_path / "missing-executable")], check=True)
    CHILDREN.append(
        subprocess.Popen(
            [sys.executable, "-c", LATE, str(os.getpid()), GIT],
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    )


@pytest.mark.skipif(os.environ.get(NATIVE) != "1", reason="native proof not requested")
def test_native_containment():
    from aitm_core.verification.containment_linux import LinuxLane

    result = LinuxLane().probe()
    assert result.assurance == "contained", result.reason

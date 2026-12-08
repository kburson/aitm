"""Explicit hosted calibration for the macOS Git process observer."""

import subprocess
import sys

import pytest


def test_owned_git_execs_include_late_environment_cleared_descendants():
    if sys.platform != "darwin":
        pytest.skip("macOS Endpoint Security calibration")
    subprocess.run(
        ("/usr/bin/git", "--version"), env={}, check=True, capture_output=True
    )
    subprocess.run(("/usr/bin/true",), env={}, check=True)
    subprocess.Popen(
        (
            sys.executable,
            "-c",
            "import subprocess, time; time.sleep(1); "
            "subprocess.run(('/usr/bin/git', '--version'), env={}, check=True)",
        ),
        env={},
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

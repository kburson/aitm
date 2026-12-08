"""Git facts used by installed pickup and Review workflows."""

import os
import sys
from subprocess import CompletedProcess

import pytest

from tests.support.c08 import RefreshRepository


class PickupRepository(RefreshRepository):
    def _run(self, *args, data=None):
        match args:
            case ("rev-parse", "--show-toplevel"):
                raw = os.fsencode(self.root) + b"\n"
            case ("rev-parse", "--absolute-git-dir"):
                raw = os.fsencode(self.common) + b"\n"
            case ("ls-tree", "-r", "--full-tree", "--name-only", "-z", tree):
                raw = b"".join(
                    path.encode() + b"\0" for path in sorted(self.trees[tree])
                )
            case _:
                return super()._run(*args, data=data)
        assert data is None
        return CompletedProcess(args, 0, raw, b"")


@pytest.fixture
def no_processes():
    active = True

    def guard(event, _args):
        if active and event in {
            "subprocess.Popen",
            "os.exec",
            "os.posix_spawn",
            "os.spawn",
            "os.system",
            "os.fork",
            "os.forkpty",
        }:
            raise AssertionError(f"Unexpected process launch during pickup: {event}")

    sys.addaudithook(guard)
    try:
        yield
    finally:
        active = False

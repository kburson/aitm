"""Run the installed effort CLI with a process-local pinned evidence fixture."""

import json
import runpy
import subprocess
import sys
from pathlib import Path

import pytest
from pinned_evidence_fixture import PinnedEvidence

from aitm_usage.effort.pinned_inputs import PinnedTree

PROCESS_EVENTS = {
    "subprocess.Popen",
    "os.exec",
    "os.posix_spawn",
    "os.spawn",
    "os.system",
    "os.fork",
    "os.forkpty",
}


@pytest.fixture
def pinned_cli(tmp_path):
    payload = tmp_path / "pinned-cli-snapshots.json"
    allowed = None
    active = True

    def guard(event, args):
        if active and event in PROCESS_EVENTS:
            if (
                event == "subprocess.Popen"
                and allowed is not None
                and args[0] == sys.executable
                and args[1] in (list(allowed), subprocess.list2cmdline(allowed))
                and args[2] == str(tmp_path)
            ):
                return
            raise AssertionError(f"Unexpected process launch in pinned CLI: {event}")

    def invoke(repo, *args):
        nonlocal allowed
        payload.write_text(
            json.dumps(
                {
                    "commits": {
                        commit: {path: raw.hex() for path, raw in swap.items()}
                        for commit, swap in repo.commits.items()
                    },
                    "modes": repo.commit_modes,
                }
            ),
            encoding="utf-8",
        )
        allowed = (sys.executable, __file__, str(payload), *args)
        try:
            return subprocess.check_output(
                allowed, executable=sys.executable, cwd=str(tmp_path)
            )
        finally:
            allowed = None

    sys.addaudithook(guard)
    try:
        yield invoke
    finally:
        active = False


if __name__ == "__main__":

    def forbid_process(event, _args):
        if event in PROCESS_EVENTS:
            raise AssertionError(f"Unexpected process from pinned CLI child: {event}")

    sys.addaudithook(forbid_process)
    data = json.loads(Path(sys.argv.pop(1)).read_bytes())
    evidence = PinnedEvidence("", 0)
    evidence.commits = {
        commit: {path: bytes.fromhex(raw) for path, raw in snapshot.items()}
        for commit, snapshot in data["commits"].items()
    }
    evidence.commit_modes = data["modes"]

    def read(tree, *args, **kwargs):
        return evidence.response(tree, *args, **kwargs)

    PinnedTree._read = read
    runpy.run_module("aitm_usage.effort.cli", run_name="__main__", alter_sys=True)

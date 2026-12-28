"""Record sanitized operation evidence for the pinned cold C100 witness."""
import json
import os
from pathlib import Path
import sys

import pytest

OUT = Path(os.environ["CORE_PROBE_OUTPUT"])
ROOT = Path(os.environ["CORE_PROBE_SOURCE"]).resolve()
sys.path[0:0] = [str(ROOT / "packages/aitm-core"), str(ROOT / "packages/aitm-core/src")]
os.chdir(ROOT / "packages/aitm-core")

def record(**fields):
    with OUT.open("a") as stream:
        stream.write(json.dumps(fields, default=str, separators=(",", ":")) + "\n")

class Recorder:
    def pytest_collection_finish(self, session):
        from tests.integration import test_c100 as witness
        old_run = witness.run
        old_state = witness.Case.state

        def traced_run(root, executable, env, *args):
            try:
                response = old_run(root, executable, env, *args)
            except BaseException:
                record(kind="command", args=args, failure=True)
                raise
            payload = response.payload.get("result", response.payload)
            record(kind="command", args=args, rc=response.status, local=payload.get("local"))
            return response

        def traced_state(case):
            state = old_state(case)
            rows = [json.loads(line) for line in state.raw.splitlines()]
            record(kind="checkpoint", phase=state.phase, rows=[
                {"event": row["type"], "state": row["data"].get("state"),
                 "operation": row.get("operation")} for row in rows
            ])
            return state

        witness.run = traced_run
        witness.Case.state = traced_state

    def pytest_runtest_logreport(self, report):
        record(kind="pytest", stage=report.when, result=report.outcome)

raise SystemExit(pytest.main([
    "-q", "-p", "no:cacheprovider", "--basetemp", str(OUT.parent / (OUT.stem + "-tmp")),
    "tests/integration/test_c100.py::test_installed_configured_hosted_rework_and_closeout"
], plugins=[Recorder()]))

"""Compare direct startup with two Git runtimes and a no-work process."""

import json
import os
import subprocess
import random
import time
import tempfile
from pathlib import Path

b = Path(__file__).resolve().parent
rng = random.Random(1146)
env = dict(os.environ, GIT_CONFIG_GLOBAL="/dev/null", GIT_CONFIG_NOSYSTEM="1")
env.pop("GIT_TRACE2_EVENT", None)
cases = [
    ["/usr/bin/true"],
    ["/opt/homebrew/bin/git", "--version"],
    ["/usr/bin/git", "--version"],
]
with tempfile.TemporaryDirectory() as tmp, open(b / "launch.jsonl", "x") as out:
    for i in range(-11, 80):
        rng.shuffle(cases)
        for cmd in cases:
            trace = Path(tmp) / "events"
            e = env.copy()
            if i < -1 and len(cmd) > 1:
                e["GIT_TRACE2_EVENT"] = str(trace)
            t = time.perf_counter_ns()
            r = subprocess.run(cmd, env=e, cwd=tmp, capture_output=True, check=True)
            elapsed = time.perf_counter_ns() - t
            inside = None
            if trace.exists():
                events = [json.loads(line) for line in trace.read_text().splitlines()]
                (inside,) = [
                    round(e["t_abs"] * 1e9)
                    for e in events
                    if e["event"] == "atexit" and "/" not in e["sid"]
                ]
                trace.unlink()
            print(
                json.dumps([i, cmd[0], r.stdout.decode().strip(), elapsed, inside]),
                file=out,
            )

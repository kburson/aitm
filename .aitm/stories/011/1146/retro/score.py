"""Run with D containing control and candidate installs and the spike's walk.json."""

import hashlib
import json
import os
import random
import statistics
import subprocess
import time
from pathlib import Path

d = Path(os.environ["D"])
env = dict(
    os.environ,
    GIT_CONFIG_GLOBAL="/dev/null",
    GIT_CONFIG_NOSYSTEM="1",
    GIT_ALLOW_PROTOCOL="file",
)
for var in ["PYTHONPATH", "GIT_TRACE2_EVENT", "GIT_TRACE", "PYTHONPROFILEIMPORTTIME"]:
    env.pop(var, None)
walks = json.loads((d / "walk.json").read_text())
bounds = {
    "backlog/show": (370.738, 453.616, 534.578),
    "backlog/list": (373.524, 459.799, 692.524),
    "backlog/explain": (548.261, 739.185, 821.222),
    "development/explain": (838.331, 1221.167, 1372.109),
}


def run(build, key):
    case, cmd = key.split("/")
    cwd, story, flags, tree = walks[case]
    args = [
        d / build / "bin/aitm",
        "--json",
        cmd,
        *([str(story)] if cmd != "list" else []),
        *flags,
    ]
    start = time.perf_counter_ns()
    r = subprocess.run(args, cwd=cwd, env=env, capture_output=True, check=True)
    elapsed = time.perf_counter_ns() - start
    data = json.loads(r.stdout)
    data.pop("operation_id")
    assert (
        data["local"] == "completed"
        and data["read"]["tree"] == tree
        and data["read"]["source"] == "index"
    )
    if cmd == "explain":
        assert len(data["read"]["transition"]["guards"]) == (
            1 if case == "backlog" else 2
        )
    return elapsed, hashlib.sha256(
        json.dumps(data, sort_keys=True).encode()
    ).hexdigest()


rng = random.Random(1146)
keys = list(bounds)
result = {}
for key in keys:
    t, h = run("control", key)
    w, h2 = run("candidate", key)
    assert h == h2
    result[key] = dict(
        normalized_sha256=h, control_ns=t, warmup_ns=w, observations_ns=[]
    )
for i in range(20):
    rng.shuffle(keys)
    for key in keys:
        t, h = run("candidate", key)
        assert h == result[key]["normalized_sha256"]
        result[key]["observations_ns"].append(t)
for key, (target, limit, tail) in bounds.items():
    row = result[key]
    x = sorted(row["observations_ns"])
    med = statistics.median(x) / 1e6
    p95 = x[18] / 1e6
    row.update(
        target_ms=target,
        median_ceiling_ms=limit,
        p95_limit_ms=tail,
        median_ms=med,
        p95_ms=p95,
        passed=med < limit and p95 <= tail,
    )
    print(key, med, p95, row["passed"])
Path("installed.json").write_text(json.dumps(result, indent=2) + "\n")
assert all(row["passed"] for row in result.values())

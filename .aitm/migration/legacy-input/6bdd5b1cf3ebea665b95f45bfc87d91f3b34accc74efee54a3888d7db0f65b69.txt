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
original = json.loads(Path("installed.json").read_text())
pairs = {k: [] for k in keys}
for i in range(-1, 20):
    rng.shuffle(keys)
    for j, k in enumerate(keys):
        labels = ["candidate", "control"] if (i + j) % 2 else ["control", "candidate"]
        row = {}
        for name in labels:
            ns, h = run(name, k)
            assert h == original[k]["normalized_sha256"]
            row[name] = ns
        if i >= 0:
            pairs[k].append(row)
for k, rows in pairs.items():
    print(
        k,
        [(b, statistics.median(r[b] for r in rows) / 1e6) for b in labels],
        sum(r["candidate"] < r["control"] for r in rows),
    )
Path("paired.json").write_text(json.dumps(pairs, indent=2) + "\n")

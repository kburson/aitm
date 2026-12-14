import os
import subprocess
import json
import random
import time
import hashlib
from pathlib import Path

b = Path(__file__).resolve().parent
d = b.parent
w = json.loads((d / "walk.json").read_text())
env = dict(
    os.environ,
    GIT_CONFIG_GLOBAL="/dev/null",
    GIT_CONFIG_NOSYSTEM="1",
    GIT_ALLOW_PROTOCOL="file",
)
env.pop("PYTHONPATH", None)
env.pop("GIT_TRACE2_EVENT", None)


def label(argv):
    assert argv[1] == "-C"
    a = argv[3:]
    if a[0] == "--literal-pathspecs":
        a = a[1:]
    if a[0] == "rev-parse":
        for key in (
            "--show-object-format",
            "--git-common-dir",
            "--absolute-git-dir",
            "--show-toplevel",
        ):
            if key in a:
                return "rev-parse " + key
        return "rev-parse " + ("tree" if a[-1].endswith("^{tree}") else "ref")
    if a[0] == "cat-file":
        return "cat-file " + a[1]
    if a[0] == "symbolic-ref" and a[-1] == "HEAD":
        return "symbolic-ref HEAD"
    return a[0]


def stage(stack):
    for n in (
        "_current_directives",
        "_evaluate",
        "preflight_policy_observation",
        "explain_installed",
        "query",
        "_read_code",
        "refresh",
        "load_installation",
    ):
        if n in stack:
            return n
    return "setup/snapshot"


def one(key, name, mode):
    case, route = key.split("/")
    cwd, id, flags, tree = w[case]
    cmd = [
        str(d / name / "bin/aitm"),
        "--json",
        route,
        *([str(id)] if route != "list" else []),
        *flags,
    ]
    log = b / "capture"
    trace = b / "trace"
    for p in (log, trace):
        p.unlink(missing_ok=True)
    e = env.copy()
    if mode != "bare":
        e.update(PYTHONPATH=str(b / "hook"), CAPTURE=str(log))
    if mode == "trace":
        e["GIT_TRACE2_EVENT"] = str(trace)
    start = time.perf_counter_ns()
    p = subprocess.run(cmd, cwd=cwd, env=e, capture_output=True, check=True)
    elapsed = time.perf_counter_ns() - start
    v = json.loads(p.stdout)
    v.pop("operation_id")
    assert (
        v["local"] == "completed"
        and v["read"]["tree"] == tree
        and v["read"]["source"] == "index"
    )
    if route == "explain":
        assert v["read"]["transition"]["guards"]
    h = hashlib.sha256(json.dumps(v, sort_keys=True).encode()).hexdigest()
    assert hashes.setdefault(key, h) == h
    calls = [] if mode == "bare" else json.loads(log.read_text())
    if mode != "bare":
        assert calls
    internal = []
    if mode == "trace":
        events = [json.loads(s) for s in trace.read_text().splitlines()]
        internal = [
            (round(e["t_abs"] * 1e9), e["code"])
            for e in events
            if e["event"] == "atexit" and "/" not in e["sid"]
        ]
        assert len(internal) == len(calls), (len(internal), len(calls))
    series = []
    for j, (ns, argv, code, nin, nout, stack, items) in enumerate(calls):
        if internal:
            assert code == internal[j][1]
        series.append(
            [
                label(argv),
                stage(stack),
                code,
                nin,
                nout,
                items,
                ns,
                internal[j][0] if internal else None,
            ]
        )
    return [key, name, mode, elapsed, h, series]


hashes = {}
routes = ["backlog/show", "backlog/list", "backlog/explain", "development/explain"]
rng = random.Random(1146)
for case, (cwd, id, flags, tree) in w.items():
    assert (
        subprocess.check_output(
            ["git", "rev-parse", "refs/heads/planning^{tree}"],
            cwd=cwd,
            env=env,
            text=True,
        ).strip()
        == tree
    )
with open(b / "reads.jsonl", "x") as out:
    for mode, count in [
        ("warm", 1),
        ("trace", 10),
        ("bare", 5),
        ("calibration", 60),
        ("holdout", 20),
    ]:
        for i in range(count):
            rng.shuffle(routes)
            for k, key in enumerate(routes):
                for name in (
                    ["control", "trial"] if (i + k) % 2 == 0 else ["trial", "control"]
                ):
                    row = one(key, name, mode)
                    print(
                        json.dumps([i, *row], separators=(",", ":")),
                        file=out,
                        flush=True,
                    )
            if i % 5 == 0:
                print(mode, i, flush=True)

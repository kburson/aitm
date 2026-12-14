"""Measure the #694 variable write scenario, never publishing a ref."""

import hashlib
import json
import os
import random
import subprocess
import tempfile
from pathlib import Path
from aitm_core.store.objects import Repository
from unittest.mock import patch
from time import perf_counter_ns as clock

b = Path(__file__).resolve().parent
rng = random.Random(694)
os.environ.update(
    GIT_CONFIG_GLOBAL="/dev/null",
    GIT_CONFIG_NOSYSTEM="1",
    GIT_AUTHOR_NAME="Spike",
    GIT_COMMITTER_NAME="Spike",
    GIT_AUTHOR_EMAIL="spike@example.invalid",
    GIT_COMMITTER_EMAIL="spike@example.invalid",
)
for var in [
    "GIT_DIR",
    "GIT_WORK_TREE",
    "GIT_INDEX_FILE",
    "GIT_OBJECT_DIRECTORY",
    "GIT_ALTERNATE_OBJECT_DIRECTORIES",
    "GIT_COMMON_DIR",
    "GIT_TRACE2_EVENT",
]:
    os.environ.pop(var, None)
real = subprocess.run


def measure(args, **kw):
    start = clock()
    result = real(args, **kw)
    elapsed = clock() - start
    assert result.returncode == 0 and args[1] == "-C"
    calls.append([args[3], len(kw.get("input") or b""), len(result.stdout), elapsed])
    return result


sizes = [1, 5, 9, 10, 14, 15, 20]
with open(b / "scale.jsonl", "x") as out:
    for i in range(-11, 80):
        rng.shuffle(sizes)
        with tempfile.TemporaryDirectory() as temp:
            repo = Path(temp)
            real(
                ["git", "init", "--quiet", "--bare", "--object-format=sha1", temp],
                check=True,
            )
            store = Repository(repo, "refs/heads/planning")
            base = store.create_empty_root("empty")
            for size in sizes:
                writes = {
                    f"item-{k:02}.txt": hashlib.shake_256(
                        f"{i}/{size}/{k}".encode()
                    ).digest(256)
                    for k in range(size)
                }
                trace = repo / "trace"
                if i < -1:
                    os.environ["GIT_TRACE2_EVENT"] = str(trace)
                calls = []
                with patch.object(subprocess, "run", measure):
                    t = clock()
                    commit = store.create_commit(base, writes, f"spike-{i}-{size}")
                    elapsed = clock() - t
                os.environ.pop("GIT_TRACE2_EVENT", None)
                if i < -1:
                    events = [
                        json.loads(line) for line in trace.read_text().splitlines()
                    ]
                    inner = [
                        round(e["t_abs"] * 1e9)
                        for e in events
                        if e["event"] == "atexit" and "/" not in e["sid"]
                    ]
                    assert len(inner) == len(calls)
                    for row, value in zip(calls, inner):
                        row.append(value)
                    trace.unlink()
                assert len(calls) == 6 + size
                assert store.read_tree(commit.revision) == commit
                assert store.read_blobs(commit.tree, list(writes)) == writes
                assert store.read_ref_names("refs/heads") == ()
                print(
                    json.dumps([i, size, elapsed, calls], separators=(",", ":")),
                    file=out,
                    flush=True,
                )
        if i % 10 == 0 or i == -11:
            print(i, flush=True)

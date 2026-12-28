import atexit
import os
import subprocess
import sys
import time

original = subprocess.run
calls = []


def timed(*args, **kwargs):
    argv = args[0] if args else kwargs["args"]
    if isinstance(argv, str) or os.path.basename(argv[0]) != "git":
        return original(*args, **kwargs)
    start = time.perf_counter_ns()
    result = original(*args, **kwargs)
    ns = time.perf_counter_ns() - start
    frames = []
    f = sys._getframe(1)
    while f:
        if "/aitm_core/" in f.f_code.co_filename:
            frames.append(f.f_code.co_name)
        f = f.f_back
    data = kwargs.get("input") or b""
    calls.append(
        [
            ns,
            list(map(str, argv)),
            result.returncode,
            len(data),
            len(result.stdout or b""),
            frames,
            data.count(b"\n"),
        ]
    )
    return result


subprocess.run = timed


@atexit.register
def save():
    import json

    with open(os.environ["CAPTURE"], "w") as f:
        json.dump(calls, f)

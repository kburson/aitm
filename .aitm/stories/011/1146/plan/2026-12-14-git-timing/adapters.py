from pathlib import Path
import os
import subprocess
import sys
import json
import tempfile
import random

b = Path(__file__).resolve().parent
root = Path.cwd()
core = root / "packages/aitm-core"
usage = root / "packages/aitm-usage"
modes = {
    "core": (
        core,
        b.parent / "control/bin/python",
        [
            "tests/integration/" + name + ".py"
            for name in [
                "test_c08_git_adapter",
                "test_git_remote_adapter",
                "test_c24",
                "test_c12",
            ]
        ],
    ),
    "usage": (
        usage,
        usage / ".venv/bin/python",
        [
            "tests/test_effort_pinned_inputs.py::test_native_pinned_git_reads_exact_bytes",
            "tests/test_effort_session_publication.py::test_native_receipt_git_leased_file_push",
        ],
    ),
    "tools": (
        root,
        b.parent / "control/bin/python",
        [
            "tools/ci/tests/test_tia_git_adapter.py",
            "tools/story_dashboard/tests/test_git_adapter.py::NativeDashboardGitTests",
            "tools/ci/tests/test_path_map.py::test_trusted_git_reads_exact_bytes_and_ignores_ambient_runtime",
        ],
    ),
}
repeat = sys.argv[1:] == ["--repeat"]
rng = random.Random(695 if repeat else 694)
groups = list(modes)
out = b / ("repeat.jsonl" if repeat else "adapters.jsonl")
with out.open("x") as f:
    for n in range(-1, 20) if repeat else range(-11, 80):
        rng.shuffle(groups)
        for group in groups:
            cwd, py, tests = modes[group]
            with tempfile.TemporaryDirectory() as temp:
                env = dict(
                    os.environ,
                    DIAGNOSTIC="yes" if n < -1 else "no",
                    PYTHONPATH=str(b) + os.pathsep + str(root / "tools/ci"),
                    PYTEST_DISABLE_PLUGIN_AUTOLOAD="1",
                    LOGDIR=temp,
                    GROUP=group,
                    GIT_CONFIG_GLOBAL="/dev/null",
                    GIT_CONFIG_NOSYSTEM="1",
                )
                p = subprocess.run(
                    [
                        py,
                        "-m",
                        "pytest",
                        "-q",
                        "-p",
                        "adapter_probe",
                        "-p",
                        "no:cacheprovider",
                        "--basetemp",
                        temp + "/tests",
                        *tests,
                    ],
                    cwd=cwd,
                    env=env,
                    capture_output=True,
                    text=True,
                )
                if p.returncode:
                    raise RuntimeError(p.stdout[-1500:], p.stderr[-1000:])
                data = json.loads(Path(temp, group + ".json").read_text())
                assert all(t[2] == "passed" for t in data["tests"]) and all(
                    c[4] for c in data["calls"]
                ), data
                print(
                    json.dumps([n, group, data], separators=(",", ":")),
                    file=f,
                    flush=True,
                )
        if n % 10 == 0 or n == -1:
            print(n, flush=True)

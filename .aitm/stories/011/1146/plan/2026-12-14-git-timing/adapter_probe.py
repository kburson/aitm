"""Time direct Git at the existing pytest witnesses without changing their argv or environments."""

import json
import os
import subprocess
import shutil
import pytest
from pathlib import Path
from time import perf_counter_ns as clock

phase = "collection"
node = "-"
rows = []
calls = []
real = subprocess.Popen


class Timer(real):
    def __init__(self, args, *a, **kw):
        self.rec = None
        if isinstance(args, (list, tuple)) and os.path.basename(
            os.fsdecode(args[0])
        ) in ("git", "git-upload-pack"):
            argv = list(map(os.fsdecode, args))
            cmd = next(
                (
                    s
                    for s in argv[1:]
                    if s
                    in (
                        "--version",
                        "rev-parse",
                        "check-ref-format",
                        "symbolic-ref",
                        "worktree",
                        "update-ref",
                        "ls-remote",
                        "fetch",
                        "remote",
                        "push",
                        "config",
                        "apply",
                        "diff-tree",
                        "ls-files",
                        "ls-tree",
                        "cat-file",
                        "for-each-ref",
                        "show-ref",
                        "upload-pack",
                    )
                ),
                "other",
            )
            if cmd == "cat-file":
                cmd += " " + next(
                    (s for s in argv if s.startswith("--batch") or s == "blob"), "other"
                )
            if argv[0].endswith("git-upload-pack"):
                cmd = "upload-pack"
            exe = shutil.which(
                argv[0], path=(kw.get("env") or os.environ).get("PATH", os.defpath)
            )
            self.rec = [node, phase, cmd, exe, None, None]
            calls.append(self.rec)
            if os.environ.get("DIAGNOSTIC") == "yes":
                current = kw.get("env") if kw.get("env") is not None else os.environ
                log = current.get("GIT_TRACE2_EVENT")
                if not log:
                    log = str(Path(os.environ["LOGDIR"], "git-events"))
                    kw["env"] = {**current, "GIT_TRACE2_EVENT": log}
                self.log = Path(log)
                self.offset = self.log.stat().st_size if self.log.exists() else 0
            self.start = clock()
        super().__init__(args, *a, **kw)

    def record(self):
        if self.rec and self.rec[4] is None and self.returncode is not None:
            self.rec[4:] = [clock() - self.start, self.returncode]
            if hasattr(self, "log"):
                entries = []
                if self.log.exists():
                    with self.log.open("rb") as f:
                        f.seek(self.offset)
                        entries = [json.loads(line) for line in f]
                timers = [e for e in entries if e["event"] == "atexit"]
                top = [e for e in timers if "/" not in e["sid"]]
                self.rec.extend(
                    [
                        round(top[0]["t_abs"] * 1e9) if len(top) == 1 else None,
                        len(timers),
                    ]
                )

    def wait(self, *a, **kw):
        code = super().wait(*a, **kw)
        self.record()
        return code

    def poll(self):
        code = super().poll()
        self.record()
        return code


subprocess.Popen = Timer


@pytest.hookimpl(hookwrapper=True, tryfirst=True)
def pytest_runtest_protocol(item, nextitem):
    global node, phase
    node = item.name
    phase = "setup"
    yield
    phase = "outside"


@pytest.hookimpl(hookwrapper=True, tryfirst=True)
def pytest_runtest_call(item):
    global phase
    phase = "call"
    yield
    phase = "teardown"


def pytest_runtest_logreport(report):
    rows.append(
        [
            report.nodeid.split("::")[-1],
            report.when,
            report.outcome,
            round(report.duration * 1e9),
        ]
    )


def pytest_sessionfinish(session, exitstatus):
    Path(os.environ["LOGDIR"], os.environ["GROUP"] + ".json").write_text(
        json.dumps(dict(status=exitstatus, tests=rows, calls=calls))
    )

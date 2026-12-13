import os
import stat
import sys
import json
import runpy
from pathlib import Path

original = Path.lstat
counts = {"rechecks": 0, "gone": 0, "present": 0}


def recheck(path):
    info = original(path)
    if (
        path.name == "dispatch.sqlite3-journal"
        and info.st_nlink == 0
        and stat.S_ISREG(info.st_mode)
        and info.st_uid == os.getuid()
        and not info.st_mode & 0o077
    ):
        counts["rechecks"] += 1
        try:
            second = original(path)
        except FileNotFoundError:
            counts["gone"] += 1
            raise
        counts["present"] += 1
        return second
    return info


if __name__ == "__main__":
    Path.lstat = recheck
    try:
        runpy.run_path(str(Path(__file__).with_name("journal-probe.py")))
    finally:
        Path.lstat = original
        print(json.dumps(counts), file=sys.stderr)

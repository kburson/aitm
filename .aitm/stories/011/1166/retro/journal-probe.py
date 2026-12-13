import json
import os
import runpy
import sqlite3
import stat
import tempfile
import platform
import sys
from pathlib import Path
from collections import Counter

test = runpy.run_path("packages/aitm-core/tests/unit/test_hosted_dispatch_ledger.py")
check = test["test_concurrent_preparations_share_one_original_commitment"]
scope = test["scope"].__wrapped__()
counts = Counter()
failures = []
for i in range(int(sys.argv[1])):
    with tempfile.TemporaryDirectory() as tmp:
        try:
            check(Path(tmp).resolve(), scope)
            counts["pass"] += 1
        except test["DispatchHold"] as exc:
            tb = exc.__traceback__
            while tb.tb_next:
                tb = tb.tb_next
            f = tb.tb_frame.f_locals
            if "info" not in f:
                raise
            st = f["info"]
            row = dict(
                trial=i + 1,
                name=f["path"].name,
                regular=stat.S_ISREG(st.st_mode),
                owner=st.st_uid == os.getuid(),
                mode=oct(stat.S_IMODE(st.st_mode)),
                links=st.st_nlink,
                exists_after=f["path"].exists(),
            )
            counts["hold"] += 1
            failures.append(row)
            if len(failures) < 4:
                print(row, file=sys.stderr, flush=True)
print(
    json.dumps(
        dict(
            python=platform.python_version(),
            system=platform.platform(),
            sqlite=sqlite3.sqlite_version,
            counts=counts,
            failures=failures,
        ),
        indent=2,
    )
)

import json, runpy, threading, sys
from pathlib import Path
from aitm_core.delivery import dispatch_ledger

assert Path(dispatch_ledger.__file__).is_relative_to(sys.prefix)
original = Path.lstat
pending = set()
hits = []


def observe(path):
    if path.name != "dispatch.sqlite3-journal":
        return original(path)
    key = (threading.get_ident(), path)
    if key in pending:
        pending.remove(key)
        hits.append(1)
    info = original(path)
    if info.st_nlink == 0:
        pending.add(key)
    return info


Path.lstat = observe
try:
    runpy.run_path(str(Path(__file__).with_name("journal-probe.py")))
finally:
    Path.lstat = original
    print(json.dumps(dict(rechecked=len(hits), pending=len(pending))), file=sys.stderr)

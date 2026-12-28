"""Replay metadata states through the real file check without using SQLite."""

from types import SimpleNamespace
from unittest.mock import Mock
import os
import stat
from aitm_core.delivery.dispatch_ledger import DispatchLedger, DispatchHold

from recheck import recheck as lookup


def metadata(n=1, kind=stat.S_IFREG, mode=0o600, owner=os.getuid()):
    return SimpleNamespace(st_nlink=n, st_mode=kind | mode, st_uid=owner)


zero = metadata(0)
gone = FileNotFoundError()
bad = [
    metadata(2),
    metadata(kind=stat.S_IFLNK),
    metadata(mode=0o644),
    metadata(owner=os.getuid() + 1),
]


def case(sequence, expected, count, baseline=False, name="dispatch.sqlite3-journal"):
    calls = Mock(side_effect=sequence)
    lookup.__globals__["original"] = calls
    path = SimpleNamespace(name=name)
    path.lstat = calls if baseline else lambda: lookup(path)
    try:
        DispatchLedger._owned(path, directory=False, mask=0o077)
        result = "valid"
    except FileNotFoundError:
        result = "absent"
    except DispatchHold:
        result = "hold"
    assert (result, calls.call_count) == (expected, count)


case([zero, gone], "hold", 1, True)
case([zero, gone], "absent", 2)
case([zero, metadata()], "valid", 2)
case([zero, zero], "hold", 2)
case([zero, gone], "hold", 1, name="dispatch.sqlite3")
for entry in bad:
    case([entry], "hold", 1)
    case([zero, entry], "hold", 2)
print("13 deterministic cases passed")

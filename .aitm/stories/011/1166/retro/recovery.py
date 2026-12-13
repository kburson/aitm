"""Exercise SQLite recovery and rollback journal races in disposable stores."""

from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from types import SimpleNamespace
import os
import stat
import sys
import subprocess
import runpy
import sqlite3
import recheck

fixture = runpy.run_path("packages/aitm-core/tests/unit/test_hosted_dispatch_ledger.py")
scope = fixture["scope"].__wrapped__()
with TemporaryDirectory() as tmp:
    ledger = fixture["DispatchLedger"](Path(tmp).resolve())
    claim = ledger.prepare(scope)
    db = ledger._database
    # Spill uncommitted pages in a disposable child, then terminate without closing.
    child = subprocess.run(
        [
            sys.executable,
            "-c",
            """
import sqlite3,os,sys
db=sqlite3.connect(sys.argv[1])
assert db.execute("pragma journal_mode").fetchone()==('delete',)
db.execute('pragma cache_size=3')
db.execute('begin immediate')
db.execute('delete from intents')
db.execute('create table temporary_work(x blob)')
for i in range(60):db.execute('insert into temporary_work values (zeroblob(8192))')
os._exit(23)
""",
            str(db),
        ]
    )
    assert child.returncode == 23
    journal = Path(str(db) + "-journal")
    assert journal.read_bytes()[:8] == bytes.fromhex("d9d505f920a163d7")
    with patch.object(Path, "lstat", recheck.recheck):
        assert ledger.prepare(scope) == claim
    assert not journal.exists()
    assert ledger.recover(claim)
    with sqlite3.connect(db) as con:
        assert con.execute("pragma integrity_check").fetchone() == ("ok",)
        assert not con.execute(
            "select 1 from sqlite_master where name='temporary_work'"
        ).fetchone()
    con.close()
    print("Interrupted transaction rolled back, original claim recovered, integrity OK")
    op = "a" * 64
    producer = ledger.producer_database(op, create=True)
    real = Path.lstat
    for target in [db, producer]:
        sidecar = Path(str(target) + "-journal")
        calls = []

        def simulate(path):
            if path == sidecar:
                calls.append(path)
                if len(calls) == 1:
                    return SimpleNamespace(
                        st_nlink=0, st_uid=os.getuid(), st_mode=stat.S_IFREG | 0o600
                    )
            return real(path)

        # Apply the model at each explicit rollback journal callsite only.
        def lookup(path):
            if path == sidecar:
                return recheck.recheck(path)
            return real(path)

        with (
            patch.object(recheck, "original", simulate),
            patch.object(Path, "lstat", lookup),
        ):
            assert ledger.producer_database(op) == producer
        assert len(calls) == 2
    print("Both ledger and producer loops handled simulated zero links then absence")

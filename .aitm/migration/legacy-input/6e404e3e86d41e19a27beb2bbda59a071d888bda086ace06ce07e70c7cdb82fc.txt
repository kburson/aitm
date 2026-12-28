import os
import stat
import sqlite3
import tempfile
import threading
import collections
import json
from pathlib import Path

with tempfile.TemporaryDirectory() as root:
    db = Path(root) / "dispatch.sqlite3"
    db.touch(mode=0o600)
    journal = str(db) + "-journal"
    obs = collections.Counter()
    done = threading.Event()

    def sample():
        while not done.is_set():
            try:
                s = os.lstat(journal)
            except FileNotFoundError:
                continue
            obs[
                str(
                    (
                        stat.S_ISREG(s.st_mode),
                        s.st_uid == os.getuid(),
                        oct(stat.S_IMODE(s.st_mode)),
                        s.st_nlink,
                    )
                )
            ] += 1

    con = sqlite3.connect(db)
    print(con.execute("pragma journal_mode").fetchone(), flush=True)
    con.execute("create table t (n integer)")
    thread = threading.Thread(target=sample)
    thread.start()
    try:
        for i in range(3000):
            with con:
                con.execute("insert into t values (?)", (i,))
    finally:
        done.set()
        thread.join()
        con.close()
    print(json.dumps(obs))

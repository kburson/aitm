"""Minimal story/request ownership fixture. Run as a separate recorder process."""
import json
from pathlib import Path
import sqlite3
import sys

def connect(path):
    db = sqlite3.connect(path)
    db.execute("PRAGMA synchronous=FULL")
    db.execute("""CREATE TABLE IF NOT EXISTS events(
        event TEXT PRIMARY KEY, story TEXT NOT NULL, assignment TEXT NOT NULL,
        request TEXT NOT NULL, kind TEXT NOT NULL, disposition TEXT)""")
    return db

def event(path, story, assignment, request, kind):
    db = connect(path)
    identity = ":".join((story, assignment, request, kind))
    with db:
        db.execute("BEGIN IMMEDIATE")
        existing = db.execute("SELECT disposition FROM events WHERE event=?", (identity,)).fetchone()
        if existing:
            return {"event": identity, "committed": True, "replay": True, "disposition": existing[0]}
        (released,) = db.execute(
            "SELECT EXISTS(SELECT 1 FROM events WHERE story=? AND assignment=? AND kind='release')",
            (story, assignment)).fetchone()
        (opened,) = db.execute(
            "SELECT EXISTS(SELECT 1 FROM events WHERE story=? AND assignment=? AND request=? AND kind='block')",
            (story, assignment, request)).fetchone()
        (closed,) = db.execute(
            "SELECT EXISTS(SELECT 1 FROM events WHERE story=? AND assignment=? AND request=? AND kind IN ('reply','cancel'))",
            (story, assignment, request)).fetchone()
        match kind, bool(released), bool(opened), bool(closed):
            case "assignment", False, _, _: disposition = "active"
            case "block", False, False, False: disposition = "story-blocked"
            case "reply", True, True, False: disposition = "late-reply-no-resume"
            case "reply", False, True, False: disposition = "resume-assignment"
            case "cancel", False, True, False: disposition = "request-canceled"
            case "release", False, _, _: disposition = "assignment-ended"
            case _: return {"event": identity, "committed": False, "disposition": "unmatched"}
        db.execute("INSERT INTO events VALUES (?,?,?,?,?,?)",
                   (identity, story, assignment, request, kind, disposition))
    # The acknowledgement follows the commit and an independent connection readback.
    readback = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    assert readback.execute("SELECT disposition FROM events WHERE event=?", (identity,)).fetchone() == (disposition,)
    return {"event": identity, "committed": True, "replay": False, "disposition": disposition}

if __name__ == "__main__":
    print(json.dumps(event(Path(sys.argv[1]), *sys.argv[2:])))

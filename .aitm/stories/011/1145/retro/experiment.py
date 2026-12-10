"""#1145 disposable SQLite durability experiment, using draft #1142 validation."""

from contextlib import closing
import hashlib
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile

from capture_audit import check_capture


def encode(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"))


def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()


def source_rows():
    rows = []
    for cursor, kind in enumerate(("start", "user-block", "user-unblock", "end"), 1):
        row = {
            "cursor": cursor, "id": f"event-{cursor}", "kind": kind,
            "at_utc": f"2026-12-10T00:00:0{cursor}.000Z",
        }
        if kind.startswith("user-"):
            row["request"] = "request-1"
        rows.append(row)
    return rows


def connect(file):
    connection = sqlite3.connect(file, isolation_level=None)
    connection.execute("PRAGMA journal_mode=DELETE")
    connection.execute("PRAGMA synchronous=FULL")
    return closing(connection)


def seal_source(file, rows):
    with connect(file) as db:
        db.execute("CREATE TABLE witness (id TEXT PRIMARY KEY, cursor INTEGER UNIQUE, digest TEXT)")
        db.execute("CREATE TABLE sealed_window (first_cursor INTEGER, terminal_cursor INTEGER)")
        db.execute("BEGIN IMMEDIATE")
        for row in rows:
            db.execute(
                "INSERT INTO witness VALUES (?, ?, ?)",
                (row["id"], row["cursor"], digest(encode(row))),
            )
        db.execute(
            "INSERT INTO sealed_window VALUES (?, ?)",
            (rows[0]["cursor"], rows[-1]["cursor"]),
        )
        db.execute("COMMIT")


def initialize(root):
    root.mkdir()
    subprocess.run(
        [sys.executable, str(Path(__file__).resolve()), "seal-source", str(root / "producer")],
        check=True,
    )
    for name in ("outbox", "planning"):
        with connect(root / name) as db:
            db.execute(
                "CREATE TABLE event (id TEXT PRIMARY KEY, cursor INTEGER UNIQUE, "
                "payload TEXT NOT NULL)"
            )
            db.execute("CREATE TABLE head (value INTEGER NOT NULL)")
            db.execute("INSERT INTO head VALUES (0)")


def put(file, row, expected=None, fault=None):
    with connect(file) as db:
        db.execute("BEGIN IMMEDIATE")
        payload = encode(row)
        retained = db.execute(
            "SELECT payload FROM event WHERE id=? OR cursor=?",
            (row["id"], row["cursor"]),
        ).fetchall()
        if retained:
            result = "already-committed" if retained == [(payload,)] else "conflicting-bytes"
            db.execute("ROLLBACK")
            return result
        head = db.execute("SELECT value FROM head").fetchone()[0]
        if expected is not None and head != expected:
            db.execute("ROLLBACK")
            return "stale-head"
        db.execute("INSERT INTO event VALUES (?, ?, ?)", (row["id"], row["cursor"], payload))
        db.execute("UPDATE head SET value=value+1")
        if fault == "before-commit":
            os._exit(71)
        db.execute("COMMIT")
        if fault == "after-commit":
            os._exit(72)
        return "committed"


def invoke(file, row, expected=None, fault=None):
    command = [sys.executable, str(Path(__file__).resolve()), "put",
               str(file), encode(row), encode(expected), encode(fault)]
    call = subprocess.run(command, capture_output=True, text=True, check=False)
    assert not call.stderr, call.stderr
    if call.returncode:
        assert call.returncode in (71, 72) and not call.stdout
        return f"no-ack-{call.returncode}"
    return call.stdout.strip()


def read(file):
    with connect(file) as db:
        return [json.loads(payload) for (payload,) in db.execute(
            "SELECT payload FROM event ORDER BY cursor"
        )]


def publisher_head(file):
    with connect(file) as db:
        return db.execute("SELECT value FROM head").fetchone()[0]


def compete(file):
    with connect(file) as db:
        db.execute("UPDATE head SET value=value+1")


def publish(root, row, expected, fault=None):
    if not (root / "publisher.online").exists():
        return "unavailable"
    return put(root / "planning", row, expected, fault)


def replay(root, expected=None):
    file = root / "planning"
    statuses = []
    for row in read(root / "outbox"):
        head = publisher_head(file) if expected is None else expected
        result = publish(root, row, head)
        statuses.append(result)
        if result in {"unavailable", "stale-head", "conflicting-bytes"}:
            break
    return statuses


def assess(root, use_export_cursor=False, extra=()):
    with connect(root / "producer") as db:
        first, last = db.execute(
            "SELECT first_cursor, terminal_cursor FROM sealed_window"
        ).fetchone()
        witness = dict(db.execute("SELECT id, digest FROM witness"))
    rows = read(root / "planning")
    if use_export_cursor:
        last = rows[-1]["cursor"]
    try:
        pair = check_capture({"first_cursor": first, "last_cursor": last, "records": rows + list(extra)})
    except ValueError as exc:
        return f"capture-fault: {exc}"
    if any(witness.get(row["id"]) != digest(encode(row)) for row in rows):
        return "capture-fault: producer digest disagrees"
    return f"complete: {pair[0][0]['id']}->{pair[0][1]['id']}"


def chain(rows):
    previous = "genesis"
    links = []
    for row in rows:
        previous = digest(f"{previous}:{encode(row)}")
        links.append(previous)
    return links


def report(case, observed, expected):
    assert observed == expected, (case, observed, expected)
    print(f"{case} | {encode(observed)}")


def run(directory):
    rows = source_rows()
    complete = "complete: event-2->event-3"
    gap = "capture-fault: missing capture events"

    def fixture(name):
        root = directory / name
        initialize(root)
        return root

    root = fixture("direct-before")
    direct = root / "planning"
    report("direct crash before commit", [invoke(direct, rows[0], 0, "before-commit"),
                                         len(read(direct)), publisher_head(direct)],
           ["no-ack-71", 0, 0])
    report("direct retry from original producer", [invoke(direct, rows[0], 0),
                                                    len(read(direct))], ["committed", 1])

    root = fixture("direct-after")
    direct = root / "planning"
    report("direct crash after commit before ack", [invoke(direct, rows[0], 0, "after-commit"),
                                                   len(read(direct)), publisher_head(direct)],
           ["no-ack-72", 1, 1])
    report("direct lost ack retry with stale head", [invoke(direct, rows[0], 0),
                                                     len(read(direct)), publisher_head(direct)],
           ["already-committed", 1, 1])
    conflict = {**rows[0], "at_utc": "2026-12-10T00:00:00.000Z"}
    report("direct duplicate identity conflicting bytes",
           [invoke(direct, conflict, 1), read(direct) == rows[:1]], ["conflicting-bytes", True])

    root = fixture("direct-unavailable")
    (root / "publisher.online").touch()
    for expected, row in enumerate(rows[:-1]):
        assert publish(root, row, expected) == "committed"
    (root / "publisher.online").unlink()
    report("direct unavailable with no sender retry",
           [publish(root, rows[-1], 3), [r["cursor"] for r in read(root / "planning")],
            len(read(root / "outbox")), assess(root)],
           ["unavailable", [1, 2, 3], 0, gap])
    (root / "publisher.online").touch()
    report("direct sender retries when publisher returns",
           [publish(root, rows[-1], 3), assess(root)], ["committed", complete])

    root = fixture("outbox")
    queue = root / "outbox"
    planner = root / "planning"
    assert put(queue, rows[0]) == put(queue, rows[1]) == "committed"
    report("user unblock crash before outbox commit",
           [invoke(queue, rows[2], fault="before-commit"), [r["cursor"] for r in read(queue)]],
           ["no-ack-71", [1, 2]])
    report("user unblock source retry commits before ack",
           [invoke(queue, rows[2], fault="after-commit"), [r["cursor"] for r in read(queue)]],
           ["no-ack-72", [1, 2, 3]])
    report("user unblock duplicate acknowledges original",
           [invoke(queue, rows[2]), [r["cursor"] for r in read(queue)]],
           ["already-committed", [1, 2, 3]])
    conflicting_unblock = {**rows[2], "request": "request-2"}
    report("user unblock conflicting bytes refused",
           [invoke(queue, conflicting_unblock), read(queue)[2] == rows[2]],
           ["conflicting-bytes", True])
    report("terminal outbox ack while publisher unavailable",
           [invoke(queue, rows[-1]), replay(root), len(read(planner)), len(read(queue))],
           ["committed", ["unavailable"], 0, 4])
    (root / "publisher.online").touch()
    prior = publisher_head(planner)
    compete(planner)
    report("competing expected-head write holds publication",
           [replay(root, prior), publisher_head(planner), len(read(planner)), len(read(queue))],
           [["stale-head"], 1, 0, 4])
    report("publisher restart after commit before ack with retained outbox",
           [invoke(planner, read(queue)[0], 1, "after-commit"), len(read(planner)), len(read(queue))],
           ["no-ack-72", 1, 4])
    report("publisher retry from retained outbox",
           [replay(root), read(planner) == rows, assess(root)],
           [["already-committed", "committed", "committed", "committed"], True, complete])
    report("repeat all publisher writes",
           [replay(root), len(read(planner)), publisher_head(planner)],
           [["already-committed"] * 4, 4, 5])
    report("validator tolerates exact duplicate and rejects divergent duplicate",
           [assess(root, extra=[rows[2]]), assess(root, extra=[conflicting_unblock])],
           [complete, "capture-fault: conflicting capture event replay"])

    for name, missing in (("middle", 3), ("tail", 4)):
        root = fixture(name)
        actual = [row for row in rows if row["cursor"] != missing]
        for row in actual:
            assert put(root / "planning", row) == "committed"
        with connect(root / "producer") as db:
            cursors = list(db.execute("SELECT * FROM sealed_window").fetchone())
        report(f"missing {name} with independent producer cursor",
               [cursors, [r["cursor"] for r in read(root / "planning")], assess(root)],
               [[1, 4], [r["cursor"] for r in actual], gap])
        if name == "tail":
            report("missing tail still verifies retained hash prefix",
                   [chain(read(root / "planning")) == chain(rows)[:3],
                    assess(root, use_export_cursor=True)],
                   [True, "capture-fault: missing pickup or terminal checkpoint"])
        (root / "publisher.online").touch()
        report(f"missing {name} remains a fault without replayable bytes",
               [replay(root), assess(root)], [[], gap])
        assert put(root / "outbox", rows[missing - 1]) == "committed"
        report(f"missing {name} repairs from replayable original bytes",
               [replay(root), read(root / "planning") == rows, assess(root)],
               [["committed"], True, complete])

    root = fixture("altered")
    for row in [*rows[:3], {**rows[-1], "at_utc": "2026-12-10T00:00:05.000Z"}]:
        assert put(root / "planning", row) == "committed"
    report("contiguous export with altered terminal bytes",
           assess(root), "capture-fault: producer digest disagrees")

    root = fixture("unpaired")
    for row in [*rows[:2], {**rows[2], "request": "request-2"}, rows[-1]]:
        assert put(root / "planning", row) == "committed"
    report("contiguous wrong-request unblock",
           assess(root), "capture-fault: unblock has no recorded user block")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        _, operation, path, *arguments = sys.argv
        if operation == "seal-source":
            seal_source(Path(path), source_rows())
        else:
            assert operation == "put"
            row, head, fault = map(json.loads, arguments)
            print(put(Path(path), row, head, fault))
    else:
        with tempfile.TemporaryDirectory(prefix="aitm-1145-") as work:
            run(Path(work))

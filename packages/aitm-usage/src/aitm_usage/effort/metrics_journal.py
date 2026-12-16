"""Private, installation-owned SQLite journal. One dedicated connection per writer."""

from sqlite3 import Connection
from typing import Literal

from ..sqlite_storage import SQLiteStorage
from .metrics_capture import ACK, Authority, decode, digest, natural, require, validate

_SCHEMA = """
CREATE TABLE IF NOT EXISTS plans(revision TEXT PRIMARY KEY, raw BLOB UNIQUE);
CREATE TABLE IF NOT EXISTS bindings(
  session TEXT, revision TEXT, producer TEXT, start INTEGER, stop INTEGER,
  PRIMARY KEY(revision,producer), UNIQUE(session,start));
CREATE UNIQUE INDEX IF NOT EXISTS active ON bindings(session) WHERE stop IS NULL;
CREATE TABLE IF NOT EXISTS switches(session TEXT, boundary INTEGER, PRIMARY KEY(session,boundary));
CREATE TABLE IF NOT EXISTS gaps(revision TEXT, reason TEXT, PRIMARY KEY(revision,reason));
CREATE TABLE IF NOT EXISTS terminal(revision TEXT,producer TEXT,raw BLOB, PRIMARY KEY(revision,producer));
CREATE TABLE IF NOT EXISTS facts(
  revision TEXT, producer TEXT, seq INTEGER, event TEXT UNIQUE, occurrence TEXT UNIQUE,
  at_ms INTEGER, kind TEXT, story INTEGER, operation TEXT, raw BLOB, PRIMARY KEY(revision,producer,seq));
"""


class MetricsJournal:
    def __init__(self, db: Connection, authority: Authority):
        self.db = db
        self.authority = authority
        db.executescript(_SCHEMA)

    def enroll(self, plan: bytes) -> None:
        p = decode(plan, "PlanRevision")
        require(self.authority.authorize(plan) is True)
        with SQLiteStorage.transaction(self.db, write=True) as db:
            db.execute(
                "INSERT OR IGNORE INTO plans VALUES (?,?)", (p["revision"], plan)
            )
            require(db.execute("SELECT 1 FROM plans WHERE raw=?", (plan,)).fetchone())

    def bind(self, plan: bytes, roster: dict[str, str], boundary: int) -> bool:
        """Atomically close old sessions even when a new revision is refused."""
        p = decode(plan, "PlanRevision")
        require(natural(boundary) and roster.keys() == set(p["producers"]))
        require(
            all(isinstance(s, str) and s for s in roster.values())
            and len(set(roster.values())) == len(roster)
        )
        rev = p["revision"]
        with SQLiteStorage.transaction(self.db, write=True) as db:
            allowed = (
                self.authority.authorize(plan) is True and boundary >= p["effective_ms"]
            )
            existing = db.execute(
                "SELECT producer,session,start,stop FROM bindings WHERE revision=?",
                (rev,),
            ).fetchall()
            if existing:
                return allowed and set(existing) == {
                    (key, digest(value.encode()), boundary, None)
                    for key, value in roster.items()
                }
            pending = []
            for producer, native in roster.items():
                session = digest(native.encode())
                old = db.execute(
                    "SELECT revision,producer,start,stop FROM bindings WHERE session=? ORDER BY start DESC LIMIT 1",
                    (session,),
                ).fetchone()
                if old:
                    prior, prior_producer, start, stop = old
                    if (
                        boundary <= start
                        or db.execute(
                            "SELECT 1 FROM facts WHERE revision=? AND producer=? AND at_ms>?",
                            (prior, prior_producer, boundary),
                        ).fetchone()
                    ):
                        db.execute(
                            "INSERT OR IGNORE INTO gaps VALUES (?, 'clock_reversal')",
                            (prior,),
                        )
                        allowed = False
                        continue
                    allowed &= (
                        start < boundary == p["effective_ms"]
                        and p.get("predecessor") == prior
                    )
                    if stop is None:
                        db.execute(
                            "UPDATE bindings SET stop=? WHERE session=? AND stop IS NULL",
                            (boundary, session),
                        )
                    if db.execute(
                        "SELECT 1 FROM switches WHERE session=? AND boundary>=?",
                        (session, boundary),
                    ).fetchone():
                        allowed = False
                pending.append((session, rev, producer, boundary))
            if not allowed:
                db.executemany(
                    "INSERT OR IGNORE INTO switches VALUES (?,?)",
                    [(s, boundary) for s, *_ in pending],
                )
                db.execute(
                    "INSERT OR IGNORE INTO gaps VALUES (?, 'switch_gap')", (rev,)
                )
                return False
            db.execute("INSERT OR IGNORE INTO plans VALUES (?,?)", (rev, plan))
            require(db.execute("SELECT 1 FROM plans WHERE raw=?", (plan,)).fetchone())
            db.executemany("INSERT INTO bindings VALUES (?,?,?,?,NULL)", pending)
            return True

    def hold(self, plan, reason):
        with SQLiteStorage.transaction(self.db, write=True) as db:
            db.execute(
                "INSERT OR IGNORE INTO gaps VALUES (?,?)",
                (decode(plan, "PlanRevision")["revision"], reason),
            )

    def append(self, fact: bytes) -> Literal["stored", "duplicate", "quarantined"]:
        try:
            f = decode(fact, "Fact")
        except ValueError:
            return "quarantined"
        rev = f["plan"]
        with SQLiteStorage.transaction(self.db, write=True) as db:
            try:
                stored = db.execute(
                    "SELECT raw FROM plans WHERE revision=?", (rev,)
                ).fetchone()
                require(
                    stored
                    and self.authority.authorize(stored[0]) is True
                    and self.authority.authorize(fact) is True
                )
                validate(f, decode(stored[0], "PlanRevision"))
                existing = db.execute(
                    "SELECT raw FROM facts WHERE event=? OR occurrence=?",
                    (f["event"], f["occurrence"]),
                ).fetchall()
                if existing:
                    require(existing == [(fact,)])
                    return "duplicate"
                self._admit(f, decode(stored[0], "PlanRevision")["scope"]["story"])
            except ValueError:
                db.execute(
                    "INSERT OR IGNORE INTO gaps VALUES (?, 'quarantined')", (rev,)
                )
                return "quarantined"
            db.execute(
                "INSERT INTO facts VALUES (?,?,?,?,?,?,?,?,?,?)",
                (
                    rev,
                    f["producer"],
                    f["sequence"],
                    f["event"],
                    f["occurrence"],
                    f["at_ms"],
                    f["kind"],
                    f["scope"]["story"],
                    f.get("operation"),
                    fact,
                ),
            )
            return "stored"

    def _admit(self, f, selected):
        db = self.db
        key = f["plan"], f["producer"]
        when = f["at_ms"]
        binding = db.execute(
            "SELECT start,stop FROM bindings WHERE revision=? AND producer=?", key
        ).fetchone()
        require(
            binding and binding[0] <= when and (binding[1] is None or when < binding[1])
        )
        last = db.execute(
            "SELECT seq,at_ms,raw FROM facts WHERE revision=? AND producer=? ORDER BY seq DESC LIMIT 1",
            key,
        ).fetchone()
        if last:
            require(
                f["sequence"] == last[0] + 1
                and when >= last[1]
                and f["previous"] == digest(last[2])
            )
        else:
            require(f["sequence"] == 1 and f["previous"] is None)
        story = f["scope"]["story"]
        if story != selected:
            require(
                db.execute(
                    "SELECT 1 FROM facts WHERE revision=? AND story=? AND kind='pickup' AND at_ms<=?",
                    (f["plan"], selected, when),
                ).fetchone()
            )
        pickup = db.execute(
            "SELECT at_ms FROM facts WHERE revision=? AND story=? AND kind='pickup'",
            (f["plan"], story),
        ).fetchone()
        if f["kind"] == "pickup":
            require(not pickup and (story != selected or when == binding[0]))
        else:
            require(pickup and pickup[0] <= when)
        if f["kind"] == "notification":
            require(
                not db.execute(
                    "SELECT 1 FROM facts WHERE revision=? AND kind='notification' AND operation=?",
                    (f["plan"], f["operation"]),
                ).fetchone()
            )
        if f["kind"] in ACK:
            require(any(self._intent(f, event) for event in f.get("causes", [])))

    def _intent(self, f, event):
        row = self.db.execute(
            "SELECT raw FROM facts WHERE event=? AND kind='notification' AND revision=? AND at_ms<=?",
            (event, f["plan"], f["at_ms"]),
        ).fetchone()
        if not row:
            return False
        intent = decode(row[0], "Fact")
        return all(
            f[k] == intent[k] for k in ("route", "operation", "attempt", "scope")
        )

    def registered(self, plan, roster):
        return bool(roster) and set(
            self.db.execute(
                "SELECT producer,session FROM bindings JOIN plans USING(revision) WHERE plans.raw=?",
                (plan,),
            )
        ) == {(k, digest(v.encode())) for k, v in roster.items()}

    def terminal_pin(self, plan, producer):
        """Persist the first authenticated terminal pin, even for an incomplete prefix."""
        revision = decode(plan, "PlanRevision")["revision"]
        current = self.authority.checkpoint(plan, producer)
        with SQLiteStorage.transaction(self.db, write=True) as db:
            if current:
                check = decode(current, "Checkpoint")
                require(check["plan"] == revision and check["producer"] == producer)
                db.execute(
                    "INSERT OR IGNORE INTO terminal VALUES (?,?,?)",
                    (revision, producer, current),
                )
            saved = db.execute(
                "SELECT raw FROM terminal WHERE revision=? AND producer=?",
                (revision, producer),
            ).fetchone()
            require(not current or saved[0] == current)
            return (saved[0] if saved else None), bool(current)

    def read(self, plan: bytes, producer: str, after: int) -> tuple[bytes, ...]:
        p = decode(plan, "PlanRevision")
        require(self.authority.authorize(plan) is True and natural(after))
        rows = self.db.execute(
            "SELECT facts.raw FROM facts JOIN plans USING(revision) WHERE plans.raw=? AND producer=? ORDER BY seq",
            (plan, producer),
        )
        result = tuple(raw for (raw,) in rows)
        previous = None
        for seq, raw in enumerate(result, 1):
            require(self.authority.authorize(raw) is True)
            f = decode(raw, "Fact")
            validate(f, p)
            require(
                f["producer"] == producer
                and f["sequence"] == seq
                and f["previous"] == previous
            )
            previous = digest(raw)
        return result[after:]

    def reasons(self, plan):
        return {
            r
            for (r,) in self.db.execute(
                "SELECT reason FROM gaps WHERE revision=?",
                (decode(plan, "PlanRevision")["revision"],),
            )
        }

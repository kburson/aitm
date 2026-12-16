"""Private, installation-owned SQLite journal. One dedicated connection per writer.

Event and occurrence IDs must be globally unique, including across projects
and revisions. Core resolves causes by bare event ID over the entire lineage.
Producer sequence numbers and previous hashes restart per revision.
"""

from sqlite3 import Connection
from typing import Literal

from ..sqlite_storage import SQLiteStorage
from .metrics_capture import ACK, Authority, decode, digest, natural, require, validate

_SCHEMA = """
CREATE TABLE IF NOT EXISTS plans(revision TEXT PRIMARY KEY, raw BLOB UNIQUE);
CREATE TABLE IF NOT EXISTS lineage(revision TEXT PRIMARY KEY, prior TEXT UNIQUE);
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

    def lineage(self, plan: bytes) -> tuple[bytes, ...]:
        """Newest first. Only verified continuations share the original cycle."""
        result = []
        while plan:
            require(self.authority.authorize(plan) is True and plan not in result)
            result.append(plan)
            row = self.db.execute(
                "SELECT raw FROM plans JOIN lineage ON plans.revision=lineage.prior WHERE lineage.revision=?",
                (decode(plan, "PlanRevision")["revision"],),
            ).fetchone()
            plan = row[0] if row else None
        return tuple(result)

    def _prior(self, p, boundary):
        if "predecessor" not in p:
            return None
        prior = p["predecessor"]
        row = self.db.execute(
            "SELECT raw FROM plans JOIN bindings USING(revision) WHERE revision=?",
            (prior,),
        ).fetchone()
        require(row and self.authority.authorize(row[0]) is True)
        old = decode(row[0], "PlanRevision")
        require(old["effective_ms"] < boundary == p["effective_ms"])
        if old["cycle"] != p["cycle"] or any(
            old["scope"][key] != p["scope"][key] for key in ("project", "root", "story")
        ):
            return None
        require(old["clock"] == p["clock"])
        require(
            not self.db.execute(
                "SELECT 1 FROM lineage WHERE prior=?", (prior,)
            ).fetchone()
        )
        require(
            not self.db.execute(
                "SELECT 1 FROM facts WHERE revision=? AND at_ms>=?", (prior, boundary)
            ).fetchone()
        )
        require(self._pickup(self.lineage(row[0]), p["scope"]["story"], boundary))
        return prior

    def bind(self, plan: bytes, roster: dict[str, str], boundary: int) -> bool:
        return self.admit(plan, roster, boundary) in {"stored", "duplicate"}

    def admit(
        self,
        plan: bytes,
        roster: dict[str, str],
        boundary: int,
        *,
        continuation=None,
        observation=None,
    ) -> str:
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
                "SELECT producer,session,start FROM bindings WHERE revision=?",
                (rev,),
            ).fetchall()
            if existing:
                linked = db.execute(
                    "SELECT 1 FROM lineage WHERE revision=?", (rev,)
                ).fetchone()
                if (
                    allowed
                    and (continuation is None or continuation == bool(linked))
                    and set(existing)
                    == {
                        (key, digest(value.encode()), boundary)
                        for key, value in roster.items()
                    }
                    and db.execute(
                        "SELECT 1 FROM plans WHERE raw=?", (plan,)
                    ).fetchone()
                ):
                    if isinstance(observation, bytes):
                        return self._append(observation)
                    return observation or "duplicate"
                db.execute(
                    "INSERT OR IGNORE INTO gaps VALUES (?, 'switch_gap')", (rev,)
                )
                return "switch_gap"
            try:
                prior_revision = self._prior(p, boundary)
                if continuation is not None:
                    require(continuation == (prior_revision is not None))
            except ValueError:
                prior_revision = None
                allowed = False
            if continuation and not allowed:
                db.execute(
                    "INSERT OR IGNORE INTO gaps VALUES (?, 'switch_gap')", (rev,)
                )
                return "switch_gap"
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
                    "INSERT OR IGNORE INTO gaps SELECT revision, 'switch_gap' FROM bindings WHERE session=? AND stop=?",
                    [(s, boundary) for s, *_ in pending],
                )
                db.executemany(
                    "INSERT OR IGNORE INTO switches VALUES (?,?)",
                    [(s, boundary) for s, *_ in pending],
                )
                db.execute(
                    "INSERT OR IGNORE INTO gaps VALUES (?, 'switch_gap')", (rev,)
                )
                return "switch_gap"
            if observation is not None and not isinstance(observation, bytes):
                return observation
            db.execute("INSERT OR IGNORE INTO plans VALUES (?,?)", (rev, plan))
            require(db.execute("SELECT 1 FROM plans WHERE raw=?", (plan,)).fetchone())
            if prior_revision:
                db.execute("INSERT INTO lineage VALUES (?,?)", (rev, prior_revision))
                db.execute(
                    "UPDATE bindings SET stop=? WHERE revision=? AND stop IS NULL",
                    (boundary, prior_revision),
                )
            db.executemany("INSERT INTO bindings VALUES (?,?,?,?,NULL)", pending)
            if observation is not None:
                result = self._append(observation)
                if result == "quarantined":
                    # Keep the prior stop and the gap, never a half-enrolled pickup.
                    db.execute("DELETE FROM bindings WHERE revision=?", (rev,))
                return result
            return "stored"

    def hold(self, plan, reason):
        with SQLiteStorage.transaction(self.db, write=True) as db:
            db.execute(
                "INSERT OR IGNORE INTO gaps VALUES (?,?)",
                (decode(plan, "PlanRevision")["revision"], reason),
            )

    def append(self, fact: bytes) -> Literal["stored", "duplicate", "quarantined"]:
        with SQLiteStorage.transaction(self.db, write=True):
            return self._append(fact)

    def _append(self, fact: bytes) -> Literal["stored", "duplicate", "quarantined"]:
        db = self.db
        try:
            f = decode(fact, "Fact")
        except ValueError:
            return "quarantined"
        rev = f["plan"]
        try:
            stored = db.execute(
                "SELECT raw FROM plans WHERE revision=?", (rev,)
            ).fetchone()
            if not stored:
                return "quarantined"
            require(
                self.authority.authorize(stored[0]) is True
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
            self._admit(f, stored[0])
        except ValueError:
            db.execute("INSERT OR IGNORE INTO gaps VALUES (?, 'quarantined')", (rev,))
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

    def _pickup(self, plans, story, when):
        for plan in plans:
            rev = decode(plan, "PlanRevision")["revision"]
            row = self.db.execute(
                "SELECT raw FROM facts WHERE revision=? AND story=? AND kind='pickup'",
                (rev, story),
            ).fetchone()
            if row:
                require(
                    self.authority.authorize(row[0]) is True
                    and decode(row[0], "Fact")["at_ms"] <= when
                )
                return True
        return False

    def _admit(self, f, plan):
        selected = decode(plan, "PlanRevision")["scope"]["story"]
        plans = self.lineage(plan)
        revisions = {decode(raw, "PlanRevision")["revision"] for raw in plans}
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
            if when < last[1]:
                db.execute(
                    "INSERT OR IGNORE INTO gaps VALUES (?, 'clock_reversal')",
                    (f["plan"],),
                )
                raise ValueError("clock reversal")
            require(f["sequence"] == last[0] + 1 and f["previous"] == digest(last[2]))
        else:
            require(f["sequence"] == 1 and f["previous"] is None)
        story = f["scope"]["story"]
        if story != selected:
            require(self._pickup(plans, selected, when))
        pickup = self._pickup(plans, story, when)
        if f["kind"] == "pickup":
            require(not pickup and (story != selected or when == binding[0]))
        else:
            require(pickup)
        if f["kind"] == "notification" or f["kind"] in ACK:
            for revision in revisions:
                require(
                    not db.execute(
                        "SELECT 1 FROM facts WHERE revision=? AND story=? AND operation=? AND kind=?",
                        (revision, story, f["operation"], f["kind"]),
                    ).fetchone()
                )
        if f["kind"] in ACK:
            require(
                any(self._intent(f, event, revisions) for event in f.get("causes", []))
            )

    def _intent(self, f, event, revisions):
        row = self.db.execute(
            "SELECT raw FROM facts WHERE event=? AND kind='notification' AND at_ms<=?",
            (event, f["at_ms"]),
        ).fetchone()
        if not row or self.authority.authorize(row[0]) is not True:
            return False
        intent = decode(row[0], "Fact")
        return (
            intent["plan"] in revisions
            and intent["scope"]["story"] == f["scope"]["story"]
            and all(f[k] == intent[k] for k in ("route", "operation", "attempt"))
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

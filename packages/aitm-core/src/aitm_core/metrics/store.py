"""Private append-only close ledger. Use a dedicated connection per caller."""

import json
from contextlib import contextmanager
from hashlib import sha256
from sqlite3 import Connection

import rfc8785

from .codec import TrustedPin, decode
from .contract import VERSION, Scope


def digest(raw: bytes) -> str:
    return sha256(raw).hexdigest()


def population(scope: Scope) -> bytes:
    return rfc8785.dumps([scope.project, scope.root, scope.story])


def verify(raw: bytes, manifest: bytes, pin: str):
    scope = Scope.model_validate_json(rfc8785.dumps(json.loads(raw)["report"]["scope"]))
    report = decode(
        raw,
        TrustedPin(
            project=scope.project,
            root=scope.root,
            story=scope.story,
            tree=scope.tree,
            version=VERSION,
            digest=pin,
        ),
    )
    if report.manifest != digest(manifest):
        raise ValueError("manifest_mismatch")
    return report


class Store:
    def __init__(self, db: Connection):
        self.db = db
        db.executescript("""
        CREATE TABLE IF NOT EXISTS owners(project TEXT,story INTEGER,lineage BLOB,PRIMARY KEY(project,story));
        CREATE TABLE IF NOT EXISTS frozen(key TEXT PRIMARY KEY, slot BLOB UNIQUE, raw BLOB);
        CREATE TABLE IF NOT EXISTS receipts(key TEXT PRIMARY KEY, raw BLOB UNIQUE);
        CREATE TABLE IF NOT EXISTS reports(scope BLOB,digest TEXT UNIQUE,raw BLOB,manifest BLOB UNIQUE);
        """)

    def lineage(self, scope: Scope):
        raw = self._one(
            "SELECT lineage FROM owners WHERE project=? AND story=?",
            scope.project,
            scope.story,
        )
        return json.loads(raw) if raw else []

    def claim(self, scope: Scope, lineage: list[str]):
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            previous = self.lineage(scope)
            if previous != lineage[: len(previous)]:
                raise ValueError("inactive_revision")
            self.db.execute(
                "INSERT OR REPLACE INTO owners VALUES (?,?,?)",
                (scope.project, scope.story, rfc8785.dumps(lineage)),
            )

    def owns(self, project: str, story: int) -> bool:
        return (
            self._one(
                "SELECT 1 FROM owners WHERE project=? AND story=?", project, story
            )
            is not None
        )

    def _one(self, sql, *args):
        row = self.db.execute(sql, args).fetchone()
        return row[0] if row else None

    @contextmanager
    def sending(self):
        """Serialize lookup and forwarding. A crash releases the SQLite lock.
        The committed intent survives. Host idempotency still covers lost replies.
        """
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            yield

    def save_intent(self, key: str, frozen: bytes):
        request = json.loads(frozen)
        slot = rfc8785.dumps(
            [request[k] for k in ("project", "root", "story", "cycle")]
        )
        with self.db:
            self.db.execute(
                "INSERT OR IGNORE INTO frozen VALUES (?,?,?)", (key, slot, frozen)
            )
            if self.intent(key) != frozen:
                raise ValueError("intent_conflict")

    def intent(self, key: str) -> bytes | None:
        return self._one("SELECT raw FROM frozen WHERE key=?", key)

    def save_receipt(self, key: str, receipt: bytes):
        with self.db:
            self.db.execute(
                "INSERT OR IGNORE INTO receipts VALUES (?,?)", (key, receipt)
            )
            if self.receipt(key) != receipt:
                raise ValueError("receipt_conflict")

    def receipt(self, key: str) -> bytes | None:
        return self._one("SELECT raw FROM receipts WHERE key=?", key)

    def current(self, scope: bytes) -> bytes | None:
        return self._one(
            "SELECT raw FROM reports WHERE scope=? ORDER BY rowid DESC LIMIT 1", scope
        )

    def export(self, pin: str) -> tuple[bytes, bytes]:
        pair = self.db.execute(
            "SELECT raw,manifest FROM reports WHERE digest=?", (pin,)
        ).fetchone()
        if not pair:
            raise ValueError("missing_revision")
        verify(*pair, pin)
        return tuple(pair)

    def seal(
        self, scope: bytes, predecessor: str | None, raw: bytes, manifest: bytes
    ) -> bool:
        pin = json.loads(raw)["digest"]
        report = verify(raw, manifest, pin)
        if population(report.scope) != scope or report.predecessor != predecessor:
            raise ValueError("lineage_mismatch")
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            current = self.current(scope)
            if current == raw:
                return True
            if (json.loads(current)["digest"] if current else None) != predecessor:
                return False
            if self._one("SELECT 1 FROM reports WHERE manifest=?", manifest):
                raise ValueError("superseded_manifest")
            self.db.execute(
                "INSERT INTO reports VALUES (?,?,?,?)", (scope, pin, raw, manifest)
            )
            return True

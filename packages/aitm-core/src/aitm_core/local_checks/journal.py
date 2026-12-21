"""Private single-operator check journal. No discovery, launch or workflow credit."""

import json
import os
import re
import sqlite3
import stat
from contextlib import closing, contextmanager
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
from secrets import token_hex
from typing import Literal
from uuid import UUID

from aitm_core.models.events import DIGEST
from aitm_core.models.operations import OperationFact

from .resolve import Snapshot


class Hold(ValueError):
    """Storage, identity or outcome is uncertain. Do not launch."""


class Stale(Hold):
    """An existing claim belongs to different inputs."""


class Execution(OperationFact):
    """Sanitized local measurements. No logs, arguments or environment values."""

    planning: str
    specification: DIGEST
    invocation: DIGEST
    started: int
    ended: int
    status: int
    failure: Literal["timeout", "output-limit"] | None
    stdout: DIGEST
    stderr: DIGEST
    report: DIGEST | None
    passes: int


class Receipt(OperationFact):
    """The runner supplies the digest of its separately checked evidence."""

    challenge: DIGEST
    passed: bool
    evidence: DIGEST
    execution: Execution | None = None


@dataclass(frozen=True)
class Disposition:
    receipt: Receipt
    replay: bool


@dataclass(frozen=True)
class Attempt:
    key: str
    snapshot: str
    spec: str
    challenge: str


_MAIN = {
    "identity": "(store TEXT, project TEXT)",
    "claims": "(key TEXT PRIMARY KEY, snapshot TEXT, spec TEXT, challenge TEXT UNIQUE)",
    "results": "(key TEXT PRIMARY KEY, receipt TEXT)",
}
_PIN = {"enrollment": "(store TEXT, project TEXT, history TEXT)"}


def _require(ok, reason="inconsistent private journal"):
    if not ok:
        raise Hold(reason)


def _uuid(value):
    _require(isinstance(value, str) and len(value) == 36, "invalid UUID")
    try:
        _require(str(UUID(value)) == value, "noncanonical UUID")
    except ValueError:
        raise Hold("invalid UUID") from None


def _owned(path, directory=False):
    info = path.lstat()
    correct = (
        stat.S_ISDIR(info.st_mode)
        if directory
        else stat.S_ISREG(info.st_mode) and info.st_nlink == 1
    )
    _require(
        correct and info.st_uid == os.getuid() and not info.st_mode & 0o077,
        "unsafe private storage",
    )


def _present(path):
    try:
        path.lstat()
    except FileNotFoundError:
        return False
    return True


def _paths(root, enrollment, create):
    _require(root != enrollment, "distinct directories required")
    paths = []
    for folder, name in ((root, "journal.sqlite3"), (enrollment, "enrollment.sqlite3")):
        _require(
            isinstance(folder, Path)
            and folder.is_absolute()
            and folder.resolve(strict=True) == folder,
            "explicit canonical directory required",
        )
        _owned(folder, True)
        for parent in (folder, *folder.parents):
            _require(
                not _present(parent / ".git")
                and not (_present(parent / "HEAD") and _present(parent / "objects")),
                "storage inside Git",
            )
        path = folder / name
        if create:
            _require(not _present(path), "already enrolled")
        else:
            _owned(path)
        for suffix in ("-wal", "-shm", "-journal"):
            _require(
                not _present(folder / (name + suffix)), "active or interrupted journal"
            )
        paths.append(path)
    _require(not root.samefile(enrollment), "directory alias")
    if create:
        for path in paths:
            os.close(os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600))
    return paths


def _history(db):
    # The enrolled head detects deletion or restoration of just one file.
    rows = [
        db.execute(f"SELECT * FROM {name} ORDER BY key").fetchall()
        for name in ("claims", "results")
    ]
    return sha256(json.dumps(rows).encode()).hexdigest()


def _schema(db, create):
    for schema, tables in (("main", _MAIN), ("pin", _PIN)):
        _require(db.execute(f"PRAGMA {schema}.journal_mode").fetchone() == ("delete",))
        if create:
            db.execute(f"PRAGMA {schema}.user_version=1")
            for name, columns in tables.items():
                db.execute(f"CREATE TABLE {schema}.{name}{columns}")
        _require(
            db.execute(f"PRAGMA {schema}.user_version").fetchone() == (1,),
            "unsupported journal version",
        )
        actual = db.execute(
            f"SELECT name,sql FROM {schema}.sqlite_schema WHERE sql IS NOT NULL ORDER BY name"
        ).fetchall()
        _require(
            actual
            == sorted((n, f"CREATE TABLE {n}{cols}") for n, cols in tables.items()),
            "unsupported journal schema",
        )


@dataclass(frozen=True)
class Journal:
    root: Path
    enrollment: Path
    project: str

    def create(self) -> None:
        """Explicit first enrollment only. An incomplete pair requires investigation."""
        with self._open(write=True, create=True):
            pass

    @contextmanager
    def _open(self, *, write, create=False):
        _uuid(self.project)
        try:
            main, pin = _paths(self.root, self.enrollment, create)
            suffix = "?mode=rw" if write else "?mode=ro"
            with (
                closing(
                    sqlite3.connect(main.as_uri() + suffix, uri=True, timeout=2)
                ) as db,
                db,
            ):
                db.execute("PRAGMA trusted_schema=OFF")
                db.execute("ATTACH DATABASE ? AS pin", (pin.as_uri() + suffix,))
                # A single rollback-journal transaction spans the ledger and enrollment.
                db.execute("BEGIN IMMEDIATE" if write else "BEGIN")
                _schema(db, create)
                if create:
                    store = token_hex(32)
                    db.execute(
                        "INSERT INTO identity VALUES (?,?)", (store, self.project)
                    )
                    db.execute(
                        "INSERT INTO pin.enrollment VALUES (?,?,?)",
                        (store, self.project, _history(db)),
                    )
                [(store, project)] = db.execute("SELECT * FROM identity")
                _require(
                    project == self.project
                    and db.execute("SELECT * FROM pin.enrollment").fetchall()
                    == [(store, project, _history(db))],
                    "wrong enrollment or lost history",
                )
                before = db.total_changes
                yield db
                if write and db.total_changes != before:
                    db.execute("UPDATE pin.enrollment SET history=?", (_history(db),))
        except Hold:
            raise
        except (OSError, sqlite3.Error, ValueError, TypeError, RuntimeError):
            raise Hold("private journal unavailable or damaged") from None

    def _lookup(self, snapshot, cycle, check, spec_digest, *, claim):
        _uuid(cycle)
        _require(
            snapshot.project == self.project and check in ("identity", "core-unit"),
            "wrong project or check",
        )
        _require(
            all(
                type(n) is int and n > 0
                for n in (snapshot.repository_id, snapshot.target.identity)
            ),
            "invalid repository or issue",
        )
        fingerprint = snapshot.fingerprint
        for value in (spec_digest, fingerprint):
            _require(
                isinstance(value, str) and re.fullmatch("[0-9a-f]{64}", value),
                "invalid check digest",
            )
        key = json.dumps(
            [
                snapshot.repository_id,
                snapshot.target.identity,
                self.project,
                cycle,
                check,
            ]
        )
        with self._open(write=claim) as db:
            row = db.execute("SELECT * FROM claims WHERE key=?", (key,)).fetchone()
            if row is None:
                _require(claim, "missing claim")
                values = (key, fingerprint, spec_digest, token_hex(32))
                db.execute("INSERT INTO claims VALUES (?,?,?,?)", values)
                return Attempt(*values)
            attempt = Attempt(*row)
            if (attempt.snapshot, attempt.spec) != (fingerprint, spec_digest):
                raise Stale("conflicting snapshot or specification")
            result = db.execute(
                "SELECT receipt FROM results WHERE key=?", (key,)
            ).fetchone()
            _require(result is not None, "uncertain attempt")
            receipt = Receipt.model_validate_json(result[0])
            _require(receipt.challenge == attempt.challenge, "receipt mismatch")
            return Disposition(receipt, replay=True)

    def reserve(
        self, snapshot: Snapshot, cycle: str, check: str, spec_digest: str
    ) -> Attempt | Disposition:
        """Only an Attempt permits a launch. A Disposition is a replay."""
        return self._lookup(snapshot, cycle, check, spec_digest, claim=True)

    def verify(
        self, snapshot: Snapshot, cycle: str, check: str, spec_digest: str
    ) -> Disposition:
        return self._lookup(snapshot, cycle, check, spec_digest, claim=False)

    def finish(self, attempt: Attempt, receipt: Receipt) -> Disposition:
        with self._open(write=True) as db:
            receipt = Receipt.model_validate(receipt)
            row = db.execute(
                "SELECT * FROM claims WHERE key=?", (attempt.key,)
            ).fetchone()
            _require(
                row is not None
                and Attempt(*row) == attempt
                and receipt.challenge == attempt.challenge,
                "receipt mismatch",
            )
            db.execute(
                "INSERT INTO results VALUES (?,?)",
                (attempt.key, receipt.model_dump_json()),
            )
            return Disposition(receipt, replay=False)

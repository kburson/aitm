"""Retain a prospective hosted dispatch value outside shared planning."""

import os
import re
import sqlite3
import stat
from collections.abc import Iterator
from contextlib import closing, contextmanager
from hashlib import sha256
from pathlib import Path
from secrets import token_hex
from typing import Annotated

import rfc8785
from pydantic import Field

from aitm_core.models.operations import OperationFact

type Digest = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]
type ObjectID = Annotated[str, Field(pattern=r"^[0-9a-f]{40}$")]
type Identity = Annotated[str, Field(min_length=1, max_length=256)]
type Positive = Annotated[int, Field(ge=1, lt=2**63)]


class DispatchHold(ValueError):
    """Required prospective dispatch evidence cannot be authenticated."""


class DispatchScope(OperationFact):
    store: Identity
    project: Identity
    story: Positive
    cycle: Identity
    policy: Digest
    core_workflow: Digest
    attempt: Identity
    generation: Positive
    assignment: Identity
    repository_id: Positive
    workflow_id: Positive
    workflow_path: Identity
    workflow_blob: ObjectID
    workflow_sha256: Digest
    actor_id: Positive
    ref: Identity
    commit: ObjectID
    tree: ObjectID

    @property
    def operation(self) -> str:
        return dispatch_operation(self.store, self.project, self.story, self.cycle)


def dispatch_operation(store: str, project: str, story: int, cycle: str) -> str:
    return sha256(
        rfc8785.dumps(("aitm.hosted-dispatch/v1", store, project, story, cycle))
    ).hexdigest()


class DispatchClaim(OperationFact):
    scope: DispatchScope
    commitment: Digest


class DispatchLedger:
    """The installation supplies its trusted clone-state directory."""

    def __init__(self, state_root: Path):
        self._root = state_root.absolute()
        self._directory = self._root / "hosted-dispatch"
        self._database = self._directory / "dispatch.sqlite3"

    @staticmethod
    def _owned(
        path: Path, *, directory: bool, mask: int, rollback_journal: bool = False
    ) -> os.stat_result:
        info = path.lstat()
        correct_kind = (
            stat.S_ISDIR(info.st_mode) if directory else stat.S_ISREG(info.st_mode)
        )
        if not correct_kind or info.st_uid != os.getuid() or info.st_mode & mask:
            raise DispatchHold(
                "Private hosted dispatch storage has unsafe ownership or permissions."
            )
        if rollback_journal and info.st_nlink == 0:
            # SQLite can unlink its journal during lstat. Revalidate the name
            # once, with the normal single-link rule for any replacement.
            return DispatchLedger._owned(path, directory=False, mask=mask)
        if not directory and info.st_nlink != 1:
            raise DispatchHold("Private hosted dispatch storage has unsafe link count.")
        return info

    def _check_sidecars(self, database: Path) -> None:
        for suffix in ("-journal", "-wal", "-shm"):
            try:
                self._owned(
                    database.with_name(database.name + suffix),
                    directory=False,
                    mask=0o077,
                    rollback_journal=suffix == "-journal",
                )
            except FileNotFoundError:
                continue

    @contextmanager
    def _open(self, *, write: bool) -> Iterator[sqlite3.Connection]:
        try:
            if self._root.resolve() != self._root:
                raise DispatchHold(
                    "Private hosted dispatch storage has an unsafe path."
                )
            self._owned(self._root, directory=True, mask=0o022)
            if write:
                self._directory.mkdir(mode=0o700, exist_ok=True)
            self._owned(self._directory, directory=True, mask=0o077)
            if write:
                fd = os.open(
                    self._database,
                    os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW | os.O_NONBLOCK,
                    0o600,
                )
                os.close(fd)
            self._owned(self._database, directory=False, mask=0o077)
            self._check_sidecars(self._database)
            mode = "rw" if write else "ro"
            with closing(
                sqlite3.connect(f"{self._database.as_uri()}?mode={mode}", uri=True)
            ) as db:
                if write:
                    db.execute("PRAGMA synchronous=FULL")
                    db.execute("BEGIN IMMEDIATE")
                with db:
                    yield db
        except (OSError, sqlite3.Error) as error:
            raise DispatchHold(
                "Private hosted dispatch storage is unavailable."
            ) from error

    def producer_database(self, operation: str, *, create: bool = False) -> Path:
        """Resolve only the prospectively registered recorder file for this enrollment."""
        if re.fullmatch(r"[0-9a-f]{64}", operation) is None:
            raise DispatchHold("Invalid hosted enrollment operation.")
        path = self._directory / f"capture-{operation}.sqlite3"
        with self._open(write=create) as db:
            if create:
                db.execute(
                    "CREATE TABLE IF NOT EXISTS capture_producers "
                    "(operation TEXT PRIMARY KEY, device TEXT NOT NULL, inode TEXT NOT NULL)"
                )
            registered = db.execute(
                "SELECT device, inode FROM capture_producers WHERE operation=?",
                (operation,),
            ).fetchone()
            if registered is None and create:
                # Never adopt an existing file, even when an earlier registration failed.
                fd = os.open(
                    path, os.O_CREAT | os.O_EXCL | os.O_RDWR | os.O_NOFOLLOW, 0o600
                )
                try:
                    os.fsync(fd)
                    created = os.fstat(fd)
                finally:
                    os.close(fd)
                directory = os.open(self._directory, os.O_RDONLY | os.O_DIRECTORY)
                try:
                    os.fsync(directory)
                finally:
                    os.close(directory)
                registered = (str(created.st_dev), str(created.st_ino))
                db.execute(
                    "INSERT INTO capture_producers VALUES (?, ?, ?)",
                    (operation, *registered),
                )
            current = self._owned(path, directory=False, mask=0o077)
            if registered != (str(current.st_dev), str(current.st_ino)):
                raise DispatchHold("Registered delivery capture producer was replaced.")
            self._check_sidecars(path)
        return path

    @staticmethod
    def _claim(scope: DispatchScope, value: str) -> DispatchClaim:
        try:
            raw = bytes.fromhex(value)
        except (TypeError, ValueError) as error:
            raise DispatchHold("Retained dispatch value is invalid.") from error
        if len(raw) != 32 or raw.hex() != value:
            raise DispatchHold("Retained dispatch value is invalid.")
        return DispatchClaim(scope=scope, commitment=sha256(raw).hexdigest())

    def prepare(self, scope: DispatchScope) -> DispatchClaim:
        """Prepare before a shared claim exists. Recover existing claims with recover()."""
        encoded = rfc8785.dumps(scope.model_dump(mode="json"))
        with self._open(write=True) as db:
            db.execute(
                "CREATE TABLE IF NOT EXISTS intents "
                "(operation TEXT PRIMARY KEY, scope BLOB NOT NULL, value TEXT NOT NULL)"
            )
            db.execute(
                "CREATE TABLE IF NOT EXISTS acknowledgments "
                "(operation TEXT PRIMARY KEY, sender TEXT NOT NULL, run_id INTEGER NOT NULL)"
            )
            row = db.execute(
                "SELECT scope, value FROM intents WHERE operation=?", (scope.operation,)
            ).fetchone()
            if row is None:
                value = token_hex(32)
                db.execute(
                    "INSERT INTO intents VALUES (?, ?, ?)",
                    (scope.operation, encoded, value),
                )
            else:
                recorded, value = row
                if recorded != encoded:
                    raise DispatchHold(
                        "Existing dispatch scope disagrees with the enrollment."
                    )
        return self._claim(scope, value)

    def recover(self, claim: DispatchClaim) -> str:
        """Read without creating a ledger or regenerating a lost value."""
        scope = claim.scope
        with self._open(write=False) as db:
            row = db.execute(
                "SELECT scope, value FROM intents WHERE operation=?", (scope.operation,)
            ).fetchone()
        if row is None or row[0] != rfc8785.dumps(scope.model_dump(mode="json")):
            raise DispatchHold(
                "Retained dispatch scope disagrees with the shared claim."
            )
        if self._claim(scope, row[1]) != claim:
            raise DispatchHold(
                "Retained dispatch commitment disagrees with the shared claim."
            )
        return row[1]

    def acknowledge(self, claim: DispatchClaim, sender: str, run_id: int) -> None:
        self.recover(claim)
        with self._open(write=True) as db:
            db.execute(
                "INSERT OR IGNORE INTO acknowledgments VALUES (?, ?, ?)",
                (claim.scope.operation, sender, run_id),
            )
            self._checked_acknowledgment(db, claim, sender, run_id)

    def acknowledged(self, claim: DispatchClaim, sender: str) -> int | None:
        with self._open(write=False) as db:
            return self._checked_acknowledgment(db, claim, sender)

    @staticmethod
    def _checked_acknowledgment(db, claim, sender, expected=None):
        row = db.execute(
            "SELECT sender, run_id FROM acknowledgments WHERE operation=?",
            (claim.scope.operation,),
        ).fetchone()
        if row is None:
            return None
        author, run_id = row
        if (
            author != sender
            or type(run_id) is not int
            or not 0 < run_id < 2**63
            or expected not in (None, run_id)
        ):
            raise DispatchHold(
                "Retained provider acknowledgment disagrees with the sent claim."
            )
        return run_id

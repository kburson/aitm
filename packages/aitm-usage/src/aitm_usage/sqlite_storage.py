"""Own SQLite connection, configuration, and transaction semantics for Usage."""

import sqlite3
from collections.abc import Iterator
from contextlib import closing, contextmanager
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path
from typing import Protocol


class SQLiteRows(Protocol):
    def fetchone(self) -> tuple | None: ...

    def fetchall(self) -> list[tuple]: ...

    def __iter__(self) -> Iterator[tuple]: ...


class SQLiteQueries(Protocol):
    def execute(self, statement: str, /) -> SQLiteRows: ...


class AccessMode(StrEnum):
    READ_ONLY = "ro"
    EXISTING = "rw"
    CREATE = "rwc"


class SQLiteBusy(sqlite3.OperationalError):
    """A concurrent connection owns the required SQLite lock."""


class SQLiteReadOnly(sqlite3.OperationalError):
    """The selected SQLite connection cannot write."""


class SQLiteUnavailable(sqlite3.OperationalError):
    """SQLite could not open the requested database."""


class SQLiteCorrupt(sqlite3.DatabaseError):
    """SQLite could not interpret the database."""


_ERRORS = {
    sqlite3.SQLITE_BUSY: SQLiteBusy,
    sqlite3.SQLITE_LOCKED: SQLiteBusy,
    sqlite3.SQLITE_READONLY: SQLiteReadOnly,
    sqlite3.SQLITE_CANTOPEN: SQLiteUnavailable,
    sqlite3.SQLITE_CORRUPT: SQLiteCorrupt,
    sqlite3.SQLITE_NOTADB: SQLiteCorrupt,
}


@contextmanager
def _map_errors() -> Iterator[None]:
    try:
        yield
    except sqlite3.Error as error:
        code = getattr(error, "sqlite_errorcode", None)
        mapped = _ERRORS.get(code & 0xFF) if code is not None else None
        if mapped is None or isinstance(error, mapped):
            raise
        replacement = mapped(*error.args)
        replacement.sqlite_errorcode = code
        replacement.sqlite_errorname = error.sqlite_errorname
        raise replacement from error


@dataclass(frozen=True, slots=True)
class SQLiteStorage:
    busy_timeout: float
    private_ledger: bool = False

    @contextmanager
    def open(self, database: Path, mode: AccessMode) -> Iterator[sqlite3.Connection]:
        with (
            _map_errors(),
            closing(
                sqlite3.connect(
                    f"{database.as_uri()}?mode={mode}",
                    uri=True,
                    isolation_level="" if self.private_ledger else None,
                    timeout=self.busy_timeout,
                )
            ) as connection,
        ):
            if self.private_ledger:
                # An idle WAL database must remain readable without creating sidecars.
                connection.setconfig(sqlite3.SQLITE_DBCONFIG_NO_CKPT_ON_CLOSE, True)
                connection.setconfig(sqlite3.SQLITE_DBCONFIG_TRUSTED_SCHEMA, False)
            if not self.private_ledger or mode is not AccessMode.READ_ONLY:
                connection.execute("PRAGMA foreign_keys=ON")
            if self.private_ledger and mode is not AccessMode.READ_ONLY:
                connection.execute("PRAGMA synchronous=FULL")
            yield connection

    @staticmethod
    @contextmanager
    def memory() -> Iterator[sqlite3.Connection]:
        with _map_errors(), closing(sqlite3.connect(":memory:")) as connection:
            yield connection

    @staticmethod
    @contextmanager
    def transaction(
        connection: sqlite3.Connection, *, write: bool
    ) -> Iterator[sqlite3.Connection]:
        with _map_errors(), connection:
            connection.execute("BEGIN IMMEDIATE" if write else "BEGIN")
            yield connection

    @staticmethod
    @contextmanager
    def initialize_ledger(
        connection: sqlite3.Connection, schema: str, *, checkpoint: bool = True
    ) -> Iterator[None]:
        with _map_errors():
            connection.execute("PRAGMA journal_mode=WAL")
            with connection:
                connection.executescript("BEGIN IMMEDIATE;\n" + schema)
                yield
            if checkpoint:
                SQLiteStorage.checkpoint(connection)

    @staticmethod
    def checkpoint(connection: SQLiteQueries) -> bool:
        return connection.execute("PRAGMA wal_checkpoint(TRUNCATE)").fetchone() == (
            0,
            0,
            0,
        )

    @staticmethod
    def copy_snapshot(source: sqlite3.Connection, destination: Path) -> None:
        uri = f"{destination.absolute().as_uri()}?mode={AccessMode.EXISTING}"
        with _map_errors(), closing(sqlite3.connect(uri, uri=True)) as copy:
            source.backup(copy)

    @staticmethod
    def integrity_valid(connection: SQLiteQueries) -> bool:
        return connection.execute("PRAGMA integrity_check").fetchall() == [("ok",)]

    @staticmethod
    def rollback(connection: sqlite3.Connection) -> None:
        connection.rollback()

    @staticmethod
    def schema_version(connection: SQLiteQueries) -> int:
        return connection.execute("PRAGMA user_version").fetchone()[0]

    @staticmethod
    def set_schema_version(connection: SQLiteQueries, version: int) -> None:
        connection.execute(f"PRAGMA user_version = {version}")

    @staticmethod
    def application_id(connection: SQLiteQueries) -> int:
        return connection.execute("PRAGMA application_id").fetchone()[0]

    @staticmethod
    def set_application_id(connection: SQLiteQueries, application_id: int) -> None:
        connection.execute(f"PRAGMA application_id = {application_id}")

    @staticmethod
    def is_wal(connection: SQLiteQueries) -> bool:
        return connection.execute("PRAGMA journal_mode").fetchone() == ("wal",)

    @staticmethod
    def foreign_keys_valid(connection: SQLiteQueries) -> bool:
        return connection.execute("PRAGMA foreign_key_check").fetchone() is None


LEDGER_SQLITE = SQLiteStorage(busy_timeout=1, private_ledger=True)
EFFORT_SQLITE = SQLiteStorage(busy_timeout=10)

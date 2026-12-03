"""Typed Core index storage over SQLite and its local generation files."""

import sqlite3
from collections.abc import Callable
from contextlib import closing
from dataclasses import dataclass
from os import replace
from pathlib import Path
from re import fullmatch
from tempfile import NamedTemporaryFile
from typing import Literal, Protocol
from uuid import uuid4

from .schema import DOCUMENT_TABLES, INDEX_VERSION, TABLES, IndexRow, Query

TABLE_BY_KIND = dict(zip(("story", "idea", "draft"), DOCUMENT_TABLES, strict=True))


class IndexStorageError(RuntimeError):
    """A typed failure of the persisted or transient index runtime."""

    def __init__(
        self, kind: Literal["busy", "corrupt", "unavailable"], message: str
    ) -> None:
        self.kind = kind
        super().__init__(message)


@dataclass(frozen=True, slots=True)
class IndexBasis:
    tree: str
    owners: frozenset[str]


@dataclass(frozen=True, slots=True)
class OwnerProjection:
    owner: str
    files: tuple[tuple[str, str], ...]
    row: IndexRow | None
    events: tuple[tuple[int, str], ...] = ()


type Project = Callable[[IndexBasis], tuple[OwnerProjection, ...]]


class IndexStorage(Protocol):
    def read(
        self, database: Path, tree: str, filter: Query
    ) -> tuple[IndexRow, ...] | None: ...

    def replace(self, database: Path, tree: str, project: Project) -> Path: ...

    def exact(
        self, tree: str, filter: Query, project: Project
    ) -> tuple[IndexRow, ...]: ...


def _check_header(database: Path) -> None:
    try:
        with database.open("rb") as source:
            header = source.read(16)
    except FileNotFoundError:
        return
    if header != b"SQLite format 3\x00" and (
        header or database.with_name(database.name + "-wal").exists()
    ):
        raise IndexStorageError("corrupt", "index main file has no valid SQLite header")


def open_index(database: Path, *, read_only: bool = False) -> sqlite3.Connection:
    _check_header(database)
    if read_only:
        return sqlite3.connect(
            database.resolve().as_uri() + "?mode=ro", uri=True, timeout=0.05
        )
    return sqlite3.connect(database, timeout=0.05)


def initialize(connection: sqlite3.Connection) -> None:
    for table in DOCUMENT_TABLES:
        connection.execute(
            f"CREATE TABLE IF NOT EXISTS {table} (key TEXT PRIMARY KEY, payload TEXT NOT NULL)"
        )
    connection.execute(
        "CREATE TABLE IF NOT EXISTS events (owner TEXT, sequence INTEGER, event TEXT, PRIMARY KEY (owner, sequence))"
    )
    connection.execute(
        "CREATE TABLE IF NOT EXISTS files (path TEXT PRIMARY KEY, owner TEXT NOT NULL, oid TEXT NOT NULL)"
    )
    connection.execute(
        "CREATE VIRTUAL TABLE IF NOT EXISTS search USING fts5(key UNINDEXED, title, content)"
    )
    connection.execute(
        "CREATE TABLE IF NOT EXISTS metadata (singleton INTEGER PRIMARY KEY CHECK (singleton = 1), tree TEXT NOT NULL)"
    )
    connection.execute(f"PRAGMA user_version = {INDEX_VERSION}")


def _generation_pointer(database: Path) -> Path:
    return database.with_name(database.name + ".active")


def active_index(database: Path) -> Path:
    """Resolve only local cache-generation names owned by this index."""
    try:
        name = _generation_pointer(database).read_text(encoding="ascii").strip()
    except (FileNotFoundError, UnicodeError):
        return database
    prefix = database.name + ".generation-"
    if name.startswith(prefix) and fullmatch(
        r"[0-9a-f]{32}", name.removeprefix(prefix)
    ):
        return database.with_name(name)
    return database


def _publish_generation(database: Path, generation: Path) -> None:
    # Replace only the locator. Each SQLite database and its WAL sidecars
    # stay at their original path for the lifetime of every reader.
    with NamedTemporaryFile(
        mode="w",
        encoding="ascii",
        prefix=".aitm-index-",
        dir=database.parent,
        delete=False,
    ) as pointer:
        temporary = Path(pointer.name)
        pointer.write(generation.name + "\n")
    try:
        replace(temporary, _generation_pointer(database))
    finally:
        temporary.unlink(missing_ok=True)


def _read(connection: sqlite3.Connection, filter: Query) -> tuple[IndexRow, ...]:
    tables = (
        DOCUMENT_TABLES[:1] if filter.stories_only or filter.story else DOCUMENT_TABLES
    )
    conditions = []
    bindings = []
    if filter.text:
        phrase = " ".join(
            '"' + term.replace('"', '""') + '"' for term in filter.text.split()
        )
        if phrase:
            conditions.append("key IN (SELECT key FROM search WHERE search MATCH ?)")
            bindings.append(phrase)
    if filter.story is not None:
        conditions.append("key = ?")
        bindings.append(f"story/{filter.story}")
    where = " WHERE " + " AND ".join(conditions) if conditions else ""
    rows = [
        IndexRow.model_validate_json(payload)
        for table in tables
        for (payload,) in connection.execute(
            f"SELECT payload FROM {table}{where}", bindings
        )
    ]
    return tuple(
        sorted(rows, key=lambda row: (row.story_id is None, row.story_id or 0, row.key))
    )


def _error(error: sqlite3.DatabaseError) -> IndexStorageError:
    code = getattr(error, "sqlite_errorcode", 0) & 0xFF
    if code in {sqlite3.SQLITE_BUSY, sqlite3.SQLITE_LOCKED}:
        return IndexStorageError("busy", str(error))
    if code in {sqlite3.SQLITE_CORRUPT, sqlite3.SQLITE_NOTADB}:
        return IndexStorageError("corrupt", str(error))
    return IndexStorageError("unavailable", str(error))


class SqliteIndex:
    """Use one SQLite transaction for an exact read or projection replacement."""

    def read(
        self, database: Path, tree: str, filter: Query
    ) -> tuple[IndexRow, ...] | None:
        try:
            with closing(
                open_index(active_index(database), read_only=True)
            ) as connection:
                connection.execute("PRAGMA query_only = ON")
                connection.execute("BEGIN")
                version = connection.execute("PRAGMA user_version").fetchone()[0]
                cached = connection.execute(
                    "SELECT tree FROM metadata WHERE singleton = 1"
                ).fetchone()
                if version == INDEX_VERSION and cached == (tree,):
                    return _read(connection, filter)
        except sqlite3.DatabaseError as error:
            raise _error(error) from error
        return None

    def replace(self, database: Path, tree: str, project: Project) -> Path:
        database.parent.mkdir(parents=True, exist_ok=True)
        current = active_index(database)
        try:
            self._build_file(current, tree, project)
        except IndexStorageError as error:
            if error.kind != "corrupt":
                raise
            generation = database.with_name(f"{database.name}.generation-{uuid4().hex}")
            self._build_file(generation, tree, project)
            _publish_generation(database, generation)
            return generation
        return current

    def exact(self, tree: str, filter: Query, project: Project) -> tuple[IndexRow, ...]:
        try:
            with closing(sqlite3.connect(":memory:")) as connection:
                self._replace_connection(connection, tree, project)
                return _read(connection, filter)
        except sqlite3.DatabaseError as error:
            raise _error(error) from error

    def _build_file(self, database: Path, tree: str, project: Project) -> None:
        try:
            with closing(open_index(database)) as connection:
                connection.execute("PRAGMA journal_mode = WAL")
                self._replace_connection(connection, tree, project)
        except sqlite3.DatabaseError as error:
            raise _error(error) from error

    def _replace_connection(
        self, connection: sqlite3.Connection, tree: str, project: Project
    ) -> None:
        connection.execute("BEGIN IMMEDIATE")
        with connection:
            version = connection.execute("PRAGMA user_version").fetchone()[0]
            if version != INDEX_VERSION:
                for table in TABLES:
                    connection.execute(f"DROP TABLE IF EXISTS {table}")
            initialize(connection)
            old = connection.execute(
                "SELECT tree FROM metadata WHERE singleton = 1"
            ).fetchone()
            if old == (tree,):
                return
            owners = (
                frozenset(
                    item[0]
                    for item in connection.execute("SELECT DISTINCT owner FROM files")
                )
                if old
                else frozenset()
            )
            updates = project(IndexBasis(old[0] if old else "", owners))
            for item in updates:
                owner = item.owner
                connection.execute("DELETE FROM files WHERE owner = ?", (owner,))
                connection.execute("DELETE FROM events WHERE owner = ?", (owner,))
                connection.execute("DELETE FROM search WHERE key = ?", (owner,))
                table = TABLE_BY_KIND.get(owner.split("/", 1)[0])
                if table is not None:
                    connection.execute(f"DELETE FROM {table} WHERE key = ?", (owner,))
                connection.executemany(
                    "INSERT INTO files VALUES (?, ?, ?)",
                    ((path, owner, oid) for path, oid in item.files),
                )
                if item.events:
                    connection.executemany(
                        "INSERT INTO events VALUES (?, ?, ?)",
                        ((owner, sequence, event) for sequence, event in item.events),
                    )
                row = item.row
                if row is not None:
                    connection.execute(
                        f"INSERT INTO {TABLE_BY_KIND[row.kind]} VALUES (?, ?)",
                        (owner, row.model_dump_json()),
                    )
                    connection.execute(
                        "INSERT INTO search VALUES (?, ?, ?)",
                        (owner, row.title, "\n".join((row.text, *row.lessons))),
                    )
            connection.execute("INSERT OR REPLACE INTO metadata VALUES (1, ?)", (tree,))


SQLITE_INDEX = SqliteIndex()

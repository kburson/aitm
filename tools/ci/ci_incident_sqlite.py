"""Own durable SQLite transactions for standalone CI incident tooling."""

import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True, slots=True)
class IncidentSQLite:
    busy_timeout: float = 15

    @contextmanager
    def transaction(self, database: Path) -> Iterator[sqlite3.Connection]:
        connection = sqlite3.connect(
            database, timeout=self.busy_timeout, isolation_level=None
        )
        try:
            connection.execute("PRAGMA synchronous = FULL")
            connection.execute("BEGIN IMMEDIATE")
            yield connection
            connection.commit()
        except BaseException:
            connection.rollback()
            raise
        finally:
            connection.close()

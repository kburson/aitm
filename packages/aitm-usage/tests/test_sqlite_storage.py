"""Qualify the SQLite boundary independently of Usage settlement policy."""

import sqlite3

import pytest


def test_native_sqlite_write_contention_and_atomic_rollback(tmp_path):
    from aitm_usage.sqlite_storage import LEDGER_SQLITE, AccessMode, SQLiteBusy

    db = tmp_path / "receipt ? evidence.sqlite"
    db.touch()
    with LEDGER_SQLITE.open(db, AccessMode.EXISTING) as writer:
        with LEDGER_SQLITE.initialize_ledger(
            writer,
            """
            CREATE TABLE receipts (id INTEGER PRIMARY KEY);
            CREATE TABLE effects (receipt INTEGER REFERENCES receipts(id));
            """,
        ):
            writer.execute("INSERT INTO receipts VALUES (1)")
        with LEDGER_SQLITE.open(db, AccessMode.EXISTING) as contender:
            assert contender.execute("PRAGMA foreign_keys").fetchone() == (1,)
            assert contender.execute("PRAGMA synchronous").fetchone() == (2,)
            assert contender.execute("PRAGMA journal_mode").fetchone() == ("wal",)
            assert contender.getconfig(sqlite3.SQLITE_DBCONFIG_TRUSTED_SCHEMA) is False
            with pytest.raises(sqlite3.IntegrityError):
                with LEDGER_SQLITE.transaction(writer, write=True):
                    writer.execute("INSERT INTO receipts VALUES (2)")
                    with LEDGER_SQLITE.transaction(contender, write=False):
                        assert contender.execute(
                            "SELECT id FROM receipts"
                        ).fetchall() == [(1,)]
                    with pytest.raises(SQLiteBusy) as busy:
                        with LEDGER_SQLITE.transaction(contender, write=True):
                            pytest.fail("second writer acquired the locked database")
                    assert busy.value.sqlite_errorcode == sqlite3.SQLITE_BUSY
                    writer.execute("INSERT INTO effects VALUES (99)")
            with LEDGER_SQLITE.transaction(contender, write=True):
                assert contender.execute("SELECT id FROM receipts").fetchall() == [(1,)]
                contender.execute("INSERT INTO effects VALUES (1)")
    with LEDGER_SQLITE.open(db, AccessMode.READ_ONLY) as reader:
        with LEDGER_SQLITE.transaction(reader, write=False):
            assert reader.execute("SELECT receipt FROM effects").fetchall() == [(1,)]
    assert db.with_name(db.name + "-wal").is_file()
    assert db.with_name(db.name + "-shm").is_file()


def test_native_sqlite_modes_refuse_recreation_and_read_only_mutation(tmp_path):
    from aitm_usage.sqlite_storage import (
        EFFORT_SQLITE,
        AccessMode,
        SQLiteCorrupt,
        SQLiteReadOnly,
        SQLiteUnavailable,
    )

    db = tmp_path / "existing.sqlite"
    for mode in (AccessMode.READ_ONLY, AccessMode.EXISTING):
        with pytest.raises(SQLiteUnavailable):
            with EFFORT_SQLITE.open(db, mode):
                pytest.fail("existing-only access opened a missing database")
        assert not db.exists()

    with EFFORT_SQLITE.open(db, AccessMode.CREATE) as connection:
        with EFFORT_SQLITE.transaction(connection, write=True):
            connection.execute("CREATE TABLE observations (id INTEGER)")
    with EFFORT_SQLITE.open(db, AccessMode.READ_ONLY) as connection:
        with pytest.raises(SQLiteReadOnly):
            with EFFORT_SQLITE.transaction(connection, write=False):
                connection.execute("INSERT INTO observations VALUES (1)")
        assert connection.execute("SELECT id FROM observations").fetchall() == []

    invalid = tmp_path / "corrupt.sqlite"
    content = b"not a SQLite database"
    invalid.write_bytes(content)
    with pytest.raises(SQLiteCorrupt):
        with EFFORT_SQLITE.open(invalid, AccessMode.EXISTING) as connection:
            with EFFORT_SQLITE.transaction(connection, write=False):
                connection.execute("SELECT name FROM sqlite_schema").fetchall()
    assert invalid.read_bytes() == content


def test_native_sqlite_backup_uses_an_existing_private_destination(tmp_path):
    from aitm_usage.sqlite_storage import EFFORT_SQLITE, AccessMode, SQLiteUnavailable

    live = tmp_path / "live.sqlite"
    target = tmp_path / "private snapshot.sqlite"
    with EFFORT_SQLITE.open(live, AccessMode.CREATE) as writer:
        with EFFORT_SQLITE.transaction(writer, write=True):
            writer.execute("CREATE TABLE receipts (id INTEGER)")
            writer.execute("INSERT INTO receipts VALUES (1)")
    with EFFORT_SQLITE.open(live, AccessMode.READ_ONLY) as reader:
        with EFFORT_SQLITE.transaction(reader, write=False):
            assert reader.execute("SELECT id FROM receipts").fetchall() == [(1,)]
            with pytest.raises(SQLiteUnavailable):
                EFFORT_SQLITE.copy_snapshot(reader, target)
            assert not target.exists()
            target.touch(mode=0o600)
            EFFORT_SQLITE.copy_snapshot(reader, target)
    with EFFORT_SQLITE.open(target, AccessMode.READ_ONLY) as copy:
        assert copy.execute("SELECT id FROM receipts").fetchall() == [(1,)]

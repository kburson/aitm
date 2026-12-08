"""Exercise the Core index adapter against the installed SQLite runtime."""

from contextlib import closing
from sqlite3 import connect

import pytest

from aitm_core.index.query import Query
from aitm_core.index.schema import IndexRow


def idea(title):
    return IndexRow(
        key="idea/one", kind="idea", title=title, text="", path=".aitm/ideas/one.md"
    )


def project(row):
    from aitm_core.index.storage import OwnerProjection

    return lambda _basis: (OwnerProjection(row.key, (), row),)


def test_sqlite_index_replacement_preserves_wal_reader_and_maps_busy(tmp_path):
    from aitm_core.index.storage import IndexStorageError, SqliteIndex

    storage = SqliteIndex()
    database = tmp_path / "index.sqlite"
    old = idea("Lemon")
    new = idea("Fig")
    storage.replace(database, "old", project(old))

    with closing(connect(database)) as held:
        assert held.execute("PRAGMA journal_mode").fetchone() == ("wal",)
        held.execute("BEGIN")
        assert held.execute("SELECT tree FROM metadata").fetchone() == ("old",)
        storage.replace(database, "new", project(new))
        assert held.execute("SELECT tree FROM metadata").fetchone() == ("old",)
        assert storage.read(database, "old", Query()) is None
        assert storage.read(database, "new", Query(text="fig")) == (new,)
        assert storage.read(database, "new", Query(text="lemon")) == ()

    with closing(connect(database)) as writer:
        writer.execute("BEGIN IMMEDIATE")
        with pytest.raises(IndexStorageError) as refused:
            storage.replace(database, "old", project(old))
        assert refused.value.kind == "busy"
        assert storage.read(database, "new", Query()) == (new,)
        assert not list(tmp_path.glob("*.generation-*"))
        assert not database.with_suffix(".sqlite.active").exists()


def test_sqlite_index_recovers_corrupt_database_without_moving_sidecar(tmp_path):
    from aitm_core.index.storage import IndexStorageError, SqliteIndex

    storage = SqliteIndex()
    database = tmp_path / "index.sqlite"
    healthy = tmp_path / "healthy.sqlite"
    row = idea("Fig")
    with closing(connect(healthy)) as reader:
        storage.replace(healthy, "first", project(idea("Lemon")))
        reader.execute("BEGIN")
        assert reader.execute("SELECT tree FROM metadata").fetchone() == ("first",)
        storage.replace(healthy, "second", project(row))
        wal = healthy.with_suffix(".sqlite-wal").read_bytes()

    damaged = b"invalid SQLite header"
    database.write_bytes(damaged)
    sidecar = database.with_suffix(".sqlite-wal")
    sidecar.write_bytes(wal)
    with pytest.raises(IndexStorageError) as unavailable:
        storage.read(database, "second", Query())
    assert unavailable.value.kind == "corrupt"

    generation = storage.replace(database, "second", project(row))
    assert generation != database
    assert generation.is_file()
    assert storage.read(database, "second", Query(text="fig")) == (row,)
    assert database.read_bytes() == damaged
    assert sidecar.read_bytes() == wal

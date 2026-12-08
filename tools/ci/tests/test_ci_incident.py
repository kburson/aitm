import json
import sqlite3
import sys
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from pathlib import Path
from unittest.mock import Mock

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import ci_advisory as ci  # noqa: E402
import ci_incident as incident  # noqa: E402


def decision(sequence=3, attempt=1, status="red", failures=None, verified=True):
    return {
        "schema": "aitm.ci-advisory/v1",
        "repository_id": ci.REPOSITORY_ID,
        "workflow_id": ci.WORKFLOW_ID,
        "target": ci.TARGET,
        "provenance": "shadow",
        "sha": f"{sequence:040x}",
        "status": status,
        "current_verified": verified,
        "run_id": 100 + sequence,
        "run_number": sequence,
        "attempt": attempt,
        "started_at": "2026-11-13T09:00:00Z",
        "failures": ["python:failure"]
        if failures is None and status == "red"
        else failures or [],
        "gaps": [] if verified else ["readback unavailable"],
    }


def test_incident_cli_observes_exact_selected_replay(monkeypatch, capsys):
    database = Path("shadow.db")
    replay = Path("../evidence/decision.json")
    expected = decision()
    raw = json.dumps(expected).encode() + b"\r\n"
    store = Mock()
    store.observe.return_value = "recorded"
    selected = Mock()
    selected.read.return_value = raw
    store_factory = Mock(return_value=store)
    monkeypatch.setattr(incident, "Store", store_factory)

    assert (
        incident.main(
            [
                "--database",
                str(database),
                "--shadow",
                "observe",
                "--replay",
                str(replay),
            ],
            replay_filesystem=selected,
        )
        == 0
    )

    selected.read.assert_called_once_with(replay)
    store_factory.assert_called_once_with(database, "shadow")
    store.observe.assert_called_once_with(expected)
    store.observe_live.assert_not_called()
    assert json.loads(capsys.readouterr().out) == {"decision": "recorded"}


def test_incident_cli_keeps_replay_read_errors_and_mode_gate(monkeypatch, capsys):
    store_factory = Mock()
    monkeypatch.setattr(incident, "Store", store_factory)
    selected = Mock()
    selected.read.side_effect = FileNotFoundError("replay not found")

    with pytest.raises(SystemExit, match="2"):
        incident.main(
            ["--database", "live.db", "observe", "--replay", "invalid.json"],
            replay_filesystem=selected,
        )

    store_factory.assert_not_called()
    selected.read.assert_not_called()
    capsys.readouterr()

    assert (
        incident.main(
            [
                "--database",
                "shadow.db",
                "--shadow",
                "observe",
                "--replay",
                "missing.json",
            ],
            replay_filesystem=selected,
        )
        == 2
    )
    store_factory.assert_called_once_with(Path("shadow.db"), "shadow")
    selected.read.assert_called_once_with(Path("missing.json"))
    store_factory.return_value.observe.assert_not_called()
    assert capsys.readouterr().err == "advisory incident: replay not found\n"

    store_factory.reset_mock()
    store_factory.return_value.observe_live.return_value = "live"
    selected.reset_mock()
    assert (
        incident.main(["--database", "live.db", "observe"], replay_filesystem=selected)
        == 0
    )
    store_factory.assert_called_once_with(Path("live.db"), "live")
    store_factory.return_value.observe_live.assert_called_once_with()
    selected.read.assert_not_called()
    assert json.loads(capsys.readouterr().out) == {"decision": "live"}


def test_native_incident_replay_reads_exact_bytes_through_symlink(
    tmp_path, monkeypatch
):
    raw = b"\r\n\x00exact replay bytes\n"
    target = tmp_path / "original.json"
    target.write_bytes(raw)
    alias = tmp_path / "replay.json"
    alias.symlink_to(target.name)
    monkeypatch.chdir(tmp_path)

    selected = incident.NativeReplayFilesystem()
    assert selected.read(Path("replay.json")) == raw
    assert selected.read(alias) == raw
    with pytest.raises(FileNotFoundError):
        selected.read(Path("missing.json"))


def test_incident_store_uses_selected_sqlite_transactions(monkeypatch, tmp_path):
    database = tmp_path / "incidents.db"
    connection = Mock()
    connection.execute.return_value.fetchone.return_value = (incident.SCHEMA, "shadow")
    calls = []

    class Transactions:
        @contextmanager
        def transaction(self, path):
            calls.append(path)
            yield connection

    def unexpected_connect(*args, **kwargs):
        pytest.fail("Store bypassed the selected SQLite transaction adapter")

    monkeypatch.setattr(sqlite3, "connect", unexpected_connect)
    store = incident.Store(database, "shadow", transactions=Transactions())
    with store.transaction() as opened:
        assert opened is connection
    assert calls == [database, database]
    assert not database.exists()


def test_native_incident_sqlite_transaction_commit_busy_and_rollback(tmp_path):
    database = tmp_path / "incidents.db"
    selected = incident.IncidentSQLite()
    with selected.transaction(database) as writer:
        assert writer.execute("PRAGMA synchronous").fetchone() == (2,)
        assert writer.execute("PRAGMA busy_timeout").fetchone() == (15000,)
        writer.execute("CREATE TABLE evidence (value TEXT NOT NULL)")
        writer.execute("INSERT INTO evidence VALUES ('durable')")
        with pytest.raises(sqlite3.OperationalError) as busy:
            with incident.IncidentSQLite(busy_timeout=0).transaction(database):
                pytest.fail("a competing writer acquired an immediate transaction")
        assert busy.value.sqlite_errorcode == sqlite3.SQLITE_BUSY
    with pytest.raises(sqlite3.ProgrammingError, match="closed"):
        writer.execute("SELECT 1")

    class Interrupted(BaseException):
        pass

    with pytest.raises(Interrupted):
        with selected.transaction(database) as interrupted:
            interrupted.execute("INSERT INTO evidence VALUES ('rolled back')")
            raise Interrupted
    with pytest.raises(sqlite3.ProgrammingError, match="closed"):
        interrupted.execute("SELECT 1")
    with selected.transaction(database) as reopened:
        assert reopened.execute("SELECT value FROM evidence").fetchall() == [
            ("durable",)
        ]


def test_readback_failure_is_retained_until_confirmed(tmp_path):
    store = incident.Store(tmp_path / "warnings.db", "shadow")
    assert store.observe(decision(verified=False)) == "unverified"
    assert store.status()["incident"] is None
    assert store.observe(decision(status="incomplete")) == "warning"
    state = store.status()["incident"]
    assert state["active"] and state["failures"] == ["python:failure"]


def test_restart_after_write_and_before_acknowledgment(tmp_path):
    database = tmp_path / "warnings.db"
    store = incident.Store(database, "shadow")
    store.observe(decision())
    sink = incident.DirectorySink(tmp_path / "operator")

    def lose_response(name, content):
        sink(name, content)
        raise OSError("lost acknowledgment")

    with pytest.raises(OSError, match="lost acknowledgment"):
        store.deliver(lose_response, directory=sink.directory)
    [path] = sink.directory.glob("*.md")
    written = path.read_bytes()
    assert b"Pause ordinary trunk work" in written
    assert b"nominate one repair owner" in written

    restarted = incident.Store(database, "shadow")
    assert restarted.deliver(sink) == 1
    assert restarted.deliver(sink) == 0
    assert list(sink.directory.glob("*.md")) == [path]
    assert path.read_bytes() == written


def test_same_attempt_preserves_all_failures_without_duplicate_warning(tmp_path):
    store = incident.Store(tmp_path / "warnings.db", "shadow")
    sink = incident.DirectorySink(tmp_path / "operator")
    assert store.observe(decision()) == "warning"
    assert store.deliver(sink) == 1
    assert store.observe(decision(failures=["file-checks:failure"])) == "updated"
    assert store.observe(decision(status="incomplete")) == "duplicate"
    assert store.deliver(sink) == 1
    [path] = sink.directory.glob("*.md")
    assert "file-checks:failure, python:failure" in path.read_text()


def test_newer_pending_revokes_nomination_and_rejects_old_green(tmp_path):
    store = incident.Store(tmp_path / "warnings.db", "shadow")
    store.observe(decision())
    v = store.status()["incident"]["version"]
    store.nominate(v, "repairer", 12)
    assert store.observe(decision(sequence=4, status="pending")) == "pending"
    active = store.status()["incident"]
    assert active["version"] > v and active["nomination"] is None
    assert store.observe(decision(status="green")) == "stale"
    with pytest.raises(ValueError, match="version"):
        store.nominate(v, "repairer", 12)


def test_competing_nominations_keep_exactly_one(tmp_path):
    db = tmp_path / "warnings.db"
    store = incident.Store(db, "shadow")
    store.observe(decision())
    version = store.status()["incident"]["version"]

    def nominate(owner):
        try:
            incident.Store(db, "shadow").nominate(version, owner, None)
        except ValueError:
            return False
        return True

    with ThreadPoolExecutor(max_workers=2) as workers:
        assert sorted(workers.map(nominate, ["one", "two"])) == [False, True]
    assert store.status()["incident"]["nomination"]["owner"] in {"one", "two"}


def test_shadow_cannot_enter_live_store(tmp_path):
    db = tmp_path / "warnings.db"
    store = incident.Store(db, "live")
    with pytest.raises(ValueError, match="provenance"):
        store.observe(decision())
    with pytest.raises(ValueError, match="provenance"):
        incident.Store(db, "shadow")


def test_repeated_pending_does_not_change_incident_version(tmp_path):
    store = incident.Store(tmp_path / "warnings.db", "shadow")
    store.observe(decision())
    pending = decision(sequence=4, status="pending")
    assert store.observe(pending) == "pending"
    first = store.status()
    assert store.observe(pending) == "duplicate"
    assert store.status() == first


def test_incorrect_delivery_ack_remains_pending(tmp_path):
    store = incident.Store(tmp_path / "warnings.db", "shadow")
    store.observe(decision())
    with pytest.raises(ValueError, match="digest agrees|digest disagrees"):
        store.deliver(lambda *_: "wrong", directory=tmp_path / "operator")
    [warning] = store.status()["warnings"]
    assert warning["delivered"] is None


def test_verified_pending_target_without_a_run_revokes_nomination(tmp_path):
    store = incident.Store(tmp_path / "warnings.db", "shadow")
    store.observe(decision())
    version = store.status()["incident"]["version"]
    store.nominate(version, "repairer", 12)
    pending = decision(sequence=4, status="pending")
    del pending["run_id"]
    assert store.observe(pending) == "pending"
    state = store.status()
    assert state["pending_sha"] == pending["sha"]
    assert state["incident"]["nomination"] is None
    assert store.observe(decision()) == "stale"


def test_stale_failures_are_retained_without_reopening_incident(tmp_path):
    store = incident.Store(tmp_path / "warnings.db", "shadow")
    assert store.observe(decision(sequence=4, status="green")) == "green"
    assert store.observe(decision(sequence=3)) == "stale"
    with store.transaction() as db:
        [row] = db.execute("SELECT body FROM attempts WHERE run_number=3").fetchone()
    assert "python:failure" in row
    assert store.status()["incident"] is None


def test_bound_sink_revalidates_and_has_separate_provenance(tmp_path):
    store = incident.Store(tmp_path / "warnings.db", "shadow")
    store.observe(decision())
    sink = incident.DirectorySink(tmp_path / "operator")
    assert store.deliver(sink) == 1
    [path] = sink.directory.glob("shadow-*.md")
    path.unlink()
    assert store.deliver(sink) == 1
    assert path.is_file()
    with pytest.raises(ValueError, match="bound operator surface"):
        store.deliver(incident.DirectorySink(tmp_path / "elsewhere"))
    live = incident.Store(tmp_path / "live.db", "live")
    live.observe({**decision(), "provenance": "live"})
    assert live.deliver(sink) == 1
    assert len(list(sink.directory.glob("*.md"))) == 2


def test_flush_only_current_warning_with_explicit_prior_failure(tmp_path):
    store = incident.Store(tmp_path / "warnings.db", "shadow")
    sink = incident.DirectorySink(tmp_path / "operator")
    store.observe(decision())
    store.observe(decision(sequence=4, status="incomplete"))
    assert store.deliver(sink) == 1
    [warning] = sink.directory.glob("*.md")
    assert "Run 104" in warning.read_text()
    assert "Prior authenticated failures: python:failure" in warning.read_text()


def test_existing_public_directory_is_rejected(tmp_path):
    store = incident.Store(tmp_path / "warnings.db", "shadow")
    store.observe(decision())
    path = tmp_path / "public"
    path.mkdir()
    path.chmod(0o755)
    with pytest.raises(ValueError, match="private owned directory"):
        store.deliver(incident.DirectorySink(path))


def test_exact_failure_observation_keeps_original_authenticated_job(tmp_path):
    store = incident.Store(tmp_path / "warnings.db", "shadow")
    red = {**decision(), "jobs": {"python": 123}}
    assert store.observe(red) == "warning"
    assert store.observe(red) == "duplicate"
    counter = {**decision(status="incomplete"), "jobs": {}}
    assert store.observe(counter) == "duplicate"
    with store.transaction() as db:
        rows = [raw for (raw,) in db.execute("SELECT body FROM observations")]
    assert len(rows) == 2
    assert any('"jobs":{"python":123}' in row for row in rows)


def test_inherited_failure_now_current_refreshes_exact_warning(tmp_path):
    store = incident.Store(tmp_path / "warnings.db", "shadow")
    sink = incident.DirectorySink(tmp_path / "operator")
    store.observe(decision())
    second = decision(sequence=4, failures=["quality:failure"])
    store.observe(second)
    assert store.deliver(sink) == 1
    [path] = sink.directory.glob("*.md")
    assert "Prior authenticated failures: python:failure" in path.read_text()
    second["failures"].append("python:failure")
    assert store.observe(second) == "updated"
    assert store.deliver(sink) == 1
    assert "Prior authenticated failures" not in path.read_text()

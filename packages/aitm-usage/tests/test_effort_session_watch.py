import pytest
from test_effort_session_codex import CHILD_TURN, TURN, event, turn

from aitm_usage.effort.session_watch import find_composer_start


def test_composer_admission_excludes_preexisting_and_queued_turns():
    prior = turn()[0]
    queued = turn(CHILD_TURN, trigger="queue")[0]
    current = turn(CHILD_TURN)[0]
    assert (
        find_composer_start([prior, event("task_complete", turn_id=TURN)], []) is None
    )
    assert find_composer_start([], [current]) == CHILD_TURN
    with pytest.raises(ValueError, match="queue"):
        find_composer_start([], [queued])
    with pytest.raises(ValueError, match="in flight"):
        find_composer_start([prior], [current])


def test_composer_watcher_freezes_one_receipt_on_the_original_story(
    tmp_path, monkeypatch
):
    from argparse import Namespace
    from uuid import UUID

    from test_effort_session_codex import SESSION, metadata, transcript_bytes

    from aitm_usage.effort.session import SessionStore, validate_public_receipt
    from aitm_usage.effort.session_watch import (
        retry_composer_publication,
        watch_composer,
    )

    project = tmp_path.resolve()
    private = project / "private"
    private.mkdir(mode=0o700)
    session = UUID(SESSION)
    remote = str(project / "planning.git")
    store = SessionStore(private / "effort.sqlite", UUID(int=10))
    store.select(session, 468, remote)
    log = project / f"rollout-{SESSION}.jsonl"
    initial = transcript_bytes([metadata()])
    records = turn()
    records[1]["payload"]["cwd"] = str(project)
    completed = initial + transcript_bytes(records)
    log.write_bytes(completed)
    stat = log.stat()
    identity = stat.st_dev, stat.st_ino
    read_count = 0

    def read(path, expected_identity=None):
        nonlocal read_count
        assert path == log
        assert expected_identity is None or expected_identity == identity
        read_count += 1
        if read_count == 1:
            return identity, initial
        if read_count == 3:
            store.select(session, 1042, remote)
        return identity, completed

    dispatched = []

    def publish(repository, candidate_remote, project_id, entries, *, git):
        assert (repository, candidate_remote, project_id) == (
            project,
            remote,
            store.project_id,
        )
        (entry,) = entries
        dispatched.append(entry.data)
        assert validate_public_receipt(entry.data)["story"] == 468
        return "f" * 40

    monkeypatch.setattr("aitm_usage.effort.session_watch._thread_path", lambda *_: log)
    monkeypatch.setattr("aitm_usage.effort.session_watch._read", read)
    monkeypatch.setattr("aitm_usage.effort.session_watch._writer", lambda *_: object())
    monkeypatch.setattr("aitm_usage.effort.session_watch.publish_receipts", publish)
    args = Namespace(
        session=session,
        thread=SESSION,
        account="fixture",
        working_directory=project,
        rollout_root=project,
        publish_to=project,
        writer_actor=None,
        codex="codex",
        admission_seconds=5,
    )
    assert watch_composer(store, args) == 0
    with store._transaction() as db:
        (attempt,) = db.execute("SELECT attempt FROM session_codex_watch").fetchone()
    assert retry_composer_publication(store, session, UUID(attempt)) == "f" * 40
    assert len(dispatched) == 2 and dispatched[0] == dispatched[1]


def test_composer_idle_guard_rejects_a_later_prompt():
    from test_effort_session_codex import frame

    from aitm_usage.effort.session_watch import _require_idle_tail

    completed = [event("task_complete", turn_id=TURN)]
    _require_idle_tail(completed, TURN)
    with pytest.raises(ValueError, match="after the bound terminal"):
        _require_idle_tail(completed + [frame("response_item", role="user")], TURN)


def test_story_reselection_before_binding_holds_the_expired_selection(tmp_path):
    from uuid import UUID, uuid4

    from test_effort_session_codex import SESSION

    from aitm_usage.effort.session import SessionStore
    from aitm_usage.effort.session_watch import _bind_intent, _record_intent

    private = tmp_path / "private"
    private.mkdir(mode=0o700)
    store = SessionStore(private / "effort.sqlite", uuid4())
    session, attempt = UUID(SESSION), uuid4()
    store.select(session, 468, "fixture")
    intent = {"expires": 9e10}
    launch = store.reference("launch", str(attempt))
    _record_intent(store, session, attempt, intent, launch=launch)
    store.select(session, 1042, "fixture")
    store.select(session, 468, "fixture")
    with pytest.raises(ValueError, match="re-selection"):
        _bind_intent(store, session, attempt, launch, None, intent | {"turn": TURN})
    assert store.expected(session, attempt).native is None

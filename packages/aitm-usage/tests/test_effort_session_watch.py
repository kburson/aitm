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


@pytest.mark.parametrize("late_input", [None, "before", "during", "lost-confirmation"])
def test_composer_watcher_freezes_one_receipt_on_the_original_story(
    tmp_path, monkeypatch, late_input
):
    from argparse import Namespace
    from uuid import UUID, uuid4

    from test_effort_session_codex import (
        CHILD,
        SESSION,
        current_child_transcript,
        frame,
        metadata,
        transcript_bytes,
    )

    from aitm_usage.effort.session import SessionStore, validate_public_receipt
    from aitm_usage.effort.session_cli import _batch, _canonical, _read_batch
    from aitm_usage.effort.session_codex import recover_codex_desktop
    from aitm_usage.effort.session_codex_child import expect_supervised_child
    from aitm_usage.effort.session_watch import (
        authorize_composer_closeout,
        composer_publication_status,
        publish_ready_composer_cohort,
        recover_composer,
        retry_composer_publication,
        watch_composer,
    )

    project = tmp_path.resolve()
    private = project / "private"
    private.mkdir(mode=0o700)
    session = UUID(SESSION)
    remote = str(project / "planning.git")
    child = uuid4()
    store = SessionStore(private / "effort.sqlite", UUID(int=10))
    store.select(session, 468, remote)
    log = project / f"rollout-{SESSION}.jsonl"
    initial = transcript_bytes([metadata()])
    records = turn()
    records[1]["payload"]["cwd"] = str(project)
    completed = initial + transcript_bytes(records)
    if late_input == "before":
        completed += transcript_bytes([frame("response_item", role="user")])
    log.write_bytes(completed)
    stat = log.stat()
    identity = stat.st_dev, stat.st_ino
    read_count = 0

    def read(path, expected_identity=None):
        nonlocal read_count
        assert path == log
        assert expected_identity is None or expected_identity == identity
        read_count += 1
        if read_count in (1, 2):
            return identity, initial
        if read_count == 4:
            with store._transaction() as db:
                (attempt,) = db.execute(
                    "SELECT attempt FROM session_codex_watch"
                ).fetchone()
            expect_supervised_child(
                store, session, child, UUID(attempt), "supervised-launch"
            )
            authorize_composer_closeout(
                store, session, UUID(attempt), project, None, [child]
            )
            store.select(session, 1042, remote)
        if read_count == 5:
            return identity, initial + transcript_bytes(records[:-1])
        if late_input in ("during", "lost-confirmation") and dispatched:
            return identity, completed + transcript_bytes(
                [frame("response_item", role="user")]
            )
        return identity, completed

    dispatched = []

    def publish(
        repository, candidate_remote, project_id, entries, *, git, allow_write=True
    ):
        assert (repository, candidate_remote, project_id) == (
            project,
            remote,
            store.project_id,
        )
        (entry,) = entries
        if not allow_write:
            assert late_input == "lost-confirmation" and dispatched == [entry.data]
            return "f" * 40
        dispatched.append(entry.data)
        if late_input == "lost-confirmation":
            raise InterruptedError("accepted before local confirmation")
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
        codex="codex",
        admission_seconds=5,
    )

    def lose_worker(*_):
        raise InterruptedError("observer ended before settlement")

    with monkeypatch.context() as interrupted:
        interrupted.setattr(
            "aitm_usage.effort.session_watch.recover_composer", lose_worker
        )
        with pytest.raises(InterruptedError, match="before settlement"):
            watch_composer(store, args)
    assert not store.public_receipts(session)
    with store._transaction() as db:
        (attempt,) = db.execute("SELECT attempt FROM session_codex_watch").fetchone()
    recovered = SessionStore(private / "effort.sqlite", store.project_id)
    if late_input == "before":
        with pytest.raises(ValueError, match="after the bound terminal"):
            recover_composer(recovered, session, UUID(attempt), "codex")
        assert recovered.public_receipts(session) and not dispatched
        assert not recovered.public_receipts(session, include_managed=False)
        return
    if late_input == "lost-confirmation":
        with pytest.raises(InterruptedError, match="before local confirmation"):
            recover_composer(recovered, session, UUID(attempt), "codex")
        assert retry_composer_publication(recovered, session, UUID(attempt)) == "f" * 40
        with recovered._transaction() as db:
            (raw,) = db.execute(
                "SELECT payload FROM session_codex_watch WHERE attempt=?", (attempt,)
            ).fetchone()
        import json

        retained = json.loads(raw)
        assert retained["confirmed_tip"] == "f" * 40
        assert retained["initial_idle_verified"] is False
        return
    assert recover_composer(recovered, session, UUID(attempt), "codex") == 0
    assert composer_publication_status(recovered, session) == {
        UUID(attempt): "pending-publication"
    }
    assert len(dispatched) == 1

    child_expectation = recovered.expected(session, child)
    capture = recover_codex_desktop(
        child_expectation.enrollment,
        account=recovered.reference("codex-account", "fixture"),
        pseudonymize=recovered.reference,
        path=current_child_transcript(),
        session_id=CHILD,
        turn_id=CHILD_TURN,
        parent_session_id=SESSION,
        parent_turn_id=TURN,
        expected_root_turn_id=TURN,
    )
    receipt = capture.observation.receipt
    recovered.bind(session, child, child_expectation.launch, receipt.turn)
    recovered.accept(session, receipt)
    assert (
        publish_ready_composer_cohort(recovered, session, UUID(attempt), child=child)
        == "f" * 40
    )
    expected_status = (
        {UUID(attempt): "published-idle-unverified"} if late_input == "during" else {}
    )
    assert composer_publication_status(recovered, session) == expected_status
    assert retry_composer_publication(recovered, session, UUID(attempt)) == "f" * 40
    assert dispatched[0] == dispatched[1] == dispatched[3]
    assert dispatched[2] == dispatched[4] != dispatched[0]
    assert not recovered.public_receipts(session, include_managed=False)
    import json

    assert json.loads(_batch(recovered, session, 468))["receipts"] == []
    batch = project / "managed.json"
    batch.write_bytes(
        _canonical(
            {
                "schema": "aitm.session-batch/v1",
                "project": str(recovered.project_id),
                "story": 468,
                "receipts": [validate_public_receipt(dispatched[0])],
            }
        )
    )
    with pytest.raises(ValueError, match="exact authorized closeout"):
        _read_batch(batch, recovered, 468)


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


@pytest.mark.parametrize(
    "fields, expected",
    [
        ("method=thread/resume errorCode=null hadPending=true", True),
        ("method=thread/read errorCode=null hadPending=true", False),
        ("method=thread/resume errorCode=timeout hadPending=true", False),
        ("method=thread/resume errorCode=null hadPending=false", False),
        ("method=thread/resume errorCode=null hadPending=true errorCode=null", False),
    ],
)
def test_restart_accepts_only_a_fresh_successful_resume(fields, expected):
    from datetime import datetime, timezone
    from uuid import UUID

    from aitm_usage.effort.session_codex_restart import matching_resume

    instant = datetime(2026, 12, 5, tzinfo=timezone.utc)
    session = UUID(TURN)
    line = f"{instant.isoformat()} response_routed {fields} conversationId={session}"
    assert matching_resume(line, session, instant.timestamp()) is expected
    assert not matching_resume(line, session, instant.timestamp() + 1)
    assert not matching_resume(line, UUID(CHILD_TURN), instant.timestamp())


def test_supervised_child_requires_the_original_owner_dispatch(tmp_path, monkeypatch):
    from argparse import Namespace
    from uuid import UUID, uuid4

    from test_effort_session_codex import (
        CHILD,
        OTHER,
        SESSION,
        current_child_transcript,
        metadata,
        transcript_bytes,
    )

    from aitm_usage.effort import Role
    from aitm_usage.effort.receipts import NativeTurn
    from aitm_usage.effort.session import SessionStore, validate_public_receipt
    from aitm_usage.effort.session_codex_child import (
        expect_supervised_child,
        settle_supervised_child,
    )

    root = tmp_path.resolve()
    private = root / "private"
    private.mkdir(mode=0o700)
    owner, parent, child_attempt = UUID(SESSION), uuid4(), uuid4()
    store = SessionStore(private / "effort.sqlite", uuid4())
    store.select(owner, 468, "fixture")
    reference = store.reference("launch", str(parent))
    store.expect(owner, parent, Role.ORCHESTRATOR, reference)
    native = NativeTurn(
        "codex",
        "0.171.0-alpha.13.2",
        "desktop",
        store.reference("codex-account", "fixture"),
        store.reference("codex-session", SESSION),
        store.reference("codex-turn", f"{SESSION}:{TURN}"),
    )
    store.bind(owner, parent, reference, native)
    store.select(owner, 1042, "fixture")
    expect_supervised_child(store, owner, child_attempt, parent, "dispatch")
    paths = {key: root / f"rollout-{key}.jsonl" for key in (SESSION, CHILD)}
    paths[SESSION].write_bytes(transcript_bytes([metadata(), *turn()]))
    paths[CHILD].write_bytes(current_child_transcript().data)
    monkeypatch.setattr(
        "aitm_usage.effort.session_codex_child._thread_path",
        lambda executable, project, rollout_root, thread: paths[thread],
    )
    args = Namespace(
        child=UUID(CHILD),
        child_turn=UUID(CHILD_TURN),
        owner_turn=UUID(OTHER),
        session=owner,
        working_directory=root,
        rollout_root=root,
        attempt=child_attempt,
        launch="dispatch",
        codex="codex",
    )
    with pytest.raises(ValueError, match="independent dispatch evidence"):
        settle_supervised_child(store, args)
    assert not store.public_receipts(owner)
    args.owner_turn = UUID(TURN)
    assert settle_supervised_child(store, args) == 0
    (receipt,) = store.public_receipts(owner)
    captured = validate_public_receipt(receipt)
    assert captured["story"] == 468
    assert captured["tokens"]["total_tokens"] == 67052
    assert settle_supervised_child(store, args) == 0
    assert store.public_receipts(owner) == (receipt,)


@pytest.mark.parametrize("order", ["old-first", "new-first", "plain-intermediary"])
def test_verified_reselection_preserves_the_old_complete_start(tmp_path, order):
    from hashlib import sha256
    from time import time
    from uuid import UUID, uuid4

    from test_effort_session_codex import SESSION, metadata, transcript_bytes

    from aitm_usage.effort.receipts import NativeTurn
    from aitm_usage.effort.session import SessionStore
    from aitm_usage.effort.session_watch import _bind_intent, _record_intent

    root = tmp_path.resolve()
    private = root / "private"
    private.mkdir(mode=0o700)
    store = SessionStore(private / "effort.sqlite", uuid4())
    session, old, new = UUID(SESSION), uuid4(), uuid4()
    remote = "fixture"
    store.select(session, 468, remote)
    path = root / f"rollout-{SESSION}.jsonl"
    initial = transcript_bytes([metadata()])
    path.write_bytes(initial)
    stat = path.stat()
    identity = (stat.st_dev, stat.st_ino)
    intent = {
        "expires": time() + 60,
        "path": str(path),
        "identity": identity,
        "offset": len(initial),
        "prefix_sha256": sha256(initial).hexdigest(),
        "remote": remote,
    }
    first = store.reference("launch", str(old))
    next_launch = store.reference("launch", str(new))
    _record_intent(store, session, old, intent, launch=first)
    if order == "plain-intermediary":
        store.select(session, 1041, remote)
    complete = initial + transcript_bytes([turn()[0]])
    path.write_bytes(complete)
    next_intent = {
        **intent,
        "offset": len(complete),
        "prefix_sha256": sha256(complete).hexdigest(),
    }
    next_intent.pop("generation")
    native = NativeTurn(
        "codex",
        "0.171.0-alpha.13.2",
        "desktop",
        store.reference("codex-account", "fixture"),
        store.reference("codex-session", SESSION),
        store.reference("codex-turn", f"{SESSION}:{TURN}"),
    )

    def bind():
        _bind_intent(
            store,
            session,
            old,
            first,
            native,
            intent | {"turn": TURN, "start_offset": len(initial)},
        )

    if order == "old-first":
        bind()
    _record_intent(
        store, session, new, next_intent, launch=next_launch, selection=(1042, None)
    )
    if order == "plain-intermediary":
        with pytest.raises(ValueError, match="ambiguous"):
            bind()
        assert store.expected(session, old).native is None
        return
    if order == "new-first":
        bind()
    assert store.expected(session, old).native == native
    assert store.expected(session, old).enrollment.story == 468
    assert store.expected(session, new).enrollment.story == 1042


def test_file_change_before_durable_readiness_holds_the_slot(tmp_path):
    from hashlib import sha256
    from time import time
    from uuid import UUID, uuid4

    from test_effort_session_codex import SESSION, metadata, transcript_bytes

    from aitm_usage.effort.session import SessionStore
    from aitm_usage.effort.session_watch import (
        _record_intent,
        _verify_committed_readiness,
    )

    root = tmp_path.resolve()
    private = root / "private"
    private.mkdir(mode=0o700)
    store = SessionStore(private / "effort.sqlite", uuid4())
    session, attempt = UUID(SESSION), uuid4()
    store.select(session, 468, "fixture")
    path = root / f"rollout-{SESSION}.jsonl"
    initial = transcript_bytes([metadata()])
    path.write_bytes(initial)
    stat = path.stat()
    identity = (stat.st_dev, stat.st_ino)
    intent = {
        "expires": time() + 60,
        "path": str(path),
        "identity": identity,
        "offset": len(initial),
        "prefix_sha256": sha256(initial).hexdigest(),
        "ready_verified": False,
    }
    _record_intent(
        store, session, attempt, intent, launch=store.reference("launch", str(attempt))
    )
    with path.open("ab") as stream:
        stream.write(transcript_bytes([turn()[0]]))
    with pytest.raises(ValueError, match="before verified readiness"):
        _verify_committed_readiness(store, session, attempt, path, identity, initial)
    assert store.status(session) == {attempt: "pending-binding"}

"""Exercise Desktop observer boundaries without launching clients or publishing."""

import json
import os
import queue
import subprocess
from contextlib import nullcontext
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, call
from uuid import UUID

import pytest
from test_effort_session_codex import (
    SESSION,
    TURN,
    event,
    frame,
    metadata,
    transcript_bytes,
    turn,
)
from test_effort_session_publication import receipt
from test_effort_session_unit import BOUND, LAUNCH, PROJECT, USAGE

from aitm_usage.effort import session_watch as watch
from aitm_usage.effort.store import EffortError
from aitm_usage.types import SourceRef

WORKSPACE = Path("/fixture/project")
ROLLOUT = Path("/fixture/rollouts")
EXACT = ROLLOUT / f"rollout-{SESSION}.jsonl"
DATABASE = Path("/fixture/data/effort.db")
REMOTE = str(WORKSPACE / "planning.git")
SSH_REMOTE = "git@github.com:fixture/planning.git"
ACTOR = "fixture-user"
ATTEMPT = UUID(int=87)
CHILD = UUID(int=88)
RUN_ID = UUID(SESSION)
STORY = 457
IDENTITY = (17, 29)
HEADER = transcript_bytes([metadata()])
START = turn()[0]
TERMINAL = turn()[-1]


@pytest.fixture
def resolved_paths(monkeypatch):
    resolve = Mock(side_effect=lambda path, **_: path)
    monkeypatch.setattr(Path, "resolve", lambda path, **kwargs: resolve(path, **kwargs))
    return resolve


@pytest.mark.parametrize(
    ("case", "message"),
    [
        ("valid", None),
        ("process-exited", None),
        ("timeout", "thread read timed out"),
        ("malformed", "thread read timed out"),
        ("partial", "thread read timed out"),
        ("overflow", "thread read timed out"),
        ("wrong-response", "unexpected response"),
        ("wrong-thread", "exact authorized thread"),
        ("wrong-project", "outside the authorized project"),
        ("missing-path", "no retained path"),
        ("outside-root", "outside the authorized rollout root"),
        ("symlink", "outside the authorized rollout root"),
        ("wrong-basename", "outside the authorized rollout root"),
    ],
)
def test_app_server_resolves_only_authorized_thread_with_bounded_protocol(
    monkeypatch, resolved_paths, case, message
):
    target = {"id": SESSION, "cwd": str(WORKSPACE), "path": str(EXACT)}
    if case == "wrong-thread":
        target["id"] = TURN
    elif case == "wrong-project":
        target["cwd"] = "/other/project"
    elif case == "missing-path":
        target["path"] = None
    elif case == "outside-root":
        target["path"] = str(Path("/other") / EXACT.name)
    elif case == "symlink":
        resolved_paths.side_effect = lambda path, **_: (
            EXACT.with_name("replacement.jsonl") if path == EXACT else path
        )
    elif case == "wrong-basename":
        target["path"] = str(EXACT.with_name("unrelated.jsonl"))

    responses = transcript_bytes(
        [
            {"method": "progress"},
            {"id": 1, "result": {}},
            {"id": 5 if case == "wrong-response" else 2, "result": {"thread": target}},
        ]
    )
    if case == "timeout":
        responses = b""
    elif case == "malformed":
        responses = b"invalid\n"
    elif case == "partial":
        responses = responses.splitlines(keepends=True)[0].rstrip(b"\n")

    class Replies:
        def __init__(self, *, maxsize):
            assert maxsize == 32
            self.replies = []

        def put_nowait(self, value):
            if case == "overflow":
                raise queue.Full
            self.replies.append(value)

        def get(self, *, timeout):
            assert timeout == 6
            if not self.replies:
                raise queue.Empty
            return self.replies.pop(0)

    mock_thread = Mock()

    def spawn_thread(*, target, daemon):
        assert daemon
        mock_thread.start.side_effect = target
        return mock_thread

    stdin = BytesIO()
    process = SimpleNamespace(
        stdin=stdin,
        stdout=BytesIO(responses),
        poll=Mock(return_value=0 if case == "process-exited" else None),
        kill=Mock(),
        wait=Mock(),
    )
    popen = Mock(return_value=nullcontext(process))
    monkeypatch.setattr(
        watch, "subprocess", SimpleNamespace(Popen=popen, PIPE=-1, DEVNULL=-3)
    )
    monkeypatch.setattr(
        watch,
        "queue",
        SimpleNamespace(Queue=Replies, Full=queue.Full, Empty=queue.Empty),
    )
    monkeypatch.setattr(watch, "Thread", spawn_thread)
    if message is None:
        assert watch._thread_path("fixture-codex", WORKSPACE, ROLLOUT, SESSION) == EXACT
        assert [json.loads(row) for row in stdin.getvalue().splitlines()] == [
            {
                "method": "initialize",
                "id": 1,
                "params": {
                    "clientInfo": {"name": "aitm_effort", "version": "1"},
                    "capabilities": {"experimentalApi": True},
                },
            },
            {"method": "initialized"},
            {
                "method": "thread/read",
                "id": 2,
                "params": {"threadId": SESSION, "includeTurns": False},
            },
        ]
    else:
        with pytest.raises(EffortError, match=message):
            watch._thread_path("fixture-codex", WORKSPACE, ROLLOUT, SESSION)
    popen.assert_called_once_with(
        ["fixture-codex", "app-server", "--listen", "stdio://"],
        cwd=WORKSPACE,
        stdin=-1,
        stdout=-1,
        stderr=-3,
    )
    assert process.kill.call_count == (case != "process-exited")
    process.wait.assert_called_once_with()
    mock_thread.join.assert_called_once_with(timeout=1)


@pytest.mark.parametrize(
    ("case", "message"),
    [
        ("valid", None),
        ("changed", "identity changed"),
        ("empty", "is empty"),
        ("oversize", "supported size"),
    ],
)
def test_bounded_rollout_read_rechecks_identity_before_read(monkeypatch, case, message):
    stream = Mock()
    descriptor = 424242
    stream.fileno.return_value = descriptor
    stream.read.return_value = (
        b"" if case == "empty" else b"x" * (8 if case == "oversize" else 7)
    )
    monkeypatch.setattr(watch, "_MAX_FILE", 7)
    open_path = Path.open
    monkeypatch.setattr(
        Path,
        "open",
        lambda path, *args, **kwargs: (
            nullcontext(stream) if path == EXACT else open_path(path, *args, **kwargs)
        ),
    )
    inspect = Mock(return_value=SimpleNamespace(st_dev=IDENTITY[0], st_ino=IDENTITY[1]))
    actual_fstat = os.fstat
    monkeypatch.setattr(
        os, "fstat", lambda fd: inspect(fd) if fd == descriptor else actual_fstat(fd)
    )
    expected = (9, 9) if case == "changed" else IDENTITY
    if message is None:
        assert watch._read(EXACT, expected) == (IDENTITY, b"x" * 7)
    else:
        with pytest.raises(EffortError, match=message):
            watch._read(EXACT, expected)
    inspect.assert_called_once_with(descriptor)
    if case == "changed":
        stream.read.assert_not_called()
    else:
        stream.read.assert_called_once_with(8)


@pytest.mark.parametrize(
    ("case", "message"),
    [
        ("local", None),
        ("protected", None),
        ("actor-missing", "expected writer actor"),
        ("invalid-endpoint", "authorized GitHub SSH"),
        ("invalid-actor", "authorized GitHub SSH"),
        ("ssh-command", "identity could not be verified"),
        ("ssh-variant", "identity could not be verified"),
        ("timeout", "identity check timed out"),
        ("ssh-actor", "authorization did not match"),
        ("not-permitted", "authorization did not match"),
        ("gh-actor", "authorization did not match"),
    ],
)
def test_publication_writer_checks_literal_endpoint_identity_and_repository_permission(
    monkeypatch, case, message
):
    git = Mock()
    factory = Mock(return_value=git)
    monkeypatch.setattr(watch, "GitReceiptPublisher", factory)
    disabled = SimpleNamespace(returncode=1, stdout=b"")
    changed = SimpleNamespace(returncode=0, stdout=b"fixture override")
    git._run.side_effect = [
        changed if case == "ssh-command" else disabled,
        changed if case == "ssh-variant" else disabled,
    ]
    remote = REMOTE if case in ("local", "invalid-endpoint") else SSH_REMOTE
    actor = None if case in ("local", "actor-missing") else ACTOR
    if case == "invalid-actor":
        actor = "malformed-actor!"
    run = Mock(
        side_effect=[
            SimpleNamespace(
                returncode=1,
                stdout="",
                stderr=f"Hi {ACTOR if case != 'ssh-actor' else 'other'}!",
            ),
            SimpleNamespace(
                returncode=0, stdout="false" if case == "not-permitted" else "true"
            ),
            SimpleNamespace(
                returncode=0, stdout="other" if case == "gh-actor" else ACTOR
            ),
        ]
    )
    if case == "timeout":
        run.side_effect = subprocess.TimeoutExpired("ssh", 8)
    monkeypatch.setattr(
        watch,
        "subprocess",
        SimpleNamespace(run=run, TimeoutExpired=subprocess.TimeoutExpired),
    )
    if message is None:
        assert watch._writer(WORKSPACE, remote, actor) is git
    else:
        with pytest.raises(EffortError, match=message):
            watch._writer(WORKSPACE, remote, actor)
    git.require_origin.assert_called_once_with(remote)
    if case in (
        "local",
        "actor-missing",
        "invalid-endpoint",
        "invalid-actor",
        "ssh-command",
        "ssh-variant",
    ):
        run.assert_not_called()
    elif case == "protected":
        run.assert_has_calls(
            [
                call(
                    ["ssh", "-o", "BatchMode=yes", "-T", "git@github.com"],
                    cwd=WORKSPACE,
                    capture_output=True,
                    text=True,
                    timeout=8,
                    check=False,
                ),
                call(
                    [
                        "gh",
                        "api",
                        "repos/fixture/planning",
                        "--jq",
                        "[.permissions.push] | .[0]",
                    ],
                    cwd=WORKSPACE,
                    capture_output=True,
                    text=True,
                    timeout=8,
                    check=False,
                ),
                call(
                    ["gh", "api", "user", "--jq", ".login"],
                    cwd=WORKSPACE,
                    capture_output=True,
                    text=True,
                    timeout=8,
                    check=False,
                ),
            ]
        )


@pytest.mark.parametrize("platform", ["posix", "nt"])
def test_detached_worker_starts_exact_invocation_and_restricts_log(
    monkeypatch, resolved_paths, platform
):
    operations = Mock()
    log = BytesIO()
    path = DATABASE.parent / f"codex-worker-{ATTEMPT.hex}.log"
    filesystem = SimpleNamespace(name=platform, O_CREAT=1, O_EXCL=2, O_WRONLY=4)
    filesystem.open = operations.open
    filesystem.open.return_value = 14
    filesystem.fdopen = operations.fdopen
    filesystem.fdopen.return_value = nullcontext(log)
    monkeypatch.setattr(watch, "uuid4", lambda: ATTEMPT)
    monkeypatch.setattr(watch, "os", filesystem)
    monkeypatch.setattr(watch, "sys", SimpleNamespace(executable="/fixture/python"))
    monkeypatch.setattr(
        watch,
        "subprocess",
        SimpleNamespace(
            CREATE_NEW_PROCESS_GROUP=1,
            DETACHED_PROCESS=4,
            DEVNULL=-3,
            Popen=operations.Popen,
        ),
    )
    command = ["session-watch-codex", SESSION]
    args = SimpleNamespace(database=DATABASE, project=PROJECT)
    assert watch.launch_detached_codex_worker(args, command) == path
    options = {"creationflags": 5} if platform == "nt" else {"start_new_session": True}
    assert operations.mock_calls == [
        call.open(path, 7, 0o600),
        call.fdopen(14, "wb"),
        call.Popen(
            [
                "/fixture/python",
                "-m",
                "aitm_usage.effort.cli",
                "--database",
                str(DATABASE),
                "--project",
                str(PROJECT),
                *command,
            ],
            stdin=-3,
            stdout=log,
            stderr=log,
            **options,
        ),
    ]


def test_retained_boundary_rejects_invalid_rows_or_changed_prefix(monkeypatch):
    with pytest.raises(EffortError, match="invalid record"):
        watch._rows(b"[]\n")
    intent = {
        "path": str(EXACT),
        "identity": IDENTITY,
        "offset": len(HEADER),
        "prefix_sha256": sha256(HEADER).hexdigest(),
    }
    read = Mock(return_value=(IDENTITY, b"replaced" + HEADER))
    monkeypatch.setattr(watch, "_read", read)
    with pytest.raises(EffortError, match="prefix changed"):
        watch._bound_evidence(intent)
    read.assert_called_once_with(EXACT, IDENTITY)


def test_composer_lineage_checks_resume_offsets_and_terminal_identity():
    notice = event("fixture-progress")
    assert watch.find_composer_start([notice], [START]) == TURN
    mismatch = event("task_started", **(START["payload"] | {"root_turn_id": SESSION}))
    with pytest.raises(EffortError, match="conflicting lineage"):
        watch.find_composer_start((), [mismatch])
    with pytest.raises(EffortError, match="exact composer start"):
        watch._start_offset(transcript_bytes([notice]), len(HEADER), TURN)
    assert watch._start_offset(
        transcript_bytes([notice, START]), len(HEADER), TURN
    ) == (len(HEADER) + len(transcript_bytes([notice])))
    with pytest.raises(EffortError, match="Competing Codex start"):
        watch.composition_terminal([START, START], TURN)
    wrong = event("task_complete", turn_id=SESSION, root_turn_id=TURN)
    with pytest.raises(EffortError, match="terminal does not match"):
        watch.composition_terminal([START, wrong], TURN)
    with pytest.raises(EffortError, match="terminal is missing"):
        watch._require_idle_tail([{"payload": []}, START], TURN)


@pytest.fixture
def state(monkeypatch, resolved_paths):
    intent = {
        "path": str(EXACT),
        "identity": list(IDENTITY),
        "offset": len(HEADER),
        "generation": 1,
        "ready_verified": True,
        "expires": 100,
        "prefix_sha256": sha256(HEADER).hexdigest(),
        "account_ref": BOUND.native.account.value,
        "owner_version": BOUND.native.version,
        "project": str(WORKSPACE),
        "root": str(ROLLOUT),
        "remote": REMOTE,
        "story": STORY,
        "turn": TURN,
    }
    database = Mock()
    store = Mock(project_id=PROJECT)
    store._transaction.side_effect = lambda **_: nullcontext(database)
    store._expected.return_value = BOUND
    store._expect.return_value = BOUND
    store.public_attempt.side_effect = lambda member: (
        "5" * 64 if member == ATTEMPT else "6" * 64
    )
    store._selection_generation.return_value = 1
    store.reference.side_effect = lambda namespace, value: SourceRef(
        f"hmac-sha256:{'a' * 64}:{sha256(value.encode()).hexdigest()}"
    )
    store.remote.return_value = REMOTE
    store.public_receipts.return_value = []
    state = SimpleNamespace(intent=intent, exists=True, rows=[], updated=[], result=1)

    def query(sql, params=()):
        if "FROM sqlite_master" in sql:
            return SimpleNamespace(fetchone=lambda: (1,) if state.exists else None)
        if "SELECT payload FROM session_codex_watch" in sql:
            assert params == (str(RUN_ID), str(ATTEMPT))
            return SimpleNamespace(
                fetchone=lambda: (json.dumps(state.intent),) if state.intent else None
            )
        if "SELECT attempt, payload FROM session_codex_watch" in sql:
            return SimpleNamespace(fetchall=lambda: state.rows)
        if "UPDATE session_codex_watch" in sql:
            updated = json.loads(params[0])
            state.updated.append(updated)
            return SimpleNamespace(rowcount=state.result)
        return None

    database.execute.side_effect = query
    clock = Mock(return_value=0.0)
    monkeypatch.setattr(watch, "time", clock)
    writer = Mock()
    monkeypatch.setattr(watch, "_writer", writer)
    read = Mock(return_value=(IDENTITY, HEADER))
    monkeypatch.setattr(watch, "_read", read)
    monkeypatch.setattr(watch, "_thread_path", Mock(return_value=EXACT))
    return state, store, database, read, writer


@pytest.mark.parametrize(
    "condition",
    ["update", "stale-selection", "changed-prefix", "already-armed", "old-path"],
)
def test_record_intent_holds_stale_or_duplicate_readiness_and_keeps_unrelated_records(
    state, condition
):
    fixture, store, database, read, _ = state
    intent = fixture.intent | {"generation": 1}
    del intent["turn"]
    selection = (STORY, None)
    launch = LAUNCH
    if condition == "update":
        launch = None
    elif condition == "stale-selection":
        intent["generation"] = 0
    elif condition == "changed-prefix":
        read.return_value = IDENTITY, HEADER + b"more"
    elif condition == "already-armed":
        selection = None
        fixture.rows = [(str(CHILD), json.dumps(intent))]
    elif condition == "old-path":
        store._selection_generation.side_effect = [0, 1]
        intent["generation"] = 0
        fixture.rows = [
            (str(CHILD), json.dumps(intent | {"path": "/fixture/unrelated"}))
        ]

    if condition in ("stale-selection", "changed-prefix", "already-armed"):
        with pytest.raises(
            EffortError, match="selection changed|boundary changed|already armed"
        ):
            watch._record_intent(
                store, RUN_ID, ATTEMPT, intent, launch=launch, selection=selection
            )
        store._expect.assert_not_called()
    else:
        expected = watch._record_intent(
            store, RUN_ID, ATTEMPT, intent, launch=launch, selection=selection
        )
        if launch is None:
            assert expected is None and fixture.updated == [intent]
        else:
            assert expected == BOUND and fixture.updated == []
            store._manage_closeout.assert_called_once_with(database, ATTEMPT)


@pytest.mark.parametrize("condition", ["unverified", "expired", "missing"])
def test_binding_requires_verified_unexpired_observer_row(state, condition):
    fixture, store, _, _, _ = state
    pending = fixture.intent.copy()
    if condition == "unverified":
        fixture.intent["ready_verified"] = False
    elif condition == "expired":
        fixture.result = 0
    elif condition == "missing":
        fixture.intent = None
    with pytest.raises(
        EffortError, match="never verified|no longer available|No authorized"
    ):
        watch._bind_intent(store, RUN_ID, ATTEMPT, LAUNCH, BOUND.native, pending)
    store._bind.assert_not_called()


@pytest.mark.parametrize(
    "condition",
    [
        "unbound",
        "unrelated-child",
        "idempotent",
        "changed-actor",
        "changed-remote",
        "missing-start",
        "finished",
        "valid",
    ],
)
def test_closeout_authorization_requires_current_active_bound_turn_and_cohort(
    state, monkeypatch, condition
):
    fixture, store, _, _, writer = state
    args = (store, RUN_ID, ATTEMPT, WORKSPACE, None)
    extra = ()
    authority = {"repository": str(WORKSPACE), "actor": None, "cohort": ["5" * 64]}
    rows = [START]
    if condition == "unbound":
        fixture.intent.pop("turn")
    elif condition == "unrelated-child":
        extra = ([CHILD],)
    elif condition in ("idempotent", "changed-actor"):
        fixture.intent.update(authority)
        if condition == "changed-actor":
            args = (*args[:-1], ACTOR)
    elif condition == "changed-remote":
        fixture.intent["remote"] = "/fixture/unrelated"
    elif condition == "missing-start":
        rows = [event("other")]
    elif condition == "finished":
        rows.append(TERMINAL)
    monkeypatch.setattr(watch, "_bound_evidence", Mock(return_value=(HEADER, rows)))
    if condition in ("idempotent", "valid"):
        watch.authorize_composer_closeout(*args, *extra)
        assert fixture.updated == (
            [fixture.intent | authority] if condition == "valid" else []
        )
    else:
        with pytest.raises(
            EffortError,
            match="Pending binding|unrelated child|different writer|remote changed|no longer retained|requires an active",
        ):
            watch.authorize_composer_closeout(*args, *extra)
        assert fixture.updated == []
    writer.assert_called_once_with(WORKSPACE, REMOTE, args[-1])


@pytest.mark.parametrize(
    "condition",
    [
        "no-table",
        "missing-owner",
        "missing-row",
        "no-authority",
        "other-child",
        "owner-not-ready",
        "wrong-story",
        "unchanged",
    ],
)
def test_ready_publication_requires_exact_cohort_and_available_owner(
    state, monkeypatch, condition
):
    fixture, store, _, _, _ = state
    fixture.intent.update(repository=str(WORKSPACE), actor=None)
    child = None
    retry = Mock(return_value="confirmed")
    monkeypatch.setattr(watch, "retry_composer_publication", retry)
    if condition == "no-table":
        fixture.exists = False
    elif condition in ("missing-row", "missing-owner"):
        fixture.intent = None
        child = CHILD if condition == "missing-row" else None
    elif condition == "no-authority":
        fixture.intent.pop("repository")
    elif condition == "other-child":
        child = CHILD
    elif condition == "wrong-story":
        store.public_receipts.return_value = [receipt(story=STORY + 1).data]
    elif condition == "unchanged":
        fixture.intent["entries"] = [receipt().data.decode()]

    if condition in ("missing-owner", "wrong-story"):
        with pytest.raises(EffortError, match="No authorized|does not match"):
            watch.publish_ready_composer_cohort(store, RUN_ID, ATTEMPT, child=child)
    elif condition == "unchanged":
        assert (
            watch.publish_ready_composer_cohort(store, RUN_ID, ATTEMPT) == "confirmed"
        )
        retry.assert_called_once_with(store, RUN_ID, ATTEMPT)
    else:
        assert (
            watch.publish_ready_composer_cohort(store, RUN_ID, ATTEMPT, child=child)
            is None
        )
        retry.assert_not_called()
    assert fixture.updated == (
        [fixture.intent | {"expires": 0}] if condition == "no-authority" else []
    )


@pytest.mark.parametrize(
    "condition", ["no-batch", "foreign-cohort", "new-batch-concurrent"]
)
def test_publication_retry_preserves_frozen_cohort_and_concurrent_batches(
    state, monkeypatch, condition
):
    fixture, store, _, _, _ = state
    fixture.intent.update(
        repository=str(WORKSPACE), actor=None, confirmed_tip="previous"
    )
    original = receipt().data.decode()
    publish = Mock(return_value="previous")
    monkeypatch.setattr(watch, "publish_receipts", publish)
    if condition == "foreign-cohort":
        fixture.intent.update(entries=[receipt(story=STORY + 1).data.decode()])
    elif condition == "new-batch-concurrent":
        fixture.intent.update(entries=[original])
        publish.side_effect = lambda *_, **__: (
            fixture.intent.update(
                batches=[[original], [receipt("7" * 64).data.decode()]]
            )
            or "previous"
        )
    if condition == "new-batch-concurrent":
        assert watch.retry_composer_publication(store, RUN_ID, ATTEMPT) == "previous"
        assert fixture.updated[-1]["batches"] == fixture.intent["batches"]
        assert fixture.updated[-1]["expires"] == 100
    else:
        with pytest.raises(EffortError, match="No frozen|authorized cohort"):
            watch.retry_composer_publication(store, RUN_ID, ATTEMPT)
        publish.assert_not_called()
        assert fixture.updated == []


def test_publication_status_ignores_unmanaged_intents_and_absent_table(state):
    fixture, store, _, _, _ = state
    fixture.exists = False
    assert watch.composer_publication_status(store, RUN_ID) == {}
    fixture.exists = True
    fixture.rows = [(str(ATTEMPT), json.dumps(fixture.intent))]
    assert watch.composer_publication_status(store, RUN_ID) == {}


@pytest.mark.parametrize(
    "condition",
    [
        "wrong-thread",
        "partial-header",
        "bad-meta",
        "unsupported-meta",
        "invalid-window",
        "admission-timeout",
        "edited-prefix",
        "terminal-timeout",
        "pending-then-complete",
    ],
)
def test_watch_qualifies_readiness_before_enrolling_and_bounds_polling(
    state, monkeypatch, condition
):
    fixture, store, _, read, _ = state
    args = SimpleNamespace(
        thread=SESSION,
        session=RUN_ID,
        working_directory=WORKSPACE,
        rollout_root=ROLLOUT,
        codex="fixture-codex",
        admission_seconds=2,
        account="private",
    )
    if condition == "wrong-thread":
        args.thread = TURN
    elif condition == "partial-header":
        read.return_value = IDENTITY, HEADER.rstrip(b"\n")
    elif condition == "bad-meta":
        read.return_value = IDENTITY, b'{"payload":[]}\n'
    elif condition == "unsupported-meta":
        read.return_value = IDENTITY, HEADER.replace(b"vscode", b"other")
    elif condition == "invalid-window":
        args.admission_seconds = 0
    elif condition == "edited-prefix":
        read.side_effect = [(IDENTITY, HEADER), (IDENTITY, b"rewritten")]
    elif condition == "terminal-timeout":
        read.side_effect = [
            (IDENTITY, HEADER),
            (IDENTITY, HEADER + transcript_bytes([START])),
        ]
        read.return_value = IDENTITY, HEADER + transcript_bytes([START])

        def reads(*args):
            value = next(responses, read.return_value)
            return value

        responses = iter(read.side_effect)
        read.side_effect = reads
    elif condition == "pending-then-complete":
        read.side_effect = [
            (IDENTITY, HEADER),
            (IDENTITY, HEADER),
            (IDENTITY, HEADER + transcript_bytes([START])),
            (IDENTITY, HEADER + transcript_bytes([START, TERMINAL])),
        ]
    clock = [0.0]
    monkeypatch.setattr(watch, "monotonic", lambda: clock[0])

    def sleep(seconds):
        assert seconds == 0.08
        clock[0] += 1

    monkeypatch.setattr(watch, "sleep", sleep)
    monkeypatch.setattr(watch, "_ACTIVE_SECONDS", 2)
    monkeypatch.setattr(watch, "uuid4", lambda: ATTEMPT)
    recover = Mock(return_value=0)
    bind = Mock()
    armed = Mock()
    monkeypatch.setattr(watch, "_record_intent", armed)
    monkeypatch.setattr(watch, "_bind_intent", bind)
    monkeypatch.setattr(watch, "_verify_committed_readiness", Mock())
    monkeypatch.setattr(watch, "recover_composer", recover)
    if condition in ("admission-timeout", "terminal-timeout", "pending-then-complete"):
        assert watch.watch_composer(store, args) == (
            0 if condition == "pending-then-complete" else 3
        )
        armed.assert_called_once()
        assert bind.call_count == int(condition != "admission-timeout")
        assert recover.call_count == int(condition == "pending-then-complete")
    else:
        with pytest.raises(
            EffortError,
            match="selected session|partial retained|metadata is invalid|outside the observed tuple|outside its allowed range|prefix changed",
        ):
            watch.watch_composer(store, args)
        assert armed.call_count == int(condition == "edited-prefix")
        bind.assert_not_called()
        recover.assert_not_called()


@pytest.mark.parametrize(
    "condition",
    [
        "expired",
        "unverified",
        "changed-path",
        "unbound-pending",
        "unbound-changed-prefix",
        "unbound-new-turn",
        "wrong-start",
        "missing-terminal",
        "wrong-project",
        "missing-receipt",
        "no-rate-or-publication",
        "rate",
    ],
)
def test_recover_composer_preserves_bound_turn_file_and_publication_contract(
    state, monkeypatch, condition
):
    fixture, store, _, read, _ = state
    context = frame("turn_context", turn_id=TURN, cwd=str(WORKSPACE))
    rows = [START, context, TERMINAL]
    adapter = Mock()
    publish = Mock(return_value=None)
    bind = Mock()
    monkeypatch.setattr(watch, "recover_codex_desktop", adapter)
    monkeypatch.setattr(watch, "publish_ready_composer_cohort", publish)
    monkeypatch.setattr(watch, "_bind_intent", bind)
    if condition in (
        "expired",
        "unverified",
        "unbound-pending",
        "unbound-changed-prefix",
        "unbound-new-turn",
    ):
        fixture.intent.pop("turn")
        store._expected.return_value = SimpleNamespace(
            native=None, launch=LAUNCH, enrollment=BOUND.enrollment
        )
    if condition == "expired":
        fixture.intent["expires"] = 0
    elif condition == "unverified":
        fixture.intent["ready_verified"] = False
    elif condition == "changed-path":
        watch._thread_path.return_value = EXACT.with_name("foreign.jsonl")
    elif condition == "unbound-pending":
        rows = []
    elif condition in ("unbound-changed-prefix", "unbound-new-turn"):
        read.return_value = (
            IDENTITY,
            b"changed"
            if condition == "unbound-changed-prefix"
            else HEADER + transcript_bytes(rows),
        )
    elif condition == "wrong-start":
        rows = []
    elif condition == "missing-terminal":
        rows.pop()
    elif condition == "wrong-project":
        context["payload"]["cwd"] = "/fixture/unrelated"
    rates = (
        [SimpleNamespace(model="gpt-6.2-sol", tokens=USAGE.tokens)]
        if condition == "rate"
        else []
    )
    adapter.return_value = SimpleNamespace(
        observation=SimpleNamespace(
            receipt=None if condition == "missing-receipt" else USAGE
        ),
        requests=rates,
    )
    bound = Mock(return_value=(HEADER, rows))
    monkeypatch.setattr(watch, "_bound_evidence", bound)
    if condition in (
        "changed-path",
        "unbound-changed-prefix",
        "wrong-start",
        "wrong-project",
    ):
        with pytest.raises(
            EffortError,
            match="authorized file|prefix changed|exact binding|authorized project",
        ):
            watch.recover_composer(store, RUN_ID, ATTEMPT, "fixture-codex")
        adapter.assert_not_called()
        publish.assert_not_called()
    elif condition in (
        "expired",
        "unverified",
        "unbound-pending",
        "missing-terminal",
        "missing-receipt",
    ):
        assert watch.recover_composer(store, RUN_ID, ATTEMPT, "fixture-codex") == 3
        assert adapter.call_count == int(condition == "missing-receipt")
        publish.assert_not_called()
    else:
        assert watch.recover_composer(store, RUN_ID, ATTEMPT, "fixture-codex") == 0
        publish.assert_called_once_with(store, RUN_ID, ATTEMPT)
        store.accept.assert_called_once_with(
            RUN_ID,
            USAGE,
            watch.RateEvidence("gpt-6.2-sol", (USAGE.tokens,)) if rates else None,
        )
        assert bind.call_count == int(condition == "unbound-new-turn")

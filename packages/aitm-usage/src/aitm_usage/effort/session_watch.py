"""Optional, bounded observer for one ordinary Codex Desktop turn."""

import json
import queue
import subprocess
from collections.abc import Iterable
from pathlib import Path
from threading import Thread
from time import monotonic, sleep, time
from uuid import UUID, uuid4

from .receipts import NativeTurn, Role
from .session import RateEvidence, SessionStore, validate_public_receipt
from .session_codex import recover_codex_desktop
from .session_publication import GitReceiptPublisher, PublicationEntry, publish_receipts
from .store import EffortError

_MAX_FILE = 32 << 20
_ACTIVE_SECONDS = 900


def _events(rows: Iterable[dict]):
    for row in rows:
        if row.get("type") == "event_msg" and isinstance(row.get("payload"), dict):
            yield row["payload"]


def find_composer_start(before: Iterable[dict], after: Iterable[dict]) -> str | None:
    active = set()
    for event in _events(before):
        turn = event.get("turn_id")
        if event.get("type") == "task_started":
            active.add(turn)
        elif event.get("type") in ("task_complete", "turn_aborted"):
            active.discard(turn)
    if active:
        raise EffortError("A Codex turn was in flight before readiness")
    first = next((e for e in _events(after) if e.get("type") == "task_started"), None)
    if first is None:
        return None
    attr = first.get("turn_attribution")
    if not isinstance(attr, dict) or attr.get("turn_trigger") != "composer":
        raise EffortError(
            "A forwarded, queue or other non-composer start crossed readiness"
        )
    turn = str(UUID(first.get("turn_id", "")))
    if (
        first.get("root_turn_id") != turn
        or attr.get("turn_id") != turn
        or attr.get("root_turn_id") != turn
        or attr.get("parent_turn_id") is not None
    ):
        raise EffortError("The ordinary composer start has conflicting lineage")
    return turn


def _thread_path(executable: str, project: Path, root: Path, thread: str) -> Path:
    with subprocess.Popen(
        [executable, "app-server", "--listen", "stdio://"],
        cwd=project,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
    ) as process:
        replies = queue.Queue(maxsize=32)

        def receive():
            for line in iter(lambda: process.stdout.readline(1 << 20), b""):
                if not line.endswith(b"\n"):
                    return
                try:
                    reply = json.loads(line)
                    if isinstance(reply, dict) and "id" in reply:
                        replies.put_nowait(reply)
                except (ValueError, queue.Full):
                    return

        reader = Thread(target=receive, daemon=True)
        reader.start()

        def send(method, params=None, request=None):
            body = {"method": method}
            if params is not None:
                body["params"] = params
            if request is not None:
                body["id"] = request
            process.stdin.write(json.dumps(body).encode() + b"\n")
            process.stdin.flush()
            if request is None:
                return None
            try:
                reply = replies.get(timeout=6)
            except queue.Empty:
                raise EffortError("Codex thread read timed out") from None
            if reply.get("id") != request or not isinstance(reply.get("result"), dict):
                raise EffortError("Codex thread read returned an unexpected response")
            return reply["result"]

        try:
            send(
                "initialize",
                {
                    "clientInfo": {"name": "aitm_effort", "version": "1"},
                    "capabilities": {"experimentalApi": True},
                },
                1,
            )
            send("initialized")
            result = send("thread/read", {"threadId": thread, "includeTurns": False}, 2)
        finally:
            if process.poll() is None:
                process.kill()
            process.wait()
            reader.join(timeout=1)
    target = result.get("thread")
    if not isinstance(target, dict) or target.get("id") != thread:
        raise EffortError("Codex did not resolve the exact authorized thread")
    if (
        not isinstance(target.get("cwd"), str)
        or Path(target["cwd"]).resolve() != project
    ):
        raise EffortError("Codex thread is outside the authorized project")
    if not isinstance(target.get("path"), str):
        raise EffortError("Codex thread has no retained path")
    path = Path(target["path"])
    if (
        not path.is_absolute()
        or path != path.resolve(strict=True)
        or not path.is_relative_to(root)
        or not path.name.endswith(f"-{thread}.jsonl")
    ):
        raise EffortError("Codex thread is outside the authorized rollout root")
    return path


def _read(path: Path, identity=None) -> tuple[tuple[int, int], bytes]:
    with path.open("rb") as stream:
        from os import fstat

        stat = fstat(stream.fileno())
        found = stat.st_dev, stat.st_ino
        if identity is not None and found != identity:
            raise EffortError("Codex rollout file identity changed")
        data = stream.read(_MAX_FILE + 1)
    if not data or len(data) > _MAX_FILE:
        raise EffortError("Codex rollout is empty or exceeds the supported size")
    return found, data


def _rows(data: bytes) -> list[dict]:
    rows = [json.loads(line) for line in data.splitlines()]
    if any(not isinstance(row, dict) for row in rows):
        raise EffortError("Codex rollout contains an invalid record")
    return rows


def _writer(repository: Path, remote: str, actor: str | None) -> GitReceiptPublisher:
    git = GitReceiptPublisher(repository)
    git.require_origin(remote)
    if actor is not None:
        try:
            reply = subprocess.run(
                ["gh", "api", "user", "--jq", ".login"],
                cwd=repository,
                capture_output=True,
                text=True,
                timeout=8,
                check=False,
            )
        except subprocess.TimeoutExpired:
            raise EffortError("Planning writer identity check timed out") from None
        if reply.returncode or reply.stdout.strip() != actor:
            raise EffortError("Planning writer actor did not match authorization")
    elif not Path(remote).is_absolute():
        raise EffortError("Protected publication requires the expected writer actor")
    return git


def _record_intent(store, session, attempt, intent, *, launch=None):
    with store._transaction(write=True) as db:
        db.execute("""CREATE TABLE IF NOT EXISTS session_codex_watch (
            attempt TEXT PRIMARY KEY REFERENCES session_expectations(attempt),
            session TEXT NOT NULL, expires REAL NOT NULL, payload TEXT NOT NULL
        )""")
        if launch is None:
            _update_intent(db, session, attempt, intent)
        else:
            generation = store._selection_generation(db, session)
            for (payload,) in db.execute(
                "SELECT payload FROM session_codex_watch WHERE session=? AND expires>?",
                (str(session), time()),
            ):
                earlier = json.loads(payload)
                if earlier.get("turn") or earlier.get("generation", 0) == generation:
                    raise EffortError(
                        "A Codex observer is already armed for this session"
                    )
            intent["generation"] = generation
            expected = store._expect(db, session, attempt, Role.ORCHESTRATOR, launch)
            intent["story"] = expected.enrollment.story
            db.execute(
                "INSERT INTO session_codex_watch VALUES (?, ?, ?, ?)",
                (str(attempt), str(session), intent["expires"], json.dumps(intent)),
            )
            return expected


def _update_intent(db, session, attempt, intent, *, claim_before: float | None = None):
    changed = db.execute(
        """UPDATE session_codex_watch SET payload=?, expires=?
           WHERE session=? AND attempt=? AND (? IS NULL OR expires>?)""",
        (
            json.dumps(intent),
            intent["expires"],
            str(session),
            str(attempt),
            claim_before,
            claim_before,
        ),
    ).rowcount
    if changed != 1:
        raise EffortError("The authorized Codex observer window is no longer available")


def _bind_intent(store, session, attempt, launch, native, intent):
    with store._transaction(write=True) as db:
        expected = store._expected(db, session, attempt)
        if store._selection_generation(db, session) != intent["generation"]:
            raise EffortError(
                "Codex readiness became ambiguous after story re-selection"
            )
        _update_intent(db, session, attempt, intent, claim_before=time())
        store._bind(db, expected, launch, native)


def retry_composer_publication(
    store: SessionStore, session: UUID, attempt: UUID
) -> str:
    with store._transaction() as db:
        row = db.execute(
            "SELECT payload FROM session_codex_watch WHERE session=? AND attempt=?",
            (str(session), str(attempt)),
        ).fetchone()
    if row is None:
        raise EffortError("No authorized composer publication matches this attempt")
    intent = json.loads(row[0])
    if not intent.get("entry") or intent["remote"] != store.remote():
        raise EffortError("No frozen composer receipt for this planning remote")
    data = intent["entry"].encode()
    receipt = validate_public_receipt(data)
    if (
        receipt["attempt"] != store.public_attempt(attempt)
        or receipt["story"] != intent["story"]
    ):
        raise EffortError(
            "Frozen composer receipt does not match its authorized attempt"
        )
    entry = PublicationEntry(
        receipt["story"], receipt["identity"], receipt["revision"], data
    )
    repository = Path(intent["repository"])
    git = _writer(repository, intent["remote"], intent["actor"])
    tip = publish_receipts(
        repository, intent["remote"], store.project_id, (entry,), git=git
    )
    intent.update(confirmed_tip=tip, expires=0)
    _record_intent(store, session, attempt, intent)
    return tip


def _require_idle_tail(rows, turn: str) -> None:
    finished = False
    for row in rows:
        payload = row.get("payload", {})
        if not isinstance(payload, dict):
            continue
        kind = row.get("type")
        event = payload.get("type") if kind == "event_msg" else None
        if finished and (
            event in ("task_started", "user_message")
            or (kind == "response_item" and payload.get("role") == "user")
        ):
            raise EffortError(
                "The composer chat received input after the bound terminal"
            )
        if (
            event in ("task_complete", "turn_aborted")
            and payload.get("turn_id") == turn
        ):
            finished = True
    if not finished:
        raise EffortError("The bound terminal is missing from the composer tail")


def watch_composer(store: SessionStore, args) -> int:
    thread = str(UUID(args.thread))
    if thread != str(args.session):
        raise EffortError("The Codex thread must match the selected session")
    project = args.working_directory.resolve(strict=True)
    root = args.rollout_root.resolve(strict=True)
    remote = store.remote()
    repository = args.publish_to.resolve(strict=True) if args.publish_to else None
    if repository is not None:
        _writer(repository, remote, args.writer_actor)
    path = _thread_path(args.codex, project, root, thread)
    identity, initial = _read(path)
    if not initial.endswith(b"\n"):
        raise EffortError("The readiness boundary contains a partial retained row")
    header, *before = _rows(initial)
    meta = header.get("payload")
    if not isinstance(meta, dict):
        raise EffortError("The Desktop owner metadata is invalid")
    if (
        header.get("type") != "session_meta"
        or meta.get("id") != thread
        or meta.get("cli_version") != "0.171.0-alpha.13.2"
        or meta.get("originator") != "Codex Desktop"
        or meta.get("source") != "vscode"
        or meta.get("session_id") != thread
    ):
        raise EffortError("The Desktop owner format is outside the observed tuple")
    find_composer_start(before, ())
    if not 1 <= args.admission_seconds <= 3600:
        raise EffortError(
            "Codex observer admission window is outside its allowed range"
        )
    attempt = uuid4()
    launch = store.reference("launch", str(attempt))
    intent = {
        "path": str(path),
        "identity": identity,
        "offset": len(initial),
        "repository": str(repository) if repository else None,
        "actor": args.writer_actor,
        "remote": remote,
        "expires": time() + args.admission_seconds,
    }
    expected = _record_intent(store, args.session, attempt, intent, launch=launch)
    print(f"Codex composer observer ready: {attempt}", flush=True)

    def tail():
        _, current = _read(path, identity)
        if not current.startswith(initial):
            raise EffortError("The retained readiness prefix changed")
        unseen = current[len(initial) :]
        return _rows(unseen[: unseen.rfind(b"\n") + 1])

    deadline = monotonic() + args.admission_seconds
    turn = None
    while monotonic() < deadline:
        turn = find_composer_start((), tail())
        if turn is not None:
            break
        sleep(0.08)
    if turn is None:
        return 3
    native = NativeTurn(
        "codex",
        meta["cli_version"],
        "desktop",
        store.reference("codex-account", args.account),
        store.reference("codex-session", thread),
        store.reference("codex-turn", f"{thread}:{turn}"),
    )
    intent.update(turn=turn, expires=time() + _ACTIVE_SECONDS)
    _bind_intent(store, args.session, attempt, launch, native, intent)

    deadline = monotonic() + _ACTIVE_SECONDS
    while monotonic() < deadline:
        rows = tail()
        events = list(_events(rows))
        if sum(event.get("type") == "task_started" for event in events) != 1:
            raise EffortError("Competing Codex start before publication")
        terminal = next(
            (
                event
                for event in events
                if event.get("type") in ("task_complete", "turn_aborted")
            ),
            None,
        )
        if terminal is not None:
            break
        sleep(0.08)
    else:
        return 3
    if terminal.get("turn_id") != turn or terminal.get("root_turn_id") != turn:
        raise EffortError("Codex terminal does not match the bound composer turn")
    contexts = [
        row["payload"]
        for row in rows
        if row.get("type") == "turn_context"
        and row.get("payload", {}).get("turn_id") == turn
    ]
    directories = [context.get("cwd") for context in contexts]
    if not directories or any(
        not isinstance(directory, str)
        or not Path(directory).is_absolute()
        or Path(directory).resolve() != project
        for directory in directories
    ):
        raise EffortError("Codex turn context does not match the authorized project")
    report = recover_codex_desktop(
        expected.enrollment,
        account=native.account,
        pseudonymize=store.reference,
        path=path,
        session_id=thread,
        turn_id=turn,
        file_identity=identity,
        initial_prefix=initial,
    )
    receipt = report.observation.receipt
    if receipt is None:
        return 3
    models = {item.model for item in report.requests}
    rates = None
    if len(models) == 1 and None not in models:
        rates = RateEvidence(
            models.pop(), tuple(item.tokens for item in report.requests)
        )
    tail()
    store.accept(args.session, receipt, rates)

    if repository is not None:
        _require_idle_tail(tail(), turn)
        public_attempt = store.public_attempt(attempt)
        entries = []
        for data in store.public_receipts(args.session):
            mapping = validate_public_receipt(data)
            if mapping["attempt"] == public_attempt:
                if mapping["story"] != expected.enrollment.story:
                    raise EffortError("Composer receipt changed its authorized story")
                entries.append(
                    PublicationEntry(
                        mapping["story"],
                        mapping["identity"],
                        mapping["revision"],
                        data,
                    )
                )
        if len(entries) != 1:
            raise EffortError(
                "Composer publication requires one exact sanitized receipt"
            )
        intent["entry"] = entries[0].data.decode()
        _record_intent(store, args.session, attempt, intent)
        tip = retry_composer_publication(store, args.session, attempt)
        _require_idle_tail(tail(), turn)
        print(tip, flush=True)
    else:
        intent["expires"] = 0
        _record_intent(store, args.session, attempt, intent)
    return 0

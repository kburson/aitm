"""Optional, bounded observer for one ordinary Codex Desktop turn."""

import json
import os
import queue
import re
import subprocess
import sys
from collections.abc import Iterable
from hashlib import sha256
from pathlib import Path
from threading import Thread
from time import monotonic, sleep, time
from uuid import UUID, uuid4

from ..types import SourceRef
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
    if actor is None:
        if not Path(remote).is_absolute():
            raise EffortError(
                "Protected publication requires the expected writer actor"
            )
        return git
    endpoint = re.fullmatch(
        r"(?:git@github\.com:|ssh://git@github\.com/)([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+)",
        remote,
    )
    if endpoint is None or not re.fullmatch(r"[A-Za-z0-9-]+", actor):
        raise EffortError(
            "This protected writer requires an authorized GitHub SSH endpoint"
        )
    command = git._run("config", "--get-all", "core.sshCommand")
    variant = git._run("config", "--get-all", "ssh.variant")
    if (command.returncode, command.stdout) not in ((1, b""), (0, b"ssh\n")) or (
        variant.returncode,
        variant.stdout,
    ) not in ((1, b""), (0, b"ssh\n")):
        raise EffortError("The Git transport identity could not be verified")
    try:
        ssh = subprocess.run(
            ["ssh", "-o", "BatchMode=yes", "-T", "git@github.com"],
            cwd=repository,
            capture_output=True,
            text=True,
            timeout=8,
            check=False,
        )
        rights = subprocess.run(
            [
                "gh",
                "api",
                "repos/" + endpoint[1].removesuffix(".git"),
                "--jq",
                "[.permissions.push] | .[0]",
            ],
            cwd=repository,
            capture_output=True,
            text=True,
            timeout=8,
            check=False,
        )
        login = subprocess.run(
            ["gh", "api", "user", "--jq", ".login"],
            cwd=repository,
            capture_output=True,
            text=True,
            timeout=8,
            check=False,
        )
    except subprocess.TimeoutExpired:
        raise EffortError("Planning writer identity check timed out") from None
    greetings = (ssh.stdout + "\n" + ssh.stderr).splitlines()
    if (
        ssh.returncode != 1
        or not any(line.startswith(f"Hi {actor}!") for line in greetings)
        or rights.returncode
        or rights.stdout.strip() != "true"
        or login.returncode
        or login.stdout.strip() != actor
    ):
        raise EffortError(
            "Planning Git transport actor or repository authorization did not match"
        )
    return git


def _record_intent(
    store,
    session,
    attempt,
    intent,
    *,
    launch=None,
    selection=None,
):
    with store._transaction(write=True) as db:
        db.execute("""CREATE TABLE IF NOT EXISTS session_codex_watch (
            attempt TEXT PRIMARY KEY REFERENCES session_expectations(attempt),
            session TEXT NOT NULL, expires REAL NOT NULL, payload TEXT NOT NULL
        )""")
        if launch is None:
            _update_intent(db, session, attempt, intent)
        else:
            generation = store._selection_generation(db, session)
            superseded_generation = generation
            if intent.get("generation", generation) != generation:
                raise EffortError("Codex story selection changed before readiness")
            if selection is not None:
                _, live = _read(Path(intent["path"]), tuple(intent["identity"]))
                if (
                    len(live) != intent["offset"]
                    or sha256(live).hexdigest() != intent["prefix_sha256"]
                ):
                    raise EffortError(
                        "The verified selection boundary changed before arming"
                    )
                store._select(
                    db, session, selection[0], intent["remote"], epic=selection[1]
                )
                generation = store._selection_generation(db, session)
            earlier_rows = db.execute(
                "SELECT attempt, payload FROM session_codex_watch WHERE session=? AND expires>?",
                (str(session), time()),
            ).fetchall()
            for earlier_attempt, payload in earlier_rows:
                earlier = json.loads(payload)
                if earlier.get("generation", 0) == generation:
                    raise EffortError(
                        "A Codex observer is already armed for this session"
                    )
                if (
                    selection is not None
                    and earlier.get("generation", 0) == superseded_generation
                    and not earlier.get("turn")
                    and "retired_offset" not in earlier
                ):
                    if (
                        earlier.get("path") == intent["path"]
                        and tuple(earlier.get("identity", ()))
                        == tuple(intent["identity"])
                        and earlier["offset"] <= intent["offset"]
                        and sha256(live[: earlier["offset"]]).hexdigest()
                        == earlier.get("prefix_sha256")
                    ):
                        earlier["retired_offset"] = intent["offset"]
                        _update_intent(db, session, UUID(earlier_attempt), earlier)
            intent["generation"] = generation
            expected = store._expect(db, session, attempt, Role.ORCHESTRATOR, launch)
            store._manage_closeout(db, attempt)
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
        latest = _intent(db, session, attempt)
        if latest.get("ready_verified") is False:
            raise EffortError("Codex readiness was never verified after commit")
        if store._selection_generation(db, session) != latest["generation"]:
            cutoff = latest.get("retired_offset")
            offset = intent.get("start_offset")
            if (
                cutoff is None
                or offset is None
                or not latest["offset"] <= offset < cutoff
            ):
                raise EffortError(
                    "Codex readiness became ambiguous after story re-selection"
                )
        latest.update(
            (key, intent[key])
            for key in ("turn", "expires", "start_offset")
            if key in intent
        )
        _update_intent(db, session, attempt, latest, claim_before=time())
        store._bind(db, expected, launch, native)


def _intent(db, session: UUID, attempt: UUID) -> dict:
    row = db.execute(
        "SELECT payload FROM session_codex_watch WHERE session=? AND attempt=?",
        (str(session), str(attempt)),
    ).fetchone()
    if row is None:
        raise EffortError("No authorized composer watch matches this attempt")
    return json.loads(row[0])


def _bound_evidence(intent: dict) -> tuple[bytes, list[dict]]:
    identity = tuple(intent["identity"])
    _, data = _read(Path(intent["path"]), identity)
    offset = intent["offset"]
    prefix = data[:offset]
    if len(prefix) != offset or sha256(prefix).hexdigest() != intent["prefix_sha256"]:
        raise EffortError("The retained readiness prefix changed")
    unseen = data[offset:]
    return prefix, _rows(unseen[: unseen.rfind(b"\n") + 1])


def authorize_composer_closeout(
    store: SessionStore,
    session: UUID,
    attempt: UUID,
    repository: Path,
    actor: str | None,
    children: Iterable[UUID] = (),
) -> None:
    repository = repository.resolve(strict=True)
    remote = store.remote()
    _writer(repository, remote, actor)
    with store._transaction(write=True) as db:
        intent = _intent(db, session, attempt)
        expected = store._expected(db, session, attempt)
        if not intent.get("turn") or expected.native is None:
            raise EffortError("Pending binding for the exact composer closeout attempt")
        cohort = {attempt, *children}
        for member in cohort - {attempt}:
            child = store._expected(db, session, member)
            if (
                child.enrollment.parent_attempt_id != attempt
                or child.enrollment.story != expected.enrollment.story
                or child.enrollment.role is not Role.WORKER
            ):
                raise EffortError("Closeout cohort includes an unrelated child attempt")
        authorization = {
            "repository": str(repository),
            "actor": actor,
            "cohort": sorted(store.public_attempt(member) for member in cohort),
        }
        if intent.get("repository"):
            if any(intent.get(key) != val for key, val in authorization.items()):
                raise EffortError("Composer closeout already has a different writer")
            return
        if intent["remote"] != remote:
            raise EffortError("Composer closeout remote changed")
        _, rows = _bound_evidence(intent)
        if find_composer_start((), rows) != intent["turn"]:
            raise EffortError("The active bound composer start is no longer retained")
        if composition_terminal(rows, intent["turn"]) is not None:
            raise EffortError("Composer closeout requires an active bound turn")
        intent.update(authorization)
        _update_intent(db, session, attempt, intent)


def _frozen_batches(intent: dict) -> list[list[str]]:
    if "batches" in intent:
        return intent["batches"]
    if intent.get("entries"):
        return [intent["entries"]]
    return [[intent["entry"]]] if intent.get("entry") else []


def retry_composer_publication(
    store: SessionStore, session: UUID, attempt: UUID
) -> str:
    with store._transaction() as db:
        intent = _intent(db, session, attempt)
    batches = _frozen_batches(intent)
    if not batches or intent["remote"] != store.remote():
        raise EffortError("No frozen composer receipt for this planning remote")
    initial = not intent.get("first_confirmed_tip") and not intent.get("confirmed_tip")
    idle_before_write = True
    if initial:
        try:
            _require_idle_tail(_bound_evidence(intent)[1], intent["turn"])
        except (ValueError, OSError):
            idle_before_write = False
    cohort = set(intent.get("cohort", [store.public_attempt(attempt)]))
    repository = Path(intent["repository"])
    git = _writer(repository, intent["remote"], intent["actor"])
    seen = set()
    tip = None
    for index, batch in enumerate(batches):
        entries = []
        for payload in batch:
            data = payload.encode()
            receipt = validate_public_receipt(data)
            member = receipt["attempt"]
            if (
                member not in cohort
                or member in seen
                or receipt["story"] != intent["story"]
            ):
                raise EffortError(
                    "Frozen composer receipt does not match its authorized cohort"
                )
            seen.add(member)
            entries.append(
                PublicationEntry(
                    receipt["story"], receipt["identity"], receipt["revision"], data
                )
            )
        if index == 0 and not idle_before_write:
            tip = publish_receipts(
                repository,
                intent["remote"],
                store.project_id,
                entries,
                git=git,
                allow_write=False,
            )
        else:
            tip = publish_receipts(
                repository, intent["remote"], store.project_id, entries, git=git
            )
    idle_verified = False
    if initial and idle_before_write:
        try:
            _require_idle_tail(_bound_evidence(intent)[1], intent["turn"])
            idle_verified = True
        except (ValueError, OSError):
            pass
    with store._transaction(write=True) as db:
        latest = _intent(db, session, attempt)
        if initial and "first_confirmed_tip" not in latest:
            latest.update(first_confirmed_tip=tip, initial_idle_verified=idle_verified)
        if _frozen_batches(latest) == batches:
            latest.update(confirmed_tip=tip, expires=0)
        _update_intent(db, session, attempt, latest)
    if initial and not idle_verified:
        print(
            "Protected publication verified; idle qualification is unverified",
            file=sys.stderr,
            flush=True,
        )
    return tip


def publish_ready_composer_cohort(
    store: SessionStore, session: UUID, attempt: UUID, *, child: UUID | None = None
) -> str | None:
    available = store.public_receipts(session)
    owner = store.public_attempt(attempt)
    with store._transaction(write=True) as db:
        exists = db.execute(
            "SELECT 1 FROM sqlite_master WHERE type='table' AND name='session_codex_watch'"
        ).fetchone()
        if not exists:
            return None
        try:
            intent = _intent(db, session, attempt)
        except EffortError:
            if child is not None:
                return None
            raise
        if not intent.get("repository"):
            intent["expires"] = 0
            _update_intent(db, session, attempt, intent)
            return None
        cohort = set(intent.get("cohort", [owner]))
        if child is not None and store.public_attempt(child) not in cohort:
            return None
        batches = _frozen_batches(intent)
        frozen = {
            validate_public_receipt(payload.encode())["attempt"]: payload
            for batch in batches
            for payload in batch
        }
        new = {}
        for data in available:
            receipt = validate_public_receipt(data)
            member = receipt["attempt"]
            if member not in cohort or member in frozen:
                continue
            if member in new or receipt["story"] != intent["story"]:
                raise EffortError(
                    "Closeout receipt does not match the authorized cohort"
                )
            new[member] = data.decode()
        if owner not in frozen and owner not in new:
            return None
        if new:
            if not batches:
                _require_idle_tail(_bound_evidence(intent)[1], intent["turn"])
            intent["batches"] = [*batches, [new[member] for member in sorted(new)]]
            intent.pop("confirmed_tip", None)
            _update_intent(db, session, attempt, intent)
    return retry_composer_publication(store, session, attempt)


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


def _verify_committed_readiness(store, session, attempt, path, identity, initial):
    _, current = _read(path, identity)
    with store._transaction(write=True) as db:
        intent = _intent(db, session, attempt)
        if current != initial:
            intent["expires"] = 0
        else:
            intent["ready_verified"] = True
        _update_intent(db, session, attempt, intent)
    if current != initial:
        raise EffortError(
            "Codex input or file content changed before verified readiness"
        )


def watch_composer(store: SessionStore, args) -> int:
    thread = str(UUID(args.thread))
    if thread != str(args.session):
        raise EffortError("The Codex thread must match the selected session")
    project = args.working_directory.resolve(strict=True)
    root = args.rollout_root.resolve(strict=True)
    selection = getattr(args, "selection", None)
    remote = store.remote() if selection is None else args.remote
    with store._transaction() as db:
        generation = store._selection_generation(db, args.session)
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
    if selection is None:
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
        "generation": generation,
        "ready_verified": False,
        "offset": len(initial),
        "prefix_sha256": sha256(initial).hexdigest(),
        "account_ref": store.reference("codex-account", args.account).value,
        "owner_version": meta["cli_version"],
        "project": str(project),
        "root": str(root),
        "remote": remote,
        "expires": time() + args.admission_seconds,
    }
    _record_intent(
        store, args.session, attempt, intent, launch=launch, selection=selection
    )
    _verify_committed_readiness(store, args.session, attempt, path, identity, initial)
    print(f"Codex composer observer ready: {attempt}", flush=True)

    def tail():
        _, current = _read(path, identity)
        if not current.startswith(initial):
            raise EffortError("The retained readiness prefix changed")
        unseen = current[len(initial) :]
        complete = unseen[: unseen.rfind(b"\n") + 1]
        return complete, _rows(complete)

    deadline = monotonic() + args.admission_seconds
    turn = None
    while monotonic() < deadline:
        complete, rows = tail()
        turn = find_composer_start((), rows)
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
    offset = _start_offset(complete, len(initial), turn)
    intent.update(turn=turn, start_offset=offset, expires=time() + _ACTIVE_SECONDS)
    _bind_intent(store, args.session, attempt, launch, native, intent)
    print(f"Codex composer turn bound: {attempt}", flush=True)

    deadline = monotonic() + _ACTIVE_SECONDS
    while monotonic() < deadline:
        if composition_terminal(tail()[1], turn) is not None:
            return recover_composer(store, args.session, attempt, args.codex)
        sleep(0.08)
    return 3


def _start_offset(data: bytes, boundary: int, turn: str) -> int:
    offset = boundary
    for line, row in zip(data.splitlines(keepends=True), _rows(data), strict=True):
        if any(
            event.get("type") == "task_started" and event.get("turn_id") == turn
            for event in _events((row,))
        ):
            return offset
        offset += len(line)
    raise EffortError("The exact composer start is not retained")


def composition_terminal(rows: Iterable[dict], turn: str) -> dict | None:
    active = False
    for event in _events(rows):
        if event.get("type") == "task_started":
            if event.get("turn_id") != turn or active:
                raise EffortError("Competing Codex start before the bound terminal")
            active = True
        if active and event.get("type") in ("task_complete", "turn_aborted"):
            if event.get("turn_id") != turn or event.get("root_turn_id") != turn:
                raise EffortError(
                    "Codex terminal does not match the bound composer turn"
                )
            return event
    return None


def recover_composer(
    store: SessionStore,
    session: UUID,
    attempt: UUID,
    executable: str,
) -> int:
    with store._transaction() as db:
        intent = _intent(db, session, attempt)
        expected = store._expected(db, session, attempt)
    native = expected.native
    turn = intent.get("turn")
    if (not turn or native is None) and (
        intent["expires"] <= time() or intent.get("ready_verified") is False
    ):
        return 3
    thread = str(session)
    project = Path(intent["project"])
    path = _thread_path(executable, project, Path(intent["root"]), thread)
    if path != Path(intent["path"]):
        raise EffortError("Recovered Codex path did not match the authorized file")
    prefix, rows = _bound_evidence(intent)
    if not turn or native is None:
        turn = find_composer_start((), rows)
        if turn is None:
            return 3
        native = NativeTurn(
            "codex",
            intent["owner_version"],
            "desktop",
            SourceRef(intent["account_ref"]),
            store.reference("codex-session", thread),
            store.reference("codex-turn", f"{thread}:{turn}"),
        )
        _, current = _read(path, tuple(intent["identity"]))
        if not current.startswith(prefix):
            raise EffortError("The retained readiness prefix changed")
        unseen = current[len(prefix) :]
        offset = _start_offset(unseen[: unseen.rfind(b"\n") + 1], len(prefix), turn)
        intent.update(turn=turn, start_offset=offset, expires=time() + _ACTIVE_SECONDS)
        _bind_intent(store, session, attempt, expected.launch, native, intent)
    if find_composer_start((), rows) != turn:
        raise EffortError("Recovered Codex start did not match its exact binding")
    if composition_terminal(rows, turn) is None:
        return 3
    directories = [
        payload.get("cwd")
        for row in rows
        if row.get("type") == "turn_context"
        and isinstance(payload := row.get("payload"), dict)
        and payload.get("turn_id") == turn
    ]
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
        file_identity=tuple(intent["identity"]),
        initial_prefix=prefix,
    )
    receipt = report.observation.receipt
    if receipt is None:
        return 3
    _, rows = _bound_evidence(intent)
    models = {item.model for item in report.requests}
    rates = None
    if len(models) == 1 and None not in models:
        rates = RateEvidence(
            models.pop(), tuple(item.tokens for item in report.requests)
        )
    store.accept(session, receipt, rates)
    tip = publish_ready_composer_cohort(store, session, attempt)
    if tip is not None:
        print(tip, flush=True)
    return 0


def composer_publication_status(store: SessionStore, session: UUID) -> dict[UUID, str]:
    with store._transaction() as db:
        if (
            db.execute(
                "SELECT 1 FROM sqlite_master WHERE type='table' AND name='session_codex_watch'"
            ).fetchone()
            is None
        ):
            return {}
        rows = db.execute(
            "SELECT attempt, payload FROM session_codex_watch WHERE session=?",
            (str(session),),
        ).fetchall()
    status = {}
    for attempt, payload in rows:
        intent = json.loads(payload)
        if not intent.get("repository"):
            continue
        cohort = set(intent.get("cohort", [store.public_attempt(UUID(attempt))]))
        included = {
            validate_public_receipt(entry.encode())["attempt"]
            for batch in _frozen_batches(intent)
            for entry in batch
        }
        if not intent.get("confirmed_tip") or included != cohort:
            status[UUID(attempt)] = "pending-publication"
        elif intent.get("initial_idle_verified") is False:
            status[UUID(attempt)] = "published-idle-unverified"
    return status


def launch_detached_codex_worker(args, command: list[str]) -> Path:
    """Start only a configured bounded operator and retain its private readiness output."""
    log_path = (
        args.database.resolve(strict=True).parent / f"codex-worker-{uuid4().hex}.log"
    )
    platform = (
        {
            "creationflags": subprocess.CREATE_NEW_PROCESS_GROUP
            | subprocess.DETACHED_PROCESS
        }
        if os.name == "nt"
        else {"start_new_session": True}
    )
    invocation = [
        sys.executable,
        "-m",
        "aitm_usage.effort.cli",
        "--database",
        str(args.database.resolve(strict=True)),
        "--project",
        str(args.project),
        *command,
    ]
    descriptor = os.open(log_path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    with os.fdopen(descriptor, "wb") as log:
        subprocess.Popen(
            invocation, stdin=subprocess.DEVNULL, stdout=log, stderr=log, **platform
        )
    return log_path


def watcher_arguments(args) -> list[str]:
    return [
        "--account",
        args.account,
        "--rollout-root",
        str(args.rollout_root),
        "--working-directory",
        str(args.working_directory),
        "--codex",
        args.codex,
        "--admission-seconds",
        str(args.admission_seconds),
    ]

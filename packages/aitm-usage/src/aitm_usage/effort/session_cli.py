"""Command callbacks for explicitly enrolled effort sessions."""

import json
import sys
from argparse import Namespace, _SubParsersAction
from pathlib import Path
from uuid import UUID

from ..client_runtime import CALLBACK_INPUT, CallbackTooLarge
from ..types import _decode, _unique_fields
from .receipts import NativeTurn, ReviewBinding, Role, UsageReceipt
from .session import RateEvidence, SessionStore, validate_public_receipt
from .session_codex import (
    CODEX_CALLBACK_FILES,
    codex_child_parent_turn,
    parse_codex_hook,
    recover_codex_desktop,
)
from .store import EffortError


def add_session_commands(commands: _SubParsersAction) -> None:
    select = commands.add_parser(
        "session-select", help="select the story for future turns"
    )
    select.add_argument("session", type=UUID)
    select.add_argument("story", type=int)
    select.add_argument("remote")
    select.add_argument("--epic", type=int)
    select.add_argument("--watch-codex", action="store_true")
    select.add_argument("--detach", action="store_true")
    select.add_argument("--account")
    select.add_argument("--rollout-root", type=Path)
    select.add_argument("--working-directory", type=Path, default=Path.cwd())
    select.add_argument("--codex", default="codex")
    select.add_argument("--admission-seconds", type=int, default=240)
    expect = commands.add_parser(
        "session-expect", help="record a dispatch before launch"
    )
    expect.add_argument("session", type=UUID)
    expect.add_argument("attempt", type=UUID)
    expect.add_argument("role", type=Role, choices=list(Role))
    expect.add_argument("launch")
    expect.add_argument("--parent", type=UUID)
    expect.add_argument("--codex-child", action="store_true")
    expect.add_argument("--review")
    expect.add_argument("--round", type=int)
    bind = commands.add_parser(
        "session-bind", help="attach a verified private native reference"
    )
    bind.add_argument("session", type=UUID)
    bind.add_argument("attempt", type=UUID)
    bind.add_argument("launch")
    bind.add_argument("native", type=Path)
    settle = commands.add_parser(
        "session-settle", help="ingest an exact adapter receipt"
    )
    settle.add_argument("session", type=UUID)
    settle.add_argument("receipt", type=Path)
    status = commands.add_parser("session-status", help="show private capture coverage")
    status.add_argument("session", type=UUID)
    publish = commands.add_parser(
        "session-publish", help="publish sanitized receipts to planning"
    )
    publish.add_argument("session", type=UUID)
    publish.add_argument("repository", type=Path)
    publish.add_argument("--codex-attempt", type=UUID)
    publish.add_argument("--writer-actor")
    publish.add_argument("--include-child", type=UUID, action="append", default=[])
    export = commands.add_parser(
        "session-export-batch", help="freeze one sanitized story batch"
    )
    export.add_argument("session", type=UUID)
    export.add_argument("story", type=int)
    coverage = commands.add_parser(
        "session-export-coverage", help="freeze an explicit story coverage roster"
    )
    coverage.add_argument("story", type=int)
    coverage.add_argument("--session", type=UUID, action="append", required=True)
    coverage.add_argument("--window-start", required=True)
    coverage.add_argument("--window-end", required=True)
    coverage.add_argument("--cutoff", required=True)
    coverage.add_argument("--admission", choices=("open", "closed"), required=True)
    coverage.add_argument("--admission-evidence", type=Path)
    coverage.add_argument("--supersedes")
    import_batch = commands.add_parser(
        "session-publish-batch", help="publish the exact handed-off batch"
    )
    import_batch.add_argument("story", type=int)
    import_batch.add_argument("repository", type=Path)
    import_batch.add_argument("batch", type=Path)
    watch = commands.add_parser(
        "session-watch-codex", help="observe one ordinary Codex Desktop composer turn"
    )
    watch.add_argument("session", type=UUID)
    watch.add_argument("thread")
    watch.add_argument("account")
    watch.add_argument("rollout_root", type=Path)
    watch.add_argument("--working-directory", type=Path, default=Path.cwd())
    watch.add_argument("--codex", default="codex")
    watch.add_argument("--admission-seconds", type=int, default=240)
    recover = commands.add_parser(
        "session-recover-codex", help="recover one already bound composer attempt"
    )
    recover.add_argument("session", type=UUID)
    recover.add_argument("attempt", type=UUID)
    recover.add_argument("--codex", default="codex")
    restart = commands.add_parser(
        "session-recover-codex-on-restart",
        help="recover after the exact chat resumes on the qualified macOS Desktop build",
    )
    restart.add_argument("session", type=UUID)
    restart.add_argument("attempt", type=UUID)
    restart.add_argument("--codex", default="codex")
    restart.add_argument("--detach", action="store_true")
    restart.add_argument("--desktop-executable", type=Path, required=True)
    restart.add_argument("--log-root", type=Path, required=True)
    closeout = commands.add_parser(
        "session-closeout-codex", help="authorize publication of one active bound turn"
    )
    closeout.add_argument("session", type=UUID)
    closeout.add_argument("attempt", type=UUID)
    closeout.add_argument("repository", type=Path)
    closeout.add_argument("--writer-actor")
    closeout.add_argument("--include-child", type=UUID, action="append", default=[])
    child_expect = commands.add_parser(
        "session-expect-codex-child",
        help="reserve a supervised child under a bound owner",
    )
    child_expect.add_argument("session", type=UUID)
    child_expect.add_argument("attempt", type=UUID)
    child_expect.add_argument("parent", type=UUID)
    child_expect.add_argument("launch")
    child_settle = commands.add_parser(
        "session-settle-codex-child",
        help="settle an exact child returned by a supervised launch",
    )
    child_settle.add_argument("session", type=UUID)
    child_settle.add_argument("attempt", type=UUID)
    child_settle.add_argument("launch")
    child_settle.add_argument("owner_turn", type=UUID)
    child_settle.add_argument("child", type=UUID)
    child_settle.add_argument("child_turn", type=UUID)
    child_settle.add_argument("rollout_root", type=Path)
    child_settle.add_argument("--working-directory", type=Path, default=Path.cwd())
    child_settle.add_argument("--codex", default="codex")
    retry_watch = commands.add_parser(
        "session-retry-codex-publication", help="retry an exact frozen composer receipt"
    )
    retry_watch.add_argument("session", type=UUID)
    retry_watch.add_argument("attempt", type=UUID)
    hook = commands.add_parser(
        "session-codex-hook", help="handle one authorized Codex lifecycle event"
    )
    hook.add_argument("session", type=UUID)
    hook.add_argument("thread")
    hook.add_argument("account")
    hook.add_argument("rollout_root", type=Path)
    hook.add_argument("--retry", type=UUID, help="retry one retained terminal callback")


def _read(path: Path, limit: int = 2 << 20) -> bytes:
    with path.open("rb") as stream:
        content = stream.read(limit + 1)
    if len(content) > limit:
        raise EffortError("Private input exceeds its byte limit")
    return content


def _entries(payloads, *, story=None):
    from .session_publication import PublicationEntry

    entries = []
    for payload in payloads:
        row = validate_public_receipt(payload)
        if story is not None and row["story"] != story:
            raise EffortError("Frozen batch includes a different story")
        entries.append(
            PublicationEntry(row["story"], row["identity"], row["revision"], payload)
        )
    return entries


def _canonical(value: object) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":")).encode()


def _batch(store: SessionStore, session: UUID, story: int) -> bytes:
    rows = [
        validate_public_receipt(payload)
        for payload in store.public_receipts(session, include_managed=False)
    ]
    return _canonical(
        {
            "schema": "aitm.session-batch/v1",
            "story": story,
            "project": str(store.project_id),
            "receipts": [row for row in rows if row["story"] == story],
        }
    )


def _read_batch(path: Path, store: SessionStore, story: int):
    data = _read(path, 8 << 20)
    value = json.loads(data, object_pairs_hook=_unique_fields)
    if (
        type(value) is not dict
        or set(value) != {"schema", "story", "project", "receipts"}
        or value["schema"] != "aitm.session-batch/v1"
        or type(value["story"]) is not int
        or value["story"] != story
        or value["project"] != str(store.project_id)
        or type(value["receipts"]) is not list
        or data != _canonical(value)
    ):
        raise EffortError("Invalid frozen session publication batch")
    entries = _entries((_canonical(row) for row in value["receipts"]), story=story)
    managed = store.managed_closeout_references()
    if any(
        validate_public_receipt(entry.data)["attempt"] in managed for entry in entries
    ):
        raise EffortError(
            "Managed Desktop receipts require the exact authorized closeout"
        )
    return entries


def _codex_hook(args: Namespace, store: SessionStore) -> int:
    try:
        raw = (
            CALLBACK_INPUT.read(sys.stdin.buffer, 1 << 20)
            if args.retry is None
            else store.codex_callback(args.session, args.retry)
        )
    except CallbackTooLarge:
        raise ValueError("Invalid Codex lifecycle callback") from None
    event = parse_codex_hook(raw)
    if event.session_id != args.thread:
        return 0
    child = event.agent_id if event.event in {"SubagentStart", "SubagentStop"} else None
    key = f"{event.session_id}:{event.turn_id}"
    owner = UUID(hex=store.reference("codex-owner", key).value[-64:-32])
    attempt = (
        owner
        if child is None
        else UUID(hex=store.reference("codex-child", f"{key}:{child}").value[-64:-32])
    )
    launch = store.reference("launch", f"{key}:{child or ''}")
    if event.event in {"UserPromptSubmit", "SubagentStart"}:
        store.expect(
            args.session,
            attempt,
            Role.ORCHESTRATOR if child is None else Role.WORKER,
            launch,
            defer_story=child is not None,
        )
        return 0
    if event.event not in {"Stop", "Interrupt", "SubagentStop"}:
        return 0
    expected = store.expected(args.session, attempt)
    if not event.transcript_path:
        return 3
    safe = CODEX_CALLBACK_FILES.resolve(args.rollout_root, event.transcript_path)
    retained = {
        "hook_event_name": event.event,
        "session_id": event.session_id,
        "turn_id": event.turn_id,
        "agent_id": event.agent_id,
        "agent_transcript_path" if child else "transcript_path": str(safe),
    }
    store.retain_codex_callback(
        args.session, attempt, json.dumps(retained, sort_keys=True)
    )
    if not CODEX_CALLBACK_FILES.available(safe):
        return 3
    parent_turn = None
    enrollment = expected.enrollment
    if child:
        parent_turn = codex_child_parent_turn(
            path=safe,
            session_id=child,
            turn_id=event.turn_id,
            parent_session_id=event.session_id,
        )
        if parent_turn is None:
            return 3
        parent_attempt = UUID(
            hex=store.reference(
                "codex-owner", f"{event.session_id}:{parent_turn}"
            ).value[-64:-32]
        )
        store.attach_parent(args.session, attempt, parent_attempt)
        enrollment = store.expected(args.session, attempt).enrollment
    result = recover_codex_desktop(
        enrollment,
        account=store.reference("codex-account", args.account),
        pseudonymize=store.reference,
        path=safe,
        session_id=child or event.session_id,
        turn_id=event.turn_id,
        parent_session_id=event.session_id if child else None,
        parent_turn_id=parent_turn,
    )
    receipt = result.observation.receipt
    if receipt is None:
        return 3
    models = {request.model for request in result.requests}
    rates = None
    if len(models) == 1 and None not in models:
        rates = RateEvidence(
            models.pop(), tuple(request.tokens for request in result.requests)
        )
    store.bind(args.session, attempt, launch, receipt.turn)
    store.accept(args.session, receipt, rates)
    return 0


def run_session_command(args: Namespace) -> int:
    store = SessionStore(args.database, args.project)
    match args.command:
        case "session-select":
            if args.detach and not args.watch_codex:
                raise EffortError("Detached selection requires --watch-codex")
            if args.watch_codex:
                from .session_watch import (
                    launch_detached_codex_worker,
                    watch_composer,
                    watcher_arguments,
                )

                if not args.account or args.rollout_root is None:
                    raise EffortError(
                        "Codex selection requires --account and --rollout-root"
                    )
                if args.detach:
                    command = [
                        "session-select",
                        str(args.session),
                        str(args.story),
                        args.remote,
                        "--watch-codex",
                        *watcher_arguments(args),
                    ]
                    if args.epic is not None:
                        command.extend(["--epic", str(args.epic)])
                    print(launch_detached_codex_worker(args, command))
                    return 0
                args.thread = str(args.session)
                args.selection = (args.story, args.epic)
                return watch_composer(store, args)
            store.select(args.session, args.story, args.remote, epic=args.epic)
        case "session-expect":
            if args.codex_child:
                from .session_codex_child import expect_supervised_child

                if (
                    args.role is not Role.WORKER
                    or args.parent is None
                    or args.review
                    or args.round
                ):
                    raise EffortError(
                        "Codex child expectation requires its bound parent and worker role"
                    )
                expect_supervised_child(
                    store, args.session, args.attempt, args.parent, args.launch
                )
                return 0
            if (args.review is None) != (args.round is None):
                raise EffortError("Supply both review identity and round")
            review = (
                None
                if args.review is None
                else ReviewBinding(store.reference("review", args.review), args.round)
            )
            store.expect(
                args.session,
                args.attempt,
                args.role,
                store.reference("launch", args.launch),
                parent=args.parent,
                review=review,
            )
        case "session-bind":
            store.bind(
                args.session,
                args.attempt,
                store.reference("launch", args.launch),
                _decode(_read(args.native), NativeTurn),
            )
        case "session-settle":
            print(
                store.accept(args.session, UsageReceipt.from_json(_read(args.receipt)))
            )
        case "session-status":
            from .session_watch import composer_publication_status

            status = store.status(args.session)
            publication = (
                composer_publication_status(store, args.session)
                if set(status.values()) & {"observed", "unavailable"}
                else {}
            )
            states = {
                str(attempt): (
                    publication.get(attempt, state)
                    if state in ("observed", "unavailable")
                    else state
                )
                for attempt, state in status.items()
            }
            print(json.dumps(states, sort_keys=True))
        case "session-export-batch":
            sys.stdout.write(_batch(store, args.session, args.story).decode())
        case "session-export-coverage":
            from .pinned_coverage import export_coverage

            evidence = (
                None
                if args.admission_evidence is None
                else json.loads(
                    _read(args.admission_evidence), object_pairs_hook=_unique_fields
                )
            )
            window = {
                "window_start_utc": args.window_start,
                "window_end_utc": args.window_end,
                "cutoff_utc": args.cutoff,
            }
            raw = export_coverage(
                store,
                args.session,
                args.story,
                window,
                args.admission,
                evidence,
                args.supersedes,
            )
            sys.stdout.write(raw.decode())
        case "session-publish" | "session-publish-batch":
            if args.command == "session-publish" and args.codex_attempt is not None:
                from .session_watch import authorize_composer_closeout

                authorize_composer_closeout(
                    store,
                    args.session,
                    args.codex_attempt,
                    args.repository,
                    args.writer_actor,
                    args.include_child,
                )
                return 0
            if args.command == "session-publish" and (
                args.writer_actor or args.include_child
            ):
                raise EffortError("A Codex closeout must name its exact attempt")
            from .session_publication import publish_receipts

            entries = (
                _read_batch(args.batch, store, args.story)
                if args.command == "session-publish-batch"
                else _entries(
                    store.public_receipts(args.session, include_managed=False)
                )
            )
            print(
                publish_receipts(
                    args.repository, store.remote(), store.project_id, entries
                )
            )
        case "session-watch-codex":
            from .session_watch import watch_composer

            return watch_composer(store, args)
        case "session-recover-codex":
            from .session_watch import recover_composer

            return recover_composer(store, args.session, args.attempt, args.codex)
        case "session-recover-codex-on-restart":
            from .session_codex_restart import recover_after_desktop_restart
            from .session_watch import launch_detached_codex_worker

            if args.detach:
                command = [
                    args.command,
                    str(args.session),
                    str(args.attempt),
                    "--codex",
                    args.codex,
                    "--desktop-executable",
                    str(args.desktop_executable),
                    "--log-root",
                    str(args.log_root),
                ]
                print(launch_detached_codex_worker(args, command))
                return 0
            return recover_after_desktop_restart(store, args)
        case "session-closeout-codex":
            from .session_watch import authorize_composer_closeout

            authorize_composer_closeout(
                store,
                args.session,
                args.attempt,
                args.repository,
                args.writer_actor,
                args.include_child,
            )
        case "session-expect-codex-child":
            from .session_codex_child import expect_supervised_child

            expect_supervised_child(
                store, args.session, args.attempt, args.parent, args.launch
            )
        case "session-settle-codex-child":
            from .session_codex_child import settle_supervised_child

            return settle_supervised_child(store, args)
        case "session-retry-codex-publication":
            from .session_watch import retry_composer_publication

            print(retry_composer_publication(store, args.session, args.attempt))
        case "session-codex-hook":
            return _codex_hook(args, store)
    return 0

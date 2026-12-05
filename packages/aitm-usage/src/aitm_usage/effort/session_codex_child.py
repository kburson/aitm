"""Exact settlement for explicitly supervised Codex Desktop children."""

from uuid import UUID

from .receipts import NativeTurn, Role
from .session import RateEvidence, SessionStore
from .session_codex import codex_child_parent_turn, recover_codex_desktop
from .session_watch import _events, _read, _rows, _thread_path, find_composer_start
from .store import EffortError


def expect_supervised_child(
    store: SessionStore, session: UUID, attempt: UUID, parent: UUID, launch: str
) -> None:
    owner = store.expected(session, parent)
    if owner.enrollment.role is not Role.ORCHESTRATOR or owner.native is None:
        raise EffortError("Codex child dispatch requires an independently bound owner")
    reference = store.reference("launch", launch)
    store.expect(session, attempt, Role.WORKER, reference, defer_story=True)
    store.attach_parent(session, attempt, parent)


def settle_supervised_child(store: SessionStore, args) -> int:
    child = str(args.child)
    child_turn = str(args.child_turn)
    owner_turn = str(args.owner_turn)
    owner = str(args.session)
    project = args.working_directory.resolve(strict=True)
    root = args.rollout_root.resolve(strict=True)
    expected = store.expected(args.session, args.attempt)
    parent_attempt = expected.enrollment.parent_attempt_id
    launch = store.reference("launch", args.launch)
    if (
        expected.enrollment.role is not Role.WORKER
        or parent_attempt is None
        or launch != expected.launch
        or child == owner
    ):
        raise EffortError(
            "Codex child does not match the authorized dispatch enrollment"
        )
    parent = store.expected(args.session, parent_attempt)
    native_parent = parent.native
    if (
        native_parent is None
        or native_parent.provider != "codex"
        or native_parent.surface != "desktop"
        or native_parent.session != store.reference("codex-session", owner)
        or native_parent.turn != store.reference("codex-turn", f"{owner}:{owner_turn}")
        or parent.enrollment.story != expected.enrollment.story
    ):
        raise EffortError(
            "Codex child owner does not match independent dispatch evidence"
        )

    owner_path = _thread_path(args.codex, project, root, owner)
    _, owner_data = _read(owner_path)
    owner_rows = _rows(owner_data[: owner_data.rfind(b"\n") + 1])
    owns_dispatch = [
        {"type": "event_msg", "payload": event}
        for event in _events(owner_rows)
        if event.get("type") == "task_started" and event.get("turn_id") == owner_turn
    ]
    if len(owns_dispatch) != 1 or find_composer_start((), owns_dispatch) != owner_turn:
        raise EffortError(
            "Codex child has no independently verified owner dispatch root"
        )

    child_path = _thread_path(args.codex, project, root, child)
    identity, child_data = _read(child_path)
    prefix = child_data[: child_data.rfind(b"\n") + 1]
    if not prefix:
        return 3
    header = _rows(prefix.splitlines(keepends=True)[0])
    version = header[0].get("payload", {}).get("cli_version")
    reported_parent = codex_child_parent_turn(
        path=child_path,
        session_id=child,
        turn_id=child_turn,
        parent_session_id=owner,
        expected_root_turn_id=owner_turn,
        file_identity=identity,
        initial_prefix=prefix,
    )
    if reported_parent is None:
        return 3
    if reported_parent != owner_turn:
        raise EffortError("Codex child named a different direct parent turn")
    native = NativeTurn(
        "codex",
        version,
        "desktop-subagent",
        native_parent.account,
        store.reference("codex-session", child),
        store.reference("codex-turn", f"{child}:{child_turn}"),
    )
    store.bind(args.session, args.attempt, launch, native)
    capture = recover_codex_desktop(
        expected.enrollment,
        account=native.account,
        pseudonymize=store.reference,
        path=child_path,
        session_id=child,
        turn_id=child_turn,
        parent_session_id=owner,
        parent_turn_id=owner_turn,
        expected_root_turn_id=owner_turn,
        file_identity=identity,
        initial_prefix=prefix,
    )
    receipt = capture.observation.receipt
    if receipt is None:
        return 3
    models = {item.model for item in capture.requests}
    rates = None
    if len(models) == 1 and None not in models:
        rates = RateEvidence(
            models.pop(), tuple(item.tokens for item in capture.requests)
        )
    store.accept(args.session, receipt, rates)
    return 0

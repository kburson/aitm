"""Exact settlement for explicitly supervised Claude Code foreground Agent children."""

from uuid import UUID

from .adapters.claude import ClaudeAdapter
from .receipts import Role
from .session import SessionStore
from .store import EffortError

_PARENT_SURFACES = ("print", "cli")


def expect_claude_child(
    store: SessionStore, session: UUID, attempt: UUID, parent: UUID, launch: str
) -> None:
    """Enroll one foreground child at dispatch under its parent's original story."""
    owner = store.expected(session, parent).enrollment
    if owner.role is not Role.ORCHESTRATOR or owner.story is None:
        raise EffortError("Claude child dispatch requires an enrolled owner")
    child = store.expect(
        session, attempt, Role.WORKER, store.reference("launch", launch), parent=parent
    ).enrollment
    if child.story != owner.story or child.epic != owner.epic:
        raise EffortError("Claude child dispatch must share its owner's story")
    store.attach_parent(session, attempt, parent)


def settle_claude_child(
    store: SessionStore,
    session: UUID,
    attempt: UUID,
    launch: str,
    adapter: ClaudeAdapter,
    parent_evidence: bytes,
) -> int:
    """Bind and settle a child only from its exact parent turn's native lineage.

    Returns 3 and leaves the child pending when the parent turn has no single
    completed foreground child to bind, so missing or ambiguous lineage stays an
    explicit coverage gap rather than a guess.
    """
    expected = store.expected(session, attempt)
    enrollment = expected.enrollment
    reference = store.reference("launch", launch)
    if (
        enrollment.role is not Role.WORKER
        or enrollment.parent_attempt_id is None
        or reference != expected.launch
    ):
        raise EffortError("Claude child does not match its authorized dispatch")
    parent = store.expected(session, enrollment.parent_attempt_id)
    native = parent.native
    if (
        native is None
        or native.provider != "claude"
        or native.surface not in _PARENT_SURFACES
        or parent.enrollment.role is not Role.ORCHESTRATOR
        or parent.enrollment.story != enrollment.story
    ):
        raise EffortError("Claude child owner has no exact parent binding")
    if adapter.enrollment != enrollment:
        raise EffortError("Claude child adapter does not match its enrollment")
    if expected.native is None:
        bound = set()
        for other in store.status(session):
            if other != attempt:
                turn = store.expected(session, other).native
                if turn is not None:
                    bound.add(turn)
        candidates = [
            turn
            for turn in adapter.child_turns(native, parent_evidence)
            if turn not in bound
        ]
        if len(candidates) != 1:
            return 3
        store.bind(session, attempt, reference, candidates[0])
    observation = store.recover(session, attempt, adapter, parent_evidence)
    return 0 if observation.receipt is not None else 3

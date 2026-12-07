"""Exact settlement for explicitly supervised Claude Code foreground Agent children."""

import io
from uuid import UUID

from ..types import Availability
from .adapters.claude import ClaudeAdapter
from .capture import Observation, recover
from .receipts import Enrollment, Role
from .session import _MODELS, RateEvidence, SessionStore
from .store import Disposition, EffortError

_PARENT_SURFACES = ("print", "cli")


def expect_claude_child(
    store: SessionStore, session: UUID, attempt: UUID, parent: UUID, launch: str
) -> None:
    """Enroll one foreground child at dispatch under its parent's original story.

    The owner check, the enrollment and the parent link commit together, so a
    refused dispatch leaves no enrollment behind.
    """
    reference = store.reference("launch", launch)
    with store._transaction(write=True) as db:
        owner = store._expected(db, session, parent).enrollment
        if owner.role is not Role.ORCHESTRATOR or owner.story is None:
            raise EffortError("Claude child dispatch requires an enrolled owner")
        selection = db.execute(
            "SELECT story, epic FROM session_selections WHERE session=?",
            (str(session),),
        ).fetchone()
        if selection is None or tuple(selection) != (owner.story, owner.epic):
            raise EffortError("Claude child dispatch must share its owner's story")
        child = store._expect(
            db, session, attempt, Role.WORKER, reference, parent=parent
        ).enrollment
        if child.parent_attempt_id != parent:
            raise EffortError("Claude child dispatch must share its owner's story")
        old = db.execute(
            "SELECT parent FROM session_parent_links WHERE child=?", (str(attempt),)
        ).fetchone()
        if old is not None and old[0] != str(parent):
            raise EffortError("Conflicting native parent")
        db.execute(
            "INSERT OR IGNORE INTO session_parent_links VALUES (?, ?)",
            (str(attempt), str(parent)),
        )


def recover_claude_parent(
    store: SessionStore,
    session: UUID,
    attempt: UUID,
    adapter: ClaudeAdapter,
    evidence: bytes,
) -> Disposition | None:
    """Replay a bound parent from its transcript without weakening live proof.

    Only the live result proves the parent-plus-child aggregate, so a
    transcript-only replay of such a parent is partial. When the store already
    holds the complete live revision with the same counts, that replay is the
    same observation and is not offered as a competing revision.
    """
    expected = store.expected(session, attempt)
    if expected.native is None or expected.native.surface not in _PARENT_SURFACES:
        raise EffortError("Claude parent has no exact native binding")
    _require(adapter, expected.enrollment)
    observation = recover(
        adapter,
        enrollment=expected.enrollment,
        expected_turn=expected.native,
        evidence=io.BytesIO(evidence),
        max_bytes=max(len(evidence), 1),
    )
    candidate = observation.receipt
    if candidate is None:
        return None
    with store._transaction() as db:
        effective = store._effective(db, candidate.observation_id)
    if (
        effective is not None
        and effective.digest != candidate.digest
        and effective.attempt_id == candidate.attempt_id
        and effective.tokens == candidate.tokens
        and effective.coverage is Availability.COMPLETE
        and candidate.coverage is Availability.PARTIAL
    ):
        return Disposition.REPLAYED
    return _settle(store, session, observation)


def _settle(
    store: SessionStore, session: UUID, observation: Observation
) -> Disposition:
    receipt = observation.receipt
    rates = None
    if observation.model in _MODELS[receipt.turn.provider]:
        rates = RateEvidence(observation.model, observation.request_usage)
    return store.accept(session, receipt, rates)


def _require(adapter: ClaudeAdapter, enrollment: Enrollment) -> None:
    if adapter.enrollment != enrollment:
        raise EffortError("Claude adapter does not match its enrollment")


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
    completed foreground child, so missing or ambiguous lineage stays an
    explicit coverage gap rather than a guess. A bound child is revalidated
    against the same lineage on every replay.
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
    _require(adapter, enrollment)
    turns = adapter.child_turns(native, parent_evidence)
    if len(turns) != 1:
        return 3
    (turn,) = turns
    if expected.native is None:
        for other in store.status(session):
            if other != attempt and store.expected(session, other).native == turn:
                return 3
        store.bind(session, attempt, reference, turn)
    elif expected.native != turn:
        raise EffortError("Claude child binding no longer matches its parent lineage")
    observation = store.recover(session, attempt, adapter, parent_evidence)
    return 0 if observation.receipt is not None else 3

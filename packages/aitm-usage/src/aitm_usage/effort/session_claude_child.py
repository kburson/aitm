"""Exact settlement for explicitly supervised Claude Code foreground Agent children."""

from uuid import UUID

from ..types import Availability
from .adapters.claude import ClaudeAdapter
from .capture import ExactReference, Observation, _checked_observation
from .receipts import Enrollment, Role, UsageReceipt
from .session import _MODELS, RateEvidence, SessionStore, _coverage_state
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
        if (
            child.role is not Role.WORKER
            or child.parent_attempt_id != parent
            or (child.story, child.epic) != (owner.story, owner.epic)
            or child.project_id != owner.project_id
        ):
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
    holds the complete live revision, the replay is the same observation only
    if the current child evidence proves exactly that revision's digest; any
    other replay returns None and is not offered as a competing revision.
    """
    expected = store.expected(session, attempt)
    if expected.native is None or expected.native.surface not in _PARENT_SURFACES:
        raise EffortError("Claude parent has no exact native binding")
    _require(adapter, expected.enrollment)
    observation = _checked_observation(
        adapter.recover_parent(
            ExactReference(expected.enrollment, expected.native, evidence)
        ),
        expected.enrollment,
        expected.native,
    )
    candidate = observation.receipt
    if candidate is None:
        return None
    with store._transaction() as db:
        effective = store._effective(db, candidate.observation_id)
    _same_scope(effective, adapter)
    if effective is None and candidate.coverage is Availability.PARTIAL:
        # Only the live result may settle the first revision of a parent with
        # Agent calls, so a replay never races ahead of live settlement.
        return None
    if effective is not None and effective.coverage is Availability.COMPLETE:
        if (
            effective.digest != candidate.digest
            and effective.attempt_id == candidate.attempt_id
            and effective.tokens == candidate.tokens
            and candidate.coverage is Availability.PARTIAL
            and adapter.parent_proof(expected.native, evidence)
            == effective.source_sha256
        ):
            return Disposition.REPLAYED
        if effective.digest != candidate.digest:
            return None
    return _settle(store, session, observation)


def _settle(
    store: SessionStore, session: UUID, observation: Observation
) -> Disposition:
    receipt = observation.receipt
    rates = None
    if observation.model in _MODELS[receipt.turn.provider]:
        rates = RateEvidence(observation.model, observation.request_usage)
    return store.accept(session, receipt, rates)


def _same_scope(settled: UsageReceipt | None, adapter: ClaudeAdapter) -> None:
    """A replay keeps the usage scope its pair was first settled under.

    The scope is part of each receipt's digest, so the same evidence replayed
    under another scope would otherwise dispute a settled receipt.
    """
    if settled is not None and settled.scope is not adapter.scope:
        raise EffortError("Claude replay scope does not match the settled receipt")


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
) -> Disposition | None:
    """Bind and settle a child only from its exact parent turn's native lineage.

    Returns None and leaves the child pending when the parent turn has no
    single completed foreground child, or when the parent's settled complete
    revision is not the one this child's evidence proves, so missing or
    ambiguous lineage stays an explicit coverage gap rather than a guess. A
    bound child is revalidated against the same lineage on every replay, and
    the store's disposition is returned unchanged.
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
        return None
    (turn,) = turns
    if expected.native is not None and expected.native != turn:
        raise EffortError("Claude child binding no longer matches its parent lineage")
    found, proof = adapter.recover_child(
        ExactReference(enrollment, turn, parent_evidence)
    )
    observation = _checked_observation(found, enrollment, turn)
    receipt = observation.receipt
    if receipt is None or proof is None:
        return None
    rates = None
    if observation.model in _MODELS[receipt.turn.provider]:
        rates = RateEvidence(observation.model, observation.request_usage)
    # Check the proof, bind and settle in one transaction: evidence that does
    # not prove the parent's settled complete revision binds nothing.
    with store._transaction(write=True) as db:
        current = store._expected(db, session, attempt)
        settled = store._effective(db, native.identity)
        if (
            settled is None
            or settled.coverage is not Availability.COMPLETE
            or settled.source_sha256 != proof
            or _coverage_state(
                db, str(enrollment.parent_attempt_id), native, settled, None
            )
            != "observed"
        ):
            # A disputed or otherwise unsettled parent proves nothing.
            return None
        # A settled child replays under its own stored scope, which a child
        # settled before #1055 may not share with its parent; a first
        # settlement takes the parent's scope, before anything is bound.
        own = store._effective(db, receipt.observation_id)
        _same_scope(own or settled, adapter)
        if current.native is None:
            if db.execute(
                "SELECT 1 FROM session_expectations WHERE observation=?",
                (turn.identity,),
            ).fetchone():
                return None
            store._bind(db, current, reference, turn)
        elif current.native != turn:
            raise EffortError(
                "Claude child binding no longer matches its parent lineage"
            )
        return store._accept(db, session, receipt, rates)

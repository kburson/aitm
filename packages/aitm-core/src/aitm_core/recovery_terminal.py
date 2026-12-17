"""Provenance for a plain ordinary unverified terminal close."""

from dataclasses import dataclass
from hashlib import sha256
from json import dumps
from typing import TYPE_CHECKING, Annotated, Literal

from pydantic import AfterValidator, Field

from aitm_core.documents import canonicalize
from aitm_core.events import StoryState, core_reducers, fold
from aitm_core.machine.delivery_fence import implementation_binding_hold
from aitm_core.machine.obligations import HOSTED_DELIVERY
from aitm_core.machine.profile import WorkflowEdge, load_profile
from aitm_core.machine.rework import unresolved_rework_custody
from aitm_core.models.attempts import (
    AttemptClosed,
    AttemptFact,
    BindingPurpose,
    ClockChanged,
    Positive,
    SourceSnapshot,
    Text,
)
from aitm_core.models.common import LocalOutcome
from aitm_core.models.config import DeliveryTarget
from aitm_core.models.documents import DocumentSchema
from aitm_core.models.events import DIGEST, EventEnvelope, validate_envelope
from aitm_core.models.evidence import OutcomeRecorded, SessionEnded
from aitm_core.models.lifecycle import (
    DocumentAcceptance,
    LifecycleState,
    Signoff,
    StateChange,
)
from aitm_core.models.operations import (
    AuthorityOrigin,
    BlobWrite,
    EventAppend,
    FinalizationIntent,
    Operation,
    OperationCategory,
    OperationOwner,
    ReadExpectation,
    RelatedWriteSet,
    repository_path,
    story_event_path,
)
from aitm_core.reducers.evidence import _holders
from aitm_core.rules.trips import current_attempt, expansion_child
from aitm_core.splitting import _pending_authority
from aitm_core.store.git_backend import _Record, _record_path
from aitm_core.store.objects import GitCommandError
from aitm_core.verification.capture import _source, _tracked
from aitm_core.verification.local_candidate import _planning_current, local_code

if TYPE_CHECKING:
    from aitm_core.machine.profile import WorkflowProfile
    from aitm_core.reviews.activation import _View
    from aitm_core.services import PolicyPreflight
    from aitm_core.signoff import CloseReceipt
    from aitm_core.store.backend import Snapshot
    from aitm_core.store.installation import Installation


SOURCE_CHANGED = "recovery-terminal-source-changed"
SOURCE_UNAVAILABLE = "recovery-original-source-unavailable"
LiteralRef = Annotated[str, Field(pattern=r"^refs/heads/[^\s]+$")]


class RecoveryPlanPin(AttemptFact):
    event: Text
    path: Annotated[str, AfterValidator(repository_path)]
    raw_digest: DIGEST
    canonical_digest: DIGEST
    generation: Positive

    @property
    def read(self) -> ReadExpectation:
        return ReadExpectation(path=self.path, digest=self.raw_digest)


class RecoveryWorkPin(AttemptFact):
    material: Literal["tracked-git/v1"] = "tracked-git/v1"
    repository: Text
    authority_store: Text
    authority_ref: LiteralRef
    policy_ref: LiteralRef
    policy_snapshot: SourceSnapshot
    binding: Text
    holder_event: Text
    implementation_ref: LiteralRef
    work: SourceSnapshot
    baseline: SourceSnapshot
    target: DeliveryTarget
    plan: RecoveryPlanPin


@dataclass(frozen=True, slots=True)
class TerminalRecoveryHold:
    outcome: LocalOutcome
    code: str


@dataclass(frozen=True, slots=True)
class TerminalCheckpoint:
    pin: RecoveryWorkPin
    receipt: "CloseReceipt"
    receipt_digest: str
    receipt_path: str
    origin: "Snapshot"
    holder: EventEnvelope
    signoff: EventEnvelope
    outcome: EventEnvelope
    terminal: EventEnvelope
    closure: EventEnvelope
    clock: EventEnvelope
    session_end: EventEnvelope
    allowance_millis: int
    used_millis: int
    reads: tuple[ReadExpectation, ...]


@dataclass(frozen=True, slots=True)
class TerminalRecoveryBasis:
    checkpoint: TerminalCheckpoint
    edge: WorkflowEdge


type TerminalCheckpointResult = TerminalCheckpoint | TerminalRecoveryHold


def _events(raw: bytes) -> tuple[EventEnvelope, ...]:
    return tuple(validate_envelope(line) for line in raw.splitlines(keepends=True))


def _implementation_holder(state, attempt, store, ref, session):
    if attempt.initial_implementation_event is None:
        return None
    expected = (
        (attempt.started.generation, attempt.started.binding),
        *((row.generation, row.binding) for row in attempt.implementation_rebounds),
    )
    rows = _holders(state, attempt.started.attempt, BindingPurpose.IMPLEMENTATION)
    if (
        not rows
        or rows[0].envelope.id != attempt.initial_implementation_event
        or tuple((row.payload.generation, row.payload.binding) for row in rows)
        != expected
        or expected[-1] != (attempt.generation, attempt.binding)
        or any(
            row.payload.implementation is None
            or row.payload.implementation.authority_store != store
            or row.payload.implementation.source != attempt.source
            for row in rows
        )
        or (rows[-1].payload.branch, rows[-1].payload.session) != (ref, session)
    ):
        return None
    return rows[-1].envelope


def _plan_pin(repo, tree, life, attempt, raw) -> RecoveryPlanPin | None:
    plan = life.accepted_documents.get("plan")
    if (
        plan is None
        or plan.plan_generation != attempt.plan_generation
        or not repo.has_regular_blob(tree, plan.path)
    ):
        return None
    body = repo.read_blobs(tree, (plan.path,))[plan.path]
    if (
        body is None
        or sha256(body).hexdigest() != plan.raw_digest
        or canonicalize(body, DocumentSchema()).canonical_sha256
        != plan.canonical_digest
    ):
        return None
    for row in reversed(_events(raw)):
        if row.type == "core.doc.accepted" and row.data.get("role") == "plan":
            if DocumentAcceptance.model_validate_json(dumps(row.data)) != plan:
                return None
            if row.policy_digest != plan.policy_digest:
                return None
            return RecoveryPlanPin(
                event=row.id,
                path=plan.path,
                raw_digest=plan.raw_digest,
                canonical_digest=plan.canonical_digest,
                generation=plan.plan_generation,
            )
    return None


def _clear_origin(state: StoryState, attempt) -> bool:
    return (
        attempt is not None
        and not attempt.closed
        and (not attempt.started.provisional or attempt.reconciliation is not None)
        and attempt.clock_mode in {"active", "review-stopped"}
        and attempt.recovery is None
        and all(
            history[-1].phase == "finished" for history in attempt.executions.values()
        )
        and expansion_child(state, attempt.started.attempt) is None
        and unresolved_rework_custody(state, attempt) is None
        and implementation_binding_hold(state) is None
        and not _pending_authority(state)
    )


def observe_terminal_work(
    view: "_View", profile: "WorkflowProfile"
) -> RecoveryWorkPin | None:
    """Observe source under the caller's existing sign-off workspace lock."""
    installation = view.authority.workspace.installation
    policy, attempt, binding = view.policy, view.attempt, view.binding
    life, store = view.life, installation.store
    if (
        not local_code(installation, policy, life.kind)
        or policy.config.enforcement.mode != "advisory"
        or policy.config.test.inputs
        or profile.evidence_reopen_edge(HOSTED_DELIVERY) is None
        or (
            life.workflow_state.state_id,
            life.workflow_state.workflow_id,
            life.workflow_state.revision,
        )
        != (HOSTED_DELIVERY.review, profile.id, profile.source.digest)
        or not _clear_origin(view.state, attempt)
        or binding.purpose != BindingPurpose.IMPLEMENTATION
        or binding.branch is None
        or attempt.source is None
        or binding.branch in (store.planning_ref, store.code_default_ref)
        or life.delivery_target is None
        or life.delivery_target.repository != installation.code_repository
        or binding.branch == life.delivery_target.ref
    ):
        return None
    try:
        if not _planning_current(installation, view.checked, view.snapshot):
            return None
        holder = _implementation_holder(
            view.state, attempt, store.store_uuid, binding.branch, binding.session
        )
        plan = _plan_pin(view.repo, view.snapshot.tree, life, attempt, view.raw)
        accepted = life.accepted_documents.get("plan")
        if (
            holder is None
            or plan is None
            or accepted.policy_digest != policy.source.digest
        ):
            return None
        work = _source(installation, binding, policy)
        _tracked(installation, work)
    except (OSError, ValueError, GitCommandError):
        return None
    return RecoveryWorkPin(
        repository=installation.code_repository,
        authority_store=store.store_uuid,
        authority_ref=store.planning_ref,
        policy_ref=store.code_default_ref,
        policy_snapshot=SourceSnapshot(commit=policy.revision, tree=policy.tree),
        binding=binding.identity,
        holder_event=holder.id,
        implementation_ref=binding.branch,
        work=work,
        baseline=attempt.source,
        target=life.delivery_target,
        plan=plan,
    )


class _CheckpointUnavailable(ValueError):
    """A needed retained object is absent."""


def _regular(repo, tree, path):
    blob = repo.read_blobs(tree, (path,))[path]
    if blob is None:
        raise _CheckpointUnavailable(path)
    if not repo.has_regular_blob(tree, path):
        raise ValueError("Checkpoint path is not a regular blob.")
    return blob


def _read(repo, tree, path):
    return ReadExpectation(
        path=path, digest=sha256(_regular(repo, tree, path)).hexdigest()
    )


def _prefix(raw: bytes, suffix: bytes) -> bytes:
    before = raw if raw.endswith(b"\n") else raw + b"\n"
    if not suffix.startswith(before):
        raise ValueError(
            "The original terminal append does not preserve its parent journal."
        )
    return suffix[len(before) :]


def _verify_code_pin(installation, pin, receipt, checked):
    from dataclasses import replace
    from tomllib import loads

    from aitm_core.config import CONFIG_PATH, CommittedFile
    from aitm_core.models.config import CommittedConfig

    store, repo = installation.store, installation.repository
    if (
        (pin.repository, pin.authority_store, pin.authority_ref, pin.policy_ref)
        != (
            installation.code_repository,
            store.store_uuid,
            store.planning_ref,
            store.code_default_ref,
        )
        or pin.target.repository != pin.repository
        or pin.implementation_ref in {pin.target.ref, pin.policy_ref, pin.authority_ref}
        or pin.target.ref == pin.authority_ref
        or installation.code_remote is not None
        or installation.code_remote_ref is not None
    ):
        raise ValueError("Terminal work belongs to another authority.")
    for source in (pin.work, pin.baseline, pin.policy_snapshot):
        if repo.read_tree(source.commit).tree != source.tree:
            raise ValueError("Terminal work or policy tree disagrees with its commit.")
    if repo.is_ancestor(pin.baseline.commit, pin.work.commit) is not True:
        raise ValueError("Terminal work lacks the original attempt ancestry.")
    _tracked(installation, pin.work)
    tree = pin.policy_snapshot.tree
    config_bytes = _regular(repo, tree, CONFIG_PATH)
    config = CommittedConfig.model_validate(loads(config_bytes.decode()))
    workflow = _regular(repo, tree, config.workflow.file)
    if (
        sha256(config_bytes).hexdigest() != receipt.policy
        or sha256(workflow).hexdigest() != receipt.workflow.revision
        or config.test.inputs
        or config.enforcement.mode != "advisory"
        or config.providers.githost != "none"
    ):
        raise ValueError("Original terminal policy does not qualify.")
    profile = load_profile(
        replace(
            checked.policy,
            revision=pin.policy_snapshot.commit,
            tree=tree,
            source=CommittedFile(CONFIG_PATH, config_bytes),
            workflow=CommittedFile(config.workflow.file, workflow),
            config=config,
        )
    )
    if (profile.id, profile.lifecycle.terminal) != (
        receipt.workflow.workflow_id,
        receipt.workflow.state_id,
    ) or profile.evidence_reopen_edge(HOSTED_DELIVERY) is None:
        raise ValueError("Original workflow does not name the evidence recovery edge.")


def _origin_batch(installation, snapshot, story, raw, receipt, path, record_path):
    repo = installation.repository
    record = _Record.model_validate_json(_regular(repo, snapshot.tree, record_path))
    origin = repo.record_origin(snapshot, record_path)
    parent = repo.read_tree(record.base)
    journal = story_event_path(story)
    before = _regular(repo, parent.tree, journal)
    after = _regular(repo, origin.tree, journal)
    rows = _events(_prefix(before, after))
    prior_files = repo.read_blobs(parent.tree, (path, receipt.retro, record_path))
    if (
        repo.parent(origin) != parent.revision
        or repo.is_ancestor(origin.revision, snapshot.revision) is not True
        or not raw.startswith(after)
        or _regular(repo, origin.tree, path) != receipt.content
        or _regular(repo, origin.tree, record_path)
        != _regular(repo, snapshot.tree, record_path)
        or prior_files[path] is not None
        or prior_files[record_path] is not None
        or record.command.operation_id != receipt.operation
        or record.command.local != LocalOutcome.COMPLETED
        or record.command.pending
        or record.guards
        or record.authorization is None
        or not record.authorization.allowed
        or record.authorization.origin != AuthorityOrigin.REGISTERED
        or record.authorization.extension is not None
    ):
        raise ValueError("The original terminal operation is unauthenticated.")
    return origin, parent, before, rows, record, prior_files[receipt.retro]


def _verify_terminal_batch(state, rows, receipt, pin, plan):
    if tuple(row.type for row in rows) != (
        "core.signoff.recorded",
        "core.outcome.recorded",
        "core.state.changed",
        "core.attempt.closed",
        "core.attempt.clock.changed",
        "core.session.ended",
    ):
        raise ValueError("Checkpoint requires the exact unverified terminal batch.")
    signed, outcome, terminal, closure, clock, session = rows
    attempt = current_attempt(state)
    life = state.domains["lifecycle"]
    if not _clear_origin(state, attempt):
        raise ValueError(
            "The original attempt was not eligible for an unverified checkpoint."
        )
    holder = _implementation_holder(
        state,
        attempt,
        pin.authority_store,
        pin.implementation_ref,
        receipt.author.session,
    )
    transition = StateChange.model_validate_json(dumps(terminal.data))
    stopped = AttemptClosed.model_validate_json(dumps(closure.data))
    span = ClockChanged.model_validate_json(dumps(clock.data))
    ended = SessionEnded.model_validate_json(dumps(session.data))
    award = OutcomeRecorded.model_validate_json(dumps(outcome.data))
    signature = Signoff.model_validate_json(dumps(signed.data))
    if (
        holder is None
        or holder.id != pin.holder_event
        or (
            attempt.started.attempt,
            attempt.generation,
            attempt.binding,
            attempt.source,
        )
        != (receipt.attempt, receipt.generation, pin.binding, pin.baseline)
        or life.kind not in {"story", "defect"}
        or life.delivery_target != pin.target
        or plan != pin.plan
        or life.accepted_documents["plan"].policy_digest != receipt.policy
        or (
            transition.from_state,
            transition.to_state,
            transition.edge.id,
            transition.edge.kind,
            transition.mode,
            transition.disposition,
            transition.attempt,
        )
        != (
            life.workflow_state,
            receipt.workflow,
            HOSTED_DELIVERY.finalize,
            "terminal",
            "advisory",
            "unverified",
            receipt.attempt,
        )
        or (
            transition.edge.workflow_id,
            transition.edge.revision,
            transition.edge.source,
            transition.edge.target,
            transition.from_state.state_id,
        )
        != (
            receipt.workflow.workflow_id,
            receipt.workflow.revision,
            HOSTED_DELIVERY.review,
            receipt.workflow.state_id,
            HOSTED_DELIVERY.review,
        )
        or (signature.retro, signature.confidence, signature.by, signature.verdict)
        != (receipt.retro, receipt.confidence, receipt.author, "not-delivered")
        or (award.phase, award.workflow, award.disposition, award.proof_refs)
        != (
            "close",
            receipt.workflow,
            "unverified",
            (
                *receipt.proof_refs,
                f"close-receipt:{sha256(receipt.content).hexdigest()}",
            ),
        )
        or (
            stopped.attempt,
            stopped.generation,
            stopped.from_clock,
            stopped.disposition,
            stopped.reason,
        )
        != (
            receipt.attempt,
            receipt.generation,
            attempt.clock_mode,
            "unverified",
            "signoff",
        )
        or (
            span.attempt,
            span.generation,
            span.from_mode,
            span.to_mode,
            span.used_millis,
            span.cause_event_id,
        )
        != (
            receipt.attempt,
            receipt.generation,
            attempt.clock_mode,
            "terminal-closed",
            attempt.used_millis,
            closure.id,
        )
        or (ended.session, ended.binding, ended.attempt, ended.generation, ended.reason)
        != (
            receipt.author.session,
            pin.binding,
            receipt.attempt,
            receipt.generation,
            "signoff",
        )
        or any(
            row.operation_id != receipt.operation
            or row.story != receipt.story
            or row.policy_digest != receipt.policy
            or row.actor != signed.actor
            for row in rows
        )
        or (signed.actor.kind, signed.actor.harness, signed.actor.session)
        != ("tool", "aitm-cli", receipt.author.session)
    ):
        raise ValueError(
            "The original terminal coordinates disagree with the checkpoint."
        )
    return holder, attempt


def _read_terminal(installation, checked, snapshot, story):
    from aitm_core.signoff import CloseReceipt, _close_path

    if not _planning_current(installation, checked, snapshot):
        raise _CheckpointUnavailable("Planning authority is unavailable.")
    repo = installation.repository
    journal = story_event_path(story)
    raw = _regular(repo, snapshot.tree, journal)
    terminal = next(
        (
            row
            for row in reversed(_events(raw))
            if row.type == "core.state.changed"
            and row.data.get("to", {}).get("terminal") is True
        ),
        None,
    )
    if terminal is None:
        raise _CheckpointUnavailable("There is no retained terminal closure.")
    if terminal.data.get("disposition") != "unverified":
        raise ValueError(
            "Original terminal disposition does not permit evidence recovery."
        )
    path = _close_path(story, terminal.operation_id)
    receipt_raw = _regular(repo, snapshot.tree, path)
    receipt = CloseReceipt.model_validate_json(receipt_raw)
    if receipt.housekeeping:
        from aitm_core.housekeeping.routes import retained

        retained(repo, snapshot, receipt)
    if (receipt.content, receipt.operation, receipt.story) != (
        receipt_raw,
        terminal.operation_id,
        story,
    ):
        raise ValueError("The exact canonical terminal receipt changed.")
    pin = receipt.recovery_work
    if pin is None:
        raise _CheckpointUnavailable("Legacy closure has no terminal work checkpoint.")
    _verify_code_pin(installation, pin, receipt, checked)
    retro = _regular(repo, snapshot.tree, receipt.retro)
    if sha256(retro).hexdigest() != receipt.retro_digest:
        raise ValueError("The retained original retrospective changed.")
    record_path = _record_path(receipt.operation)
    origin, parent, before, rows, record, prior_retro = _origin_batch(
        installation,
        snapshot,
        story,
        raw,
        receipt,
        path,
        record_path,
    )
    if (
        _regular(repo, origin.tree, receipt.retro) != retro
        or prior_retro not in (None, retro)
        or _read(repo, snapshot.tree, pin.plan.path) != pin.plan.read
    ):
        raise ValueError("The related terminal content changed.")
    state = fold(before.splitlines(keepends=True), core_reducers())
    life, original = state.domains.get("lifecycle"), current_attempt(state)
    if not isinstance(life, LifecycleState) or original is None:
        raise ValueError("The C42 origin has no exact typed story and attempt.")
    plan = _plan_pin(repo, parent.tree, life, original, before)
    holder, attempt = _verify_terminal_batch(state, rows, receipt, pin, plan)
    signed, outcome, entered, closure, clock, ended = rows
    if terminal.raw_record != entered.raw_record:
        raise ValueError("The terminal transition differs from its origin.")
    reads = terminal_close_reads(
        journal, before, receipt.retro, prior_retro, path, pin.plan.read
    )
    writes = (BlobWrite(path=path, content=receipt_raw),)
    if prior_retro is None:
        writes += (BlobWrite(path=receipt.retro, content=retro),)
    operation = Operation(
        operation_id=receipt.operation,
        owner=OperationOwner(
            actor=signed.actor, binding=pin.binding, generation=receipt.generation
        ),
        policy_digest=receipt.policy,
        category=OperationCategory.NORMAL,
        intent=FinalizationIntent(
            kind="closeout.signoff",
            version=1,
            related_preconditions=reads,
            payload=receipt_raw,
        ),
        change=RelatedWriteSet(
            read_set=reads,
            writes=writes,
            events=(
                EventAppend(
                    story=story,
                    records=tuple(row.raw_record.removesuffix(b"\n") for row in rows),
                ),
            ),
        ),
    )
    if operation.request_digest != record.request_digest or any(
        row.read_set_digest not in (None, operation.change.read_set_digest)
        for row in rows
    ):
        raise ValueError("The retained terminal request or read set changed.")
    current_paths = (journal, receipt.retro, path, pin.plan.path, record_path)
    return TerminalCheckpoint(
        pin=pin,
        receipt=receipt,
        receipt_digest=sha256(receipt_raw).hexdigest(),
        receipt_path=path,
        origin=origin,
        holder=holder,
        signoff=signed,
        outcome=outcome,
        terminal=entered,
        closure=closure,
        clock=clock,
        session_end=ended,
        allowance_millis=attempt.allowance_millis,
        used_millis=attempt.used_millis,
        reads=tuple(_read(repo, snapshot.tree, name) for name in current_paths),
    )


def terminal_close_reads(
    journal, before, retro_path, previous_retro, receipt_path, plan_read
):
    """Shared exact C42 ordering for minting and proof replay."""
    return (
        ReadExpectation(path=journal, digest=sha256(before).hexdigest()),
        ReadExpectation(
            path=retro_path,
            digest=sha256(previous_retro).hexdigest()
            if previous_retro is not None
            else None,
        ),
        ReadExpectation(path=receipt_path, digest=None),
        plan_read,
    )


def read_terminal_checkpoint(
    installation: "Installation",
    *,
    checked: "PolicyPreflight",
    snapshot: "Snapshot",
    story: int,
) -> TerminalCheckpointResult:
    """Read an original authenticated closure without consulting a local worktree lease."""
    from aitm_core.store.objects import UnknownTree

    try:
        return _read_terminal(installation, checked, snapshot, story)
    except (GitCommandError, OSError, UnknownTree, _CheckpointUnavailable):
        return TerminalRecoveryHold(LocalOutcome.UNAVAILABLE, SOURCE_UNAVAILABLE)
    except ValueError:
        return TerminalRecoveryHold(
            LocalOutcome.REFUSED, "recovery-terminal-checkpoint-mismatch"
        )


def qualify_terminal_recovery(
    installation: "Installation",
    *,
    checked: "PolicyPreflight",
    snapshot: "Snapshot",
    story: int,
) -> TerminalRecoveryBasis | TerminalRecoveryHold:
    """Require an unchanged terminal story and live original work before later admission."""
    from aitm_core.store.objects import UnknownTree

    checkpoint = read_terminal_checkpoint(
        installation, checked=checked, snapshot=snapshot, story=story
    )
    if isinstance(checkpoint, TerminalRecoveryHold):
        return checkpoint
    repo, pin, receipt = installation.repository, checkpoint.pin, checkpoint.receipt
    try:
        raw = _regular(repo, snapshot.tree, story_event_path(story))
        state = fold(raw.splitlines(keepends=True), core_reducers())
        life, attempt = state.domains["lifecycle"], current_attempt(state)
        policy = checked.policy
        if not isinstance(life, LifecycleState) or not local_code(
            installation, policy, life.kind
        ):
            raise ValueError("Installed local terminal authority is unavailable.")
        profile = load_profile(policy)
        edge = profile.evidence_reopen_edge(HOSTED_DELIVERY)
        if (
            edge is None
            or policy.source.digest != receipt.policy
            or life.workflow_state != receipt.workflow
            or life.delivery_target != pin.target
            or profile.source.digest != receipt.workflow.revision
            or attempt is None
            or not attempt.closed
            or attempt.clock_mode != "terminal-closed"
            or attempt.recovery is not None
            or (attempt.started.attempt, attempt.generation, attempt.binding)
            != (receipt.attempt, receipt.generation, pin.binding)
            or not attempt.closures
            or attempt.closures[-1].disposition != "unverified"
            or _plan_pin(repo, snapshot.tree, life, attempt, raw) != pin.plan
            or implementation_binding_hold(state) is not None
            or unresolved_rework_custody(state, attempt) is not None
            or _pending_authority(state)
            or any(
                row.sequence > checkpoint.session_end.sequence
                and row.type
                in {
                    "core.state.changed",
                    "core.session.started",
                    "core.session.ended",
                    "core.attempt.reopened",
                    "core.attempt.implementation-rebound",
                }
                for row in _events(raw)
            )
        ):
            raise ValueError(
                "Current terminal attempt is not eligible for evidence recovery."
            )
        if (
            repo.require_direct_ref(pin.implementation_ref) != pin.work.commit
            or repo.read_tree(pin.work.commit).tree != pin.work.tree
        ):
            return TerminalRecoveryHold(LocalOutcome.REFUSED, SOURCE_CHANGED)
        if repo.require_direct_ref(pin.policy_ref) != policy.revision:
            raise _CheckpointUnavailable(
                "The committed policy moved during qualification."
            )
        return TerminalRecoveryBasis(checkpoint, edge)
    except (GitCommandError, OSError, UnknownTree, _CheckpointUnavailable):
        return TerminalRecoveryHold(LocalOutcome.UNAVAILABLE, SOURCE_UNAVAILABLE)
    except ValueError:
        return TerminalRecoveryHold(
            LocalOutcome.REFUSED, "recovery-terminal-checkpoint-mismatch"
        )

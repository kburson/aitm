"""Installed authority for an unchanged, signed unverified attempt."""

from dataclasses import dataclass, replace
from datetime import UTC, datetime
from hashlib import sha256
from json import dumps
from typing import TYPE_CHECKING, Literal
from uuid import uuid4

import rfc8785

from aitm_core.events import (
    EventEnvelope,
    StoryState,
    core_reducers,
    fold,
    validate_envelope,
)
from aitm_core.ext.registry import RegistryStatus, load_extensions
from aitm_core.machine.obligations import HOSTED_DELIVERY
from aitm_core.machine.profile import RECOVERY_CHECKPOINT_GUARD, load_profile
from aitm_core.models.attempts import (
    AttemptReopened,
    BindingPurpose,
    RecoveryAuthority,
    RecoveryOrigin,
    SourceSnapshot,
)
from aitm_core.models.common import CommandResult, LocalOutcome, PublicationOutcome
from aitm_core.models.events import EventActor
from aitm_core.models.evidence import EvidenceSessionStarted, GuardEvaluated
from aitm_core.models.lifecycle import StateChange, WorkflowEdge, WorkflowObservation
from aitm_core.models.operations import (
    AuthorityOrigin,
    FinalizationIntent,
    Operation,
    OperationCategory,
    OperationOwner,
    ReadExpectation,
    RelatedWriteSet,
    WriteAuthorization,
    story_event_path,
)
from aitm_core.recovery_terminal import (
    SOURCE_CHANGED,
    SOURCE_UNAVAILABLE,
    TerminalCheckpoint,
    TerminalRecoveryBasis,
    TerminalRecoveryHold,
    qualify_terminal_recovery,
    read_terminal_checkpoint,
)
from aitm_core.relationships import EventContext
from aitm_core.rules.trips import _append, current_attempt
from aitm_core.services import PolicyPreflight, ServicePorts, mutate, preflight_policy
from aitm_core.store.backend import Snapshot
from aitm_core.store.continuity import ContinuityStatus
from aitm_core.store.git_backend import _Record, _record_path
from aitm_core.store.installation import Installation
from aitm_core.store.objects import GitCommandError
from aitm_core.store.publication import PublicationStatus, Publisher
from aitm_core.store.workspace import Workspace
from aitm_core.verification.local_candidate import _planning_current

if TYPE_CHECKING:
    from aitm_core.delivery.proofs import VerifiedDeliveryProof
    from aitm_core.delivery.recovery import RecoveryDeliveredClose
    from aitm_core.reviews.recovery import RecoveryReviewBasis
    from aitm_core.verification.recovery import RecoveryVerificationEffect

REOPEN = "core.story.reopen"
CONSUME = "core.binding.evidence"
_CAPABILITIES = (
    "managed-verification",
    "review-observation",
    "delivery-observation",
    "proof-reconciliation",
    "signoff",
)


class RecoveryHold(ValueError):
    def __init__(
        self,
        code: str,
        outcome: LocalOutcome = LocalOutcome.UNAVAILABLE,
        *,
        publication: PublicationOutcome = PublicationOutcome.NOT_APPLICABLE,
    ):
        super().__init__(code)
        self.code = code
        self.outcome = outcome
        self.publication = publication


@dataclass(frozen=True, slots=True)
class RecoveryView:
    snapshot: Snapshot
    checked: PolicyPreflight
    state: StoryState
    raw: bytes


@dataclass(frozen=True, slots=True)
class OpenRecovery:
    authority: RecoveryAuthority
    event: EventEnvelope
    checkpoint: TerminalCheckpoint
    operation: Operation
    record_read: ReadExpectation


def _id(label, data) -> str:
    return f"{label}-{sha256(rfc8785.dumps(data)).hexdigest()}"


def _refused(code):
    return RecoveryHold(code, LocalOutcome.REFUSED)


def _read_view(installation, checked, snapshot, story) -> RecoveryView:
    if not _planning_current(installation, checked, snapshot):
        raise RecoveryHold("recovery-planning-authority-unavailable")
    path = story_event_path(story)
    repo = installation.repository
    raw = repo.read_blobs(snapshot.tree, (path,))[path]
    if not raw or not repo.has_regular_blob(snapshot.tree, path):
        raise RecoveryHold("recovery-story-unavailable")
    return RecoveryView(
        snapshot, checked, fold(raw.splitlines(keepends=True), core_reducers()), raw
    )


def _view(installation, story, ports=None):
    checked = preflight_policy(installation, ports=ports)
    return _read_view(installation, checked, installation.repository.tip(), story)


def _events(raw):
    return tuple(validate_envelope(line) for line in raw.splitlines(keepends=True))


def _checkpoint(installation, view, *, terminal=False):
    read = qualify_terminal_recovery if terminal else read_terminal_checkpoint
    result = read(
        installation,
        checked=view.checked,
        snapshot=view.snapshot,
        story=view.state.story_id,
    )
    if isinstance(result, TerminalRecoveryHold):
        raise RecoveryHold(result.code, result.outcome)
    return result


def _scope(checkpoint, session, reason):
    pin, receipt = checkpoint.pin, checkpoint.receipt
    origin = RecoveryOrigin(
        story=receipt.story,
        session=session,
        binding=pin.binding,
        closure_event=checkpoint.closure.id,
        session_end_event=checkpoint.session_end.id,
        close_operation=receipt.operation,
        close_digest=checkpoint.receipt_digest,
        authority_store=pin.authority_store,
        authority_ref=pin.authority_ref,
        repository=pin.repository,
        policy_digest=receipt.policy,
        workflow_digest=receipt.workflow.revision,
        work_ref=pin.implementation_ref,
        work=pin.work,
        plan_digest=pin.plan.raw_digest,
        reason=reason,
    )
    identity = _id(
        "evidence",
        [
            pin.authority_store,
            pin.authority_ref,
            receipt.story,
            receipt.attempt,
            receipt.generation,
            checkpoint.receipt_digest,
        ],
    )
    return RecoveryAuthority(
        purpose=BindingPurpose.EVIDENCE,
        authority_id=identity,
        attempt=receipt.attempt,
        ended_generation=receipt.generation,
        source=pin.baseline,
        allowed=_CAPABILITIES,
        origin=origin,
    )


def _owner(session):
    return OperationOwner(
        actor=EventActor(kind="tool", harness="aitm-cli", session=session)
    )


def _reads(story, raw, *groups):
    path = story_event_path(story)
    related = {path: ReadExpectation(path=path, digest=sha256(raw).hexdigest())}
    for group in groups:
        for read in group:
            if read.path != path and related.setdefault(read.path, read) != read:
                raise _refused("recovery-inconsistent-read-set")
    return tuple(related.values())


def _op(context, view, kind, payload, rows, reads, guards=()):
    return Operation(
        operation_id=context.operation,
        owner=context.owner,
        policy_digest=context.policy_digest,
        category=OperationCategory.NORMAL,
        intent=FinalizationIntent(
            kind=kind, version=1, payload=payload, related_preconditions=reads
        ),
        change=RelatedWriteSet(
            read_set=reads,
            events=(
                _append(
                    context,
                    view.state,
                    view.raw,
                    rows,
                    include_null_data=kind == CONSUME,
                ),
            ),
        ),
        guards=guards,
    )


def _reopen_operation(view, basis, authority, stamp, ports):
    from aitm_core.managed.integration_resource import WORKFLOW_BUILTINS

    policy = view.checked.policy
    profile = load_profile(policy)
    edge = profile.evidence_reopen_edge(HOSTED_DELIVERY)
    if edge is None or edge != basis.edge:
        raise _refused("recovery-configured-edge-unavailable")
    registry = load_extensions(
        policy, ports.extension_declarations, builtins=WORKFLOW_BUILTINS
    )
    decision = registry.resolve(RECOVERY_CHECKPOINT_GUARD)
    if decision.status != RegistryStatus.ENABLED or decision.registration is None:
        raise RecoveryHold("recovery-checkpoint-guard-unavailable")
    origin = authority.origin
    identity = _id("reopen", [authority.authority_id, origin.session, origin.reason])
    context = EventContext(
        identity, _owner(origin.session), stamp, policy.source.digest
    )
    node = next(item for item in profile.states if item.id == edge.target)
    old = basis.checkpoint.receipt.workflow
    destination = WorkflowObservation(
        workflow_id=profile.id,
        revision=profile.source.digest,
        state_id=node.id,
        label=node.label,
    )
    move = StateChange(
        **{"from": old, "to": destination},
        edge=WorkflowEdge(
            id=f"{edge.source}:{edge.target}",
            workflow_id=profile.id,
            revision=profile.source.digest,
            source=edge.source,
            target=edge.target,
            kind="reopen",
        ),
        mode=policy.config.enforcement.mode,
        reason=origin.reason,
        attempt=authority.attempt,
    )
    reads = _reads(origin.story, view.raw, basis.checkpoint.reads)
    guard = GuardEvaluated(
        operation=identity,
        read_set_digest=RelatedWriteSet(read_set=reads).read_set_digest,
        policy_digest=policy.source.digest,
        workflow=old,
        slot="edge",
        guard=RECOVERY_CHECKPOINT_GUARD,
        guard_version=str(decision.registration.version),
        ok=True,
        code="recovery-terminal-checkpoint-current",
        mode=move.mode,
    )
    reopened = AttemptReopened(
        attempt=authority.attempt,
        generation=authority.ended_generation,
        source=authority.source,
        allowance_millis=basis.checkpoint.allowance_millis,
        closure_reason=basis.checkpoint.closure.data["reason"],
        authority=authority,
    )
    return _op(
        context,
        view,
        REOPEN,
        reopened.model_dump_json().encode(),
        [
            ("core.guard.evaluated", guard, "checkpoint"),
            ("core.state.changed", move, "review"),
            ("core.attempt.reopened", reopened, "authority"),
        ],
        reads,
        (guard,),
    )


def _origin(installation, snapshot, story, identity):
    repo = installation.repository
    journal, path = story_event_path(story), _record_path(identity)
    raw = repo.read_blobs(snapshot.tree, (path,))[path]
    if raw is None or not repo.has_regular_blob(snapshot.tree, path):
        raise RecoveryHold("recovery-operation-not-retained")
    record = _Record.model_validate_json(raw)
    post = repo.record_origin(snapshot, path)
    parent = repo.read_tree(record.base)
    before = repo.read_blobs(parent.tree, (journal, path))
    after = repo.read_blobs(post.tree, (journal, path))
    if (
        record.command.operation_id != identity
        or record.command.local != LocalOutcome.COMPLETED
        or record.authorization is None
        or not record.authorization.allowed
        or record.authorization.origin != AuthorityOrigin.REGISTERED
        or repo.parent(post) != parent.revision
        or before[path] is not None
        or after[path] != raw
        or before[journal] is None
        or after[journal] is None
        or repo.is_ancestor(post.revision, snapshot.revision) is not True
    ):
        raise _refused("recovery-operation-provenance-mismatch")
    read = ReadExpectation(path=path, digest=sha256(raw).hexdigest())
    return record, before[journal], after[journal], read


def _authenticate_operation(operation, record, before, after, current):
    prefix = before.removesuffix(b"\n") + b"\n"
    suffix = b"".join(raw + b"\n" for raw in operation.change.events[0].records)
    if (
        record.request_digest != operation.request_digest
        or after != prefix + suffix
        or not current.startswith(after)
    ):
        raise _refused("recovery-operation-postimage-mismatch")


def _verify_work(installation, view, checkpoint):
    repo, pin = installation.repository, checkpoint.pin
    policy = view.checked.policy
    if repo.require_direct_ref(pin.implementation_ref) != pin.work.commit:
        raise _refused(SOURCE_CHANGED)
    if repo.require_direct_ref(pin.policy_ref) != policy.revision:
        raise RecoveryHold(SOURCE_UNAVAILABLE)
    if (
        repo.read_tree(pin.work.commit).tree != pin.work.tree
        or (policy.source.digest, policy.workflow.digest)
        != (checkpoint.receipt.policy, checkpoint.receipt.workflow.revision)
        or policy.config.test.inputs
    ):
        raise _refused("recovery-work-policy-mismatch")


def _read_open(installation, view, ports=None):
    basis = _checkpoint(installation, view)
    state = view.state
    active = current_attempt(state)
    authority = active.recovery if active is not None else None
    if authority is None or authority.origin is None:
        raise RecoveryHold("recovery-open-authority-unavailable")
    origin = authority.origin
    events = _events(view.raw)
    rows = [
        row
        for row in events
        if row.type == "core.attempt.reopened"
        and row.data.get("authority", {}).get("authority_id") == authority.authority_id
    ]
    if (
        len(rows) != 1
        or authority != _scope(basis, origin.session, origin.reason)
        or rows[0].sequence <= basis.session_end.sequence
        or state.domains["lifecycle"].workflow_state.state_id != HOSTED_DELIVERY.review
        or state.domains["lifecycle"].delivery_target != basis.pin.target
    ):
        raise _refused("recovery-open-authority-mismatch")
    event = rows[0]
    record, before, after, read = _origin(
        installation, view.snapshot, origin.story, event.operation_id
    )
    prefix = replace(
        view, raw=before, state=fold(before.splitlines(keepends=True), core_reducers())
    )
    edge = load_profile(view.checked.policy).evidence_reopen_edge(HOSTED_DELIVERY)
    if (
        edge is None
        or prefix.state.domains["lifecycle"].workflow_state != basis.receipt.workflow
    ):
        raise _refused("recovery-configured-edge-unavailable")
    operation = _reopen_operation(
        prefix,
        TerminalRecoveryBasis(basis, edge),
        authority,
        event.ts,
        ports or ServicePorts(),
    )
    _authenticate_operation(operation, record, before, after, view.raw)
    _verify_work(installation, view, basis)
    return OpenRecovery(authority, event, basis, operation, read)


def _mutate(installation, operation, snapshot, confirm, ports=None):
    def authorize(owner, change):
        if (owner, change) != (operation.owner, operation.change):
            return WriteAuthorization(allowed=False, origin=AuthorityOrigin.REGISTERED)
        try:
            confirm()
        except RecoveryHold as error:
            return WriteAuthorization(
                allowed=False, origin=AuthorityOrigin.REGISTERED, reason=str(error)
            )
        except (OSError, GitCommandError, ValueError):
            return WriteAuthorization(
                allowed=False,
                origin=AuthorityOrigin.REGISTERED,
                reason="recovery-authority-unavailable",
            )
        return WriteAuthorization(allowed=True, origin=AuthorityOrigin.REGISTERED)

    result = mutate(
        installation,
        operation,
        snapshot,
        ports=replace(ports or ServicePorts(), write_authorization=authorize),
    )
    if result.reason and result.command.local != LocalOutcome.COMPLETED:
        return result.command.model_copy(
            update={"evidence": (*result.command.evidence, result.reason)}
        )
    return result.command


def _success(installation, operation, *evidence):
    return CommandResult(
        operation_id=operation.operation_id,
        local=LocalOutcome.COMPLETED,
        publication=PublicationOutcome.VERIFIED
        if installation.store.planning_remote
        else PublicationOutcome.NOT_APPLICABLE,
        evidence=evidence,
    )


def _hold_result(error, identity=None):
    return CommandResult(
        operation_id=identity or uuid4().hex,
        local=error.outcome,
        evidence=(str(error),),
    )


def _check_work_source(authority, source):
    if source is not None and (
        authority.origin is None or authority.origin.work != source
    ):
        raise _refused(SOURCE_CHANGED)


def _publish_pending(installation, story, identity, ports=None, *, source=None):
    if installation.store.planning_remote is None:
        return
    pub = Publisher(installation, ports)
    repo = installation.repository
    current = repo.tip()
    path = _record_path(identity)
    raw = repo.read_blobs(current.tree, (path,))[path]
    if raw is None:
        return
    request = pub.request(identity)
    if request.intent.kind != REOPEN or tuple(
        event.story for event in request.change.events
    ) != (story,):
        raise _refused("recovery-publication-request-mismatch")
    record, before, after, _ = _origin(installation, current, story, identity)
    journal = story_event_path(story)
    raw = repo.read_blobs(current.tree, (journal,))[journal]
    _authenticate_operation(request, record, before, after, raw)
    if source is not None:
        event = validate_envelope(request.change.events[0].records[-1])
        if event.type != "core.attempt.reopened":
            raise _refused("recovery-publication-request-mismatch")
        reopened = AttemptReopened.model_validate_json(dumps(event.data))
        _check_work_source(reopened.authority, source)
    if pub.publish(identity).status != PublicationStatus.PUBLISHED:
        return CommandResult(
            operation_id=identity,
            local=LocalOutcome.COMPLETED,
            publication=PublicationOutcome.PENDING,
            evidence=("recovery-publication-pending",),
        )
    return None


def reopen_evidence(
    installation: Installation,
    *,
    story: int,
    session: str,
    reason: str,
    source: SourceSnapshot | None = None,
    ports: ServicePorts | None = None,
) -> CommandResult:
    """Open one exact retained terminal recovery and authenticate published readback."""
    if story <= 0 or not session.strip() or not reason.strip():
        return _hold_result(_refused("recovery-attributable-request-required"))
    try:
        with Workspace(installation).lock():
            checked = preflight_policy(installation, ports=ports)
            repo = installation.repository
            snapshot = repo.tip()
            path = story_event_path(story)
            raw = repo.read_blobs(snapshot.tree, (path,))[path]
            if raw is not None:
                for event in reversed(_events(raw)):
                    if event.type == "core.attempt.reopened":
                        origin = event.data.get("authority", {}).get("origin")
                        if origin and (origin["session"], origin["reason"]) == (
                            session,
                            reason,
                        ):
                            # A just-committed shared operation may require recovery before a current view exists.
                            if not _planning_current(installation, checked, snapshot):
                                pending = _publish_pending(
                                    installation,
                                    story,
                                    event.operation_id,
                                    ports,
                                    source=source,
                                )
                                if pending is not None:
                                    return pending
                            break
            view = _view(installation, story, ports)
            active = current_attempt(view.state)
            if active is not None and active.recovery is not None:
                opened = _read_open(installation, view, ports)
                _check_work_source(opened.authority, source)
                if (
                    opened.authority.origin.session,
                    opened.authority.origin.reason,
                ) != (session, reason):
                    raise _refused("recovery-authority-already-open")
                return _success(
                    installation, opened.operation, opened.authority.model_dump_json()
                )
            basis = _checkpoint(installation, view, terminal=True)
            authority = _scope(basis.checkpoint, session, reason)
            _check_work_source(authority, source)
            stamp = datetime.now(UTC).isoformat()
            operation = _reopen_operation(
                view, basis, authority, stamp, ports or ServicePorts()
            )

            from aitm_core.housekeeping.routes import reopen

            view = reopen(installation, view, operation, basis, ports or ServicePorts())

            def confirm():
                if _checkpoint(installation, view, terminal=True) != basis:
                    raise _refused("recovery-terminal-checkpoint-mismatch")
                if (
                    _reopen_operation(
                        view, basis, authority, stamp, ports or ServicePorts()
                    )
                    != operation
                ):
                    raise _refused("recovery-configured-edge-changed")

            command = _mutate(installation, operation, view.snapshot, confirm, ports)
            if (
                command.local != LocalOutcome.COMPLETED
                or command.publication == PublicationOutcome.PENDING
            ):
                return command
            opened = _read_open(installation, _view(installation, story, ports), ports)
            if opened.operation != operation:
                raise RecoveryHold("recovery-open-readback-mismatch")
            return command.model_copy(
                update={"evidence": (authority.model_dump_json(), *command.evidence)}
            )
    except RecoveryHold as error:
        return _hold_result(error)
    except (GitCommandError, OSError, ValueError) as error:
        return _hold_result(RecoveryHold(str(error)))


@dataclass(frozen=True, slots=True)
class RecoveryResult:
    """Observed evidence at one approved snapshot, without mutation authority."""

    status: Literal[
        "held",
        "awaiting-holder",
        "awaiting-proof",
        "effectiveness-proved",
        "review-proved",
        "delivery-observed",
        "delivered",
    ]
    publication: PublicationOutcome
    snapshot: Snapshot | None = None
    reason: str | None = None
    original: TerminalCheckpoint | None = None
    mode: Literal["rerun", "restore-stopped"] | None = None
    holder: EvidenceSessionStarted | None = None
    effect: "RecoveryVerificationEffect | None" = None
    review: "RecoveryReviewBasis | None" = None
    delivery: "VerifiedDeliveryProof | None" = None
    delivered: "RecoveryDeliveredClose | None" = None


@dataclass(frozen=True, slots=True)
class RecoveryService:
    """Use the installed recovery operations under an attributable context."""

    installation: Installation
    session: str
    reason: str
    checked: PolicyPreflight | None = None

    def reopen_evidence(self, story: int, source: SourceSnapshot) -> RecoveryAuthority:
        if not isinstance(source, SourceSnapshot):
            raise _refused(SOURCE_CHANGED)
        result = reopen_evidence(
            self.installation,
            story=story,
            source=source,
            session=self.session,
            reason=self.reason,
        )
        if (
            result.local != LocalOutcome.COMPLETED
            or result.publication == PublicationOutcome.PENDING
        ):
            raise RecoveryHold(
                next(iter(result.evidence), "recovery-open-authority-unavailable"),
                result.local,
                publication=result.publication,
            )
        try:
            authority = RecoveryAuthority.model_validate_json(result.evidence[0])
        except (IndexError, ValueError) as error:
            raise RecoveryHold("recovery-open-readback-mismatch") from error
        _check_work_source(authority, source)
        return authority

    def recover_missing_proof(self, authority: RecoveryAuthority) -> RecoveryResult:
        from aitm_core.delivery.recovery import RecoveryCloseoutHold

        installation = self.installation
        result = RecoveryResult("held", PublicationOutcome.NOT_APPLICABLE)
        try:
            if authority.origin is None:
                raise _refused("recovery-open-authority-mismatch")
            checked = self.checked or preflight_policy(installation, cached=True)
            snapshot = installation.repository.tip()
            result = replace(result, snapshot=snapshot)
            if installation.store.planning_remote is not None:
                shared = checked.views.shared
                if (
                    shared is None
                    or shared.status != ContinuityStatus.VERIFIED
                    or shared.valid_tip != snapshot.revision
                ):
                    return replace(
                        result,
                        publication=PublicationOutcome.PENDING,
                        reason="recovery-publication-pending",
                    )
            view = _read_view(installation, checked, snapshot, authority.origin.story)
            if installation.store.planning_remote is not None:
                result = replace(result, publication=PublicationOutcome.VERIFIED)
            attempt = current_attempt(view.state)
            if attempt is None:
                raise _refused("recovery-open-authority-mismatch")
            if attempt.recovery_bound and attempt.closed:
                return _delivered_result(installation, view, attempt, authority, result)
            if attempt.recovery != authority:
                raise _refused("recovery-open-authority-mismatch")
            if not attempt.recovery_bound:
                opened = _read_open(installation, view)
                return replace(
                    result, status="awaiting-holder", original=opened.checkpoint
                )
            return _current_result(installation, view, attempt, authority, result)
        except (RecoveryHold, RecoveryCloseoutHold) as error:
            return replace(result, reason=error.code)
        except (OSError, GitCommandError, KeyError, ValueError):
            return replace(result, reason="proof-unavailable")


def _delivered_result(installation, view, attempt, authority, result):
    from aitm_core.delivery.recovery import (
        RecoveryCloseoutHold,
        read_recovery_closeouts,
    )
    from aitm_core.recovery_terminal import _regular
    from aitm_core.reviews.recovery import RecoveryReviewSubject
    from aitm_core.signoff import CloseReceipt, _close_path

    if attempt.recovery_generations.get(attempt.generation) != authority:
        raise _refused("recovery-open-authority-mismatch")
    origin = authority.origin
    events = _events(view.raw)
    opens = [
        event
        for event in events
        if event.type == "core.attempt.reopened"
        and event.data.get("authority", {}).get("authority_id")
        == authority.authority_id
    ]
    holders = [
        event
        for event in events
        if event.type == "core.session.started"
        and event.data.get("authority_id") == authority.authority_id
        and event.data.get("generation") == attempt.generation
    ]
    if len(opens) != 1 or len(holders) != 1:
        raise RecoveryHold(
            "proof-conflict" if opens and holders else "proof-unavailable"
        )
    (opener,), (holder,) = opens, holders
    started = EvidenceSessionStarted.model_validate_json(dumps(holder.data))
    receipt = CloseReceipt.model_validate_json(
        _regular(
            installation.repository,
            view.snapshot.tree,
            _close_path(origin.story, origin.close_operation),
        )
    )
    if receipt.recovery_work is None or started.consumption is None:
        raise RecoveryHold("proof-unavailable")
    subject = RecoveryReviewSubject(
        origin.story,
        authority.authority_id,
        origin.closure_event,
        opener.id,
        holder.id,
        started.generation,
        started.binding,
        receipt.recovery_work,
    )
    history = read_recovery_closeouts(
        installation,
        snapshot=view.snapshot,
        state=view.state,
        subject=subject,
        before_sequence=view.state.next_sequence,
    )
    if isinstance(history, RecoveryCloseoutHold):
        raise history
    if history.delivered is None:
        raise RecoveryHold("proof-conflict")
    return replace(
        result,
        status="delivered",
        original=history.original,
        mode=started.consumption.mode,
        delivery=history.delivered.delivery,
        delivered=history.delivered,
    )


def _current_result(installation, view, attempt, authority, result):
    from aitm_core.delivery.recovery import (
        RecoveryCloseoutHold,
        _facts,
        inspect_recovery_close_evidence,
        load_recovery_view,
    )
    from aitm_core.models.binding import StoryRef
    from aitm_core.recovery_binding import read_evidence_holder
    from aitm_core.reviews.activation import ReviewAuthority
    from aitm_core.verification.recovery import (
        RecoveryEffectHold,
        qualify_current_recovery_effectiveness,
    )

    workspace = Workspace(installation)
    scope = StoryRef(story=authority.origin.story)
    binding = workspace.lookup(scope)
    if binding is None:
        raise _refused("recovery-private-holder-mismatch")
    holder = read_evidence_holder(
        installation,
        checked=view.checked,
        snapshot=view.snapshot,
        state=view.state,
        binding=binding,
        capability="proof-reconciliation",
    )
    if isinstance(holder, RecoveryHold):
        raise holder
    result = replace(
        result,
        original=holder.opened.checkpoint,
        mode=holder.mode,
        holder=holder.started,
    )
    if attempt.clock_mode == "active":
        effect = qualify_current_recovery_effectiveness(
            installation,
            checked=view.checked,
            snapshot=view.snapshot,
            state=view.state,
            binding=binding,
        )
        if isinstance(effect, RecoveryEffectHold):
            return _waiting_result(result, effect.code)
        return replace(result, status="effectiveness-proved", effect=effect.effect)
    try:
        current = load_recovery_view(
            ReviewAuthority(
                workspace,
                scope.story,
                binding.identity,
                binding.generation,
                binding.session,
            ),
            binding,
            "delivery-observation",
            checked=view.checked,
            snapshot=view.snapshot,
        )
        if not _facts(view.state, binding.attempt):
            return replace(result, status="review-proved", review=current.recovery)
        delivery = inspect_recovery_close_evidence(current)
        return replace(
            result,
            status="delivery-observed",
            review=current.recovery,
            delivery=delivery.proof,
        )
    except RecoveryCloseoutHold as error:
        return _waiting_result(result, error.code)


def _waiting_result(result, reason):
    if reason == "proof-unavailable":
        return replace(result, status="awaiting-proof", reason=reason)
    return replace(result, reason=reason, holder=None)

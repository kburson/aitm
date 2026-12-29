"""Installed registration and managed validation of one immutable Spike artifact."""

from dataclasses import dataclass, replace
from datetime import UTC, datetime
from functools import wraps
from hashlib import sha256
from pathlib import Path
from uuid import uuid4

import rfc8785

from aitm_core.decomposition import pin_accepted_document
from aitm_core.events import StoryState, core_reducers, fold
from aitm_core.findings import verify_disposal, verify_prototype
from aitm_core.machine.guards import SPIKE_REGISTRATION, GuardCall, GuardDecision
from aitm_core.machine.profile import load_profile
from aitm_core.models.attempts import AttemptRecord, SourceSnapshot
from aitm_core.models.binding import Binding, StoryRef, allows_authored
from aitm_core.models.common import (
    CommandResult,
    LocalOutcome,
    PublicationOutcome,
)
from aitm_core.models.deliverable_validation import (
    DeliverableValidationCheck,
    DeliverableValidationReceipt,
    DeliverableValidationRef,
)
from aitm_core.models.events import EventActor, validate_envelope
from aitm_core.models.evidence import DeliverableValidated, GuardEvaluated
from aitm_core.models.lifecycle import Deliverable, RepositoryPath
from aitm_core.models.operations import (
    AuthorityOrigin,
    BlobWrite,
    FinalizationIntent,
    Operation,
    OperationCategory,
    OperationOwner,
    ReadExpectation,
    RelatedWriteSet,
    WriteAuthorization,
    story_event_path,
)
from aitm_core.models.verification import (
    DeliverableCapturePin,
    DeliverableVerificationSubject,
)
from aitm_core.reducers.evidence import qualify_deliverable_holder
from aitm_core.relationships import EventContext
from aitm_core.reviews.deliverable import qualify_deliverable_review
from aitm_core.rules.trips import _append, current_attempt, expansion_child
from aitm_core.services import PolicyPreflight, ServicePorts, mutate, preflight_policy
from aitm_core.store.backend import Snapshot
from aitm_core.store.continuity import ContinuityStatus
from aitm_core.store.deliverable_binding import observe_deliverable_source
from aitm_core.store.installation import Installation
from aitm_core.store.objects import GitCommandError
from aitm_core.store.publication import PublicationStatus, Publisher, ReplayConflict
from aitm_core.store.workspace import (
    AuthorityUnavailable,
    BindingConflict,
    Workspace,
    digest,
    read_stable_workspace,
)
from aitm_core.store.workspace_filesystem import NotRegularFile
from aitm_core.verification.checks import pin_deliverable_checks
from aitm_core.verification.deliverable_receipts import (
    current_check,
    read_deliverable_verification_receipt,
)
from aitm_core.verification.deliverable_validation import (
    decode_deliverable_validation_receipt,
    pin_deliverable_format,
)
from aitm_core.verification.run import (
    DeliverableExecutionRequest,
    prepare_deliverable_verification,
    run_deliverable_verification,
)


@dataclass(frozen=True, slots=True)
class DeliverableRef:
    store_uuid: str
    planning_ref: str
    story: int
    attempt: str
    deliverable_id: str
    registration_event_id: str
    path: RepositoryPath
    raw_digest: str
    canonical_digest: str
    research_snapshot: SourceSnapshot
    plan_digest: str
    policy_digest: str
    command: CommandResult


@dataclass(frozen=True, slots=True)
class DeliverableCheck:
    check_id: str
    command: str


@dataclass(frozen=True, slots=True)
class ValidationReceipt:
    registration: DeliverableRef
    binding: str
    generation: int
    validation_event_id: str
    receipt: DeliverableValidationReceipt
    reference: DeliverableValidationRef
    command: CommandResult


class DeliverableOperationError(ValueError):
    def __init__(self, command: CommandResult):
        self.command = command
        super().__init__(
            command.evidence[0] if command.evidence else command.local.value
        )


def _deny(reason: str, local: LocalOutcome = LocalOutcome.REFUSED):
    raise DeliverableOperationError(
        CommandResult(operation_id=uuid4().hex, local=local, evidence=(reason,))
    )


def _typed_errors(producer):
    @wraps(producer)
    def run(*args, **kwargs):
        try:
            return producer(*args, **kwargs)
        except DeliverableOperationError:
            raise
        except ReplayConflict as error:
            _deny(str(error), LocalOutcome.CONFLICT)
        except (NotRegularFile, UnicodeError, BindingConflict) as error:
            _deny(str(error))
        except (AuthorityUnavailable, OSError, GitCommandError) as error:
            _deny(str(error), LocalOutcome.UNAVAILABLE)
        except ValueError as error:
            _deny(str(error))

    return run


@dataclass(frozen=True, slots=True)
class _View:
    installation: Installation
    binding: Binding
    checked: PolicyPreflight
    snapshot: Snapshot
    raw: bytes
    state: StoryState
    attempt: AttemptRecord
    source: SourceSnapshot
    plan_digest: str
    checks: tuple[DeliverableCheck, ...]
    reads: tuple[ReadExpectation, ...]

    @property
    def policy(self):
        return self.checked.policy.source.digest


def _observe(installation, binding, checked, snapshot, raw=None):
    repo = installation.repository
    if (
        checked.outcome != LocalOutcome.COMPLETED
        or checked.policy is None
        or checked.views.planning.observed_commit != snapshot.revision
    ):
        _deny(
            "Current deliverable planning authority is unavailable.",
            LocalOutcome.UNAVAILABLE,
        )
    if not isinstance(binding.scope, StoryRef):
        _deny("The current Spike story holder is required.")
    current = Workspace(installation).require(
        binding.scope, binding.identity, binding.generation, binding.session
    )
    if current != binding:
        _deny("The current Spike binding changed.")
    path = story_event_path(binding.scope.story)
    if raw is None:
        raw = repo.read_blobs(snapshot.tree, (path,))[path]
    if not raw:
        _deny("The Spike history is unavailable.", LocalOutcome.UNAVAILABLE)
    state = fold(raw.splitlines(keepends=True), core_reducers())
    attempt = current_attempt(state)
    life = state.domains["lifecycle"]
    if (
        life.kind != "spike"
        or attempt is None
        or attempt.closed
        or attempt.started.provisional
        or attempt.clock_mode != "active"
        or attempt.source is None
        or attempt.plan_generation is None
        or not qualify_deliverable_holder(
            state,
            binding,
            authority_store=installation.store.store_uuid,
            authority_ref=repo.ref,
        )
        or expansion_child(state, attempt.started.attempt) is not None
    ):
        _deny(
            "The exact open Spike attempt, holder and resolved expansion are required."
        )
    target = life.delivery_target
    if (
        target is None
        or target.repository != installation.code_repository
        or not target.ref.startswith("refs/heads/")
        or target.ref == repo.ref
    ):
        _deny("The exact archival target is unavailable.", LocalOutcome.UNAVAILABLE)
    repo.validate_ref_name(target.ref)
    source = observe_deliverable_source(installation, attempt.source, checked=checked)
    plan = life.accepted_documents.get("plan")
    if plan is None or plan.plan_generation != attempt.plan_generation:
        _deny(
            "The current accepted Spike Plan is unavailable.", LocalOutcome.UNAVAILABLE
        )
    if not repo.has_regular_blob(snapshot.tree, plan.path):
        _deny(
            "The accepted Spike Plan is not a regular planning blob.",
            LocalOutcome.UNAVAILABLE,
        )
    plan_raw = repo.read_blobs(snapshot.tree, (plan.path,))[plan.path]
    header, _ = pin_accepted_document(state.story_id, plan, plan_raw)
    if header.get("source") != f"deliverable:{source.commit}:{source.tree}":
        _deny("The accepted Spike Plan has a different research source.")
    pin = dict(
        expected_plan_digest=plan.canonical_digest,
        policy_digest=checked.policy.source.digest,
    )
    _, plan_read = pin_deliverable_format(state.story_id, plan, plan_raw, **pin)
    checks, _ = pin_deliverable_checks(state.story_id, plan, plan_raw, **pin)
    return _View(
        installation,
        binding,
        checked,
        snapshot,
        raw,
        state,
        attempt,
        source,
        plan.canonical_digest,
        tuple(DeliverableCheck(check.check_id, check.command) for check in checks),
        (ReadExpectation(path=path, digest=digest(raw)), plan_read),
    )


def _load(installation, binding, ports):
    checked = preflight_policy(installation, ports=ports)
    repo = installation.repository
    return _observe(installation, binding, checked, repo.tip())


def _local_artifact(view, path):
    if not allows_authored(view.binding.scope, path) or path not in {
        item.path for item in view.binding.paths
    }:
        _deny("The artifact is outside the authored binding.")
    if (
        view.checks
        and view.installation.repository.read_blobs(view.source.tree, (path,))[path]
        is not None
    ):
        _deny("A managed artifact must be an extra input to the pinned research tree.")
    content, _ = read_stable_workspace(Path(view.binding.worktree), path)
    return content


def _registration_id(view, path, checksum):
    anchor = view.installation.store
    return sha256(
        rfc8785.dumps(
            [
                anchor.store_uuid,
                anchor.planning_ref,
                view.state.story_id,
                view.attempt.started.attempt,
                view.source.commit,
                view.source.tree,
                path,
                checksum,
                checksum,
            ]
        )
    ).hexdigest()


def _retained(view, *, required=True):
    life = view.state.domains["lifecycle"]
    evidence = view.state.domains["evidence"]
    records = tuple(
        item
        for item in life.deliverables.values()
        if item.attempt == view.attempt.started.attempt
    )
    if not records and not required:
        return None
    if len(records) != 1:
        _deny(
            "A unique current deliverable registration is required.",
            LocalOutcome.UNAVAILABLE,
        )
    (record,) = records
    ids = evidence.deliverable_registration_events.get(record.deliverable_id, ())
    if (
        len(ids) != 1
        or record.canonical_digest is None
        or record.source_snapshot != view.source.commit
    ):
        _deny(
            "The retained registration does not cover the exact artifact.",
            LocalOutcome.UNAVAILABLE,
        )
    repo = view.installation.repository
    data = repo.read_blobs(view.snapshot.tree, (record.path,))[record.path]
    if (
        not repo.has_regular_blob(view.snapshot.tree, record.path)
        or digest(data) != record.raw_digest
        or digest(data) != record.canonical_digest
    ):
        _deny(
            "The retained artifact bytes differ from registration.",
            LocalOutcome.CONFLICT,
        )
    local = _local_artifact(view, record.path)
    if local != data:
        _deny(
            "The live artifact differs from the immutable registration.",
            LocalOutcome.CONFLICT,
        )
    events = (validate_envelope(line) for line in view.raw.splitlines())
    event = next(event for event in events if event.id == ids[0])
    return record, event, local


def _result(view, event, command=None):
    if command is None:
        command = CommandResult(
            operation_id=event.operation_id, local=LocalOutcome.COMPLETED
        )
    return command.model_copy(
        update={
            "publication": (
                PublicationOutcome.VERIFIED
                if view.installation.store.planning_remote is not None
                else PublicationOutcome.NOT_APPLICABLE
            )
        }
    )


def _ref(view, record, event, command=None):
    anchor = view.installation.store
    return DeliverableRef(
        anchor.store_uuid,
        anchor.planning_ref,
        view.state.story_id,
        record.attempt,
        record.deliverable_id,
        event.id,
        record.path,
        record.raw_digest,
        record.canonical_digest,
        view.source,
        view.plan_digest,
        view.policy,
        _result(view, event, command),
    )


def _same_ref(left, right):
    return replace(left, command=right.command) == right


def _auth(view, verify, operation):
    def authorize(owner, change):
        if (owner, change) != (operation.owner, operation.change):
            return WriteAuthorization(allowed=False, origin=AuthorityOrigin.REGISTERED)
        try:
            current = _observe(
                view.installation, view.binding, view.checked, view.snapshot
            )
            verify(current)
        except (OSError, ValueError, GitCommandError) as error:
            return WriteAuthorization(
                allowed=False, origin=AuthorityOrigin.REGISTERED, reason=str(error)
            )
        return WriteAuthorization(allowed=True, origin=AuthorityOrigin.REGISTERED)

    return authorize


def _publish(
    view, ports, label, event_type, payload, write, preimage, verify, *, artifact=None
):
    identity = uuid4().hex
    owner = OperationOwner(
        actor=EventActor(kind="tool", harness="aitm-cli", session=view.binding.session),
        binding=view.binding.identity,
        generation=view.binding.generation,
    )
    context = EventContext(identity, owner, datetime.now(UTC).isoformat(), view.policy)
    append = _append(context, view.state, view.raw, [(event_type, payload, label)])
    kind = f"deliverable.{label}"
    reads = (
        (*view.reads, preimage)
        if artifact is None
        else (*view.reads, preimage, artifact)
    )
    operation = Operation(
        operation_id=identity,
        owner=owner,
        policy_digest=view.policy,
        category=OperationCategory.NORMAL,
        intent=FinalizationIntent(
            kind=kind, version=1, payload=append.records[0], related_preconditions=reads
        ),
        change=RelatedWriteSet(read_set=reads, writes=(write,), events=(append,)),
    )

    def transact(pinned):
        with Workspace(pinned.installation).lock():
            return mutate(
                pinned.installation,
                operation,
                pinned.snapshot,
                ports=replace(
                    ports, write_authorization=_auth(pinned, verify, operation)
                ),
                categories={(kind, 1): OperationCategory.NORMAL},
            ).command

    result = transact(view)
    if (
        result.local == LocalOutcome.CONFLICT
        and result.publication != PublicationOutcome.PENDING
        and result.recovery is None
    ):
        latest = _load(view.installation, view.binding, ports)
        if latest.snapshot != view.snapshot and latest.policy == view.policy:
            blobs = latest.installation.repository.read_blobs(
                latest.snapshot.tree, tuple(read.path for read in reads)
            )
            if all(digest(blobs[read.path]) == read.digest for read in reads):
                result = transact(latest)
    _require_completed(result)
    return result


def _require_completed(result):
    if (
        result.local != LocalOutcome.COMPLETED
        or result.publication == PublicationOutcome.PENDING
    ):
        raise DeliverableOperationError(result)


def _confirm_replay(view, event, ports, label, verify):
    if view.installation.store.planning_remote is None:
        return
    shared = view.checked.views.shared
    if (
        shared is None
        or shared.status != ContinuityStatus.VERIFIED
        or shared.valid_tip is None
    ):
        raise DeliverableOperationError(
            CommandResult(
                operation_id=event.operation_id,
                local=LocalOutcome.COMPLETED,
                publication=PublicationOutcome.PENDING,
                pending=("publication",),
                evidence=(
                    "A current verified shared deliverable publication is unavailable.",
                ),
            )
        )
    if shared.valid_tip == view.snapshot.revision:
        return
    kind = f"deliverable.{label}"
    categories = {(kind, 1): OperationCategory.NORMAL}
    publisher = Publisher(view.installation, ports, categories)
    operation = publisher.request(event.operation_id)
    publisher = Publisher(
        view.installation,
        replace(ports, write_authorization=_auth(view, verify, operation)),
        categories,
    )
    with Workspace(view.installation).lock():
        verify(_observe(view.installation, view.binding, view.checked, view.snapshot))
        result = publisher.publish(event.operation_id)
    if result.status != PublicationStatus.PUBLISHED:
        raise DeliverableOperationError(
            CommandResult(
                operation_id=event.operation_id,
                local=(
                    LocalOutcome.CONFLICT
                    if result.status == PublicationStatus.CONFLICT
                    else LocalOutcome.COMPLETED
                ),
                publication=PublicationOutcome.PENDING,
                recovery=result.recovery_ref,
                pending=("publication",),
                evidence=(
                    result.reason or "Exact deliverable publication is pending.",
                ),
            )
        )


@_typed_errors
def register_deliverable(
    binding: Binding,
    path: RepositoryPath,
    *,
    installation: Installation,
    ports: ServicePorts = ServicePorts(),
) -> DeliverableRef:
    view = _load(installation, binding, ports)
    if view.state.domains["lifecycle"].workflow_state.state_id != "dev":
        _deny("Deliverable registration requires Develop.")
    content = _local_artifact(view, path)
    checksum = sha256(content).hexdigest()
    repo = installation.repository
    old = repo.read_blobs(view.snapshot.tree, (path,))[path]

    def verify(current):
        if _local_artifact(current, path) != content:
            _deny(
                "The live deliverable changed before registration.",
                LocalOutcome.CONFLICT,
            )

    if (existing := _retained(view, required=False)) is not None:
        record, event, _ = existing
        if record.path != path or record.raw_digest != checksum:
            _deny(
                "The current attempt already has an immutable registration.",
                LocalOutcome.CONFLICT,
            )
        _confirm_replay(view, event, ports, "add", verify)
        return _ref(view, record, event)
    if old is not None and (
        old != content or not repo.has_regular_blob(view.snapshot.tree, path)
    ):
        _deny(
            "The authored path already has different planning bytes.",
            LocalOutcome.CONFLICT,
        )

    def verify_registration(current):
        verify(current)
        verify_prototype(
            Path(current.binding.worktree),
            current.state.story_id,
            content,
            current.source.commit,
        )

    proposed = Deliverable(
        prototype_sha256=verify_prototype(
            Path(binding.worktree), view.state.story_id, content, view.source.commit
        ),
        deliverable_id=_registration_id(view, path, checksum),
        path=path,
        raw_digest=checksum,
        canonical_digest=checksum,
        attempt=view.attempt.started.attempt,
        source_snapshot=view.source.commit,
    )
    result = _publish(
        view,
        ports,
        "add",
        "core.deliverable.added",
        proposed,
        BlobWrite(path=path, content=content),
        ReadExpectation(path=path, digest=digest(old)),
        verify_registration,
    )
    checked = _load(installation, binding, ports)
    record, event, _ = _retained(checked)
    if record != proposed or event.operation_id != result.operation_id:
        _deny("The exact registration was not retained.", LocalOutcome.UNAVAILABLE)
    return _ref(checked, record, event, result)


@_typed_errors
def validation_inputs(
    binding: Binding, *, installation: Installation, ports: ServicePorts
):
    view = _load(installation, binding, ports)
    record, event, _ = _retained(view)
    return _ref(view, record, event), view.checks


def _subject(view, ref, check):
    return DeliverableVerificationSubject(
        story=ref.story,
        attempt=ref.attempt,
        binding=view.binding.identity,
        generation=view.binding.generation,
        source=view.source,
        pin=DeliverableCapturePin(
            deliverable_id=ref.deliverable_id,
            path=ref.path,
            raw_digest=ref.raw_digest,
            plan_digest=ref.plan_digest,
        ),
        check_id=check.check_id,
        command=check.command,
    )


def _authenticated(view, subject, proof):
    return (
        read_deliverable_verification_receipt(
            view.installation,
            snapshot=view.snapshot,
            subject=subject,
            policy_digest=view.policy,
            proof=proof,
        )
        is not None
    )


def _run_check(view, subject, ports, retry):
    _, spend = current_check(view.installation, view.snapshot, subject, view.policy)
    if spend.effective is not None:
        proof = spend.effective.receipt_proof
        if not _authenticated(view, subject, proof):
            _deny(
                "The current managed proof is inaccessible or changed.",
                LocalOutcome.UNAVAILABLE,
            )
        return proof
    spend.next_ordinal(retry=retry)
    request = DeliverableExecutionRequest(subject=subject, session=view.binding.session)
    _require_completed(
        prepare_deliverable_verification(view.installation, request, ports=ports)
    )
    result = run_deliverable_verification(
        view.installation, request, retry=retry, ports=ports
    )
    _require_completed(result.command)
    if result.proof is None:
        raise DeliverableOperationError(
            result.command.model_copy(update={"local": LocalOutcome.REFUSED})
        )
    return result.proof


def _validation_result(view, ref, command=None):
    basis = qualify_deliverable_review(
        view.installation,
        view.snapshot,
        view.state,
        view.binding,
        view.checked,
        view.raw,
    )
    qualified = basis.qualification
    reference = qualified.validation_receipt
    data = view.installation.repository.read_blobs(
        view.snapshot.tree, (reference.path,)
    )[reference.path]
    receipt = decode_deliverable_validation_receipt(ref.story, reference, data)
    event = next(
        row.envelope
        for row in view.state.domains["evidence"].facts["core.deliverable.validated"]
        if row.envelope.id == qualified.validation_event_id
    )
    return ValidationReceipt(
        ref,
        view.binding.identity,
        view.binding.generation,
        event.id,
        receipt,
        reference,
        _result(view, event, command),
    )


@_typed_errors
def validate_deliverable(
    ref: DeliverableRef,
    checks: tuple[DeliverableCheck, ...],
    *,
    installation: Installation,
    binding: Binding,
    retry: bool = False,
    ports: ServicePorts = ServicePorts(),
) -> ValidationReceipt:
    def approved(view):
        life = view.state.domains["lifecycle"]
        state_id = life.workflow_state.state_id
        profile = load_profile(view.checked.policy)
        if state_id != "test" and not (
            state_id == "dev"
            and not any(state.id == "test" for state in profile.states)
            and any(
                edge.source == "dev" and edge.target == "review"
                for edge in profile.ordinary_edges
            )
        ):
            _deny("The current workflow phase is unavailable for validation.")
        record, event, content = _retained(view)
        if not _same_ref(ref, _ref(view, record, event)) or checks != view.checks:
            _deny(
                "The validation request differs from the current artifact or accepted checks."
            )
        verify_disposal(
            Path(view.binding.worktree),
            view.state.story_id,
            content,
            view.source.commit,
            record.prototype_sha256,
        )

    view = _load(installation, binding, ports)
    approved(view)
    _, registration_event, _ = _retained(view)
    _confirm_replay(view, registration_event, ports, "add", approved)
    proofs = []
    for check in checks:
        subject = _subject(view, ref, check)
        proofs.append(
            DeliverableValidationCheck(
                check_id=check.check_id, proof=_run_check(view, subject, ports, retry)
            )
        )
        view = _load(installation, binding, ports)
        approved(view)
    receipt = DeliverableValidationReceipt(
        story=ref.story,
        attempt=ref.attempt,
        generation=binding.generation,
        binding=binding.identity,
        policy_digest=ref.policy_digest,
        plan_digest=ref.plan_digest,
        registration_event_id=ref.registration_event_id,
        deliverable_id=ref.deliverable_id,
        research_snapshot=ref.research_snapshot,
        path=ref.path,
        raw_digest=ref.raw_digest,
        canonical_digest=ref.canonical_digest,
        format_kind="utf8-text",
        format_result="pass",
        checks=tuple(proofs),
    )
    reference = receipt.reference

    def verify(current):
        approved(current)
        for check, proof in zip(checks, proofs, strict=True):
            if not _authenticated(current, _subject(current, ref, check), proof.proof):
                _deny(
                    "The current managed proof changed before publication.",
                    LocalOutcome.UNAVAILABLE,
                )

    latest = next(
        (
            row
            for row in reversed(
                view.state.domains["evidence"].facts.get(
                    "core.deliverable.validated", ()
                )
            )
            if (row.payload.attempt, row.payload.generation, row.payload.deliverable_id)
            == (ref.attempt, binding.generation, ref.deliverable_id)
        ),
        None,
    )
    if latest is not None and latest.payload.validation_receipt == reference:
        verify(view)
        _confirm_replay(view, latest.envelope, ports, "validate", verify)
        return _validation_result(_load(installation, binding, ports), ref)
    old = installation.repository.read_blobs(view.snapshot.tree, (reference.path,))[
        reference.path
    ]
    if old is not None:
        _deny(
            "The validation receipt path already contains retained bytes.",
            LocalOutcome.CONFLICT,
        )
    verify(view)
    result = _publish(
        view,
        ports,
        "validate",
        "core.deliverable.validated",
        DeliverableValidated(
            attempt=ref.attempt,
            generation=binding.generation,
            deliverable_id=ref.deliverable_id,
            deliverable_digest=ref.canonical_digest,
            input_baseline=ref.research_snapshot.commit,
            check_policy=ref.policy_digest,
            result="pass",
            proof_refs=tuple(proof.proof for proof in proofs) or ("format:utf8-text",),
            validation_receipt=reference,
        ),
        BlobWrite(path=reference.path, content=receipt.content),
        ReadExpectation(path=reference.path, digest=None),
        verify,
        artifact=ReadExpectation(path=ref.path, digest=ref.raw_digest),
    )
    return _validation_result(_load(installation, binding, ports), ref, result)


def evaluate_registration_guard(call: GuardCall, installation, binding, checked):
    if (
        call.identifier != SPIKE_REGISTRATION
        or call.story.kind != "spike"
        or (call.phase, call.edge.kind, call.edge.source, call.edge.target)
        != ("onExit", "normal", "dev", "test")
        or binding is None
    ):
        return GuardDecision(
            "unavailable", "deliverable-registration-guard-unavailable"
        )
    try:
        view = _observe(installation, binding, checked, call.snapshot)
        record, _, _ = _retained(view)
    except DeliverableOperationError as error:
        status = (
            "unavailable"
            if error.command.local == LocalOutcome.UNAVAILABLE
            else "blocked"
        )
        return GuardDecision(status, "deliverable-registration-unqualified", str(error))
    except (OSError, ValueError, GitCommandError) as error:
        return GuardDecision(
            "unavailable", "deliverable-registration-unavailable", str(error)
        )
    return GuardDecision(
        "pass",
        "deliverable-registration-current",
        reads=(
            *view.reads,
            ReadExpectation(path=record.path, digest=record.raw_digest),
        ),
    )


def check_registration_fence(installation, snapshot, binding, checked, raw, guards):
    if any(
        isinstance(guard, GuardEvaluated)
        and guard.ok
        and guard.guard == SPIKE_REGISTRATION
        for guard in guards
    ):
        _retained(_observe(installation, binding, checked, snapshot, raw))

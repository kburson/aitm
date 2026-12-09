"""Qualify managed verification for the one exact evidence recovery holder."""

from dataclasses import dataclass
from hashlib import sha256
from json import dumps
from typing import TYPE_CHECKING, Literal

import rfc8785

from aitm_core.events import core_reducers, fold
from aitm_core.models.attempts import BindingPurpose
from aitm_core.models.events import validate_envelope
from aitm_core.models.evidence import EvidenceSessionStarted
from aitm_core.models.operations import (
    BlobWrite,
    EventAppend,
    FinalizationIntent,
    Operation,
    OperationCategory,
    OperationOwner,
    ReadExpectation,
    RelatedWriteSet,
    story_event_path,
)
from aitm_core.models.verification import RecoveryCapture
from aitm_core.rules.trips import current_attempt
from aitm_core.store.workspace import BindingConflict, Workspace

if TYPE_CHECKING:
    from aitm_core.models.attempts import ExecutionRecorded
    from aitm_core.models.events import EventEnvelope
    from aitm_core.recovery_binding import EvidenceHolderBasis
    from aitm_core.recovery_terminal import RecoveryWorkPin, TerminalCheckpoint
    from aitm_core.verification.receipts import VerificationReceipt

RECOVERY_EFFECT = "core.verification.recovery-effective"


def _story(installation, snapshot, binding):
    repo = installation.repository
    path = story_event_path(binding.scope.story)
    raw = repo.read_blobs(snapshot.tree, (path,))[path]
    if not raw or not repo.has_regular_blob(snapshot.tree, path):
        raise BindingConflict("The exact recovery story is unavailable.")
    return raw, fold(raw.splitlines(keepends=True), core_reducers())


def _plan(installation, snapshot, raw, state):
    from aitm_core.recovery_terminal import _plan_pin

    life = state.domains["lifecycle"]
    active = current_attempt(state)
    return _plan_pin(installation.repository, snapshot.tree, life, active, raw)


def require_recovery_holder(
    installation, checked, snapshot, binding, *, capability="managed-verification"
):
    """Require authoritative custody and the still-selected original Plan."""
    from aitm_core.recovery import RecoveryHold
    from aitm_core.recovery_binding import read_evidence_holder

    raw, state = _story(installation, snapshot, binding)
    if checked.policy is None or checked.policy.config.test.selection is not None:
        raise BindingConflict(
            "Recovery requires the configured baseline verification command."
        )
    holder = read_evidence_holder(
        installation,
        checked=checked,
        snapshot=snapshot,
        state=state,
        binding=binding,
        capability=capability,
    )
    if isinstance(holder, RecoveryHold):
        raise holder
    if (
        holder.mode != "rerun"
        or _plan(installation, snapshot, raw, state) != holder.work_pin.plan
    ):
        raise BindingConflict(
            "Recovery requires the exact rerun holder and accepted Plan."
        )
    return holder


def capture_pin(holder):
    return RecoveryCapture(
        authority=holder.authority.authority_id,
        holder_event=holder.holder_event,
        work_ref=holder.work_pin.implementation_ref,
        plan_digest=holder.work_pin.plan.raw_digest,
    )


def recovery_material(installation, binding, policy):
    """Read actual live Git material for capture rechecks, without refreshing."""
    repo = installation.repository
    snapshot = repo.tip()
    raw, state = _story(installation, snapshot, binding)
    active = current_attempt(state)
    authority = active.recovery if active else None
    origin = authority.origin if authority is not None else None
    if (
        origin is None
        or not active.recovery_bound
        or active.closed
        or active.clock_mode not in {"active", "review-stopped"}
        or (active.binding, active.generation) != (binding.identity, binding.generation)
        or (authority.authority_id, authority.source)
        != (binding.recovery_authority, binding.source)
        or binding.purpose != BindingPurpose.EVIDENCE
        or Workspace(installation).require(
            binding.scope, binding.identity, binding.generation, binding.session
        )
        != binding
        or repo.require_direct_ref(origin.work_ref) != origin.work.commit
        or repo.read_tree(origin.work.commit).tree != origin.work.tree
        or repo.require_direct_ref(installation.store.code_default_ref)
        != policy.revision
        or (policy.source.digest, policy.workflow.digest)
        != (origin.policy_digest, origin.workflow_digest)
        or policy.config.test.inputs
        or policy.config.test.selection is not None
    ):
        raise BindingConflict("The exact recovery source or holder changed.")
    plan = _plan(installation, snapshot, raw, state)
    if plan is None or plan.raw_digest != origin.plan_digest:
        raise BindingConflict("The exact recovery Plan changed.")
    matched = [
        row
        for line in raw.splitlines(keepends=True)
        if (row := validate_envelope(line)).type == "core.session.started"
        and row.operation_id == binding.identity
    ]
    if len(matched) != 1:
        raise BindingConflict("The recovery holder event is unavailable.")
    (row,) = matched
    holder = EvidenceSessionStarted.model_validate_json(dumps(row.data))
    if holder.consumption is None or holder.consumption.mode != "rerun":
        raise BindingConflict("The recovery holder lacks rerun mode.")
    return origin.work, RecoveryCapture(
        authority=authority.authority_id,
        holder_event=row.id,
        work_ref=origin.work_ref,
        plan_digest=origin.plan_digest,
    )


def _request_id(subject, attempt, session, policy, workflow) -> str:
    pin = subject.work_pin
    return (
        "recovery-verification:"
        + sha256(
            rfc8785.dumps(
                [
                    pin.authority_store,
                    pin.authority_ref,
                    subject.story,
                    attempt,
                    subject.authority_id,
                    subject.binding,
                    subject.generation,
                    session,
                    pin.work.model_dump(mode="json"),
                    policy,
                    workflow,
                    pin.plan.model_dump(mode="json"),
                ]
            )
        ).hexdigest()
    )


def request_id(holder) -> str:
    origin = holder.authority.origin
    return _request_id(
        RecoveryVerificationSubject.from_holder(holder),
        holder.binding.attempt,
        holder.binding.session,
        origin.policy_digest,
        origin.workflow_digest,
    )


def recovery_launch_spent(request, attempt) -> bool:
    return any(
        (last := history[-1]).generation == request.generation
        and last.recovery_authority_id == request.recovery_authority_id
        and (last.execution_id != request.execution_id or last.phase != "admitted")
        for history in attempt.executions.values()
    )


def _read_artifacts(installation, execution, *, story, policy, command):
    from re import fullmatch

    from aitm_core.setup.journal import state_directory
    from aitm_core.store.gate import _state_record_bytes
    from aitm_core.store.workspace import read_stable_workspace
    from aitm_core.verification.deliverable_receipts import _launch_matches
    from aitm_core.verification.receipts import (
        VerificationReceipt,
        qualified_capture_bytes,
    )

    identity = execution.execution_id
    if fullmatch(r"[0-9a-f]{64}", identity) is None:
        raise ValueError("The recovery execution identity is invalid.")
    root = state_directory(installation.repository) / "verification" / "runs"
    content = {
        name: read_stable_workspace(root, f"{identity}/{name}")[0]
        for name in ("receipt.json", "manifest.json", "stdout.log", "stderr.log")
    }
    receipt = VerificationReceipt.model_validate_json(content["receipt.json"])
    if (
        content["receipt.json"]
        != _state_record_bytes(receipt.model_dump(mode="json", by_alias=True))
        or qualified_capture_bytes(
            receipt, content["manifest.json"], execution, story=story, policy=policy
        )
        is None
        or not _launch_matches(receipt, command)
        or receipt.stdout_sha256 != sha256(content["stdout.log"]).hexdigest()
        or receipt.stderr_sha256 != sha256(content["stderr.log"]).hexdigest()
    ):
        raise ValueError("The retained recovery verification artifacts differ.")
    return receipt, content


def record_recovery_effect(service, admission, executed):
    """Mint an effect only from a positively observed effective native dispatch."""
    from aitm_core.models.evidence import RecoveryVerificationEffective

    observed = executed.observed
    if (
        not executed.effective
        or observed is None
        or (observed.phase, observed.outcome) != ("finished", "passed")
        or not service._published(executed.command)
    ):
        return None
    request = admission.request
    with service.workspace.lock():
        view = service._view(request)

        def observe():
            holder = service._check_recovery(request, view)
            history = service._history(view, request)
            if (
                not history
                or history[-1] != observed
                or any(
                    prior[0].generation == request.generation
                    and prior[0].recovery_authority_id == request.recovery_authority_id
                    for identity, prior in view.attempt.executions.items()
                    if identity != request.execution_id
                )
                or service._receipt(view, request, history[0]) != admission
                or observed.admission_commit != admission.admission_commit
            ):
                raise BindingConflict("The exact completed recovery admission changed.")
            receipt, artifacts = _read_artifacts(
                service.installation,
                observed,
                story=request.story,
                policy=view.policy,
                command=view.checked.policy.config.test.command,
            )
            if receipt.request != request:
                raise BindingConflict("The recovery receipt uses a different request.")
            return holder, artifacts

        pinned = observe()
        holder, _ = pinned
        marker = RecoveryVerificationEffective(
            attempt=request.attempt,
            generation=request.generation,
            binding=request.binding,
            authority_id=holder.authority.authority_id,
            close_event=holder.opened.checkpoint.closure.id,
            reopen_event=holder.opened.event.id,
            holder_event=holder.holder_event,
            execution_id=observed.execution_id,
            request_id=observed.request_id,
            admission_commit=observed.admission_commit,
            capture_manifest=request.candidate.capture_manifest,
            receipt_proof=observed.proof,
            policy_digest=view.policy,
            workflow_digest=holder.opened.checkpoint.receipt.workflow.revision,
        )

        def confirm():
            if observe() != pinned:
                raise BindingConflict("The exact effective recovery proof changed.")

        path = story_event_path(request.story)
        operation = service._build(
            view,
            request,
            RECOVERY_EFFECT,
            marker,
            proof_reads=tuple(read for read in holder.reads if read.path != path),
        )
        command = service._commit(view, operation, confirm=confirm).command
        if not service._published(command):
            return command
        retained = service._view(request)
        raw = retained.graph.logs[path]
        matches = [
            event
            for line in raw.splitlines(keepends=True)
            if (event := validate_envelope(line)).operation_id == operation.operation_id
        ]
        if len(matches) != 1 or matches[0].type != RECOVERY_EFFECT:
            raise BindingConflict(
                "The effective recovery operation lacks exact readback."
            )
        from aitm_core.recovery import _authenticate_operation, _origin

        record, before, after, _ = _origin(
            service.installation,
            retained.snapshot,
            request.story,
            operation.operation_id,
        )
        _authenticate_operation(operation, record, before, after, raw)
        return command


@dataclass(frozen=True, slots=True)
class RecoveryVerificationSubject:
    story: int
    authority_id: str
    close_event: str
    reopen_event: str
    holder_event: str
    generation: int
    binding: str
    work_pin: "RecoveryWorkPin"

    @classmethod
    def from_holder(cls, holder: "EvidenceHolderBasis"):
        return cls(
            holder.binding.scope.story,
            holder.authority.authority_id,
            holder.opened.checkpoint.closure.id,
            holder.opened.event.id,
            holder.holder_event,
            holder.binding.generation,
            holder.binding.identity,
            holder.work_pin,
        )


@dataclass(frozen=True, slots=True)
class RecoveryEffectHold:
    code: Literal[
        "proof-unavailable",
        "proof-conflict",
        "newer-execution-holds",
        "publication-pending",
        "live-authority-refused",
    ]


@dataclass(frozen=True, slots=True)
class RecoveryVerificationEffect:
    subject: RecoveryVerificationSubject
    checkpoint: "TerminalCheckpoint"
    reopened: "EventEnvelope"
    holder: "EventEnvelope"
    execution: "ExecutionRecorded"
    receipt: "VerificationReceipt"
    marker: "EventEnvelope"
    raw_manifest: bytes
    artifact_digests: tuple[tuple[str, str], ...]
    reads: tuple[ReadExpectation, ...]


@dataclass(frozen=True, slots=True)
class CurrentRecoveryVerificationEffect:
    effect: RecoveryVerificationEffect
    holder: "EvidenceHolderBasis"
    reads: tuple[ReadExpectation, ...]


def _events(raw):
    return tuple(validate_envelope(line) for line in raw.splitlines(keepends=True))


def _operation_row(rows, event_id):
    matches = [row for row in rows if row.id == event_id]
    if not matches:
        raise FileNotFoundError(event_id)
    (event,) = matches
    return event


def _original_policy(installation, pin):
    from tomllib import loads

    from aitm_core.config import (
        CONFIG_PATH,
        CommittedFile,
        PolicySnapshot,
        _proposed_routing,
    )
    from aitm_core.models.config import CommittedConfig
    from aitm_core.recovery_terminal import _regular

    repo, snapshot = installation.repository, pin.policy_snapshot
    if repo.read_tree(snapshot.commit).tree != snapshot.tree:
        raise ValueError("The original recovery policy tree changed.")
    config = CommittedFile(CONFIG_PATH, _regular(repo, snapshot.tree, CONFIG_PATH))
    model = CommittedConfig.model_validate(loads(config.content.decode()))
    workflow = CommittedFile(
        model.workflow.file, _regular(repo, snapshot.tree, model.workflow.file)
    )
    return PolicySnapshot(
        snapshot.commit,
        snapshot.tree,
        config,
        workflow,
        model,
        installation.routing,
        _proposed_routing(installation, model),
    )


def _retained_operation(
    event,
    owner,
    kind,
    payload,
    reads,
    batch,
    *,
    category=OperationCategory.NORMAL,
    writes=(),
):
    return Operation(
        operation_id=event.operation_id,
        owner=owner,
        policy_digest=event.policy_digest,
        category=category,
        intent=FinalizationIntent(
            kind=kind,
            version=1,
            payload=payload,
            related_preconditions=reads,
        ),
        change=RelatedWriteSet(
            read_set=reads,
            writes=writes,
            events=(
                EventAppend(
                    story=event.story,
                    records=tuple(
                        item.raw_record.removesuffix(b"\n") for item in batch
                    ),
                ),
            ),
        ),
    )


def _original_checkpoint(installation, snapshot, raw, close, subject, policy):
    from types import SimpleNamespace

    from aitm_core.recovery import _authenticate_operation
    from aitm_core.recovery_terminal import (
        TerminalCheckpoint,
        _origin_batch,
        _plan_pin,
        _read,
        _regular,
        _verify_code_pin,
        _verify_terminal_batch,
        terminal_close_reads,
    )
    from aitm_core.signoff import CloseReceipt, _close_path
    from aitm_core.store.git_backend import _record_path

    repo, story, pin = installation.repository, subject.story, subject.work_pin
    path, record_path = (
        _close_path(story, close.operation_id),
        _record_path(close.operation_id),
    )
    receipt_raw = _regular(repo, snapshot.tree, path)
    receipt = CloseReceipt.model_validate_json(receipt_raw)
    if (receipt.operation, receipt.story, receipt.recovery_work, receipt.content) != (
        close.operation_id,
        story,
        pin,
        receipt_raw,
    ):
        raise ValueError("The original recovery close differs.")
    _verify_code_pin(installation, pin, receipt, SimpleNamespace(policy=policy))
    origin, parent, before, batch, record, prior_retro = _origin_batch(
        installation,
        snapshot,
        story,
        raw,
        receipt,
        path,
        record_path,
    )
    state = fold(before.splitlines(keepends=True), core_reducers())
    plan = _plan_pin(
        repo, parent.tree, state.domains["lifecycle"], current_attempt(state), before
    )
    holder, attempt = _verify_terminal_batch(state, batch, receipt, pin, plan)
    signed, outcome, terminal, closure, clock, ended = batch
    retro = _regular(repo, origin.tree, receipt.retro)
    if (
        closure != close
        or sha256(retro).hexdigest() != receipt.retro_digest
        or prior_retro not in (None, retro)
    ):
        raise ValueError("The original close queue or authored retrospective differs.")
    journal = story_event_path(story)
    reads = terminal_close_reads(
        journal, before, receipt.retro, prior_retro, path, pin.plan.read
    )
    writes = (BlobWrite(path=path, content=receipt_raw),)
    if prior_retro is None:
        writes += (BlobWrite(path=receipt.retro, content=retro),)
    operation = _retained_operation(
        signed,
        OperationOwner(
            actor=signed.actor, binding=pin.binding, generation=receipt.generation
        ),
        "closeout.signoff",
        receipt_raw,
        reads,
        batch,
        writes=writes,
    )
    _authenticate_operation(
        operation, record, before, _regular(repo, origin.tree, journal), raw
    )
    return TerminalCheckpoint(
        pin,
        receipt,
        sha256(receipt_raw).hexdigest(),
        path,
        origin,
        holder,
        signed,
        outcome,
        terminal,
        closure,
        clock,
        ended,
        attempt.allowance_millis,
        attempt.used_millis,
        tuple(
            _read(repo, snapshot.tree, name)
            for name in (journal, receipt.retro, path, pin.plan.path, record_path)
        ),
    )


def _original_custody(
    installation,
    snapshot,
    raw,
    prefix,
    subject,
    policy,
    *,
    expected_mode: Literal["rerun", "restore-stopped"] = "rerun",
):
    from types import SimpleNamespace

    from aitm_core.machine.obligations import HOSTED_DELIVERY
    from aitm_core.machine.profile import load_profile
    from aitm_core.models.attempts import AttemptReopened
    from aitm_core.recovery import (
        OpenRecovery,
        RecoveryView,
        _authenticate_operation,
        _origin,
        _reopen_operation,
        _scope,
    )
    from aitm_core.recovery_binding import _operation
    from aitm_core.recovery_terminal import TerminalRecoveryBasis
    from aitm_core.services import ServicePorts

    number = subject.story
    close, reopened, holder = (
        _operation_row(prefix, item)
        for item in (subject.close_event, subject.reopen_event, subject.holder_event)
    )
    if (close.type, reopened.type, holder.type) != (
        "core.attempt.closed",
        "core.attempt.reopened",
        "core.session.started",
    ) or not close.sequence < reopened.sequence < holder.sequence:
        raise ValueError("The historical recovery event order differs.")
    checkpoint = _original_checkpoint(
        installation, snapshot, raw, close, subject, policy
    )
    authority = AttemptReopened.model_validate_json(dumps(reopened.data)).authority
    started = EvidenceSessionStarted.model_validate_json(dumps(holder.data))
    if (
        authority.origin is None
        or authority
        != _scope(checkpoint, authority.origin.session, authority.origin.reason)
        or (authority.authority_id, started.authority_id)
        != (subject.authority_id, subject.authority_id)
        or (started.generation, started.binding, holder.operation_id)
        != (subject.generation, subject.binding, subject.binding)
        or (started.source, started.session, started.attempt)
        != (authority.source, authority.origin.session, authority.attempt)
        or expected_mode not in ("rerun", "restore-stopped")
        or started.needs_verification != (expected_mode == "rerun")
        or started.consumption is None
        or (started.consumption.mode, started.consumption.reopen_event)
        != (expected_mode, reopened.id)
    ):
        raise ValueError("The historical recovery scope differs.")

    def prior(raw_before, record):
        return RecoveryView(
            installation.repository.read_tree(record.base),
            SimpleNamespace(policy=policy),
            fold(raw_before.splitlines(keepends=True), core_reducers()),
            raw_before,
        )

    record, before, after, open_read = _origin(
        installation, snapshot, number, reopened.operation_id
    )
    edge = load_profile(policy).evidence_reopen_edge(HOSTED_DELIVERY)
    operation = _reopen_operation(
        prior(before, record),
        TerminalRecoveryBasis(checkpoint, edge),
        authority,
        reopened.ts,
        ServicePorts(),
    )
    _authenticate_operation(operation, record, before, after, raw)
    opened = OpenRecovery(authority, reopened, checkpoint, operation, open_read)
    record, before, after, holder_read = _origin(
        installation, snapshot, number, holder.operation_id
    )
    consumption_base = started.consumption.planning_base
    if (record.base, installation.repository.read_tree(record.base).tree) != (
        consumption_base.commit,
        consumption_base.tree,
    ):
        raise ValueError("The historical holder planning base differs.")
    operation = _operation(prior(before, record), opened, started, holder.ts)
    _authenticate_operation(operation, record, before, after, raw)
    return checkpoint, reopened, holder, started, authority, open_read, holder_read


def _proof_reads(story, raw, checkpoint, opened_read, holder_read, started):
    from aitm_core.recovery import _reads

    return _reads(
        story,
        raw,
        checkpoint.reads,
        (opened_read, holder_read),
        tuple(
            ReadExpectation(path=item.path, digest=item.digest)
            for item in started.consumption.proof_reads
        ),
    )


def _authenticate_execution(
    installation, snapshot, raw, request, execution_rows, proof_reads
):
    from aitm_core.models.attempts import ExecutionRecorded
    from aitm_core.recovery import _authenticate_operation, _origin

    phases = tuple(
        ExecutionRecorded.model_validate_json(dumps(row.data)) for row in execution_rows
    )
    if tuple(fact.phase for fact in phases) != (
        "prepared",
        "admitted",
        "started",
        "finished",
    ):
        raise ValueError(
            "The recovery execution lacks one exact admitted and spent claim."
        )
    prepared, admitted, started, finished = execution_rows
    if prepared.operation_id != admitted.operation_id:
        raise ValueError("Preparation and admission must have one transaction.")
    admission_commit = None
    for event, fact, intent, expected, related, category in (
        (
            admitted,
            phases[1],
            "core.execution.admit",
            (prepared, admitted),
            proof_reads,
            OperationCategory.NORMAL,
        ),
        (
            started,
            phases[2],
            "core.execution.start",
            (started,),
            proof_reads,
            OperationCategory.NORMAL,
        ),
        (
            finished,
            phases[3],
            "core.execution.observe",
            (finished,),
            (),
            OperationCategory.STOP_RECONCILIATION,
        ),
    ):
        record, before, after, _ = _origin(
            installation, snapshot, request.story, event.operation_id
        )
        changes = _events(after[len(before) :])
        if (
            changes[: len(expected)] != expected
            or any(
                row.type != "core.activity.recorded"
                or row.operation_id != event.operation_id
                for row in changes[len(expected) :]
            )
            or event.actor.session != request.session
        ):
            raise ValueError(
                "The retained execution transaction contains different facts."
            )
        reads = (
            ReadExpectation(
                path=story_event_path(request.story), digest=sha256(before).hexdigest()
            ),
            *related,
        )
        operation = _retained_operation(
            event,
            OperationOwner(
                actor=event.actor,
                binding=request.binding,
                generation=request.generation,
            ),
            intent,
            fact.model_dump_json().encode(),
            reads,
            changes,
            category=category,
        )
        _authenticate_operation(operation, record, before, after, raw)
        if intent == "core.execution.admit":
            admission_commit = installation.repository.record_origin(
                snapshot, record_path(event)
            ).revision
    if phases[-1].admission_commit != admission_commit:
        raise ValueError("The retained execution admission commit differs.")


def record_path(event):
    from aitm_core.store.git_backend import _record_path

    return _record_path(event.operation_id)


def _matching_marker(prefix, subject):
    matches = [
        row
        for row in prefix
        if row.type == RECOVERY_EFFECT
        and (
            row.data.get("authority_id"),
            row.data.get("generation"),
            row.data.get("binding"),
        )
        == (subject.authority_id, subject.generation, subject.binding)
    ]
    if not matches:
        return None
    (marker,) = matches
    return marker


def _read_effect(installation, snapshot, state, subject, cutoff):
    from aitm_core.models.attempts import AttemptState
    from aitm_core.models.evidence import RecoveryVerificationEffective
    from aitm_core.models.verification import (
        MANAGED_EXECUTOR,
        RECOVERY_ACTION,
        CaptureManifest,
    )
    from aitm_core.recovery import _authenticate_operation, _origin
    from aitm_core.recovery_terminal import _regular
    from aitm_core.verification.capture import _tracked, _tracked_files

    repo, store, pin = installation.repository, installation.store, subject.work_pin
    path = story_event_path(subject.story)
    if (
        state.story_id != subject.story
        or repo.ref != store.planning_ref
        or (pin.authority_store, pin.authority_ref, pin.repository)
        != (store.store_uuid, store.planning_ref, installation.code_repository)
        or repo.read_tree(snapshot.revision) != snapshot
    ):
        raise ValueError("The recovery proof belongs to another authority.")
    raw = _regular(repo, snapshot.tree, path)
    if fold(raw.splitlines(keepends=True), core_reducers()) != state:
        raise ValueError("The recovery story does not match its pinned snapshot.")
    prefix = tuple(event for event in _events(raw) if event.sequence < cutoff)
    marker = _matching_marker(prefix, subject)
    if marker is None:
        return RecoveryEffectHold("proof-unavailable")
    result = RecoveryVerificationEffective.model_validate_json(dumps(marker.data))
    if (result.close_event, result.reopen_event, result.holder_event) != (
        subject.close_event,
        subject.reopen_event,
        subject.holder_event,
    ):
        raise ValueError("The original recovery effect subject differs.")
    relevant = [
        event
        for event in prefix
        if event.type == "core.execution.recorded"
        and (
            event.data.get("attempt"),
            event.data.get("generation"),
            event.data.get("authority_store"),
            event.data.get("authority_ref"),
            event.data.get("recovery_authority_id"),
        )
        == (
            result.attempt,
            subject.generation,
            pin.authority_store,
            pin.authority_ref,
            subject.authority_id,
        )
    ]
    run = tuple(
        event for event in relevant if event.data["execution_id"] == result.execution_id
    )
    if not run:
        return RecoveryEffectHold("proof-unavailable")
    if any(
        event.sequence > run[0].sequence
        and event.data["execution_id"] != result.execution_id
        and event.data["phase"]
        in {"admitted", "started", "cancel-requested", "finished", "uncertain"}
        for event in relevant
    ):
        return RecoveryEffectHold("newer-execution-holds")
    if run[-1].sequence >= marker.sequence:
        raise ValueError("The recovery effect predates its result.")

    at_cutoff = fold(tuple(event.raw_record for event in prefix), core_reducers())
    attempts = at_cutoff.domains.get("attempts")
    attempt = (
        attempts.attempts.get(result.attempt)
        if isinstance(attempts, AttemptState)
        else None
    )
    if attempt is None or not attempt.executions.get(result.execution_id):
        return RecoveryEffectHold("proof-unavailable")
    execution = attempt.executions[result.execution_id][-1]
    if (
        (execution.phase, execution.outcome, execution.action_key, execution.executor)
        != ("finished", "passed", RECOVERY_ACTION, MANAGED_EXECUTOR)
        or execution.candidate is None
        or (
            execution.request_id,
            execution.admission_commit,
            execution.proof,
            execution.candidate.source,
            execution.candidate.capture_manifest,
        )
        != (
            result.request_id,
            result.admission_commit,
            result.receipt_proof,
            pin.work,
            result.capture_manifest,
        )
    ):
        raise ValueError(
            "The retained recovery result differs from the authorized marker."
        )

    record, before, after, marker_read = _origin(
        installation, snapshot, subject.story, marker.operation_id
    )
    mark_base = repo.read_tree(record.base)
    original_policy = _original_policy(installation, pin)
    checkpoint, reopened, holder, started, authority, opened_read, holder_read = (
        _original_custody(
            installation,
            mark_base,
            before,
            prefix,
            subject,
            original_policy,
        )
    )
    if (result.policy_digest, result.workflow_digest, result.attempt) != (
        checkpoint.receipt.policy,
        checkpoint.receipt.workflow.revision,
        authority.attempt,
    ) or marker.policy_digest != result.policy_digest:
        raise ValueError("The original policy or attempt differs from the effect.")
    reads = _proof_reads(
        subject.story, before, checkpoint, opened_read, holder_read, started
    )
    operation = _retained_operation(
        marker,
        OperationOwner(
            actor=marker.actor, binding=subject.binding, generation=subject.generation
        ),
        RECOVERY_EFFECT,
        result.model_dump_json().encode(),
        reads,
        (marker,),
    )
    _authenticate_operation(operation, record, before, after, raw)
    if marker.actor.session != started.session or execution.source != pin.baseline:
        raise ValueError(
            "The effective result uses a different recovery holder or baseline."
        )
    receipt, artifacts = _read_artifacts(
        installation,
        execution,
        story=subject.story,
        policy=result.policy_digest,
        command=original_policy.config.test.command,
    )
    request = receipt.request
    manifest = CaptureManifest.model_validate_json(artifacts["manifest.json"])
    if (
        (
            request.binding,
            request.session,
            request.request_id,
            request.recovery_authority_id,
        )
        != (
            subject.binding,
            started.session,
            _request_id(
                subject,
                result.attempt,
                started.session,
                result.policy_digest,
                result.workflow_digest,
            ),
            subject.authority_id,
        )
        or request.deliverable_subject is not None
        or receipt.selection is not None
        or manifest.recovery
        != RecoveryCapture(
            authority=subject.authority_id,
            holder_event=subject.holder_event,
            work_ref=pin.implementation_ref,
            plan_digest=pin.plan.raw_digest,
        )
    ):
        raise ValueError("The exact recovery run scope or baseline command differs.")
    tracked = _tracked(installation, pin.work)
    involved = tuple(
        sorted(
            (item for item, _ in _tracked_files(installation, pin.work, tracked)),
            key=lambda item: item.path,
        )
    )
    if manifest.entries != involved:
        raise ValueError(
            "The recovery manifest does not name the original tracked bytes."
        )
    candidate_policy = _original_policy(
        installation, pin.model_copy(update={"policy_snapshot": manifest.policy})
    )
    if (
        (candidate_policy.source.digest, candidate_policy.workflow.digest)
        != (result.policy_digest, result.workflow_digest)
        or candidate_policy.writes_fenced
        or receipt.selected_assurance != candidate_policy.config.test.assurance
    ):
        raise ValueError("The recovery receipt uses different policy bytes.")
    _authenticate_execution(installation, mark_base, before, request, run, reads[1:])
    return RecoveryVerificationEffect(
        subject,
        checkpoint,
        reopened,
        holder,
        execution,
        receipt,
        marker,
        artifacts["manifest.json"],
        tuple((name, sha256(data).hexdigest()) for name, data in artifacts.items()),
        (*reads, marker_read),
    )


def read_recovery_effectiveness(
    installation, *, snapshot, state, subject, before_sequence
):
    """Read the exact registered effect and artifacts at a historical event cutoff."""
    from aitm_core.recovery import RecoveryHold
    from aitm_core.recovery_terminal import _CheckpointUnavailable
    from aitm_core.store.objects import GitCommandError

    if type(before_sequence) is not int or before_sequence < 1:
        return RecoveryEffectHold("proof-conflict")
    try:
        return _read_effect(installation, snapshot, state, subject, before_sequence)
    except RecoveryHold as error:
        return RecoveryEffectHold(
            "proof-unavailable"
            if error.code == "recovery-operation-not-retained"
            else "proof-conflict"
        )
    except (OSError, GitCommandError, _CheckpointUnavailable):
        return RecoveryEffectHold("proof-unavailable")
    except (KeyError, ValueError):
        return RecoveryEffectHold("proof-conflict")


def qualify_current_recovery_effectiveness(
    installation, *, checked, snapshot, state, binding
):
    """Read published evidence and requalify the live holder, work, Plan and capture."""
    from aitm_core.models.verification import CaptureManifest
    from aitm_core.recovery import RecoveryHold
    from aitm_core.store.continuity import ContinuityStatus
    from aitm_core.store.objects import GitCommandError
    from aitm_core.verification.capture import manifest_applicable
    from aitm_core.verification.local_candidate import _planning_current

    shared = checked.views.shared
    if installation.store.planning_remote and (
        shared is None
        or shared.status != ContinuityStatus.VERIFIED
        or shared.valid_tip != snapshot.revision
    ):
        return RecoveryEffectHold("publication-pending")
    try:
        if not _planning_current(installation, checked, snapshot):
            return RecoveryEffectHold("live-authority-refused")
        holder = require_recovery_holder(
            installation,
            checked,
            snapshot,
            binding,
            capability="proof-reconciliation",
        )
        effect = read_recovery_effectiveness(
            installation,
            snapshot=snapshot,
            state=state,
            subject=RecoveryVerificationSubject.from_holder(holder),
            before_sequence=state.next_sequence,
        )
        if isinstance(effect, RecoveryEffectHold):
            return effect
        manifest = CaptureManifest.model_validate_json(effect.raw_manifest)
        policy = checked.policy
        if (
            manifest.policy_digest != policy.source.digest
            or not manifest_applicable(
                installation,
                binding,
                policy,
                manifest.model_copy(
                    update={
                        "policy": manifest.policy.model_copy(
                            update={"commit": policy.revision, "tree": policy.tree}
                        )
                    }
                ),
            )
            or installation.repository.tip() != snapshot
        ):
            return RecoveryEffectHold("live-authority-refused")
        return CurrentRecoveryVerificationEffect(
            effect, holder, (*holder.reads, effect.reads[-1])
        )
    except (RecoveryHold, OSError, GitCommandError, ValueError):
        return RecoveryEffectHold("live-authority-refused")


def replay_recovery_effect(installation, binding, ports):
    """Republish an already registered local effect and read the exact published result."""
    from aitm_core.models.common import CommandResult, LocalOutcome, PublicationOutcome
    from aitm_core.recovery import _origin
    from aitm_core.recovery_terminal import RecoveryWorkPin, _regular
    from aitm_core.services import preflight_policy
    from aitm_core.signoff import CloseReceipt, _close_path
    from aitm_core.store.publication import PublicationStatus, Publisher

    repo, number = installation.repository, binding.scope.story
    snapshot = repo.tip()
    raw, state = _story(installation, snapshot, binding)
    events = _events(raw)
    matches = [
        row
        for row in events
        if row.type == RECOVERY_EFFECT
        and (
            row.data.get("authority_id"),
            row.data.get("binding"),
            row.data.get("generation"),
        )
        == (binding.recovery_authority, binding.identity, binding.generation)
    ]
    if not matches:
        return None
    (marker,) = matches
    close = _operation_row(events, marker.data["close_event"])
    receipt_path = _close_path(number, close.operation_id)
    close_receipt = CloseReceipt.model_validate_json(
        _regular(repo, snapshot.tree, receipt_path)
    )
    pin = close_receipt.recovery_work
    if not isinstance(pin, RecoveryWorkPin):
        raise BindingConflict("The original recovery work is unavailable.")
    subject = RecoveryVerificationSubject(
        number,
        binding.recovery_authority,
        close.id,
        marker.data["reopen_event"],
        marker.data["holder_event"],
        binding.generation,
        binding.identity,
        pin,
    )
    effect = read_recovery_effectiveness(
        installation,
        snapshot=snapshot,
        state=state,
        subject=subject,
        before_sequence=state.next_sequence,
    )
    if isinstance(effect, RecoveryEffectHold):
        return CommandResult(
            operation_id=marker.operation_id,
            local=LocalOutcome.UNAVAILABLE,
            evidence=(effect.code,),
        )

    checked = preflight_policy(installation, ports=ports)
    if installation.store.planning_remote is not None:
        shared = checked.views.shared
        if (
            shared is None
            or shared.valid_tip != snapshot.revision
            or shared.status.value != "verified"
        ):
            publisher = Publisher(installation, ports)
            operation = publisher.request(marker.operation_id)
            record, before, after, _ = _origin(
                installation, snapshot, number, marker.operation_id
            )
            from aitm_core.recovery import _authenticate_operation

            _authenticate_operation(operation, record, before, after, raw)
            published = publisher.publish(marker.operation_id)
            if published.status != PublicationStatus.PUBLISHED:
                return CommandResult(
                    operation_id=marker.operation_id,
                    local=LocalOutcome.COMPLETED,
                    publication=PublicationOutcome.PENDING,
                    evidence=("publication-pending",),
                    recovery=published.recovery_ref,
                )
            checked = preflight_policy(installation, ports=ports)
    snapshot = repo.tip()
    _, state = _story(installation, snapshot, binding)
    current = qualify_current_recovery_effectiveness(
        installation,
        checked=checked,
        snapshot=snapshot,
        state=state,
        binding=binding,
    )
    if isinstance(current, RecoveryEffectHold):
        return CommandResult(
            operation_id=marker.operation_id,
            local=LocalOutcome.UNAVAILABLE,
            evidence=(current.code,),
        )
    if current.effect.marker != marker:
        raise BindingConflict("The published recovery effect changed.")
    from aitm_core.setup.journal import state_directory

    run = (
        state_directory(repo) / "verification" / "runs" / effect.execution.execution_id
    )
    return CommandResult(
        operation_id=marker.operation_id,
        local=LocalOutcome.COMPLETED,
        publication=PublicationOutcome.VERIFIED
        if installation.store.planning_remote
        else PublicationOutcome.NOT_APPLICABLE,
        evidence=(dumps({"receipt": str(run / "receipt.json")}),),
    )

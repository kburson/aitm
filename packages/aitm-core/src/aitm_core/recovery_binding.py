"""Publish one scoped evidence holder and finish the existing C16 local handoff."""

from dataclasses import dataclass, replace
from datetime import UTC, datetime
from hashlib import sha256
from json import dumps
from pathlib import Path
from typing import Literal

from pydantic import ConfigDict, model_validator

from aitm_core.events import core_reducers, fold
from aitm_core.models.attempts import (
    BindingPurpose,
    ClockChanged,
    RecoveryAuthority,
    RecoveryConsumption,
    RecoveryProofRead,
    SourceSnapshot,
)
from aitm_core.models.binding import Binding, StoryRef
from aitm_core.models.common import CommandResult, LocalOutcome, PublicationOutcome
from aitm_core.models.events import DIGEST
from aitm_core.models.evidence import EvidenceSessionStarted
from aitm_core.models.operations import (
    Operation,
    OperationFact,
    ReadExpectation,
    story_event_path,
)
from aitm_core.recovery import (
    CONSUME,
    OpenRecovery,
    RecoveryHold,
    _authenticate_operation,
    _events,
    _hold_result,
    _id,
    _mutate,
    _op,
    _origin,
    _owner,
    _read_open,
    _read_view,
    _reads,
    _refused,
    _success,
    _view,
)
from aitm_core.recovery_proof import RecoveryMode, classify_recovery_proof
from aitm_core.relationships import EventContext
from aitm_core.rules.trips import current_attempt
from aitm_core.services import preflight_policy
from aitm_core.store.binding_history import ImplementationClaim
from aitm_core.store.continuity import ContinuityStatus
from aitm_core.store.fetch import Freshness
from aitm_core.store.gate import _state_record_bytes
from aitm_core.store.objects import GitCommandError
from aitm_core.store.publication import PublicationStatus, Publisher
from aitm_core.store.workspace import BindingConflict, Workspace


class LocalImage(OperationFact):
    model_config = ConfigDict(val_json_bytes="base64")

    prior: bytes | None
    candidate: bytes
    prior_digest: str | None
    candidate_digest: str

    @model_validator(mode="after")
    def exact_bytes(self):
        if (self.prior_digest, self.candidate_digest) != (
            _digest(self.prior),
            _digest(self.candidate),
        ):
            raise ValueError("Staged evidence image bytes differ from their digests.")
        return self


class EvidenceClaim(OperationFact):
    schema_version: Literal["aitm.evidence-claim/v1"] = "aitm.evidence-claim/v1"
    binding: Binding
    operation: Operation
    receipt: LocalImage
    observation: LocalImage
    private_observations: tuple[DIGEST | None, ...] = ()

    @model_validator(mode="after")
    def exact_candidate(self):
        if (
            self.binding.purpose != BindingPurpose.EVIDENCE
            or self.operation.intent.kind != CONSUME
            or self.operation.change.writes
            or len(self.private_observations) not in (0, 4)
            or self.receipt.candidate != _receipt_bytes(self.binding)
            or self.observation.candidate != _observation_bytes(self.binding)
        ):
            raise ValueError("Staged evidence claim names a different candidate.")
        return self

    def bytes(self):
        wire = self.model_dump(mode="json")
        # As with the C16 implementation claim, records and intent are JSON text.
        operation = wire["operation"]
        operation["intent"]["payload"] = self.operation.intent.payload.decode()
        for event, append in zip(
            operation["change"]["events"], self.operation.change.events, strict=True
        ):
            event["records"] = tuple(record.decode() for record in append.records)
        return (dumps(wire, separators=(",", ":")) + "\n").encode()


@dataclass(frozen=True, slots=True)
class EvidenceHolderBasis:
    authority: RecoveryAuthority
    opened: OpenRecovery
    binding: Binding
    started: EvidenceSessionStarted
    holder_event: str
    clock_event: str | None
    operation: Operation
    reads: tuple[ReadExpectation, ...]

    @property
    def mode(self):
        return self.started.consumption.mode

    @property
    def work_pin(self):
        return self.opened.checkpoint.pin


def _digest(raw):
    return sha256(raw).hexdigest() if raw is not None else None


def _image(prior, candidate):
    return LocalImage(
        prior=prior,
        candidate=candidate,
        prior_digest=_digest(prior),
        candidate_digest=_digest(candidate),
    )


def _receipt_bytes(binding):
    return _state_record_bytes(binding.model_dump(mode="json"))


def _observation_bytes(binding):
    payload = binding.model_dump(mode="json", exclude={"active", "identity"})
    payload.update(schema="aitm.binding-observation/v1", binding=binding.identity)
    return (dumps(payload, sort_keys=True) + "\n").encode()


def _identity(workspace, authority, session):
    return _id(
        "evidence-holder",
        [
            authority.authority_id,
            authority.origin.authority_store,
            authority.origin.authority_ref,
            authority.origin.story,
            authority.ended_generation,
            authority.origin.binding,
            session,
            workspace.repo.identity,
            workspace._coordinates(),
            authority.origin.policy_digest,
            authority.origin.workflow_digest,
            authority.allowed,
        ],
    )


def _operation(view, opened, started, stamp):
    authority, checkpoint = opened.authority, opened.checkpoint
    story = authority.origin.story
    subject = started.consumption
    reads = _reads(
        story,
        view.raw,
        checkpoint.reads,
        (opened.record_read,),
        tuple(
            ReadExpectation(path=item.path, digest=item.digest)
            for item in subject.proof_reads
        ),
    )
    identity = started.binding
    context = EventContext(
        identity, _owner(started.session), stamp, authority.origin.policy_digest
    )
    rows = [("core.session.started", started, "holder")]
    if started.needs_verification:
        clock = ClockChanged(
            attempt=started.attempt,
            generation=started.generation,
            cause_event_id=f"{identity}:holder:{story}",
            **{"from": "terminal-closed", "to": "active"},
            observed_at=datetime.fromisoformat(stamp),
            used_millis=checkpoint.used_millis,
        )
        rows.append(("core.attempt.clock.changed", clock, "clock"))
    return _op(context, view, CONSUME, started.model_dump_json().encode(), rows, reads)


def _selected_holder(workspace, view, opened, session, mode: RecoveryMode):
    authority = opened.authority
    if authority.origin.session != session:
        raise _refused("recovery-session-mismatch")
    active = current_attempt(view.state)
    if (
        active is None
        or not active.closed
        or active.recovery_bound
        or active.clock_mode != "terminal-closed"
        or active.recovery != authority
        or (
            active.generation,
            active.binding,
            active.used_millis,
            active.allowance_millis,
        )
        != (
            authority.ended_generation,
            authority.origin.binding,
            opened.checkpoint.used_millis,
            opened.checkpoint.allowance_millis,
        )
    ):
        raise RecoveryHold("recovery-authority-already-consumed", LocalOutcome.CONFLICT)
    root, directory = workspace._coordinates()
    base = SourceSnapshot(commit=view.snapshot.revision, tree=view.snapshot.tree)
    binding = Binding(
        identity=_identity(workspace, authority, session),
        generation=authority.ended_generation + 1,
        anchor=workspace.installation.store,
        scope=StoryRef(story=authority.origin.story),
        purpose=BindingPurpose.EVIDENCE,
        session=session,
        worktree=root,
        git_directory=directory,
        planning=base,
        paths=(),
        attempt=authority.attempt,
        source=authority.source,
        recovery_authority=authority.authority_id,
        capabilities=authority.allowed,
    )
    started = EvidenceSessionStarted(
        attempt=binding.attempt,
        generation=binding.generation,
        purpose=BindingPurpose.EVIDENCE,
        authority_id=authority.authority_id,
        binding=binding.identity,
        source=binding.source,
        needs_verification=mode.mode == "rerun",
        session=session,
        worktree=root,
        branch=None,
        allowed_paths=(),
        consumption=RecoveryConsumption(
            mode=mode.mode,
            git_directory=directory,
            reopen_event=opened.event.id,
            planning_base=base,
            proof_refs=mode.proof_refs,
            proof_reads=tuple(
                RecoveryProofRead(path=item.path, digest=item.digest)
                for item in mode.reads
            ),
        ),
    )
    return binding, started


def _paths(workspace, binding):
    return workspace._record(
        binding.scope
    ).name, f".aitm/.state/{binding.scope.story}.json"


def _local_bytes(workspace, root, path):
    try:
        return workspace.filesystem.read_stable(root, path)[0]
    except FileNotFoundError:
        return None


def _original_local_images(workspace, binding, opened):
    receipt_path, observation_path = _paths(workspace, binding)
    prior = workspace._read_binding_bytes(receipt_path)
    preview = _local_bytes(workspace, Path(binding.worktree), observation_path)
    origin = opened.authority.origin
    original = opened.checkpoint
    if prior is None:
        if preview is not None:
            raise BindingConflict(
                "The local evidence observation has no matching original receipt."
            )
    else:
        previous = Binding.model_validate_json(prior)
        holder = original.holder.data
        expected = (
            origin.binding,
            opened.authority.ended_generation,
            holder["session"],
            holder["worktree"],
            binding.git_directory,
            binding.anchor,
            binding.scope,
            binding.attempt,
            original.pin.implementation_ref,
            opened.authority.source,
        )
        if (
            previous.purpose != BindingPurpose.IMPLEMENTATION
            or prior != _receipt_bytes(previous)
            or (
                previous.identity,
                previous.generation,
                previous.session,
                previous.worktree,
                previous.git_directory,
                previous.anchor,
                previous.scope,
                previous.attempt,
                previous.branch,
                previous.source,
            )
            != expected
            or previous.worktree != binding.worktree
        ):
            raise BindingConflict(
                "The local prior receipt belongs to different custody."
            )
        if preview is not None and preview != _observation_bytes(previous):
            pending = workspace._claim_path(binding.scope).relative_to(workspace.state)
            archive = pending.with_name(f"{original.holder.operation_id}.json")
            old = workspace._read_binding_bytes(archive.as_posix())
            if old is None:
                raise BindingConflict(
                    "The original binding observation does not qualify."
                )
            claim = ImplementationClaim.model_validate_json(old)
            if (
                claim.operation.operation_id != original.holder.operation_id
                or original.holder.raw_record.removesuffix(b"\n")
                not in claim.operation.change.events[0].records
                or preview != _observation_bytes(claim.binding)
            ):
                raise BindingConflict("The local binding observation has changed.")
    return _image(prior, _receipt_bytes(binding)), _image(
        preview, _observation_bytes(binding)
    )


def _framed_claim(path, raw):
    try:
        claim = EvidenceClaim.model_validate_json(raw)
    except ValueError as error:
        raise BindingConflict(
            "A different binding handoff awaits verification."
        ) from error
    if claim.bytes() != raw:
        raise BindingConflict(f"Noncanonical evidence claim at {path}.")
    return claim


def _images_current(workspace, claim, *, complete=False, stage=False):
    binding = claim.binding
    receipt_path, observation_path = _paths(workspace, binding)
    for image, root, path in (
        (claim.receipt, workspace.state, receipt_path),
        (claim.observation, Path(binding.worktree), observation_path),
    ):
        raw = _local_bytes(workspace, root, path)
        permissible = (
            (image.candidate,)
            if complete
            else ((image.prior,) if stage else (image.prior, image.candidate))
        )
        if raw not in permissible:
            raise BindingConflict(f"Staged evidence custody has changed at {path}.")


def _install(workspace, claim):
    _images_current(workspace, claim)
    receipt_path, observation_path = _paths(workspace, claim.binding)
    for image, root, path, mode in (
        (claim.observation, Path(claim.binding.worktree), observation_path, 0o644),
        (claim.receipt, workspace.state, receipt_path, 0o600),
    ):
        if _local_bytes(workspace, root, path) != image.candidate:
            workspace.filesystem.materialize(
                root, path, image.candidate, mode, observed=image.prior
            )
    _images_current(workspace, claim, complete=True)


def _consumed(workspace, view, opened, binding, capability=None):
    authority, origin = opened.authority, opened.authority.origin
    active = current_attempt(view.state)
    if (
        active is None
        or active.closed
        or not active.recovery_bound
        or active.recovery != authority
        or (active.generation, active.binding, active.started.attempt)
        != (binding.generation, binding.identity, binding.attempt)
        or binding.generation != authority.ended_generation + 1
    ):
        raise RecoveryHold("recovery-holder-not-current", LocalOutcome.CONFLICT)
    events = _events(view.raw)
    matches = [
        row
        for row in events
        if row.type == "core.session.started"
        and row.data.get("authority_id") == authority.authority_id
    ]
    if len(matches) != 1:
        raise RecoveryHold("recovery-consumption-not-unique")
    event = matches[0]
    started = EvidenceSessionStarted.model_validate_json(dumps(event.data))
    proof = started.consumption
    if (
        proof is None
        or event.operation_id != binding.identity
        or opened.event.sequence >= event.sequence
        or binding.identity != _identity(workspace, authority, binding.session)
        or not binding.active
        or binding.anchor != workspace.installation.store
        or binding.scope != StoryRef(story=origin.story)
        or binding.purpose != BindingPurpose.EVIDENCE
        or binding.branch is not None
        or binding.paths
        or binding.recovery_authority != authority.authority_id
        or binding.capabilities != authority.allowed
        or (
            started.attempt,
            started.generation,
            started.binding,
            started.source,
            started.session,
            started.worktree,
            proof.git_directory,
            proof.planning_base,
            proof.reopen_event,
        )
        != (
            binding.attempt,
            binding.generation,
            binding.identity,
            binding.source,
            binding.session,
            binding.worktree,
            binding.git_directory,
            binding.planning,
            opened.event.id,
        )
        or started.branch is not None
        or started.allowed_paths
        or (binding.worktree, binding.git_directory) != workspace._coordinates()
        or origin.session != binding.session
        or started.needs_verification != (proof.mode == "rerun")
        or capability is not None
        and capability not in binding.capabilities
    ):
        raise _refused("recovery-holder-coordinates-mismatch")
    if (
        proof.mode == "restore-stopped"
        and active.clock_mode != "terminal-closed"
        or proof.mode == "rerun"
        and active.clock_mode not in {"active", "review-stopped"}
        or capability == "managed-verification"
        and active.clock_mode != "active"
    ):
        raise _refused("recovery-holder-clock-or-capability-mismatch")
    record, before, after, retained = _origin(
        workspace.installation,
        view.snapshot,
        origin.story,
        event.operation_id,
    )
    prior = replace(
        view, raw=before, state=fold(before.splitlines(keepends=True), core_reducers())
    )
    operation = _operation(prior, opened, started, event.ts)
    _authenticate_operation(operation, record, before, after, view.raw)
    repo = workspace.repo
    for read in proof.proof_reads:
        raw = repo.read_blobs(view.snapshot.tree, (read.path,))[read.path]
        if _digest(raw) != read.digest or not repo.has_regular_blob(
            view.snapshot.tree, read.path
        ):
            raise RecoveryHold("recovery-original-proof-read-changed")
    clock = next(
        (
            row.id
            for row in events
            if row.type == "core.attempt.clock.changed"
            and row.data.get("cause_event_id") == event.id
        ),
        None,
    )
    return EvidenceHolderBasis(
        authority,
        opened,
        binding,
        started,
        event.id,
        clock,
        operation,
        _reads(
            origin.story,
            view.raw,
            opened.checkpoint.reads,
            (opened.record_read, retained),
            tuple(
                ReadExpectation(path=read.path, digest=read.digest)
                for read in proof.proof_reads
            ),
        ),
    )


def read_evidence_holder(
    installation, *, checked, snapshot, state, binding, capability
):
    """Read a positively published current holder and its exact read fences."""
    try:
        workspace = Workspace(installation)
        if not isinstance(binding.scope, StoryRef):
            raise _refused("recovery-story-scope-required")
        view = _read_view(installation, checked, snapshot, binding.scope.story)
        if (
            view.state != state
            or workspace.require(
                binding.scope,
                binding.identity,
                binding.generation,
                binding.session,
            )
            != binding
        ):
            raise _refused("recovery-private-holder-mismatch")
        return _consumed(
            workspace, view, _read_open(installation, view), binding, capability
        )
    except RecoveryHold as error:
        return error
    except (GitCommandError, OSError, ValueError) as error:
        return RecoveryHold(str(error))


def _known_competitor(workspace, claim):
    checked = preflight_policy(workspace.installation)
    view = checked.views
    shared = view.shared
    store = workspace.installation.store
    if (
        checked.outcome != LocalOutcome.COMPLETED
        or checked.policy is None
        or checked.policy.source.digest != claim.operation.policy_digest
        or view.code_freshness not in (Freshness.FRESH, Freshness.LOCAL_ONLY)
        or shared is None
        or shared.status != ContinuityStatus.VERIFIED
        or not shared.valid_tip
        or shared.observation is None
        or (
            shared.observation.remote,
            shared.observation.ref,
            shared.observation.observed_commit,
        )
        != (store.planning_remote, store.planning_ref, shared.valid_tip)
    ):
        return False
    snapshot = workspace.repo.read_tree(shared.valid_tip)
    path = story_event_path(claim.binding.scope.story)
    raw = workspace.repo.read_blobs(snapshot.tree, (path,))[path]
    if not raw:
        return False
    active = current_attempt(fold(raw.splitlines(keepends=True), core_reducers()))
    return (
        active is not None
        and active.recovery_bound
        and active.recovery is not None
        and active.recovery.authority_id == claim.binding.recovery_authority
        and active.binding != claim.binding.identity
    )


def _submit_staged(workspace, scope, claim, stage_name, raw):
    installation = workspace.installation
    binding, operation = claim.binding, claim.operation
    try:
        view = _view(installation, scope.story)
        if (view.snapshot.revision, view.snapshot.tree) != (
            binding.planning.commit,
            binding.planning.tree,
        ):
            raise RecoveryHold("snapshot-changed", LocalOutcome.CONFLICT)
        opened = _read_open(installation, view)
        mode = classify_recovery_proof(installation, view, opened.checkpoint)
        exact_binding, start = _selected_holder(
            workspace, view, opened, binding.session, mode
        )
        stamp = _events(operation.change.events[0].records[0])[0].ts
        if (
            exact_binding != binding
            or mode.private_observations != claim.private_observations
            or _operation(view, opened, start, stamp) != operation
        ):
            raise _refused("recovery-staged-proof-changed")
        _images_current(workspace, claim, stage=True)
    except (RecoveryHold, BindingConflict) as error:
        if isinstance(error, BindingConflict) or error.outcome in {
            LocalOutcome.REFUSED,
            LocalOutcome.CONFLICT,
        }:
            workspace.filesystem.discard_claim(workspace.state, stage_name, raw)
        raise

    def confirm():
        current = _read_view(installation, view.checked, view.snapshot, scope.story)
        activated = _read_open(installation, current)
        if (
            activated != opened
            or classify_recovery_proof(installation, current, activated.checkpoint)
            != mode
        ):
            raise _refused("recovery-staged-proof-changed")
        _images_current(workspace, claim, stage=True)

    command = _mutate(installation, operation, view.snapshot, confirm)
    if command.local != LocalOutcome.COMPLETED:
        if command.recovery is None and command.local in {
            LocalOutcome.CONFLICT,
            LocalOutcome.REFUSED,
        }:
            workspace.filesystem.discard_claim(workspace.state, stage_name, raw)
        return command
    if command.publication == PublicationOutcome.PENDING:
        # Keep an unresolved acknowledgement for replay by the next invocation.
        if command.recovery is not None and _known_competitor(workspace, claim):
            _discard_loser(workspace, claim, stage_name, raw)
        return command.model_copy(update={"local": LocalOutcome.UNAVAILABLE})
    return None


def _discard_loser(workspace, claim, stage_name, raw):
    _images_current(workspace, claim, stage=True)
    workspace.filesystem.discard_claim(workspace.state, stage_name, raw)
    raise RecoveryHold("recovery-authority-already-consumed", LocalOutcome.CONFLICT)


def _resume(workspace, scope, claim, stage_name, raw):
    installation, repo = workspace.installation, workspace.repo
    binding, operation = claim.binding, claim.operation
    publisher = Publisher(installation)
    if publisher.record(repo.tip(), operation) is None:
        result = _submit_staged(workspace, scope, claim, stage_name, raw)
        if result is not None:
            return result
    elif installation.store.planning_remote is not None:
        _images_current(workspace, claim)
        published = publisher.publish(operation.operation_id)
        if published.status != PublicationStatus.PUBLISHED:
            if published.status == PublicationStatus.CONFLICT and _known_competitor(
                workspace, claim
            ):
                _discard_loser(workspace, claim, stage_name, raw)
            return CommandResult(
                operation_id=operation.operation_id,
                local=LocalOutcome.UNAVAILABLE,
                publication=PublicationOutcome.PENDING,
                evidence=("recovery-publication-pending",),
                recovery=published.recovery_ref,
            )
    verified = _view(installation, scope.story)
    basis = _consumed(workspace, verified, _read_open(installation, verified), binding)
    if basis.operation != operation:
        raise RecoveryHold("recovery-consumption-readback-mismatch")
    _install(workspace, claim)
    workspace.filesystem.finish_claim(
        workspace.state, stage_name, f"{binding.identity}.json", raw
    )
    return _success(installation, operation, binding.model_dump_json())


def bind_evidence(installation, *, story: int, identity: str, session: str):
    """Consume published scope at most once before installing local custody."""
    if story <= 0 or not identity.strip() or not session.strip():
        return _hold_result(_refused("recovery-attributable-request-required"))
    workspace = Workspace(installation)
    scope = StoryRef(story=story)
    try:
        with workspace.lock():
            pending = workspace._claim_path(scope).relative_to(workspace.state)
            stage_name = pending.as_posix()
            raw = workspace._read_binding_bytes(stage_name)
            if raw is not None:
                claim = _framed_claim(stage_name, raw)
                if (
                    claim.binding.recovery_authority,
                    claim.binding.scope,
                    claim.binding.session,
                ) != (identity, scope, session) or (
                    claim.binding.worktree,
                    claim.binding.git_directory,
                ) != workspace._coordinates():
                    raise BindingConflict(
                        "A different evidence claim awaits verification."
                    )
                return _resume(workspace, scope, claim, stage_name, raw)
            view = _view(installation, story)
            opened = _read_open(installation, view)
            authority = opened.authority
            if (authority.authority_id, authority.origin.session) != (
                identity,
                session,
            ):
                raise _refused("recovery-authority-or-session-mismatch")
            candidate = _identity(workspace, authority, session)
            done = pending.with_name(f"{candidate}.json").as_posix()
            complete = workspace._read_binding_bytes(done)
            if complete is not None:
                claim = _framed_claim(done, complete)
                basis = _consumed(workspace, view, opened, claim.binding)
                if basis.operation != claim.operation:
                    raise RecoveryHold("recovery-local-operation-mismatch")
                _images_current(workspace, claim, complete=True)
                return _success(
                    installation, claim.operation, claim.binding.model_dump_json()
                )
            active = current_attempt(view.state)
            if active.recovery_bound:
                raise RecoveryHold(
                    "recovery-authority-already-consumed", LocalOutcome.CONFLICT
                )
            mode = classify_recovery_proof(installation, view, opened.checkpoint)
            binding, started = _selected_holder(workspace, view, opened, session, mode)
            receipt, observation = _original_local_images(workspace, binding, opened)
            operation = _operation(view, opened, started, datetime.now(UTC).isoformat())
            claim = EvidenceClaim(
                binding=binding,
                operation=operation,
                receipt=receipt,
                observation=observation,
                private_observations=mode.private_observations,
            )
            raw = claim.bytes()
            workspace.filesystem.stage_claim(workspace.state, stage_name, raw)
            return _resume(workspace, scope, claim, stage_name, raw)
    except RecoveryHold as error:
        return _hold_result(error)
    except BindingConflict as error:
        return _hold_result(RecoveryHold(str(error), LocalOutcome.CONFLICT))
    except (GitCommandError, OSError, ValueError) as error:
        return _hold_result(RecoveryHold(str(error)))

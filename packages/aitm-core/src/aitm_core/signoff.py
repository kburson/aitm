"""Commit authored sign-off, outcome and terminal authority in a single operation."""

from dataclasses import replace
from datetime import UTC, datetime
from hashlib import sha256
from json import dumps
from pathlib import PurePosixPath
from typing import Annotated, Literal, Self

import rfc8785
from pydantic import ConfigDict, Field, model_validator

from aitm_core.activity import retained_activity
from aitm_core.aggregation import delivery_evidence_paths
from aitm_core.delivery.hosted_receipt import hosted_enrollment_paths
from aitm_core.delivery.proofs import RecoveryDeliveryReference
from aitm_core.delivery.record import delivery_proof_path, read_archive_delivery_proof
from aitm_core.epic_metrics import build_report, report_path
from aitm_core.evidence import (
    CloseEvidence,
    EvidenceRequirement,
    LocalCompletionHold,
    archive_attempt_deliveries,
    archive_close_references,
    inspect_close_evidence,
    inspect_spike_close_evidence,
)
from aitm_core.ext.api import CapabilitySlot
from aitm_core.ext.registry import load_extensions
from aitm_core.machine.actions import PROJECTION, pending_scope
from aitm_core.machine.completion_guards import evaluate_completion_exit
from aitm_core.machine.guards import GuardCall, GuardDecision
from aitm_core.machine.kinds import KIND_EXIT_RULES, evaluate_kind_guard
from aitm_core.machine.obligations import HOSTED_DELIVERY
from aitm_core.machine.profile import load_profile
from aitm_core.models.attempts import (
    AttemptFact,
    BindingPurpose,
    ClockChanged,
    Positive,
)
from aitm_core.models.common import CommandResult, LocalOutcome, PublicationOutcome
from aitm_core.models.events import DIGEST, validate_envelope
from aitm_core.models.evidence import (
    ActionScope,
    ExpansionResolved,
    GuardEvaluated,
    OutcomeRecorded,
    SessionEnded,
)
from aitm_core.models.lifecycle import (
    LinkChange,
    SigningAgent,
    Signoff,
    StateChange,
    WorkflowEdge,
    WorkflowObservation,
)
from aitm_core.models.operations import (
    AuthorityOrigin,
    BlobWrite,
    FinalizationIntent,
    Operation,
    OperationCategory,
    ReadExpectation,
    RelatedWriteSet,
    WriteAuthorization,
    repository_path,
    story_event_path,
)
from aitm_core.outcomes import CloseOutcomeInput, build_close_outcome
from aitm_core.recovery_terminal import (
    SOURCE_CHANGED,
    RecoveryWorkPin,
    TerminalCheckpoint,
    observe_terminal_work,
    read_terminal_checkpoint,
    terminal_close_reads,
)
from aitm_core.reducers.evidence import deliverable_holder_lineage
from aitm_core.relationships import EventContext, read_graph
from aitm_core.reviews.activation import (
    MissingReviewCapsule,
    ReviewAuthority,
    ReviewUnavailable,
    _load,
)
from aitm_core.reviews.source_record import SourceReviewRefusal
from aitm_core.rules.timing import engagement
from aitm_core.rules.trips import (
    _append,
    _stop_rows,
    current_attempt,
    expansion_child,
    facts,
)
from aitm_core.services import mutate
from aitm_core.splitting import _pending_authority
from aitm_core.store.backend import OperationResult
from aitm_core.store.objects import GitCommandError
from aitm_core.store.workspace import BindingConflict, read_stable_workspace
from aitm_core.verification.deliverable_validation import (
    decode_deliverable_validation_receipt,
)
from aitm_core.verification.local_candidate import local_code


class SignoffRefused(ValueError):
    """Sign-off conflicts with the authored request or retained authority."""


class RetroInput(AttemptFact):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        strict=True,
        ser_json_bytes="base64",
        val_json_bytes="base64",
    )

    story: Positive
    path: str
    content: bytes
    confidence: Annotated[int, Field(ge=1, le=5)]
    by: SigningAgent
    advisory_unverified: bool = False

    @model_validator(mode="after")
    def usable(self) -> Self:
        root = PurePosixPath(story_event_path(self.story)).parent / "retro"
        path = PurePosixPath(repository_path(self.path))
        if (
            not path.is_relative_to(root)
            or path.suffix != ".md"
            or not self.content.decode("utf-8").strip()
            or b"\0" in self.content
            or not self.by.session
        ):
            raise ValueError(
                "Sign-off requires nonempty authored Markdown inside the story retrospective directory and an agent session."
            )
        return self

    @property
    def digest(self) -> str:
        return sha256(self.content).hexdigest()


class CloseReceipt(AttemptFact):
    schema_version: Literal["aitm.close-receipt/v1"] = Field(
        default="aitm.close-receipt/v1", alias="schema"
    )
    operation: str
    story: Positive
    attempt: str | None
    generation: Positive
    policy: DIGEST
    workflow: WorkflowObservation
    disposition: Literal["delivered", "unverified"]
    retro: str
    retro_digest: DIGEST
    confidence: Annotated[int, Field(ge=1, le=5)]
    author: SigningAgent
    delivery_digest: DIGEST | None
    proof_refs: tuple[str, ...]
    expansion_origin: Positive | None = None
    housekeeping: DIGEST | None = Field(
        default=None, exclude_if=lambda value: value is None
    )
    epic_metrics_digest: DIGEST | None = Field(
        default=None, exclude_if=lambda digest: digest is None
    )
    pending_actions: tuple[ActionScope, ...] = Field(
        default=(), exclude_if=lambda actions: not actions
    )

    recovery_work: RecoveryWorkPin | None = Field(
        default=None, exclude_if=lambda value: value is None
    )

    recovery_delivery: RecoveryDeliveryReference | None = Field(
        default=None, exclude_if=lambda value: value is None
    )
    recovery_guard_reads: tuple[ReadExpectation, ...] = Field(
        default=(), exclude_if=lambda value: not value
    )

    @model_validator(mode="after")
    def exact_recovery_checkpoint(self) -> Self:
        if self.recovery_work is not None and (
            self.attempt is None
            or self.disposition != "unverified"
            or not self.workflow.terminal
            or self.delivery_digest is not None
            or self.expansion_origin is not None
            or self.epic_metrics_digest is not None
            or self.pending_actions
        ):
            raise ValueError("Recovery work requires a plain unverified close.")
        if (
            self.recovery_delivery is not None
            and (
                self.attempt is None
                or self.disposition != "delivered"
                or not self.workflow.terminal
                or self.delivery_digest is None
                or self.recovery_work is not None
                or self.expansion_origin is not None
                or self.epic_metrics_digest is not None
            )
            or self.recovery_guard_reads
            and self.recovery_delivery is None
        ):
            raise ValueError("Recovery closeout requires its exact delivered evidence.")
        return self

    @property
    def content(self) -> bytes:
        return rfc8785.dumps(self.model_dump(mode="json", by_alias=True))


def _identity(view, retro: RetroInput) -> str:
    attempt, generation = _coordinates(view)
    wire = (
        retro.story,
        attempt,
        generation,
        retro.path,
        retro.digest,
        retro.confidence,
        retro.by.model_dump(mode="json"),
        retro.advisory_unverified,
    )
    if attempt is None:
        wire = (*wire, view.binding.identity)
    return "closeout-" + sha256(rfc8785.dumps(wire)).hexdigest()


def _coordinates(view) -> tuple[str | None, int]:
    attempt = view.attempt
    return (
        (attempt.started.attempt, attempt.generation)
        if attempt is not None
        else (None, view.binding.generation)
    )


def _close_path(story: int, operation: str) -> str:
    root = PurePosixPath(story_event_path(story)).parent
    return f"{root}/evidence/closeout/{operation}.json"


def _result(
    view, identity, local: LocalOutcome, reason: str, pending=()
) -> OperationResult:
    return OperationResult(
        CommandResult(
            operation_id=identity,
            local=local,
            publication=view.publication,
            evidence=(reason,),
            pending=pending,
        ),
        view.snapshot,
        reason,
    )


def _close_references(view, basis_refs, retro_path, retro_digest, close_path):
    references = (*basis_refs, f"retro:{retro_path}:{retro_digest}", close_path)
    if (
        estimate := view.life.estimates.get("jit") or view.life.estimates.get("plan")
    ) is not None:
        references = (
            *references,
            f"estimate:{sha256(rfc8785.dumps(estimate.model_dump(mode='json'))).hexdigest()}",
        )
    return references


def _historical_archive(view, receipt: CloseReceipt, terminal_sequence: int) -> str:
    installation = view.authority.workspace.installation
    lease = view.binding
    attempt = view.attempt
    holders = deliverable_holder_lineage(
        view.state,
        attempt,
        receipt.generation,
        authority_store=installation.store.store_uuid,
        authority_ref=view.repo.ref,
    )
    if not holders or not attempt.closed or lease.purpose != BindingPurpose.DELIVERABLE:
        raise SignoffRefused("The terminal Spike holder lineage is unavailable.")
    holder = holders[-1].payload
    if (
        holder.binding,
        holder.session,
        holder.worktree,
        holder.allowed_paths,
        holder.branch,
    ) != (
        lease.identity,
        lease.session,
        lease.worktree,
        tuple(row.path for row in lease.paths),
        None,
    ) or lease.branch is not None:
        raise SignoffRefused(
            "The terminal Spike holder differs from its retained lease."
        )
    deliveries = archive_attempt_deliveries(view)
    if len(deliveries) != 1 or receipt.delivery_digest is None:
        raise SignoffRefused("The exact historical archive fact is unavailable.")
    row = deliveries[0]
    path = delivery_proof_path(view.story, receipt.delivery_digest)
    raw = view.repo.read_blobs(view.snapshot.tree, (path,))[path]
    proof = read_archive_delivery_proof(view.repo, raw, row.payload, view=view)
    target = view.life.delivery_target
    if (
        proof is None
        or proof.digest != receipt.delivery_digest
        or target is None
        or proof.target != target
        or target.repository != installation.code_repository
        or not target.ref.startswith("refs/heads/")
        or target.ref == view.repo.ref
        or row.envelope.sequence >= terminal_sequence
        or row.envelope.policy_digest != receipt.policy
    ):
        raise SignoffRefused(
            "The retained archive receipt differs from the terminal delivery."
        )
    review = proof.review
    recorded = view.evidence.reviews.get(review.review_id)
    held = view.capsules.get(review.review_id)
    activation = next(
        (
            item
            for item in view.evidence.facts.get("core.review.activated", ())
            if item.envelope.id == review.activation_event
        ),
        None,
    )
    if (
        recorded is None
        or held is None
        or activation is None
        or activation.envelope.sequence >= row.envelope.sequence
        or activation.envelope.policy_digest != receipt.policy
        or activation.payload.review_id != review.review_id
        or view.evidence.effective_reviews.get(review.review_id) != activation.payload
    ):
        raise SignoffRefused("The historical independent review is unavailable.")
    active = activation.payload
    qualification = active.deliverable
    guard = next(
        (
            item
            for item in view.evidence.facts.get("core.guard.evaluated", ())
            if item.envelope.id == active.deliverable_guard_event_id
        ),
        None,
    )
    if (
        qualification is None
        or guard is None
        or (
            review.story,
            review.attempt,
            review.generation,
            review.policy_digest,
            review.capsule_digest,
            review.reviewed,
            review.proof_refs,
            active.attempt,
            active.generation,
            active.policy_digest,
        )
        != (
            receipt.story,
            receipt.attempt,
            receipt.generation,
            receipt.policy,
            recorded.capsule_digest,
            qualification.source,
            active.proof_refs,
            receipt.attempt,
            receipt.generation,
            receipt.policy,
        )
        or (
            guard.envelope.sequence >= activation.envelope.sequence
            or guard.payload.deliverable != qualification
            or recorded.deliverable != qualification
            or recorded.verdict != "pass"
            or (qualification.binding, qualification.research_snapshot)
            != (lease.identity, lease.source)
            or held[1].digest != review.capsule_digest
        )
    ):
        raise SignoffRefused(
            "Historical archive review lineage differs from the terminal proof."
        )
    causes = archive_close_references(
        guard.envelope.id,
        activation.envelope.id,
        qualification.validation_event_id,
        row.envelope.id,
        path,
    )
    if receipt.proof_refs != _close_references(
        view,
        causes,
        receipt.retro,
        receipt.retro_digest,
        _close_path(view.story, receipt.operation),
    ):
        raise SignoffRefused(
            "The historical archive causes differ from the close receipt."
        )
    reference = qualification.validation_receipt
    blobs = view.repo.read_blobs(
        view.snapshot.tree, (reference.path, qualification.source.path)
    )
    validation = blobs[reference.path]
    if validation is None or blobs[qualification.source.path] != held[1].source_bytes:
        raise SignoffRefused(
            "The retained validation or original artifact is unavailable."
        )
    try:
        decode_deliverable_validation_receipt(view.story, reference, validation)
    except ValueError as error:
        raise SignoffRefused(
            "The historical validation receipt differs from its retained reference."
        ) from error
    return qualification.source.digest


def _historical_local(view, receipt, terminal_sequence):
    """Replay a local close from its original immutable ordinary proof."""
    from tomllib import loads

    from aitm_core.config import CommittedFile
    from aitm_core.events import core_reducers, fold
    from aitm_core.models.config import CommittedConfig
    from aitm_core.reducers.evidence import EvidenceState
    from aitm_core.rules.trips import current_attempt

    prefix = b"".join(
        raw
        for raw in view.raw.splitlines(keepends=True)
        if validate_envelope(raw).sequence < terminal_sequence
    )
    state = fold(prefix.splitlines(keepends=True), core_reducers())
    evidence = state.domains.get("evidence", EvidenceState(view.story))
    matches = tuple(
        row.local_candidate_admission
        for row in evidence.effective_reviews.values()
        if row.local_candidate_admission is not None
        and (row.attempt, row.generation) == (receipt.attempt, receipt.generation)
    )
    if not matches and not any(
        ref.startswith("local-verification:") for ref in receipt.proof_refs
    ):
        return
    if len(matches) != 1:
        raise SignoffRefused("Retained local sign-off has no exact review activation.")
    (admitted,) = matches
    config_path = view.policy.source.path
    blobs = view.repo.read_blobs(admitted.policy_snapshot.tree, (config_path,))
    raw_config = blobs[config_path]
    if raw_config is None or sha256(raw_config).hexdigest() != receipt.policy:
        raise SignoffRefused("Retained local sign-off policy is unavailable.")
    config = CommittedConfig.model_validate(loads(raw_config.decode()))
    workflow_path = config.workflow.file
    raw_workflow = view.repo.read_blobs(
        admitted.policy_snapshot.tree, (workflow_path,)
    )[workflow_path]
    if (
        raw_workflow is None
        or sha256(raw_workflow).hexdigest() != receipt.workflow.revision
    ):
        raise SignoffRefused("Retained local sign-off workflow is unavailable.")
    historical = replace(
        view,
        state=state,
        raw=prefix,
        life=state.domains["lifecycle"],
        attempt=current_attempt(state),
        evidence=evidence,
        policy=replace(
            view.policy,
            revision=admitted.policy_snapshot.commit,
            tree=admitted.policy_snapshot.tree,
            config=config,
            source=CommittedFile(config_path, raw_config),
            workflow=CommittedFile(workflow_path, raw_workflow),
        ),
    )
    try:
        basis = inspect_close_evidence(historical, historical=True)
    except LocalCompletionHold as error:
        raise SignoffRefused(str(error)) from error
    if (
        basis.proof is None
        or basis.proof.digest != receipt.delivery_digest
        or receipt.proof_refs
        != _close_references(
            historical,
            basis.proof_refs,
            receipt.retro,
            receipt.retro_digest,
            _close_path(receipt.story, receipt.operation),
        )
        or basis.local_phase_use is None
    ):
        raise SignoffRefused("The retained ordinary delivery or close proof changed.")


def _replay(view, retro: RetroInput, identity: str) -> OperationResult:
    path = _close_path(view.story, identity)
    blobs = view.repo.read_blobs(view.snapshot.tree, (path, retro.path))
    authored = blobs[retro.path]
    if blobs[path] is None or authored != retro.content:
        raise SignoffRefused(
            "The terminal story was closed by another request or its proof changed."
        )
    receipt = CloseReceipt.model_validate_json(blobs[path])
    if receipt.epic_metrics_digest is not None:
        metrics_path = report_path(view.story)
        metrics = view.repo.read_blobs(view.snapshot.tree, (metrics_path,))[
            metrics_path
        ]
        if (
            metrics is None
            or sha256(metrics).hexdigest() != receipt.epic_metrics_digest
        ):
            raise SignoffRefused(
                "The retained epic metrics report is missing or changed."
            )
    rows = [validate_envelope(raw) for raw in view.raw.splitlines(keepends=True)]
    batch = [row for row in rows if row.operation_id == identity]
    expected = {"core.signoff.recorded", "core.outcome.recorded", "core.state.changed"}
    attempt, generation = _coordinates(view)
    if attempt is not None:
        expected.update(
            ("core.attempt.closed", "core.attempt.clock.changed", "core.session.ended")
        )
    else:
        expected.add("core.guard.evaluated")
        if receipt.epic_metrics_digest is None:
            raise SignoffRefused("Epic sign-off has no retained metrics receipt.")

    ordinary = [row for row in batch if row.type != "core.action.pending"]
    by_type = {row.type: row for row in ordinary}
    if not expected.issubset(by_type) or len(by_type) != len(ordinary):
        raise SignoffRefused("The exact closeout batch cannot be reconstructed.")
    from aitm_core.housekeeping.routes import retained

    retained(view.repo, view.snapshot, receipt)
    retained_actions = tuple(
        (row.id, ActionScope.model_validate_json(dumps(row.data)))
        for row in batch
        if row.type == "core.action.pending"
    )
    expected_actions = tuple(
        (f"{identity}:action:{scope.action_id}:{view.story}", scope)
        for scope in receipt.pending_actions
    )
    signed = Signoff.model_validate_json(dumps(by_type["core.signoff.recorded"].data))
    outcome = OutcomeRecorded.model_validate_json(
        dumps(by_type["core.outcome.recorded"].data)
    )
    if attempt is None:
        guard = GuardEvaluated.model_validate_json(
            dumps(by_type["core.guard.evaluated"].data)
        )
        session_exact = (
            guard.ok
            and guard.operation == identity
            and guard.policy_digest == receipt.policy
            and guard.guard == HOSTED_DELIVERY.terminal_guard
            and guard.workflow == receipt.workflow
        )
    else:
        ended = SessionEnded.model_validate_json(
            dumps(by_type["core.session.ended"].data)
        )
        session_exact = (
            ended.session,
            ended.binding,
            ended.generation,
            ended.attempt,
        ) == (
            view.binding.session,
            view.binding.identity,
            receipt.generation,
            receipt.attempt,
        )

    receipt_ref = f"close-receipt:{sha256(receipt.content).hexdigest()}"
    if (
        (signed.retro, signed.confidence, signed.by)
        != (retro.path, retro.confidence, retro.by)
        or signed.verdict
        != ("delivered" if receipt.disposition == "delivered" else "not-delivered")
        or (outcome.phase, outcome.workflow, outcome.disposition, outcome.proof_refs)
        != (
            "close",
            receipt.workflow,
            receipt.disposition,
            (*receipt.proof_refs, receipt_ref),
        )
        or not session_exact
        or (
            receipt.operation,
            receipt.story,
            receipt.attempt,
            receipt.generation,
            receipt.author,
            receipt.retro_digest,
            receipt.confidence,
        )
        != (
            identity,
            view.story,
            attempt,
            generation,
            retro.by,
            retro.digest,
            retro.confidence,
        )
        or retained_actions != expected_actions
        or receipt.content != blobs[path]
        or receipt.retro != retro.path
        or view.life.workflow_state != receipt.workflow
        or view.life.transitions[-1].disposition != receipt.disposition
    ):
        raise SignoffRefused("The exact closeout batch cannot be reconstructed.")
    if receipt.expansion_origin is not None:
        related_path = story_event_path(receipt.expansion_origin)
        related = view.repo.read_blobs(view.snapshot.tree, (related_path,))[
            related_path
        ]
        if related is None:
            raise SignoffRefused("The retained expansion resolution is missing.")
        related_rows = [
            row
            for raw in related.splitlines(keepends=True)
            if (row := validate_envelope(raw)).operation_id == identity
        ]
        if (
            tuple(row.type for row in related_rows)
            != (
                "core.link.changed",
                "core.expansion.resolved",
                "core.attempt.clock.changed",
            )
            or related_rows[1].data.get("child") != view.story
            or related_rows[1].data.get("proof_refs") != [path]
        ):
            raise SignoffRefused(
                "The retained expansion resolution disagrees with the closeout."
            )
    if receipt.recovery_work is not None:
        checkpoint = read_terminal_checkpoint(
            view.authority.workspace.installation,
            checked=view.checked,
            snapshot=view.snapshot,
            story=view.story,
        )
        if (
            not isinstance(checkpoint, TerminalCheckpoint)
            or checkpoint.receipt != receipt
        ):
            raise SignoffRefused("The exact terminal work checkpoint is unavailable.")
    reason = f"Retained exact sign-off for {receipt.disposition}."
    if view.life.kind == "spike" and receipt.disposition == "delivered":
        archive = _historical_archive(view, receipt, min(row.sequence for row in batch))
        reason += f" Historical archive digest {archive}."
    elif view.life.kind in {"story", "defect"} and receipt.disposition == "delivered":
        _historical_local(view, receipt, min(row.sequence for row in batch))
    return _result(view, identity, LocalOutcome.COMPLETED, reason)


def _workflow(view):
    profile = load_profile(view.policy)
    source = view.life.workflow_state
    target = profile.lifecycle.terminal
    edge = next(
        (
            item
            for item in profile.ordinary_edges
            if (item.source, item.target, item.operation)
            == (source.state_id, target, HOSTED_DELIVERY.finalize)
            and (
                not item.prepare
                or not local_code(
                    view.authority.workspace.installation, view.policy, view.life.kind
                )
            )
        ),
        None,
    )
    if edge is None or (source.workflow_id, source.revision) != (
        profile.id,
        profile.source.digest,
    ):
        raise SignoffRefused("The committed workflow has no current sign-off edge.")
    destination = WorkflowObservation(
        workflow_id=profile.id,
        revision=profile.source.digest,
        state_id=target,
        label=next(row.label for row in profile.states if row.id == target),
        terminal=True,
    )
    return profile, edge, destination


def _guards(
    view,
    profile,
    edge,
    basis: CloseEvidence,
    disposition,
    retro: RetroInput,
    *,
    aggregate=None,
    traversal=None,
):
    previous = next(row for row in profile.states if row.id == edge.source)
    target = next(row for row in profile.states if row.id == edge.target)
    story_path = story_event_path(view.story)
    blobs = view.repo.read_blobs(
        view.snapshot.tree, (story_path, *(item.path for item in basis.reads))
    )
    requested = (
        *(("onExit", flag) for flag in previous.on_exit),
        *(("edge", flag) for flag in edge.guards),
        *(("onEnter", flag) for flag in target.on_enter),
    )
    reads = []
    from aitm_core.machine.housekeeping import CHECKS

    for phase, identifier in requested:
        if identifier in CHECKS:
            if traversal is None:
                raise ReviewUnavailable(f"{identifier} missing trusted evidence")
            decision = traversal().step(identifier, phase)
            if decision.status == "blocked":
                raise SignoffRefused(decision.reason)
            if decision.status != "pass":
                raise ReviewUnavailable(decision.reason)
            continue
        builtin = (
            aggregate
            if aggregate is not None and identifier in KIND_EXIT_RULES
            else evaluate_completion_exit(identifier, basis, disposition, retro)
        )
        if builtin is not None:
            if builtin.status == "blocked":
                raise SignoffRefused(builtin.code)
            if builtin.status == "unavailable":
                raise ReviewUnavailable(builtin.code)
            reads.extend(builtin.reads)
            continue
        check = view.authority.ports.story_exit_guards
        call = GuardCall(
            identifier,
            1,
            phase,
            view.snapshot,
            view.life,
            edge,
            blobs,
            view.policy.source.digest,
        )
        result = check(call) if callable(check) else None
        if not isinstance(result, GuardDecision) or result.status != "pass":
            raise ReviewUnavailable(
                f"Required closeout guard is unavailable or refused: {identifier}."
            )
        reads.extend(result.reads)
    return tuple(reads)


def _aggregate_close(view, edge) -> GuardDecision:
    paths = tuple(
        dict.fromkeys(
            (
                story_event_path(view.story),
                *(item.path for item in view.life.accepted_documents.values()),
                *(
                    story_event_path(number)
                    for number in view.life.relationships.children
                ),
            )
        )
    )
    blobs = dict(view.repo.read_blobs(view.snapshot.tree, paths))
    proof_paths = delivery_evidence_paths(view.life, blobs)
    blobs.update(view.repo.read_blobs(view.snapshot.tree, proof_paths))
    call = GuardCall(
        HOSTED_DELIVERY.terminal_guard,
        1,
        "edge",
        view.snapshot,
        view.life,
        edge,
        blobs,
        view.policy.source.digest,
    )
    result = evaluate_kind_guard(
        call, source=None, aggregate=view.authority.ports.aggregate_evidence
    )
    if result.status == "blocked":
        raise SignoffRefused(result.code)
    if result.status != "pass":
        raise ReviewUnavailable(result.code)
    return result


def _related(view, context, disposition, rows, close_path):
    if disposition != "delivered" or not view.life.relationships.blocking:
        return None, (), ()
    graph = read_graph(view.repo, view.snapshot)
    origins = []
    for number in view.life.relationships.blocking:
        related = graph.states.get(number)
        active = current_attempt(related) if related is not None else None
        if (
            active is not None
            and not active.closed
            and expansion_child(related, active.started.attempt) == view.story
        ):
            origins.append((number, related, active))
    if not origins:
        return None, (), ()
    if len(origins) != 1:
        raise SignoffRefused("No unique origin owns the required expansion resolution.")
    number, state, attempt = origins[0]
    path = story_event_path(number)
    raw = graph.logs[path]
    left, right = graph.stories[number].relationships, view.life.relationships
    if attempt.clock_mode != "expansion-paused" or view.story not in left.blocked_by:
        raise SignoffRefused(
            "The linked expansion is no longer eligible for atomic resolution."
        )
    proof = ExpansionResolved(
        attempt=attempt.started.attempt,
        generation=attempt.generation,
        child=view.story,
        dependency=view.story,
        disposition="delivered",
        proof_refs=(close_path,),
    )
    clock = ClockChanged(
        attempt=attempt.started.attempt,
        generation=attempt.generation,
        cause_event_id=f"{context.operation}:expansion-delivered:{number}",
        **{"from": "expansion-paused", "to": "active"},
        observed_at=datetime.fromisoformat(context.stamp),
        used_millis=attempt.used_millis,
    )
    rows.append(
        (
            "core.link.changed",
            LinkChange(
                before=right,
                after=right.model_copy(
                    update={
                        "blocking": tuple(
                            item for item in right.blocking if item != number
                        )
                    }
                ),
            ),
            "resolve-origin-link",
        )
    )
    event = _append(
        context,
        state,
        raw,
        [
            (
                "core.link.changed",
                LinkChange(
                    before=left,
                    after=left.model_copy(
                        update={
                            "blocked_by": tuple(
                                item for item in left.blocked_by if item != view.story
                            )
                        }
                    ),
                ),
                "resolve-child-link",
            ),
            ("core.expansion.resolved", proof, "expansion-delivered"),
            ("core.attempt.clock.changed", clock, "expansion-clock"),
        ],
    )
    return (
        number,
        (event,),
        (ReadExpectation(path=path, digest=sha256(raw).hexdigest()),),
    )


def qualified_related_closeout(operation, origin: int, child: int | None) -> bool:
    """Allow only the existing delivered-child expansion boundary through C31 pause."""
    if operation.intent.kind != "closeout.signoff" or child is None:
        return False
    by_story = {
        item.story: tuple(validate_envelope(raw) for raw in item.records)
        for item in operation.change.events
    }
    parent = by_story.get(origin, ())
    sibling = by_story.get(child, ())
    return (
        tuple(row.type for row in parent)
        == (
            "core.link.changed",
            "core.expansion.resolved",
            "core.attempt.clock.changed",
        )
        and parent[1].data.get("child") == child
        and parent[1].data.get("disposition") == "delivered"
        and any(
            row.type == "core.state.changed"
            and row.data.get("disposition") == "delivered"
            for row in sibling
        )
    )


def _deduplicate_reads(reads):
    pinned = {}
    for item in reads:
        if item.path in pinned and pinned[item.path] != item:
            raise SignoffRefused(
                "Closeout evidence changed between predecessor checks."
            )
        pinned[item.path] = item
    return tuple(pinned.values())


def _disposition(
    basis: CloseEvidence, mode: str, explicit: bool
) -> Literal["delivered", "unverified"] | None:
    if basis.proof is None:
        return "unverified" if explicit and mode == "advisory" else None
    if explicit:
        raise SignoffRefused("Verified delivery requires a delivered sign-off.")
    return "delivered"


def _spike_write_requirement(
    view, basis: CloseEvidence, retro: RetroInput
) -> str | None:
    current = inspect_spike_close_evidence(view)
    if current != basis:
        return (current.requirement or EvidenceRequirement.DELIVERY).value
    try:
        authored, _ = read_stable_workspace(view.repo.root, retro.path)
    except (OSError, BindingConflict):
        return "authored-retrospective-required"
    return None if authored == retro.content else "authored-retrospective-required"


def _local_close_write_requirement(view, basis, retro) -> str | None:
    try:
        retained = inspect_close_evidence(view)
        authored, _ = read_stable_workspace(view.repo.root, retro.path)
    except (OSError, ValueError, GitCommandError) as error:
        return str(error)
    if retained != basis or authored != retro.content:
        return "local-closeout-read-set-changed"
    return None


def _sign(view, retro: RetroInput, identity: str) -> tuple[OperationResult, bool]:
    """Return the operation result and whether its conflict may be retried."""
    if view.life.workflow_state.terminal:
        return _replay(view, retro, identity), False
    from aitm_core.delivery.recovery import (
        RecoveryDeliveryView,
        recovery_clock_eligible,
    )

    recovery = isinstance(view, RecoveryDeliveryView)
    if recovery and retro.advisory_unverified:
        raise SignoffRefused(
            "An evidence recovery holder cannot sign off a second unverified close."
        )
    attempt = view.attempt
    if (
        attempt is not None
        and (
            attempt.closed
            or not (
                recovery_clock_eligible(view.recovery.mode, attempt.clock_mode)
                if recovery
                else attempt.clock_mode in ("active", "review-stopped")
            )
            or any(rows[-1].phase != "finished" for rows in attempt.executions.values())
        )
    ) or _pending_authority(view.state):
        raise SignoffRefused(
            "Unresolved attempt or execution authority fences sign-off."
        )
    profile, edge, destination = _workflow(view)
    mode = view.policy.config.enforcement.mode
    aggregate = None
    if view.life.kind == "epic":
        if attempt is not None or retro.advisory_unverified:
            raise SignoffRefused(
                "Epic sign-off requires verified aggregate delivery without an implementation attempt."
            )
        aggregate = _aggregate_close(view, edge)
        basis = CloseEvidence(
            reads=aggregate.reads, proof_refs=(f"aggregate:{aggregate.code}",)
        )
        disposition = "delivered"
    else:
        basis = inspect_close_evidence(view)
        if (
            view.life.kind == "spike"
            and basis.proof is None
            and archive_attempt_deliveries(view)
        ):
            assert basis.requirement is not None
            return (
                _result(
                    view,
                    identity,
                    LocalOutcome.UNAVAILABLE,
                    basis.requirement.value,
                    (basis.requirement.value,),
                ),
                False,
            )
        disposition = _disposition(basis, mode, retro.advisory_unverified)
        if (
            disposition == "unverified"
            and view.life.kind in {"story", "defect"}
            and hosted_enrollment_paths(view)
        ):
            basis = CloseEvidence(requirement=EvidenceRequirement.DELIVERY)
            disposition = None
        if disposition is None:
            assert basis.requirement is not None
            return (
                _result(
                    view,
                    identity,
                    LocalOutcome.UNAVAILABLE,
                    basis.requirement.value,
                    (basis.requirement.value,),
                ),
                False,
            )
    from aitm_core.housekeeping.routes import close_route
    from aitm_core.providers.housekeeping import Hold

    traversal = None
    manifest = None
    endpoint = None

    def prepare_checks():
        nonlocal traversal
        if traversal is None:
            traversal = close_route(
                view,
                profile,
                edge,
                identity,
                basis,
                aggregate,
                retro,
                disposition,
                _coordinates(view)[1],
                recovery,
            )
        return traversal

    try:
        guard_reads = _guards(
            view,
            profile,
            edge,
            basis,
            disposition,
            retro,
            aggregate=aggregate,
            traversal=prepare_checks,
        )
    except Hold as exc:
        raise ReviewUnavailable(str(exc)) from exc
    if traversal:
        try:
            if view.authority.require() != view.binding:
                raise Hold("signing authority changed before seal")
            manifest = traversal.seal()
        except Hold as exc:
            raise ReviewUnavailable(str(exc)) from exc
        view = replace(view, snapshot=traversal.intent.journal.snapshot)
        endpoint = datetime.fromtimestamp(traversal.intent.scope.cutoff / 1000, UTC)
    context = EventContext(
        identity,
        view.authority.owner,
        datetime.now(UTC).isoformat(),
        view.policy.source.digest,
    )
    close_path = _close_path(view.story, identity)
    metrics_path = report_path(view.story) if view.life.kind == "epic" else None
    if metrics_path == retro.path:
        raise SignoffRefused(
            "Epic-aggregate-metrics.md is reserved for generated metrics."
        )
    prior_paths = (
        (retro.path, close_path, metrics_path)
        if metrics_path
        else (retro.path, close_path)
    )
    prior = view.repo.read_blobs(view.snapshot.tree, prior_paths)
    if prior[close_path] is not None or prior[retro.path] not in (None, retro.content):
        raise SignoffRefused(
            "The retrospective or close receipt already has conflicting bytes."
        )
    references = _close_references(
        view, basis.proof_refs, retro.path, retro.digest, close_path
    )
    attempt_key, generation = _coordinates(view)
    report = (
        engagement(
            attempt,
            tuple(
                item
                for fact in facts(view.state, "core.activity.recorded")
                if (item := retained_activity(fact)) is not None
            ),
            as_of=datetime.fromisoformat(context.stamp),
        )
        if attempt is not None
        else None
    )
    outcome = build_close_outcome(
        CloseOutcomeInput(
            destination,
            disposition,
            report.measured_millis if report is not None else None,
            report is not None and not report.unknown,
            references,
        )
    )
    metrics = None
    metrics_reads = ()
    retired_metrics = None
    if metrics_path is not None:
        metrics, metrics_reads = build_report(
            view, outcome, endpoint or datetime.fromisoformat(context.stamp)
        )
        previous_metrics = prior[metrics_path]
        if previous_metrics is not None and previous_metrics != metrics:
            previous_digest = sha256(previous_metrics).hexdigest()
            archive = str(
                PurePosixPath(metrics_path).parent
                / "epic-metrics-history"
                / f"{previous_digest}.md"
            )
            archived = view.repo.read_blobs(view.snapshot.tree, (archive,))[archive]
            if archived not in (None, previous_metrics):
                raise SignoffRefused(
                    "Prior epic metrics has a conflicting history entry."
                )
            prior[archive] = archived
            if archived is None:
                retired_metrics = BlobWrite(path=archive, content=previous_metrics)
        references = (*references, metrics_path)
    sign = Signoff(
        retro=retro.path,
        confidence=retro.confidence,
        verdict="delivered" if disposition == "delivered" else "not-delivered",
        by=retro.by,
    )
    terminal = StateChange(
        **{"from": view.life.workflow_state, "to": destination},
        edge=WorkflowEdge(
            id=HOSTED_DELIVERY.finalize,
            workflow_id=profile.id,
            revision=profile.source.digest,
            source=edge.source,
            target=edge.target,
            kind="terminal",
        ),
        mode=mode,
        attempt=attempt_key,
        disposition=disposition,
    )
    rows = [
        ("core.signoff.recorded", sign, "signoff"),
        ("core.outcome.recorded", outcome, "outcome"),
        ("core.state.changed", terminal, "done"),
    ]
    if attempt is not None:
        rows.extend(_stop_rows(context, view.story, attempt, "signoff", disposition))
        ended = SessionEnded(
            session=view.binding.session,
            generation=generation,
            attempt=attempt_key,
            binding=view.binding.identity,
            reason="signoff",
        )
        rows.append(("core.session.ended", ended, "end-session"))
    pending = []
    action_scopes = []
    if disposition == "delivered":
        registry = load_extensions(
            view.policy,
            view.authority.ports.extension_declarations,
            builtins=(PROJECTION,),
        )
        node = next(
            state for state in profile.states if state.id == destination.state_id
        )
        for identifier in node.action:
            registration = registry.resolve(identifier, placement="action").registration
            if registration is None:
                raise SignoffRefused(f"Terminal action is unavailable: {identifier}.")
            if registration == PROJECTION and traversal and traversal.batch is not None:
                # The project has already been updated. Record the actual readback
                # in this signoff instead of queuing a second projection audit.
                from aitm_core.housekeeping.audit import audit

                if not audit(traversal.intent.scope, traversal.ports).ok:
                    raise ReviewUnavailable("Terminal project readback failed.")
                continue
            if (
                isinstance(registration, CapabilitySlot)
                and registration.execution == "queued"
                and (
                    not registration.scope.story_kinds
                    or view.life.kind in registration.scope.story_kinds
                )
            ):
                label = f"action:{identifier}"
                scope = pending_scope(
                    registry,
                    registration,
                    identity,
                    attempt_key,
                    destination,
                )
                rows.append(("core.action.pending", scope, label))
                action_scopes.append(scope)
                pending.append(f"{identity}:{label}:{view.story}")
    origin, siblings, related_reads = _related(
        view, context, disposition, rows, close_path
    )
    if recovery and (origin is not None or siblings or related_reads):
        raise SignoffRefused(
            "Recovery sign-off requires one exact independent closure."
        )
    recovery_work = None
    if (
        disposition == "unverified"
        and profile is not None
        and not (action_scopes or pending)
        and not (
            origin
            or siblings
            or related_reads
            or basis.reads
            or guard_reads
            or metrics_reads
        )
    ):
        recovery_work = observe_terminal_work(view, profile)
    receipt = CloseReceipt(
        operation=identity,
        housekeeping=manifest,
        story=view.story,
        attempt=attempt_key,
        generation=generation,
        policy=context.policy_digest,
        workflow=destination,
        disposition=disposition,
        retro=retro.path,
        retro_digest=retro.digest,
        confidence=retro.confidence,
        author=retro.by,
        delivery_digest=basis.proof.digest if basis.proof is not None else None,
        proof_refs=references,
        expansion_origin=origin,
        epic_metrics_digest=sha256(metrics).hexdigest()
        if metrics is not None
        else None,
        pending_actions=tuple(action_scopes),
        recovery_work=recovery_work,
        recovery_delivery=basis.proof.review.recovery if recovery else None,
        recovery_guard_reads=guard_reads if recovery else (),
    )
    outcome = outcome.model_copy(
        update={
            "proof_refs": (
                *references,
                f"close-receipt:{sha256(receipt.content).hexdigest()}",
            )
        }
    )
    rows[1] = ("core.outcome.recorded", outcome, "outcome")
    reads = _deduplicate_reads(
        (
            ReadExpectation(
                path=story_event_path(view.story), digest=sha256(view.raw).hexdigest()
            ),
            *(
                ReadExpectation(
                    path=path,
                    digest=sha256(raw).hexdigest() if raw is not None else None,
                )
                for path, raw in prior.items()
            ),
            *basis.reads,
            *related_reads,
            *guard_reads,
            *metrics_reads,
        )
    )
    if recovery_work is not None:
        reads = terminal_close_reads(
            story_event_path(view.story),
            view.raw,
            retro.path,
            prior[retro.path],
            close_path,
            recovery_work.plan.read,
        )
    writes = (BlobWrite(path=close_path, content=receipt.content),)
    if traversal and traversal.manifest is not None:
        writes = (*writes, traversal.manifest)
        reads = (*reads, ReadExpectation(path=traversal.manifest.path, digest=None))
    if prior[retro.path] is None:
        writes = (*writes, BlobWrite(path=retro.path, content=retro.content))
    if (
        metrics_path is not None
        and metrics is not None
        and prior[metrics_path] != metrics
    ):
        writes = (*writes, BlobWrite(path=metrics_path, content=metrics))
    if retired_metrics is not None:
        writes = (*writes, retired_metrics)
    guards = ()
    if aggregate is not None:
        guard = GuardEvaluated(
            operation=identity,
            read_set_digest=RelatedWriteSet(read_set=reads).read_set_digest,
            policy_digest=context.policy_digest,
            workflow=destination,
            slot="edge",
            guard=HOSTED_DELIVERY.terminal_guard,
            guard_version="1",
            ok=True,
            code=aggregate.code,
            reason=aggregate.reason,
            mode=mode,
        )
        guards = (guard,)
        rows.insert(2, ("core.guard.evaluated", guard, "aggregate-close"))
    operation = Operation(
        operation_id=identity,
        owner=view.authority.owner,
        policy_digest=context.policy_digest,
        category=OperationCategory.NORMAL,
        intent=FinalizationIntent(
            kind="closeout.signoff",
            version=1,
            related_preconditions=reads,
            payload=receipt.content,
        ),
        change=RelatedWriteSet(
            read_set=reads,
            writes=writes,
            events=(
                _append(context, view.state, view.raw, rows, include_null_data=True),
                *siblings,
            ),
        ),
        pending_actions=tuple(pending),
        guards=guards,
    )

    requirement: str | None = None

    def authorize(owner, change):
        nonlocal requirement
        allowed = (owner, change) == (operation.owner, operation.change)
        if allowed and recovery:
            from aitm_core.delivery.recovery import authorize_recovery_close

            return authorize_recovery_close(view, retro, basis)
        if allowed and recovery_work is not None:
            try:
                authored, _ = read_stable_workspace(view.repo.root, retro.path)
                current = (
                    view.authority.require() == view.binding
                    and authored == retro.content
                    and observe_terminal_work(view, profile) == recovery_work
                )
            except (OSError, ValueError, GitCommandError):
                current = False
            if not current:
                return WriteAuthorization(
                    allowed=False,
                    origin=AuthorityOrigin.REGISTERED,
                    reason=SOURCE_CHANGED,
                )
        elif allowed:
            try:
                allowed = view.authority.require() == view.binding
            except BindingConflict:
                if view.life.kind != "spike":
                    raise
                allowed = False
        if allowed and view.life.kind == "spike":
            requirement = _spike_write_requirement(view, basis, retro)
        if allowed and basis.local_phase_use is not None:
            requirement = _local_close_write_requirement(view, basis, retro)
        return WriteAuthorization(
            allowed=allowed and requirement is None,
            origin=AuthorityOrigin.REGISTERED,
            reason=requirement,
        )

    result = mutate(
        view.authority.workspace.installation,
        operation,
        view.snapshot,
        ports=replace(view.authority.ports, write_authorization=authorize),
    )
    if (
        traversal
        and traversal.batch is not None
        and result.command.publication == PublicationOutcome.VERIFIED
        and result.command.local == LocalOutcome.COMPLETED
    ):
        traversal.batch.published()
    if recovery:
        if result.reason is not None and result.command.local != LocalOutcome.COMPLETED:
            result = replace(
                result,
                command=result.command.model_copy(
                    update={
                        "evidence": tuple(
                            dict.fromkeys((*result.command.evidence, result.reason))
                        )
                    }
                ),
            )
        return result, False
    if recovery_work is not None:
        # Do not reload after proposing a pin. A fresh observation may omit it.
        outcome = result.command.local
        if outcome == LocalOutcome.REFUSED and result.reason == SOURCE_CHANGED:
            outcome = LocalOutcome.CONFLICT
        if outcome == LocalOutcome.CONFLICT:
            evidence = result.command.evidence
            if result.reason is not None and result.reason not in evidence:
                evidence = (*evidence, result.reason)
            result = replace(
                result,
                command=result.command.model_copy(
                    update={"local": outcome, "evidence": evidence}
                ),
            )
        return result, False
    if result.command.local == LocalOutcome.REFUSED and requirement is not None:
        result = replace(
            result,
            command=result.command.model_copy(
                update={
                    "local": LocalOutcome.CONFLICT
                    if basis.local_phase_use is not None
                    else LocalOutcome.UNAVAILABLE,
                    "pending": (*result.command.pending, requirement),
                    "evidence": (*result.command.evidence, requirement),
                }
            ),
            reason=requirement,
        )
    return result, True


def signoff(authority: ReviewAuthority, retro: RetroInput) -> OperationResult:
    """Restartable atomic closeout of an exact authored request."""
    if (retro.story, retro.by.session) != (authority.story, authority.session):
        raise SignoffRefused(
            "The retrospective author does not match the scoped agent session."
        )
    with authority.workspace.lock():
        for _ in range(3):
            try:
                view = _load(authority, allow_closed=True, allow_epic=True)
            except MissingReviewCapsule as error:
                if error.terminal:
                    raise SignoffRefused(str(error)) from error
                raise ReviewUnavailable(
                    EvidenceRequirement.EFFECTIVE_REVIEW.value
                ) from error
            except SourceReviewRefusal:
                binding = authority.require()
                if binding.purpose != BindingPurpose.EVIDENCE:
                    raise
                from aitm_core.delivery.recovery import sign_recovery

                return sign_recovery(authority, binding, retro)
            result, retryable = _sign(view, retro, _identity(view, retro))
            if (
                not retryable
                or result.command.local != LocalOutcome.CONFLICT
                or result.command.recovery is not None
            ):
                return result
        return result

"""Rebuild the current closeout basis from exact authoritative records."""

from dataclasses import dataclass
from enum import StrEnum
from hashlib import sha256

from aitm_core.delivery.hosted_receipt import read_hosted_validation
from aitm_core.delivery.observe import (
    DeliveryInputs,
    DeliveryObservation,
    observe_delivery,
    verify_integration,
)
from aitm_core.delivery.proofs import VerifiedDeliveryProof
from aitm_core.delivery.record import (
    ArchiveFailure,
    archive_basis,
    archive_review,
    delivery_proof_path,
    read_archive_delivery_proof,
    read_delivery_proof,
)
from aitm_core.machine.completion_guards import (
    candidate_admission_matches,
    local_completion_phase,
    prior_review_entry,
    retained_local_phase,
)
from aitm_core.machine.guards import GuardDecision
from aitm_core.machine.obligations import HOSTED_DELIVERY
from aitm_core.models.attempts import BindingPurpose, ExecutionCandidate
from aitm_core.models.common import CommandResult, LocalOutcome, PublicationOutcome
from aitm_core.models.evidence import DeliveryVerified, LocalDeliveryPhaseUse
from aitm_core.models.operations import ReadExpectation, story_event_path
from aitm_core.models.source_review import CodeReviewSource, SourceReviewRecord
from aitm_core.models.verification import CaptureManifest
from aitm_core.reviews.activation import (
    ReviewAuthority,
    ReviewUnavailable,
    _load,
    _reconcile,
    reconcile_review,
)
from aitm_core.reviews.source import capsule_path
from aitm_core.rules.trips import expansion_child
from aitm_core.store.backend import OperationResult
from aitm_core.store.objects import GitCommandError
from aitm_core.store.workspace import BindingConflict
from aitm_core.verification.guards import latest_managed_pre_push
from aitm_core.verification.local_candidate import local_code, read_local_effectiveness


class EvidenceRequirement(StrEnum):
    MANAGED_RERUN = "managed-verification-rerun-required"
    EFFECTIVE_REVIEW = "effective-independent-review-required"
    LIFECYCLE = "prior-lifecycle-evidence-required"
    CANDIDATE = "review-admission-candidate-mismatch"
    DELIVERY = "verified-delivery-required"
    EXPANSION = "expansion-resolution-required"


@dataclass(frozen=True, slots=True)
class CloseEvidence:
    proof: VerifiedDeliveryProof | None = None
    requirement: EvidenceRequirement | None = None
    reads: tuple[ReadExpectation, ...] = ()
    proof_refs: tuple[str, ...] = ()
    local_phase_use: LocalDeliveryPhaseUse | None = None


class LocalCompletionHold(ValueError):
    def __init__(self, code: str, *, refused: bool = False):
        super().__init__(code)
        self.outcome = LocalOutcome.REFUSED if refused else LocalOutcome.UNAVAILABLE


def inspect_close_evidence(view, *, historical: bool = False) -> CloseEvidence:
    """Resolve the current delivered close basis for the installed story kind."""
    from aitm_core.delivery.recovery import (
        RecoveryDeliveryView,
        inspect_recovery_close_evidence,
    )

    if isinstance(view, RecoveryDeliveryView):
        basis = inspect_recovery_close_evidence(view)
        if basis.proof is not None:
            try:
                read_hosted_validation(view, basis.proof)
            except (OSError, ValueError, GitCommandError):
                return CloseEvidence(requirement=EvidenceRequirement.DELIVERY)
        return basis
    if view.life.kind == "spike":
        return inspect_spike_close_evidence(view)
    active = view.attempt
    key = active.started.attempt
    policy = view.policy.source.digest
    if expansion_child(view.state, key) is not None:
        return CloseEvidence(requirement=EvidenceRequirement.EXPANSION)
    latest = latest_managed_pre_push(active)
    if (
        latest is None
        or (latest.phase, latest.outcome) != ("finished", "passed")
        or latest.candidate is None
        or latest.candidate.capture_manifest is None
        or latest.proof is None
        or (latest.authority_store, latest.authority_ref)
        != (view.binding.anchor.store_uuid, view.repo.ref)
    ):
        return CloseEvidence(requirement=EvidenceRequirement.MANAGED_RERUN)
    matched = [
        item
        for item in view.evidence.effective_reviews.values()
        if (item.attempt, item.generation, item.policy_digest)
        == (key, active.generation, policy)
    ]
    if len(matched) != 1 or active.clock_mode != "review-stopped":
        return CloseEvidence(requirement=EvidenceRequirement.EFFECTIVE_REVIEW)
    review = matched[0]
    held = view.capsules.get(review.review_id)
    recorded = view.evidence.reviews.get(review.review_id)
    activated = next(
        (
            row
            for row in reversed(view.evidence.facts.get("core.review.activated", ()))
            if row.payload == review
        ),
        None,
    )
    if (
        held is None
        or recorded is None
        or activated is None
        or review.activation_capture is None
    ):
        return CloseEvidence(requirement=EvidenceRequirement.EFFECTIVE_REVIEW)
    review_bytes, capsule = held
    if capsule.policy_digest != policy:
        return CloseEvidence(requirement=EvidenceRequirement.EFFECTIVE_REVIEW)
    source = SourceReviewRecord.model_validate_json(capsule.record)
    try:
        manifest = CaptureManifest.model_validate_json(capsule.source_bytes)
    except ValueError:
        return CloseEvidence(requirement=EvidenceRequirement.MANAGED_RERUN)
    verification_history = active.executions.get(capsule.execution_id, ())
    if not verification_history:
        return CloseEvidence(requirement=EvidenceRequirement.MANAGED_RERUN)
    tested = verification_history[-1]
    if (
        (manifest.story, manifest.attempt, manifest.generation, manifest.policy_digest)
        != (view.story, key, recorded.generation, policy)
        or manifest.content != capsule.source_bytes
        or manifest.source != review.source
        or (tested.phase, tested.outcome, tested.proof, tested.generation)
        != ("finished", "passed", capsule.execution_proof, recorded.generation)
        or tested.candidate is None
        or tested.candidate.source != manifest.source
        or tested.candidate.capture_manifest != manifest.digest
        or tested.action_key != "core.verify.local-pre-push"
        or (tested.authority_store, tested.authority_ref)
        != (view.binding.anchor.store_uuid, view.repo.ref)
        or manifest.authority_store != view.binding.anchor.store_uuid
    ):
        return CloseEvidence(requirement=EvidenceRequirement.MANAGED_RERUN)
    if (
        latest.proof not in review.proof_refs
        or latest.candidate.source != review.source
        or latest.candidate.capture_manifest != review.activation_capture
    ):
        return CloseEvidence(requirement=EvidenceRequirement.MANAGED_RERUN)
    predecessor = prior_review_entry(view, activated.envelope.sequence)
    if predecessor is None:
        return CloseEvidence(requirement=EvidenceRequirement.LIFECYCLE)
    candidate = ExecutionCandidate(
        source=review.source, capture_manifest=review.activation_capture
    )
    local = predecessor.payload.local_candidate_admission
    authority = getattr(view, "authority", None)
    local_route = authority is not None and local_code(
        authority.workspace.installation, view.policy, view.life.kind
    )
    effect = None
    if local_route or local is not None or review.local_candidate_admission is not None:
        if (
            not local_route
            or local is None
            or local != review.local_candidate_admission
            or predecessor.payload.slot != "onEnter"
            or (
                local.attempt,
                local.generation,
                local.binding,
                local.candidate,
                local.execution_id,
            )
            != (key, active.generation, active.binding, candidate, latest.execution_id)
            or (local.branch, local.policy_digest, local.workflow_digest)
            != (view.binding.branch, policy, view.policy.workflow.digest)
            or not isinstance(source.source, CodeReviewSource)
            or (
                source.source.repository,
                source.source.scope,
                source.source.base,
                source.source.head,
                source.source.tree,
                source.source.input_manifest,
            )
            != (
                local.repository,
                local.target,
                local.target_base.commit,
                candidate.source.commit,
                candidate.source.tree,
                candidate.capture_manifest,
            )
        ):
            raise LocalCompletionHold(EvidenceRequirement.CANDIDATE, refused=True)
        effect = read_local_effectiveness(
            view.authority.workspace.installation,
            snapshot=view.snapshot,
            state=view.state,
            admitted=local,
            before_sequence=predecessor.envelope.sequence,
        )
        if effect is None:
            return CloseEvidence(requirement=EvidenceRequirement.MANAGED_RERUN)
        if effect.execution != latest or effect.raw_manifest != capsule.source_bytes:
            raise LocalCompletionHold(EvidenceRequirement.CANDIDATE, refused=True)
    else:
        if not isinstance(
            source.source, CodeReviewSource
        ) or not candidate_admission_matches(
            predecessor.payload,
            source.source,
            attempt=key,
            generation=active.generation,
            candidate=candidate,
        ):
            return CloseEvidence(requirement=EvidenceRequirement.CANDIDATE)
        admission = predecessor.payload.candidate_admission
        if review.candidate_admission != admission or (
            admission is not None
            and (latest.execution_id, latest.proof, latest.candidate)
            != (admission.execution_id, admission.execution_proof, admission.candidate)
        ):
            return CloseEvidence(requirement=EvidenceRequirement.CANDIDATE)
    receipts = []
    delivery_rows = view.evidence.facts.get("core.delivery.verified", ())
    if effect is not None:
        delivery_rows = tuple(
            row for row in delivery_rows if row.payload.attempt == key
        )
        if len(delivery_rows) > 1:
            raise LocalCompletionHold("local-delivery-conflicting", refused=True)
    for row in delivery_rows:
        fact = row.payload
        if (
            not isinstance(fact, DeliveryVerified)
            or row.envelope.sequence <= activated.envelope.sequence
            or row.envelope.policy_digest != policy
            or (fact.attempt, fact.generation, fact.source)
            != (key, active.generation, review.source)
        ):
            if effect is not None:
                raise LocalCompletionHold(EvidenceRequirement.DELIVERY, refused=True)
            continue
        if fact.receipt_digest is None:
            continue
        path = delivery_proof_path(view.story, fact.receipt_digest)
        raw = view.repo.read_blobs(view.snapshot.tree, (path,))[path]
        proof = read_delivery_proof(raw, fact)
        if proof is None:
            if effect is not None and raw is not None:
                raise LocalCompletionHold(EvidenceRequirement.DELIVERY, refused=True)
            continue
        pinned = proof.review
        if (
            pinned.story,
            pinned.attempt,
            pinned.generation,
            pinned.review_id,
            pinned.activation_event,
            pinned.capsule_digest,
            pinned.policy_digest,
            pinned.activation_capture,
            pinned.reviewed,
            pinned.proof_refs,
        ) != (
            view.story,
            key,
            active.generation,
            review.review_id,
            activated.envelope.id,
            recorded.capsule_digest,
            policy,
            review.activation_capture,
            source.source,
            review.proof_refs,
        ) or proof.target != view.life.delivery_target:
            if effect is not None:
                raise LocalCompletionHold(EvidenceRequirement.DELIVERY, refused=True)
            continue
        try:
            hosted_reads = read_hosted_validation(view, proof)
        except (OSError, ValueError, GitCommandError):
            continue
        claim_read = None
        if proof.application is not None:
            from aitm_core.delivery.hosted import hosted_closeout_claim

            if (
                effect is not None
                or proof.application.equivalence.invalidated_admission != admission
            ):
                continue
            claim_read = hosted_closeout_claim(
                view, proof, before_sequence=row.envelope.sequence
            )
            if claim_read is None:
                continue
        receipts.append((proof, path, row.envelope, claim_read, hosted_reads))
    if len(receipts) != 1:
        return CloseEvidence(requirement=EvidenceRequirement.DELIVERY)
    proof, path, event, claim_read, hosted_reads = receipts[0]
    references = (
        f"review-entry:{predecessor.envelope.id}",
        f"review-activation:{activated.envelope.id}",
        latest.proof,
        f"delivery:{event.id}",
        path,
    )
    if proof.hosted_validation is not None:
        references = (
            *references,
            f"hosted-validation:{proof.hosted_validation.digest}",
        )
    reads = (
        ReadExpectation(
            path=capsule_path(view.story, review.review_id),
            digest=sha256(review_bytes).hexdigest(),
        ),
        ReadExpectation(path=path, digest=proof.digest),
    )
    if effect is None:
        if claim_read is not None:
            reads = (*reads, claim_read)
        if hosted_reads:
            try:
                origin = _retained_hosted_delivery(view, proof, event, hosted_reads)
            except (OSError, ValueError, GitCommandError):
                return CloseEvidence(requirement=EvidenceRequirement.DELIVERY)
            reads = (*reads, *hosted_reads, origin)
        return CloseEvidence(proof=proof, reads=reads, proof_refs=references)
    assert local is not None
    assert proof.result is not None
    if (
        proof.authority != "ordinary-git"
        or proof.method not in ("merge", "fast-forward")
        or proof.previous_target != local.target_base.commit
        or (proof.target.repository, proof.target.ref)
        != (local.repository, local.target)
        or proof.proof_refs
        != (f"git-reflog:{local.target}:{proof.previous_target}:{proof.result.commit}",)
    ):
        raise LocalCompletionHold(EvidenceRequirement.DELIVERY, refused=True)
    if not all(
        view.repo.has_regular_blob(view.snapshot.tree, read.path)
        for read in (*reads, effect.record_read)
    ):
        return CloseEvidence(requirement=EvidenceRequirement.DELIVERY)
    use = LocalDeliveryPhaseUse(delivery_event=event.id, receipt_digest=proof.digest)
    reads = (
        *reads,
        effect.record_read,
        _retained_local_delivery(view, proof, event, reads, related_reads=hosted_reads),
        *hosted_reads,
    )
    phase = retained_local_phase(view, use, event.sequence, reads)
    references = (*references, f"local-verification:{effect.marker.id}")
    if phase is not None:
        guard, operation_read = phase
        references = (*references, f"local-delivery-phase:{guard.id}")
        reads = (*reads, operation_read)
    _observe_local_close(view, proof, historical=historical)
    return CloseEvidence(proof, None, reads, references, use)


def _retained_hosted_delivery(view, proof, event, dependencies) -> ReadExpectation:
    """Pin the registered write and its exact hosted dependencies before Done."""
    from aitm_core.models.operations import AuthorityOrigin
    from aitm_core.store.git_backend import _Record, _record_path

    repo, snapshot = view.repo, view.snapshot
    path = _record_path(event.operation_id)
    receipt = delivery_proof_path(view.story, proof.digest)
    journal = story_event_path(view.story)
    if not repo.has_regular_blob(snapshot.tree, path):
        raise ValueError("Hosted delivery has no registered native receipt.")
    raw = repo.read_blobs(snapshot.tree, (path,))[path]
    if raw is None:
        raise ValueError("Hosted delivery has no registered native receipt.")
    record = _Record.model_validate_json(raw)
    origin = repo.record_origin(snapshot, path)
    parent = repo.read_tree(record.base)
    dependency_paths = tuple(read.path for read in dependencies)
    before = repo.read_blobs(parent.tree, (journal, receipt, path, *dependency_paths))
    after = repo.read_blobs(origin.tree, (journal, receipt, path))
    if (
        record.command.operation_id != event.operation_id
        or record.command.local != LocalOutcome.COMPLETED
        or record.authorization is None
        or not record.authorization.allowed
        or record.authorization.origin != AuthorityOrigin.REGISTERED
        or repo.parent(origin) != parent.revision
        or repo.is_ancestor(origin.revision, snapshot.revision) is not True
        or before[journal] is None
        or before[path] is not None
        or before[receipt] is not None
        or after[journal]
        != before[journal].removesuffix(b"\n")
        + b"\n"
        + event.raw_record.removesuffix(b"\n")
        + b"\n"
        or after[path] != raw
        or after[receipt] != proof.content
        or any(
            before[read.path] is None
            or sha256(before[read.path]).hexdigest() != read.digest
            for read in dependencies
        )
    ):
        raise ValueError("Hosted delivery native receipt custody disagrees.")
    return ReadExpectation(path=path, digest=sha256(raw).hexdigest())


def _retained_local_delivery(
    view, proof, event, proof_reads, *, related_reads=()
) -> ReadExpectation:
    """Verify the original registered C39 observation and its exact Git postimage."""
    from aitm_core.models.operations import (
        AuthorityOrigin,
        BlobWrite,
        EventAppend,
        FinalizationIntent,
        Operation,
        OperationCategory,
        RelatedWriteSet,
    )
    from aitm_core.store.git_backend import _Record, _record_path

    repo, snapshot = view.repo, view.snapshot
    path = _record_path(event.operation_id)
    raw = repo.read_blobs(snapshot.tree, (path,))[path]
    if raw is None or not repo.has_regular_blob(snapshot.tree, path):
        raise LocalCompletionHold(EvidenceRequirement.DELIVERY)
    record = _Record.model_validate_json(raw)
    origin = repo.record_origin(snapshot, path)
    parent = repo.read_tree(record.base)
    journal = story_event_path(view.story)
    capsule, receipt = proof_reads
    base = repo.read_blobs(parent.tree, (journal, capsule.path, receipt.path, path))
    after = repo.read_blobs(origin.tree, (journal, receipt.path))
    before = base[journal]
    raw_event = event.raw_record.removesuffix(b"\n")
    if (
        before is None
        or any(base[name] is not None for name in (receipt.path, path))
        or base[capsule.path] is None
        or sha256(base[capsule.path]).hexdigest() != capsule.digest
        or repo.parent(origin) != parent.revision
        or repo.is_ancestor(origin.revision, snapshot.revision) is not True
        or after[journal] != before.removesuffix(b"\n") + b"\n" + raw_event + b"\n"
        or after[receipt.path] != proof.content
        or record.command.operation_id != event.operation_id
        or record.command.local != LocalOutcome.COMPLETED
        or record.authorization is None
        or not record.authorization.allowed
        or record.authorization.origin != AuthorityOrigin.REGISTERED
        or event.actor != view.authority.owner.actor
    ):
        raise LocalCompletionHold(EvidenceRequirement.DELIVERY, refused=True)
    reads = (
        ReadExpectation(path=journal, digest=sha256(before).hexdigest()),
        capsule,
        ReadExpectation(path=receipt.path, digest=None),
        *related_reads,
    )
    operation = Operation(
        operation_id=event.operation_id,
        owner=view.authority.owner,
        policy_digest=event.policy_digest,
        category=OperationCategory.NORMAL,
        intent=FinalizationIntent(
            kind="delivery.observe",
            version=1,
            related_preconditions=reads,
            payload=proof.content,
        ),
        change=RelatedWriteSet(
            read_set=reads,
            writes=(BlobWrite(path=receipt.path, content=proof.content),),
            events=(EventAppend(story=view.story, records=(raw_event,)),),
        ),
    )
    if operation.request_digest != record.request_digest:
        raise LocalCompletionHold(EvidenceRequirement.DELIVERY, refused=True)
    return ReadExpectation(path=path, digest=sha256(raw).hexdigest())


def _observe_local_close(view, proof, *, historical: bool) -> None:
    repo, result = view.repo, proof.result
    inputs = DeliveryInputs(
        target=proof.target,
        previous_target=proof.previous_target,
        merge_base=proof.merge_base,
        method=proof.method,
        review=proof.review,
    )
    try:
        if historical:
            observed = verify_integration(
                repo,
                inputs,
                DeliveryObservation(
                    target=proof.target,
                    previous=proof.previous_target,
                    result=result.commit,
                    method=proof.method,
                    authority="git-reflog",
                    proof_refs=proof.proof_refs,
                ),
            )
        else:
            target = repo.require_direct_ref(proof.target.ref)
            if target != result.commit:
                if repo.is_ancestor(result.commit, target) is True:
                    raise LocalCompletionHold("local-delivery-result-advanced")
                raise LocalCompletionHold(EvidenceRequirement.DELIVERY, refused=True)
            reviewed = proof.review.reviewed
            if (
                repo.require_direct_ref(view.binding.branch) != reviewed.head
                or repo.read_head() != reviewed.head
                or repo.commit_tree_oid(reviewed.head) != reviewed.tree
            ):
                raise LocalCompletionHold(EvidenceRequirement.CANDIDATE, refused=True)
            _current_local_close_policy(view)
            observed = observe_delivery(repo, inputs)
    except GitCommandError as error:
        raise LocalCompletionHold(EvidenceRequirement.DELIVERY) from error
    if observed.proof != proof.model_copy(update={"hosted_validation": None}):
        raise LocalCompletionHold(
            EvidenceRequirement.DELIVERY, refused=observed.status != "unavailable"
        )


def _current_local_close_policy(view) -> None:
    """The installation's current code-default policy is independent of delivery target."""
    repo = view.repo
    default = view.authority.workspace.installation.store.code_default_ref
    revision = repo.require_direct_ref(default)
    tree = repo.read_tree(revision).tree
    files = (view.policy.source, view.policy.workflow)
    paths = tuple(file.path for file in files)
    if not all(repo.has_regular_blob(tree, path) for path in paths):
        raise LocalCompletionHold("local-delivery-policy-unavailable")
    blobs = repo.read_blobs(tree, paths)
    if (
        any(blobs[file.path] != file.content for file in files)
        or repo.require_direct_ref(default) != revision
    ):
        raise LocalCompletionHold("local-delivery-policy-changed", refused=True)


def local_delivery_guard(
    call, workspace, binding, checked, profile, *, signing=False
) -> GuardDecision:
    """Read the same exact delivered entry for installed Explain and Promote."""
    if call.version != 1 or not (
        signing
        or (call.phase == "onEnter" and local_completion_phase(profile, call.edge))
    ):
        return GuardDecision("blocked", "local-delivery-phase-unqualified")
    if binding is None:
        return GuardDecision("unavailable", "local-delivery-holder-unavailable")
    authority = ReviewAuthority(
        workspace,
        call.story.story_id,
        binding.identity,
        binding.generation,
        binding.session,
    )
    try:
        view = _load(authority, checked=checked)
        if view.snapshot != call.snapshot or view.life != call.story:
            return GuardDecision("unavailable", "local-delivery-stale-planning")
        basis = inspect_close_evidence(view)
    except (BindingConflict, LocalCompletionHold, ReviewUnavailable) as error:
        status = (
            "blocked"
            if (
                isinstance(error, LocalCompletionHold)
                and error.outcome == LocalOutcome.REFUSED
            )
            else "unavailable"
        )
        code = (
            str(error)
            if str(error).startswith("local-delivery-")
            else "local-delivery-evidence-unqualified"
        )
        return GuardDecision(status, code, str(error))
    except (GitCommandError, OSError, ValueError):
        return GuardDecision("unavailable", "local-delivery-evidence-unavailable")
    if basis.local_phase_use is None:
        return GuardDecision(
            "unavailable",
            "local-delivery-evidence-unavailable",
            (basis.requirement or EvidenceRequirement.DELIVERY).value,
        )
    if signing:
        return GuardDecision(
            "unavailable", "authored-retrospective-required", reads=basis.reads
        )
    return GuardDecision(
        "pass",
        "local-delivery-current",
        reads=basis.reads,
        local_delivery_phase=basis.local_phase_use,
    )


def archive_attempt_deliveries(view):
    return tuple(
        row
        for row in view.evidence.facts.get("core.delivery.verified", ())
        if row.payload.attempt == view.attempt.started.attempt
    )


def archive_close_references(guard, activation, validation, event, path):
    return (
        f"review-entry:{guard}",
        f"review-activation:{activation}",
        f"validation:{validation}",
        f"delivery:{event}",
        path,
    )


def inspect_spike_close_evidence(view) -> CloseEvidence:
    if expansion_child(view.state, view.attempt.started.attempt) is not None:
        return CloseEvidence(requirement=EvidenceRequirement.EXPANSION)
    active = tuple(
        review
        for review in view.evidence.effective_reviews.values()
        if (review.attempt, review.generation, review.policy_digest)
        == (
            view.attempt.started.attempt,
            view.attempt.generation,
            view.policy.source.digest,
        )
    )
    if len(active) != 1:
        return CloseEvidence(requirement=EvidenceRequirement.EFFECTIVE_REVIEW)
    review_id = active[0].review_id
    try:
        qualified = archive_review(view, review_id)
    except ArchiveFailure:
        return CloseEvidence(requirement=EvidenceRequirement.EFFECTIVE_REVIEW)
    reviewed, _, _ = qualified
    deliveries = archive_attempt_deliveries(view)
    activation = next(
        (
            row
            for row in view.evidence.facts.get("core.review.activated", ())
            if row.envelope.id == reviewed.activation_event
        ),
        None,
    )
    if len(deliveries) != 1 or activation is None:
        return CloseEvidence(requirement=EvidenceRequirement.DELIVERY)
    row = deliveries[0]
    fact = row.payload
    if (
        fact.receipt_digest is None
        or row.envelope.sequence <= activation.envelope.sequence
        or row.envelope.policy_digest != reviewed.policy_digest
    ):
        return CloseEvidence(requirement=EvidenceRequirement.DELIVERY)
    path = delivery_proof_path(view.story, fact.receipt_digest)
    try:
        raw = view.repo.read_blobs(view.snapshot.tree, (path,))[path]
        retained = read_archive_delivery_proof(view.repo, raw, fact, view=view)
        if retained is None or retained.review != reviewed:
            return CloseEvidence(requirement=EvidenceRequirement.DELIVERY)
        current = archive_basis(view, review_id, qualified=qualified)
    except (ArchiveFailure, OSError, GitCommandError):
        return CloseEvidence(requirement=EvidenceRequirement.DELIVERY)
    if retained != current.proof:
        return CloseEvidence(requirement=EvidenceRequirement.DELIVERY)
    proof = current.proof
    refs = archive_close_references(
        current.guard_event,
        reviewed.activation_event,
        current.validation_event,
        row.envelope.id,
        path,
    )
    return CloseEvidence(
        proof=proof,
        reads=(*current.reads, ReadExpectation(path=path, digest=proof.digest)),
        proof_refs=refs,
    )


@dataclass(frozen=True, slots=True)
class EvidenceResult:
    evidence: CloseEvidence
    activation: OperationResult | None = None
    spike: bool = False
    recovery_command: CommandResult | None = None


def reconcile_evidence(authority: ReviewAuthority) -> EvidenceResult:
    """Rebuild retained evidence and allow C38 to activate a qualifying early verdict once."""
    binding = authority.require() if isinstance(authority, ReviewAuthority) else None
    if binding is not None and binding.purpose == BindingPurpose.EVIDENCE:
        from aitm_core.reviews.recovery import reconcile_recovery_review

        result = reconcile_recovery_review(authority, binding)
        return EvidenceResult(CloseEvidence(), recovery_command=result.command)
    view = _load(authority)
    if view.life.kind == "spike":
        return _reconcile_spike_evidence(authority)
    result = inspect_close_evidence(view)
    if (
        result.requirement != EvidenceRequirement.EFFECTIVE_REVIEW
        or view.life.workflow_state.state_id != HOSTED_DELIVERY.review
    ):
        return EvidenceResult(result)
    activation = reconcile_review(authority)
    if (
        activation.command.local != LocalOutcome.COMPLETED
        or activation.command.publication == PublicationOutcome.PENDING
    ):
        return EvidenceResult(result, activation)
    return EvidenceResult(inspect_close_evidence(_load(authority)), activation)


def _reconcile_spike_evidence(authority: ReviewAuthority) -> EvidenceResult:
    with authority.workspace.lock():
        for _ in range(3):
            view = _load(authority)
            basis = inspect_spike_close_evidence(view)
            if (
                view.life.workflow_state.state_id != HOSTED_DELIVERY.review
                or archive_attempt_deliveries(view)
                or basis.requirement != EvidenceRequirement.EFFECTIVE_REVIEW
            ):
                return EvidenceResult(basis, spike=True)
            mutation = _reconcile(view, None)
            command = mutation.command
            if command.local == LocalOutcome.CONFLICT and command.recovery is None:
                continue
            if (
                command.local != LocalOutcome.COMPLETED
                or command.publication == PublicationOutcome.PENDING
            ):
                return EvidenceResult(basis, mutation, spike=True)
            if mutation.snapshot == view.snapshot:
                return EvidenceResult(basis, spike=True)
            return EvidenceResult(
                inspect_spike_close_evidence(_load(authority)), mutation, spike=True
            )
        return EvidenceResult(basis, mutation, spike=True)

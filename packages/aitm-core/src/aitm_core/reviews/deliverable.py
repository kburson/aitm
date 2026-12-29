"""Resolve exact Spike review inputs from native retained validation evidence."""

from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path

from aitm_core.events import StoryState, core_reducers, fold
from aitm_core.findings import verify_disposal
from aitm_core.machine.guards import GuardDecision
from aitm_core.machine.obligations import HOSTED_DELIVERY
from aitm_core.machine.rework import last_review_exit, unresolved_rework_custody
from aitm_core.models.attempts import BindingPurpose
from aitm_core.models.binding import Binding
from aitm_core.models.common import LocalOutcome
from aitm_core.models.evidence import ReviewActivated, ReviewInvalidated, ReviewRecorded
from aitm_core.models.operations import BlobWrite, ReadExpectation, story_event_path
from aitm_core.models.source_review import (
    DeliverableReviewQualification,
    DeliverableReviewSource,
    ReviewBindingHistory,
    SourceReviewRecord,
)
from aitm_core.models.verification import (
    DeliverableCapturePin,
    DeliverableVerificationSubject,
)
from aitm_core.reducers.evidence import (
    deliverable_holder_lineage,
    qualify_deliverable_holder,
)
from aitm_core.reviews import activation
from aitm_core.reviews.source import (
    ReviewCapsule,
    capsule_path,
    deliverable_proof_refs,
    outstanding,
    validate_outstanding,
)
from aitm_core.reviews.source_record import SourceReviewRefusal, validate_source_review
from aitm_core.reviews.topology import Participant
from aitm_core.rules.trips import current_attempt, expansion_child
from aitm_core.services import PolicyPreflight
from aitm_core.store.backend import Snapshot
from aitm_core.store.continuity import ContinuityStatus
from aitm_core.store.deliverable_binding import observe_deliverable_source
from aitm_core.store.installation import Installation
from aitm_core.store.objects import GitCommandError
from aitm_core.store.workspace import read_stable_workspace
from aitm_core.verification.checks import pin_deliverable_checks
from aitm_core.verification.deliverable_receipts import (
    read_deliverable_verification_receipt,
)
from aitm_core.verification.deliverable_validation import (
    decode_deliverable_validation_receipt,
    pin_deliverable_format,
)


class DeliverableReviewUnavailable(ValueError):
    """Exact deliverable qualification evidence cannot be read."""


class DeliverableReviewDrift(ValueError):
    """An authoritative observation contradicts the retained review subject."""

    def __init__(self, reason: str, observation: str):
        super().__init__(reason)
        self.observation = observation


@dataclass(frozen=True, slots=True)
class DeliverableReviewBasis:
    qualification: DeliverableReviewQualification
    content: bytes
    reads: tuple[ReadExpectation, ...]
    participants: tuple[Participant, ...]
    author_events: tuple[str, ...]


def _digest(content: bytes) -> str:
    return sha256(content).hexdigest()


def qualify_deliverable_review(
    installation: Installation,
    snapshot: Snapshot,
    state: StoryState,
    binding: Binding,
    checked: PolicyPreflight,
    raw: bytes,
) -> DeliverableReviewBasis:
    """Use one already observed planning snapshot without fetching or taking locks."""
    repo, anchor = installation.repository, installation.store
    policy = checked.policy
    shared = checked.views.shared
    if (
        checked.outcome != LocalOutcome.COMPLETED
        or policy is None
        or checked.views.planning.observed_commit != snapshot.revision
        or (
            anchor.planning_remote is not None
            and (
                shared is None
                or shared.status != ContinuityStatus.VERIFIED
                or shared.valid_tip != snapshot.revision
            )
        )
    ):
        raise DeliverableReviewUnavailable(
            "Current committed validation policy is unavailable."
        )
    attempt = current_attempt(state)
    if (
        attempt is None
        or attempt.closed
        or attempt.started.provisional
        or attempt.plan_generation is None
        or attempt.source is None
        or not qualify_deliverable_holder(
            state, binding, authority_store=anchor.store_uuid, authority_ref=repo.ref
        )
    ):
        raise DeliverableReviewUnavailable(
            "Current branchless attempt authority is unavailable."
        )
    life = state.domains["lifecycle"]
    evidence = state.domains["evidence"]
    target = life.delivery_target
    if (
        target is None
        or target.ref == repo.ref
        or target.repository != installation.code_repository
    ):
        raise DeliverableReviewUnavailable(
            "The committed archival review scope is unavailable."
        )
    repo.validate_ref_name(target.ref)
    source = observe_deliverable_source(installation, attempt.source, checked=checked)
    if source != attempt.source or source != binding.source:
        raise DeliverableReviewUnavailable(
            "The research source differs from the bound attempt."
        )

    story = state.story_id
    key = attempt.started.attempt
    records = [item for item in life.deliverables.values() if item.attempt == key]
    if len(records) != 1:
        raise DeliverableReviewUnavailable(
            "An unambiguous deliverable registration is required."
        )
    registered = records[0]
    if (
        registered.source_snapshot != source.commit
        or registered.canonical_digest is None
        or registered.path not in {item.path for item in binding.paths}
    ):
        raise DeliverableReviewUnavailable(
            "Registration does not cover the current research scope."
        )
    event_log = story_event_path(story)
    if repo.read_blobs(snapshot.tree, (event_log,))[event_log] != raw:
        raise DeliverableReviewUnavailable(
            "The story log differs from the pinned planning snapshot."
        )
    registration_ids = evidence.deliverable_registration_events.get(
        registered.deliverable_id, ()
    )
    if len(registration_ids) != 1:
        raise DeliverableReviewUnavailable(
            "The authoritative registration envelope is unavailable."
        )
    (registration_event,) = registration_ids
    plan = life.accepted_documents.get("plan")
    if plan is None or plan.plan_generation != attempt.plan_generation:
        raise DeliverableReviewUnavailable(
            "The accepted deliverable plan is unavailable."
        )

    latest = next(
        (
            row
            for row in reversed(evidence.facts.get("core.deliverable.validated", ()))
            if (row.payload.attempt, row.payload.generation, row.payload.deliverable_id)
            == (key, attempt.generation, registered.deliverable_id)
        ),
        None,
    )
    if latest is None:
        raise DeliverableReviewUnavailable(
            "The current deliverable validation is unavailable."
        )
    fact = latest.payload
    if (
        latest.envelope.policy_digest != policy.source.digest
        or fact.check_policy != policy.source.digest
        or fact.input_baseline != source.commit
        or fact.deliverable_digest != registered.canonical_digest
    ):
        raise DeliverableReviewUnavailable(
            "Validation does not cover the current deliverable."
        )
    if fact.result == "fail":
        raise DeliverableReviewDrift(
            "The latest current deliverable validation failed.", latest.envelope.id
        )
    reference = fact.validation_receipt
    if fact.result != "pass" or reference is None:
        raise DeliverableReviewUnavailable(
            "The current positive validation receipt is unavailable."
        )

    paths = (registered.path, plan.path, reference.path)
    if any(not repo.has_regular_blob(snapshot.tree, path) for path in paths):
        raise DeliverableReviewUnavailable(
            "Artifact, accepted plan and receipt must be regular planning blobs."
        )
    blobs = repo.read_blobs(snapshot.tree, paths)
    artifact, plan_raw, receipt_raw = (blobs[path] for path in paths)
    if artifact is None or receipt_raw is None:
        raise DeliverableReviewUnavailable(
            "Registered artifact or validation receipt bytes are missing."
        )
    if (committed := _digest(artifact)) != registered.raw_digest:
        raise DeliverableReviewDrift(
            "The registered planning artifact changed.", committed
        )
    try:
        live, _ = read_stable_workspace(Path(binding.worktree), registered.path)
    except FileNotFoundError as error:
        raise DeliverableReviewDrift(
            "The registered workspace artifact is missing.", "missing"
        ) from error
    if live != artifact:
        raise DeliverableReviewDrift(
            "The registered workspace artifact changed.", _digest(live)
        )

    verify_disposal(
        Path(binding.worktree),
        story,
        artifact,
        source.commit,
        registered.prototype_sha256,
    )
    receipt = decode_deliverable_validation_receipt(story, reference, receipt_raw)
    if (
        receipt.attempt,
        receipt.generation,
        receipt.binding,
        receipt.research_snapshot,
        receipt.policy_digest,
        receipt.plan_digest,
        receipt.registration_event_id,
        receipt.deliverable_id,
        receipt.path,
        receipt.raw_digest,
        receipt.canonical_digest,
    ) != (
        key,
        attempt.generation,
        binding.identity,
        source,
        policy.source.digest,
        plan.canonical_digest,
        registration_event,
        registered.deliverable_id,
        registered.path,
        registered.raw_digest,
        registered.canonical_digest,
    ):
        raise DeliverableReviewUnavailable(
            "Validation receipt does not bind the exact attempt and artifact."
        )
    exact_plan = dict(
        expected_plan_digest=plan.canonical_digest, policy_digest=policy.source.digest
    )
    format_check, plan_read = pin_deliverable_format(
        story, plan, plan_raw, **exact_plan
    )
    checks, _ = pin_deliverable_checks(story, plan, plan_raw, **exact_plan)
    if receipt.format_kind != format_check.kind or receipt.format_result != "pass":
        raise DeliverableReviewUnavailable("Required format validation is unavailable.")
    artifact.decode("utf-8")
    proofs = {check.check_id: check.proof for check in receipt.checks}
    if proofs.keys() != {check.check_id for check in checks}:
        raise DeliverableReviewUnavailable(
            "Validation does not cover the exact approved check set."
        )
    pin = DeliverableCapturePin(
        deliverable_id=registered.deliverable_id,
        path=registered.path,
        raw_digest=registered.raw_digest,
        plan_digest=plan.canonical_digest,
    )
    for check in checks:
        subject = DeliverableVerificationSubject(
            story=story,
            attempt=key,
            binding=binding.identity,
            generation=attempt.generation,
            source=source,
            pin=pin,
            check_id=check.check_id,
            command=check.command,
        )
        if (
            read_deliverable_verification_receipt(
                installation,
                snapshot=snapshot,
                subject=subject,
                policy_digest=policy.source.digest,
                proof=proofs[check.check_id],
            )
            is None
        ):
            raise DeliverableReviewUnavailable(
                "A declared check has no current effective proof."
            )

    lineage = deliverable_holder_lineage(
        state,
        attempt,
        attempt.generation,
        authority_store=anchor.store_uuid,
        authority_ref=repo.ref,
    )
    if lineage is None:
        raise DeliverableReviewUnavailable(
            "Comparable authorship history is unavailable."
        )
    qualification = DeliverableReviewQualification(
        source=DeliverableReviewSource(
            kind="deliverable",
            scope=target.ref,
            path=registered.path,
            digest=registered.raw_digest,
            baseline=f"{source.commit}:{source.tree}",
        ),
        research_snapshot=source,
        registration_id=registered.deliverable_id,
        registration_event_id=registration_event,
        validation_event_id=latest.envelope.id,
        validation_receipt=reference,
        plan_digest=plan.canonical_digest,
        binding=binding.identity,
        attempt=key,
        generation=attempt.generation,
        policy_digest=policy.source.digest,
    )
    return DeliverableReviewBasis(
        qualification,
        artifact,
        (
            ReadExpectation(path=event_log, digest=_digest(raw)),
            plan_read,
            ReadExpectation(path=registered.path, digest=registered.raw_digest),
            ReadExpectation(path=reference.path, digest=reference.digest),
        ),
        tuple(dict.fromkeys(row.payload.deliverable.participant for row in lineage)),
        tuple(row.envelope.id for row in lineage),
    )


def evaluate_entry(call, installation, current_binding, check_policy):
    if current_binding is None or (
        call.edge.target != HOSTED_DELIVERY.review or call.phase != "onEnter"
    ):
        return GuardDecision("unavailable", "deliverable-review-entry-unavailable")
    raw = call.blobs.get(story_event_path(call.story.story_id))
    if raw is None:
        return GuardDecision("unavailable", "deliverable-review-history-unavailable")
    try:
        basis = qualify_deliverable_review(
            installation,
            call.snapshot,
            fold(raw.splitlines(keepends=True), core_reducers()),
            current_binding(),
            check_policy(),
            raw,
        )
    except DeliverableReviewDrift as error:
        return GuardDecision("blocked", "deliverable-validation-stale", str(error))
    except (GitCommandError, OSError, ValueError) as error:
        return GuardDecision(
            "unavailable", "deliverable-validation-unavailable", str(error)
        )
    return GuardDecision(
        "pass",
        "validated-deliverable-current",
        reads=basis.reads,
        deliverable=basis.qualification,
    )


def check_entry_fence(installation, snapshot, binding, checked, raw, guards):
    for guard in guards:
        if guard.deliverable is not None:
            basis = qualify_deliverable_review(
                installation,
                snapshot,
                fold(raw.splitlines(keepends=True), core_reducers()),
                binding,
                checked,
                raw,
            )
            if basis.qualification != guard.deliverable:
                raise DeliverableReviewDrift(
                    "The admitted deliverable proof changed.",
                    basis.qualification.validation_event_id,
                )


def _deliverable_basis(view: activation._View) -> DeliverableReviewBasis:
    try:
        return qualify_deliverable_review(
            view.authority.workspace.installation,
            view.snapshot,
            view.state,
            view.binding,
            view.checked,
            view.raw,
        )
    except DeliverableReviewDrift:
        raise
    except (GitCommandError, OSError, ValueError) as error:
        raise activation.ReviewUnavailable(str(error)) from error


def _validate_deliverable_record(view, basis, record, files, identities, observation):
    return validate_source_review(
        record,
        files,
        ReviewBindingHistory(
            view.story,
            basis.qualification.attempt,
            basis.qualification.generation,
            basis.qualification.source,
            basis.participants,
            identities,
            basis.content,
            retained_record_digests={
                key: sha256(item.record).hexdigest()
                for key, (_, item) in view.capsules.items()
            },
            observation=observation,
        ),
        view.policy.config.review.source,
    )


def _prior_deliverable_findings(view, before=None):
    records = []
    for identifier, (_, capsule) in view.capsules.items():
        if identifier == before:
            break
        if (
            capsule.deliverable is not None
            and capsule.deliverable.attempt == view.attempt.started.attempt
        ):
            records.append(SourceReviewRecord.model_validate_json(capsule.record))
    return outstanding(records)


def _deliverable_unchanged(view, basis):
    try:
        return _deliverable_basis(view) == basis
    except (DeliverableReviewDrift, activation.ReviewUnavailable):
        return False


def record_deliverable_review(view, evidence):
    basis = _deliverable_basis(view)
    q = basis.qualification
    valid = _validate_deliverable_record(
        view,
        basis,
        evidence.record,
        evidence.responses,
        evidence.identities,
        evidence.observation,
    )
    record = valid.record
    if record.verdict != evidence.verdict:
        raise SourceReviewRefusal("Review route and retained verdict disagree.")
    capsule = ReviewCapsule(
        record=valid.record_bytes,
        files=dict(valid.retained_files),
        source_bytes=basis.content,
        identities=evidence.identities,
        policy_digest=q.policy_digest,
        observation=evidence.observation,
        deliverable=q,
        author_events=basis.author_events,
    )
    prior = view.capsules.get(record.record_id)
    if prior is not None:
        if prior[1] != capsule:
            raise SourceReviewRefusal(
                "Retained review identity has different evidence."
            )
        return activation._unchanged(view, "Exact source review is already retained.")
    if record.verdict == "pass":
        validate_outstanding(_prior_deliverable_findings(view), record.findings)
    fact = ReviewRecorded(
        attempt=q.attempt,
        generation=q.generation,
        source=q.research_snapshot,
        review_id=record.record_id,
        verdict=record.verdict,
        reviewer_ref=record.reviewer.provenance,
        proof_refs=deliverable_proof_refs(view.story, record.record_id, q),
        capsule_digest=capsule.digest,
        deliverable=q,
    )
    return activation._apply(
        view,
        lambda _: [("core.review.recorded", fact, "verdict")],
        write=BlobWrite(
            path=capsule_path(view.story, record.record_id), content=capsule.content
        ),
        still_current=lambda: _deliverable_unchanged(view, basis),
        extra_reads=basis.reads,
    )


def _deliverable_verdict(view, basis):
    last_exit = last_review_exit(view.raw, HOSTED_DELIVERY.review)
    latest_invalidation = max(
        (
            row.envelope.sequence
            for row in view.evidence.facts.get("core.review.invalidated", ())
            if row.payload.deliverable == basis.qualification
        ),
        default=0,
    )
    boundary = max(last_exit, latest_invalidation)
    return next(
        (
            row.payload
            for row in reversed(view.evidence.facts.get("core.review.recorded", ()))
            if row.envelope.sequence > boundary
            and row.payload.deliverable == basis.qualification
        ),
        None,
    )


def _validate_deliverable_capsule(view, fact, basis):
    if fact.review_id not in view.capsules:
        raise activation.ReviewUnavailable(
            "The exact independent deliverable capsule is unavailable."
        )
    capsule = view.capsules[fact.review_id][1]
    if (
        capsule.author_events != basis.author_events
        or capsule.deliverable != basis.qualification
        or capsule.source_bytes != basis.content
    ):
        raise SourceReviewRefusal(
            "The retained deliverable authors, bytes or qualification changed."
        )
    record = _validate_deliverable_record(
        view,
        basis,
        capsule.record,
        capsule.files,
        capsule.identities,
        capsule.observation,
    ).record
    if record.verdict == "pass":
        validate_outstanding(
            _prior_deliverable_findings(view, fact.review_id), record.findings
        )
    return capsule


def _deliverable_entry(view, basis):
    entry = view.evidence.deliverable_review_entry
    if (
        entry is None
        or entry.payload.deliverable != basis.qualification
        or not activation._in_review(view)
    ):
        raise activation.ReviewUnavailable(
            "Current Review entry did not admit the exact validated deliverable."
        )
    return entry


def _spike_hold(view):
    # Verified delivery remains eligible for read-only downstream proof resolution.
    reason = unresolved_rework_custody(view.state, view.attempt)
    if reason is not None:
        raise activation.ReviewUnavailable(reason)


def _active_deliverable(view):
    current = [
        item
        for item in view.evidence.effective_reviews.values()
        if activation._same_attempt(view, item)
        and item.generation == view.attempt.generation
    ]
    if len(current) != int(view.attempt.clock_mode == "review-stopped"):
        raise SourceReviewRefusal(
            "Effective review and current attempt clock disagree."
        )
    if current and current[0].deliverable is None:
        raise activation.ReviewUnavailable(
            "The stopped clock lacks typed deliverable review authority."
        )
    return current[0] if current else None


def _deliverable_staleness(view, active):
    entry = view.evidence.deliverable_review_entry
    if (
        not activation._in_review(view)
        or entry is None
        or entry.envelope.id != active.deliverable_guard_event_id
    ):
        return "review-entry-changed", None
    if active.policy_digest != view.policy.source.digest:
        return "review-policy-changed", None
    try:
        basis = _deliverable_basis(view)
    except DeliverableReviewDrift as drift:
        return drift.observation, None
    if active.deliverable != basis.qualification:
        return basis.qualification.validation_event_id, basis
    latest = _deliverable_verdict(view, basis)
    if latest is not None and latest.verdict == "changes":
        return latest.review_id, basis
    return None, basis


def reconcile_deliverable(view, preferred):
    active = _active_deliverable(view)
    if active is not None:
        stale, basis = _deliverable_staleness(view, active)
        if stale is None:
            assert basis is not None
            if _effective_deliverable_review(view, active.review_id, basis):
                return activation._unchanged(
                    view, "Source review is already effective."
                )
        _spike_hold(view)
        invalidation = ReviewInvalidated(**active.model_dump(), resumes_execution=True)

        def still_stale():
            try:
                return _deliverable_staleness(view, active)[0] == stale
            except activation.ReviewUnavailable:
                return False

        return activation._apply(
            view,
            activation._clock_rows(view, invalidation, "active"),
            still_current=still_stale,
        )
    if not activation._in_review(view) or view.attempt.clock_mode != "active":
        return activation._unchanged(
            view, "Verdict retained, pending eligible Review activation."
        )
    _spike_hold(view)
    basis = _deliverable_basis(view)
    entry = _deliverable_entry(view, basis)
    fact = _deliverable_verdict(view, basis)
    if (
        fact is None
        or fact.verdict != "pass"
        or (preferred is not None and fact.review_id != preferred)
    ):
        return activation._unchanged(view, "No eligible retained independent pass.")
    _validate_deliverable_capsule(view, fact, basis)
    active = ReviewActivated(
        review_id=fact.review_id,
        attempt=fact.attempt,
        generation=fact.generation,
        source=fact.source,
        policy_digest=basis.qualification.policy_digest,
        proof_refs=fact.proof_refs,
        deliverable=basis.qualification,
        deliverable_guard_event_id=entry.envelope.id,
        reason="Qualified independent deliverable review became effective in Review.",
    )
    return activation._apply(
        view,
        activation._clock_rows(view, active, "review-stopped"),
        extra_reads=basis.reads,
        still_current=lambda: _deliverable_unchanged(view, basis),
    )


@dataclass(frozen=True, slots=True)
class EffectiveDeliverableReview:
    qualification: DeliverableReviewQualification
    review_id: str
    activation_event: str
    capsule_digest: str
    reads: tuple[ReadExpectation, ...]
    proof_refs: tuple[str, ...]


def _effective_deliverable_review(view, review_id: str, basis: DeliverableReviewBasis):
    active = _active_deliverable(view)
    entry = _deliverable_entry(view, basis)
    if (
        active is None
        or active.review_id != review_id
        or active.deliverable != basis.qualification
        or active.deliverable_guard_event_id != entry.envelope.id
    ):
        raise activation.ReviewUnavailable(
            "The exact independent deliverable review is not effective."
        )
    latest = _deliverable_verdict(view, basis)
    if latest is None or latest.verdict == "changes":
        raise activation.ReviewUnavailable(
            "A later verdict no longer supports the effective review."
        )
    fact = view.evidence.reviews[review_id]
    capsule = _validate_deliverable_capsule(view, fact, basis)
    activated = next(
        (
            row
            for row in reversed(view.evidence.facts.get("core.review.activated", ()))
            if row.payload == active
        ),
        None,
    )
    if activated is None or expansion_child(view.state, active.attempt) is not None:
        raise activation.ReviewUnavailable(
            "Current review activation lineage is unavailable."
        )
    path = capsule_path(view.story, review_id)
    return EffectiveDeliverableReview(
        basis.qualification,
        review_id,
        activated.envelope.id,
        capsule.digest,
        (*basis.reads, ReadExpectation(path=path, digest=capsule.digest)),
        active.proof_refs,
    )


def resolve_effective_deliverable_review_in_view(
    view: activation._View, review_id: str
) -> EffectiveDeliverableReview:
    """Use an already locked caller's immutable planning view and current workspace."""
    if view.binding.purpose != BindingPurpose.DELIVERABLE:
        raise activation.ReviewUnavailable("A current deliverable binding is required.")
    try:
        return _effective_deliverable_review(view, review_id, _deliverable_basis(view))
    except DeliverableReviewDrift as error:
        raise activation.ReviewUnavailable(str(error)) from error


def resolve_effective_deliverable_review(
    authority: activation.ReviewAuthority, review_id: str
) -> EffectiveDeliverableReview:
    with authority.workspace.lock():
        return resolve_effective_deliverable_review_in_view(
            activation._load(authority), review_id
        )

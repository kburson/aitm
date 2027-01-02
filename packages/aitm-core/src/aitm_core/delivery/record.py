"""Retain exact observed delivery evidence without authorizing target mutation."""

from dataclasses import dataclass, replace
from datetime import UTC, datetime
from errno import ELOOP
from hashlib import sha256
from pathlib import PurePosixPath
from uuid import uuid4

from aitm_core.delivery import planning
from aitm_core.delivery.hosted_receipt import observe_hosted_validation
from aitm_core.delivery.observe import (
    ArchiveObservation,
    DeliveryInputs,
    DeliveryResult,
    observe_archive,
    observe_delivery,
)
from aitm_core.delivery.proofs import DeliveryReview, VerifiedDeliveryProof
from aitm_core.delivery.trees import DeliveryTreeError, commit_and_parents
from aitm_core.machine.obligations import HOSTED_DELIVERY
from aitm_core.models.attempts import BindingPurpose, SourceSnapshot
from aitm_core.models.common import CommandResult, LocalOutcome, PublicationOutcome
from aitm_core.models.evidence import DeliveryVerified, ReviewActivated
from aitm_core.models.operations import (
    AuthorityOrigin,
    BlobWrite,
    FinalizationIntent,
    Operation,
    OperationCategory,
    ReadExpectation,
    RelatedWriteSet,
    WriteAuthorization,
    story_event_path,
)
from aitm_core.models.source_review import (
    CodeReviewSource,
    DeliverableReviewSource,
    SourceReviewRecord,
)
from aitm_core.relationships import EventContext
from aitm_core.reviews.activation import (
    MissingReviewCapsule,
    ReviewAuthority,
    ReviewCustodyMismatch,
    ReviewUnavailable,
    _load,
    resolve_effective_deliverable_review_in_view,
)
from aitm_core.reviews.deliverable import DeliverableReviewDrift
from aitm_core.reviews.source import capsule_path
from aitm_core.reviews.source_record import SourceReviewRefusal
from aitm_core.rules.trips import _append
from aitm_core.services import mutate
from aitm_core.store.backend import OperationResult
from aitm_core.store.git_backend import ValidationRejected
from aitm_core.store.objects import GitCommandError
from aitm_core.store.remote import read_enumerated_direct_ref
from aitm_core.store.workspace import AuthorityUnavailable, BindingConflict
from aitm_core.store.workspace_filesystem import NotRegularFile


def delivery_proof_path(story: int, proof_digest: str) -> str:
    root = PurePosixPath(story_event_path(story)).parent
    return f"{root}/evidence/verified-delivery/{proof_digest}.json"


def read_delivery_proof(
    raw: bytes | None, fact: DeliveryVerified
) -> VerifiedDeliveryProof | None:
    """Read a typed immutable receipt and confirm every legacy event coordinate."""
    if (
        raw is None
        or fact.receipt_digest is None
        or sha256(raw).hexdigest() != fact.receipt_digest
    ):
        return None
    try:
        proof = VerifiedDeliveryProof.model_validate_json(raw)
    except ValueError:
        return None
    return proof if proof.content == raw and _verified_fact(proof) == fact else None


def _verified_fact(proof: VerifiedDeliveryProof) -> DeliveryVerified:
    review = proof.review
    code = review.reviewed
    return DeliveryVerified(
        attempt=review.attempt,
        generation=review.generation,
        source=SourceSnapshot(commit=code.head, tree=code.tree)
        if isinstance(code, CodeReviewSource)
        else None,
        deliverable_digest=proof.archive_digest,
        target=proof.target.ref,
        result_ref=proof.result.commit
        if proof.result is not None
        else proof.archive_digest,
        result_digest=proof.digest,
        method=proof.method,
        proof_refs=(delivery_proof_path(review.story, proof.digest), *proof.proof_refs),
        receipt_digest=proof.digest,
    )


def _effective(view, review_id: str) -> DeliveryReview:
    target = view.life.delivery_target
    current = view.evidence.effective_reviews.get(review_id)
    recorded = view.evidence.reviews.get(review_id)
    retained = view.capsules.get(review_id)
    if (
        target is None
        or target.ref == view.repo.ref
        or target.repository != view.authority.workspace.installation.code_repository
        or view.life.workflow_state.state_id != HOSTED_DELIVERY.review
        or view.life.workflow_state.revision != view.policy.workflow.digest
        or view.attempt.clock_mode != "review-stopped"
        or not isinstance(current, ReviewActivated)
        or recorded is None
        or retained is None
        or recorded.capsule_digest is None
        or current.activation_capture is None
        or (current.attempt, current.generation, current.policy_digest)
        != (
            view.attempt.started.attempt,
            view.attempt.generation,
            view.policy.source.digest,
        )
    ):
        raise ReviewUnavailable(
            "A current effective review and literal delivery target are required."
        )
    _, capsule = retained
    envelope = SourceReviewRecord.model_validate_json(capsule.record)
    source = envelope.source
    if not isinstance(source, CodeReviewSource) or (
        source.repository,
        source.scope,
    ) != (target.repository, target.ref):
        raise ReviewUnavailable(
            "The retained source review does not cover the literal target."
        )
    if recorded.generation != (current.reviewed_generation or current.generation):
        raise ReviewUnavailable(
            "The effective review has no exact retained verdict generation."
        )
    if view.binding.branch is None:
        raise ReviewUnavailable("The reviewed work branch is unavailable.")
    live = view.repo._run("show-ref", "--verify", "--hash", view.binding.branch)
    if live.returncode or live.stdout.strip().decode() != source.head:
        raise ReviewUnavailable("The reviewed work ref has moved.")
    row = next(
        (
            row
            for row in reversed(view.evidence.facts.get("core.review.activated", ()))
            if row.payload == current
        ),
        None,
    )
    if row is None:
        raise ReviewUnavailable("The exact activation envelope is unavailable.")
    return DeliveryReview(
        story=view.story,
        attempt=current.attempt,
        generation=current.generation,
        review_id=current.review_id,
        activation_event=row.envelope.id,
        capsule_digest=recorded.capsule_digest,
        policy_digest=current.policy_digest,
        activation_capture=current.activation_capture,
        reviewed=source,
        proof_refs=current.proof_refs,
    )


def _result(
    view, local: LocalOutcome, reason: str, *, operation_id=None
) -> OperationResult:
    return OperationResult(
        CommandResult(
            operation_id=operation_id or uuid4().hex,
            local=local,
            publication=view.publication,
            evidence=(reason,),
        ),
        view.snapshot,
        reason,
    )


def _retain(
    view,
    proof: VerifiedDeliveryProof,
    current,
    *,
    archive_reads: tuple[ReadExpectation, ...] | None = None,
    related_reads: tuple[ReadExpectation, ...] = (),
) -> OperationResult:
    retained, _ = _retain_with_proof(
        view, proof, current, archive_reads=archive_reads, related_reads=related_reads
    )
    return retained


def _retain_with_proof(
    view,
    proof: VerifiedDeliveryProof,
    current,
    *,
    archive_reads: tuple[ReadExpectation, ...] | None = None,
    related_reads: tuple[ReadExpectation, ...] = (),
) -> tuple[OperationResult, VerifiedDeliveryProof]:
    native_proof = proof
    try:
        proof, hosted_reads = (
            observe_hosted_validation(view, proof)
            if proof.method != "archive"
            else (proof, ())
        )
    except (GitCommandError, OSError, ValueError) as error:
        return _result(view, LocalOutcome.UNAVAILABLE, str(error)), native_proof

    def current_proof():
        observed = current()
        if observed != native_proof or not hosted_reads:
            return observed
        try:
            enriched, pins = observe_hosted_validation(view, observed)
        except (GitCommandError, OSError, ValueError):
            return None
        return enriched if pins == hosted_reads else None

    retained = _retain_verified(
        view,
        proof,
        current_proof,
        archive_reads=archive_reads,
        related_reads=(*related_reads, *hosted_reads),
    )
    return retained, proof


def _retain_verified(
    view,
    proof: VerifiedDeliveryProof,
    current,
    *,
    archive_reads: tuple[ReadExpectation, ...] | None,
    related_reads: tuple[ReadExpectation, ...],
) -> OperationResult:
    fact = _verified_fact(proof)
    authority = view.authority
    path = delivery_proof_path(view.story, proof.digest)
    reference = capsule_path(view.story, proof.review.review_id)
    event_path = story_event_path(view.story)
    before = view.repo.read_blobs(view.snapshot.tree, (path,))[path]
    rows = view.evidence.facts.get("core.delivery.verified", ())
    old = [
        row
        for row in rows
        if (
            row.payload.receipt_digest == proof.digest
            if archive_reads is None and proof.hosted_validation is None
            else row.payload.attempt == proof.review.attempt
        )
    ]
    if before is not None or old:
        reader = (
            read_delivery_proof
            if archive_reads is None
            else (
                lambda raw, fact: read_archive_delivery_proof(
                    view.repo, raw, fact, view=view
                )
            )
        )
        if (
            len(old) == 1
            and reader(before, old[0].payload) == proof
            and (
                archive_reads is None
                or old[0].envelope.policy_digest == view.policy.source.digest
            )
        ):
            return _result(
                view,
                LocalOutcome.COMPLETED,
                f"Verified delivery {proof.digest} is already retained.",
                operation_id=old[0].envelope.operation_id
                if archive_reads is not None
                else None,
            )
        return _result(
            view, LocalOutcome.CONFLICT, "Retained delivery receipt and event disagree."
        )
    blob = view.capsules[proof.review.review_id][0]
    reads = (
        ReadExpectation(path=event_path, digest=sha256(view.raw).hexdigest()),
        ReadExpectation(path=reference, digest=sha256(blob).hexdigest()),
        ReadExpectation(path=path, digest=None),
    )
    if archive_reads is not None or related_reads:
        pinned = {read.path: read for read in reads}
        for read in (*(archive_reads or ()), *related_reads):
            if pinned.setdefault(read.path, read) != read:
                return _result(
                    view, LocalOutcome.CONFLICT, "Delivery read expectations disagree."
                )
        reads = tuple(pinned.values())
    context = EventContext(
        uuid4().hex,
        authority.owner,
        datetime.now(UTC).isoformat(),
        view.policy.source.digest,
    )
    events = _append(
        context,
        view.state,
        view.raw,
        [("core.delivery.verified", fact, "delivery")],
        include_null_data=True,
    )
    operation = Operation(
        operation_id=context.operation,
        owner=authority.owner,
        policy_digest=context.policy_digest,
        category=OperationCategory.NORMAL,
        intent=FinalizationIntent(
            kind="delivery.observe",
            version=1,
            related_preconditions=reads,
            payload=proof.content,
        ),
        change=RelatedWriteSet(
            read_set=reads,
            writes=(BlobWrite(path=path, content=proof.content),),
            events=(events,),
        ),
    )

    failure: ArchiveFailure | None = None

    def authorize(owner, change):
        nonlocal failure
        if archive_reads is None:
            return WriteAuthorization(
                allowed=(owner, change) == (operation.owner, operation.change)
                and authority.require() == view.binding
                and current() == proof,
                origin=AuthorityOrigin.REGISTERED,
            )
        try:
            allowed = (owner, change) == (operation.owner, operation.change)
            if allowed and authority.require() != view.binding:
                raise BindingConflict("The archive lease changed.")
            if allowed and current() != proof:
                raise ArchiveFailure(
                    LocalOutcome.REFUSED, "The exact archive observation changed."
                )
        except BindingConflict as error:
            failure = ArchiveFailure(LocalOutcome.CONFLICT, str(error))
        except ArchiveFailure as error:
            failure = error
        return WriteAuthorization(
            allowed=allowed and failure is None,
            origin=AuthorityOrigin.REGISTERED,
            reason=str(failure) if failure is not None else None,
        )

    result = mutate(
        authority.workspace.installation,
        operation,
        view.snapshot,
        ports=replace(authority.ports, write_authorization=authorize),
    )
    if failure is not None and result.command.local == LocalOutcome.REFUSED:
        return replace(
            result,
            command=result.command.model_copy(
                update={
                    "local": failure.outcome,
                    "evidence": (*result.command.evidence, str(failure)),
                }
            ),
            reason=str(failure),
        )
    if result.command.local == LocalOutcome.COMPLETED and (
        archive_reads is None
        or result.command.publication != PublicationOutcome.PENDING
    ):
        result = replace(
            result,
            command=result.command.model_copy(
                update={
                    "evidence": (
                        *result.command.evidence,
                        f"Verified delivery {proof.digest}.",
                    )
                }
            ),
        )
    return result


def record_delivery(
    authority: ReviewAuthority,
    review_id: str,
    merge_base: str,
    method,
    *,
    observer_factory=None,
) -> OperationResult:
    """Retain a current positive observation in one planning operation."""
    with authority.workspace.lock():
        try:
            view = _load(authority)
        except SourceReviewRefusal:
            binding = authority.require()
            if binding.purpose != BindingPurpose.EVIDENCE:
                raise
            from aitm_core.delivery.recovery import record_recovery_delivery

            return record_recovery_delivery(
                authority, binding, review_id, merge_base, method
            )
        review = _effective(view, review_id)
        source = review.reviewed
        assert isinstance(source, CodeReviewSource)
        target = view.life.delivery_target
        assert target is not None
        inputs = DeliveryInputs(
            target=target,
            previous_target=source.base,
            merge_base=merge_base,
            method=method,
            review=review,
        )
        remote = authority.workspace.installation.code_remote
        observer = authority.ports.ordinary_delivery_observation
        if remote is not None and method == "merge" and observer_factory is not None:
            observer = observer_factory(view, inputs)

        def read() -> DeliveryResult:
            return observe_delivery(view.repo, inputs, remote=remote, observer=observer)

        result = read()
        if result.proof is None:
            status = (
                LocalOutcome.REFUSED
                if result.status == "refused"
                else LocalOutcome.UNAVAILABLE
            )
            return _result(
                view,
                status,
                result.reason or "Ordinary delivery evidence is not qualified.",
            )
        return _retain(view, result.proof, lambda: read().proof)


_ARCHIVE_AUTHORITY = "local-git-v1"


class ArchiveFailure(ValueError):
    def __init__(self, outcome: LocalOutcome, message: str):
        super().__init__(message)
        self.outcome = outcome


@dataclass(frozen=True, slots=True)
class ArchiveBasis:
    proof: VerifiedDeliveryProof
    reads: tuple[ReadExpectation, ...]
    guard_event: str
    validation_event: str


def _archive_ref(repo, ref: str, *, previously_seen: bool = False) -> str:
    try:
        observed = read_enumerated_direct_ref(repo, ref)
    except ValidationRejected as error:
        raise ArchiveFailure(
            LocalOutcome.REFUSED, "The declared archive ref is symbolic."
        ) from error
    if observed is not None:
        return observed
    if previously_seen:
        raise ArchiveFailure(
            LocalOutcome.REFUSED, "The literal archive ref moved during observation."
        )
    raise ArchiveFailure(
        LocalOutcome.UNAVAILABLE, "The declared archive ref is unavailable."
    )


def _archive_refs(snapshot: SourceSnapshot, digest: str) -> tuple[str, ...]:
    return (
        f"archive-authority:{_ARCHIVE_AUTHORITY}",
        f"archive-commit:{snapshot.commit}",
        f"archive-tree:{snapshot.tree}",
        f"archive-blob-sha256:{digest}",
    )


def _has_archive_refs(repo, refs: tuple[str, ...], digest: str) -> bool:
    if len(refs) != 4:
        return False
    _, commit, tree, _ = refs
    try:
        snapshot = SourceSnapshot(
            commit=repo._oid(commit.removeprefix("archive-commit:")),
            tree=repo._oid(tree.removeprefix("archive-tree:")),
        )
    except ValueError:
        return False
    return refs == _archive_refs(snapshot, digest)


def _qualify_archive_target(installation, target, source) -> None:
    repo = installation.repository
    if (
        target is None
        or target.repository != installation.code_repository
        or target.ref != source.scope
        or not target.ref.startswith("refs/heads/")
        or target.ref == repo.ref
    ):
        raise ArchiveFailure(
            LocalOutcome.REFUSED,
            "The archive target does not match the declared code scope.",
        )
    try:
        repo.validate_ref_name(target.ref)
    except (ValueError, GitCommandError) as error:
        raise ArchiveFailure(
            LocalOutcome.REFUSED, "The declared archive ref name is invalid."
        ) from error
    except OSError as error:
        raise ArchiveFailure(
            LocalOutcome.UNAVAILABLE, "The declared archive ref cannot be checked."
        ) from error


def _archive_observation(
    installation, target, source, content: bytes, *, previously_seen: bool = False
) -> ArchiveObservation:
    _qualify_archive_target(installation, target, source)
    repo = installation.repository
    if installation.code_remote is not None:
        raise ArchiveFailure(
            LocalOutcome.UNAVAILABLE,
            "An authenticated hosted archive observation is unavailable.",
        )
    try:
        tip = _archive_ref(repo, target.ref, previously_seen=previously_seen)
        snapshot, _ = commit_and_parents(repo, tip)
        if not repo.has_regular_blob(snapshot.tree, source.path):
            raise ArchiveFailure(
                LocalOutcome.REFUSED,
                "The declared archive does not hold the exact regular artifact.",
            )
        raw = repo.read_blobs(snapshot.tree, (source.path,))[source.path]
        if raw is None:
            raise ArchiveFailure(
                LocalOutcome.UNAVAILABLE, "The archive artifact cannot be read."
            )
        digest = sha256(raw).hexdigest()
        if raw != content or digest != source.digest:
            raise ArchiveFailure(
                LocalOutcome.REFUSED,
                "The archived bytes differ from the reviewed deliverable.",
            )
        if _archive_ref(repo, target.ref, previously_seen=True) != tip:
            raise ArchiveFailure(
                LocalOutcome.REFUSED,
                "The literal archive ref moved during observation.",
            )
    except ArchiveFailure:
        raise
    except DeliveryTreeError as error:
        raise ArchiveFailure(LocalOutcome.REFUSED, str(error)) from error
    except (GitCommandError, OSError, ValueError) as error:
        raise ArchiveFailure(
            LocalOutcome.UNAVAILABLE, "The literal archive observation is unavailable."
        ) from error
    return ArchiveObservation(
        target=target,
        digest=digest,
        content=raw,
        authority=_ARCHIVE_AUTHORITY,
        proof_refs=_archive_refs(snapshot, digest),
    )


def _confirmed_archive_drift(error: BaseException) -> bool:
    cause = error.__cause__
    while cause is not None:
        if isinstance(cause, (DeliverableReviewDrift, NotRegularFile)) or (
            isinstance(cause, OSError) and cause.errno == ELOOP
        ):
            return True
        cause = cause.__cause__
    return False


def archive_review(view, review_id: str):
    if view.life.kind != "spike" or view.binding.purpose != BindingPurpose.DELIVERABLE:
        raise ArchiveFailure(
            LocalOutcome.REFUSED, "Archive delivery requires a Spike deliverable lease."
        )
    if (
        view.attempt.closed
        or view.life.workflow_state.state_id != HOSTED_DELIVERY.review
        or view.life.workflow_state.revision != view.policy.workflow.digest
        or view.attempt.clock_mode != "review-stopped"
    ):
        raise ArchiveFailure(
            LocalOutcome.REFUSED,
            "Archive delivery requires the current stopped Review entry.",
        )
    entry = view.evidence.deliverable_review_entry
    active = view.evidence.effective_reviews.get(review_id)
    if (
        entry is None
        or not isinstance(active, ReviewActivated)
        or active.deliverable is None
        or active.deliverable_guard_event_id != entry.envelope.id
    ):
        raise ArchiveFailure(
            LocalOutcome.REFUSED,
            "The approval does not belong to the current Review entry.",
        )
    target = view.life.delivery_target
    source = active.deliverable.source
    install = view.authority.workspace.installation
    _qualify_archive_target(install, target, source)
    if review_id not in view.capsules:
        raise ArchiveFailure(
            LocalOutcome.UNAVAILABLE,
            "The effective archive review capsule is unavailable.",
        )
    try:
        witness = resolve_effective_deliverable_review_in_view(view, review_id)
    except ReviewUnavailable as error:
        raise ArchiveFailure(
            LocalOutcome.REFUSED
            if _confirmed_archive_drift(error)
            else LocalOutcome.UNAVAILABLE,
            str(error),
        ) from error
    except (OSError, AuthorityUnavailable, GitCommandError) as error:
        raise ArchiveFailure(LocalOutcome.UNAVAILABLE, str(error)) from error
    if (
        not view.attempt.clocks
        or view.attempt.clocks[-1].cause_event_id != witness.activation_event
    ):
        raise ArchiveFailure(
            LocalOutcome.REFUSED,
            "The clock was not stopped by the exact archive approval.",
        )
    review = DeliveryReview(
        story=view.story,
        attempt=witness.qualification.attempt,
        generation=witness.qualification.generation,
        review_id=witness.review_id,
        activation_event=witness.activation_event,
        capsule_digest=witness.capsule_digest,
        policy_digest=witness.qualification.policy_digest,
        activation_capture=None,
        reviewed=witness.qualification.source,
        proof_refs=witness.proof_refs,
    )
    return review, witness, entry.envelope.id


def _planning_origin(view, review):
    if view.authority.workspace.installation.code_remote is None:
        return False
    rows = [
        r
        for r in view.evidence.facts.get("core.delivery.verified", ())
        if r.payload.attempt == review.attempt
    ]
    if rows:
        if len(rows) != 1 or not rows[0].payload.receipt_digest:
            raise ArchiveFailure(LocalOutcome.CONFLICT, "Ambiguous archive delivery.")
        fact = rows[0].payload
        path = delivery_proof_path(view.story, fact.receipt_digest)
        raw = view.repo.read_blobs(view.snapshot.tree, (path,))[path]
        retained = read_delivery_proof(raw, fact)
        if (
            retained is None
            or retained.review != review
            or retained.method != "archive"
        ):
            raise ArchiveFailure(
                LocalOutcome.CONFLICT, "Archive receipt differs from approval."
            )
        if _has_archive_refs(view.repo, retained.proof_refs, review.reviewed.digest):
            return False
        if retained.proof_refs[0] != planning.VARIANT or not planning.eligible(
            view, review
        ):
            raise ArchiveFailure(
                LocalOutcome.CONFLICT, "Archive origin is unavailable."
            )
        return True
    return planning.eligible(view, review)


def archive_basis(
    view, review_id: str, *, qualified=None, previously_seen=False
) -> ArchiveBasis:
    review, witness, guard = qualified or archive_review(view, review_id)
    target = view.life.delivery_target
    _, capsule = view.capsules[review_id]
    try:
        shared = _planning_origin(view, review)
        if shared:
            observation = planning.observe(view, review)
            if observation.content != capsule.source_bytes:
                raise ValueError("Planning archive differs from the approved bytes.")
        else:
            observation = _archive_observation(
                view.authority.workspace.installation,
                target,
                review.reviewed,
                capsule.source_bytes,
                previously_seen=previously_seen,
            )
            if observation.authority != _ARCHIVE_AUTHORITY or not _has_archive_refs(
                view.repo, observation.proof_refs, review.reviewed.digest
            ):
                raise ArchiveFailure(
                    LocalOutcome.REFUSED,
                    "The installed archive evidence is unqualified.",
                )
    except ArchiveFailure:
        raise
    except (OSError, GitCommandError, LookupError, ValueError) as error:
        raise ArchiveFailure(LocalOutcome.UNAVAILABLE, str(error)) from error
    read = observe_archive(review, target, lambda _target, _source: observation)
    if read.proof is None:
        raise ArchiveFailure(
            LocalOutcome.REFUSED, read.reason or "The archive observation was refused."
        )
    return ArchiveBasis(
        read.proof,
        witness.reads,
        guard,
        witness.qualification.validation_event_id,
    )


def read_archive_delivery_proof(
    repo, raw: bytes | None, fact: DeliveryVerified, *, view=None
):
    proof = read_delivery_proof(raw, fact)
    if (
        proof is None
        or proof.method != "archive"
        or proof.review.activation_capture is not None
        or not isinstance(proof.review.reviewed, DeliverableReviewSource)
        or proof.review.reviewed.scope != proof.target.ref
    ):
        return None
    if _has_archive_refs(repo, proof.proof_refs, proof.review.reviewed.digest):
        return proof
    if view is None or view.repo is not repo or proof.proof_refs[0] != planning.VARIANT:
        return None
    try:
        scope = (
            planning.matches_installation if view.attempt.closed else planning.eligible
        )
        if proof.target != view.life.delivery_target or not scope(view, proof.review):
            return None
        observation = planning.observe(view, proof.review)
        return proof if observation.proof_refs == proof.proof_refs else None
    except (OSError, GitCommandError, LookupError, ValueError):
        return None


def _record_archive(view, review_id: str, previous: ArchiveBasis | None):
    basis = archive_basis(view, review_id, previously_seen=previous is not None)
    if previous is not None and (
        basis.proof,
        basis.guard_event,
        basis.validation_event,
    ) != (previous.proof, previous.guard_event, previous.validation_event):
        raise ArchiveFailure(
            LocalOutcome.REFUSED,
            "The exact archive or approval changed after the conflict.",
        )

    def current():
        qualified = archive_basis(view, review_id, previously_seen=True)
        if qualified != basis:
            raise ArchiveFailure(
                LocalOutcome.REFUSED,
                "The exact archive or approval changed before retention.",
            )
        return qualified.proof

    return basis, _retain(view, basis.proof, current, archive_reads=basis.reads)


def record_archive(authority: ReviewAuthority, review_id: str) -> OperationResult:
    """Retain one exact current local archive observation for the Spike attempt."""
    with authority.workspace.lock():
        previous = None
        for _ in range(3):
            try:
                view = _load(authority, allow_closed=True, allow_epic=True)
            except MissingReviewCapsule as error:
                raise ReviewUnavailable(str(error)) from error
            except ReviewCustodyMismatch as error:
                raise BindingConflict(str(error)) from error
            try:
                previous, result = _record_archive(view, review_id, previous)
            except ArchiveFailure as error:
                return _result(view, error.outcome, str(error))
            if (
                result.command.local != LocalOutcome.CONFLICT
                or result.command.recovery is not None
                or result.reason != "snapshot-changed"
            ):
                return result
        return result

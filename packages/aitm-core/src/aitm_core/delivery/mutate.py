"""Admit exactly one local target mutation on a current review-stopped attempt."""

from collections.abc import Callable
from dataclasses import replace
from datetime import UTC, datetime
from hashlib import sha256

from aitm_core.delivery.intent import DeliveryClaim, DeliveryIntent, TargetMutationGrant
from aitm_core.delivery.observe import (
    DeliveryInputs,
    DeliveryObservation,
    verify_integration,
)
from aitm_core.delivery.reconcile import (
    ManagedDeliveryResult,
    _reconcile,
    claim_fact,
    read_claim,
    target_tip,
)
from aitm_core.delivery.record import _effective
from aitm_core.delivery.transforms import (
    ApprovalAuthority,
    approve_transformation,
    materialize_transformation,
)
from aitm_core.models.common import LocalOutcome, PublicationOutcome, RefObservation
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
from aitm_core.reducers.evidence import implementation_participants
from aitm_core.relationships import EventContext
from aitm_core.reviews.activation import ReviewAuthority, ReviewUnavailable, _load
from aitm_core.reviews.source import capsule_path
from aitm_core.rules.trips import _append
from aitm_core.services import mutate
from aitm_core.store.gate import RefIdentity, RefMutationKind, _worktrees, ref_gate
from aitm_core.store.git_backend import ValidationRejected
from aitm_core.store.objects import GitCommandError


def _validate_expected(view, intent: DeliveryIntent) -> None:
    approved = intent.transformation
    if approved is None:
        inputs = DeliveryInputs(
            review=intent.review,
            target=intent.target,
            previous_target=intent.previous_target,
            merge_base=intent.merge_base,
            method=intent.method,
            application=intent.application,
        )
        proposal = DeliveryObservation(
            target=intent.target,
            previous=intent.previous_target,
            result=intent.result.commit,
            method=intent.method,
            authority="proposal",
            proof_refs=("proposal-only",),
        )
        checked = (
            verify_integration(view.repo, inputs, proposal)
            if intent.application is None
            else verify_integration(
                view.repo, inputs, proposal, authority="managed-git"
            )
        )
        if checked.proof is None or checked.proof.result != intent.result:
            raise ValueError(
                checked.reason
                or "The intended result does not match the exact independently verified content."
            )
        return
    holders = implementation_participants(
        view.state,
        view.attempt,
        view.attempt.generation,
        authority_store=view.binding.anchor.store_uuid,
    )
    if holders is None:
        raise ReviewUnavailable(
            "The exact implementing membership is unavailable for transformation approval."
        )
    capsule = view.capsules[intent.review.review_id][1]
    authority = ApprovalAuthority(
        holders, capsule.identities, view.policy.config.review.source.independence
    )
    checked = approve_transformation(
        view.repo,
        approved.plan.inputs,
        approved.plan,
        authority,
        view.authority.ports.transformation_approval,
    )
    if (
        checked != approved
        or materialize_transformation(view.repo, approved.plan.inputs, approved)
        != intent.result
    ):
        raise ValueError("The registered approval or deterministic result changed.")


def _admit(
    view,
    claim: DeliveryClaim,
    *,
    related_reads: tuple[ReadExpectation, ...] = (),
    qualified: Callable[[], bool] | None = None,
):
    intent = claim.intent
    review_path = capsule_path(view.story, intent.review.review_id)
    input_bytes = view.capsules[intent.review.review_id][0]
    reads = (
        ReadExpectation(
            path=story_event_path(view.story), digest=sha256(view.raw).hexdigest()
        ),
        ReadExpectation(path=review_path, digest=sha256(input_bytes).hexdigest()),
        ReadExpectation(path=intent.manifest_path, digest=None),
        *related_reads,
    )
    context = EventContext(
        intent.operation,
        view.authority.owner,
        datetime.now(UTC).isoformat(),
        intent.review.policy_digest,
    )
    events = _append(
        context,
        view.state,
        view.raw,
        [("core.delivery.admitted", claim_fact(claim), "admitted")],
    )
    operation = Operation(
        operation_id=intent.operation,
        owner=view.authority.owner,
        policy_digest=intent.review.policy_digest,
        category=OperationCategory.NORMAL,
        intent=FinalizationIntent(
            kind="delivery.managed-admission",
            version=1,
            related_preconditions=reads,
            payload=claim.content,
        ),
        change=RelatedWriteSet(
            read_set=reads,
            writes=(BlobWrite(path=intent.manifest_path, content=claim.content),),
            events=(events,),
        ),
    )

    def authorize(owner, change):
        return WriteAuthorization(
            allowed=(owner, change) == (operation.owner, operation.change)
            and view.authority.require() == view.binding
            and (qualified is None or qualified()),
            origin=AuthorityOrigin.REGISTERED,
        )

    return mutate(
        view.authority.workspace.installation,
        operation,
        view.snapshot,
        ports=replace(view.authority.ports, write_authorization=authorize),
    )


def _cas_target(repo, intent: DeliveryIntent) -> None:
    result = repo._run(
        "update-ref",
        "--no-deref",
        "--create-reflog",
        "-m",
        f"aitm-managed-delivery:{intent.digest}",
        intent.target.ref,
        intent.result.commit,
        intent.previous_target,
    )
    if result.returncode:
        raise ValidationRejected("The expected-old target CAS did not succeed.")


def _current_planning(view, claim: DeliveryClaim) -> None:
    if view.attempt.closed or view.attempt.clock_mode != "review-stopped":
        raise ValidationRejected(
            "Dispatch requires the same open review-stopped attempt."
        )
    repo = view.repo
    installation = view.authority.workspace.installation
    if repo.tip() != view.snapshot or view.authority.require() != view.binding:
        raise ValidationRejected(
            "The admitted planning snapshot or implementation lease changed."
        )
    code = installation.policy_ref(
        RefObservation(
            ref=installation.store.code_default_ref, observed_commit=claim.code_revision
        )
    )
    if code is None or target_tip(repo, code) != claim.code_revision:
        raise ValidationRejected(
            "The admitted local code policy changed before dispatch."
        )
    remote = installation.store.planning_remote
    if remote is not None:
        remote_tip = repo.read_remote_ref_records(remote, repo.ref).splitlines()
        if remote_tip != [f"{view.snapshot.revision}\t{repo.ref}".encode()]:
            raise ValidationRejected(
                "The verified shared planning claim changed before dispatch."
            )


def _dispatch(view, claim: DeliveryClaim, provider) -> None:
    intent = claim.intent
    repo = view.repo
    target = RefIdentity(intent.target.ref)
    candidate = repo.read_tree(intent.result.commit)
    if candidate.tree != intent.result.tree:
        raise ValidationRejected("The admitted result tree changed.")

    def validate(before, proposed):
        if (before.revision, proposed.revision, proposed.tree) != (
            intent.previous_target,
            intent.result.commit,
            intent.result.tree,
        ):
            raise ValidationRejected(
                "The literal target or expected result changed before dispatch."
            )

    with ref_gate(
        repo, target, RefMutationKind.DELIVERY, delivery_validation=validate
    ) as gate:
        if provider(intent) != claim.grant:
            raise ValidationRejected(
                "The registered target mutation authority changed before dispatch."
            )
        _current_planning(view, claim)
        source_branch = view.binding.branch
        reviewed = intent.review.reviewed
        if source_branch is None or target_tip(repo, source_branch) != reviewed.head:
            raise ValidationRejected("The reviewed work ref changed before dispatch.")
        actual = target_tip(repo, target.name)
        if actual != intent.previous_target:
            raise ValidationRejected("The literal target changed before dispatch.")
        before = repo.read_tree(actual)
        gate(before, candidate)
        _cas_target(repo, intent)


def execute_delivery(
    authority: ReviewAuthority, intent: DeliveryIntent
) -> ManagedDeliveryResult:
    """Execute only a new independently authorized, shared-verified claim."""
    if authority.story != intent.review.story:
        return ManagedDeliveryResult(
            "refused", "Delivery intent belongs to another story."
        )
    try:
        with authority.workspace.lock():
            view = _load(authority, allow_closed=True)
            if read_claim(view, intent) is not None:
                return _reconcile(authority, intent)
            if view.attempt.closed or view.attempt.clock_mode != "review-stopped":
                return ManagedDeliveryResult(
                    "refused", "First delivery requires an open review-stopped attempt."
                )
            installation = authority.workspace.installation
            if installation.code_remote is not None or intent.application is not None:
                return ManagedDeliveryResult(
                    "pending",
                    "Hosted target effects require a registered hosted adapter.",
                )
            if _effective(view, intent.review.review_id) != intent.review:
                return ManagedDeliveryResult(
                    "refused",
                    "Exact current effective review authority is unavailable.",
                )
            if any(
                row.payload.attempt == intent.review.attempt
                and row.payload.generation == intent.review.generation
                for row in view.evidence.facts.get("core.delivery.admitted", ())
            ):
                return ManagedDeliveryResult(
                    "refused",
                    "The review generation already owns a single-use delivery claim.",
                )
            if target_tip(
                view.repo, intent.target.ref
            ) != intent.previous_target or _worktrees(
                view.repo, RefIdentity(intent.target.ref)
            ):
                return ManagedDeliveryResult(
                    "conflict", "The literal target moved or is checked out."
                )
            provider = authority.ports.delivery_mutation_authority
            grant = provider(intent) if callable(provider) else None
            if (
                not isinstance(grant, TargetMutationGrant)
                or grant.intent != intent.digest
            ):
                return ManagedDeliveryResult(
                    "pending", "Explicit target mutation authority is unavailable."
                )
            _validate_expected(view, intent)
            claim = DeliveryClaim(
                intent=intent,
                grant=grant,
                binding=view.binding.identity,
                code_revision=view.policy.revision,
            )
            admitted = _admit(view, claim)
            if admitted.command.local != LocalOutcome.COMPLETED or (
                installation.store.planning_remote is not None
                and admitted.command.publication != PublicationOutcome.VERIFIED
            ):
                return ManagedDeliveryResult(
                    "pending",
                    admitted.reason or "The claim is not verified before dispatch.",
                    planning=admitted,
                )
            current = _load(authority)
            if (
                current.snapshot != admitted.snapshot
                or read_claim(current, intent) != claim
                or _effective(current, intent.review.review_id) != intent.review
            ):
                return ManagedDeliveryResult(
                    "conflict", "The admitted authority changed before dispatch."
                )
            assert callable(provider)
            _dispatch(current, claim, provider)
            return _reconcile(authority, intent)
    except ValidationRejected as error:
        return ManagedDeliveryResult("conflict", str(error))
    except (ReviewUnavailable, OSError, GitCommandError) as error:
        return ManagedDeliveryResult("pending", str(error))
    except ValueError as error:
        return ManagedDeliveryResult("refused", str(error))

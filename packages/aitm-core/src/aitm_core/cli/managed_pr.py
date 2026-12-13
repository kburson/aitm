"""Mount typed managed pull request operations on the common dispatcher."""

import re
from hashlib import sha256

from aitm_core.cli.managed_catalog import (
    PrEffectDetail,
    PrObserveDetail,
    PrRefreshDetail,
    PrReviewDetail,
)
from aitm_core.cli.managed_lifecycle import _Refused, _Unavailable
from aitm_core.delivery.proofs import VerifiedDeliveryProof
from aitm_core.delivery.reconcile import ManagedDeliveryResult
from aitm_core.managed.governed_effects import GovernedEffectResult, PublishedEffect
from aitm_core.managed.governed_state import GovernedIntent
from aitm_core.managed.incarnations import IncarnationRecord
from aitm_core.managed.lifecycle_runtime import (
    GovernedPrEffectInvocation,
    GovernedPrReadInvocation,
    GovernedPrRecoveryInvocation,
    RetainedGovernedIntent,
    ScopedReviewEvidence,
)
from aitm_core.managed.operations import (
    OBSERVATION_VALUES,
    GovernedPrDecision,
    ObservationScope,
    RefreshDecision,
)
from aitm_core.models.attempts import SourceSnapshot
from aitm_core.models.common import CommandResult, LocalOutcome, PublicationOutcome
from aitm_core.models.operations import ReadExpectation
from aitm_core.providers.managed import (
    ChangeManagedReadiness,
    MergeManagedPullRequest,
    OrderedManagedReceipt,
    PushManagedSource,
    RefreshManagedSource,
    RetargetManagedPullRequest,
)
from aitm_core.store.backend import OperationResult, Snapshot
from aitm_core.verification.review_equivalence import EquivalenceResult

_ABSENT = PublicationOutcome.NOT_APPLICABLE
_PENDING = PublicationOutcome.PENDING
_VERIFIED = PublicationOutcome.VERIFIED


def _scope(arguments, access):
    return ObservationScope(
        access.installation.code_repository,
        arguments.pull_request,
        arguments.incarnation,
        arguments.story,
        arguments.binding,
        arguments.generation,
    )


def _subject(scope):
    return dict(
        story=scope.story,
        repository=scope.repository,
        pull_request=scope.pull_request,
        incarnation=scope.incarnation,
    )


def _pr_matches(bound, scope):
    return (
        bound.story,
        bound.source.repository,
        bound.expected.pull_request,
        bound.incarnation,
    ) == (scope.story, scope.repository, scope.pull_request, scope.incarnation)


def _same_pr(bound, scope):
    if not _pr_matches(bound, scope):
        raise _Refused("The managed pull request differs from its authenticated scope.")


def _public_reason(reason, status):
    if reason is None:
        return None
    if not isinstance(reason, str):
        raise ValueError("Invalid governed operation reason.")
    if re.fullmatch(r"[a-z][a-z0-9-]{0,120}", reason):
        return reason
    return f"Managed pull request status is {status}."


def _command(identity, local, publication=_ABSENT, reason=None, recovery=None):
    return CommandResult(
        operation_id=identity,
        local=local,
        publication=publication,
        evidence=() if reason is None else (reason,),
        recovery=recovery,
    )


def _project(reply, scope, identity):
    if not isinstance(
        reply, (GovernedPrDecision, GovernedEffectResult, ManagedDeliveryResult)
    ) or not isinstance(reply.status, str):
        raise ValueError("Unexpected governed operation result.")
    status = reply.status
    reason = _public_reason(reply.reason, status) if status is not None else None
    evidence = {}
    recovery = None
    publication = _ABSENT
    if isinstance(reply, GovernedPrDecision):
        local = {
            "admitted": LocalOutcome.UNAVAILABLE,
            "blocked": LocalOutcome.REFUSED,
            "unavailable": LocalOutcome.UNAVAILABLE,
        }.get(status)
    elif isinstance(reply, GovernedEffectResult):
        local = {
            "prepared": LocalOutcome.UNAVAILABLE,
            "pending": LocalOutcome.UNAVAILABLE,
            "unsupported": LocalOutcome.UNAVAILABLE,
            "held": LocalOutcome.CONFLICT,
            "verified": LocalOutcome.COMPLETED,
        }.get(status)
        if status in ("prepared", "pending"):
            publication, recovery = _PENDING, identity
        marker, receipt = reply.publication, reply.receipt
        if marker is not None:
            if not isinstance(marker, PublishedEffect):
                raise ValueError("Invalid ordered publication.")
            evidence.update(dispatch=marker.dispatch, ordered_claim=marker.claim)
            if status == "held":
                recovery = identity
        if status == "verified":
            if (
                not isinstance(receipt, OrderedManagedReceipt)
                or receipt.send.request.scope.operation_id != identity
                or not _pr_matches(receipt.send.request.scope, scope)
                or (marker is not None and marker.dispatch != receipt.send.dispatch)
            ):
                raise ValueError("Verified ordered result lacks its exact receipt.")
            coordinates = receipt.coordinates
            evidence.update(
                dispatch=receipt.send.dispatch,
                ordered_claim=receipt.send.claim,
                delivery_claim=receipt.send.delivery_claim,
                source=coordinates.source,
                target=coordinates.target.ref,
                target_base=coordinates.target_base,
                draft=coordinates.draft,
                result=receipt.landed,
                proof_refs=receipt.evidence,
            )
            publication = _VERIFIED
        elif receipt is not None:
            raise ValueError("Unverified ordered status carries an adopted result.")
    elif isinstance(reply, ManagedDeliveryResult):
        local = {
            "verified": LocalOutcome.COMPLETED,
            "pending": LocalOutcome.UNAVAILABLE,
            "refused": LocalOutcome.REFUSED,
            "conflict": LocalOutcome.CONFLICT,
            "historical": LocalOutcome.CONFLICT,
        }.get(status)
        if status == "pending":
            publication, recovery = _PENDING, identity
        if status == "verified":
            if (
                not isinstance(reply.proof, VerifiedDeliveryProof)
                or not isinstance(reply.planning, OperationResult)
                or reply.planning.command.local != LocalOutcome.COMPLETED
                or reply.planning.command.publication != _VERIFIED
            ):
                raise ValueError(
                    "Verified delivery lacks authenticated planning evidence."
                )
            publication = reply.planning.command.publication
        if reply.proof is not None:
            proof = reply.proof
            if not isinstance(proof, VerifiedDeliveryProof) or (
                proof.review.story,
                proof.target.repository,
            ) != (
                scope.story,
                scope.repository,
            ):
                raise ValueError("Delivery proof differs from the authenticated scope.")
            evidence.update(
                target=proof.target.ref,
                target_base=proof.previous_target,
                result=proof.result,
                proof_refs=proof.proof_refs,
            )
    if local is None:
        raise ValueError("Unexpected governed operation result.")
    return (
        _command(identity, local, publication, reason, recovery),
        PrEffectDetail(
            **_subject(scope),
            operation_id=identity,
            status=status,
            reason=reason,
            **evidence,
        ),
    )


def _effect(arguments, invocation, route, kind, matches):
    if not isinstance(invocation, GovernedPrEffectInvocation):
        raise _Refused("The runtime did not supply this governed mutation.")
    access = invocation.access
    scope = _scope(arguments, access)
    request = invocation.request
    if not isinstance(request, kind) or request.route != route:
        raise _Refused("The runtime supplied a different governed operation.")
    bound = request.scope
    _same_pr(bound, scope)
    if (bound.operation_id, bound.capability_version) != (
        arguments.operation_id,
        arguments.version,
    ) or not matches(request):
        raise _Refused("The governed effect differs from its expected coordinates.")
    return _project(
        invocation.service.run(access.session, request), scope, bound.operation_id
    )


def _result_is(arguments, request):
    return request.result == SourceSnapshot(commit=arguments.head, tree=arguments.tree)


def push(arguments, invocation, _identity):
    return _effect(
        arguments,
        invocation,
        "push",
        PushManagedSource,
        lambda request: _result_is(arguments, request),
    )


def refresh_source(arguments, invocation, _identity):
    return _effect(
        arguments,
        invocation,
        "refresh",
        RefreshManagedSource,
        lambda request: _result_is(arguments, request),
    )


def ready(arguments, invocation, _identity):
    return _effect(
        arguments, invocation, "ready", ChangeManagedReadiness, lambda _: True
    )


def retarget(arguments, invocation, _identity):
    return _effect(
        arguments,
        invocation,
        "retarget",
        RetargetManagedPullRequest,
        lambda request: (
            (
                request.destination.ref,
                request.destination_base,
                request.destination_incarnation,
            )
            == (
                arguments.destination,
                arguments.destination_base,
                arguments.destination_incarnation,
            )
        ),
    )


def merge(arguments, invocation, _identity):
    return _effect(
        arguments,
        invocation,
        "merge",
        MergeManagedPullRequest,
        lambda request: (
            request.method == arguments.method and _result_is(arguments, request)
        ),
    )


def reconcile(arguments, invocation, _identity):
    if not isinstance(invocation, GovernedPrRecoveryInvocation):
        raise _Refused("The runtime did not supply a retained governed effect.")
    scope = _scope(arguments, invocation.access)
    original = invocation.original
    if (
        not isinstance(original, RetainedGovernedIntent)
        or not isinstance(original.intent, GovernedIntent)
        or not isinstance(original.snapshot, Snapshot)
        or not isinstance(original.record, ReadExpectation)
        or original.record.digest is None
    ):
        raise _Unavailable("The runtime has no exact retained governed record.")
    intent = original.intent
    bound = intent.request.scope
    _same_pr(bound, scope)
    if (bound.operation_id, bound.capability_version) != (
        arguments.operation_id,
        arguments.version,
    ) or (intent.custody.principal, intent.custody.generation) != (
        invocation.access.session,
        scope.generation,
    ):
        raise _Refused(
            "The retained operation differs from the authenticated recovery."
        )
    pin = original.record
    repository = invocation.access.installation.repository
    raw = repository.read_blobs(original.snapshot.tree, (pin.path,))[pin.path]
    if raw is None or sha256(raw).hexdigest() != pin.digest:
        raise _Unavailable("The exact retained governed record is unavailable.")
    record = IncarnationRecord.model_validate_json(raw)
    if (
        record.path != pin.path
        or record.governed is None
        or record.governed.slot.intent != intent
        or (
            record.incarnation.identity,
            record.incarnation.key.story,
            record.incarnation.key.role,
            record.incarnation.source,
        )
        != (bound.incarnation, bound.story, bound.role, bound.source)
    ):
        raise _Refused("The journal does not retain this exact original operation.")
    return _project(
        invocation.service.reconcile(invocation.access.session, intent),
        scope,
        bound.operation_id,
    )


def _read_scope(arguments, invocation):
    if not isinstance(invocation, GovernedPrReadInvocation):
        raise _Refused("The runtime did not supply scoped pull request observation.")
    scope = _scope(arguments, invocation.access)
    if invocation.scope != scope:
        raise _Refused(
            "The observation differs from the authenticated pull request scope."
        )
    return scope


def refresh_target(arguments, invocation, identity):
    scope = _read_scope(arguments, invocation)
    reply = invocation.service.refresh_target(invocation.access.session, scope)
    if not isinstance(reply, RefreshDecision) or not isinstance(reply.status, str):
        raise ValueError("Unexpected target refresh result.")
    allowed = {
        "retained": LocalOutcome.COMPLETED,
        "rework": LocalOutcome.REFUSED,
        "unchanged": LocalOutcome.COMPLETED,
        "unavailable": LocalOutcome.UNAVAILABLE,
    }
    comparison = reply.result
    if comparison is not None and not isinstance(comparison, EquivalenceResult):
        raise ValueError("Invalid target comparison evidence.")
    if (
        reply.status not in allowed
        or (
            reply.status in ("retained", "rework")
            and (
                comparison is None
                or not isinstance(reply.proof_ref, str)
                or not reply.proof_ref.strip()
            )
        )
        or (
            reply.status == "unchanged"
            and (comparison is None or comparison.status != "unchanged")
        )
    ):
        raise ValueError("Target refresh lacks its exact evidence.")
    if comparison is not None:
        candidate = comparison.candidate
        if (
            candidate.story,
            candidate.incarnation,
            candidate.generation,
            candidate.source.repository,
            str(candidate.pull_request),
        ) != (
            scope.story,
            scope.incarnation,
            scope.generation,
            scope.repository,
            scope.pull_request,
        ):
            raise ValueError(
                "The comparison differs from the authenticated pull request scope."
            )
    if reply.status == "retained" and comparison.status != "target-tip-equivalent":
        raise ValueError("The retained comparison did not qualify.")
    if reply.status == "rework" and not comparison.requires_fresh_xpr:
        raise ValueError("The comparison does not require fresh XPR.")
    publication = _VERIFIED if reply.status in ("retained", "rework") else _ABSENT
    reason = _public_reason(reply.reason, reply.status)
    return (
        _command(identity, allowed[reply.status], publication, reason),
        PrRefreshDetail(
            **_subject(scope),
            status=reply.status,
            reason=reason,
            previous_base=comparison.previous.source.base if comparison else None,
            current_base=comparison.candidate.source.base if comparison else None,
            review_id=comparison.review_id if comparison else None,
            activation_event=comparison.activation_event if comparison else None,
            proof_ref=reply.proof_ref,
        ),
    )


def observe(arguments, invocation, identity):
    scope = _read_scope(arguments, invocation)
    value = invocation.service.observe_pr(
        invocation.access.session, scope, frozenset(arguments.fields)
    )
    if value is None:
        raise _Unavailable("Scoped pull request evidence is unavailable.")
    if not isinstance(value, dict) or any(
        key not in arguments.fields
        or not isinstance(entry, str)
        or entry not in OBSERVATION_VALUES[key]
        for key, entry in value.items()
    ):
        raise ValueError("Invalid scoped pull request evidence.")
    independent = None
    if "review" in value and invocation.review_evidence is not None:
        observed = invocation.review_evidence(scope)
        if observed is not None:
            if (
                not isinstance(observed, ScopedReviewEvidence)
                or observed.scope != scope
                or not isinstance(observed.detail, PrReviewDetail)
                or observed.detail.source.repository != scope.repository
            ):
                raise _Refused(
                    "The structured Review evidence is outside the scoped pull request."
                )
            independent = observed.detail
            if independent.projection == "verified" and not independent.projection_refs:
                raise ValueError("The Review projection lacks its exact evidence.")
    return _command(identity, LocalOutcome.COMPLETED), PrObserveDetail(
        **_subject(scope),
        **value,
        independent_review=independent,
    )

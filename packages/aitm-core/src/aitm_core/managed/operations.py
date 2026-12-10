"""Core admission for exactly scoped managed pull request operations."""

from collections.abc import Callable, Mapping
from dataclasses import dataclass, replace
from typing import TYPE_CHECKING, Literal

from aitm_core.delivery.intent import DeliveryIntent
from aitm_core.machine.guards import GuardDecision
from aitm_core.managed.claims import Custody
from aitm_core.models.attempts import AttemptRecord, SourceSnapshot
from aitm_core.models.config import DeliveryTarget
from aitm_core.models.evidence import ComposedSourceReceipt
from aitm_core.models.operations import ReadExpectation, story_event_path
from aitm_core.verification.guards import (
    AuthenticatedHostedPort,
    LocalCandidateProof,
    VerificationBasis,
    candidate_guard,
    latest_managed_pre_push,
    local_candidate_guard,
)
from aitm_core.verification.review_equivalence import (
    EquivalenceResult,
    ReviewCandidate,
    ReviewedScope,
    compare_review_scope,
)

if TYPE_CHECKING:
    from aitm_core.delivery.intent import HostedMergeReservation
    from aitm_core.delivery.reconcile import ManagedDeliveryResult
    from aitm_core.managed.governed_effects import (
        GovernedEffectResult,
        GovernedIntent,
        MergeDispatchAuthority,
        OrderedEffectAuthority,
        PublishedEffect,
    )
    from aitm_core.providers.managed import ManagedPrCoordinates, OrderedManagedRequest
    from aitm_core.reviews.activation import ReviewAuthority
    from aitm_core.store.backend import Snapshot


@dataclass(frozen=True, slots=True)
class RepairNomination:
    pull_request: str
    source: SourceSnapshot
    target: DeliveryTarget
    target_base: str


@dataclass(frozen=True, slots=True)
class DefaultHold:
    token: str
    held: bool
    nominated: RepairNomination | None = None
    reads: tuple[ReadExpectation, ...] = ()


@dataclass(frozen=True, slots=True)
class GovernedPrPolicy:
    default_target: DeliveryTarget
    readiness_qualified: bool = False


@dataclass(frozen=True, slots=True)
class DefaultDecision:
    passed: bool
    reason: str
    hold: DefaultHold | None = None


def approve_source_write(role: str, route: str, *, explicit: bool) -> bool:
    """Apply the destination ref's integration role to every source write."""
    if route == "refresh-source":
        return explicit and role in ("working", "reviewed-target", "owner-work-target")
    return route == "push" and (
        role == "working" or role == "owner-work-target" and explicit
    )


def protect_default_target(
    policy: GovernedPrPolicy,
    target: DeliveryTarget,
    route: str,
    *,
    pull_request: str,
    source: SourceSnapshot,
    target_base: str,
    read_hold: Callable[[DeliveryTarget], DefaultHold | None],
    full_ci: bool = False,
    reviewed: bool = False,
) -> DefaultDecision:
    if target != policy.default_target:
        return DefaultDecision(True, "non-default-policy")
    hold = read_hold(target)
    if hold is None:
        return DefaultDecision(False, "protected-default-hold-unavailable")
    if route not in ("ready", "merge"):
        return DefaultDecision(True, "protected-default-order-required", hold)
    if not policy.readiness_qualified:
        return DefaultDecision(False, "protected-default-readiness-unqualified", hold)
    nominated = RepairNomination(pull_request, source, target, target_base)
    if hold.held and (hold.nominated != nominated or not (full_ci and reviewed)):
        return DefaultDecision(False, "protected-default-held", hold)
    return DefaultDecision(True, "protected-default-policy-qualified", hold)


def qualify_pre_push(
    basis: VerificationBasis,
    source: SourceSnapshot,
    proof: LocalCandidateProof | None,
    *,
    composed: ComposedSourceReceipt | None = None,
) -> GuardDecision:
    if basis.candidate.source != source:
        return GuardDecision("blocked", "source-push-candidate-stale")
    return local_candidate_guard(basis, lambda _: proof, composed=composed)


@dataclass(frozen=True, slots=True)
class ObservationScope:
    repository: str
    pull_request: str
    incarnation: str
    story: int
    binding: str
    generation: int


OBSERVATION_VALUES = {
    "state": frozenset(("draft", "open", "closed", "merged")),
    "ci": frozenset(("pending", "passed", "failed", "unavailable")),
    "review": frozenset(("pending", "approved", "changes-requested", "unavailable")),
}


def observe_managed_pr(
    bound: ObservationScope,
    requested: ObservationScope,
    allowed: frozenset[str],
    fields: frozenset[str],
    query: Callable[[ObservationScope, frozenset[str]], Mapping[str, str]],
) -> dict[str, str] | None:
    """Resolve observation from the live binding and filter to typed results."""
    if requested != bound:
        return None
    projected = allowed & fields & frozenset(OBSERVATION_VALUES)
    if not projected:
        return {}
    result = query(bound, projected)
    return {
        key: value
        for key, value in result.items()
        if key in projected and value in OBSERVATION_VALUES[key]
    }


@dataclass(frozen=True, slots=True)
class SourceWriteGrant:
    route: Literal["push", "refresh"]
    before: SourceSnapshot
    result: SourceSnapshot
    ref: DeliveryTarget
    target_base: str
    proof_ref: str


@dataclass(frozen=True, slots=True)
class DestinationAdmission:
    target: DeliveryTarget
    base: str
    incarnation: str | None
    proof_ref: str
    reads: tuple[ReadExpectation, ...]


@dataclass(frozen=True, slots=True)
class GovernedPrBasis:
    """Current facts derived by installed, authenticated authority readers."""

    session: str
    snapshot: "Snapshot"
    access: ObservationScope
    provider: str
    role: str
    source: DeliveryTarget
    expected: "ManagedPrCoordinates"
    custody: Custody
    policy_digest: str
    workflow_digest: str
    policy: GovernedPrPolicy
    capabilities: frozenset[tuple[str, int]]
    proof_refs: tuple[str, ...]
    read_pins: tuple[ReadExpectation, ...]
    observe_fields: frozenset[str] = frozenset()
    source_role: str = "unknown"
    source_write: SourceWriteGrant | None = None
    retarget: DestinationAdmission | None = None
    attempt: AttemptRecord | None = None
    verification: VerificationBasis | None = None
    verification_epoch: int = 0
    local: LocalCandidateProof | None = None
    hosted: AuthenticatedHostedPort | None = None
    composed: ComposedSourceReceipt | None = None
    full_ci: bool = False
    hosted_pr: int | None = None
    retained_refresh: "RefreshPublication | None" = None
    reviewed: ReviewedScope | None = None
    candidate: ReviewCandidate | None = None
    review_authority: "ReviewAuthority | None" = None
    delivery_intent: DeliveryIntent | None = None
    delivery_fenced: bool = False

    def covers(self, session: str, request: "OrderedManagedRequest") -> bool:
        scope = request.scope
        return (
            self.session == session
            and self.access.repository == self.source.repository
            and self.access.pull_request == self.expected.pull_request
            and self.access.generation == self.custody.generation
            and self.custody.kind == "session"
            and (scope.provider, scope.story, scope.role, scope.incarnation)
            == (self.provider, self.access.story, self.role, self.access.incarnation)
            and (scope.source, scope.expected) == (self.source, self.expected)
            and (request.route, scope.capability_version) in self.capabilities
        )


type ReadPrBasis = Callable[[str, "Snapshot | None"], GovernedPrBasis | None]
type RecordRefresh = Callable[
    [GovernedPrBasis, EquivalenceResult], "RefreshPublication | None"
]


@dataclass(frozen=True, slots=True)
class GovernedPrDecision:
    status: Literal["admitted", "blocked", "unavailable"]
    reason: str
    intent: "GovernedIntent | None" = None
    equivalence: EquivalenceResult | None = None


def _matching_verification(
    live: GovernedPrBasis,
) -> tuple[VerificationBasis, AttemptRecord] | None:
    check, attempt = live.verification, live.attempt
    if (
        check is None
        or attempt is None
        or attempt.closed
        or live.verification_epoch != live.expected.authorization_epoch
        or (attempt.binding, attempt.generation, attempt.started.attempt)
        != (live.access.binding, live.custody.generation, live.custody.attempt)
        or (check.story, check.attempt, check.generation, check.policy)
        != (
            live.access.story,
            live.custody.attempt,
            live.custody.generation,
            live.policy_digest,
        )
    ):
        return None
    execution = latest_managed_pre_push(attempt)
    if (
        execution is None
        or (execution.phase, execution.outcome, execution.candidate)
        != ("finished", "passed", check.candidate)
        or not execution.proof
        or execution.proof not in live.proof_refs
    ):
        return None
    if check.source_proof == "composed":
        proof = live.composed
        if proof is None or (
            proof.binding,
            proof.incarnation,
            proof.branch,
            proof.upstream,
            proof.upstream_incarnation,
            proof.upstream_source.commit,
        ) != (
            live.access.binding,
            live.access.incarnation,
            live.source.ref,
            live.expected.target,
            live.expected.target_incarnation,
            live.expected.target_base,
        ):
            return None
    return check, attempt


def _current_review(live: GovernedPrBasis) -> EquivalenceResult | None:
    verification = live.verification
    previous, candidate = live.reviewed, live.candidate
    if (
        verification is None
        or verification.hosted is None
        or previous is None
        or candidate is None
        or live.verification_epoch != live.expected.authorization_epoch
        or not _on_current_pr(live, verification)
    ):
        return None
    scope = candidate.scope
    if (
        scope.story,
        scope.attempt,
        scope.generation,
        scope.incarnation,
        scope.policy_digest,
        scope.hosted,
    ) != (
        live.access.story,
        live.custody.attempt,
        live.custody.generation,
        live.access.incarnation,
        live.policy_digest,
        verification.hosted,
    ):
        return None
    return compare_review_scope(previous, candidate)


def _on_current_pr(live: GovernedPrBasis, check: VerificationBasis) -> bool:
    candidate = check.hosted
    return candidate is not None and (
        candidate.repository,
        candidate.pull_request,
        candidate.target,
        candidate.base,
        candidate.source,
    ) == (
        live.source.repository,
        live.hosted_pr,
        live.expected.target.ref,
        live.expected.target_base,
        live.expected.source,
    )


def _hosted_guard(live: GovernedPrBasis) -> GuardDecision:
    qualification = _matching_verification(live)
    if qualification is None:
        return GuardDecision("unavailable", "managed-candidate-proof-unavailable")
    check, _ = qualification
    if not _on_current_pr(live, check):
        return GuardDecision("blocked", "hosted-candidate-does-not-match-pr")
    return candidate_guard(
        check, lambda _: live.local, live.hosted, composed=live.composed
    )


def _grant_source_write(live: GovernedPrBasis, request) -> bool:
    grant = live.source_write
    explicit = grant is not None and (
        grant.route,
        grant.before,
        grant.result,
        grant.ref,
        grant.target_base,
    ) == (
        request.route,
        live.expected.source,
        request.result,
        live.source,
        live.expected.target_base,
    )
    explicit = bool(explicit and grant and grant.proof_ref in live.proof_refs)
    route = "refresh-source" if request.route == "refresh" else request.route
    return approve_source_write(live.source_role, route, explicit=explicit)


def admit_governed_operation(
    live: GovernedPrBasis,
    session: str,
    request: "OrderedManagedRequest",
    read_hold: Callable[[DeliveryTarget], DefaultHold | None],
) -> GovernedPrDecision:
    """Join current qualified evidence before reserving a single host effect."""
    from aitm_core.managed.governed_effects import GovernedIntent
    from aitm_core.providers.managed import (
        MergeManagedPullRequest,
        OrderedHold,
        PushManagedSource,
        RefreshManagedSource,
        RetargetManagedPullRequest,
    )

    if not live.covers(session, request):
        return GovernedPrDecision("blocked", "managed-runtime-scope-mismatch")
    if live.delivery_fenced:
        return GovernedPrDecision("blocked", "managed-delivery-fenced")
    route, expected = request.route, live.expected
    if isinstance(request, (PushManagedSource, RefreshManagedSource)):
        if not _grant_source_write(live, request):
            return GovernedPrDecision("blocked", "source-ref-write-policy")
        current = _matching_verification(live)
        if current is None:
            return GovernedPrDecision(
                "unavailable", "managed-candidate-proof-unavailable"
            )
        local = qualify_pre_push(
            current[0], request.result, live.local, composed=live.composed
        )
        if local.status != "pass":
            status = "unavailable" if local.status == "unavailable" else "blocked"
            return GovernedPrDecision(status, local.code)

    default_target = expected.target
    reads = live.read_pins
    if isinstance(request, RetargetManagedPullRequest):
        grant = live.retarget
        if (
            grant is None
            or (
                grant.target,
                grant.base,
                grant.incarnation,
            )
            != (
                request.destination,
                request.destination_base,
                request.destination_incarnation,
            )
            or grant.proof_ref not in live.proof_refs
            or not grant.reads
        ):
            return GovernedPrDecision("blocked", "retarget-destination-unqualified")
        reads = (*reads, *grant.reads)
        if request.destination == live.policy.default_target:
            default_target = request.destination

    reviewed = _current_review(live) if route in ("ready", "merge") else None
    if route in ("ready", "merge"):
        checked = _hosted_guard(live)
        if checked.status != "pass":
            status = "unavailable" if checked.status == "unavailable" else "blocked"
            return GovernedPrDecision(status, checked.code, equivalence=reviewed)

    default = protect_default_target(
        live.policy,
        default_target,
        route,
        pull_request=expected.pull_request,
        source=expected.source,
        target_base=expected.target_base,
        read_hold=read_hold,
        full_ci=live.full_ci,
        reviewed=reviewed is not None and not reviewed.requires_fresh_xpr,
    )
    if not default.passed:
        return GovernedPrDecision("blocked", default.reason, equivalence=reviewed)
    if isinstance(request, MergeManagedPullRequest):
        if reviewed is None or reviewed.requires_fresh_xpr:
            return GovernedPrDecision(
                "unavailable", "fresh-independent-review-required", equivalence=reviewed
            )
        if not _exact_delivery_intent(live, request, reviewed):
            return GovernedPrDecision(
                "blocked", "exact-c41-intent-unavailable", equivalence=reviewed
            )

    hold = default.hold
    predicate = None
    if hold is not None:
        if not hold.reads:
            return GovernedPrDecision(
                "unavailable", "protected-default-read-pin-unavailable"
            )
        nominated = hold.nominated if hold.held else None
        reads = (*reads, *hold.reads)
    try:
        if hold is not None:
            predicate = OrderedHold(
                ref=default_target.ref,
                revision=hold.token,
                decision="repair" if nominated else "hold" if hold.held else "clear",
                repair_pull_request=nominated.pull_request if nominated else None,
                repair_head=nominated.source.commit if nominated else None,
            )
        scope = request.scope.model_copy(
            update={"proof_refs": live.proof_refs, "hold": predicate}
        )
        bound = request.model_copy(update={"scope": scope})
        intent = GovernedIntent(
            request=bound,
            custody=live.custody,
            policy=live.policy_digest,
            workflow=live.workflow_digest,
            preconditions=tuple(dict.fromkeys(reads)),
        )
    except ValueError:
        return GovernedPrDecision("unavailable", "managed-effect-authority-invalid")
    return GovernedPrDecision("admitted", "exact-governed-admission", intent, reviewed)


def _exact_delivery_intent(
    live: GovernedPrBasis, request, reviewed: EquivalenceResult
) -> bool:
    intent, authority = live.delivery_intent, live.review_authority
    if intent is None or authority is None:
        return False
    review = intent.review
    if (
        intent.digest,
        intent.target,
        intent.previous_target,
        intent.method,
        intent.result,
        review.story,
        review.attempt,
        review.generation,
        review.review_id,
        review.activation_event,
        review.policy_digest,
        review.reviewed,
        authority.story,
        authority.binding,
        authority.generation,
    ) != (
        request.claim,
        live.expected.target,
        live.expected.target_base,
        request.method,
        request.result,
        live.access.story,
        live.custody.attempt,
        live.custody.generation,
        reviewed.review_id,
        reviewed.activation_event,
        live.policy_digest,
        reviewed.previous.source,
        live.access.story,
        live.access.binding,
        live.access.generation,
    ):
        return False
    application = intent.application
    if reviewed.status == "target-tip-equivalent":
        return (
            application is not None
            and live.retained_refresh is not None
            and application.equivalence == reviewed == live.retained_refresh.result
            and live.retained_refresh.read.digest is not None
            and live.retained_refresh.read in live.read_pins
            and application.ci.proof_ref in live.proof_refs
        )
    return application is None


@dataclass(frozen=True, slots=True)
class RefreshPublication:
    """Exact shared publication of a comparison for the current PR."""

    result: EquivalenceResult
    read: ReadExpectation


@dataclass(frozen=True, slots=True)
class RefreshDecision:
    status: Literal["retained", "rework", "unchanged", "unavailable"]
    reason: str
    result: EquivalenceResult | None = None
    proof_ref: str | None = None


type IntentAuthorizer = Callable[["GovernedIntent", "Snapshot"], bool]
type OpenEffectAuthority = Callable[
    [IntentAuthorizer, IntentAuthorizer], "OrderedEffectAuthority"
]
type ReadDefaultHold = Callable[[GovernedPrBasis, DeliveryTarget], DefaultHold | None]
type ReadObservation = Callable[[ObservationScope, frozenset[str]], Mapping[str, str]]


@dataclass(frozen=True, slots=True)
class GovernedPrService:
    """Drive qualified provider effects through the shared ordered authority."""

    current: ReadPrBasis
    read_hold: ReadDefaultHold
    open_effects: OpenEffectAuthority
    retain_refresh: RecordRefresh
    observe: ReadObservation

    def observe_pr(
        self, session: str, expected: ObservationScope, fields: frozenset[str]
    ) -> dict[str, str] | None:
        view = self.current(session, None)
        if (
            view is None
            or view.session != session
            or ("observe", 1) not in view.capabilities
        ):
            return None
        return observe_managed_pr(
            view.access, expected, view.observe_fields, fields, self.observe
        )

    def refresh_target(
        self, session: str, expected: ObservationScope
    ) -> RefreshDecision:
        view = self.current(session, None)
        if (
            view is None
            or view.session != session
            or view.access != expected
            or view.delivery_fenced
            or ("refresh-target", 1) not in view.capabilities
        ):
            return RefreshDecision("unavailable", "managed-refresh-scope-unavailable")
        result = _current_review(view)
        if result is None:
            return RefreshDecision("unavailable", "managed-review-basis-unavailable")
        if result.status == "unchanged":
            return RefreshDecision("unchanged", result.reason, result)
        proof = self.retain_refresh(view, result)
        if proof is None or proof.result != result or proof.read.digest is None:
            return RefreshDecision(
                "unavailable", "managed-refresh-publication-unavailable"
            )
        status = "rework" if result.requires_fresh_xpr else "retained"
        return RefreshDecision(status, result.reason, result, proof.read.path)

    def _admit(
        self,
        session: str,
        request: "OrderedManagedRequest",
        snapshot: "Snapshot | None" = None,
    ) -> tuple[GovernedPrDecision, GovernedPrBasis | None]:
        view = self.current(session, snapshot)
        if view is None or (snapshot is not None and view.snapshot != snapshot):
            return GovernedPrDecision(
                "unavailable", "managed-runtime-unavailable"
            ), None
        decision = admit_governed_operation(
            view, session, request, lambda ref: self.read_hold(view, ref)
        )
        return decision, view

    def _readback_authorized(
        self, session: str, intent: "GovernedIntent", snapshot: "Snapshot"
    ) -> bool:
        view = self.current(session, snapshot)
        scope = intent.request.scope
        return (
            view is not None
            and view.session == session
            and view.snapshot == snapshot
            and view.custody == intent.custody
            and (
                scope.provider,
                scope.story,
                scope.role,
                scope.incarnation,
                scope.source,
            )
            == (
                view.provider,
                view.access.story,
                view.role,
                view.access.incarnation,
                view.source,
            )
            and scope.expected.pull_request == view.access.pull_request
            and (intent.request.route, scope.capability_version) in view.capabilities
        )

    def run(
        self, session: str, request: "OrderedManagedRequest"
    ) -> "GovernedPrDecision | GovernedEffectResult | ManagedDeliveryResult":
        from aitm_core.managed.governed_effects import MergeDispatchAuthority
        from aitm_core.providers.managed import MergeManagedPullRequest

        decision, view = self._admit(session, request)
        if decision.intent is None or view is None:
            return decision
        grants: list[MergeDispatchAuthority] = []

        def authorize(intent: "GovernedIntent", snapshot: "Snapshot") -> bool:
            current = self.current(session, snapshot)
            if current is None or current.snapshot != snapshot:
                return False
            if grants:
                current = replace(current, delivery_fenced=False)
            live = admit_governed_operation(
                current, session, request, lambda ref: self.read_hold(current, ref)
            )
            if live.intent is None:
                return False
            if not grants:
                return live.intent == intent
            expected_pins = {pin.path: pin for pin in intent.preconditions}
            journal = story_event_path(intent.request.scope.story)
            for pin in grants[0].preconditions:
                if pin.path == journal and pin.path in expected_pins:
                    expected_pins[pin.path] = pin
            return (
                live.intent.model_copy(update={"preconditions": intent.preconditions})
                == intent
                and {pin.path: pin for pin in live.intent.preconditions}
                == expected_pins
            )

        ordered = self.open_effects(
            authorize,
            lambda intent, snapshot: self._readback_authorized(
                session, intent, snapshot
            ),
        )
        if not isinstance(request, MergeManagedPullRequest):
            return ordered.execute(decision.intent)

        def before_send(intent: "GovernedIntent", published: "PublishedEffect"):
            created = self._authorize_merge(session, intent, published)
            if created is not None:
                grants.append(created)
            return created

        effect = ordered.execute(decision.intent, before_send=before_send)
        return _retain_landed_merge(view, effect)

    def _authorize_merge(
        self, session: str, intent: "GovernedIntent", published: "PublishedEffect"
    ) -> "MergeDispatchAuthority | None":
        from aitm_core.delivery.hosted import publish_hosted_claim
        from aitm_core.managed.governed_effects import MergeDispatchAuthority

        view = self.current(session, None)
        if (
            view is None
            or view.delivery_intent is None
            or view.review_authority is None
        ):
            return None
        decision = admit_governed_operation(
            view, session, intent.request, lambda ref: self.read_hold(view, ref)
        )
        if decision.intent != intent:
            return None
        reservation = _merge_reservation(view, published)
        if reservation is None:
            return None
        created = publish_hosted_claim(
            view.review_authority,
            view.delivery_intent,
            reservation=reservation,
            related_reads=intent.preconditions,
        )
        if created.status != "admitted" or created.claim is None:
            return None
        return MergeDispatchAuthority(
            delivery_claim=created.claim.digest,
            preconditions=created.preconditions,
            newly_published=True,
        )

    def reconcile(
        self, session: str, intent: "GovernedIntent"
    ) -> "GovernedPrDecision | GovernedEffectResult | ManagedDeliveryResult":
        from aitm_core.delivery.hosted import read_hosted_claim
        from aitm_core.providers.managed import MergeManagedPullRequest

        view = self.current(session, None)
        if view is None or not self._readback_authorized(
            session, intent, view.snapshot
        ):
            return GovernedPrDecision("blocked", "managed-readback-scope-mismatch")
        ordered = self.open_effects(
            lambda _intent, _snapshot: False,
            lambda original, snapshot: self._readback_authorized(
                session, original, snapshot
            ),
        )
        if not isinstance(intent.request, MergeManagedPullRequest):
            return ordered.reconcile(intent)
        if (
            view.review_authority is None
            or view.delivery_intent is None
            or view.delivery_intent.digest != intent.request.claim
        ):
            return GovernedPrDecision(
                "unavailable", "original-hosted-intent-unavailable"
            )
        published = ordered.original_send(intent)
        reservation = _merge_reservation(view, published) if published else None
        if reservation is None:
            return GovernedPrDecision("unavailable", "original-hosted-send-unavailable")
        claim = read_hosted_claim(
            view.review_authority, view.delivery_intent, reservation=reservation
        )
        if claim is None:
            return GovernedPrDecision(
                "unavailable", "original-hosted-claim-unavailable"
            )
        return _retain_landed_merge(
            view, ordered.reconcile(intent, delivery_claim=claim.digest)
        )


def _merge_reservation(
    live: GovernedPrBasis, publication: "PublishedEffect"
) -> "HostedMergeReservation | None":
    from aitm_core.delivery.intent import HostedMergeReservation

    if live.hosted_pr is None or str(live.hosted_pr) != live.expected.pull_request:
        return None
    return HostedMergeReservation(
        repository=live.source.repository,
        pull_request=live.hosted_pr,
        incarnation=live.access.incarnation,
        dispatch=publication.dispatch,
        read=publication.read,
    )


def _retain_landed_merge(
    live: GovernedPrBasis, effect: "GovernedEffectResult"
) -> "GovernedEffectResult | ManagedDeliveryResult":
    from aitm_core.delivery.hosted import HostedMergeObservation, reconcile_hosted_claim
    from aitm_core.delivery.reconcile import ManagedDeliveryResult
    from aitm_core.providers.managed import MergeManagedPullRequest

    receipt, publication = effect.receipt, effect.publication
    if effect.status != "verified":
        return effect
    if (
        receipt is None
        or publication is None
        or receipt.landed is None
        or receipt.send.delivery_claim is None
        or live.delivery_intent is None
        or live.review_authority is None
    ):
        return ManagedDeliveryResult(
            "pending", "The exact hosted merge has no attributable C41 readback."
        )
    request = receipt.send.request
    reservation = _merge_reservation(live, publication)
    if reservation is None or not isinstance(request, MergeManagedPullRequest):
        return ManagedDeliveryResult(
            "pending", "The hosted merge reservation could not be verified."
        )
    observed = HostedMergeObservation(
        repository=reservation.repository,
        pull_request=reservation.pull_request,
        incarnation=reservation.incarnation,
        dispatch=receipt.send.dispatch,
        claim=receipt.send.delivery_claim,
        previous=request.scope.expected.target_base,
        result=receipt.landed,
        method=request.method,
        proof_ref=receipt.evidence[0],
    )
    return reconcile_hosted_claim(
        live.review_authority,
        live.delivery_intent,
        reservation=reservation,
        observe=lambda _: observed,
    )

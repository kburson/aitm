"""Order narrow C80 host effects in the retained C83 incarnation history."""

from collections.abc import Callable
from dataclasses import dataclass
from hashlib import sha256
from pathlib import PurePosixPath
from typing import Literal

from aitm_core.managed.claims import EffectClaim, EffectProof, ManagedConflict
from aitm_core.managed.governed_state import (
    GovernedEffectSlot,
    GovernedState,
    adopted_effect,
)
from aitm_core.managed.governed_state import (
    GovernedIntent as GovernedIntent,
)
from aitm_core.managed.incarnations import (
    IncarnationRecord,
    ManagedAuthority,
    ManagedPublicationPending,
    ResourceKey,
    _View,
)
from aitm_core.models.events import DIGEST
from aitm_core.models.operations import OperationFact, ReadExpectation, story_event_path
from aitm_core.providers.managed import (
    ManagedPrCoordinates,
    MergeManagedPullRequest,
    OrderedManagedDispatch,
    OrderedManagedGitHostProvider,
    OrderedManagedQualification,
    OrderedManagedReceipt,
    PushManagedSource,
    RefreshManagedSource,
)
from aitm_core.store.backend import Snapshot


class PublishedEffect(OperationFact):
    claim: DIGEST
    dispatch: str
    read: ReadExpectation


class MergeDispatchAuthority(OperationFact):
    delivery_claim: DIGEST
    preconditions: tuple[ReadExpectation, ...] = ()
    newly_published: bool = False


@dataclass(frozen=True, slots=True)
class GovernedEffectResult:
    status: Literal["prepared", "pending", "verified", "unsupported", "held"]
    reason: str | None = None
    receipt: OrderedManagedReceipt | None = None
    publication: PublishedEffect | None = None


type BeforeMergeSend = Callable[
    [GovernedIntent, PublishedEffect], MergeDispatchAuthority | None
]


class _Unsupported(ValueError):
    pass


def _pin(path: str, content: bytes | None) -> ReadExpectation:
    return ReadExpectation(
        path=path, digest=None if content is None else sha256(content).hexdigest()
    )


def verify_merge_reservation(
    content: bytes,
    *,
    path: str,
    repository: str,
    pull_request: str,
    incarnation: str,
    dispatch: str,
    delivery_intent: str,
) -> bool:
    """Verify the immutable published C83 sent marker for an exact C41 intent."""
    try:
        record = IncarnationRecord.model_validate_json(content)
    except ValueError:
        return False
    state = record.governed
    if (
        state is None
        or record.path != path
        or record.model_dump_json().encode() != content
    ):
        return False
    slot = state.slot
    request = slot.intent.request
    return (
        isinstance(request, MergeManagedPullRequest)
        and slot.claim.state == "sent"
        and slot.claim.dispatch == dispatch
        and request.claim == delivery_intent
        and request.scope.source.repository == repository
        and request.scope.expected.pull_request == pull_request
        and request.scope.incarnation == incarnation
    )


class OrderedEffectAuthority:
    """Publish the exact effect before host dispatch and reconcile typed readback."""

    def __init__(
        self,
        managed: ManagedAuthority,
        authorize: Callable[[GovernedIntent, Snapshot], bool],
        resolve: Callable[
            [GovernedIntent, Snapshot], OrderedManagedGitHostProvider | None
        ],
        *,
        authorize_reconcile: Callable[[GovernedIntent, Snapshot], bool] | None = None,
    ) -> None:
        self.managed = managed
        self.authorize = authorize
        self.authorize_reconcile = (
            authorize if authorize_reconcile is None else authorize_reconcile
        )
        self.resolve = resolve

    def effective(self, key: ResourceKey) -> ManagedPrCoordinates | None:
        record = self.managed.read(key)
        return (
            None
            if record is None or record.governed is None
            else record.governed.effective
        )

    def prepare(self, intent: GovernedIntent) -> GovernedEffectResult:
        return self._run(
            lambda: self._prepare(GovernedIntent.model_validate(intent))[2]
        )

    def execute(
        self,
        intent: GovernedIntent,
        *,
        before_send: BeforeMergeSend | None = None,
        delivery_claim: str | None = None,
    ) -> GovernedEffectResult:
        return self._run(
            lambda: self._execute(
                GovernedIntent.model_validate(intent), before_send, delivery_claim
            )
        )

    def reconcile(
        self, intent: GovernedIntent, *, delivery_claim: str | None = None
    ) -> GovernedEffectResult:
        return self._run(
            lambda: self._reconcile(
                GovernedIntent.model_validate(intent), delivery_claim
            )
        )

    @staticmethod
    def _run(run: Callable[[], GovernedEffectResult]) -> GovernedEffectResult:
        try:
            return run()
        except ManagedPublicationPending as error:
            return GovernedEffectResult("pending", str(error))
        except OSError:
            return GovernedEffectResult(
                "pending", "Awaiting exact ordered effect readback."
            )
        except _Unsupported as error:
            return GovernedEffectResult("unsupported", str(error))
        except ValueError as error:
            return GovernedEffectResult("held", str(error))

    @staticmethod
    def _key(intent: GovernedIntent) -> ResourceKey:
        scope = intent.request.scope
        return ResourceKey(
            story=scope.story, repository=scope.source.repository, role=scope.role
        )

    def _current(
        self, intent: GovernedIntent, *, sending: bool = False
    ) -> tuple[_View, IncarnationRecord]:
        view = self.managed._view()
        record = self.managed._read(view, self._key(intent))
        scope = intent.request.scope
        authorize = self.authorize if sending else self.authorize_reconcile
        if (
            record is None
            or record.incarnation.identity != scope.incarnation
            or record.incarnation.source != scope.source
            or record.custody != intent.custody
            or record.settled_branch_proof is None
            or record.draft is None
            or record.draft.state != "settled"
            or record.draft.proof is None
            or record.draft.proof.result != scope.expected.pull_request
            or authorize(intent, view.snapshot) is not True
        ):
            raise ManagedConflict(
                "Current authenticated governed resource authority is absent."
            )
        if sending and (
            view.policy != intent.policy
            or (intent.workflow is not None and view.workflow_digest != intent.workflow)
            or record.retirement.fence is not None
            or record.governed is not None
            and record.governed.delivered
            or isinstance(intent.request, (PushManagedSource, RefreshManagedSource))
            and any(entry.resolution is None for entry in record.retirement.admissions)
        ):
            raise ManagedConflict(
                "Current governed effect policy, lifecycle or dependents hold dispatch."
            )
        if (
            sending
            and scope.hold is not None
            and intent.request.route in ("ready", "merge")
        ):
            hold = scope.hold
            if (
                hold.decision == "hold"
                or hold.decision == "repair"
                and (
                    hold.repair_pull_request,
                    hold.repair_head,
                )
                != (scope.expected.pull_request, scope.expected.source.commit)
            ):
                raise ManagedConflict(
                    "The current protected-default hold excludes this effect."
                )
        return view, record

    def _check_pins(self, view: _View, pins: tuple[ReadExpectation, ...]) -> None:
        bodies = self.managed.repo.read_blobs(
            view.snapshot.tree, tuple(pin.path for pin in pins)
        )
        if any(_pin(pin.path, bodies[pin.path]) != pin for pin in pins):
            raise ManagedConflict("The exact ordered effect authority pins changed.")

    def _provider(
        self, intent: GovernedIntent, view: _View
    ) -> OrderedManagedGitHostProvider:
        provider = self.resolve(intent, view.snapshot)
        if provider is None:
            raise _Unsupported(
                "The configured C80 provider has no exact ordered route."
            )
        return provider

    @staticmethod
    def _qualify(
        provider: OrderedManagedGitHostProvider, intent: GovernedIntent
    ) -> OrderedManagedQualification:
        proof = provider.qualify_ordered(intent.request, intent.digest)
        if not isinstance(proof, OrderedManagedQualification) or not proof.matches(
            intent.request, intent.digest
        ):
            raise _Unsupported("No exact qualification for the ordered host effect.")
        return proof

    def _history(
        self, view: _View, record: IncarnationRecord
    ) -> tuple[IncarnationRecord, ...]:
        paths = tuple(
            record.model_copy(update={"revision": number}).path
            for number in range(record.revision - 1, 0, -1)
        )
        bodies = self.managed.repo.read_blobs(view.snapshot.tree, paths)
        if any(body is None for body in bodies.values()):
            raise ManagedConflict("The governed resource history is incomplete.")
        return (
            record,
            *(IncarnationRecord.model_validate_json(bodies[path]) for path in paths),
        )

    def _find(
        self, view: _View, record: IncarnationRecord, intent: GovernedIntent
    ) -> GovernedEffectSlot | None:
        current = record.governed
        if current is None:
            return None
        key = intent.request.scope.operation_id
        if current.slot.intent.request.scope.operation_id == key:
            return current.slot
        for previous in self._history(view, record)[1:]:
            state = previous.governed
            if (
                state is not None
                and state.slot.intent.request.scope.operation_id == key
            ):
                return state.slot
        return None

    def _original_publication(
        self, view: _View, record: IncarnationRecord, slot: GovernedEffectSlot
    ) -> PublishedEffect | None:
        if slot.claim.dispatch is None:
            return None
        marker = None
        for revision in self._history(view, record):
            state = revision.governed
            if (
                state is not None
                and state.slot.intent == slot.intent
                and state.slot.claim.state == "sent"
                and state.slot.claim.dispatch == slot.claim.dispatch
            ):
                marker = revision
        if marker is None:
            raise ManagedConflict("The original ordered send marker is unavailable.")
        return self._publication(view, marker, slot.claim)

    def original_send(self, intent: GovernedIntent) -> PublishedEffect | None:
        view, record = self._current(intent)
        slot = self._find(view, record, intent)
        if slot is None or slot.intent != intent:
            return None
        return self._original_publication(view, record, slot)

    def _prepare(
        self, intent: GovernedIntent
    ) -> tuple[_View, IncarnationRecord, GovernedEffectResult]:
        view, record = self._current(intent)
        existing = self._find(view, record, intent)
        if existing is not None:
            if existing.intent != intent:
                raise ManagedConflict(
                    "The governed operation identity already belongs to another intent."
                )
            if existing.receipt is not None:
                return (
                    view,
                    record,
                    GovernedEffectResult(
                        "verified",
                        receipt=existing.receipt,
                        publication=self._original_publication(view, record, existing),
                    ),
                )
            if record.governed is None or existing != record.governed.slot:
                raise ManagedConflict("The old prepared effect has been superseded.")
            if existing.claim.state == "sent":
                return (
                    view,
                    record,
                    GovernedEffectResult(
                        "pending",
                        publication=self._original_publication(view, record, existing),
                    ),
                )
            return view, record, GovernedEffectResult("prepared")

        view, record = self._current(intent, sending=True)
        self._check_pins(view, intent.preconditions)
        self._qualify(self._provider(intent, view), intent)
        claim = EffectClaim(
            identity=intent.digest, effect=intent.request.route, policy=intent.policy
        )
        proposed = GovernedState(
            effective=intent.request.scope.expected,
            slot=GovernedEffectSlot(intent=intent, claim=claim),
        )
        prepared, _ = self.managed._advance(
            view, record, preconditions=intent.preconditions, governed=proposed
        )
        return view, prepared, GovernedEffectResult("prepared")

    def _execute(
        self,
        intent: GovernedIntent,
        before_send: BeforeMergeSend | None,
        delivery_claim: str | None,
    ) -> GovernedEffectResult:
        merge = isinstance(intent.request, MergeManagedPullRequest)
        if merge and before_send is None and delivery_claim is None:
            raise ManagedConflict(
                "Ordered merge requires its scoped C41 authority producer."
            )
        _, initial, outcome = self._prepare(intent)
        if outcome.status == "verified":
            return outcome
        if outcome.status == "pending":
            if merge and before_send is not None and delivery_claim is None:
                assert outcome.publication is not None
                return self._continue_merge(intent, outcome.publication, before_send)
            return self._reconcile(intent, delivery_claim)
        if merge and before_send is None:
            raise ManagedConflict(
                "A new ordered merge requires prior C41 admission before sending."
            )

        view, record = self._current(intent, sending=True)
        if record != initial or record.governed is None:
            raise ManagedConflict("The prepared ordered state changed before dispatch.")
        self._check_pins(view, intent.preconditions)
        provider = self._provider(intent, view)
        proof = self._qualify(provider, intent)
        slot = record.governed.slot
        dispatch = sha256(f"{intent.digest}:{record.revision}".encode()).hexdigest()
        claim = slot.claim.mark_sent(dispatch, intent.custody)
        sent_slot = slot.model_copy(update={"claim": claim})
        sent_state = record.governed.model_copy(update={"slot": sent_slot})
        sent, newly_published = self.managed._advance(
            view, record, preconditions=intent.preconditions, governed=sent_state
        )

        live, current = self._current(intent, sending=True)
        if current != sent:
            raise ManagedConflict("The published ordered marker is no longer current.")
        publication = self._publication(live, sent, claim)
        if merge:
            assert before_send is not None
            return self._continue_merge(intent, publication, before_send)
        if not newly_published:
            return self._reconcile(intent, None)
        self._check_pins(live, intent.preconditions)
        send = OrderedManagedDispatch(
            request=intent.request,
            intent=intent.digest,
            claim=claim.identity,
            dispatch=dispatch,
        )
        provider.dispatch_ordered(send, proof)
        return self._reconcile(intent, None)

    def _continue_merge(
        self,
        intent: GovernedIntent,
        publication: PublishedEffect,
        before_send: BeforeMergeSend,
    ) -> GovernedEffectResult:
        request = intent.request
        assert isinstance(request, MergeManagedPullRequest)
        live, sent = self._current(intent, sending=True)
        state = sent.governed
        if (
            state is None
            or state.slot.intent != intent
            or state.slot.claim.state != "sent"
            or self._publication(live, sent, state.slot.claim) != publication
        ):
            raise ManagedConflict(
                "The original C83 merge send marker is no longer current."
            )

        claim_path = str(
            PurePosixPath(story_event_path(request.scope.story)).parent
            / "evidence"
            / "delivery-admission"
            / f"{request.claim}.json"
        )
        if (
            self.managed.repo.read_blobs(live.snapshot.tree, (claim_path,))[claim_path]
            is not None
        ):
            return self._reconcile(intent, None)
        self._check_pins(live, intent.preconditions)
        provider = self._provider(intent, live)
        proof = self._qualify(provider, intent)

        # The C41 producer gives a dispatch permit only to the unique first
        # publisher. Existing or ambiguously published claims allow readback.
        granted = before_send(intent, publication)
        if not isinstance(granted, MergeDispatchAuthority):
            return GovernedEffectResult(
                "pending",
                "The exact C41 claim has not yet been confirmed.",
                publication=publication,
            )
        delivery_claim = granted.delivery_claim
        if not granted.newly_published:
            return self._reconcile(intent, delivery_claim)

        live, current = self._current(intent, sending=True)
        if current != sent:
            raise ManagedConflict("The resource changed while C41 authorized the send.")
        self._check_pins(live, self._merge_pins(intent, granted))
        send = OrderedManagedDispatch(
            request=request,
            intent=intent.digest,
            claim=publication.claim,
            dispatch=publication.dispatch,
            delivery_claim=delivery_claim,
        )
        provider.dispatch_ordered(send, proof)
        return self._reconcile(intent, delivery_claim)

    @staticmethod
    def _merge_pins(
        intent: GovernedIntent, authority: MergeDispatchAuthority
    ) -> tuple[ReadExpectation, ...]:
        event_path = story_event_path(intent.request.scope.story)
        prior = {pin.path: pin for pin in intent.preconditions}
        for pin in authority.preconditions:
            if prior.get(pin.path, pin) != pin and pin.path != event_path:
                raise ManagedConflict("C41 may re-pin only its own story event write.")
            prior[pin.path] = pin
        return tuple(prior.values())

    def _publication(
        self, view: _View, record: IncarnationRecord, claim: EffectClaim
    ) -> PublishedEffect:
        assert claim.dispatch is not None
        content = self.managed.repo.read_blobs(view.snapshot.tree, (record.path,))[
            record.path
        ]
        if content is None:
            raise ManagedConflict("The exact ordered send marker is absent.")
        return PublishedEffect(
            claim=claim.identity,
            dispatch=claim.dispatch,
            read=_pin(record.path, content),
        )

    def _reconcile(
        self, intent: GovernedIntent, delivery_claim: str | None
    ) -> GovernedEffectResult:
        view, record = self._current(intent)
        slot = self._find(view, record, intent)
        if slot is None or slot.intent != intent:
            raise ManagedConflict(
                "No published governed intent matches the recovery request."
            )
        if slot.receipt is not None:
            return GovernedEffectResult(
                "verified",
                receipt=slot.receipt,
                publication=self._original_publication(view, record, slot),
            )
        state = record.governed
        if state is None or state.slot != slot:
            raise ManagedConflict("The unsettled intent is no longer current.")
        claim = slot.claim
        if claim.dispatch is None:
            return GovernedEffectResult("prepared")

        publication = self._original_publication(view, record, slot)
        provider = self._provider(intent, view)
        observed = provider.observe_ordered(
            intent.request, claim.identity, claim.dispatch
        )
        if isinstance(observed, OrderedManagedReceipt):
            if (
                isinstance(intent.request, MergeManagedPullRequest)
                and delivery_claim is None
            ):
                return GovernedEffectResult(
                    "pending",
                    "An exact published C41 claim is required for merge readback.",
                    publication=publication,
                )
            receipt = OrderedManagedReceipt.model_validate(observed)
            expected = OrderedManagedDispatch(
                request=intent.request,
                intent=intent.digest,
                claim=claim.identity,
                dispatch=claim.dispatch,
                delivery_claim=delivery_claim,
            )
            if receipt.send != expected:
                raise ManagedConflict(
                    "The receipt does not cover the exact original ordered send."
                )
            settled = slot.model_copy(
                update={
                    "claim": claim.reconcile(adopted_effect(receipt)),
                    "receipt": receipt,
                }
            )
            next_state = GovernedState(effective=receipt.coordinates, slot=settled)
            self.managed._advance(view, record, governed=next_state)
            return GovernedEffectResult(
                "verified", receipt=receipt, publication=publication
            )

        if (
            isinstance(observed, EffectProof)
            and observed.kind != "adopted"
            and not isinstance(intent.request, MergeManagedPullRequest)
        ):
            rearmed = slot.model_copy(update={"claim": claim.reconcile(observed)})
            self.managed._advance(
                view, record, governed=state.model_copy(update={"slot": rearmed})
            )
            return GovernedEffectResult("prepared", publication=publication)
        return GovernedEffectResult(
            "pending",
            "Awaiting exact attributable ordered effect readback.",
            publication=publication,
        )

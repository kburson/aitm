"""Immutable C88 effect state in the existing managed incarnation order."""

from hashlib import sha256
from typing import Self

import rfc8785
from pydantic import model_validator

from aitm_core.managed.claims import Custody, EffectClaim, EffectProof
from aitm_core.models.events import DIGEST
from aitm_core.models.operations import OperationFact, ReadExpectation
from aitm_core.providers.managed import (
    ManagedPrCoordinates,
    OrderedManagedReceipt,
    OrderedManagedRequest,
)


def ordered_digest(model: OperationFact) -> str:
    return sha256(rfc8785.dumps(model.model_dump(mode="json"))).hexdigest()


class GovernedIntent(OperationFact):
    request: OrderedManagedRequest
    custody: Custody
    policy: DIGEST
    workflow: DIGEST | None = None
    preconditions: tuple[ReadExpectation, ...] = ()

    @property
    def digest(self) -> str:
        return ordered_digest(self)

    @model_validator(mode="after")
    def exact_authority(self) -> Self:
        if self.custody.kind != "session":
            raise ValueError(
                "A governed mutation requires the current session custody."
            )
        if len({pin.path for pin in self.preconditions}) != len(self.preconditions):
            raise ValueError("The intent must pin each authority path once.")
        return self


def adopted_effect(receipt: OrderedManagedReceipt) -> EffectProof:
    return EffectProof(
        kind="adopted",
        claim=receipt.send.claim,
        dispatch=receipt.send.dispatch,
        evidence=receipt.evidence[0],
        result=receipt.coordinates.pull_request,
        receipt_digest=sha256(
            rfc8785.dumps(receipt.model_dump(mode="json"))
        ).hexdigest(),
    )


class GovernedEffectSlot(OperationFact):
    intent: GovernedIntent
    claim: EffectClaim
    receipt: OrderedManagedReceipt | None = None

    @model_validator(mode="after")
    def exact_effect(self) -> Self:
        claim = self.claim
        intent = self.intent
        if (
            claim.identity != intent.digest
            or claim.policy != intent.policy
            or claim.effect != intent.request.route
            or claim.sender not in (None, intent.custody)
            or (claim.state == "settled") != (self.receipt is not None)
        ):
            raise ValueError(
                "The governed claim belongs to a different intent or custody."
            )
        receipt = self.receipt
        if receipt is not None and (
            receipt.send.intent != intent.digest
            or receipt.send.request != intent.request
            or claim.proof != adopted_effect(receipt)
        ):
            raise ValueError(
                "The retained receipt belongs to a different governed send."
            )
        return self


class GovernedState(OperationFact):
    effective: ManagedPrCoordinates
    slot: GovernedEffectSlot

    @property
    def uncertain(self) -> bool:
        claim = self.slot.claim
        return claim.state == "sent" or (
            claim.state == "prepared"
            and claim.proof is not None
            and claim.proof.kind == "provider-idempotency"
        )

    @property
    def delivered(self) -> bool:
        receipt = self.slot.receipt
        return receipt is not None and receipt.landed is not None

    @model_validator(mode="after")
    def exact_projection(self) -> Self:
        receipt = self.slot.receipt
        expected = self.slot.intent.request.scope.expected
        if self.effective != (expected if receipt is None else receipt.coordinates):
            raise ValueError(
                "Effective PR coordinates require their exact ordered receipt."
            )
        return self


def same_pr_binding(
    previous: ManagedPrCoordinates, expected: ManagedPrCoordinates
) -> bool:
    return previous.model_copy(update={"target_base": expected.target_base}) == expected


def check_governed_successor(
    prior: GovernedState | None, current: GovernedState | None, custody: Custody
) -> None:
    if current is None or custody.kind != "session":
        raise ValueError("A governed state change requires the active session.")
    slot = current.slot
    if prior is None or prior.slot.intent != slot.intent:
        if (
            slot.claim.state != "prepared"
            or slot.claim.proof is not None
            or slot.intent.custody != custody
            or (
                prior is not None
                and (
                    prior.uncertain
                    or prior.delivered
                    or not same_pr_binding(prior.effective, current.effective)
                    or prior.slot.intent.request.scope.operation_id
                    == slot.intent.request.scope.operation_id
                )
            )
        ):
            raise ValueError(
                "A new governed intent cannot replace unresolved or delivered work."
            )
        return

    claim = prior.slot.claim
    if (
        claim.state == "prepared"
        and slot.claim.dispatch is not None
        and slot.intent.custody == custody
        and slot.claim == claim.mark_sent(slot.claim.dispatch, custody)
    ):
        return
    if claim.state == "sent" and slot.claim.proof is not None:
        if slot.claim == claim.reconcile(slot.claim.proof):
            return
    raise ValueError("A governed update must send or reconcile one exact effect.")

"""Versioned claims for independently recoverable managed host effects."""

from typing import Literal, Self

from pydantic import model_validator

from aitm_core.models.config import Name
from aitm_core.models.events import DIGEST
from aitm_core.models.operations import OperationFact, Positive

Effect = Literal["branch", "draft"]
GovernedEffect = Literal["push", "refresh", "ready", "redraft", "retarget", "merge"]


class ManagedConflict(ValueError):
    """A managed operation lacks current, published authority."""


class Custody(OperationFact):
    kind: Literal["provisioning", "session", "terminal"]
    principal: Name
    generation: Positive
    attempt: Name | None = None

    @model_validator(mode="after")
    def check_session(self) -> Self:
        if (self.kind == "session") != (self.attempt is not None):
            raise ValueError("session custody requires an exact attempt")
        return self

    def can_transfer_to(self, replacement: Self) -> bool:
        return (
            replacement.generation > self.generation
            and self.kind != "terminal"
            and replacement.kind != "provisioning"
        )


class EffectProof(OperationFact):
    """A qualified provider's evidence for the exact dispatched effect."""

    claim: DIGEST
    dispatch: Name
    kind: Literal["adopted", "fenced-absence", "provider-idempotency"]
    evidence: Name
    result: Name | None = None
    receipt_digest: DIGEST | None = None

    @model_validator(mode="after")
    def check_result(self) -> Self:
        adopted = self.kind == "adopted"
        if adopted != (self.result is not None) or adopted != (
            self.receipt_digest is not None
        ):
            raise ValueError(
                "adoption requires an exact observed identity and receipt digest"
            )
        return self


class EffectClaim(OperationFact):
    identity: DIGEST
    effect: Effect | GovernedEffect
    policy: DIGEST
    state: Literal["prepared", "sent", "settled"] = "prepared"
    dispatch: Name | None = None
    sender: Custody | None = None
    proof: EffectProof | None = None

    @model_validator(mode="after")
    def check_send(self) -> Self:
        if (self.dispatch is None) != (self.sender is None):
            raise ValueError("an effect send requires its exact sender")
        if (self.state == "prepared") != (self.dispatch is None):
            raise ValueError("only a prepared claim permits a new send")
        if self.proof is not None and self.proof.claim != self.identity:
            raise ValueError("a recovery proof belongs to a different claim")
        if self.state == "settled" and (
            self.proof is None
            or self.proof.kind != "adopted"
            or self.proof.dispatch != self.dispatch
        ):
            raise ValueError("a settled claim requires attribution to its send")
        if (
            self.state != "settled"
            and self.proof is not None
            and (self.proof.kind == "adopted" or self.proof.dispatch == self.dispatch)
        ):
            raise ValueError(
                "only a previous recovery proof can accompany an open claim"
            )
        return self

    def mark_sent(self, dispatch: str, sender: Custody) -> Self:
        return self.model_copy(
            update={"state": "sent", "dispatch": dispatch, "sender": sender}
        )

    def reconcile(self, proof: EffectProof) -> Self:
        if self.state != "sent" or (proof.claim, proof.dispatch) != (
            self.identity,
            self.dispatch,
        ):
            raise ValueError("recovery evidence does not match the outstanding send")
        if proof.kind == "adopted":
            return self.model_copy(update={"state": "settled", "proof": proof})
        return self.model_copy(
            update={
                "state": "prepared",
                "dispatch": None,
                "sender": None,
                "proof": proof,
            }
        )

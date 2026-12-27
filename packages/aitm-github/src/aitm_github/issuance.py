"""Opt-in Core identity port for one approved shared root or plan entry in a disposable scope."""

from abc import ABC, abstractmethod
from collections.abc import Callable
from dataclasses import dataclass, replace
from typing import ClassVar

from aitm_core.models.identity import DraftSource
from aitm_core.models.plan_entry import PlanEntrySource
from aitm_core.providers.backlog import (
    GraduationIntent,
    IdentityReservation,
    IdentityResult,
)
from aitm_core.providers.identity import DispatchClaim, DispatchObservation

from .backlog import INVALID, Backlog
from .host import Host, Unavailable
from .source import digest


def _payload(namespace, scope, reservation, claim):
    key = digest(
        [
            f"github.{namespace}/v1",
            scope.project,
            scope.actor_id,
            reservation.model_dump(mode="json"),
            claim.token,
        ]
    )
    return key, dict(
        title=f"AITM {reservation.intent.kind} {reservation.key[:12]}",
        body=f"<!-- aitm.{namespace}/v1 {key} -->",
    )


@dataclass(frozen=True, slots=True)
class _Issuer(ABC):
    """Opt in through installed Core main for a single scoped invocation.

    Core owns the published reservation and claim. The coordinator must pin
    the target, provide complete reads and a durable, atomic Host.claim that
    consumes each key once before sending. The exchange must never retry POST.
    Missing evidence can leave a claim pending indefinitely.
    """

    host: Host
    approved: GraduationIntent
    active: Callable[[], bool]

    namespace: ClassVar[str]

    @abstractmethod
    def _accepts(self, intent: GraduationIntent) -> bool: ...

    def allows(self, intent: GraduationIntent) -> bool:
        return (
            intent.issuer == self.issuer
            and intent.shared
            and self._accepts(intent)
            and intent.delivery_target is not None
            and intent.delivery_target.repository == self.host.scope.repository
            and self.approved.model_copy(update={"operation_id": intent.operation_id})
            == intent
            and self.active() is True
        )

    @property
    def issuer(self):
        return Backlog(self.host).issuer

    def dispatch(
        self, reservation: IdentityReservation, claim: DispatchClaim
    ) -> IdentityResult:
        return self._issue(reservation, claim, send=True)

    def observe(
        self, reservation: IdentityReservation, claim: DispatchClaim
    ) -> DispatchObservation:
        return DispatchObservation(
            claim=claim.token, result=self._issue(reservation, claim, send=False)
        )

    def payload(self, reservation, claim, send):
        return _payload(self.namespace, self.host.scope, reservation, claim)

    def _issue(self, reservation, claim, *, send):
        intent = reservation.intent
        scope = self.host.scope
        backlog = Backlog(self.host)
        if not (
            self.allows(intent)
            and reservation.key == intent.source.semantic_key == claim.key
            and claim.generation == 1
            and claim.prior is None
            and claim.origin_digest is None
        ):
            return IdentityResult(reservation=reservation, status="unsupported")

        try:
            self.host.check()
            key, payload = self.payload(reservation, claim, send)
            marker = payload["body"]
            ref = backlog._find(marker)
            if send and ref is None:

                def claim_once(key, request):
                    return self.active() is True and self.host.claim(key, request)

                replace(self.host, claim=claim_once)._effect(
                    self.namespace + ":" + reservation.key,
                    "POST",
                    f"repos/{scope.repository}/issues",
                    payload,
                )
                ref = backlog._find(marker)
            if ref is not None:
                if hasattr(self.host, "confirm_creation"):
                    self.host.confirm_creation(
                        self.namespace + ":" + reservation.key, payload, ref
                    )
                return IdentityResult(
                    reservation=reservation, status="issued", issue=ref, evidence=(key,)
                )
        except (Unavailable, OSError, *INVALID):
            # Even a timeout may follow a successful create. Only observe on resume.
            pass
        return IdentityResult(
            reservation=reservation, status="uncertain", evidence=("observe-only",)
        )


@dataclass(frozen=True, slots=True)
class DraftIssuer(_Issuer):
    """Bind draft_issuer for graduate and graduate resume."""

    namespace = "draft"

    def _accepts(self, intent: GraduationIntent) -> bool:
        return (
            intent.parent is None
            and isinstance(intent.source, DraftSource)
            and intent.finalization is None
        )


@dataclass(frozen=True, slots=True)
class PlanEntryIssuer(_Issuer):
    """Bind plan_entry_issuer for decompose and graduate resume."""

    namespace = "plan-entry"

    def _accepts(self, intent: GraduationIntent) -> bool:
        finalizer = intent.finalization
        return (
            isinstance(intent.source, PlanEntrySource)
            and intent.parent == intent.source.parent
            and intent.kind in ("story", "defect")
            and finalizer is not None
            and finalizer.kind == "core.graduation.plan-entry"
            and finalizer.version == 1
        )

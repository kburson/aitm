"""Opt-in Core identity port for one shared root draft in a disposable scope."""

from collections.abc import Callable
from dataclasses import dataclass, replace

from aitm_core.models.identity import DraftSource
from aitm_core.providers.backlog import (
    GraduationIntent,
    IdentityReservation,
    IdentityResult,
)
from aitm_core.providers.identity import DispatchClaim, DispatchObservation

from .backlog import INVALID, Backlog
from .host import Host, Unavailable
from .source import digest


@dataclass(frozen=True, slots=True)
class DraftIssuer:
    """Pass to installed Core main(draft_issuer=...) for graduate and resume.

    Core owns the published reservation and claim. The coordinator must pin
    the target, provide complete reads and a durable, atomic Host.claim that
    consumes each key once before sending. The exchange must never retry POST.
    Missing evidence can leave a claim pending indefinitely.
    """

    host: Host
    approved: GraduationIntent
    active: Callable[[], bool]

    def allows(self, intent: GraduationIntent) -> bool:
        return (
            intent.issuer == self.issuer
            and intent.shared
            and intent.parent is None
            and isinstance(intent.source, DraftSource)
            and intent.delivery_target is not None
            and intent.delivery_target.repository == self.host.scope.repository
            and intent.finalization is None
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

        key = digest(
            [
                "github.draft/v1",
                scope.project,
                scope.actor_id,
                reservation.model_dump(mode="json"),
                claim.token,
            ]
        )
        marker = f"<!-- aitm.draft/v1 {key} -->"
        try:
            self.host.check()
            ref = backlog._find(marker)
            if send and ref is None:

                def claim_once(key, request):
                    return self.active() is True and self.host.claim(key, request)

                replace(self.host, claim=claim_once)._effect(
                    "draft:" + reservation.key,
                    "POST",
                    f"repos/{scope.repository}/issues",
                    dict(
                        title=f"AITM {intent.kind} {reservation.key[:12]}", body=marker
                    ),
                )
                ref = backlog._find(marker)
            if ref is not None:
                return IdentityResult(
                    reservation=reservation, status="issued", issue=ref, evidence=(key,)
                )
        except (Unavailable, OSError, *INVALID):
            # Even a timeout may follow a successful create. Only observe on resume.
            pass
        return IdentityResult(
            reservation=reservation, status="uncertain", evidence=("observe-only",)
        )

"""Provider and intent fixtures for semantic identity tests."""

from aitm_core.models.identity import DeliveryTarget, PlanEntrySource, SourceDescription
from aitm_core.providers.backlog import GraduationIntent, IdentityResult, IssueRef
from aitm_core.providers.identity import DispatchObservation


class Issuer:
    def __init__(self, issuer):
        self.issuer = issuer
        self.sent = []
        self.observed = []
        self.issue = None
        self.compete = None
        self.fenced = False
        self.lose_reply = False
        self.unsupported = False

    def dispatch(self, reservation, claim):
        self.sent.append(claim)
        if self.lose_reply:
            self.issue = IssueRef(issuer=self.issuer, number=42)
            if self.compete is not None:
                self.compete()
            raise TimeoutError("response lost")
        if self.fenced:
            self.issue = IssueRef(issuer=self.issuer, number=43)
        return IdentityResult(
            reservation=reservation,
            status="issued" if self.issue is not None else "uncertain",
            issue=self.issue,
            evidence=("provider-readback",),
        )

    def observe(self, reservation, claim):
        self.observed.append(claim)
        return DispatchObservation(
            claim=claim.token,
            result=IdentityResult(
                reservation=reservation,
                status="unsupported"
                if self.unsupported
                else "issued"
                if self.issue is not None
                else "absent-with-proof",
                issue=self.issue,
                absence_proof="provider-definitive-absence"
                if self.issue is None and not self.unsupported
                else None,
                evidence=("provider-observation",),
            ),
            fence_proof="prior-sender-terminated" if self.fenced else None,
        )


def plan_entry(operation, issuer, *, key="same-entry", entry_digest="c" * 64):
    return GraduationIntent(
        operation_id=operation,
        shared=True,
        issuer=issuer,
        source=PlanEntrySource(
            parent=16,
            entry_key=key,
            design_digest="a" * 64,
            plan_digest="b" * 64,
            entry_digest=entry_digest,
            descriptor=SourceDescription(title="Build it", scope="One bounded change"),
        ),
        delivery_target=DeliveryTarget(
            repository="example/code", ref="refs/heads/trunk"
        ),
    )

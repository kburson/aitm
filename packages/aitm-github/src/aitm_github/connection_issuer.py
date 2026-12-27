"""Only the signed local connection uses the approval-stable marker."""

from dataclasses import asdict
from uuid import UUID

from .configured import Effect, require
from .configured_issues import IssueHost
from .issuance import DraftIssuer, PlanEntryIssuer
from .source import digest


def approved_request(destination, intent):
    """Exact issue request for offline owner approval before Core generates a claim."""
    approval = UUID(intent.operation_id)
    require(approval.version == 4 and approval.hex == intent.operation_id)
    namespace = "draft" if intent.parent is None else "plan-entry"
    key = intent.source.semantic_key
    marker = digest(
        [
            "aitm-connection/v1",
            asdict(destination),
            namespace,
            intent.model_dump(mode="json"),
            key,
        ]
    )
    return marker, dict(
        title=f"AITM {intent.kind} {key[:12]}",
        body=f"<!-- aitm.connection.{namespace}/v1 {marker} -->",
    )


def creation_effect(destination, intent):
    _, body = approved_request(destination, intent)
    namespace = "draft" if intent.parent is None else "plan-entry"
    logical = namespace + ":" + intent.source.semantic_key
    key = digest(
        ["configured/v1", destination.repository_id, destination.project, logical]
    )
    return Effect(
        destination,
        destination.primary,
        intent.operation_id,
        key,
        digest(["absent", body["body"]]),
        digest(["POST", "repos/" + destination.repository + "/issues", body]),
        False,
    )


class Bound:
    def payload(self, reservation, claim, send):
        route = self.host.route
        op = route.operator
        marker, body = approved_request(route.destination, self.approved)
        request = (
            "issuance",
            self.namespace,
            marker,
            reservation.model_dump(mode="json"),
            claim.model_dump(mode="json"),
        )
        require(route.read(request) is True)
        op.local.journal.binding(
            reservation.key, self.approved.operation_id, digest(request), send
        )
        return marker, body


class Parent(Bound, DraftIssuer):
    pass


class Leaf(Bound, PlanEntryIssuer):
    pass


def scoped(op, intent):
    approved_request(op.local.destination, intent)
    base = IssueHost(op.route).issuer(intent)
    cls = Parent if intent.parent is None else Leaf
    return cls(base.host, base.approved, base.active)

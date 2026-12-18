"""Authenticate the declarations used by the existing pure guard evaluators."""

from collections.abc import Callable
from dataclasses import dataclass, replace
from math import isfinite
from types import MappingProxyType

from aitm_core.housekeeping.basis import Basis
from aitm_core.housekeeping.model import Scope, Value
from aitm_core.housekeeping.rules import fields
from aitm_core.providers.housekeeping import Hold, Unavailable


def immutable(value):
    if isinstance(value, tuple):
        return all(immutable(item) for item in value)
    return (
        value is None
        or type(value) in (str, int, bool)
        or type(value) is float
        and isfinite(value)
    )


REQUIRED = {
    "merged": ("ledger",),
    "linked-pr": ("ledger",),
    "size": ("sizes", "size"),
    "estimate": ("estimate",),
    "actual": ("timing",),
    "actual-coverage": ("timing",),
    "disposition": ("options",),
    "agent-cost": ("agent-cost",),
    "cost": ("charges", "series"),
    "blocked": ("dependencies",),
    "retrospective": ("retrospective",),
    "signoff": ("signers",),
    "child-housekeeping": ("children", "child-proofs"),
}


@dataclass(frozen=True)
class Receipt:
    scope: Scope
    operation: str
    field: str
    value: Value
    source_digest: str


@dataclass(frozen=True)
class HostedSource:
    resolve: Callable
    read: Callable
    authenticate: Callable

    def hosted_basis(self, request):
        scope = self.resolve(request)
        proof = request.proof
        revision = proof.result.commit if proof and proof.result else request.revision
        if (
            scope.mode != "hosted"
            or scope.start > scope.cutoff
            or not all(
                (
                    scope.project,
                    scope.item,
                    scope.cycle,
                    scope.graph,
                    scope.evidence,
                    scope.revision,
                    request.operation,
                )
            )
            or (
                scope.installation,
                scope.repo,
                scope.story,
                scope.kind,
                scope.generation,
                scope.policy,
                scope.workflow,
                scope.revision,
                scope.outcome,
            )
            != (
                request.installation.store.store_uuid,
                request.installation.code_repository,
                request.life.story_id,
                request.life.kind,
                request.generation,
                request.policy,
                request.profile.source.digest,
                revision,
                request.outcome,
            )
        ):
            raise Hold("foreign hosted scope")
        accepted = {}

        def take(name, optional=False):
            if name in accepted:
                return
            receipt = self.read(request, name)
            if receipt is None:
                if optional:
                    return
                raise Unavailable(f"missing hosted {name}")
            if (
                not isinstance(receipt, Receipt)
                or receipt.scope != scope
                or receipt.operation != request.operation
                or receipt.field != name
                or not immutable(receipt.value)
                or not receipt.source_digest
                or self.authenticate(receipt) is not True
            ):
                raise Hold(f"untrusted hosted {name}")
            accepted[name] = receipt.value

        names = set()
        for _, identifier in request.slots:
            if identifier == "core.closeout.verify-readback":
                take("readback")
            names.update(fields(identifier, accepted, ()))
        if request.reversal:
            names.add("blocked")
        for name in sorted(names):
            if name not in REQUIRED:
                raise Hold("unknown comparison scope")
            for key in REQUIRED[name]:
                take(key)
        if names.intersection({"actual", "actual-coverage", "agent-cost", "cost"}):
            take("exceptions", optional=True)
        if "disposition" in names and scope.outcome == "delivered":
            take("ledger")
            take("delivery")
            accepted["release-ready"] = delivery(
                scope, accepted["ledger"], accepted["delivery"]
            )
        if "ledger" in accepted:
            if not accepted["ledger"]:
                take("pr-free")
                take("pr-free-authority")
            if "linked-pr" in names and scope.kind == "epic":
                take("native-limit")
                limit = accepted["native-limit"]
                if type(limit) is not int or limit <= 0:
                    raise Hold("missing native link limit")
                if len(accepted["ledger"]) > limit:
                    take("children")
                    take("child-links")
        if "signers" in accepted:
            signers = accepted["signers"]
            if (
                not isinstance(signers, tuple)
                or not signers
                or any(not isinstance(s, str) or not s.strip() for s in signers)
                or len(set(signers)) != len(signers)
            ):
                raise Hold("ambiguous signer set")
        return Basis(scope, MappingProxyType(accepted))

    def ports(self, base, projection_factory):
        return replace(
            base,
            housekeeping_basis=self.hosted_basis,
            housekeeping=projection_factory(),
        )


def delivery(scope, ledger, confirmation):
    """Verify integration. Only default-branch delivery is release-ready."""
    try:
        default, parent, merges = confirmation
        if (
            not ledger
            or not isinstance(default, str)
            or not default
            or (parent is not None and (not isinstance(parent, str) or not parent))
        ):
            raise Hold("unverified delivery target")
        if len(ledger) != len(merges) or len(set(ledger)) != len(ledger):
            raise Hold("incomplete merge ledger")
        seen = set()
        for repo, number, branch, revision in ledger:
            if (
                repo != scope.repo
                or type(number) is not int
                or number <= 0
                or number in seen
                or not branch
                or branch not in (default, parent)
                or not revision
                or (scope.kind != "epic" and revision != scope.revision)
            ):
                raise Hold("merge outside accepted delivery scope")
            seen.add(number)
        if any(row[-1] is not True for row in merges) or set(merges) != {
            (*row, True) for row in ledger
        }:
            raise Hold("missing integrated revision")
        return all(row[2] == default for row in ledger)
    except (TypeError, ValueError, IndexError) as error:
        raise Hold(
            "Delivered requires verified integration to the default or parent origin branch"
        ) from error

"""Adapter for a coordinator's separately authorized GitHub non-merge broker."""

from dataclasses import dataclass, replace
from time import time
from typing import Protocol

from aitm_core.cli.managed_catalog import (
    PrOperationArguments,
    PrRetargetArguments,
    PrSourceArguments,
)
from aitm_core.managed.governed_effects import OrderedEffectAuthority
from aitm_core.managed.governed_state import GovernedIntent
from aitm_core.managed.incarnations import ManagedAuthority
from aitm_core.managed.lifecycle_runtime import (
    GovernedPrEffectInvocation,
    GovernedPrRecoveryInvocation,
    ManagedLifecycleAccess,
)
from aitm_core.providers.managed import (
    ChangeManagedReadiness,
    OrderedManagedDispatch,
    OrderedManagedQualification,
    OrderedManagedReceipt,
    PushManagedSource,
    RefreshManagedSource,
    RetargetManagedPullRequest,
)
from aitm_core.store.backend import Snapshot

from . import _session
from .githost import GitHub
from .host import Host
from .source import positive


@dataclass(frozen=True)
class Actors:
    writer: int
    reviewer: int
    ci: int


@dataclass(frozen=True)
class Grant:
    intent: str
    repository_id: int
    actors: Actors
    reference: str
    expires: int
    atomic: bool


class OrderedBroker(Protocol):
    """Authenticated coordinator port. Never supplied by the command caller."""

    def qualify(self, intent: GovernedIntent, snapshot: Snapshot) -> Grant | None:
        """Verify Core admission, current pins, proofs and the active session grant."""
        ...

    def consume(self, grant: Grant, send: OrderedManagedDispatch) -> bool:
        """At mutation enforce all predicates and published claim, consume once and journal. Raise OSError on lost reply."""
        ...

    def observe(
        self, send: OrderedManagedDispatch, repository_id: int, actors: Actors
    ) -> OrderedManagedReceipt | None:
        """Authenticate durable attribution and current state without writing."""
        ...


@dataclass(frozen=True)
class OrderedBinding:
    invocation: GovernedPrEffectInvocation | GovernedPrRecoveryInvocation
    managed: ManagedAuthority
    host: Host
    actors: Actors
    broker: OrderedBroker


ROUTES = {
    "core.managed.pr.ready": (PrOperationArguments, ChangeManagedReadiness, "ready"),
    "core.managed.pr.push": (PrSourceArguments, PushManagedSource, "push"),
    "core.managed.pr.refresh-source": (
        PrSourceArguments,
        RefreshManagedSource,
        "refresh",
    ),
    "core.managed.pr.retarget": (
        PrRetargetArguments,
        RetargetManagedPullRequest,
        "retarget",
    ),
}
ordered_capabilities = frozenset((route, 1) for _, _, route in ROUTES.values())
RECOVER = "core.managed.pr.reconcile"


def active(runtime):
    return (
        _session.get() is runtime.session
        and runtime.session.authenticated() is True
        and runtime.session.matches(runtime.installation, runtime.policy) is True
    )


def valid_actors(actors, host):
    if not isinstance(actors, Actors):
        return False
    ids = (actors.writer, actors.reviewer, actors.ci)
    return (
        all(map(positive, ids))
        and len(set(ids)) == 3
        and actors.writer == host.scope.actor_id
    )


def matches(operation, expected, request):
    if (request.route, request.scope.capability_version) not in ordered_capabilities:
        return False
    if operation == RECOVER:
        return any(
            type(request) is kind and request.route == route
            for _, kind, route in ROUTES.values()
        )
    _, kind, route = ROUTES[operation]
    if type(request) is not kind or request.route != route:
        return False
    if isinstance(expected, PrSourceArguments):
        return (expected.head, expected.tree) == (
            request.result.commit,
            request.result.tree,
        )
    if isinstance(expected, PrRetargetArguments):
        return (
            expected.destination,
            expected.destination_base,
            expected.destination_incarnation,
        ) == (
            request.destination.ref,
            request.destination_base,
            request.destination_incarnation,
        )
    return True


def project(runtime, operation, expected):
    """Bind the selected operation to the coordinator's Core service."""
    if operation not in ROUTES and operation != RECOVER:
        return None
    args = PrOperationArguments if operation == RECOVER else ROUTES[operation][0]
    if type(expected) is not args or not active(runtime):
        return None
    select = getattr(runtime.session, "ordered", None)
    if select is None:
        return None
    binding = select(operation, expected)
    if not isinstance(binding, OrderedBinding) or not active(runtime):
        return None
    call = binding.invocation
    recovery = operation == RECOVER
    if not isinstance(
        call, GovernedPrRecoveryInvocation if recovery else GovernedPrEffectInvocation
    ):
        return None
    access = call.access
    if not isinstance(
        access, ManagedLifecycleAccess
    ) or access != ManagedLifecycleAccess(
        runtime.installation,
        expected.story,
        expected.session,
        operation,
        expected.version,
        expected.binding,
        expected.generation,
        expected.operation_id,
    ):
        return None
    host = binding.host
    if (
        binding.managed.installation != runtime.installation
        or not valid_actors(binding.actors, host)
        or not positive(host.scope.repository_id)
        or host.scope.repository != runtime.installation.code_repository
    ):
        return None
    request = call.original.intent.request if recovery else call.request
    if not matches(operation, expected, request):
        return None
    scope = request.scope
    if (
        scope.provider,
        scope.capability_version,
        scope.story,
        scope.operation_id,
        scope.incarnation,
        scope.source.repository,
        scope.expected.pull_request,
    ) != (
        "github",
        access.version,
        access.story,
        access.operation_id,
        expected.incarnation,
        host.scope.repository,
        expected.pull_request,
    ):
        return None

    def resolve(intent, snapshot):
        if not active(runtime) or not isinstance(intent, GovernedIntent):
            return None
        intent = GovernedIntent.model_validate(intent)
        # Core replaces hold and proof refs at admission. Every other field is fixed.
        bound = intent.request.scope
        if (
            intent.request
            != request.model_copy(
                update={
                    "scope": scope.model_copy(
                        update={"hold": bound.hold, "proof_refs": bound.proof_refs}
                    )
                }
            )
            or intent.workflow is None
            or (intent.custody.principal, intent.custody.generation)
            != (access.session, access.generation)
            or (recovery and intent != call.original.intent)
        ):
            return None
        return OrderedProvider(binding, runtime, intent, snapshot, recovery)

    def open_effects(authorize, read):
        return OrderedEffectAuthority(
            binding.managed, authorize, resolve, authorize_reconcile=read
        )

    return replace(call, service=replace(call.service, open_effects=open_effects))


class OrderedProvider(GitHub):
    """One Core-admitted intent. Only the external broker may perform the effect."""

    def __init__(self, binding, runtime, intent, snapshot, recovery):
        super().__init__(binding.host)
        self.binding = binding
        self.runtime = runtime
        self.intent = intent
        self.snapshot = snapshot
        self.recovery = recovery
        self.grant = None

    def _current(self):
        if self.recovery or not active(self.runtime):
            return None
        scope = self.intent.request.scope
        hold = scope.hold
        if hold is not None and (
            (self.intent.request.route != "ready" and hold.decision != "clear")
            or hold.decision == "hold"
            or (
                hold.decision == "repair"
                and (hold.repair_pull_request, hold.repair_head)
                != (scope.expected.pull_request, scope.expected.source.commit)
            )
        ):
            return None
        g = self.binding.broker.qualify(self.intent, self.snapshot)
        if (
            isinstance(g, Grant)
            and g.atomic is True
            and g.intent == self.intent.digest
            and positive(g.repository_id)
            and g.repository_id == self.host.scope.repository_id
            and valid_actors(g.actors, self.host)
            and g.actors == self.binding.actors
            and type(g.reference) is str
            and g.reference.strip()
            and positive(g.expires)
            and time() < g.expires
            and active(self.runtime)
        ):
            return g
        return None

    def qualify_ordered(self, request, intent):
        self.grant = None
        if request != self.intent.request or intent != self.intent.digest:
            return None
        grant = self._current()
        if grant is None:
            return None
        self.grant = grant
        return OrderedManagedQualification(
            provider="github",
            repository=self.host.scope.repository,
            route=request.route,
            version=1,
            intent=intent,
            evidence=(grant.reference,),
        )

    def dispatch_ordered(self, send, qualification):
        grant, self.grant = self.grant, None
        send = OrderedManagedDispatch.model_validate(send)
        qualification = OrderedManagedQualification.model_validate(qualification)
        if (
            grant is None
            or send.request != self.intent.request
            or send.intent != self.intent.digest
            or not qualification.matches(send.request, send.intent)
            or qualification.evidence != (grant.reference,)
            or self._current() != grant
        ):
            raise ValueError("Unqualified GitHub ordered dispatch")
        if self.binding.broker.consume(grant, send) is not True:
            raise ValueError("GitHub ordered dispatch refused")

    def observe_ordered(self, request, claim, dispatch):
        if not active(self.runtime) or request != self.intent.request:
            return None
        send = OrderedManagedDispatch(
            request=request, intent=self.intent.digest, claim=claim, dispatch=dispatch
        )
        receipt = self.binding.broker.observe(
            send, self.host.scope.repository_id, self.binding.actors
        )
        if not active(self.runtime) or not isinstance(receipt, OrderedManagedReceipt):
            return None
        try:
            verified = OrderedManagedReceipt.model_validate(receipt)
        except ValueError:
            return None
        return verified if verified.send == send else None

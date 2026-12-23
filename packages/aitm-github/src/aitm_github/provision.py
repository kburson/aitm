"""Installed provisioning adapter for one independently authorized invocation."""

import re
from dataclasses import dataclass, field
from threading import Lock
from time import time
from typing import Protocol

from aitm_core.cli.managed_catalog import CreateArguments, ReconcileArguments
from aitm_core.managed.claims import EffectClaim, ManagedConflict
from aitm_core.managed.incarnations import ManagedAuthority
from aitm_core.managed.lifecycle_runtime import (
    ManagedLifecycleAccess,
    ProvisionInvocation,
)
from aitm_core.managed.provision import (
    ProvisioningService,
    ProvisionQualification,
    ProvisionReadback,
    ProvisionRequest,
)
from aitm_core.providers.githost import FetchResult

from . import _session
from .ordered import Actors
from .source import positive

CREATE = "core.managed.create"
RECONCILE = "core.managed.reconcile"


@dataclass(frozen=True)
class Permit:
    request: ProvisionRequest
    capability: str
    installation: str
    build: str
    policy: str
    attempt: str
    repository_id: int
    actors: Actors
    evidence: str
    expires: int
    mode: str

    def __post_init__(self):
        r = self.request
        ids = self.actors.writer, self.actors.reviewer, self.actors.ci
        if not (
            type(r) is ProvisionRequest
            and self.capability in (CREATE, RECONCILE)
            and self.mode in ("same-base", "ahead-only")
            and all(
                type(x) is str and re.fullmatch("[0-9a-f]{64}", x)
                for x in (self.installation, self.build, self.policy, r.workflow_digest)
            )
            and all(map(positive, (*ids, self.repository_id, self.expires)))
            and len(set(ids)) == 3
            and r.custody.kind != "terminal"
            and all(type(x) is str and x.strip() for x in (self.attempt, self.evidence))
            and r.custody.attempt in (None, self.attempt)
        ):
            raise ValueError("Incomplete provisioning grant")


@dataclass(frozen=True)
class Evidence:
    repository_id: int
    actor: int
    receipt: ProvisionReadback


class ConditionalProvision(Protocol):
    """Operator authority and host journal independent of the command."""

    def current(self, permit: Permit) -> bool:
        """Authenticate the complete permit against current installation and host pins."""
        ...

    def supports(self, permit: Permit) -> bool:
        """Attest current draft creation capability for this permit's exact mode."""
        ...

    def target(self, permit: Permit) -> FetchResult | None: ...
    def create(
        self, permit: Permit, claim: EffectClaim, branch: ProvisionReadback | None
    ) -> bool:
        """Conditionally create once, checking ownership, pins and stop at write time."""
        ...

    def retained(self, permit: Permit, claim: EffectClaim) -> Evidence | None:
        """Authenticate the immutable result of the original dispatch."""
        ...

    def observe(self, permit: Permit, claim: EffectClaim) -> ProvisionReadback | None:
        """Independently observe current ownership, protection and exact identity."""
        ...


class _Service(ProvisioningService):
    def provision(self, request):
        self.host.admit(request)
        return super().provision(request)


@dataclass(frozen=True)
class Session:
    permit: Permit
    managed: ManagedAuthority
    policy: object
    port: ConditionalProvision
    _started: Lock = field(default_factory=Lock, init=False, compare=False)

    _available: set[str] = field(default_factory=set, init=False, compare=False)
    _guard: Lock = field(default_factory=Lock, init=False, compare=False)

    def authenticated(self):
        return (
            self.managed.installation.code_repository
            == self.permit.request.incarnation.key.repository
            and self.port.current(self.permit) is True
            and time() < self.permit.expires
        )

    def matches(self, installation, policy):
        return installation is self.managed.installation and policy is self.policy

    def _active(self):
        return _session.get() is self and self.authenticated()

    def resolve(self, operation, expected):
        p = self.permit
        r = p.request
        i = r.incarnation
        if not (
            operation == p.capability
            and self._active()
            and type(expected)
            is (CreateArguments if operation == CREATE else ReconcileArguments)
            and (
                expected.story,
                expected.session,
                expected.version,
                expected.operation_id,
            )
            == (i.key.story, r.custody.principal, 1, i.operation)
        ):
            return None
        access = ManagedLifecycleAccess(
            self.managed.installation,
            i.key.story,
            expected.session,
            operation,
            operation_id=i.operation,
        )
        return ProvisionInvocation(
            access, _Service(self.managed, self, self.authorize), r
        )

    def authorize(self, request, snapshot, policy):
        return (
            request == self.permit.request
            and policy == self.permit.policy
            and self._active()
        )

    def _owned(self, record):
        r = self.permit.request
        return (
            record is not None
            and record.incarnation == r.incarnation
            and record.custody == r.custody
            and record.retirement.fence is None
        )

    def admit(self, request):
        if (
            not self._started.acquire(False)
            or request != self.permit.request
            or not self._active()
        ):
            raise ManagedConflict("Provisioning requires fresh invocation authority")
        record = self.managed.read(request.incarnation.key)
        if not (
            record is None if self.permit.capability == CREATE else self._owned(record)
        ):
            raise ManagedConflict("Provisioning reservation changed")

        with self._guard:
            for effect in ("branch", "draft"):
                prior = getattr(record, effect, None)
                if prior is None or prior.state == "prepared":
                    self._available.add(effect)

    def qualify(self, incarnation, policy):
        p = self.permit
        if (
            incarnation == p.request.incarnation
            and self.authorize(p.request, None, policy)
            and self.port.supports(p) is True
        ):
            return ProvisionQualification(
                repository=incarnation.key.repository,
                policy=policy,
                mode=p.mode,
                evidence=(p.evidence,),
            )
        return None

    def observe_target(self, incarnation):
        if incarnation != self.permit.request.incarnation or not self._active():
            return None
        return self.port.target(self.permit)

    def _published(self, i, k, effect):
        if i != self.permit.request.incarnation or not self._active():
            return None
        record = self.managed.read(i.key)
        if not (
            self._owned(record)
            and k.effect == effect
            and k.state in ("sent", "settled")
            and k.policy == self.permit.policy
            and k.sender == record.custody
            and k.identity == i.claim_identity(effect)
            and getattr(record, effect) == k
        ):
            return None
        return record

    def send_branch(self, incarnation, claim):
        if not self._published(incarnation, claim, "branch") or claim.state != "sent":
            raise ManagedConflict("No published branch send")
        self._apply(claim, None)

    def send_draft(self, incarnation, claim, branch):
        record = self._published(incarnation, claim, "draft")
        if not (
            record
            and claim.state == "sent"
            and record.branch
            and record.branch.state == "settled"
            and branch is not None
            and self.observe(incarnation, record.branch) == branch
        ):
            raise ManagedConflict("Draft requires an exact settled branch")
        self._apply(claim, branch)

    def _apply(self, claim, branch):
        with self._guard:
            if claim.effect not in self._available:
                raise ManagedConflict("Provisioning send unavailable")
            self._available.remove(claim.effect)
        try:
            confirmed = (
                self._active() and self.port.create(self.permit, claim, branch) is True
            )
        except ValueError as error:
            raise OSError("Ambiguous provisioning response") from error
        if not confirmed:
            raise ManagedConflict("Conditional provisioning is unconfirmed")

    def observe(self, incarnation, claim):
        if claim.effect not in ("branch", "draft") or not self._published(
            incarnation, claim, claim.effect
        ):
            return None
        p = self.permit
        try:
            journal = self.port.retained(p, claim)
        except ValueError:
            return None
        if not (
            isinstance(journal, Evidence)
            and positive(journal.actor)
            and positive(journal.repository_id)
            and journal.actor == p.actors.writer
            and journal.repository_id == p.repository_id
        ):
            return None
        try:
            seen = ProvisionReadback.model_validate(self.port.observe(p, claim))
            receipt = ProvisionReadback.model_validate(journal.receipt)
        except ValueError:
            return None
        draft = claim.effect == "draft"
        if (
            self._active()
            and receipt == seen
            and seen.protected
            and seen.incarnation == incarnation
            and (seen.effect, seen.claim, seen.dispatch)
            == (claim.effect, claim.identity, claim.dispatch)
            and seen.draft is draft
            and len(seen.drafts) == int(draft)
        ):
            return seen
        return None

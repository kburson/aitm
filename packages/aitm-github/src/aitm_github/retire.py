"""Session-bound retirement through Core's published cleanup cursor."""

import re
from dataclasses import dataclass, field
from threading import Lock
from time import time
from typing import Protocol

from aitm_core.cli.managed_catalog import RetireArguments
from aitm_core.managed.lifecycle_runtime import (
    ManagedLifecycleAccess,
    RetirementInvocation,
)
from aitm_core.managed.retire import (
    ClosedPullRequest,
    ClosePullRequest,
    DeletedSourceRef,
    DeleteSourceRef,
    HostReceipt,
    HostRequest,
    HostRetirementQualification,
    PullRequestObservation,
    RetirementIntent,
    RetirementResult,
    RetirementService,
)
from aitm_core.managed.retirement_fence import (
    HostControlProof,
    RetirementAuthority,
    RetirementFence,
)

from . import _session
from .ordered import Actors
from .source import positive

RETIRE = "core.managed.retire"


@dataclass(frozen=True)
class Permit:
    intent: RetirementIntent
    installation: str
    build: str
    policy: str
    attempt: str
    repository_id: int
    actors: Actors
    expires: int

    def __post_init__(self):
        i = self.intent
        roles = self.actors.writer, self.actors.reviewer, self.actors.ci
        if not (
            type(i) is RetirementIntent
            and i.disposition in ("abandoned", "delivered")
            and i.retained_source is None
            and i.worktree is None
            and i == RetirementIntent.model_validate(i.model_dump(by_alias=True))
            and all(
                type(d) is str and re.fullmatch("[0-9a-f]{64}", d)
                for d in (self.installation, self.build, self.policy)
            )
            and type(self.attempt) is str
            and self.attempt.strip()
            and len(set(roles)) == 3
            and all(map(positive, (*roles, self.repository_id, self.expires)))
        ):
            raise ValueError("Invalid host retirement permit")


@dataclass(frozen=True)
class Journal:
    repository_id: int
    actor: int
    attempt: str
    receipt: HostReceipt


class ConditionalRetirement(Protocol):
    """Independent operator authority, conditional transport and authenticated reads."""

    def current(self) -> Permit | None: ...
    def terminal(self, permit: Permit, snapshot: object) -> bool: ...
    def observe_pull_request(
        self, intent: RetirementIntent
    ) -> PullRequestObservation | None: ...
    def control(self, fence: RetirementFence) -> HostControlProof | None: ...
    def verify_control(
        self, fence: RetirementFence, proof: HostControlProof
    ) -> bool: ...
    def qualify(self, request: HostRequest) -> HostRetirementQualification | None: ...
    def apply(
        self,
        permit: Permit,
        request: HostRequest,
        qualification: HostRetirementQualification,
    ) -> None:
        """Enforce authority, stop, exact state, control, planning pins and uniqueness atomically."""
        ...

    def retained(self, permit: Permit, request: HostRequest) -> Journal | None: ...
    def observe(self, permit: Permit, request: HostRequest) -> HostReceipt | None:
        """Independently verify current owned PR closure or continuous source absence."""
        ...


class _Service(RetirementService):
    def run(self, intent):
        try:
            self.host.admit(intent)
        except ValueError:
            return RetirementResult("held", "Retirement session unavailable")
        except OSError:
            return RetirementResult("pending", "Retirement authority unavailable")
        return super().run(intent)


@dataclass(frozen=True)
class Session:
    permit: Permit
    authority: RetirementAuthority
    policy: object
    port: ConditionalRetirement
    _started: Lock = field(default_factory=Lock, init=False, compare=False)
    _guard: Lock = field(default_factory=Lock, init=False, compare=False)
    _available: set[str] = field(default_factory=set, init=False, compare=False)

    def authenticated(self):
        p = self.permit
        return (
            self.authority.managed.installation.code_repository
            == p.intent.incarnation.key.repository
            and self.port.current() == p
            and time() < p.expires
        )

    def matches(self, installation, policy):
        return (
            installation is self.authority.managed.installation
            and policy is self.policy
        )

    def _active(self):
        return _session.get() is self and self.authenticated()

    def resolve(self, operation, expected):
        i = self.permit.intent
        key = i.incarnation.key
        if not (
            operation == RETIRE
            and self._active()
            and type(expected) is RetireArguments
            and (
                expected.story,
                expected.session,
                expected.version,
                expected.operation_id,
            )
            == (key.story, i.custody.principal, 1, i.digest)
        ):
            return None
        access = ManagedLifecycleAccess(
            self.authority.managed.installation,
            key.story,
            i.custody.principal,
            RETIRE,
            operation_id=i.digest,
        )
        return RetirementInvocation(
            access, _Service(self.authority, self, None, self.verify_terminal), i
        )

    def admit(self, intent):
        if not (
            self._started.acquire(False)
            and intent == self.permit.intent
            and self._active()
        ):
            raise ValueError("Fresh retirement authority required")
        record = self.authority.managed.read(intent.incarnation.key)
        if (
            not record
            or record.custody != intent.custody
            or record.incarnation != intent.incarnation
        ):
            raise ValueError("Terminal custody changed")
        cursor = record.retirement.cleanup
        with self._guard:
            self._available.update(intent.effects)
            if cursor:
                self._available.difference_update(e.kind for e in cursor.effects)

    def verify_terminal(self, intent, snapshot):
        return (
            intent == self.permit.intent
            and self._active()
            and self.port.terminal(self.permit, snapshot) is True
        )

    def observe_pull_request(self, intent):
        if self._active() and intent == self.permit.intent:
            return self.port.observe_pull_request(intent)
        return None

    def control(self, fence):
        return self.port.control(fence) if self._active() else None

    def verify_control(self, fence, proof):
        return self._active() and self.port.verify_control(fence, proof) is True

    def qualify(self, request):
        if self._active() and type(request) in (ClosePullRequest, DeleteSourceRef):
            return self.port.qualify(request)
        return None

    def _published(self, request):
        i = self.permit.intent
        if not self._active():
            return None
        record = self.authority.managed.read(i.incarnation.key)
        if (
            not record
            or record.custody != i.custody
            or record.incarnation != i.incarnation
        ):
            return None
        state = record.retirement
        cursor = state.cleanup
        if not (
            state.fence == RetirementFence(parent=i.parent, custody=i.custody)
            and cursor
            and cursor.intent == i.digest
            and cursor.plan == i.effects
            and cursor.effects
        ):
            return None
        effect = cursor.effects[-1]
        if (
            effect.evidence is not None
            or effect.observe_only
            or RetirementService._request(i, state.fence, effect) != request
        ):
            return None
        return effect.kind

    def send(self, request, qualification):
        kind = self._published(request)
        with self._guard:
            if kind not in self._available or qualification.request != request:
                raise ValueError("No fresh published retirement effect")
            self._available.remove(kind)
        try:
            self.port.apply(self.permit, request, qualification)
        except ValueError as error:
            raise OSError("Uncertain retirement result") from error

    def reconcile(self, request):
        if not self._published(request):
            return None
        p = self.permit
        try:
            journal = self.port.retained(p, request)
            if not (
                isinstance(journal, Journal)
                and positive(journal.actor)
                and positive(journal.repository_id)
                and (journal.actor, journal.repository_id, journal.attempt)
                == (p.actors.writer, p.repository_id, p.attempt)
            ):
                return None
            receipt = self.port.observe(p, request)
            expected = (
                ClosedPullRequest
                if type(request) is ClosePullRequest
                else DeletedSourceRef
            )
            if (
                type(receipt) is expected
                and receipt == journal.receipt
                and receipt.request == request
                and self._active()
            ):
                # Core also checks exact closed scope, deletion method and absence.
                return expected.model_validate(receipt.model_dump())
        except ValueError:
            return None
        return None

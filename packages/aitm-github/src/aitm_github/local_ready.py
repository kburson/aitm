"""Operator-owned readiness permits. No implicit host, credentials or live activation."""

import re
import sqlite3
from collections.abc import Callable
from contextlib import closing
from dataclasses import asdict, dataclass
from pathlib import Path
from time import time
from typing import Protocol

import rfc8785
from aitm_core.managed.governed_state import GovernedIntent
from aitm_core.managed.incarnations import ManagedAuthority
from aitm_core.managed.lifecycle_runtime import (
    GovernedPrEffectInvocation,
    GovernedPrRecoveryInvocation,
)
from aitm_core.providers.managed import (
    ChangeManagedReadiness,
    OrderedManagedDispatch,
    OrderedManagedReceipt,
)

from .host import Host
from .ordered import RECOVER, Grant, OrderedBinding, valid_actors
from .source import positive

READY = "core.managed.pr.ready"


@dataclass(frozen=True)
class Permit:
    """Independently supplied by the operator after Core admission."""

    intent: GovernedIntent
    grant: Grant
    installation: str
    build: str

    def __post_init__(self):
        intent = GovernedIntent.model_validate_json(self.intent.model_dump_json())
        req = intent.request
        s = req.scope
        g = self.grant
        ids = (g.actors.writer, g.actors.reviewer, g.actors.ci)
        if not (
            isinstance(req, ChangeManagedReadiness)
            and req.route == "ready"
            and s.expected.draft is True
            and s.provider == "github"
            and s.capability_version == 1
            and intent.workflow
            and s.proof_refs
            and (s.hold is None or s.hold.decision == "clear")
            and g.intent == intent.digest
            and g.atomic is True
            and all(map(positive, (*ids, g.repository_id, g.expires)))
            and len(set(ids)) == 3
            and type(g.reference) is str
            and g.reference.strip()
            and all(
                type(x) is str and re.fullmatch("[0-9a-f]{64}", x)
                for x in (self.installation, self.build)
            )
        ):
            raise ValueError("Invalid local readiness permit")

    def pins(self):
        return rfc8785.dumps(
            dict(
                intent=self.intent.model_dump(mode="json"),
                grant=asdict(self.grant),
                installation=self.installation,
                build=self.build,
            )
        )


@dataclass(frozen=True)
class Ledger:
    """Private operator storage. Only explicit initialization can create a ledger."""

    path: Path

    def _open(self, mode="rw"):
        return closing(
            sqlite3.connect(
                self.path.as_uri() + "?mode=" + mode, uri=True, isolation_level=None
            )
        )

    def create(self):
        self.path.touch(mode=0o600, exist_ok=False)
        with self._open() as db:
            db.execute("""CREATE TABLE permits (
                    reference TEXT PRIMARY KEY, intent TEXT UNIQUE NOT NULL,
                    pins BLOB NOT NULL, revoked INTEGER NOT NULL DEFAULT 0, reserved BLOB)""")

    def issue(self, p: Permit):
        with self._open() as db:
            db.execute(
                "INSERT INTO permits(reference,intent,pins) VALUES (?,?,?)",
                (p.grant.reference, p.intent.digest, p.pins()),
            )

    def revoke(self, p: Permit):
        with self._open() as db:
            if not db.execute(
                "UPDATE permits SET revoked=1 WHERE reference=? AND pins=?",
                (p.grant.reference, p.pins()),
            ).rowcount:
                raise ValueError("Unknown readiness permit")

    def matches(self, p, send=None, *, read=False):
        try:
            with self._open("ro") as db:
                row = db.execute(
                    "SELECT revoked,reserved FROM permits WHERE reference=? AND pins=?",
                    (p.grant.reference, p.pins()),
                ).fetchone()
            return row is not None and (read or row[0] == 0) and row[1] == send
        except sqlite3.Error as exc:
            raise OSError("Readiness ledger unavailable") from exc

    def reserve(self, p, send):
        try:
            with self._open() as db:
                return (
                    db.execute(
                        """UPDATE permits SET reserved=?
                    WHERE reference=? AND pins=? AND revoked=0 AND reserved IS NULL""",
                        (send, p.grant.reference, p.pins()),
                    ).rowcount
                    == 1
                )
        except sqlite3.Error as exc:
            raise OSError("Readiness reservation unavailable") from exc


class ConditionalHost(Protocol):
    """Trusted port. No check-then-write implementation is authorized."""

    def current(self, permit: Permit) -> bool:
        """Confirm atomic capability, active grant, CI, approval, stop and current pins."""
        ...

    def published(self, permit: Permit) -> OrderedManagedDispatch | None:
        """Read the exact Core publication independently."""
        ...

    def apply(self, permit: Permit, send: OrderedManagedDispatch) -> bool:
        """Enforce all predicates atomically at effect time and journal attribution."""
        ...

    def observe(
        self, permit: Permit, send: OrderedManagedDispatch
    ) -> OrderedManagedReceipt | None:
        """Require active read authority, durable attribution and fresh current facts."""
        ...


@dataclass(frozen=True)
class Attestation:
    """Current facts from the operator, independent of the request."""

    installation: str
    build: str
    policy: str
    attempt: str
    actor: int


@dataclass(frozen=True)
class Session:
    """One coordinator invocation. Authenticate against independent current pins."""

    ledger: Ledger
    permit: Permit
    invocation: GovernedPrEffectInvocation | GovernedPrRecoveryInvocation
    managed: ManagedAuthority
    host: Host
    transport: ConditionalHost
    policy: object
    attest: Callable[[], Attestation | None]

    def authenticated(self):
        p = self.permit
        g = p.grant
        live = self.attest()
        a = self.invocation.access
        i = p.intent
        s = i.request.scope
        return (
            isinstance(live, Attestation)
            and positive(live.actor)
            and live
            == Attestation(
                p.installation, p.build, i.policy, i.custody.attempt, g.actors.writer
            )
            and (a.session, a.generation, a.story, a.operation_id, a.version)
            == (i.custody.principal, i.custody.generation, s.story, s.operation_id, 1)
            and self.managed.installation.code_repository == s.source.repository
            and valid_actors(g.actors, self.host)
            and self.host.scope.repository_id == g.repository_id
            and self.host.scope.repository
            == self.permit.intent.request.scope.source.repository
            and self.invocation.access.installation is self.managed.installation
        )

    def matches(self, installation, policy):
        return installation is self.managed.installation and policy is self.policy

    def ordered(self, operation, expected):
        if (
            operation != self.invocation.access.capability
            or operation not in (READY, RECOVER)
            or not self.authenticated()
        ):
            return None
        return OrderedBinding(
            self.invocation, self.managed, self.host, self.permit.grant.actors, self
        )

    def _current(self, reservation=None):
        p = self.permit
        return (
            isinstance(self.invocation, GovernedPrEffectInvocation)
            and self.invocation.access.capability == READY
            and self.authenticated()
            and self.ledger.matches(p, reservation)
            and self.transport.current(p) is True
            and time() < p.grant.expires
        )

    def qualify(self, intent, snapshot):
        if intent == self.permit.intent and self._current():
            return self.permit.grant
        return None

    def consume(self, grant, send):
        p = self.permit
        if not (
            grant == p.grant
            and send.intent == p.intent.digest
            and send.request == p.intent.request
            and self._current()
            and self.transport.published(p) == send
        ):
            return False
        reservation = rfc8785.dumps(send.model_dump(mode="json"))
        if not self.ledger.reserve(p, reservation):
            return False
        if not (
            self._current(reservation)
            and self.transport.published(p) == send
            and self.transport.apply(p, send) is True
        ):
            raise OSError("Reserved readiness requires independent recovery")
        return True

    def observe(self, send, repository_id, actors):
        p = self.permit
        if not (
            self.authenticated()
            and p.grant.repository_id == repository_id
            and p.grant.actors == actors
            and self.ledger.matches(
                p, rfc8785.dumps(send.model_dump(mode="json")), read=True
            )
        ):
            return None
        receipt = self.transport.observe(p, send)
        if (
            not isinstance(receipt, OrderedManagedReceipt)
            or receipt.send != send
            or not self.authenticated()
        ):
            return None
        try:
            return OrderedManagedReceipt.model_validate_json(receipt.model_dump_json())
        except ValueError:
            return None

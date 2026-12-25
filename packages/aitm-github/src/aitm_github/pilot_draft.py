"""Explicit installed Core port for one synthetic public disposable epic.

The trusted operator supplies the grant independently of the command, complete
exclusive reads, non-retrying transport, published-fact verification and a
single durable atomic consume/read ledger across restarts. No hosted defaults.
"""

import re
from collections.abc import Callable
from dataclasses import asdict, dataclass, field

from aitm_core.providers.backlog import GraduationIntent, IdentityResult
from aitm_core.providers.identity import DispatchObservation

from .backlog import INVALID
from .host import Host, Scope, Unavailable, check
from .issuance import DraftIssuer, _payload
from .source import digest, positive


@dataclass(frozen=True)
class PilotGrant:
    scope: Scope
    approved: GraduationIntent
    policy: str
    expires: int

    def __post_init__(self):
        target = self.approved.delivery_target
        if not (
            self.approved.kind == "epic"
            and target
            and target.ref == "refs/heads/trunk"
            and re.fullmatch("[a-f0-9]{64}", self.policy)
            and positive(self.expires)
            and self.scope.project_title.strip()
        ):
            raise ValueError("Invalid public epic grant")


@dataclass(frozen=True)
class PilotDraftIssuer:
    grant: PilotGrant
    exchange: Callable
    consume: Callable[[str, str], bool]
    lookup: Callable[[str], str | None]
    clock: Callable[[], int]
    policy: Callable[[], str]
    published: Callable

    def _active(self):
        now = self.clock()
        return (
            positive(now)
            and now < self.grant.expires
            and self.policy() == self.grant.policy
        )

    def _draft(self):
        return DraftIssuer(
            Host(self.grant.scope, self.exchange, self.consume),
            self.grant.approved,
            self._active,
        )

    @property
    def issuer(self):
        return self._draft().issuer

    def allows(self, intent):
        try:
            return self._draft().allows(intent)
        except (Unavailable, OSError, *INVALID):
            return False

    def dispatch(self, reservation, claim):
        return self._issue(reservation, claim, send=True)

    def observe(self, reservation, claim):
        return DispatchObservation(
            claim=claim.token, result=self._issue(reservation, claim, send=False)
        )

    def _issue(self, reservation, claim, *, send):
        def authorized():
            return (
                self.published(self.grant, reservation, claim) is True
                and self._active()
            )

        try:
            if not self.allows(reservation.intent) or not authorized():
                return IdentityResult(reservation=reservation, status="unsupported")
            scope = self.grant.scope
            _, payload = _payload("draft", scope, reservation, claim)
            path = f"repos/{scope.repository}/issues"
            request = digest(
                [scope.repository_id, scope.project, "POST", path, payload]
            )
            binding = digest(
                [
                    "github.public-draft/v1",
                    asdict(scope),
                    self.grant.approved.model_dump(mode="json"),
                    self.grant.policy,
                    self.grant.expires,
                    reservation.model_dump(mode="json"),
                    claim.token,
                    request,
                ]
            )
            key = "draft:" + reservation.key
            host = _PilotHost(
                scope,
                self.exchange,
                self.consume,
                key,
                request,
                binding,
                payload,
                self.lookup,
                authorized,
            )
            draft = DraftIssuer(host, self.grant.approved, authorized)
            result = (
                draft.dispatch(reservation, claim)
                if send
                else draft.observe(reservation, claim).result
            )
            if result.status == "issued":
                host.check()
                host.require_binding()
            return result
        except (Unavailable, OSError, *INVALID):
            return IdentityResult(
                reservation=reservation, status="uncertain", evidence=("observe-only",)
            )


@dataclass(frozen=True)
class _PilotHost(Host):
    key: str
    request: str
    binding: str
    payload: dict
    lookup: Callable
    authorized: Callable
    listed: list = field(default_factory=list, init=False)

    def _repository_visibility(self, row):
        check(
            positive(row["id"])
            and row["private"] is False
            and row["visibility"] == "public"
        )

    def _project_visibility(self, project):
        return project["public"] is True

    def _call(self, method, path, data=None):
        result = super()._call(method, path, data)
        if path == "user":
            check(positive(result["id"]))
        return result

    def require_binding(self):
        check(self.lookup(self.key) == self.binding and self.authorized())

    def _inventory(self):
        rows = super().read("issues?state=all&per_page=100")
        check(type(rows) is list and len(rows) <= 1)
        return rows

    def _identity(self, row):
        check(
            "pull_request" not in row
            and positive(row["id"])
            and positive(row["number"])
            and type(row["node_id"]) is str
            and row["node_id"].strip()
            and positive(row["user"]["id"])
            and row["user"]["id"] == self.scope.actor_id
            and row["repository_url"]
            == "https://api.github.com/repos/" + self.scope.repository
            and all(row[k] == v for k, v in self.payload.items())
        )
        return row["number"], row["id"], row["node_id"]

    def read(self, suffix):
        if suffix == "issues?state=all&per_page=100":
            self.listed.clear()
            rows = self._inventory()
            if rows:
                self.require_binding()
                self.listed.append(self._identity(rows[0]))
            return rows
        check(self.listed and suffix == f"issues/{self.listed[0][0]}")
        detail = super().read(suffix)
        check(self._identity(detail) == self.listed.pop())
        return detail

    def _effect(self, key, method, path, data, *, conditional=None):
        check(
            key == self.key
            and method == "POST"
            and path == f"repos/{self.scope.repository}/issues"
            and conditional is None
            and digest(
                [self.scope.repository_id, self.scope.project, method, path, data]
            )
            == self.request
        )
        self.check()
        check(not self._inventory() and self.authorized())
        check(self.claim(key, self.binding) is True, "already-claimed")
        self.check()
        check(not self._inventory())
        self.require_binding()
        return self._call(method, path, data)

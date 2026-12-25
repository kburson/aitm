"""Opt-in GitHub route for a single trusted operator invocation.

The operator owns account resolution, signing, persistent claims and transport.
Only a signed read from the independent account can establish an outcome.
"""

import re
from dataclasses import asdict, dataclass, field
from secrets import token_hex
from time import time
from typing import Protocol

from aitm_core.providers.housekeeping import Hold

from .source import digest, positive


def require(condition):
    if condition is not True:
        raise Hold("configured GitHub evidence missing or mismatched")


def text(value):
    return type(value) is str and bool(value.strip()) and value.strip() == value


@dataclass(frozen=True)
class Account:
    name: str
    actor: int

    def __post_init__(self):
        require(text(self.name) and positive(self.actor))


@dataclass(frozen=True)
class Field:
    key: str
    id: str
    kind: str
    options: tuple[tuple[str, str], ...] = ()

    issue_field: str | None = None
    witness: int | None = None

    def __post_init__(self):
        if self.issue_field is not None or self.witness is not None:
            require(
                self.key == "disposition"
                and text(self.issue_field)
                and positive(self.witness)
            )
        require(
            text(self.key)
            and text(self.id)
            and self.kind in {"SINGLE_SELECT", "TEXT", "NUMBER", "LINKED_PULL_REQUESTS"}
        )
        require(
            type(self.options) is tuple
            and all(
                type(row) is tuple and len(row) == 2 and all(map(text, row))
                for row in self.options
            )
        )
        require(bool(self.options) == (self.kind == "SINGLE_SELECT"))
        require(
            len(dict(self.options))
            == len(set(dict(self.options).values()))
            == len(self.options)
        )


@dataclass(frozen=True)
class Destination:
    repository: str
    repository_id: int
    namespace: str
    installation: str
    remote: str
    code_ref: str
    planning_ref: str
    policy: str
    workflow: str
    project: str
    owner: str
    number: int
    fields: tuple[Field, ...]
    primary: Account
    bot: Account | None
    reader: int

    def __post_init__(self):
        require(
            all(
                text(v)
                for v in (
                    self.repository,
                    self.namespace,
                    self.installation,
                    self.remote,
                    self.policy,
                    self.workflow,
                    self.project,
                    self.owner,
                    self.code_ref,
                    self.planning_ref,
                )
            )
        )
        require(
            bool(re.fullmatch(r"[A-Za-z0-9-]+/[A-Za-z0-9_.-]+", self.repository))
            and self.repository.split("/")[1] not in (".", "..")
        )
        require(
            all(positive(v) for v in (self.repository_id, self.number, self.reader))
        )
        require(
            self.code_ref != self.planning_ref
            and all(
                s.startswith("refs/heads/") for s in (self.code_ref, self.planning_ref)
            )
        )
        require(isinstance(self.primary, Account))
        if self.bot is not None:
            require(
                isinstance(self.bot, Account)
                and self.bot.name != self.primary.name
                and self.bot.actor != self.primary.actor
            )
        require(
            type(self.fields) is tuple
            and bool(self.fields)
            and all(isinstance(f, Field) for f in self.fields)
        )
        require(
            len({f.key for f in self.fields})
            == len({f.id for f in self.fields})
            == len(self.fields)
        )

    def binding(self, key):
        for f in self.fields:
            if f.key == key:
                return f
        raise Hold("missing configured field")

    def matches(self, installation):
        anchor = installation.store
        return (
            installation.code_repository
            == installation.planning_repository
            == self.repository
            and installation.code_remote_ref == self.code_ref
            and installation.issuer.backlog == "github"
            and installation.issuer.backlog_repository == self.repository
            and installation.issuer.numbering_namespace == self.namespace
            and (
                anchor.store_uuid,
                anchor.planning_remote,
                anchor.code_default_ref,
                anchor.planning_ref,
            )
            == (self.installation, self.remote, self.code_ref, self.planning_ref)
        )


@dataclass(frozen=True)
class Effect:
    destination: Destination
    actor: Account
    operation: str
    key: str
    prior: str
    request: str
    exclusive: bool

    @property
    def fingerprint(self):
        return digest(asdict(self))


@dataclass(frozen=True)
class Permit:
    fingerprint: str
    expires: int
    signature: str


class Operator(Protocol):
    """Trusted application boundary. No credential discovery or ambient grants."""

    def current(self) -> Destination: ...
    def installation(self):
        """Resolve the active Core installation and verify its remote URLs and policy."""
        ...

    def active(self, destination, operation, actor) -> bool: ...
    def exchange(self, account: Account, method, path, body):
        """Account-bound GitHub transport. No retries, redirects or credentials in errors."""
        ...

    def observe(self, destination, operation, request, nonce):
        """Return (value, signature) from a fresh, authenticated independent read."""
        ...

    def verify(self, role: str, fingerprint: str, signature: str) -> bool: ...
    def permit(self, effect: Effect) -> Permit:
        """Independent signature covering the exact effect and expiry."""
        ...

    def exclusive(self, effect: Effect) -> bool: ...
    def lookup(self, key: str) -> str | None: ...
    def consume(self, key: str, fingerprint: str) -> bool:
        """Durable atomic insert-if-absent, shared across all invocations."""
        ...


_SCHEMA = """query Configured($project:ID!){
 viewer{databaseId}
 node(id:$project){...on ProjectV2{id number closed viewerCanUpdate
 owner{...on User{login} ...on Organization{login}}
 fields(first:100){pageInfo{hasNextPage} nodes{
 ...on ProjectV2FieldCommon{id dataType}
 ...on ProjectV2SingleSelectField{isIssueField options{id name}}}}}}}"""


@dataclass(frozen=True)
class Route:
    destination: Destination
    operator: Operator = field(repr=False)
    operation: str
    role: str

    def __post_init__(self):
        require(
            isinstance(self.destination, Destination)
            and text(self.operation)
            and self.role in ("primary", "bot")
        )
        require(self.actor is not None and self.actor.actor != self.destination.reader)

    @property
    def actor(self):
        return getattr(self.destination, self.role)

    def active(self):
        require(self.operator.current() == self.destination)
        require(self.destination.matches(self.operator.installation()))
        require(self.operator.active(self.destination, self.operation, self.actor))

    def read(self, request):
        try:
            return self._read(request)
        except Exception:
            raise Hold("independent observation unavailable") from None

    def _read(self, request):
        self.active()
        d = self.destination
        nonce = token_hex(16)
        pin = digest([asdict(d), self.operation, d.reader, request, nonce])
        value, signature = self.operator.observe(d, self.operation, request, nonce)
        require(
            text(signature)
            and self.operator.verify("read", digest(["read", pin, value]), signature)
            is True
        )
        self.active()
        return value

    def check(self):
        try:
            self._check()
        except Exception:
            raise Hold("configured destination unavailable") from None

    def _check(self):
        self.active()
        d = self.destination
        call = self.operator.exchange
        repo = call(self.actor, "GET", "repos/" + d.repository, None)
        require(
            positive(repo["id"])
            and repo["id"] == d.repository_id
            and repo["full_name"] == d.repository
            and repo["archived"] is False
            and repo["permissions"]["push"] is True
        )
        result = call(
            self.actor,
            "POST",
            "graphql",
            dict(query=_SCHEMA, variables=dict(project=d.project)),
        )
        require(not result.get("errors"))
        data = result["data"]
        p = data["node"]
        require(
            positive(data["viewer"]["databaseId"])
            and data["viewer"]["databaseId"] == self.actor.actor
        )
        require(
            p["id"] == d.project
            and positive(p["number"])
            and p["number"] == d.number
            and p["owner"]["login"] == d.owner
            and p["closed"] is False
            and p["viewerCanUpdate"] is True
        )
        require(p["fields"]["pageInfo"]["hasNextPage"] is False)
        for key, kind in {
            "status": "SINGLE_SELECT",
            "disposition": "SINGLE_SELECT",
            "size": "SINGLE_SELECT",
            "estimate": "NUMBER",
            "actual": "NUMBER",
            "cost": "NUMBER",
            "actual-coverage": "TEXT",
            "blocked": "TEXT",
            "linked-pr": "LINKED_PULL_REQUESTS",
        }.items():
            require(d.binding(key).kind == kind)
        for f in d.fields:
            rows = [row for row in p["fields"]["nodes"] if row["id"] == f.id]
            require(len(rows) == 1 and rows[0]["dataType"] == f.kind)
            if f.options:
                options = rows[0]["options"]
                require(rows[0]["isIssueField"] is (f.issue_field is not None))
                if f.issue_field:
                    from .configured_board import issue_options

                    require(not options)
                    options = issue_options(self, f)
                require(
                    bool(options)
                    and len(options)
                    == len({o["id"] for o in options})
                    == len({o["name"] for o in options})
                )
                require(set(f.options) <= {(o["name"], o["id"]) for o in options})
        self.active()

    def claim_key(self, key):
        d = self.destination
        return digest(["configured/v1", d.repository_id, d.project, key])

    def receipt(self, key, method, path, body, observed):
        claim = self.claim_key(key)
        fingerprint = self.operator.lookup(claim)
        require(text(fingerprint))
        require(
            self.read(
                (
                    "receipt",
                    claim,
                    fingerprint,
                    self.actor.actor,
                    digest([method, path, body]),
                    observed,
                )
            )
            is True
        )

    def _prepare(self, key, prior, method, path, body, *, exclusive=False):
        """One claimed dispatch. A crash or uncertain reply never clears a claim."""
        self.check()
        op = self.operator
        effect = Effect(
            self.destination,
            self.actor,
            self.operation,
            self.claim_key(key),
            digest(prior),
            digest([method, path, body]),
            exclusive,
        )
        permit = op.permit(effect)

        def validate():
            self.active()
            require(
                type(permit) is Permit
                and permit.fingerprint == effect.fingerprint
                and positive(permit.expires)
                and text(permit.signature)
            )
            require(
                op.verify(
                    "permit",
                    digest(["permit", permit.fingerprint, permit.expires]),
                    permit.signature,
                )
            )
            if exclusive:
                require(op.exclusive(effect))
            require(time() < permit.expires)

        validate()
        require(op.lookup(effect.key) is None)
        return effect, validate

    def _send(self, key, prior, method, path, body, refresh, *, exclusive=False):
        effect, validate = self._prepare(
            key, prior, method, path, body, exclusive=exclusive
        )
        op = self.operator
        require(digest(refresh()) == effect.prior)
        require(op.consume(effect.key, effect.fingerprint))
        self.check()
        require(
            op.lookup(effect.key) == effect.fingerprint
            and digest(refresh()) == effect.prior
        )
        validate()
        require(digest([method, path, body]) == effect.request)
        try:
            op.exchange(self.actor, method, path, body)
        except Exception:
            raise TimeoutError("claimed GitHub mutation requires observation") from None

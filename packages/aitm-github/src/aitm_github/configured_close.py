"""Adapt signed native housekeeping inputs to a configured Project and issue."""

from dataclasses import asdict, dataclass, field

from aitm_core.housekeeping.model import Observation, Scope
from aitm_core.housekeeping.rules import identical
from aitm_core.providers.housekeeping import Claim

from .configured import require, text
from .configured_board import Board
from .source import digest


@dataclass(frozen=True)
class Close:
    board: Board
    scope: Scope
    native: object = field(repr=False)
    previous: str
    terminal: str
    batch: object | None = None

    def __post_init__(self):
        d = self.board.route.destination
        s = self.scope
        require(s.mode == "hosted" and s.outcome == "delivered" and text(s.item))
        require(
            (s.installation, s.repo, s.project, s.policy, s.workflow, s.story)
            == (
                d.installation,
                d.repository,
                d.project,
                d.policy,
                d.workflow,
                self.board.story,
            )
        )
        ids = dict(d.binding("status").options).values()
        require(
            self.previous != self.terminal
            and self.previous in ids
            and self.terminal in ids
        )

    @property
    def route(self):
        return self.board.route

    @property
    def operation(self):
        return self.route.operation

    def authorized(self, scope, operation):
        self.route.active()
        return (
            scope == self.scope
            and operation == self.operation
            and self.native.authorized(scope, operation) is True
        )

    def resolve(self, request):
        require(self.route.destination.matches(request.installation))
        self.route.check()
        if self.batch is None:
            self.board.state(self.scope.item)
        else:
            self.batch.refresh()
        return self.native.resolve(request)

    def read(self, request, name):
        return self.native.read(request, name)

    def authenticate(self, receipt):
        return self.native.authenticate(receipt)

    def validate(self, basis):
        if "options" in basis.accepted:
            choices = [
                v for k, v in basis.accepted["options"] if k == self.scope.outcome
            ]
            require(
                len(choices) == 1
                and choices[0]
                in dict(self.route.destination.binding("disposition").options).values()
            )

    def drift_decisions(self, scope):
        return self.native.drift_decisions(scope)

    def key(self, name):
        return ["close", asdict(self.scope), self.operation, name]

    def claimed(self, name):
        return (
            self.route.operator.lookup(self.route.claim_key(self.key(name))) is not None
        )

    def observe(self, scope, target):
        require(self.authorized(scope, self.operation))
        require((target.authority, target.story) == (scope.repo, scope.story))
        name = target.field
        if name == "issue-closed":
            issue = self.board.state(scope.item)[0]
            closed = issue["state"] == "CLOSED"
            require(not closed or issue["stateReason"] == "COMPLETED")
            return Observation(closed, digest([issue["id"], closed]))
        if name == "board-terminal":
            status = self.board.observe(scope.item, "status")
            require(status.value in (self.previous, self.terminal))
            return Observation(status.value == self.terminal, status.version)
        if name not in {
            "size",
            "estimate",
            "actual",
            "actual-coverage",
            "cost",
            "disposition",
            "blocked",
            "linked-pr",
        }:
            return self.native.observe(scope, target)
        ob = (
            self.batch.observe(name)
            if self.batch is not None
            else self.board.observe(scope.item, name)
        )
        if name == "estimate":
            native = self.native.observe(scope, target)
            require(
                native.complete and text(native.version) and native.value[0] == ob.value
            )
            return Observation(native.value, digest([native.version, ob.version]))
        if self.batch is None and self.claimed(name):
            body = self.board.mutation(scope.item, name, ob.value)
            self.route.receipt(
                self.key(name), "POST", "graphql", body, [scope.item, name, ob.value]
            )
        return ob

    def _request(self, scope, delta):
        require(self.authorized(scope, self.operation))
        name = delta.target.field
        require(name in ("actual", "actual-coverage", "cost", "disposition"))
        prior = self.observe(scope, delta.target)
        require(prior == delta.prior and identical(prior.value, delta.prior.value))
        body = self.board.mutation(scope.item, name, delta.desired)
        return self.key(name), asdict(prior), "POST", "graphql", body

    def pre_send(self, scope, delta):
        self.route._prepare(*self._request(scope, delta), exclusive=True)
        return True

    def prepare_send(self, scope, delta):
        args = self._request(scope, delta)
        self.route._prepare(*args, exclusive=True)

        def send(claim):
            require(type(claim) is Claim)
            claim.consume(scope, delta)

            def prior():
                require(self.authorized(scope, self.operation))
                return asdict(self.board.observe(scope.item, delta.target.field))

            self.route._send(*args, prior, exclusive=True)

        return send

    def _closure(self, name):
        s = self.scope
        if name == "issue":
            return (
                "PATCH",
                f"repos/{s.repo}/issues/{s.story}",
                dict(state="closed", state_reason="completed"),
            )
        return "POST", "graphql", self.board.mutation(s.item, "status", self.terminal)

    def _state(self, scope, operation):
        require(self.authorized(scope, operation))
        issue, item, _ = self.board.state(scope.item)
        status = self.board.observe(item, "status")
        require(status.value in (self.previous, self.terminal))
        closed = issue["state"] == "CLOSED"
        done = status.value == self.terminal
        require(not done or closed)
        if closed:
            require(issue["stateReason"] == "COMPLETED")
            self.route.receipt(
                self.key("issue"),
                *self._closure("issue"),
                [self.board.issue, "COMPLETED"],
            )
        if done:
            self.route.receipt(
                self.key("status"), *self._closure("status"), [item, self.terminal]
            )
        return closed, done, status.version

    def confirmed(self, scope, operation):
        return self._state(scope, operation)[1]

    def pending(self, scope, operation):
        require(self.authorized(scope, operation))
        return self.claimed("issue") or self.claimed("status")

    def _ready(self):
        require(
            self.route.read(
                (
                    "terminal-ready",
                    asdict(self.scope),
                    self.board.issue,
                    self.previous,
                    self.terminal,
                )
            )
            is True
        )

    def _prior(self, name):
        closed, done, version = self._state(self.scope, self.operation)
        require(not done and closed == (name == "status"))
        self._ready()
        return [closed, self.previous, version]

    def advance(self, scope, operation):
        require(self.authorized(scope, operation))
        before = self._prior("issue")
        self.route._prepare(
            self.key("status"),
            [True, *before[1:]],
            *self._closure("status"),
            exclusive=True,
        )
        self.route._send(
            self.key("issue"),
            before,
            *self._closure("issue"),
            lambda: self._prior("issue"),
            exclusive=True,
        )
        return self.probe(scope, operation)

    def probe(self, scope, operation):
        closed, done, _ = self._state(scope, operation)
        if not closed or done or self.claimed("status"):
            return done
        # The first effect has independent confirmation. Only an entirely
        # unsent second effect can proceed under a fresh permit.
        require(self.claimed("issue"))
        self.route._send(
            self.key("status"),
            self._prior("status"),
            *self._closure("status"),
            lambda: self._prior("status"),
            exclusive=True,
        )
        return self.confirmed(scope, operation)

"""Read-only recovery of the initial configured Backlog publication."""

from dataclasses import dataclass
from hashlib import sha256
from time import time

from aitm_core.providers.projection_recovery import Acknowledgement, Grant, Observation

from .configured import Route, require, text
from .configured_board import Board
from .projection_reader import _ADMIT
from .source import digest


@dataclass(frozen=True)
class Reader:
    """Mount separately from the issuer. The operator supplies a pinned grant
    and a read-only transport, including independent signature verification
    of the original acknowledgement and fresh Git publication evidence.
    """

    route: Route
    grant: Grant

    def resolve(self, binding):
        return self.grant if self.grant.binding == binding else None

    def active(self, grant):
        try:
            self.route.active()
            d = self.route.destination
            inst = self.route.operator.installation()
            b = grant.binding
            f = d.binding("status")
            require(
                type(grant) is Grant
                and grant == self.grant
                and Grant.model_validate(grant) == grant
            )
            require(
                b.routing == sha256(inst.routing.model_dump_json().encode()).hexdigest()
            )
            require(
                (b.repository, b.namespace, b.policy, b.workflow, b.operation, b.state)
                == (
                    d.repository,
                    d.namespace,
                    d.policy,
                    d.workflow,
                    self.route.operation,
                    "backlog",
                )
            )
            require(
                (
                    grant.repository,
                    grant.actor,
                    grant.project,
                    grant.field,
                    grant.option,
                )
                == (
                    d.repository_id,
                    self.route.actor.actor,
                    d.project,
                    f.id,
                    dict(f.options)["Backlog"],
                )
            )
            return (
                grant.expires > time()
                and self.route.read(("publication", b.model_dump())) is True
            )
        except Exception:
            return False

    def receipt(self, grant):
        try:
            require(self.active(grant))
            row = self.route.read(("acknowledgement", grant.model_dump()))
            return Acknowledgement.model_validate(row)
        except Exception:
            return None

    def _current(self, g):
        require(self.active(g))
        b = g.binding
        board = Board(self.route, b.issue, g.issue_node)
        issue, item, values = board.state(g.item)
        require(issue["state"] == "OPEN")
        status = values[g.field]
        require(status["optionId"] == g.option and text(status["updatedAt"]))
        version = digest([item, g.field, status])
        admit = dict(
            query=_ADMIT, variables=dict(project=g.project, content=g.issue_node)
        )
        update = board.mutation(item, "status", g.option)
        self.route.receipt(["member", g.issue_node], "POST", "graphql", admit, item)
        self.route.receipt(
            ["status", g.issue_node, item, b.operation],
            "POST",
            "graphql",
            update,
            [item, g.option],
        )
        return Acknowledgement(
            grant=g,
            revision=digest([b.publication, item, version]),
            request_digest=digest([admit, update]),
        )

    def authenticate(self, receipt):
        try:
            return (
                self._current(receipt.grant) == receipt
                and self.route.read(("issuer", receipt.model_dump())) is True
                and self.active(receipt.grant)
            )
        except Exception:
            return False

    def observe(self, grant):
        try:
            current = self._current(grant)
            require(current == self.receipt(grant) and self.authenticate(current))
            return Observation(grant=grant, revision=current.revision, complete=True)
        except Exception:
            return None

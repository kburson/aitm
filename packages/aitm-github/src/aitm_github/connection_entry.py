"""Installed Python entry for one signed operation. Run in a dedicated process."""

import sys
from dataclasses import asdict
from math import isfinite

import rfc8785
from aitm_core.cli.app import main
from aitm_core.providers.backlog import ActionKey, GraduationIntent, IssueRef
from aitm_core.providers.projection_recovery import Grant

from .adoption import authorized_session
from .configured import require, text
from .configured_board import Board
from .configured_issues import IssueHost
from .configured_reader import Reader
from .connection import Connection
from .connection_trust import decode
from .project import SET
from .source import positive


def cli(args, **ports):
    previous = sys.argv
    try:
        sys.argv = ["aitm", "--json", *args]
        return main(**ports)
    finally:
        sys.argv = previous


def issue(op, action, projection):
    s = op.schedule
    intent = GraduationIntent.model_validate_json(rfc8785.dumps(action["intent"]))
    from .connection_issuer import creation_effect, scoped

    issuer = scoped(op, intent)
    require(
        intent.parent == s.parent
        if intent.parent is not None
        else intent.source_kind == "draft"
        and (intent.kind == "epic" or (intent.kind == "story" and s.parent is None))
    )
    require(issuer.allows(intent))
    ports = {
        "plan_entry_issuer" if intent.parent is not None else "draft_issuer": issuer
    }
    if action["mode"] == "resume":
        operation = action["reservation"]
        require(text(operation) and not operation.startswith("-") and not s.effects)
        if projection is not None:
            local, schedule, signature = projection
            grant = Grant.model_validate_json(rfc8785.dumps(action["grant"]))
            require(
                local.destination == op.local.destination
                and local.keys == op.local.keys
                and local.journal == op.local.journal
                and not schedule.effects
                and schedule.operation == grant.binding.operation
                and grant.actor == local.destination.primary.actor
                and grant.binding.issue
                == (s.parent if intent.kind == "epic" else s.leaf)
            )
            reader = Connection(local, schedule, signature, ["ack", action["grant"]])
            ports["projection_reader"] = Reader(reader.route, grant)
        return cli(["graduate", "resume", operation], **ports)
    require(projection is None and s.leaf is None)
    effect = creation_effect(op.local.destination, intent)
    require(
        len(s.effects) == 1
        and s.effects[0][0] == effect
        and op.lookup(effect.key) is None
    )
    op.route.check()
    require(op.exclusive(effect))
    if intent.parent is None:
        require(s.parent is None)
        args = [
            "graduate",
            "--draft",
            intent.source.entity.identity,
            "--kind",
            intent.kind,
        ]
    else:
        args = [
            "decompose",
            str(s.parent),
            "--entry",
            intent.source.entry_key,
            "--expected-plan",
            intent.source.plan_digest,
        ]
    return cli(args, **ports)


def refine(board, action):
    """One missing native fact. No repair, overwrite, or implicit second mutation."""
    route = board.route
    d = route.destination
    item, field, value = action["item"], action["field"], action["value"]
    require(
        field in ("size", "estimate")
        and text(item)
        and text(action["basis"])
        and text(action["publication"])
        and action["status"] in dict(d.binding("status").options).values()
    )
    binding = d.binding(field)
    if field == "size":
        require(
            text(value)
            and value in dict(binding.options)
            and binding.issue_field is None
        )
        cell = {"singleSelectOptionId": dict(binding.options)[value]}
    else:
        require(type(value) in (int, float) and isfinite(value) and value >= 0)
        cell = {"number": value}
    route.check()
    # Stable even when permission, operation, item or field mapping is renewed.
    key = ["initialize", board.story, field]
    body = dict(
        query=SET,
        variables=dict(project=d.project, item=item, field=binding.id, value=cell),
    )

    def prior():
        require(
            route.read(
                (
                    "refinement",
                    board.story,
                    board.issue,
                    item,
                    field,
                    action["publication"],
                    action["basis"],
                    value,
                    action["status"],
                )
            )
            is True
        )
        require(board.state(item)[0]["state"] == "OPEN")
        status = board.observe(item, "status")
        observed = board.observe(item, field)
        require(
            status.complete and status.value == action["status"] and observed.complete
        )
        return [asdict(observed), status.version]

    before = prior()
    claimed = route.operator.lookup(route.claim_key(key))
    if before[0]["value"] is None:
        require(
            claimed is None
            and action["mode"] == "initialize"
            and action.get("W") is True
        )
        route._send(key, before, "POST", "graphql", body, prior, exclusive=True)
    else:
        require(before[0]["value"] == value)
        if claimed is None:
            return "unchanged"
    require(prior()[0]["value"] == value)
    route.receipt(key, "POST", "graphql", body, [item, field, value])
    return "verified"


def run(local, schedule, signature=None, action=None, *, projection=None):
    """Call from a trusted launcher with independently provisioned Local inputs."""
    action = decode(rfc8785.dumps(action))
    op = Connection(local, schedule, signature, action)
    route = op.route
    # Require fresh independent tips and a usable journal before Core can publish.
    with local.journal.opened():
        pass
    require(route.read(("prior", op.pin, local.revision, schedule.basis)) is True)
    mode = action["mode"]
    if mode in ("issue", "resume"):
        return issue(op, action, projection)
    require(projection is None)
    if mode == "link":
        require(schedule.parent is not None and schedule.leaf is not None)
        issuer = op.installation().issuer
        key = ActionKey(operation_id=schedule.operation, action_id="link")
        return IssueHost(route).link(
            key,
            IssueRef(issuer=issuer, number=schedule.leaf),
            IssueRef(issuer=issuer, number=schedule.parent),
        )
    story = action["story"]
    require(positive(story) and story in (schedule.parent, schedule.leaf))
    if mode in ("join", "transition", "initialize", "audit-field"):
        require(text(action["issue"]))
        board = Board(route, story, action["issue"])
        if mode == "join":
            return board.join()
        if mode == "transition":
            return board.transition(action["item"], action["prior"], action["desired"])
        require(schedule.leaf is not None)
        return refine(board, action)
    from .connection_session import Session

    session = Session(op, action)
    with authorized_session(session):
        return cli(session.arguments())

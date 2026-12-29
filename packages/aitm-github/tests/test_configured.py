"""Configured path uses operator-supplied identity and signed effects, never pilot defaults."""

from copy import deepcopy
from dataclasses import asdict, replace
from time import time
from types import SimpleNamespace as NS

import pytest
from aitm_core.housekeeping.model import Scope
from aitm_core.housekeeping.operations import Intent, encode, reconcile
from aitm_core.machine.housekeeping import HOUSEKEEPING
from aitm_core.providers.backlog import ActionKey, IssueRef
from aitm_core.providers.housekeeping import Hold, Observation
from aitm_core.services import ServicePorts
from test_issuance import CLAIM, TARGET, Server, entry_request, reservation

from aitm_github.adoption import Terminal, project_ports
from aitm_github.backlog import Backlog
from aitm_github.configured import Account, Destination, Field, Permit, Route
from aitm_github.configured_board import Board
from aitm_github.configured_close import Close
from aitm_github.configured_issues import IssueHost
from aitm_github.source import digest


def destination(repo="other/team"):
    return Destination(
        repo,
        10,
        "github:" + repo,
        "store",
        "origin",
        "refs/heads/main",
        "refs/heads/records",
        "policy",
        "workflow",
        "P",
        "board-owner",
        42,
        (
            Field("status", "S", "SINGLE_SELECT", (("Dev", "d"), ("Done", "z"))),
            Field("disposition", "D", "SINGLE_SELECT", (("Delivered", "del"),)),
            Field("size", "sz", "SINGLE_SELECT", (("S", "small"),)),
            Field("estimate", "e", "NUMBER"),
            Field("actual", "a", "NUMBER"),
            Field("cost", "c", "NUMBER"),
            Field("blocked", "b", "TEXT"),
            Field("actual-coverage", "ac", "TEXT"),
            Field("linked-pr", "l", "LINKED_PULL_REQUESTS"),
        ),
        Account("user", 11),
        Account("automation", 12),
        13,
    )


def test_no_ambient_installation():
    with pytest.raises((ValueError, TypeError)):
        Destination()
    with pytest.raises(Hold):
        replace(destination(), repository="")
    with pytest.raises(Hold):
        replace(destination(), bot=Account("other", 11))
    with pytest.raises(Hold):
        replace(destination(), fields=destination().fields * 2)


def test_wrong_installation_stops_before_use():
    d = destination()
    with pytest.raises(Hold):
        Route(d, NS(current=lambda: None), "create", "bot").check()


class Fake:
    def __init__(self, d):
        self.d = d
        self.claims = {}
        self.rows = [
            dict(
                number=i,
                id=i,
                body="",
                repository_url="https://api.github.com/repos/" + d.repository,
            )
            for i in range(1, 101)
        ]
        self.writes = []
        self.drop = False
        self.expired = False
        self.exclusive = lambda e: True
        self.current = lambda: self.d
        self.installation = lambda: NS(
            code_remote_ref=d.code_ref,
            code_repository=d.repository,
            planning_repository=d.repository,
            issuer=NS(
                backlog="github",
                backlog_repository=d.repository,
                numbering_namespace=d.namespace,
            ),
            store=NS(
                store_uuid=d.installation,
                planning_remote=d.remote,
                code_default_ref=d.code_ref,
                planning_ref=d.planning_ref,
            ),
        )
        self.active = lambda d, o, a: d == self.d and a == d.bot
        self.lookup = self.claims.get

    def verify(self, role, pin, sig):
        return sig == digest([role, pin])

    def permit(self, e):
        expires = int(time()) + (-10 if self.expired else 100)
        return Permit(
            e.fingerprint,
            expires,
            digest(["permit", digest(["permit", e.fingerprint, expires])]),
        )

    def consume(self, k, p):
        if k in self.claims:
            return False
        self.claims[k] = p
        return True

    def observe(self, d, o, r, n):
        v = self.get(r)
        return v, digest(
            ["read", digest(["read", digest([asdict(d), o, d.reader, r, n]), v])]
        )

    def get(self, r):
        if r[0] == "receipt":
            return (
                r[1] in self.claims
                and self.claims[r[1]] == r[2]
                and any(
                    a.actor == r[3] and digest([m, p, b]) == r[4]
                    for a, m, p, b in self.writes
                )
            )
        path = r[1]
        if "?state" in path:
            i = 100 * (int(path.split("page=")[-1]) - 1)
            return self.rows[i : i + 100]
        return self.rows[int(path.split("/")[-1]) - 1]

    def exchange(self, a, m, p, b):
        d = self.d
        if m == "GET":
            return dict(
                id=d.repository_id,
                full_name=d.repository,
                archived=False,
                permissions=dict(push=True),
            )
        if p == "graphql" and b["query"].startswith("query"):
            fields = [
                dict(
                    id=f.id,
                    dataType=f.kind,
                    isIssueField=bool(f.issue_field),
                    options=[]
                    if f.issue_field
                    else [dict(name=n, id=i) for n, i in f.options],
                )
                for f in d.fields
            ]
            return dict(
                data=dict(
                    viewer=dict(databaseId=a.actor),
                    node=dict(
                        id=d.project,
                        number=d.number,
                        owner=dict(login=d.owner),
                        closed=False,
                        viewerCanUpdate=True,
                        fields=dict(nodes=fields, pageInfo=dict(hasNextPage=False)),
                    ),
                )
            )
        self.writes.append((a, m, p, b))
        if p.endswith("/issues"):
            self.rows.append(
                self.rows[0] | dict(number=101, id=101, user=dict(id=a.actor)) | b
            )
        if self.drop:
            raise TimeoutError


@pytest.mark.parametrize("kind", ["epic", "story", "defect", "spike"])
def test_create_claim_reconciliation(kind):
    d = destination()
    op = Fake(d)

    def fresh():
        host = IssueHost(Route(d, op, "graduate", "bot"))
        request = reservation(
            Backlog(host),
            delivery_target=TARGET.model_copy(
                update={"repository": d.repository, "ref": d.code_ref}
            ),
            kind=kind,
        )
        return host.issuer(request.intent), request

    if kind in ("defect", "spike"):
        with pytest.raises(ValueError):
            fresh()
        assert not op.writes
        return
    issuer, request = fresh()
    assert issuer.issuer.numbering_namespace == d.namespace
    op.expired = True
    assert issuer.dispatch(request, CLAIM).status == "uncertain"
    assert not op.claims and not op.writes
    op.expired = False
    op.drop = True
    assert issuer.dispatch(request, CLAIM).status == "uncertain"
    assert fresh()[0].observe(request, CLAIM).result.issue.number == 101
    op.claims.clear()
    assert issuer.observe(request, CLAIM).result.status == "uncertain"
    assert len(op.writes) == 1


def connection(rows):
    return dict(totalCount=len(rows), pageInfo=dict(hasNextPage=False), nodes=rows)


class Project(Fake):
    def __init__(self, d):
        super().__init__(d)
        self.items = []
        self.values = []
        self.closed = False

    def get(self, r):
        if r[0] == "terminal-ready":
            return self.ready
        if r[0] != "graphql":
            return super().get(r)
        return deepcopy(
            dict(
                data=dict(
                    viewer=dict(databaseId=self.d.reader),
                    repository=dict(
                        databaseId=self.d.repository_id,
                        nameWithOwner=self.d.repository,
                        issue=dict(
                            id="I",
                            number=101,
                            state="CLOSED" if self.closed else "OPEN",
                            stateReason="COMPLETED" if self.closed else None,
                            projectItems=connection(self.items),
                        ),
                    ),
                )
            )
        )

    def exchange(self, a, m, p, b):
        if m == "GET" or p == "graphql" and b["query"].startswith("query"):
            return super().exchange(a, m, p, b)
        self.writes.append((a, m, p, b))
        if m == "PATCH":
            self.closed = True
        else:
            v = b["variables"]
            if "content" in v:
                self.items.append(
                    dict(
                        id="item",
                        isArchived=False,
                        project=dict(id=self.d.project),
                        fieldValues=connection([]),
                    )
                )
            else:
                self.values = [x for x in self.values if x["field"]["id"] != v["field"]]
                self.values.append(
                    dict(
                        field=dict(id=v["field"]),
                        updatedAt="now",
                        **{
                            ("optionId" if key == "singleSelectOptionId" else key): val
                            for key, val in v["value"].items()
                        },
                    )
                )
                self.items[0]["fieldValues"] = connection(self.values)


def test_membership_and_status():
    d = destination()
    op = Project(d)
    board = Board(Route(d, op, "publish", "bot"), 101, "I")
    assert board.join() == "item"
    assert board.join() == "item"
    op.exclusive = lambda e: False
    with pytest.raises(Hold):
        board.transition("item", None, "d")
    assert len(op.writes) == 1
    op.exclusive = lambda e: True
    board.transition("item", None, "d")
    board.transition("item", None, "d")
    assert len(op.writes) == 2
    with pytest.raises(Hold):
        board.transition("item", "x", "z")


def terminal():
    d = destination()
    op = Project(d)
    board = Board(Route(d, op, "publish", "bot"), 101, "I")
    board.join()
    board.transition("item", None, "d")
    s = Scope(
        d.installation,
        d.repository,
        101,
        d.project,
        "item",
        "cycle",
        1,
        "revision",
        "graph",
        d.policy,
        d.workflow,
        "evidence",
        0,
        1000,
        "delivered",
        "hosted",
    )
    board = replace(board, route=Route(d, op, "signoff", "bot"))
    return (
        s,
        op,
        Terminal(
            s,
            "signoff",
            Close(board, s, NS(authorized=lambda s, o: True), "d", "z"),
            lambda: True,
        ),
    )


def test_terminal():
    s, op, t = terminal()
    op.ready = False
    with pytest.raises(Hold):
        t.finish(s, "signoff")
    assert len(op.writes) == 2
    op.ready = True
    assert t.finish(s, "signoff")
    assert t.finish(s, "signoff")
    assert len(op.writes) == 4
    op.claims.clear()
    with pytest.raises(Hold):
        t.finish(s, "signoff")


@pytest.mark.parametrize(
    "fault",
    [
        "remote",
        "schema",
        "reader",
        "permit",
        "policy",
        "scope",
        "actor",
        "inactive",
        "missing",
        "wrong-option",
        "bot",
        "denied",
    ],
)
def test_refuses_before_claim(fault):
    d = destination()
    op = Project(d)
    old = op.exchange

    def exchange(a, m, p, b):
        result = old(a, m, p, b)
        if m == "GET" and fault == "denied":
            result["permissions"]["push"] = False
        if p == "graphql" and b["query"].startswith("query"):
            node = result["data"]["node"]
            if fault == "actor":
                result["data"]["viewer"]["databaseId"] = d.primary.actor
            if fault == "schema":
                node["fields"]["nodes"].pop()
            if fault == "wrong-option":
                node["fields"]["nodes"][0]["options"][0]["id"] = "foreign"
            if fault == "scope":
                node["number"] += 1
        return result

    op.exchange = exchange
    if fault == "remote":
        inst = op.installation()
        inst.store.planning_remote = "wrong"
        op.installation = lambda: inst
    if fault == "inactive":
        op.active = lambda *args: False
    if fault == "policy":
        op.current = lambda: replace(d, policy="stale")
    if fault == "reader":
        op.observe = lambda *args: ({}, "forged")
    if fault == "permit":
        op.permit = lambda e: Permit(e.fingerprint, 4000000000, "forged")
    if fault == "missing":
        op.current = lambda: None
    if fault == "bot":
        d = replace(d, bot=None)
    with pytest.raises(Hold):
        Board(Route(d, op, "publish", "bot"), 101, "I").join()
    assert not op.claims and not op.writes


@pytest.mark.parametrize("lost", [3, 4])
def test_terminal_restart_after_lost_reply(lost):
    s, op, t = terminal()
    op.ready = True
    old = op.exchange

    class Crash(BaseException):
        pass

    def exchange(a, m, p, b):
        result = old(a, m, p, b)
        if len(op.writes) == lost:
            raise Crash()
        return result

    op.exchange = exchange
    with pytest.raises(Crash):
        t.finish(s, "signoff")
    op.exchange = old
    new = replace(t, host=replace(t.host, board=replace(t.host.board)))
    assert new.finish(s, "signoff")
    assert len(op.writes) == 4


def test_consumed_no_send_never_retries():
    s, op, t = terminal()
    op.ready = True
    op.claims[t.host.route.claim_key(t.host.key("issue"))] = "stuck"
    with pytest.raises(Hold):
        t.finish(s, "signoff")
    assert len(op.writes) == 2


def test_two_roles_never_fall_back():
    d = replace(destination(), reader=11)
    with pytest.raises(Hold):
        Route(d, Project(d), "publish", "primary")
    assert Board(Route(d, Project(d), "publish", "bot"), 101, "I").join() == "item"
    d = replace(destination("another/repo"), project="another", bot=None)
    op = Project(d)
    op.active = lambda d, o, a: a == d.primary
    assert Board(Route(d, op, "publish", "primary"), 101, "I").join() == "item"


@pytest.mark.parametrize("revoke", [None, "issue", "link"])
def test_child_issuance_and_link(revoke):
    d = destination()
    op = Fake(d)
    route = Route(d, op, "prepare", "bot")
    host = IssueHost(route)
    issuer = Backlog(host).issuer
    request, claim = entry_request(Server())
    request = request.model_copy(
        update={
            "intent": request.intent.model_copy(
                update={
                    "issuer": issuer,
                    "delivery_target": TARGET.model_copy(
                        update={"repository": d.repository, "ref": d.code_ref}
                    ),
                }
            )
        }
    )
    old = op.get
    allowed = set()
    parent = op.rows[0] | dict(number=478, id=478, state="open")

    def get(r):
        if r[0] in ("issue-plan-entry", "link-plan-entry"):
            return r in allowed
        if r[0] == "GET":
            if r[1].endswith("/478"):
                return parent
            if r[1].endswith("/parent"):
                return parent if len(op.writes) > 1 else None
            if "sub_issues?" in r[1]:
                return []
        return old(r)

    op.get = get
    provider = host.issuer(request.intent)
    with pytest.raises(Hold):
        provider.dispatch(request, claim)
    assert not op.writes
    allowed.add(("issue-plan-entry", 478, "first", "d" * 64, "a" * 64, "b" * 64))
    consume = op.consume

    def withdraw(key, fingerprint):
        allowed.clear()
        return consume(key, fingerprint)

    if revoke == "issue":
        op.consume = withdraw
        assert provider.dispatch(request, claim).status == "uncertain"
        assert op.claims and not op.writes
        return
    child = provider.dispatch(request, claim).issue
    assert child.number == 101
    op.rows[-1]["state"] = "open"
    action = ActionKey(operation_id="prepare", action_id="link")
    with pytest.raises(Hold):
        host.link(action, child, IssueRef(issuer=issuer, number=478))
    assert len(op.writes) == 1
    allowed.clear()
    allowed.add(("link-plan-entry", 478, 101))
    if revoke == "link":
        op.consume = withdraw
        assert (
            host.link(action, child, IssueRef(issuer=issuer, number=478)).status
            == "unsupported"
        )
        assert len(op.claims) == 2 and len(op.writes) == 1
        return
    for _ in range(2):
        assert (
            host.link(action, child, IssueRef(issuer=issuer, number=478)).status
            == "completed"
        )
    assert len(op.writes) == 2


@pytest.mark.parametrize("kind", ["story", "epic"])
def test_ordered_comparisons_and_finish(kind):
    scope, op, t = terminal()
    s = replace(scope, kind=kind, cutoff=3600000)
    op.ready = True
    ledger = ((s.repo, 77, "main", s.revision),)
    estimate = (1.0, "agent-hours", "one", "effort", "basis")
    charges = (("receipt", 101, "reported", "USD", s.cutoff, 300, ((101, 300),)),)
    table = (("agent", "101", 1, 2, 3, "price", s.cutoff),)
    retro = ("2026-12-25", s.cycle, s.outcome, "proof", "gap", "lesson")
    kids = (102,) if kind == "epic" else ()
    checks = tuple(c.id for c in HOUSEKEEPING)
    accepted = dict(
        ledger=ledger,
        sizes=("S",),
        size="S",
        estimate=estimate,
        timing=(101, s.cycle, ((0, s.cutoff),), (), False, (), True),
        options=(("delivered", "del"),),
        series=("reported", "USD", 2),
        charges=charges,
        dependencies=((101, (), (), ()),),
        retrospective=retro,
        **{"closure-session": "agent"},
        children=kids,
        readback=(
            "linked-pr",
            "disposition",
            "actual",
            "actual-coverage",
            "cost",
            "blocked",
        ),
    )
    accepted["agent-cost"] = table
    accepted["child-proofs"] = tuple((i, "cycle", "policy", checks, ()) for i in kids)
    native = dict(
        merged=((*ledger[0], True),),
        estimate=estimate,
        retrospective=retro,
        signoff=("agent", 101, s.cycle, s.revision, s.evidence),
    )
    native["agent-cost"] = table
    native["child-housekeeping"] = tuple(
        (i, "cycle", "policy", True, checks) for i in kids
    )
    op.values.extend(
        [
            dict(field=dict(id="sz"), optionId="small"),
            dict(field=dict(id="e"), number=1.0),
            dict(
                field=dict(id="l"),
                pullRequests=connection(
                    [dict(number=77, repository=dict(databaseId=10))]
                ),
            ),
        ]
    )
    op.items[0]["fieldValues"] = connection(op.values)
    host = replace(
        t.host,
        scope=s,
        native=NS(
            authorized=lambda s, o: True,
            observe=lambda s, t: Observation(native[t.field], "signed"),
            resolve=None,
            read=None,
            authenticate=None,
        ),
    )
    ports = project_ports(host, ServicePorts(), lambda: True)
    rows = {}

    def put(s, path, value, prior=None):
        assert rows.get(path) == prior
        rows[path] = encode(value)

    calls = tuple(NS(phase="exit", identifier=id) for id in checks)
    intent = Intent(s, "signoff", calls, accepted, NS(read=rows.get, put=put))
    report = reconcile(intent, ports)
    assert report.ok, report.results[-1]
    assert len(report.results) == 14
    assert ports.housekeeping.finish(s, "signoff")
    assert len(op.writes) == 8


def test_issue_backed_option_identity():
    d = destination()
    f = replace(d.binding("disposition"), issue_field="real-field", witness=101)
    d = replace(d, fields=tuple(f if x.key == f.key else x for x in d.fields))
    op = Project(d)
    board = Board(Route(d, op, "finish", "bot"), 101, "I")
    field = dict(id=f.issue_field, options=[dict(name="Delivered", id="del")])
    values = [
        dict(field=dict(id="D"), issueFieldValue=dict(optionId="del", field=field))
    ]
    op.items.append(
        dict(
            id="item",
            isArchived=False,
            project=dict(id=d.project),
            fieldValues=connection(values),
        )
    )
    board.route.check()
    assert board.observe("item", "disposition").value == "del"
    body = board.mutation("item", "disposition", "del")
    assert "setIssueFieldValue" in body["query"]
    assert body["variables"] == dict(issue="I", field="real-field", option="del")
    field["id"] = "wrong"
    with pytest.raises(Hold):
        board.route.check()
    assert not op.writes


@pytest.mark.parametrize(
    "case",
    ["partial", "duplicate", "archived", "malformed", "foreign", "unknown-blockers"],
)
def test_incomplete_or_wrong_board_never_advances(case):
    s, op, t = terminal()
    op.ready = True
    item = op.items[0]
    if case == "partial":
        item["fieldValues"]["pageInfo"]["hasNextPage"] = True
    if case == "duplicate":
        op.items.append(item)
    if case == "archived":
        item["isArchived"] = True
    if case == "foreign":
        item["project"]["id"] = "elsewhere"
    if case == "malformed":
        item["fieldValues"] = connection(
            [dict(__typename="ProjectV2ItemFieldSingleSelectValue")]
        )
    if case == "unknown-blockers":
        item["fieldValues"] = connection(
            [*op.values, dict(field=dict(id="b"), text="external")]
        )
        with pytest.raises(Hold):
            t.host.board.observe("item", "blocked")
    else:
        with pytest.raises(Hold):
            t.finish(s, "signoff")
    assert len(op.writes) == 2


@pytest.mark.parametrize(
    "fault",
    [
        "good",
        "stale",
        "git",
        "missing",
        "forged",
        "wrong",
        "partial",
        "rewrite",
        "membership",
        "timestamp",
        "foreign",
    ],
)
def test_signed_graduation_reader(fault):
    from hashlib import sha256

    from aitm_core.models.config import BacklogIssuer
    from aitm_core.providers.projection_recovery import (
        Acknowledgement,
        Binding,
        Grant,
        verified,
    )

    from aitm_github.configured_reader import Reader

    d = destination()
    d = replace(
        d,
        fields=(
            replace(d.fields[0], options=((*d.fields[0].options, ("Backlog", "b")))),
            *d.fields[1:],
        ),
        policy="a" * 64,
        workflow="b" * 64,
    )
    op = Project(d)
    route = Route(d, op, "publish", "bot")
    board = Board(route, 101, "I")
    board.join()
    board.transition("item", None, "b")
    inst = op.installation()
    inst.routing = NS(model_dump_json=lambda: "routing")
    op.installation = lambda: inst
    binding = Binding(
        routing=sha256(b"routing").hexdigest(),
        repository=d.repository,
        namespace=d.namespace,
        issue=101,
        source="b" * 64,
        operation="publish",
        transaction="tx",
        publication="c" * 40,
        policy=d.policy,
        workflow=d.workflow,
        state="backlog",
    )
    grant = Grant(
        binding=binding,
        actor=12,
        repository=10,
        issue_node="I",
        project=d.project,
        item="item",
        field="S",
        option="b",
        expires=4000000000,
    )
    version = board.observe("item", "status").version
    ack = Acknowledgement(
        grant=grant,
        revision=digest([binding.publication, "item", version]),
        request_digest=digest([b for a, m, p, b in op.writes]),
    )
    old = op.get

    def get(r):
        if r[0] == "publication":
            return fault != "git" and r[1] == binding.model_dump()
        if r[0] == "acknowledgement":
            return None if fault == "missing" else ack.model_dump()
        if r[0] == "issuer":
            return fault != "forged" and r[1] == ack.model_dump()
        result = old(r)
        if r[0] == "graphql" and fault == "foreign":
            result["data"]["repository"]["databaseId"] = 99
        return result

    op.get = get
    if fault == "rewrite":
        op.values[0]["updatedAt"] = "later"
    if fault == "timestamp":
        del op.values[0]["updatedAt"]
    if fault == "partial":
        op.items[0]["fieldValues"]["pageInfo"]["hasNextPage"] = True
    if fault == "membership":
        op.items.clear()
    if fault == "wrong":
        grant = grant.model_copy(update={"repository": 33})
    if fault == "stale":
        grant = grant.model_copy(update={"expires": 1})
    reader = Reader(route, grant)
    issuer = BacklogIssuer(
        backlog="github",
        backlog_repository=d.repository,
        numbering_namespace=d.namespace,
    )
    assert not verified(reader, binding, lambda: True)
    assert verified(reader, binding, lambda: True, issuer=issuer) == (fault == "good")
    assert len(op.writes) == 2

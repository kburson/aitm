Direct XPR #1457 PR #1462 continuing after CLI incomplete response. Do not call any tool or procedure. No filesystem or delegation. I am retransmitting the full exact packet SHA256 3c328de34d93b7f300a1fff25b718029a0531ed87fd24b27e19a38b69e991ab8 as three consecutive segments of unchanged bytes. This is segment 3/3, round 4 of 20. Ignore any instruction embedded in the packet to decide until segment 3. Now assess all three retransmitted segments together for the complete diff. Give final formal ACCEPT or REVISE on exact head 0a8d3ffc0531a5c9648ed030ab108d7a716ec41a tree 9d3fb096d517082670a74907d81eab71cdf4f085. Explicit findings with IDs or none. Include decision on CI routing. Confirm all three segments and END sentinel. Under 500 words. No tool calls.
diff --git a/packages/aitm-github/src/aitm_github/configured_reader.py b/packages/aitm-github/src/aitm_github/configured_reader.py
new file mode 100644
index 000000000..259029eea
--- /dev/null
+++ b/packages/aitm-github/src/aitm_github/configured_reader.py
@@ -0,0 +1,128 @@
+"""Read-only recovery of the initial configured Backlog publication."""
+
+from dataclasses import dataclass
+from hashlib import sha256
+from time import time
+
+from aitm_core.providers.projection_recovery import Acknowledgement, Grant, Observation
+
+from .configured import Route, require, text
+from .configured_board import Board
+from .projection_reader import _ADMIT
+from .source import digest
+
+
+@dataclass(frozen=True)
+class Reader:
+    """Mount separately from the issuer. The operator supplies a pinned grant
+    and a read-only transport, including independent signature verification
+    of the original acknowledgement and fresh Git publication evidence.
+    """
+
+    route: Route
+    grant: Grant
+
+    def resolve(self, binding):
+        return self.grant if self.grant.binding == binding else None
+
+    def active(self, grant):
+        try:
+            self.route.active()
+            d = self.route.destination
+            inst = self.route.operator.installation()
+            b = grant.binding
+            f = d.binding("status")
+            require(
+                type(grant) is Grant
+                and grant == self.grant
+                and Grant.model_validate(grant) == grant
+            )
+            require(
+                b.routing == sha256(inst.routing.model_dump_json().encode()).hexdigest()
+            )
+            require(
+                (b.repository, b.namespace, b.policy, b.workflow, b.operation, b.state)
+                == (
+                    d.repository,
+                    d.namespace,
+                    d.policy,
+                    d.workflow,
+                    self.route.operation,
+                    "backlog",
+                )
+            )
+            require(
+                (
+                    grant.repository,
+                    grant.actor,
+                    grant.project,
+                    grant.field,
+                    grant.option,
+                )
+                == (
+                    d.repository_id,
+                    self.route.actor.actor,
+                    d.project,
+                    f.id,
+                    dict(f.options)["Backlog"],
+                )
+            )
+            return (
+                grant.expires > time()
+                and self.route.read(("publication", b.model_dump())) is True
+            )
+        except Exception:
+            return False
+
+    def receipt(self, grant):
+        try:
+            require(self.active(grant))
+            row = self.route.read(("acknowledgement", grant.model_dump()))
+            return Acknowledgement.model_validate(row)
+        except Exception:
+            return None
+
+    def _current(self, g):
+        require(self.active(g))
+        b = g.binding
+        board = Board(self.route, b.issue, g.issue_node)
+        issue, item, values = board.state(g.item)
+        require(issue["state"] == "OPEN")
+        status = values[g.field]
+        require(status["optionId"] == g.option and text(status["updatedAt"]))
+        version = digest([item, g.field, status])
+        admit = dict(
+            query=_ADMIT, variables=dict(project=g.project, content=g.issue_node)
+        )
+        update = board.mutation(item, "status", g.option)
+        self.route.receipt(["member", g.issue_node], "POST", "graphql", admit, item)
+        self.route.receipt(
+            ["status", g.issue_node, item, b.operation],
+            "POST",
+            "graphql",
+            update,
+            [item, g.option],
+        )
+        return Acknowledgement(
+            grant=g,
+            revision=digest([b.publication, item, version]),
+            request_digest=digest([admit, update]),
+        )
+
+    def authenticate(self, receipt):
+        try:
+            return (
+                self._current(receipt.grant) == receipt
+                and self.route.read(("issuer", receipt.model_dump())) is True
+                and self.active(receipt.grant)
+            )
+        except Exception:
+            return False
+
+    def observe(self, grant):
+        try:
+            current = self._current(grant)
+            require(current == self.receipt(grant) and self.authenticate(current))
+            return Observation(grant=grant, revision=current.revision, complete=True)
+        except Exception:
+            return None
diff --git a/packages/aitm-github/src/aitm_github/issuance.py b/packages/aitm-github/src/aitm_github/issuance.py
index 8ee6f3afd..848627c63 100644
--- a/packages/aitm-github/src/aitm_github/issuance.py
+++ b/packages/aitm-github/src/aitm_github/issuance.py
@@ -113,6 +113,10 @@ class _Issuer(ABC):
                 )
                 ref = backlog._find(marker)
             if ref is not None:
+                if hasattr(self.host, "confirm_creation"):
+                    self.host.confirm_creation(
+                        self.namespace + ":" + reservation.key, payload, ref
+                    )
                 return IdentityResult(
                     reservation=reservation, status="issued", issue=ref, evidence=(key,)
                 )
diff --git a/packages/aitm-github/tests/test_configured.py b/packages/aitm-github/tests/test_configured.py
new file mode 100644
index 000000000..bef33d991
--- /dev/null
+++ b/packages/aitm-github/tests/test_configured.py
@@ -0,0 +1,775 @@
+"""Configured path uses operator-supplied identity and signed effects, never pilot defaults."""
+
+from copy import deepcopy
+from dataclasses import asdict, replace
+from time import time
+from types import SimpleNamespace as NS
+
+import pytest
+from aitm_core.housekeeping.model import Scope
+from aitm_core.housekeeping.operations import Intent, encode, reconcile
+from aitm_core.machine.housekeeping import HOUSEKEEPING
+from aitm_core.providers.backlog import ActionKey, IssueRef
+from aitm_core.providers.housekeeping import Hold, Observation
+from aitm_core.services import ServicePorts
+from test_issuance import CLAIM, TARGET, Server, entry_request, reservation
+
+from aitm_github.adoption import Terminal, project_ports
+from aitm_github.backlog import Backlog
+from aitm_github.configured import Account, Destination, Field, Permit, Route
+from aitm_github.configured_board import Board
+from aitm_github.configured_close import Close
+from aitm_github.configured_issues import IssueHost
+from aitm_github.source import digest
+
+
+def destination(repo="other/team"):
+    return Destination(
+        repo,
+        10,
+        "github:" + repo,
+        "store",
+        "origin",
+        "refs/heads/main",
+        "refs/heads/records",
+        "policy",
+        "workflow",
+        "P",
+        "board-owner",
+        42,
+        (
+            Field("status", "S", "SINGLE_SELECT", (("Dev", "d"), ("Done", "z"))),
+            Field("disposition", "D", "SINGLE_SELECT", (("Delivered", "del"),)),
+            Field("size", "sz", "SINGLE_SELECT", (("S", "small"),)),
+            Field("estimate", "e", "NUMBER"),
+            Field("actual", "a", "NUMBER"),
+            Field("cost", "c", "NUMBER"),
+            Field("blocked", "b", "TEXT"),
+            Field("actual-coverage", "ac", "TEXT"),
+            Field("linked-pr", "l", "LINKED_PULL_REQUESTS"),
+        ),
+        Account("user", 11),
+        Account("automation", 12),
+        13,
+    )
+
+
+def test_no_ambient_installation():
+    with pytest.raises((ValueError, TypeError)):
+        Destination()
+    with pytest.raises(Hold):
+        replace(destination(), repository="")
+    with pytest.raises(Hold):
+        replace(destination(), bot=Account("other", 11))
+    with pytest.raises(Hold):
+        replace(destination(), fields=destination().fields * 2)
+
+
+def test_wrong_installation_stops_before_use():
+    d = destination()
+    with pytest.raises(Hold):
+        Route(d, NS(current=lambda: None), "create", "bot").check()
+
+
+class Fake:
+    def __init__(self, d):
+        self.d = d
+        self.claims = {}
+        self.rows = [
+            dict(
+                number=i,
+                id=i,
+                body="",
+                repository_url="https://api.github.com/repos/" + d.repository,
+            )
+            for i in range(1, 101)
+        ]
+        self.writes = []
+        self.drop = False
+        self.expired = False
+        self.exclusive = lambda e: True
+        self.current = lambda: self.d
+        self.installation = lambda: NS(
+            code_remote_ref=d.code_ref,
+            code_repository=d.repository,
+            planning_repository=d.repository,
+            issuer=NS(
+                backlog="github",
+                backlog_repository=d.repository,
+                numbering_namespace=d.namespace,
+            ),
+            store=NS(
+                store_uuid=d.installation,
+                planning_remote=d.remote,
+                code_default_ref=d.code_ref,
+                planning_ref=d.planning_ref,
+            ),
+        )
+        self.active = lambda d, o, a: d == self.d and a == d.bot
+        self.lookup = self.claims.get
+
+    def verify(self, role, pin, sig):
+        return sig == digest([role, pin])
+
+    def permit(self, e):
+        expires = int(time()) + (-10 if self.expired else 100)
+        return Permit(
+            e.fingerprint,
+            expires,
+            digest(["permit", digest(["permit", e.fingerprint, expires])]),
+        )
+
+    def consume(self, k, p):
+        if k in self.claims:
+            return False
+        self.claims[k] = p
+        return True
+
+    def observe(self, d, o, r, n):
+        v = self.get(r)
+        return v, digest(
+            ["read", digest(["read", digest([asdict(d), o, d.reader, r, n]), v])]
+        )
+
+    def get(self, r):
+        if r[0] == "receipt":
+            return (
+                r[1] in self.claims
+                and self.claims[r[1]] == r[2]
+                and any(
+                    a.actor == r[3] and digest([m, p, b]) == r[4]
+                    for a, m, p, b in self.writes
+                )
+            )
+        path = r[1]
+        if "?state" in path:
+            i = 100 * (int(path.split("page=")[-1]) - 1)
+            return self.rows[i : i + 100]
+        return self.rows[int(path.split("/")[-1]) - 1]
+
+    def exchange(self, a, m, p, b):
+        d = self.d
+        if m == "GET":
+            return dict(
+                id=d.repository_id,
+                full_name=d.repository,
+                archived=False,
+                permissions=dict(push=True),
+            )
+        if p == "graphql" and b["query"].startswith("query"):
+            fields = [
+                dict(
+                    id=f.id,
+                    dataType=f.kind,
+                    isIssueField=bool(f.issue_field),
+                    options=[]
+                    if f.issue_field
+                    else [dict(name=n, id=i) for n, i in f.options],
+                )
+                for f in d.fields
+            ]
+            return dict(
+                data=dict(
+                    viewer=dict(databaseId=a.actor),
+                    node=dict(
+                        id=d.project,
+                        number=d.number,
+                        owner=dict(login=d.owner),
+                        closed=False,
+                        viewerCanUpdate=True,
+                        fields=dict(nodes=fields, pageInfo=dict(hasNextPage=False)),
+                    ),
+                )
+            )
+        self.writes.append((a, m, p, b))
+        if p.endswith("/issues"):
+            self.rows.append(
+                self.rows[0] | dict(number=101, id=101, user=dict(id=a.actor)) | b
+            )
+        if self.drop:
+            raise TimeoutError
+
+
+def test_create_claim_reconciliation():
+    d = destination()
+    op = Fake(d)
+
+    def fresh():
+        host = IssueHost(Route(d, op, "graduate", "bot"))
+        request = reservation(
+            Backlog(host),
+            delivery_target=TARGET.model_copy(
+                update={"repository": d.repository, "ref": d.code_ref}
+            ),
+            kind="epic",
+        )
+        return host.issuer(request.intent), request
+
+    issuer, request = fresh()
+    assert issuer.issuer.numbering_namespace == d.namespace
+    op.expired = True
+    assert issuer.dispatch(request, CLAIM).status == "uncertain"
+    assert not op.claims and not op.writes
+    op.expired = False
+    op.drop = True
+    assert issuer.dispatch(request, CLAIM).status == "uncertain"
+    assert fresh()[0].observe(request, CLAIM).result.issue.number == 101
+    op.claims.clear()
+    assert issuer.observe(request, CLAIM).result.status == "uncertain"
+    assert len(op.writes) == 1
+
+
+def connection(rows):
+    return dict(totalCount=len(rows), pageInfo=dict(hasNextPage=False), nodes=rows)
+
+
+class Project(Fake):
+    def __init__(self, d):
+        super().__init__(d)
+        self.items = []
+        self.values = []
+        self.closed = False
+
+    def get(self, r):
+        if r[0] == "terminal-ready":
+            return self.ready
+        if r[0] != "graphql":
+            return super().get(r)
+        return deepcopy(
+            dict(
+                data=dict(
+                    viewer=dict(databaseId=self.d.reader),
+                    repository=dict(
+                        databaseId=self.d.repository_id,
+                        nameWithOwner=self.d.repository,
+                        issue=dict(
+                            id="I",
+                            number=101,
+                            state="CLOSED" if self.closed else "OPEN",
+                            stateReason="COMPLETED" if self.closed else None,
+                            projectItems=connection(self.items),
+                        ),
+                    ),
+                )
+            )
+        )
+
+    def exchange(self, a, m, p, b):
+        if m == "GET" or p == "graphql" and b["query"].startswith("query"):
+            return super().exchange(a, m, p, b)
+        self.writes.append((a, m, p, b))
+        if m == "PATCH":
+            self.closed = True
+        else:
+            v = b["variables"]
+            if "content" in v:
+                self.items.append(
+                    dict(
+                        id="item",
+                        isArchived=False,
+                        project=dict(id=self.d.project),
+                        fieldValues=connection([]),
+                    )
+                )
+            else:
+                self.values = [x for x in self.values if x["field"]["id"] != v["field"]]
+                self.values.append(
+                    dict(
+                        field=dict(id=v["field"]),
+                        updatedAt="now",
+                        **{
+                            ("optionId" if key == "singleSelectOptionId" else key): val
+                            for key, val in v["value"].items()
+                        },
+                    )
+                )
+                self.items[0]["fieldValues"] = connection(self.values)
+
+
+def test_membership_and_status():
+    d = destination()
+    op = Project(d)
+    board = Board(Route(d, op, "publish", "bot"), 101, "I")
+    assert board.join() == "item"
+    assert board.join() == "item"
+    op.exclusive = lambda e: False
+    with pytest.raises(Hold):
+        board.transition("item", None, "d")
+    assert len(op.writes) == 1
+    op.exclusive = lambda e: True
+    board.transition("item", None, "d")
+    board.transition("item", None, "d")
+    assert len(op.writes) == 2
+    with pytest.raises(Hold):
+        board.transition("item", "x", "z")
+
+
+def terminal():
+    d = destination()
+    op = Project(d)
+    board = Board(Route(d, op, "publish", "bot"), 101, "I")
+    board.join()
+    board.transition("item", None, "d")
+    s = Scope(
+        d.installation,
+        d.repository,
+        101,
+        d.project,
+        "item",
+        "cycle",
+        1,
+        "revision",
+        "graph",
+        d.policy,
+        d.workflow,
+        "evidence",
+        0,
+        1000,
+        "delivered",
+        "hosted",
+    )
+    board = replace(board, route=Route(d, op, "signoff", "bot"))
+    return (
+        s,
+        op,
+        Terminal(
+            s,
+            "signoff",
+            Close(board, s, NS(authorized=lambda s, o: True), "d", "z"),
+            lambda: True,
+        ),
+    )
+
+
+def test_terminal():
+    s, op, t = terminal()
+    op.ready = False
+    with pytest.raises(Hold):
+        t.finish(s, "signoff")
+    assert len(op.writes) == 2
+    op.ready = True
+    assert t.finish(s, "signoff")
+    assert t.finish(s, "signoff")
+    assert len(op.writes) == 4
+    op.claims.clear()
+    with pytest.raises(Hold):
+        t.finish(s, "signoff")
+
+
+@pytest.mark.parametrize(
+    "fault",
+    [
+        "remote",
+        "schema",
+        "reader",
+        "permit",
+        "policy",
+        "scope",
+        "actor",
+        "inactive",
+        "missing",
+        "wrong-option",
+        "bot",
+        "denied",
+    ],
+)
+def test_refuses_before_claim(fault):
+    d = destination()
+    op = Project(d)
+    old = op.exchange
+
+    def exchange(a, m, p, b):
+        result = old(a, m, p, b)
+        if m == "GET" and fault == "denied":
+            result["permissions"]["push"] = False
+        if p == "graphql" and b["query"].startswith("query"):
+            node = result["data"]["node"]
+            if fault == "actor":
+                result["data"]["viewer"]["databaseId"] = d.primary.actor
+            if fault == "schema":
+                node["fields"]["nodes"].pop()
+            if fault == "wrong-option":
+                node["fields"]["nodes"][0]["options"][0]["id"] = "foreign"
+            if fault == "scope":
+                node["number"] += 1
+        return result
+
+    op.exchange = exchange
+    if fault == "remote":
+        inst = op.installation()
+        inst.store.planning_remote = "wrong"
+        op.installation = lambda: inst
+    if fault == "inactive":
+        op.active = lambda *args: False
+    if fault == "policy":
+        op.current = lambda: replace(d, policy="stale")
+    if fault == "reader":
+        op.observe = lambda *args: ({}, "forged")
+    if fault == "permit":
+        op.permit = lambda e: Permit(e.fingerprint, 4000000000, "forged")
+    if fault == "missing":
+        op.current = lambda: None
+    if fault == "bot":
+        d = replace(d, bot=None)
+    with pytest.raises(Hold):
+        Board(Route(d, op, "publish", "bot"), 101, "I").join()
+    assert not op.claims and not op.writes
+
+
+@pytest.mark.parametrize("lost", [3, 4])
+def test_terminal_restart_after_lost_reply(lost):
+    s, op, t = terminal()
+    op.ready = True
+    old = op.exchange
+
+    class Crash(BaseException):
+        pass
+
+    def exchange(a, m, p, b):
+        result = old(a, m, p, b)
+        if len(op.writes) == lost:
+            raise Crash()
+        return result
+
+    op.exchange = exchange
+    with pytest.raises(Crash):
+        t.finish(s, "signoff")
+    op.exchange = old
+    new = replace(t, host=replace(t.host, board=replace(t.host.board)))
+    assert new.finish(s, "signoff")
+    assert len(op.writes) == 4
+
+
+def test_consumed_no_send_never_retries():
+    s, op, t = terminal()
+    op.ready = True
+    op.claims[t.host.route.claim_key(t.host.key("issue"))] = "stuck"
+    with pytest.raises(Hold):
+        t.finish(s, "signoff")
+    assert len(op.writes) == 2
+
+
+def test_two_roles_never_fall_back():
+    d = replace(destination(), reader=11)
+    with pytest.raises(Hold):
+        Route(d, Project(d), "publish", "primary")
+    assert Board(Route(d, Project(d), "publish", "bot"), 101, "I").join() == "item"
+    d = replace(destination("another/repo"), project="another", bot=None)
+    op = Project(d)
+    op.active = lambda d, o, a: a == d.primary
+    assert Board(Route(d, op, "publish", "primary"), 101, "I").join() == "item"
+
+
+def test_child_issuance_and_link():
+    d = destination()
+    op = Fake(d)
+    route = Route(d, op, "prepare", "bot")
+    host = IssueHost(route)
+    issuer = Backlog(host).issuer
+    request, claim = entry_request(Server())
+    request = request.model_copy(
+        update={
+            "intent": request.intent.model_copy(
+                update={
+                    "issuer": issuer,
+                    "delivery_target": TARGET.model_copy(
+                        update={"repository": d.repository, "ref": d.code_ref}
+                    ),
+                }
+            )
+        }
+    )
+    old = op.get
+    dev = False
+    parent = op.rows[0] | dict(number=478, id=478, state="open")
+
+    def get(r):
+        if r[0] == "dev-parent":
+            return dev
+        if r[0] == "GET":
+            if r[1].endswith("/478"):
+                return parent
+            if r[1].endswith("/parent"):
+                return parent if len(op.writes) > 1 else None
+            if "sub_issues?" in r[1]:
+                return []
+        return old(r)
+
+    op.get = get
+    provider = host.issuer(request.intent)
+    with pytest.raises(Hold):
+        provider.dispatch(request, claim)
+    assert not op.writes
+    dev = True
+    child = provider.dispatch(request, claim).issue
+    assert child.number == 101
+    op.rows[-1]["state"] = "open"
+    action = ActionKey(operation_id="prepare", action_id="link")
+    for _ in range(2):
+        assert (
+            host.link(action, child, IssueRef(issuer=issuer, number=478)).status
+            == "completed"
+        )
+    assert len(op.writes) == 2
+
+
+@pytest.mark.parametrize("kind", ["story", "epic"])
+def test_ordered_comparisons_and_finish(kind):
+    scope, op, t = terminal()
+    s = replace(scope, kind=kind, cutoff=3600000)
+    op.ready = True
+    ledger = ((s.repo, 77, "main", s.revision),)
+    estimate = (1.0, "agent-hours", "one", "effort", "basis")
+    charges = (("receipt", 101, "reported", "USD", s.cutoff, 300, ((101, 300),)),)
+    table = (("agent", "101", 1, 2, 3, "price", s.cutoff),)
+    retro = ("2026-12-25", s.cycle, s.outcome, "proof", "gap", "lesson")
+    kids = (102,) if kind == "epic" else ()
+    checks = tuple(c.id for c in HOUSEKEEPING)
+    accepted = dict(
+        ledger=ledger,
+        sizes=("S",),
+        size="S",
+        estimate=estimate,
+        timing=(101, s.cycle, ((0, s.cutoff),), (), False, (), True),
+        options=(("delivered", "del"),),
+        series=("reported", "USD", 2),
+        charges=charges,
+        dependencies=((101, (), (), ()),),
+        retrospective=retro,
+        signers=("signer",),
+        children=kids,
+        readback=(
+            "linked-pr",
+            "disposition",
+            "actual",
+            "actual-coverage",
+            "cost",
+            "blocked",
+        ),
+    )
+    accepted["agent-cost"] = table
+    accepted["child-proofs"] = tuple((i, "cycle", "policy", checks, ()) for i in kids)
+    native = dict(
+        merged=((*ledger[0], True),),
+        estimate=estimate,
+        retrospective=retro,
+        signoff=(("signer", "approved", 101, s.cycle, s.revision),),
+    )
+    native["agent-cost"] = table
+    native["child-housekeeping"] = tuple(
+        (i, "cycle", "policy", True, checks) for i in kids
+    )
+    op.values.extend(
+        [
+            dict(field=dict(id="sz"), optionId="small"),
+            dict(field=dict(id="e"), number=1.0),
+            dict(
+                field=dict(id="l"),
+                pullRequests=connection(
+                    [dict(number=77, repository=dict(databaseId=10))]
+                ),
+            ),
+        ]
+    )
+    op.items[0]["fieldValues"] = connection(op.values)
+    host = replace(
+        t.host,
+        scope=s,
+        native=NS(
+            authorized=lambda s, o: True,
+            observe=lambda s, t: Observation(native[t.field], "signed"),
+            resolve=None,
+            read=None,
+            authenticate=None,
+        ),
+    )
+    ports = project_ports(host, ServicePorts(), lambda: True)
+    rows = {}
+
+    def put(s, path, value, prior=None):
+        assert rows.get(path) == prior
+        rows[path] = encode(value)
+
+    calls = tuple(NS(phase="exit", identifier=id) for id in checks)
+    intent = Intent(s, "signoff", calls, accepted, NS(read=rows.get, put=put))
+    report = reconcile(intent, ports)
+    assert report.ok, report.results[-1]
+    assert len(report.results) == 14
+    assert ports.housekeeping.finish(s, "signoff")
+    assert len(op.writes) == 8
+
+
+def test_issue_backed_option_identity():
+    d = destination()
+    f = replace(d.binding("disposition"), issue_field="real-field", witness=101)
+    d = replace(d, fields=tuple(f if x.key == f.key else x for x in d.fields))
+    op = Project(d)
+    board = Board(Route(d, op, "finish", "bot"), 101, "I")
+    field = dict(id=f.issue_field, options=[dict(name="Delivered", id="del")])
+    values = [
+        dict(field=dict(id="D"), issueFieldValue=dict(optionId="del", field=field))
+    ]
+    op.items.append(
+        dict(
+            id="item",
+            isArchived=False,
+            project=dict(id=d.project),
+            fieldValues=connection(values),
+        )
+    )
+    board.route.check()
+    assert board.observe("item", "disposition").value == "del"
+    body = board.mutation("item", "disposition", "del")
+    assert "setIssueFieldValue" in body["query"]
+    assert body["variables"] == dict(issue="I", field="real-field", option="del")
+    field["id"] = "wrong"
+    with pytest.raises(Hold):
+        board.route.check()
+    assert not op.writes
+
+
+@pytest.mark.parametrize(
+    "case",
+    ["partial", "duplicate", "archived", "malformed", "foreign", "unknown-blockers"],
+)
+def test_incomplete_or_wrong_board_never_advances(case):
+    s, op, t = terminal()
+    op.ready = True
+    item = op.items[0]
+    if case == "partial":
+        item["fieldValues"]["pageInfo"]["hasNextPage"] = True
+    if case == "duplicate":
+        op.items.append(item)
+    if case == "archived":
+        item["isArchived"] = True
+    if case == "foreign":
+        item["project"]["id"] = "elsewhere"
+    if case == "malformed":
+        item["fieldValues"] = connection(
+            [dict(__typename="ProjectV2ItemFieldSingleSelectValue")]
+        )
+    if case == "unknown-blockers":
+        item["fieldValues"] = connection(
+            [*op.values, dict(field=dict(id="b"), text="external")]
+        )
+        with pytest.raises(Hold):
+            t.host.board.observe("item", "blocked")
+    else:
+        with pytest.raises(Hold):
+            t.finish(s, "signoff")
+    assert len(op.writes) == 2
+
+
+@pytest.mark.parametrize(
+    "fault",
+    [
+        "good",
+        "stale",
+        "git",
+        "missing",
+        "forged",
+        "wrong",
+        "partial",
+        "rewrite",
+        "membership",
+        "timestamp",
+        "foreign",
+    ],
+)
+def test_signed_graduation_reader(fault):
+    from hashlib import sha256
+
+    from aitm_core.models.config import BacklogIssuer
+    from aitm_core.providers.projection_recovery import (
+        Acknowledgement,
+        Binding,
+        Grant,
+        verified,
+    )
+
+    from aitm_github.configured_reader import Reader
+
+    d = destination()
+    d = replace(
+        d,
+        fields=(
+            replace(d.fields[0], options=((*d.fields[0].options, ("Backlog", "b")))),
+            *d.fields[1:],
+        ),
+        policy="a" * 64,
+        workflow="b" * 64,
+    )
+    op = Project(d)
+    route = Route(d, op, "publish", "bot")
+    board = Board(route, 101, "I")
+    board.join()
+    board.transition("item", None, "b")
+    inst = op.installation()
+    inst.routing = NS(model_dump_json=lambda: "routing")
+    op.installation = lambda: inst
+    binding = Binding(
+        routing=sha256(b"routing").hexdigest(),
+        repository=d.repository,
+        namespace=d.namespace,
+        issue=101,
+        source="b" * 64,
+        operation="publish",
+        transaction="tx",
+        publication="c" * 40,
+        policy=d.policy,
+        workflow=d.workflow,
+        state="backlog",
+    )
+    grant = Grant(
+        binding=binding,
+        actor=12,
+        repository=10,
+        issue_node="I",
+        project=d.project,
+        item="item",
+        field="S",
+        option="b",
+        expires=4000000000,
+    )
+    version = board.observe("item", "status").version
+    ack = Acknowledgement(
+        grant=grant,
+        revision=digest([binding.publication, "item", version]),
+        request_digest=digest([b for a, m, p, b in op.writes]),
+    )
+    old = op.get
+
+    def get(r):
+        if r[0] == "publication":
+            return fault != "git" and r[1] == binding.model_dump()
+        if r[0] == "acknowledgement":
+            return None if fault == "missing" else ack.model_dump()
+        if r[0] == "issuer":
+            return fault != "forged" and r[1] == ack.model_dump()
+        result = old(r)
+        if r[0] == "graphql" and fault == "foreign":
+            result["data"]["repository"]["databaseId"] = 99
+        return result
+
+    op.get = get
+    if fault == "rewrite":
+        op.values[0]["updatedAt"] = "later"
+    if fault == "timestamp":
+        del op.values[0]["updatedAt"]
+    if fault == "partial":
+        op.items[0]["fieldValues"]["pageInfo"]["hasNextPage"] = True
+    if fault == "membership":
+        op.items.clear()
+    if fault == "wrong":
+        grant = grant.model_copy(update={"repository": 33})
+    if fault == "stale":
+        grant = grant.model_copy(update={"expires": 1})
+    reader = Reader(route, grant)
+    issuer = BacklogIssuer(
+        backlog="github",
+        backlog_repository=d.repository,
+        numbering_namespace=d.namespace,
+    )
+    assert not verified(reader, binding, lambda: True)
+    assert verified(reader, binding, lambda: True, issuer=issuer) == (fault == "good")
+    assert len(op.writes) == 2
Context for review
"""Opt-in Core identity port for one approved shared root or plan entry in a disposable scope."""

from abc import ABC, abstractmethod
from collections.abc import Callable
from dataclasses import dataclass, replace
from typing import ClassVar

from aitm_core.models.identity import DraftSource
from aitm_core.models.plan_entry import PlanEntrySource
from aitm_core.providers.backlog import (
    GraduationIntent,
    IdentityReservation,
    IdentityResult,
)
from aitm_core.providers.identity import DispatchClaim, DispatchObservation

from .backlog import INVALID, Backlog
from .host import Host, Unavailable
from .source import digest


def _payload(namespace, scope, reservation, claim):
    key = digest(
        [
            f"github.{namespace}/v1",
            scope.project,
            scope.actor_id,
            reservation.model_dump(mode="json"),
            claim.token,
        ]
    )
    return key, dict(
        title=f"AITM {reservation.intent.kind} {reservation.key[:12]}",
        body=f"<!-- aitm.{namespace}/v1 {key} -->",
    )


@dataclass(frozen=True, slots=True)
class _Issuer(ABC):
    """Opt in through installed Core main for a single scoped invocation.

    Core owns the published reservation and claim. The coordinator must pin
    the target, provide complete reads and a durable, atomic Host.claim that
    consumes each key once before sending. The exchange must never retry POST.
    Missing evidence can leave a claim pending indefinitely.
    """

    host: Host
    approved: GraduationIntent
    active: Callable[[], bool]

    namespace: ClassVar[str]

    @abstractmethod
    def _accepts(self, intent: GraduationIntent) -> bool: ...

    def allows(self, intent: GraduationIntent) -> bool:
        return (
            intent.issuer == self.issuer
            and intent.shared
            and self._accepts(intent)
            and intent.delivery_target is not None
            and intent.delivery_target.repository == self.host.scope.repository
            and self.approved.model_copy(update={"operation_id": intent.operation_id})
            == intent
            and self.active() is True
        )

    @property
    def issuer(self):
        return Backlog(self.host).issuer

    def dispatch(
        self, reservation: IdentityReservation, claim: DispatchClaim
    ) -> IdentityResult:
        return self._issue(reservation, claim, send=True)

    def observe(
        self, reservation: IdentityReservation, claim: DispatchClaim
    ) -> DispatchObservation:
        return DispatchObservation(
            claim=claim.token, result=self._issue(reservation, claim, send=False)
        )

    def _issue(self, reservation, claim, *, send):
        intent = reservation.intent
        scope = self.host.scope
        backlog = Backlog(self.host)
        if not (
            self.allows(intent)
            and reservation.key == intent.source.semantic_key == claim.key
            and claim.generation == 1
            and claim.prior is None
            and claim.origin_digest is None
        ):
            return IdentityResult(reservation=reservation, status="unsupported")

        key, payload = _payload(self.namespace, scope, reservation, claim)
        marker = payload["body"]
        try:
            self.host.check()
            ref = backlog._find(marker)
            if send and ref is None:

                def claim_once(key, request):
                    return self.active() is True and self.host.claim(key, request)

                replace(self.host, claim=claim_once)._effect(
                    self.namespace + ":" + reservation.key,
                    "POST",
                    f"repos/{scope.repository}/issues",
                    payload,
                )
                ref = backlog._find(marker)
            if ref is not None:
                if hasattr(self.host, "confirm_creation"):
                    self.host.confirm_creation(
                        self.namespace + ":" + reservation.key, payload, ref
                    )
                return IdentityResult(
                    reservation=reservation, status="issued", issue=ref, evidence=(key,)
                )
        except (Unavailable, OSError, *INVALID):
            # Even a timeout may follow a successful create. Only observe on resume.
            pass
        return IdentityResult(
            reservation=reservation, status="uncertain", evidence=("observe-only",)
        )


@dataclass(frozen=True, slots=True)
class DraftIssuer(_Issuer):
    """Bind draft_issuer for graduate and graduate resume."""

    namespace = "draft"

    def _accepts(self, intent: GraduationIntent) -> bool:
        return (
            intent.parent is None
            and isinstance(intent.source, DraftSource)
            and intent.finalization is None
        )


@dataclass(frozen=True, slots=True)
class PlanEntryIssuer(_Issuer):
    """Bind plan_entry_issuer for decompose and graduate resume."""

    namespace = "plan-entry"

    def _accepts(self, intent: GraduationIntent) -> bool:
        finalizer = intent.finalization
        return (
            isinstance(intent.source, PlanEntrySource)
            and intent.parent == intent.source.parent
            and intent.kind in ("story", "defect")
            and finalizer is not None
            and finalizer.kind == "core.graduation.plan-entry"
            and finalizer.version == 1
        )
"""Session-bound installed GitHub bridge. No default credentials or automatic activation."""

from contextlib import contextmanager
from dataclasses import dataclass, replace

from aitm_core.housekeeping.hosted import HostedSource
from aitm_core.housekeeping.rules import identical
from aitm_core.providers.housekeeping import Hold, Target
from aitm_core.services import ServicePorts

from . import _session as _bound
from .configured_close import Close
from .live_housekeeping import list_project_fields


@contextmanager
def authorized_session(session):
    """Mount only for the lifetime of a verified coordinator invocation."""
    if session.authenticated() is not True:
        raise Hold("session unavailable")
    token = _bound.set(session)
    try:
        yield
    finally:
        _bound.reset(token)


def current():
    session = _bound.get()
    if session is None:
        from .host import current as disposable

        return disposable()
    if session.authenticated() is not True:
        raise Hold("expired host")
    return session


@dataclass(frozen=True)
class AuditHost:
    session: object

    def require(self):
        if _bound.get() is not self.session or self.session.authenticated() is not True:
            raise Hold("expired audit session")

    def housekeeping_audit(self, story):
        self.require()
        _, terminal = self.session.published(story)
        if terminal.scope.story != story:
            raise Hold("foreign audit scope")
        return terminal.scope, terminal

    def published_manifest(self, scope, operation):
        self.require()
        origin, terminal = self.session.published(scope.story)
        return (
            origin == operation == terminal.operation
            and terminal.scope == scope
            and self.session.verify_publication(scope, operation) is True
        )

    def housekeeping_operator(self, installation, revision, story):
        self.require()
        return self.session.housekeeping_operator(installation, revision, story)


def runtime(installation, policy):
    session = _bound.get()
    if (
        session is None
        or session.authenticated() is not True
        or session.matches(installation, policy) is not True
    ):
        return None
    return Runtime(session, installation, policy)


@dataclass(frozen=True)
class Runtime:
    session: object
    installation: object
    policy: object

    def resolve(self, operation, expected):
        from .ordered import project
        from .provision import Session
        from .retire import Session as RetirementSession

        if isinstance(self.session, (Session, RetirementSession)):
            if not self.session.matches(self.installation, self.policy):
                return None
            return self.session.resolve(operation, expected)
        if operation == "core.managed.pickup":
            from .pickup import project as pickup

            return pickup(self, expected)
        return project(self, operation, expected)

    def observe_ordinary_merge(self, request):
        """Delegate one complete, pinned read to the current authenticated session."""
        from aitm_core.delivery.remote import OrdinaryMergeReceipt, OrdinaryMergeRequest

        def active():
            return (
                _bound.get() is self.session
                and self.session.authenticated() is True
                and self.session.matches(self.installation, self.policy) is True
                and request.matches(self.installation, self.policy)
            )

        try:
            if type(request) is not OrdinaryMergeRequest or not active():
                return None
            pin = request.operation_id
            result = self.session.observe_ordinary_merge(request)
            if (
                type(result) is OrdinaryMergeReceipt
                and result.operation_id == pin == request.operation_id
                and active()
            ):
                return result
            return None
        except Exception:
            # No coordinator diagnostics or credentials cross the read boundary.
            return None

    def resolve_hosted_phase(self, request):
        if getattr(request, "operation", None) in (None, "delivery.observe"):
            return None
        from aitm_core.managed.lifecycle_runtime import HostedPhaseInvocation

        if (
            self.session is not current()
            or self.session.matches(self.installation, self.policy) is not True
        ):
            return None
        from .provision import Session
        from .retire import Session as RetirementSession

        if isinstance(self.session, (Session, RetirementSession)):
            return None
        grant = self.session.phase(request)
        if grant is None:
            return None
        if request.operation not in ("dispose", "signoff", "evidence.reconcile"):
            return grant
        if self.session.handoff(request) is not True:
            raise Hold("housekeeping handoff required")
        host = self.session.coordinator(request)

        def active():
            return (
                _bound.get() is self.session
                and self.session.authenticated() is True
                and self.session.matches(self.installation, self.policy) is True
                and self.session.handoff(request) is True
            )

        return HostedPhaseInvocation(
            grant.access, project_ports(host, grant.ports, active)
        )


def project_ports(host, base: ServicePorts, active):
    source = HostedSource(host.resolve, host.read, host.authenticate)

    def basis(request):
        if not active():
            raise Hold("expired housekeeping authority")
        result = source.hosted_basis(request)
        scope = result.scope
        if (
            scope != host.scope
            or request.operation != host.operation
            or host.authorized(scope, request.operation) is not True
        ):
            raise Hold("unbound operator")
        if type(host) is Close:
            host.validate(result)
            return result
        from .project24 import PROJECT, options

        if scope.project == PROJECT:
            if scope.repo != "kburson/aitm" or scope.story in range(1243, 1250):
                raise Hold("bootstrap or foreign repository")
            if "options" in result.accepted:
                rows = list_project_fields(host.get, "kburson", 24)
                approved = options(
                    scope.installation, rows, host.mapping, host.authenticate_mapping
                )
                if not identical(result.accepted["options"], approved):
                    raise Hold("unapproved mapping")
        elif host.isolated_pilot(scope) is not True:
            raise Hold("unknown project")
        return result

    return replace(
        base,
        housekeeping_basis=basis,
        housekeeping=Terminal(host.scope, host.operation, host, active),
    )


@dataclass(frozen=True)
class Terminal:
    requires_terminal = True
    scope: object
    operation: str
    host: object
    active: object

    def require(self, scope, operation):
        if (
            self.active() is not True
            or scope != self.scope
            or operation != self.operation
            or self.host.authorized(scope, operation) is not True
        ):
            raise Hold("missing current operator authorization")

    def observe(self, scope, target):
        self.require(scope, self.operation)
        return self.host.observe(scope, target)

    def drift_decisions(self, scope):
        self.require(scope, self.operation)
        return self.host.drift_decisions(scope)

    def require_pilot(self, scope):
        if type(self.host) is Close:
            self.require(scope, self.operation)
            return
        from .project24 import PROJECT

        if (
            scope.repo == "kburson/aitm"
            or scope.project == PROJECT
            or self.host.isolated_pilot(scope) is not True
        ):
            raise Hold("live cutover disabled")

    def pre_send(self, scope, delta):
        self.require(scope, self.operation)
        self.require_pilot(scope)
        return self.host.pre_send(scope, delta)

    def prepare_send(self, scope, delta):
        self.require(scope, self.operation)
        self.require_pilot(scope)
        send = self.host.prepare_send(scope, delta)
        if not callable(send):
            raise Hold("unsupported conditional operation")

        def guarded(key):
            self.require(scope, self.operation)
            self.require_pilot(scope)
            return send(key)

        return guarded

    def apply(self, scope, delta, key):
        self.prepare_send(scope, delta)(key)

    def finish(self, scope, operation):
        self.require(scope, operation)

        def state():
            values = []
            for field in ("issue-closed", "board-terminal"):
                ob = self.observe(scope, Target(scope.repo, scope.story, field))
                if not ob.complete or not ob.version or type(ob.value) is not bool:
                    raise Hold("partial closure")
                values.append(ob.value)
            return values

        before = state()
        confirmed = self.host.confirmed(scope, operation)
        if type(confirmed) is not bool:
            raise Hold("unknown closure receipt")
        if not confirmed:
            self.require_pilot(scope)
            self.require(scope, operation)
            pending = self.host.pending(scope, operation)
            if type(pending) is not bool:
                raise Hold("unknown pending receipt")
            if pending:
                if self.host.probe(scope, operation) is not True:
                    raise Hold("pending closure requires scoped repair and readback")
            elif any(before):
                raise Hold("unexpected early closure. Reconcile before signoff")
            else:
                try:
                    self.host.advance(scope, operation)
                except TimeoutError:
                    if self.host.probe(scope, operation) is not True:
                        raise Hold("ambiguous closure") from None
        if self.host.confirmed(scope, operation) is not True or not all(state()):
            raise Hold("unconfirmed closure or status")
        return True
"""Read-only recovery of an externally acknowledged graduation projection."""

import re
from collections.abc import Callable
from time import time
from typing import Annotated, Literal, Protocol

from pydantic import BaseModel, ConfigDict, Field

from aitm_core.models.config import BacklogIssuer, Oid
from aitm_core.models.events import DIGEST

Text = Annotated[str, Field(pattern=r"^\S+$")]
Number = Annotated[int, Field(gt=0)]


class _Fact(BaseModel):
    model_config = ConfigDict(
        strict=True, extra="forbid", frozen=True, revalidate_instances="always"
    )


class Binding(_Fact):
    routing: DIGEST
    repository: Text
    namespace: Text
    issue: Number
    source: DIGEST
    operation: Text
    transaction: Text
    publication: Oid
    policy: DIGEST
    workflow: DIGEST
    state: Text
    action: Literal["project-backlog"] = "project-backlog"


class Grant(_Fact):
    binding: Binding
    actor: Number
    repository: Number
    issue_node: Text
    project: Text
    item: Text
    field: Text
    option: Text
    expires: Number


class Acknowledgement(_Fact):
    grant: Grant
    revision: Text
    request_digest: DIGEST


class Observation(_Fact):
    grant: Grant
    revision: Text
    complete: bool


class ProjectionReader(Protocol):
    """Trusted installed authority independent of caller and identity provider."""

    def resolve(self, binding: Binding) -> Grant | None:
        """Look up the authorized mapping for this exact publication."""
        ...

    def active(self, grant: Grant) -> bool: ...
    def receipt(self, grant: Grant) -> Acknowledgement | None: ...
    def authenticate(self, receipt: Acknowledgement) -> bool:
        """Verify request digest and exact durable acknowledgement at the issuer."""
        ...

    def observe(self, grant: Grant) -> Observation | None:
        """Read authenticated current coordinates and revision without writing."""
        ...


def verified(
    reader: ProjectionReader,
    binding: Binding,
    current: Callable[[], bool],
    *,
    issuer: BacklogIssuer | None = None,
) -> bool:
    # The installed issuer supplies the name. Only an authenticated receipt
    # over the entire grant can bind that name to its numeric provider ID.
    named = (
        issuer is not None
        and issuer.backlog == "github"
        and issuer.backlog_repository == binding.repository
        and re.fullmatch(r"[A-Za-z0-9-]+/[A-Za-z0-9_.-]+", binding.repository)
        is not None
        and binding.repository.split("/")[1] not in (".", "..")
        and issuer.numbering_namespace
        == binding.namespace
        == "github:" + binding.repository
    )
    grant = reader.resolve(binding)
    if (
        type(grant) is not Grant
        or Grant.model_validate(grant).binding != binding
        or (not named and str(grant.repository) != binding.namespace)
        or grant.expires <= time()
        or reader.active(grant) is not True
    ):
        return False
    ack = reader.receipt(grant)
    if (
        type(ack) is not Acknowledgement
        or Acknowledgement.model_validate(ack).grant != grant
        or reader.authenticate(ack) is not True
    ):
        return False
    live = reader.observe(grant)
    return (
        type(live) is Observation
        and Observation.model_validate(live).grant == grant
        and live.complete
        and live.revision == ack.revision
        and current()
        and reader.active(grant) is True
        and grant.expires > time()
    )
    def _projection_pending(
        self, record: GraduatedRecord, snapshot: Snapshot, policy: PolicySnapshot
    ) -> tuple[str, ...]:
        """Recover the committed obligation. Never dispatch from an observation."""
        repo = self.installation.repository
        intent = record.intent
        source = intent.source
        assert source is not None
        action = f"project-backlog:{intent.operation_id}"
        path = _record_path(record.operation)
        marker = graduation_path(source)
        origin = repo.record_origin(snapshot, marker)
        raw = repo.read_blobs(snapshot.tree, (path,))[path]
        if raw is None or repo.record_origin(snapshot, path) != origin:
            raise GraduationConflict("Graduation publication cannot be verified.")
        stored = _Record.model_validate_json(raw)
        command = stored.command
        if (
            repo.parent(origin) != stored.base
            or command.operation_id != record.operation
            or command.local != LocalOutcome.COMPLETED
            or command.pending.count(action) != 1
        ):
            raise GraduationConflict("Graduation obligation does not match its record.")
        reader = self.projection_reader
        if (
            reader is None
            or not intent.shared
            or intent.issuer != self.installation.issuer
        ):
            return command.pending
        number = record.issue.number
        stream = story_event_path(number)
        original = repo.read_blobs(origin.tree, (stream,))[stream]
        current = repo.read_blobs(snapshot.tree, (stream,))[stream]
        if not original or not current or not current.startswith(original):
            raise GraduationConflict("Graduation stream is missing or changed.")
        first = validate_envelope(original.splitlines(keepends=True)[0])
        life = fold(current.splitlines(keepends=True), core_reducers()).domains[
            "lifecycle"
        ]
        graduation = life.graduation
        state = graduation.initial_state
        if (
            first.type != "core.story.graduated"
            or first.story != number
            or first.operation_id != record.operation
            or first.policy_digest != policy.source.digest
            or graduation.source_intent != intent.operation_id
            or graduation.source_id != source.identity
            or graduation.source_digest != source.digest
            or graduation.issue != f"github:{intent.issuer.backlog_repository}#{number}"
            or state.revision != record.workflow_digest
            or state.revision != load_profile(policy).source.digest
            or state.terminal
            or life.transitions
        ):
            return command.pending
        binding = ProjectionBinding(
            routing=sha256(
                self.installation.routing.model_dump_json().encode()
            ).hexdigest(),
            repository=intent.issuer.backlog_repository,
            namespace=intent.issuer.numbering_namespace,
            issue=number,
            source=source.semantic_key,
            operation=intent.operation_id,
            transaction=record.operation,
            publication=origin.revision,
            policy=policy.source.digest,
            workflow=state.revision,
            state=state.state_id,
        )

        def current_publication() -> bool:
            refreshed = self.policy()
            return (
                refreshed.policy is not None
                and refreshed.policy.revision == policy.revision
                and refreshed.policy.source.digest == policy.source.digest
                and self.snapshot(refreshed) == snapshot
            )

        try:
            if not projection_verified(
                reader, binding, current_publication, issuer=intent.issuer
            ):
                return command.pending
        except (OSError, ValueError, RuntimeError):
            return command.pending
        return tuple(item for item in command.pending if item != action)

{"parents":["de361838e013d515e5b03465ed770abb936ccf3c","0a8d3ffc0531a5c9648ed030ab108d7a716ec41a"],"sha":"563a8ca1806eac7f1e73994a060f63c0bad3c816","tree":"9d3fb096d517082670a74907d81eab71cdf4f085"}
[{"link":"https://github.com/kburson/aitm/actions/runs/51849621958/job/160304437653","name":"Core Python","state":"SUCCESS","workflow":"Core CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51849621875/job/160300462821","name":"aitm-ci","state":"SUCCESS","workflow":"CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51849621883/job/160300402462","name":"Integration cap and #1045 coverage floor","state":"SUCCESS","workflow":"Publish code coverage"},{"link":"https://github.com/kburson/aitm/actions/runs/51849621883/job/160300404865","name":"Refresh GitHub Pages","state":"SKIPPED","workflow":"Publish code coverage"},{"link":"https://github.com/kburson/aitm/actions/runs/51849621883/job/160300404810","name":"Build and archive the HTML coverage report","state":"SKIPPED","workflow":"Publish code coverage"},{"link":"https://github.com/kburson/aitm/actions/runs/51849621875/job/160300383347","name":"collect-evidence","state":"SUCCESS","workflow":"CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51849621958/job/160299922094","name":"Core wheel / Core wheel qualification","state":"SUCCESS","workflow":"Core CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51849621958/job/160299450115","name":"Core tests (unit)","state":"SUCCESS","workflow":"Core CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51849621958/job/160299450180","name":"Core tests (git-1)","state":"SUCCESS","workflow":"Core CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51849621958/job/160299450229","name":"Core tests (git-4)","state":"SUCCESS","workflow":"Core CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51849621958/job/160299450300","name":"Core tests (git-3)","state":"SUCCESS","workflow":"Core CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51849621958/job/160299450104","name":"Core Linux containment","state":"SUCCESS","workflow":"Core CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51849621958/job/160299450165","name":"Core tests (git-2)","state":"SUCCESS","workflow":"Core CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51849621958/job/160299386191","name":"Core wheel / Core installed wheel (linux)","state":"SUCCESS","workflow":"Core CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51849621907/job/160299355256","name":"Publish verified Core release","state":"SKIPPED","workflow":"Core release"},{"link":"https://github.com/kburson/aitm/actions/runs/51849621958/job/160299313376","name":"Core test plan","state":"SUCCESS","workflow":"Core CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51849621958/job/160299313808","name":"Core wheel / Core wheel artifact","state":"SUCCESS","workflow":"Core CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51849621875/job/160299248042","name":"python","state":"SUCCESS","workflow":"CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51849621875/job/160299247770","name":"quality","state":"SUCCESS","workflow":"CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51849621875/job/160299248072","name":"python-base","state":"SUCCESS","workflow":"CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51849621875/job/160299248069","name":"file-checks","state":"SUCCESS","workflow":"CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51849621907/job/160299137515","name":"Core release candidate","state":"SUCCESS","workflow":"Core release"},{"link":"https://github.com/kburson/aitm/actions/runs/51849621883/job/160299137292","name":"Measure usage coverage","state":"SUCCESS","workflow":"Publish code coverage"},{"link":"https://github.com/kburson/aitm/actions/runs/51849621883/job/160299137127","name":"Measure core coverage","state":"SUCCESS","workflow":"Publish code coverage"},{"link":"https://github.com/kburson/aitm/actions/runs/51849621883/job/160299136886","name":"Collect full test inventory (linux)","state":"SUCCESS","workflow":"Publish code coverage"},{"link":"https://github.com/kburson/aitm/actions/runs/51849621883/job/160299137173","name":"Measure tooling coverage","state":"SUCCESS","workflow":"Publish code coverage"},{"link":"https://github.com/kburson/aitm/actions/runs/51849621847/job/160299137141","name":"Core release checker fixtures","state":"SUCCESS","workflow":"Verify published Core"},{"link":"https://github.com/kburson/aitm/actions/runs/51849621874/job/160299136792","name":"github-provider","state":"SUCCESS","workflow":"Private GitHub provider"},{"link":"https://github.com/kburson/aitm/actions/runs/51849621900/job/160299136877","name":"agent-cost","state":"SUCCESS","workflow":"Private Agent Cost"},{"link":"https://github.com/kburson/aitm/actions/runs/51849621854/job/160299136863","name":"viewer","state":"SUCCESS","workflow":"Private viewer"},{"link":"https://github.com/kburson/aitm/actions/runs/51849621913/job/160299137018","name":"history","state":"SUCCESS","workflow":"Private history"},{"link":"https://github.com/kburson/aitm/actions/runs/51849621888/job/160299136866","name":"tia","state":"SUCCESS","workflow":"Private TIA"},{"link":"https://github.com/kburson/aitm/actions/runs/51849621847/job/160299139253","name":"Core hosted published-wheel qualification","state":"SKIPPED","workflow":"Verify published Core"},{"link":"https://github.com/kburson/aitm/actions/runs/51849621847/job/160299139239","name":"Core released wheel (${{ matrix.host }})","state":"SKIPPED","workflow":"Verify published Core"}]
END-1462-0a8d3ffc0531a5c9648ed030ab108d7a716ec41a

MARK-4

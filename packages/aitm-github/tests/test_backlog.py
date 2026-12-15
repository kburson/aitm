import pytest
from aitm_core.providers.backlog import ActionKey, GraduationIntent, IssueRef
from test_host import Exchange, scope


def provider(exchange):
    from aitm_github.backlog import Backlog
    from aitm_github.host import Host

    claims = set()

    def claim(k, d):
        if k in claims:
            return False
        claims.add(k)
        return True

    return Backlog(Host(scope(), exchange, claim))


def intent(b):
    return GraduationIntent(
        operation_id="graduate",
        source_kind="draft",
        source_id="test",
        source_digest="a" * 64,
        issuer=b.issuer,
        shared=True,
    )


def issue(n):
    return dict(
        id=100 + n,
        node_id=f"N{n}",
        number=n,
        user={"id": 7},
        repository_url="https://api.github.com/repos/" + scope().repository,
        body="",
    )


def test_lost_ack_one_create_and_foreign_refusal():
    ex = Exchange()
    b = provider(ex)
    rows = []

    def respond(method, path, data):
        if method == "POST":
            rows.append(issue(1) | data)
            raise TimeoutError("private")
        if "?" in path:
            return rows
        return rows[0]

    ex.handler = respond
    reservation = b.prepare_identity(intent(b))
    assert b.create_or_reconcile(reservation).status == "issued"
    assert b.create_or_reconcile(reservation).issue.number == 1
    assert len(rows) == 1
    rows[0]["user"]["id"] = 8
    assert b.create_or_reconcile(reservation).status == "uncertain"
    assert len(rows) == 1
    other = b.issuer.model_copy(update={"backlog_repository": "example/foreign"})
    ref = IssueRef(issuer=other, number=1)
    assert b.observe_issue(ref).status == "unsupported"
    with pytest.raises(ValueError):
        b.issue_url(ref)
    assert (
        b.create_or_reconcile(reservation.model_copy(update={"key": "wrong"})).status
        == "unsupported"
    )


def test_unknown_stays_manual_without_replay():
    ex = Exchange()
    b = provider(ex)
    writes = []

    def respond(method, path, data):
        if method == "POST":
            writes.append(data)
            raise TimeoutError()
        return []

    ex.handler = respond
    r = b.prepare_identity(intent(b))
    for _ in range(2):
        assert b.create_or_reconcile(r).status == "uncertain"
    assert len(writes) == 1


@pytest.mark.parametrize("kind", ["parent", "blocked-by"])
def test_edges_reconcile_and_never_replace_competing_parent(kind):
    ex = Exchange()
    b = provider(ex)
    target = IssueRef(issuer=b.issuer, number=1)
    other = IssueRef(issuer=b.issuer, number=2)
    edges = []
    writes = []

    def respond(method, path, data):
        if method != "GET":
            writes.append(method)
            if method == "POST":
                edges.append(issue(2))
            else:
                edges.clear()
            raise TimeoutError()
        if "?" in path:
            return edges
        if path.endswith("/parent"):
            if edges:
                return edges[0]
            from aitm_github.host import Failure

            raise Failure(404, {})
        return issue(int(path.split("/")[-1]))

    ex.handler = respond
    action = ActionKey(operation_id="links", action_id="one")
    for _ in range(2):
        assert b.edge(action, target, other, kind, True).status == "completed"
    assert (
        b.edge(
            action.model_copy(update={"action_id": "two"}), target, other, kind, False
        ).status
        == "completed"
    )
    if kind == "parent":
        edges.append(issue(3))
        assert b.edge(action, target, other, kind, False).status == "conflict"
        assert b.edge(action, target, other, kind, True).status == "conflict"
    assert writes == ["POST", "DELETE"]


def test_bad_issue_and_edge_responses():
    from aitm_github.host import Failure

    ex = Exchange()
    b = provider(ex)
    a = ActionKey(operation_id="edge", action_id="one")
    ref = IssueRef(issuer=b.issuer, number=1)
    other = IssueRef(issuer=b.issuer, number=2)
    foreign = other.model_copy(
        update={
            "issuer": b.issuer.model_copy(update={"backlog_repository": "other/repo"})
        }
    )
    assert b.edge(a, ref, foreign, "parent", False).status == "unsupported"
    for row in ({}, None, issue(1) | {"pull_request": {}}):
        ex.handler = lambda *_: row
        assert b.observe_issue(ref).status == "unsupported"
        assert b.edge(a, ref, other, "parent", True).status == "unsupported"
    for headers, status in [({}, "unsupported"), ({"retry-after": "7"}, "pending")]:

        def fail(*args):
            raise Failure(403, headers)

        ex.handler = fail
        observation = b.observe_issue(ref)
        edge = b.edge(a, ref, other, "parent", True)
        assert edge.status == observation.status == status
        if headers:
            assert edge.retry_after == 7 and "7" in observation.evidence
    reservation = b.prepare_identity(intent(b))
    ex.handler = lambda *_: [None]
    assert b.create_or_reconcile(reservation).status == "uncertain"

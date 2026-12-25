"""Isolated public draft port checks with injected operator facts."""

from dataclasses import replace

import pytest
from test_backlog import issue
from test_issuance import CLAIM, Server, reservation

from aitm_github.host import Unavailable
from aitm_github.pilot_draft import PilotDraftIssuer, PilotGrant


@pytest.fixture
def pilot():
    server = Server()
    private = server.provider()
    server.repo.update(private=False, visibility="public")
    server.project["public"] = True
    record = reservation(private, kind="epic")
    grant = PilotGrant(private.host.scope, record.intent, "d" * 64, 100)
    port = PilotDraftIssuer(
        grant,
        server,
        server.claim,
        server.claims.get,
        lambda: 99,
        lambda: grant.policy,
        lambda g, r, c: (g, r, c) == (grant, record, CLAIM),
    )
    return port, record, server


def test_single_create(pilot):
    port, record, server = pilot
    with pytest.raises(Unavailable, match="repository-public"):
        server.provider().host.check()
    assert port.dispatch(record, CLAIM).issue.number == 1
    assert port.dispatch(record, CLAIM).issue.number == 1
    assert list(server.claims) == ["draft:" + record.key]
    assert len(server.sent) == 1


def test_loss_hidden_and_recovery(pilot):
    port, record, server = pilot
    server.lose = True
    assert port.dispatch(record, CLAIM).status == "uncertain"
    server.hidden = True
    assert port.observe(record, CLAIM).result.status == "uncertain"
    assert port.dispatch(record, CLAIM).status == "uncertain"
    server.hidden = False
    assert replace(port).observe(record, CLAIM).result.issue.number == 1
    assert len(server.sent) == 1


@pytest.mark.parametrize(
    "change",
    [
        "expired",
        "policy",
        "publication",
        "target",
        "private",
        "project",
        "actor",
        "repository",
        "prior",
        "child",
        "ref",
        "token",
        "generation",
        "project_id",
    ],
)
def test_refusal(pilot, change):
    port, record, server = pilot
    intent = record.intent
    claim = CLAIM
    if change == "expired":
        port = replace(port, clock=lambda: 100)
    if change == "policy":
        port = replace(port, policy=lambda: "e" * 64)
    if change == "publication":
        port = replace(port, published=lambda *_: False)
    if change == "target":
        intent = intent.model_copy(
            update={
                "delivery_target": intent.delivery_target.model_copy(
                    update={"repository": "example/aitm-m2-524-other"}
                )
            }
        )
    if change == "private":
        server.repo["private"] = True
    if change == "project":
        server.project["public"] = False
    if change == "actor":
        port = replace(
            port, exchange=lambda m, p, d: {"id": 8} if p == "user" else server(m, p, d)
        )
    if change == "repository":
        server.repo["id"] = True
    if change == "prior":
        server.rows.append(issue(1))
    if change == "child":
        intent = intent.model_copy(update={"parent": 1})
    if change == "ref":
        intent = intent.model_copy(
            update={
                "delivery_target": intent.delivery_target.model_copy(
                    update={"ref": "refs/heads/main"}
                )
            }
        )
    if change == "token":
        claim = claim.model_copy(update={"token": "other"})
    if change == "generation":
        claim = claim.model_copy(update={"generation": 2})
    if change == "project_id":
        server.project["id"] = "other"
    record = record.model_copy(update={"intent": intent})
    assert port.dispatch(record, claim).issue is None
    assert not server.sent and not server.claims


@pytest.mark.parametrize(
    "change", ["visibility", "expired", "policy", "prior", "binding", "publication"]
)
def test_drift_at_consumption(pilot, change):
    port, record, server = pilot

    def consume(key, value):
        if change == "visibility":
            server.repo["visibility"] = "internal"
        if change == "prior":
            server.rows.append(issue(1))
        return server.claim(key, "different" if change == "binding" else value)

    port = replace(
        port,
        consume=consume,
        clock=lambda: 100 if server.claims and change == "expired" else 98,
        policy=lambda: (
            "e" * 64 if server.claims and change == "policy" else port.grant.policy
        ),
        published=lambda *_: not (server.claims and change == "publication"),
    )
    assert port.dispatch(record, CLAIM).status == "uncertain"
    assert server.claims and not server.sent
    server.rows.clear()
    assert port.observe(record, CLAIM).result.issue is None
    assert not server.sent


@pytest.mark.parametrize(
    "change",
    [
        "duplicate",
        "unrelated",
        "title",
        "actor",
        "id",
        "detail",
        "missing",
        "expired",
        "policy",
        "visibility",
        "token",
        "grant",
        "op",
    ],
)
def test_recovery_requires_exact_proof(pilot, change):
    port, record, server = pilot
    server.lose = True
    assert port.dispatch(record, CLAIM).status == "uncertain"
    row = server.rows[0]
    if change == "duplicate":
        server.rows.append(row.copy())
    if change == "unrelated":
        server.rows.append(issue(2))
    if change == "title":
        row["title"] = "other"
    if change == "actor":
        row["user"]["id"] = 8
    if change == "id":
        row["id"] = True
    if change == "detail":
        server.handler = lambda m, p, d: (
            row | {"node_id": "N2"} if p.endswith("/1") else [row]
        )
    if change == "missing":
        server.claims.clear()
    if change == "expired":
        port = replace(port, clock=lambda: 100)
    if change == "policy":
        port = replace(port, policy=lambda: "e" * 64)
    if change == "visibility":
        server.project["public"] = False
    if change == "grant":
        port = replace(
            port, grant=replace(port.grant, expires=101), published=lambda *_: True
        )
    claim = CLAIM
    if change in ("op", "token"):
        server.hidden = True
        port = replace(port, published=lambda *_: True)
        if change == "op":
            record = record.model_copy(
                update={
                    "intent": record.intent.model_copy(update={"operation_id": "new"})
                }
            )
        else:
            claim = claim.model_copy(update={"token": "new"})
        assert port.dispatch(record, claim).issue is None
    assert port.observe(record, claim).result.issue is None
    assert len(server.sent) == 1


def test_no_acceptance_after_drift_during_detail(pilot):
    port, record, server = pilot

    def exchange(method, path, data):
        row = server(method, path, data)
        if path.endswith("/issues/1"):
            server.repo["private"] = True
        return row

    assert (
        replace(port, exchange=exchange).dispatch(record, CLAIM).status == "uncertain"
    )
    assert len(server.sent) == 1


def test_copied_marker_without_claim_cannot_authorize(pilot):
    port, record, server = pilot
    assert port.dispatch(record, CLAIM).issue.number == 1
    server.claims.clear()
    assert port.dispatch(record, CLAIM).status == "uncertain"
    assert not server.claims and len(server.sent) == 1

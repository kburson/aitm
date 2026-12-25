"""Isolated evidence for the independent Backlog reader."""

from dataclasses import replace
from unittest.mock import Mock

import pytest
from aitm_core.providers.projection_recovery import (
    Acknowledgement,
    Binding,
    Grant,
    verified,
)
from test_host import scope

from aitm_github.project import SET
from aitm_github.projection_reader import QUERY, BacklogReader
from aitm_github.source import digest


def published():
    return Binding(
        routing="a" * 64,
        repository=scope().repository,
        namespace="42",
        issue=1,
        source="b" * 64,
        operation="op",
        transaction="tx",
        publication="c" * 40,
        policy="d" * 64,
        workflow="e" * 64,
        state="backlog",
    )


def fixture(grant):
    """Independent fixture matching the operator's four recorded payloads."""
    b = grant.binding
    pub = dict(
        version=1,
        issue=dict(
            version=1,
            issuer=dict(
                backlog="github",
                backlog_repository=b.repository,
                numbering_namespace=b.namespace,
            ),
            number=b.issue,
        ),
        planning_commit=b.publication,
    )
    action = dict(version=1, operation_id=b.operation, action_id="project-backlog")
    revision = digest([pub, action, grant.item, [["Status", "backlog"]]])
    owner = "Owner revision-id"
    requests = [
        dict(
            query="""mutation Admit($project:ID!,$content:ID!){
 addProjectV2ItemById(input:{projectId:$project,contentId:$content}){item{id}}}""",
            variables=dict(project="project", content="N1"),
        )
    ]
    for field, value in [
        (owner, {"text": "pending-" + revision}),
        ("Status-id", {"singleSelectOptionId": "backlog"}),
        (owner, {"text": revision}),
    ]:
        requests.append(
            dict(
                query=SET,
                variables=dict(project="project", item="I1", field=field, value=value),
            )
        )
    ack = Acknowledgement(
        grant=grant, revision=revision, request_digest=digest(requests)
    )
    values = [
        dict(
            __typename="ProjectV2ItemFieldTextValue",
            field=dict(id=owner, name="Owner revision"),
            text=revision,
        ),
        dict(
            __typename="ProjectV2ItemFieldSingleSelectValue",
            field=dict(id="Status-id", name="Status"),
            optionId="backlog",
            name="Backlog",
        ),
    ]
    node = dict(
        id="I1",
        isArchived=False,
        project=dict(
            id="project",
            number=25,
            title=scope().project_title,
            public=True,
            closed=False,
        ),
        content=dict(
            __typename="Issue",
            id="N1",
            number=1,
            repository=dict(
                databaseId=42, nameWithOwner=b.repository, visibility="PUBLIC"
            ),
        ),
        fieldValues=dict(nodes=values, pageInfo=dict(hasNextPage=False), totalCount=2),
    )
    return ack, dict(data=dict(viewer=dict(databaseId=8), node=node))


@pytest.fixture
def port():
    g = Grant(
        binding=published(),
        actor=7,
        repository=42,
        issue_node="N1",
        project="project",
        item="I1",
        field="Status-id",
        option="backlog",
        expires=4000000000,
    )
    ack, response = fixture(g)
    raw = ack.model_dump_json().encode()
    return BacklogReader(
        scope(),
        g,
        8,
        Mock(return_value=True),
        Mock(return_value=[(raw, b"issuer")]),
        Mock(side_effect=lambda body, sig: body == raw and sig == b"issuer"),
        Mock(return_value=response),
    )


def valid(port):
    return verified(port, published(), lambda: True)


def test_current_and_recheck(port):
    assert valid(port)
    port.read.assert_called_once_with(QUERY, {"id": "I1"})
    assert QUERY.lstrip().startswith("query ") and "mutation" not in QUERY
    port.read.return_value["data"]["node"]["fieldValues"]["nodes"][0]["text"] = "stale"
    assert not valid(port)


@pytest.mark.parametrize(
    "path,value",
    [
        ("viewer.databaseId", 7),
        ("viewer.databaseId", 9),
        ("node.id", "I2"),
        ("node.isArchived", True),
        ("node.project.id", "other"),
        ("node.project.closed", True),
        ("node.project.public", False),
        ("node.project.number", True),
        ("node.project.title", "other"),
        ("node.content.__typename", "PullRequest"),
        ("node.content.id", "other"),
        ("node.content.number", True),
        ("node.content.repository.visibility", "PRIVATE"),
        ("node.content.repository.databaseId", 43),
        ("node.content.repository.nameWithOwner", "other"),
        ("node.fieldValues.pageInfo.hasNextPage", True),
        ("node.fieldValues.totalCount", 3),
        ("node.fieldValues.nodes.0.text", "stale"),
        ("node.fieldValues.nodes.1.field.id", "foreign"),
        ("node.fieldValues.nodes.1.name", "Done"),
        ("node.fieldValues.nodes.1.optionId", "other"),
        ("node.fieldValues.nodes.0.field.name", "foreign"),
        ("node.fieldValues.nodes.0.__typename", "Other"),
        ("node.fieldValues.nodes", None),
    ],
)
def test_observation_mismatch(port, path, value):
    row = port.read.return_value["data"]
    *keys, last = path.split(".")
    for key in keys:
        row = row[int(key) if key.isdigit() else key]
    row[last] = value
    assert not valid(port)


@pytest.mark.parametrize(
    "mode", ["duplicate", "foreign", "missing", "errors", "metadata"]
)
def test_incomplete(port, mode):
    response = port.read.return_value
    values = response["data"]["node"]["fieldValues"]
    rows = values["nodes"]
    if mode == "duplicate":
        rows[1] = rows[0]
    if mode == "foreign":
        rows.append({"field": {"id": "foreign"}})
        values["totalCount"] = 3
    if mode == "missing":
        rows.pop()
    if mode == "errors":
        response["errors"] = [{"message": "partial"}]
    if mode == "metadata":
        response["data"].pop("node")
    assert not valid(port)


@pytest.mark.parametrize(
    "field,value",
    [
        ("actor", 8),
        ("repository", 43),
        ("project", "other"),
        ("expires", 1),
        ("field", "foreign"),
        ("item", "other"),
        ("option", "other"),
        ("issue_node", "N2"),
    ],
)
def test_grant(port, field, value):
    assert not valid(replace(port, grant=port.grant.model_copy(update={field: value})))


def test_authority(port):
    assert not valid(replace(port, viewer=7))
    assert not verified(
        port, published().model_copy(update={"policy": "f" * 64}), lambda: True
    )
    assert not verified(port, published(), lambda: False)
    for field, value in [
        ("namespace", "0042"),
        ("state", "dev"),
        ("repository", "other"),
    ]:
        binding = published().model_copy(update={field: value})
        grant = port.grant.model_copy(update={"binding": binding})
        assert replace(port, grant=grant).resolve(binding) is None


@pytest.mark.parametrize(
    "mode",
    [
        "missing",
        "duplicate",
        "writer",
        "malformed",
        "digest",
        "revision",
        "replaced",
        "revoked",
    ],
)
def test_receipt(port, mode):
    ((raw, sig),) = port.records.return_value
    if mode == "missing":
        port.records.return_value = []
    if mode == "duplicate":
        port.records.return_value *= 2
    if mode == "writer":
        port.records.return_value = [(raw, b"writer")]
    if mode == "malformed":
        port.records.return_value = [(raw + b" ", sig)]
    if mode in ("digest", "revision"):
        key = "request_digest" if mode == "digest" else mode
        bad = Acknowledgement.model_validate_json(raw).model_copy(
            update={key: "f" * 64}
        )
        port.records.return_value = [(bad.model_dump_json().encode(), sig)]
        port.verify.side_effect = None
        port.verify.return_value = True
    if mode in ("replaced", "revoked"):

        def drift(*_):
            if mode == "replaced":
                port.records.return_value = []
            else:
                port.authorized.return_value = False
            return port.read.return_value

        port.read.side_effect = drift
    assert not valid(port)


@pytest.mark.parametrize("dependency", ["authorized", "records", "verify", "read"])
def test_unavailable(port, dependency):
    getattr(port, dependency).side_effect = LookupError()
    assert not valid(port)

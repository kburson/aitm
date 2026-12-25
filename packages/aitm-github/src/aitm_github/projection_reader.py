"""Read-only evidence for one published public disposable Backlog projection."""

from collections.abc import Callable, Sequence
from dataclasses import dataclass
from datetime import datetime
from time import time

from aitm_core.models.config import BacklogIssuer
from aitm_core.providers.backlog import ActionKey, IssueRef, PublishedStory
from aitm_core.providers.projection_recovery import (
    Acknowledgement,
    Binding,
    Grant,
    Observation,
)

from .host import Scope, check
from .project import OWNER, SET, Projection
from .source import digest, positive

QUERY = """query BacklogItem($id:ID!){
 viewer{databaseId}
 node(id:$id){... on ProjectV2Item{
  id isArchived project{id number title public closed}
  content{__typename ... on Issue{id number repository{databaseId nameWithOwner visibility}}}
  fieldValues(first:100){totalCount pageInfo{hasNextPage} nodes{
   __typename
   ... on ProjectV2ItemFieldSingleSelectValue{
    optionId name field{... on ProjectV2FieldCommon{id name}}}
   ... on ProjectV2ItemFieldTextValue{
    text field{... on ProjectV2FieldCommon{id name}}}
  }}
 }}
}"""

# The operator's original request bytes are comparison data only.
_ADMIT = """mutation Admit($project:ID!,$content:ID!){
 addProjectV2ItemById(input:{projectId:$project,contentId:$content}){item{id}}}"""


def _expected(scope: Scope, grant: Grant) -> Acknowledgement:
    b = grant.binding
    issuer = BacklogIssuer(
        backlog="github",
        backlog_repository=b.repository,
        numbering_namespace=b.namespace,
    )
    publication = PublishedStory(
        issue=IssueRef(issuer=issuer, number=b.issue), planning_commit=b.publication
    )
    action = ActionKey(operation_id=b.operation, action_id=b.action)
    projection = Projection(publication, action, grant.item, (), status="Backlog")
    steps = projection.stages(
        {"Status": {"options": [{"name": "Backlog", "id": grant.option}]}}
    )
    fields = dict(scope.fields)
    requests = [
        dict(
            query=_ADMIT,
            variables=dict(project=grant.project, content=grant.issue_node),
        )
    ]
    for name, value, _ in steps[1:]:
        kind = "text" if name == OWNER else "singleSelectOptionId"
        requests.append(
            dict(
                query=SET,
                variables=dict(
                    project=grant.project,
                    item=grant.item,
                    field=fields[name],
                    value={kind: value},
                ),
            )
        )
    return Acknowledgement(
        grant=grant, revision=steps[-1][2][OWNER], request_digest=digest(requests)
    )


def _matches(response, scope: Scope, viewer: int, ack: Acknowledgement) -> bool:
    return _item_matches(response, scope, viewer, ack, ack.grant.option, "Backlog")


def _item_matches(response, scope, viewer, ack, option, name):
    grant = ack.grant
    data = response["data"]
    node = data["node"]
    project = node["project"]
    issue = node["content"]
    repo = issue["repository"]
    values = node["fieldValues"]
    rows = values["nodes"]
    owner = dict(scope.fields)[OWNER]
    return (
        "errors" not in response
        and positive(data["viewer"]["databaseId"])
        and data["viewer"]["databaseId"] == viewer
        and node["id"] == grant.item
        and node["isArchived"] is False
        and project["id"] == grant.project
        and project["public"] is True
        and project["closed"] is False
        and project["title"] == scope.project_title
        and positive(project["number"])
        and project["number"] == scope.project_number
        and issue["__typename"] == "Issue"
        and issue["id"] == grant.issue_node
        and positive(issue["number"])
        and issue["number"] == grant.binding.issue
        and repo["nameWithOwner"] == scope.repository
        and repo["visibility"] == "PUBLIC"
        and positive(repo["databaseId"])
        and repo["databaseId"] == grant.repository
        and values["pageInfo"]["hasNextPage"] is False
        and positive(values["totalCount"])
        and values["totalCount"] == 2
        and type(rows) is list
        and len(rows) == 2
        and dict(
            __typename="ProjectV2ItemFieldTextValue",
            field=dict(id=owner, name=OWNER),
            text=ack.revision,
        )
        in rows
        and dict(
            __typename="ProjectV2ItemFieldSingleSelectValue",
            field=dict(id=grant.field, name="Status"),
            optionId=option,
            name=name,
        )
        in rows
    )


@dataclass(frozen=True)
class BacklogReader:
    """Operator-injected ProjectionReader. The operator independently pins
    the writer grant, distinct authenticated reader, and issuer verifier.
    Records must return all current durable (body, signature) pairs for the
    grant. Only the issuer's key is trusted. Never wire writer callbacks here.
    """

    scope: Scope
    grant: Grant
    viewer: int
    authorized: Callable[[Grant], bool]
    records: Callable[[Grant], Sequence[tuple[bytes, bytes]]]
    verify: Callable[[bytes, bytes], bool]
    read: Callable[[str, dict], dict]

    def resolve(self, binding: Binding) -> Grant | None:
        if self.active(self.grant) and self.grant.binding == binding:
            return self.grant
        return None

    def active(self, grant: Grant) -> bool:
        try:
            b = grant.binding
            return (
                type(grant) is Grant
                and Grant.model_validate(grant) == self.grant == grant
                and b.state == "backlog"
                and b.repository == self.scope.repository
                and str(grant.repository)
                == b.namespace
                == str(self.scope.repository_id)
                and grant.actor == self.scope.actor_id
                and positive(self.viewer)
                and grant.actor != self.viewer
                and grant.project == self.scope.project
                and grant.field == dict(self.scope.fields)["Status"]
                and self.authorized(grant) is True
                and grant.expires > time()
            )
        except Exception:
            # A failed authority dependency must leave installed recovery pending.
            return False

    def receipt(self, grant: Grant) -> Acknowledgement | None:
        try:
            if not self.active(grant):
                return None
            expected = _expected(self.scope, grant)
            ((body, signature),) = self.records(grant)
            if (
                type(body) is bytes
                and type(signature) is bytes
                and signature
                and body == expected.model_dump_json().encode()
                and self.verify(body, signature) is True
            ):
                return expected
        except Exception:
            return None
        return None

    def authenticate(self, receipt: Acknowledgement) -> bool:
        return type(receipt) is Acknowledgement and self.receipt(self.grant) == receipt

    def observe(self, grant: Grant) -> Observation | None:
        try:
            ack = self.receipt(grant)
            if ack is None:
                return None
            response = self.read(QUERY, {"id": grant.item})
            if (
                _matches(response, self.scope, self.viewer, ack)
                and self.authenticate(ack)
                and self.active(grant)
            ):
                return Observation(grant=grant, revision=ack.revision, complete=True)
        except Exception:
            return None
        return None


@dataclass(frozen=True)
class Status:
    """Raw item state only. Never a Core acknowledgement."""

    option: str
    name: str
    owner: str
    version: str


_STATUS_QUERY = QUERY.replace("id isArchived", "id updatedAt isArchived")


def read_status(reader: BacklogReader, dev: str) -> Status:
    """Use the same independent viewer without granting signed acceptance."""
    grant = reader.grant
    check(
        reader.active(grant)
        and type(dev) is str
        and dev.strip()
        and dev != grant.option
    )
    expected = _expected(reader.scope, grant)
    response = reader.read(_STATUS_QUERY, {"id": grant.item})
    for option, name in ((grant.option, "Backlog"), (dev, "Dev")):
        if _item_matches(response, reader.scope, reader.viewer, expected, option, name):
            version = response["data"]["node"]["updatedAt"]
            check(type(version) is str and version.endswith("Z") and "T" in version)
            datetime.fromisoformat(version)
            check(reader.active(grant))
            return Status(option, name, expected.revision, version)
    raise ValueError("Unverified Status")

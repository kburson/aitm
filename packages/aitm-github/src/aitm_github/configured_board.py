"""One independently read GitHub issue and its configured Project membership."""

from dataclasses import dataclass
from math import isfinite

from aitm_core.providers.housekeeping import Observation

from .configured import Route, require, text
from .project import SET
from .projection_reader import _ADMIT
from .source import digest, positive

_SELECT = """mutation Select($issue:ID!,$field:ID!,$option:ID!){
 setIssueFieldValue(input:{issueId:$issue,issueFields:[{fieldId:$field,singleSelectOptionId:$option}]}){issue{id}}}"""

_ITEM = """query ConfiguredIssue($owner:String!,$repo:String!,$number:Int!){
 viewer{databaseId}
 repository(owner:$owner,name:$repo){databaseId nameWithOwner issue(number:$number){
 id number state stateReason projectItems(first:100,includeArchived:true){totalCount pageInfo{hasNextPage} nodes{
 id isArchived project{id} fieldValues(first:100){totalCount pageInfo{hasNextPage} nodes{
 __typename
 ...on ProjectV2ItemFieldPullRequestValue{field{...on ProjectV2FieldCommon{id}} pullRequests(first:32){totalCount pageInfo{hasNextPage} nodes{number repository{databaseId}}}}
 ...on ProjectV2ItemIssueFieldValue{field{...on ProjectV2FieldCommon{id}} issueFieldValue{...on IssueFieldSingleSelectValue{id name optionId field{...on IssueFieldSingleSelect{id fullDatabaseId name options{id name}}}}}}
 ...on ProjectV2ItemFieldSingleSelectValue{optionId name updatedAt field{...on ProjectV2FieldCommon{id}}}
 ...on ProjectV2ItemFieldNumberValue{number updatedAt field{...on ProjectV2FieldCommon{id}}}
 ...on ProjectV2ItemFieldTextValue{text updatedAt field{...on ProjectV2FieldCommon{id}}}
 }}}}}}}
"""


def nodes(page):
    rows = page["nodes"]
    require(
        page["pageInfo"]["hasNextPage"] is False
        and type(rows) is list
        and type(page["totalCount"]) is int
        and len(rows) == page["totalCount"]
    )
    return rows


def snapshot(route, story):
    d = route.destination
    require(positive(story))
    owner, repo = d.repository.split("/")
    result = route.read(
        (
            "graphql",
            dict(query=_ITEM, variables=dict(owner=owner, repo=repo, number=story)),
        )
    )
    require(not result.get("errors"))
    data = result["data"]
    r = data["repository"]
    require(
        positive(data["viewer"]["databaseId"])
        and positive(r["databaseId"])
        and data["viewer"]["databaseId"] == d.reader
        and r["databaseId"] == d.repository_id
        and r["nameWithOwner"] == d.repository
    )
    issue = r["issue"]
    require(
        positive(issue["number"])
        and text(issue["id"])
        and issue["number"] == story
        and issue["state"] in ("OPEN", "CLOSED")
    )
    matches = [
        i for i in nodes(issue["projectItems"]) if i["project"]["id"] == d.project
    ]
    require(len(matches) <= 1)
    if not matches:
        return issue, None, {}
    item = matches[0]
    require(item["isArchived"] is False and text(item["id"]))
    values = {}
    for row in nodes(item["fieldValues"]):
        if row.get("__typename") in {
            "ProjectV2ItemFieldPullRequestValue",
            "ProjectV2ItemIssueFieldValue",
            "ProjectV2ItemFieldSingleSelectValue",
            "ProjectV2ItemFieldNumberValue",
            "ProjectV2ItemFieldTextValue",
        }:
            require("field" in row)
        if "field" in row:
            fid = row["field"]["id"]
            require(text(fid) and fid not in values)
            values[fid] = row
    return issue, item["id"], values


def issue_options(route, f):
    _, item, values = snapshot(route, f.witness)
    require(text(item))
    field = values[f.id]["issueFieldValue"]["field"]
    require(field["id"] == f.issue_field)
    return field["options"]


@dataclass(frozen=True)
class Board:
    route: Route
    story: int
    issue: str

    def state(self, item=None):
        issue, current, values = snapshot(self.route, self.story)
        require(issue["id"] == self.issue and (item is None or current == item))
        return issue, current, values

    def join(self):
        self.route.check()
        key = ["member", self.issue]
        body = dict(
            query=_ADMIT,
            variables=dict(project=self.route.destination.project, content=self.issue),
        )

        def prior():
            issue, current, _ = self.state()
            require(issue["state"] == "OPEN")
            return [issue["id"], current]

        if prior()[1] is None:
            self.route._send(key, [self.issue, None], "POST", "graphql", body, prior)
        item = prior()[1]
        require(text(item))
        self.route.receipt(key, "POST", "graphql", body, item)
        return item

    def observe(self, item, key):
        return self.value(item, key, self.state(item)[2])

    def value(self, item, key, rows):
        d = self.route.destination
        f = d.binding(key)
        row = rows.get(f.id)
        version = digest([item, f.id, row])
        if row is None:
            return Observation(() if key in ("blocked", "linked-pr") else None, version)
        if f.kind == "SINGLE_SELECT":
            if f.issue_field:
                row = row["issueFieldValue"]
                require(row["field"]["id"] == f.issue_field)
            value = row["optionId"]
            require(value in dict(f.options).values())
            if key == "size":
                value = next(n for n, v in f.options if v == value)
        elif f.kind == "NUMBER":
            value = row["number"]
            require(type(value) in (int, float) and isfinite(value))
        elif f.kind == "LINKED_PULL_REQUESTS":
            prs = nodes(row["pullRequests"])
            require(
                all(
                    p["repository"]["databaseId"] == d.repository_id
                    and positive(p["number"])
                    for p in prs
                )
            )
            value = tuple(sorted(p["number"] for p in prs))
            require(len(value) == len(set(value)))
        else:
            value = row["text"]
            require(text(value))
            # No mixed-owner or unknown blockers in the first cycle.
            require(key != "blocked")
        return Observation(value, version)

    def mutation(self, item, key, value):
        d = self.route.destination
        f = d.binding(key)
        args = dict(project=d.project, item=item, field=f.id)
        if key in ("status", "disposition"):
            require(value in dict(f.options).values())
            if f.issue_field:
                return dict(
                    query=_SELECT,
                    variables=dict(issue=self.issue, field=f.issue_field, option=value),
                )
            args["value"] = dict(singleSelectOptionId=value)
        elif key in ("actual", "cost"):
            require(type(value) in (float, int) and isfinite(value) and value >= 0)
            args["value"] = dict(number=value)
        else:
            require(key == "actual-coverage" and value in ("Verified", "Partial"))
            args["value"] = dict(text=value)
        return dict(query=SET, variables=args)

    def transition(self, item, prior, desired):
        self.route.check()
        require(text(item) and prior != desired)
        key = ["status", self.issue, item, self.route.operation]
        body = self.mutation(item, "status", desired)

        def current():
            require(self.state(item)[0]["state"] == "OPEN")
            return self.observe(item, "status")

        before = current()
        if before.value != desired:
            require(before.value == prior)
            self.route._send(
                key,
                [prior, before.version],
                "POST",
                "graphql",
                body,
                lambda: [(obs := current()).value, obs.version],
                exclusive=True,
            )
        require(current().value == desired)
        self.route.receipt(key, "POST", "graphql", body, [item, desired])

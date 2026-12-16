"""Sparse, explicitly triggered Project v2 projection of published Core state."""

from dataclasses import dataclass
from decimal import ROUND_HALF_EVEN, Decimal
from math import isfinite

from aitm_core.providers.backlog import ActionKey, ActionResult, PublishedStory

from .host import FIELDS, Unavailable, check
from .source import digest

ITEM = """query Item($id:ID!){node(id:$id){... on ProjectV2Item{
project{id} content{... on Issue{id number repository{databaseId}}}
fieldValues(first:100){pageInfo{hasNextPage} nodes{
... on ProjectV2ItemFieldSingleSelectValue{optionId field{... on ProjectV2FieldCommon{id}}}
... on ProjectV2ItemFieldTextValue{text field{... on ProjectV2FieldCommon{id}}}
... on ProjectV2ItemFieldNumberValue{number field{... on ProjectV2FieldCommon{id}}}
}}}}}"""
SET = """mutation Set($project:ID!,$item:ID!,$field:ID!,$value:ProjectV2FieldValue!){
 updateProjectV2ItemFieldValue(input:{projectId:$project,itemId:$item,fieldId:$field,value:$value}){projectV2Item{id}}}"""
CLEAR = """mutation Clear($project:ID!,$item:ID!,$field:ID!){
 clearProjectV2ItemFieldValue(input:{projectId:$project,itemId:$item,fieldId:$field}){projectV2Item{id}}}"""
OWNER = "Owner revision"


@dataclass(frozen=True)
class Metric:
    name: str
    coverage: str
    value: int | Decimal | None

    def number(self):
        if self.name not in ("Actual", "Cost") or self.coverage not in (
            "Complete",
            "Partial",
            "Unknown",
        ):
            raise ValueError("Unknown metric or coverage")
        v = self.value
        if self.coverage == "Unknown" and v is None:
            return None
        if self.coverage == "Unknown" or v is None:
            raise ValueError("Missing or contradictory value")
        if self.name == "Actual":
            if type(v) is not int or not 0 <= v < 2**53:
                raise ValueError("Expected measured milliseconds")
            amount = (Decimal(v) / 3600000).quantize(
                Decimal("0.0001"), rounding=ROUND_HALF_EVEN
            )
        else:
            if type(v) is not Decimal or not v.is_finite() or v < 0:
                raise ValueError("Expected nonnegative decimal Cost")
            if self.coverage != "Complete":
                return None
            amount = v
        number = float(amount)
        if not isfinite(number) or Decimal(str(number)) != amount:
            raise ValueError("Value cannot round-trip")
        return number


@dataclass(frozen=True)
class Projection:
    publication: PublishedStory
    action: ActionKey
    item: str
    before: tuple[tuple[str, str | float], ...]
    status: str | None = None
    metrics: tuple[Metric, ...] = ()

    def stages(self, fields):
        state = dict(self.before)
        check(
            len(state) == len(self.before) and set(state) <= FIELDS.keys() and self.item
        )
        check(len({m.name for m in self.metrics}) == len(self.metrics))
        edits = []
        if self.status is not None:
            options = [
                o["id"] for o in fields["Status"]["options"] if o["name"] == self.status
            ]
            check(len(options) == 1, "unknown-status")
            edits.append(("Status", options[0]))
        for m in self.metrics:
            value = m.number()
            coverage = m.name + " coverage"
            edits.extend(
                [(coverage, "Pending"), (m.name, value), (coverage, m.coverage)]
            )
        check(edits, "empty-update")
        revision = digest(
            [self.publication.model_dump(), self.action.model_dump(), self.item, edits]
        )
        steps = [(None, None, state.copy())]
        for key, value in [(OWNER, "pending-" + revision), *edits, (OWNER, revision)]:
            if state.get(key) == value:
                continue
            if value is None:
                state.pop(key, None)
            else:
                state[key] = value
            steps.append((key, value, state.copy()))
        return steps


def _read(host, item, issue):
    node = host.query(ITEM, id=item)["node"]
    check(node and node["project"]["id"] == host.scope.project)
    content = node["content"]
    check(
        content
        and content["id"] == issue["node_id"]
        and content["repository"]["databaseId"] == host.scope.repository_id
        and content["number"] == issue["number"]
    )
    values = node["fieldValues"]
    check(values["pageInfo"]["hasNextPage"] is False, "partial-item")
    keys = {v: k for k, v in host.scope.fields}
    state = {}
    for entry in values["nodes"]:
        key = keys.get(entry.get("field", {}).get("id"))
        if key:
            check(key not in state)
            state[key] = entry[
                {"TEXT": "text", "NUMBER": "number", "SINGLE_SELECT": "optionId"}[
                    FIELDS[key]
                ]
            ]
    return state


class Projector:
    """latest() reads independently approved publication, action and prior values."""

    def __init__(self, latest):
        self.latest = latest

    def __call__(self, backlog, publication, action):
        def result(status, *proof):
            return ActionResult(
                publication=publication, action=action, status=status, evidence=proof
            )

        host = backlog.host
        try:
            plan = self.latest()
            check(
                plan and plan.publication == publication and plan.action == action,
                "stale",
            )
            fields = host.check()
            issue = backlog.issue(publication.issue)
            steps = plan.stages(fields)
            state = _read(host, plan.item, issue)
            matches = [
                i for i, (_, _, expected) in enumerate(steps) if state == expected
            ]
            check(matches, "manual-edit")
            for i in range(max(matches) + 1, len(steps)):
                name, value, expected = steps[i]
                variables = dict(
                    project=host.scope.project, item=plan.item, field=fields[name]["id"]
                )
                if value is not None:
                    kind = {
                        "SINGLE_SELECT": "singleSelectOptionId",
                        "NUMBER": "number",
                        "TEXT": "text",
                    }[FIELDS[name]]
                    variables["value"] = {kind: value}
                data = dict(query=CLEAR if value is None else SET, variables=variables)
                check(self.latest() == plan, "stale")
                check(_read(host, plan.item, issue) == steps[i - 1][2], "manual-edit")
                try:
                    host._effect(
                        f"field:{steps[-1][2][OWNER]}:{i}",
                        "POST",
                        "graphql",
                        data,
                    )
                except Unavailable as error:
                    if error.reason not in ("unavailable", "already-claimed"):
                        raise
                state = _read(host, plan.item, issue)
                if state == steps[i - 1][2]:
                    return result("pending", "manual-reconcile")
                check(state == expected, "manual-edit")
            check(self.latest() == plan, "stale")
            return result("completed", digest(state))
        except Unavailable as error:
            if error.reason in ("unavailable", "throttled"):
                return result("pending", error.reason, str(error.delay or "manual"))
            return result("failed", error.reason)
        except (
            KeyError,
            AttributeError,
            TypeError,
            IndexError,
            ValueError,
            ArithmeticError,
        ):
            return result("failed", "invalid-projection")


def metrics_preview(raw, pin, board):
    """Keep installed v1 projection usable without the optional v2 codec."""
    try:
        from .metrics_projection import preview
    except ImportError as exc:
        raise RuntimeError("Metrics projection requires Core metrics v2") from exc
    return preview(raw, pin, board)

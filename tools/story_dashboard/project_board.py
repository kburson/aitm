"""Read and edit one stage of a Project 24 Actual/coverage pair."""

from collections.abc import Callable
from dataclasses import dataclass
from json import dumps, loads
from math import isfinite
from time import monotonic

from tools.ci.github_transport import GhTransport

from .board_delivery import REPOSITORY, ItemIdentity, ItemObservation, ItemValue

_OWNER = "kburson"
_READ = """query($id: ID!) {
  node(id: $id) {
    ... on ProjectV2Item {
      id
      isArchived
      project {
        id number
        owner { ... on User { login } }
        statusField: field(name: "Status") {
          ... on ProjectV2SingleSelectField { id }
        }
        actualField: field(name: "Actual") {
          ... on ProjectV2Field { id dataType }
        }
        coverageField: field(name: "Actual coverage") {
          ... on ProjectV2Field { id dataType }
        }
      }
      content {
        ... on Issue { number state repository { nameWithOwner } }
      }
      status: fieldValueByName(name: "Status") {
        ... on ProjectV2ItemFieldSingleSelectValue {
          name field { ... on ProjectV2SingleSelectField { id } }
        }
      }
      actual: fieldValueByName(name: "Actual") {
        ... on ProjectV2ItemFieldNumberValue {
          number field { ... on ProjectV2Field { id } }
        }
      }
      coverage: fieldValueByName(name: "Actual coverage") {
        ... on ProjectV2ItemFieldTextValue {
          text field { ... on ProjectV2Field { id } }
        }
      }
    }
  }
}
"""

_UPDATE = (
    "mutation($input: UpdateProjectV2ItemFieldValueInput!) {"
    "updateProjectV2ItemFieldValue(input: $input) { projectV2Item { id } }}"
)
_CLEAR = (
    "mutation($input: ClearProjectV2ItemFieldValueInput!) {"
    "clearProjectV2ItemFieldValue(input: $input) { projectV2Item { id } }}"
)


@dataclass(frozen=True, slots=True)
class _LiveRow:
    observation: ItemObservation
    project: str
    actual: str
    coverage: str


def _decode(value, expected):
    try:
        row = value["node"]
        project = row["project"]
        issue = row["content"]
        observed = ItemIdentity(
            issue["number"],
            row["id"],
            issue["repository"]["nameWithOwner"],
            project["number"],
        )
        fields = {
            name: project[name + "Field"]["id"]
            for name in ("status", "actual", "coverage")
        }
        if (
            observed != expected
            or project["owner"]["login"] != _OWNER
            or row["isArchived"] is not False
            or issue["state"] != "CLOSED"
            or project["actualField"]["dataType"] != "NUMBER"
            or project["coverageField"]["dataType"] != "TEXT"
            or any(
                row[name] is not None and row[name]["field"]["id"] != field
                for name, field in fields.items()
            )
            or not all(isinstance(field, str) and field for field in fields.values())
        ):
            raise ValueError(
                "Project item identity, completion, or field authority changed"
            )
        status = row["status"]["name"]
        actual = None if row["actual"] is None else row["actual"]["number"]
        coverage = None if row["coverage"] is None else row["coverage"]["text"]
        if (
            status != "Done"
            or actual is not None
            and (type(actual) not in (int, float) or not isfinite(actual))
            or coverage is not None
            and type(coverage) is not str
        ):
            raise ValueError("Project completion or current field value is unavailable")
    except (KeyError, TypeError, AttributeError) as error:
        raise ValueError("Project item or field readback is incomplete") from error
    return _LiveRow(
        ItemObservation(observed, status, ItemValue(actual, coverage)),
        project["id"],
        fields["actual"],
        fields["coverage"],
    )


class GitHubBoardWriter:
    def __init__(
        self,
        transport: GhTransport | None = None,
        *,
        owns_v1: Callable[[ItemIdentity], bool] | None = None,
    ):
        self._ownership = owns_v1
        self._transport = transport or GhTransport.from_cli(REPOSITORY)

    def owns_v1(self, identity: ItemIdentity) -> bool:
        return self._ownership is not None and self._ownership(identity) is True

    def _inspect(self, identity: ItemIdentity) -> _LiveRow:
        if identity.repository != REPOSITORY or identity.project != 24:
            raise ValueError("Incorrect Project 24 authority")
        document = self._transport.graphql(
            _READ, {"id": identity.item_id}, limit=65_536
        )
        return _decode(document, identity)

    def read(self, identity: ItemIdentity) -> ItemObservation:
        return self._inspect(identity).observation

    def set_actual(
        self, identity: ItemIdentity, value: float | None, *, expected: ItemValue
    ) -> None:
        self._update(identity, "actual", "number", value, expected)

    def set_coverage(
        self, identity: ItemIdentity, value: str | None, *, expected: ItemValue
    ) -> None:
        self._update(identity, "coverage", "text", value, expected)

    def _update(self, identity, field, value_key, value, expected):
        if not self.owns_v1(identity):
            raise ValueError("Legacy delivery ownership unverified")
        row = self._inspect(identity)
        if row.observation.value != expected:
            raise ValueError("Project Actual or coverage changed before update")
        selection = {
            "itemId": identity.item_id,
            "projectId": row.project,
            "fieldId": getattr(row, field),
        }
        if value is None:
            query, result_key = _CLEAR, "clearProjectV2ItemFieldValue"
        else:
            selection["value"] = {value_key: value}
            query, result_key = _UPDATE, "updateProjectV2ItemFieldValue"
        body = dumps(
            {"query": query, "variables": {"input": selection}}, allow_nan=False
        ).encode()
        if not self.owns_v1(identity):
            raise ValueError("Legacy delivery ownership unverified")
        response, _ = self._transport._request(
            "POST",
            "graphql",
            monotonic() + 45,
            65_536,
            body,
            parse_graphql_errors=True,
        )
        document = loads(response.body)
        if (
            not isinstance(document, dict)
            or document.get("errors")
            or (document.get("data") or {})
            .get(result_key, {})
            .get("projectV2Item", {})
            .get("id")
            != identity.item_id
        ):
            raise ValueError("Project mutation acknowledgment is unverified")

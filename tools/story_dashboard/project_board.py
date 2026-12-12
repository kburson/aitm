"""Read and edit one stage of a Project 24 Actual/coverage pair."""

from dataclasses import dataclass
from json import dumps, loads
from math import isfinite
from subprocess import run

from .board_delivery import ItemIdentity, ItemObservation, ItemValue

_OWNER = "kburson"
_READ = """
query($id: ID!) {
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


@dataclass(frozen=True, slots=True)
class _LiveRow:
    observation: ItemObservation
    project: str
    actual: str
    coverage: str


def _decode(value, expected):
    try:
        row = value["data"]["node"]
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
    def _inspect(self, identity: ItemIdentity) -> _LiveRow:
        result = run(
            ["gh", "api", "graphql", "--input", "-"],
            input=dumps({"query": _READ, "variables": {"id": identity.item_id}}),
            text=True,
            capture_output=True,
            check=True,
            timeout=45,
        )
        return _decode(loads(result.stdout), identity)

    def read(self, identity: ItemIdentity) -> ItemObservation:
        return self._inspect(identity).observation

    def set_actual(
        self, identity: ItemIdentity, value: float | None, *, expected: ItemValue
    ) -> None:
        self._update(identity, "actual", "--number", value, expected)

    def set_coverage(
        self, identity: ItemIdentity, value: str | None, *, expected: ItemValue
    ) -> None:
        self._update(identity, "coverage", "--text", value, expected)

    def _update(self, identity, field, option, value, expected):
        row = self._inspect(identity)
        if row.observation.value != expected:
            raise ValueError("Project Actual or coverage changed before update")
        run(
            [
                "gh",
                "project",
                "item-edit",
                "--id",
                identity.item_id,
                "--project-id",
                row.project,
                "--field-id",
                getattr(row, field),
                *(["--clear"] if value is None else [option, str(value)]),
            ],
            capture_output=True,
            check=True,
            timeout=45,
        )

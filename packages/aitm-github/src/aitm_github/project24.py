"""Verified Project 24 wire identities. A schema observation never grants write authority."""

from dataclasses import dataclass

from aitm_core.providers.housekeeping import FieldBinding, Hold

PROJECT = "PVT_kwHOABCEY84Bq1hZ"
URL = "https://api.github.com/users/kburson/projectsV2/24"
NODE = "PVTSSF_lAHOABCEY84Bq1hZzhp-w0E"
CHOICES = tuple(
    (label, str(87423120 + i))
    for i, label in enumerate(
        (
            "BLOCKED",
            "Delivered",
            "Discarded",
            "Duplicate",
            "Replaced",
            "Incorporated",
            "Deferred",
        )
    )
)
FIELDS = {
    "disposition": ("Disposition", 444515137, "single_select"),
    "linked-pr": ("Linked pull requests", 441111007, "linked_pull_requests"),
    "size": ("Size", 441112051, "single_select"),
    "estimate": ("Estimate", 441112053, "number"),
    "actual": ("Actual", 441418092, "number"),
    "actual-coverage": ("Actual coverage", 441955755, "text"),
    "cost": ("Cost", 441931755, "number"),
    "blocked": ("Blocked-By", 444508304, "text"),
    "rank": ("Rank", 441171765, "number"),
    "priority": ("Priority", 441112050, "single_select"),
    "status": ("Status", 441111003, "single_select"),
}


def field(rows, key):
    name, number, kind = FIELDS[key]
    if not isinstance(rows, (tuple, list)) or not all(
        isinstance(r, dict) for r in rows
    ):
        raise Hold("missing project fields")
    matches = [r for r in rows if r.get("name") == name or r.get("id") == number]
    if len(matches) != 1:
        raise Hold("ambiguous field")
    row = matches[0]
    if (
        type(row.get("id")) is not int
        or (row.get("id"), row.get("name"), row.get("data_type"))
        != (number, name, kind)
        or key == "disposition"
        and (
            type(row.get("issue_field_id")) is not int
            or row["issue_field_id"] != 49931193
        )
    ):
        raise Hold("field identity or type mismatch")
    return row


def disposition(rows, graphql=None):
    row = field(rows, "disposition")
    try:
        pairs = [(o["name"]["raw"], o["id"]) for o in row["options"]]
        if (
            row["project_url"] != URL
            or row["node_id"] != NODE
            or len(pairs) != len(CHOICES)
            or set(pairs) != set(CHOICES)
        ):
            raise Hold("Disposition schema changed")
        if (
            graphql
            and graphql.get("options")
            and graphql.get("pageInfo", {}).get("hasNextPage") is False
        ):
            other = [(o["name"], o["id"]) for o in graphql["options"]]
            if (
                graphql["id"] != NODE
                or graphql["dataType"].lower() != "single_select"
                or len(other) != len(pairs)
                or set(other) != set(pairs)
            ):
                raise Hold("conflicting complete GraphQL field")
    except (KeyError, TypeError, AttributeError) as error:
        raise Hold("malformed field definition") from error
    return dict(CHOICES)


def item_value(rows):
    row = field(rows, "disposition")
    if "value" not in row:
        raise Hold("omitted Disposition")
    value = row["value"]
    if value is None:
        return None
    try:
        if (value["name"]["raw"], value["id"]) in CHOICES:
            return value["id"]
    except (KeyError, TypeError):
        pass
    raise Hold("unexpected Disposition")


@dataclass(frozen=True)
class MappingApproval:
    install: str
    project: str
    field: int
    version: str
    choices: tuple[tuple[str, str], ...]
    receipt: str


def options(installation, rows, approval, authenticate):
    verified = disposition(rows)
    if (
        not installation
        or not isinstance(approval, MappingApproval)
        or not approval.receipt
        or approval
        != MappingApproval(
            installation,
            PROJECT,
            444515137,
            "v1",
            tuple(verified.items()),
            approval.receipt,
        )
        or authenticate(approval) is not True
    ):
        raise Hold("missing or stale Disposition mapping approval")
    return tuple(
        (k, verified[v])
        for k, v in (
            ("delivered", "Delivered"),
            ("abandoned", "Discarded"),
            ("duplicate", "Duplicate"),
            ("superseded", "Replaced"),
            ("incorporated", "Incorporated"),
        )
    )


@dataclass(frozen=True)
class ProjectBindings:
    repo: str
    items: tuple[tuple[int, str], ...]
    definitions: tuple[dict, ...]

    def lookup(self, target):
        items = dict(self.items)
        if (
            self.repo != "kburson/aitm"
            or target.authority != self.repo
            or target.story not in items
            or not items[target.story]
            or len(items) != len(self.items)
            or len(set(items.values())) != len(items)
            or target.field not in FIELDS
        ):
            raise Hold("foreign Project 24 target")
        row = field(self.definitions, target.field)
        if row.get("project_url") != URL:
            raise Hold("wrong project")
        if target.field == "disposition":
            disposition(self.definitions)
        return FieldBinding(
            target,
            PROJECT,
            items[target.story],
            str(row["id"]),
            row["data_type"],
            target.field
            in {
                "actual",
                "actual-coverage",
                "cost",
                "blocked",
                "rank",
                "priority",
                "status",
            },
        )


def authorized_option(installation, rows, approval, authenticate, outcome):
    """Select only an explicitly authorized terminal resolution."""
    allowed = dict(options(installation, rows, approval, authenticate))
    if outcome not in allowed:
        raise Hold("unsupported terminal resolution")
    return allowed[outcome]

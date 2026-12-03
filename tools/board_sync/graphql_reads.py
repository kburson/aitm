"""Read current board coordinates through typed GitHub GraphQL operations."""

import re
from collections.abc import Callable
from dataclasses import dataclass
from time import monotonic

Query = Callable[[str, dict[str, object]], dict[str, object]]

ISSUES = """
query($endCursor: String, $owner: String!, $name: String!) {
  repository(owner: $owner, name: $name) {
    issues(first: 75, after: $endCursor) {
      totalCount
      pageInfo { endCursor hasNextPage }
      nodes {
        id number state
        issueFieldValues(first: 50) {
          pageInfo { hasNextPage }
          nodes {
            ... on IssueFieldTextValue {
              value
              field { ... on IssueFieldText { id } }
            }
          }
        }
      }
    }
  }
}
"""
HEAD = """
query($owner: String!, $name: String!, $ref: String!) {
  repository(owner: $owner, name: $name) {
    ref(qualifiedName: $ref) { target { oid } }
  }
}
"""
RELATIONSHIPS = (
    """
query($endCursor: String, $owner: String!, $name: String!) {
  repository(owner: $owner, name: $name) {
    issues(first: 40, after: $endCursor) {
      totalCount pageInfo { endCursor hasNextPage }
      nodes {
        number
        blockedBy(first: 40) { """
    + """
          totalCount pageInfo { endCursor hasNextPage }
          nodes { number repository { nameWithOwner } }
        }
      }
    }
  }
}
"""
)
MORE = """
query($issue: ID!, $after: String!) {
  node(id: $issue) {
    ... on Issue {
      id
      blockedBy(first: 100, after: $after) {
        totalCount pageInfo { endCursor hasNextPage }
        nodes { number repository { nameWithOwner } }
      }
    }
  }
}
"""


class GraphQLReadError(RuntimeError):
    """GitHub omitted or changed required board read evidence."""


@dataclass(frozen=True, slots=True)
class _Page:
    nodes: tuple[dict, ...]
    total: int
    cursor: str | None

    @classmethod
    def parse(cls, connection):
        if not isinstance(connection, dict):
            raise ValueError
        nodes = connection.get("nodes")
        total = connection.get("totalCount")
        info = connection.get("pageInfo")
        if (
            not isinstance(nodes, list)
            or not isinstance(info, dict)
            or type(info.get("hasNextPage")) is not bool
            or type(total) is not int
            or total < len(nodes)
            or any(
                not isinstance(node, dict)
                or type(node.get("number")) is not int
                or node["number"] <= 0
                for node in nodes
            )
        ):
            raise ValueError
        cursor = info.get("endCursor") if info["hasNextPage"] else None
        if info["hasNextPage"] and (not isinstance(cursor, str) or not cursor):
            raise ValueError
        return cls(tuple(nodes), total, cursor)


class BoardGraphQLReads:
    """Own exact board query shapes, cursor movement and completeness checks."""

    def __init__(self, repository: str, query: Query):
        owner, name = repository.split("/")
        self._repository = {"owner": owner, "name": name}
        self._query = query

    def branch_head(self, ref: str) -> str:
        try:
            response = self._query(HEAD, {**self._repository, "ref": ref})
            oid = response["repository"]["ref"]["target"]["oid"]
            if isinstance(oid, str) and re.fullmatch(r"[0-9a-f]{40}", oid):
                return oid
        except (KeyError, TypeError):
            pass
        raise GraphQLReadError("GitHub returned no exact ref target")

    def issue_rows(self) -> tuple[dict, ...]:
        return self._issue_pages(ISSUES, "issue list")

    def relationship_rows(self) -> tuple[dict, ...]:
        return self._issue_pages(RELATIONSHIPS, "relationship scan")

    def _issue_pages(self, operation: str, label: str) -> tuple[dict, ...]:
        def read(cursor):
            response = self._query(operation, {**self._repository, "endCursor": cursor})
            return response["repository"]["issues"]

        deadline = monotonic() + 120
        try:
            return self._collect(read(None), read, deadline)
        except (KeyError, TypeError, ValueError) as error:
            raise GraphQLReadError(f"GitHub returned an incomplete {label}") from error

    def dependency_rows(self, issue: str, first: dict) -> tuple[dict, ...]:
        def read(cursor):
            node = self._query(MORE, {"issue": issue, "after": cursor})["node"]
            if node["id"] != issue:
                raise ValueError
            return node["blockedBy"]

        try:
            return self._collect(first, read, monotonic() + 120)
        except (KeyError, TypeError, ValueError) as error:
            raise GraphQLReadError(
                "GitHub returned incomplete nested relationship data"
            ) from error

    @staticmethod
    def _collect(first, read, deadline: float) -> tuple[dict, ...]:
        page = _Page.parse(first)
        total = page.total
        nodes = []
        cursors = set()
        for page_number in range(1, 101):
            nodes.extend(page.nodes)
            if page.total != total or len(nodes) > total or monotonic() >= deadline:
                raise ValueError
            if page.cursor is None:
                if (
                    total != len(nodes)
                    or len({node["number"] for node in nodes}) != total
                ):
                    raise ValueError
                return tuple(nodes)
            if (
                page_number == 100
                or page.cursor in cursors
                or not page.nodes
                or len(nodes) == total
            ):
                raise ValueError
            cursors.add(page.cursor)
            page = _Page.parse(read(page.cursor))
        raise ValueError

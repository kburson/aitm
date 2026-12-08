"""Bounded, named GraphQL mutations for the planning branch and issue board."""

import base64
import json
import re
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from time import monotonic

from tools.ci.github_transport import GhTransport, Runner, _json, run_bounded

COMMIT = """
mutation($input: CreateCommitOnBranchInput!) {
  createCommitOnBranch(input: $input) { commit { oid } }
}
"""
SET_FIELD = """
mutation($issue: ID!, $field: ID!, $text: String!) {
  setIssueFieldValue(input: {
    issueId: $issue, issueFields: [{fieldId: $field, textValue: $text}]
  }) {
    issue { id }
    issueFieldValues {
      ... on IssueFieldTextValue { value field { ... on IssueFieldText { id } } }
    }
  }
}
"""
CLEAR_FIELD = """
mutation($issue: ID!, $field: ID!) {
  deleteIssueFieldValue(input: {issueId: $issue, fieldId: $field}) {
    issue { id }
    success
  }
}
"""


ADD = """
mutation($issue: ID!, $blocker: ID!) {
  addBlockedBy(input: {issueId: $issue, blockingIssueId: $blocker}) {
    issue { id } blockingIssue { id }
  }
}
"""
REMOVE = ADD.replace("addBlockedBy", "removeBlockedBy")


class GraphQLMutationError(RuntimeError):
    """A response could not confirm the requested GitHub mutation."""


class MutationMismatch(GraphQLMutationError):
    """The provider response did not match the requested coordinates or value."""


class StalePlanningHead(GraphQLMutationError):
    """GitHub refused the expected-head precondition before committing."""


@dataclass(frozen=True, slots=True)
class CommitReceipt:
    oid: str


@dataclass(frozen=True, slots=True)
class FieldReceipt:
    issue: str
    field: str
    text: str | None


@dataclass(frozen=True, slots=True)
class DependencyReceipt:
    issue: str
    blocker: str
    added: bool


class BoardGraphQLWrites(GhTransport):
    """Own the exact Board mutations and confirmation of their returned results."""

    def __init__(
        self,
        executable: str | Path,
        repository: str,
        token: str,
        *,
        runner: Runner = run_bounded,
        max_bytes: int = 16 * 1024 * 1024,
        timeout: float = 120,
    ):
        super().__init__(
            executable,
            repository,
            token,
            runner=runner,
            max_bytes=max_bytes,
            timeout=timeout,
        )

    def _mutation(
        self, query: str, variables: Mapping[str, object], operation: str
    ) -> dict[str, object]:
        payload = json.dumps(
            {"query": query, "variables": dict(variables)}, allow_nan=False
        )
        # gh emits the structured GraphQL body before exiting with status 1.
        response, _ = self._request(
            "POST",
            "graphql",
            monotonic() + self._timeout,
            self._max_bytes,
            payload.encode(),
            parse_graphql_errors=True,
        )
        document = _json(response.body)
        if not isinstance(document, dict):
            raise GraphQLMutationError(
                "GitHub returned an invalid GraphQL mutation response"
            )
        data, errors = document.get("data"), document.get("errors", [])
        if response.returncode or errors != []:
            if (
                operation == "createCommitOnBranch"
                and (data is None or data == {operation: None})
                and isinstance(errors, list)
                and errors
                and all(
                    isinstance(error, dict)
                    and error.get("type") == "STALE_DATA"
                    and error.get("path") == [operation]
                    for error in errors
                )
            ):
                raise StalePlanningHead(
                    "Planning changed since the expected commit head"
                )
            raise GraphQLMutationError("GitHub returned a GraphQL mutation error")
        result = data.get(operation) if isinstance(data, dict) else None
        if not isinstance(result, dict):
            raise MutationMismatch(f"GitHub did not confirm {operation}")
        return result

    def commit_files(
        self, ref: str, expected_head: str, files: Mapping[str, str], message: str
    ) -> CommitReceipt:
        if not ref.startswith("refs/heads/") or ref == "refs/heads/":
            raise ValueError("Expected a planning branch ref")
        if not re.fullmatch(r"[0-9a-f]{40}", expected_head):
            raise ValueError("Expected an exact planning head object ID")
        payload = {
            "branch": {
                "repositoryNameWithOwner": self._repository,
                "branchName": ref.removeprefix("refs/heads/"),
            },
            "expectedHeadOid": expected_head,
            "message": {"headline": message},
            "fileChanges": {
                "additions": [
                    {
                        "path": path,
                        "contents": base64.b64encode(content.encode()).decode(),
                    }
                    for path, content in sorted(files.items())
                ]
            },
        }
        result = self._mutation(COMMIT, {"input": payload}, "createCommitOnBranch")
        commit = result.get("commit")
        oid = commit.get("oid") if isinstance(commit, dict) else None
        if not isinstance(oid, str) or not re.fullmatch(r"[0-9a-f]{40}", oid):
            raise MutationMismatch("GitHub did not return an exact planning commit")
        return CommitReceipt(oid)

    def set_field(self, issue: str, field: str, text: str) -> FieldReceipt:
        result = self._mutation(
            SET_FIELD,
            {"issue": issue, "field": field, "text": text},
            "setIssueFieldValue",
        )
        values = result.get("issueFieldValues")
        matches = (
            [
                value
                for value in values
                if isinstance(value, dict) and value.get("field") == {"id": field}
            ]
            if isinstance(values, list)
            else []
        )
        if result.get("issue") != {"id": issue} or matches != [
            {"value": text, "field": {"id": field}}
        ]:
            raise MutationMismatch(
                f"GitHub did not confirm the Blocked-By update for {issue}"
            )
        return FieldReceipt(issue, field, text)

    def clear_field(self, issue: str, field: str) -> FieldReceipt:
        result = self._mutation(
            CLEAR_FIELD, {"issue": issue, "field": field}, "deleteIssueFieldValue"
        )
        if result.get("issue") != {"id": issue} or result.get("success") is not True:
            raise MutationMismatch(
                f"GitHub did not confirm the Blocked-By update for {issue}"
            )
        return FieldReceipt(issue, field, None)

    def add_dependency(self, issue: str, blocker: str) -> DependencyReceipt:
        return self._dependency(ADD, "addBlockedBy", issue, blocker, added=True)

    def remove_dependency(self, issue: str, blocker: str) -> DependencyReceipt:
        return self._dependency(REMOVE, "removeBlockedBy", issue, blocker, added=False)

    def _dependency(
        self, query: str, operation: str, issue: str, blocker: str, *, added: bool
    ) -> DependencyReceipt:
        result = self._mutation(query, {"issue": issue, "blocker": blocker}, operation)
        if result != {"issue": {"id": issue}, "blockingIssue": {"id": blocker}}:
            raise MutationMismatch(
                f"GitHub did not confirm the relationship change for {issue}"
            )
        return DependencyReceipt(issue, blocker, added)

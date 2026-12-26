Round 3/20 of the SAME #1457 source XPR. NO tools, shell, files, external access, delegation or tool requests. Codex author, Grok 4.7 High reviewer. The first request lacked a verdict. All 6 ordered chunks are exact concatenable bytes of full-1.diff for head cefec159c90944f6863cea0654e8423705509b17 against base 8620726aa297177c963ebdc5da6d9f9e75466b2d.
Transmission only. Retain part 2 of 6 for the final review. Reply only with ACK-2 and the last sentinel, without analysis or tools. Do not attempt verdict until all six parts have arrived and I explicitly request it.
BEGIN-2
diff --git a/tools/board_sync/graphql_reads.py b/tools/board_sync/graphql_reads.py
new file mode 100644
index 0000000000000000000000000000000000000000..596d029aeb3f85558479b2a028d82a8175ca0d83
--- /dev/null
+++ b/tools/board_sync/graphql_reads.py
@@ -0,0 +1,185 @@
+"""Read current board coordinates through typed GitHub GraphQL operations."""
+
+import re
+from collections.abc import Callable
+from dataclasses import dataclass
+from time import monotonic
+
+Query = Callable[[str, dict[str, object]], dict[str, object]]
+
+ISSUES = """
+query($endCursor: String, $owner: String!, $name: String!) {
+  repository(owner: $owner, name: $name) {
+    issues(first: 75, after: $endCursor) {
+      totalCount
+      pageInfo { endCursor hasNextPage }
+      nodes {
+        id number state
+        issueFieldValues(first: 50) {
+          pageInfo { hasNextPage }
+          nodes {
+            ... on IssueFieldTextValue {
+              value
+              field { ... on IssueFieldText { id } }
+            }
+          }
+        }
+      }
+    }
+  }
+}
+"""
+HEAD = """
+query($owner: String!, $name: String!, $ref: String!) {
+  repository(owner: $owner, name: $name) {
+    ref(qualifiedName: $ref) { target { oid } }
+  }
+}
+"""
+RELATIONSHIPS = (
+    """
+query($endCursor: String, $owner: String!, $name: String!) {
+  repository(owner: $owner, name: $name) {
+    issues(first: 40, after: $endCursor) {
+      totalCount pageInfo { endCursor hasNextPage }
+      nodes {
+        number
+        blockedBy(first: 40) { """
+    + """
+          totalCount pageInfo { endCursor hasNextPage }
+          nodes { number repository { nameWithOwner } }
+        }
+      }
+    }
+  }
+}
+"""
+)
+MORE = """
+query($issue: ID!, $after: String!) {
+  node(id: $issue) {
+    ... on Issue {
+      id
+      blockedBy(first: 100, after: $after) {
+        totalCount pageInfo { endCursor hasNextPage }
+        nodes { number repository { nameWithOwner } }
+      }
+    }
+  }
+}
+"""
+
+
+class GraphQLReadError(RuntimeError):
+    """GitHub omitted or changed required board read evidence."""
+
+
+@dataclass(frozen=True, slots=True)
+class _Page:
+    nodes: tuple[dict, ...]
+    total: int
+    cursor: str | None
+
+    @classmethod
+    def parse(cls, connection):
+        if not isinstance(connection, dict):
+            raise ValueError
+        nodes = connection.get("nodes")
+        total = connection.get("totalCount")
+        info = connection.get("pageInfo")
+        if (
+            not isinstance(nodes, list)
+            or not isinstance(info, dict)
+            or type(info.get("hasNextPage")) is not bool
+            or type(total) is not int
+            or total < len(nodes)
+            or any(
+                not isinstance(node, dict)
+                or type(node.get("number")) is not int
+                or node["number"] <= 0
+                for node in nodes
+            )
+        ):
+            raise ValueError
+        cursor = info.get("endCursor") if info["hasNextPage"] else None
+        if info["hasNextPage"] and (not isinstance(cursor, str) or not cursor):
+            raise ValueError
+        return cls(tuple(nodes), total, cursor)
+
+
+class BoardGraphQLReads:
+    """Own exact board query shapes, cursor movement and completeness checks."""
+
+    def __init__(self, repository: str, query: Query):
+        owner, name = repository.split("/")
+        self._repository = {"owner": owner, "name": name}
+        self._query = query
+
+    def branch_head(self, ref: str) -> str:
+        try:
+            response = self._query(HEAD, {**self._repository, "ref": ref})
+            oid = response["repository"]["ref"]["target"]["oid"]
+            if isinstance(oid, str) and re.fullmatch(r"[0-9a-f]{40}", oid):
+                return oid
+        except (KeyError, TypeError):
+            pass
+        raise GraphQLReadError("GitHub returned no exact ref target")
+
+    def issue_rows(self) -> tuple[dict, ...]:
+        return self._issue_pages(ISSUES, "issue list")
+
+    def relationship_rows(self) -> tuple[dict, ...]:
+        return self._issue_pages(RELATIONSHIPS, "relationship scan")
+
+    def _issue_pages(self, operation: str, label: str) -> tuple[dict, ...]:
+        def read(cursor):
+            response = self._query(operation, {**self._repository, "endCursor": cursor})
+            return response["repository"]["issues"]
+
+        deadline = monotonic() + 120
+        try:
+            return self._collect(read(None), read, deadline)
+        except (KeyError, TypeError, ValueError) as error:
+            raise GraphQLReadError(f"GitHub returned an incomplete {label}") from error
+
+    def dependency_rows(self, issue: str, first: dict) -> tuple[dict, ...]:
+        def read(cursor):
+            node = self._query(MORE, {"issue": issue, "after": cursor})["node"]
+            if node["id"] != issue:
+                raise ValueError
+            return node["blockedBy"]
+
+        try:
+            return self._collect(first, read, monotonic() + 120)
+        except (KeyError, TypeError, ValueError) as error:
+            raise GraphQLReadError(
+                "GitHub returned incomplete nested relationship data"
+            ) from error
+
+    @staticmethod
+    def _collect(first, read, deadline: float) -> tuple[dict, ...]:
+        page = _Page.parse(first)
+        total = page.total
+        nodes = []
+        cursors = set()
+        for page_number in range(1, 101):
+            nodes.extend(page.nodes)
+            if page.total != total or len(nodes) > total or monotonic() >= deadline:
+                raise ValueError
+            if page.cursor is None:
+                if (
+                    total != len(nodes)
+                    or len({node["number"] for node in nodes}) != total
+                ):
+                    raise ValueError
+                return tuple(nodes)
+            if (
+                page_number == 100
+                or page.cursor in cursors
+                or not page.nodes
+                or len(nodes) == total
+            ):
+                raise ValueError
+            cursors.add(page.cursor)
+            page = _Page.parse(read(page.cursor))
+        raise ValueError
diff --git a/tools/board_sync/graphql_writes.py b/tools/board_sync/graphql_writes.py
new file mode 100644
index 0000000000000000000000000000000000000000..7d40971777eb99877f5f219e2b32d7d9059afc1e
--- /dev/null
+++ b/tools/board_sync/graphql_writes.py
@@ -0,0 +1,225 @@
+"""Bounded, named GraphQL mutations for the planning branch and issue board."""
+
+import base64
+import json
+import re
+from collections.abc import Mapping
+from dataclasses import dataclass
+from pathlib import Path
+from time import monotonic
+
+from tools.ci.github_transport import GhTransport, Runner, _json, run_bounded
+
+COMMIT = """
+mutation($input: CreateCommitOnBranchInput!) {
+  createCommitOnBranch(input: $input) { commit { oid } }
+}
+"""
+SET_FIELD = """
+mutation($issue: ID!, $field: ID!, $text: String!) {
+  setIssueFieldValue(input: {
+    issueId: $issue, issueFields: [{fieldId: $field, textValue: $text}]
+  }) {
+    issue { id }
+    issueFieldValues {
+      ... on IssueFieldTextValue { value field { ... on IssueFieldText { id } } }
+    }
+  }
+}
+"""
+CLEAR_FIELD = """
+mutation($issue: ID!, $field: ID!) {
+  deleteIssueFieldValue(input: {issueId: $issue, fieldId: $field}) {
+    issue { id }
+    success
+  }
+}
+"""
+
+
+ADD = """
+mutation($issue: ID!, $blocker: ID!) {
+  addBlockedBy(input: {issueId: $issue, blockingIssueId: $blocker}) {
+    issue { id } blockingIssue { id }
+  }
+}
+"""
+REMOVE = ADD.replace("addBlockedBy", "removeBlockedBy")
+
+
+class GraphQLMutationError(RuntimeError):
+    """A response could not confirm the requested GitHub mutation."""
+
+
+class MutationMismatch(GraphQLMutationError):
+    """The provider response did not match the requested coordinates or value."""
+
+
+class StalePlanningHead(GraphQLMutationError):
+    """GitHub refused the expected-head precondition before committing."""
+
+
+@dataclass(frozen=True, slots=True)
+class CommitReceipt:
+    oid: str
+
+
+@dataclass(frozen=True, slots=True)
+class FieldReceipt:
+    issue: str
+    field: str
+    text: str | None
+
+
+@dataclass(frozen=True, slots=True)
+class DependencyReceipt:
+    issue: str
+    blocker: str
+    added: bool
+
+
+class BoardGraphQLWrites(GhTransport):
+    """Own the exact Board mutations and confirmation of their returned results."""
+
+    def __init__(
+        self,
+        executable: str | Path,
+        repository: str,
+        token: str,
+        *,
+        runner: Runner = run_bounded,
+        max_bytes: int = 16 * 1024 * 1024,
+        timeout: float = 120,
+    ):
+        super().__init__(
+            executable,
+            repository,
+            token,
+            runner=runner,
+            max_bytes=max_bytes,
+            timeout=timeout,
+        )
+
+    def _mutation(
+        self, query: str, variables: Mapping[str, object], operation: str
+    ) -> dict[str, object]:
+        payload = json.dumps(
+            {"query": query, "variables": dict(variables)}, allow_nan=False
+        )
+        # gh emits the structured GraphQL body before exiting with status 1.
+        response, _ = self._request(
+            "POST",
+            "graphql",
+            monotonic() + self._timeout,
+            self._max_bytes,
+            payload.encode(),
+            parse_graphql_errors=True,
+        )
+        document = _json(response.body)
+        if not isinstance(document, dict):
+            raise GraphQLMutationError(
+                "GitHub returned an invalid GraphQL mutation response"
+            )
+        data, errors = document.get("data"), document.get("errors", [])
+        if response.returncode or errors != []:
+            if (
+                operation == "createCommitOnBranch"
+                and (data is None or data == {operation: None})
+                and isinstance(errors, list)
+                and errors
+                and all(
+                    isinstance(error, dict)
+                    and error.get("type") == "STALE_DATA"
+                    and error.get("path") == [operation]
+                    for error in errors
+                )
+            ):
+                raise StalePlanningHead(
+                    "Planning changed since the expected commit head"
+                )
+            raise GraphQLMutationError("GitHub returned a GraphQL mutation error")
+        result = data.get(operation) if isinstance(data, dict) else None
+        if not isinstance(result, dict):
+            raise MutationMismatch(f"GitHub did not confirm {operation}")
+        return result
+
+    def commit_files(
+        self, ref: str, expected_head: str, files: Mapping[str, str], message: str
+    ) -> CommitReceipt:
+        if not ref.startswith("refs/heads/") or ref == "refs/heads/":
+            raise ValueError("Expected a planning branch ref")
+        if not re.fullmatch(r"[0-9a-f]{40}", expected_head):
+            raise ValueError("Expected an exact planning head object ID")
+        payload = {
+            "branch": {
+                "repositoryNameWithOwner": self._repository,
+                "branchName": ref.removeprefix("refs/heads/"),
+            },
+            "expectedHeadOid": expected_head,
+            "message": {"headline": message},
+            "fileChanges": {
+                "additions": [
+                    {
+                        "path": path,
+                        "contents": base64.b64encode(content.encode()).decode(),
+                    }
+                    for path, content in sorted(files.items())
+                ]
+            },
+        }
+        result = self._mutation(COMMIT, {"input": payload}, "createCommitOnBranch")
+        commit = result.get("commit")
+        oid = commit.get("oid") if isinstance(commit, dict) else None
+        if not isinstance(oid, str) or not re.fullmatch(r"[0-9a-f]{40}", oid):
+            raise MutationMismatch("GitHub did not return an exact planning commit")
+        return CommitReceipt(oid)
+
+    def set_field(self, issue: str, field: str, text: str) -> FieldReceipt:
+        result = self._mutation(
+            SET_FIELD,
+            {"issue": issue, "field": field, "text": text},
+            "setIssueFieldValue",
+        )
+        values = result.get("issueFieldValues")
+        matches = (
+            [
+                value
+                for value in values
+                if isinstance(value, dict) and value.get("field") == {"id": field}
+            ]
+            if isinstance(values, list)
+            else []
+        )
+        if result.get("issue") != {"id": issue} or matches != [
+            {"value": text, "field": {"id": field}}
+        ]:
+            raise MutationMismatch(
+                f"GitHub did not confirm the Blocked-By update for {issue}"
+            )
+        return FieldReceipt(issue, field, text)
+
+    def clear_field(self, issue: str, field: str) -> FieldReceipt:
+        result = self._mutation(
+            CLEAR_FIELD, {"issue": issue, "field": field}, "deleteIssueFieldValue"
+        )
+        if result.get("issue") != {"id": issue} or result.get("success") is not True:
+            raise MutationMismatch(
+                f"GitHub did not confirm the Blocked-By update for {issue}"
+            )
+        return FieldReceipt(issue, field, None)
+
+    def add_dependency(self, issue: str, blocker: str) -> DependencyReceipt:
+        return self._dependency(ADD, "addBlockedBy", issue, blocker, added=True)
+
+    def remove_dependency(self, issue: str, blocker: str) -> DependencyReceipt:
+        return self._dependency(REMOVE, "removeBlockedBy", issue, blocker, added=False)
+
+    def _dependency(
+        self, query: str, operation: str, issue: str, blocker: str, *, added: bool
+    ) -> DependencyReceipt:
+        result = self._mutation(query, {"issue": issue, "blocker": blocker}, operation)
+        if result != {"issue": {"id": issue}, "blockingIssue": {"id": blocker}}:
+            raise MutationMismatch(
+                f"GitHub did not confirm the relationship change for {issue}"
+            )
+        return DependencyReceipt(issue, blocker, added)
END-PART-2-cefec159c90944f6863cea0654e8423705509b17

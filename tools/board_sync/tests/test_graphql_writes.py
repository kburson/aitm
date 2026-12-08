import json
import unittest
from unittest.mock import Mock, call, patch

from tools.board_sync import graphql_writes as mutations
from tools.board_sync import local_sync
from tools.ci.github_transport import GitHubTransportError, ProcessOutput

REPOSITORY = "example/board"
BRANCH = "refs/heads/planning"
EXPECTED = "a" * 40
COMMITTED = "b" * 40
ISSUE = "dependent-node"
FIELD = "field-node"
BLOCKER = "blocker-node"


class GraphQLWritesTests(unittest.TestCase):
    def client(self, body, *, returncode=0, status=200):
        calls = []

        def run(argv, *, body: bytes, credentials, timeout, limit):
            self.assertEqual(
                argv,
                (
                    "/fixture/gh",
                    "api",
                    "--hostname",
                    "github.com",
                    "--include",
                    "--method",
                    "POST",
                    "--input",
                    "-",
                    "--",
                    "graphql",
                ),
            )
            self.assertEqual(credentials["GH_TOKEN"], "fixture-token")
            self.assertGreater(timeout, 0)
            self.assertLessEqual(timeout, 120)
            self.assertGreater(limit, 0)
            calls.append(json.loads(body))
            return output

        output = ProcessOutput(
            returncode,
            f"HTTP/2 {status} status\r\n\r\n".encode() + json.dumps(body).encode(),
        )
        return mutations.BoardGraphQLWrites(
            "/fixture/gh", REPOSITORY, "fixture-token", runner=run
        ), calls

    def test_commit_pins_expected_head_and_sorted_exact_contents(self):
        client, calls = self.client(
            {"data": {"createCommitOnBranch": {"commit": {"oid": COMMITTED}}}}
        )
        self.assertEqual(
            client.commit_files(BRANCH, EXPECTED, {"z": "last", "a": "é\r\n"}, "sync"),
            mutations.CommitReceipt(COMMITTED),
        )
        self.assertEqual(
            calls,
            [
                {
                    "query": mutations.COMMIT,
                    "variables": {
                        "input": {
                            "branch": {
                                "repositoryNameWithOwner": REPOSITORY,
                                "branchName": "planning",
                            },
                            "expectedHeadOid": EXPECTED,
                            "message": {"headline": "sync"},
                            "fileChanges": {
                                "additions": [
                                    {"path": "a", "contents": "w6kNCg=="},
                                    {"path": "z", "contents": "bGFzdA=="},
                                ]
                            },
                        }
                    },
                }
            ],
        )

    def test_stale_commit_is_typed_and_cannot_retry_inside_adapter(self):
        for returncode in (0, 1):
            with self.subTest(returncode=returncode):
                client, calls = self.client(
                    {
                        "data": {"createCommitOnBranch": None},
                        "errors": [
                            {
                                "type": "STALE_DATA",
                                "path": ["createCommitOnBranch"],
                                "message": "provider detail",
                            }
                        ],
                    },
                    returncode=returncode,
                )
                with self.assertRaises(mutations.StalePlanningHead) as raised:
                    client.commit_files(BRANCH, EXPECTED, {"a": "before"}, "sync")
                self.assertNotIn("provider detail", str(raised.exception))
                self.assertEqual(len(calls), 1)

    def test_commit_never_accepts_partial_or_unconfirmed_result(self):
        body = {"data": {"createCommitOnBranch": {"commit": {"oid": COMMITTED}}}}
        for document, code in (
            ({**body, "errors": [{"type": "FORBIDDEN"}]}, 0),
            (body, 1),
        ):
            with self.subTest(document=document, code=code):
                client, _ = self.client(document, returncode=code)
                with self.assertRaises(mutations.GraphQLMutationError):
                    client.commit_files(BRANCH, EXPECTED, {"a": "before"}, "sync")

    def test_field_set_and_clear_use_exact_values_and_return_receipts(self):
        values = {"value": "#3", "field": {"id": FIELD}}
        client, calls = self.client(
            {
                "data": {
                    "setIssueFieldValue": {
                        "issue": {"id": ISSUE},
                        "issueFieldValues": [values],
                    }
                }
            }
        )
        self.assertEqual(
            client.set_field(ISSUE, FIELD, "#3"),
            mutations.FieldReceipt(ISSUE, FIELD, "#3"),
        )
        self.assertEqual(
            calls,
            [
                {
                    "query": mutations.SET_FIELD,
                    "variables": {"issue": ISSUE, "field": FIELD, "text": "#3"},
                }
            ],
        )
        client, calls = self.client(
            {
                "data": {
                    "deleteIssueFieldValue": {"issue": {"id": ISSUE}, "success": True}
                }
            }
        )
        self.assertEqual(
            client.clear_field(ISSUE, FIELD), mutations.FieldReceipt(ISSUE, FIELD, None)
        )
        self.assertEqual(
            calls,
            [
                {
                    "query": mutations.CLEAR_FIELD,
                    "variables": {"issue": ISSUE, "field": FIELD},
                }
            ],
        )

    def test_field_mismatch_unsuccessful_and_missing_results_refuse(self):
        items = (
            (
                "set_field",
                {
                    "setIssueFieldValue": {
                        "issue": {"id": ISSUE},
                        "issueFieldValues": [{"field": {"id": FIELD}, "value": "#4"}],
                    }
                },
                (ISSUE, FIELD, "#3"),
            ),
            (
                "clear_field",
                {"deleteIssueFieldValue": {"issue": {"id": ISSUE}, "success": False}},
                (ISSUE, FIELD),
            ),
            ("clear_field", {}, (ISSUE, FIELD)),
        )
        for operation, data, args in items:
            with self.subTest(operation=operation, data=data):
                client, _ = self.client({"data": data})
                with self.assertRaises(mutations.GraphQLMutationError):
                    getattr(client, operation)(*args)

    def test_field_rate_limit_and_dependency_transient_failure_are_typed(self):
        cases = (
            ("set_field", (ISSUE, FIELD, "#3"), 429, "rate-limit"),
            ("add_dependency", (ISSUE, BLOCKER), 503, "provider"),
            ("remove_dependency", (ISSUE, BLOCKER), 503, "provider"),
        )
        for operation, args, status, kind in cases:
            with self.subTest(operation=operation):
                client, calls = self.client({}, returncode=1, status=status)
                with self.assertRaises(GitHubTransportError) as raised:
                    getattr(client, operation)(*args)
                self.assertEqual(raised.exception.kind, kind)
                self.assertEqual(raised.exception.status, status)
                self.assertEqual(len(calls), 1)

    def test_dependencies_preserve_orientation_and_refuse_mismatched_response(self):
        for added, operation, field, query in (
            (True, "add_dependency", "addBlockedBy", mutations.ADD),
            (False, "remove_dependency", "removeBlockedBy", mutations.REMOVE),
        ):
            with self.subTest(operation=operation):
                body = {"issue": {"id": ISSUE}, "blockingIssue": {"id": BLOCKER}}
                client, calls = self.client({"data": {field: body}})
                self.assertEqual(
                    getattr(client, operation)(ISSUE, BLOCKER),
                    mutations.DependencyReceipt(ISSUE, BLOCKER, added),
                )
                self.assertEqual(
                    calls,
                    [
                        {
                            "query": query,
                            "variables": {"issue": ISSUE, "blocker": BLOCKER},
                        }
                    ],
                )
                client, _ = self.client(
                    {"data": {field: {**body, "blockingIssue": {"id": ISSUE}}}}
                )
                with self.assertRaises(mutations.GraphQLMutationError):
                    getattr(client, operation)(ISSUE, BLOCKER)

    def test_normal_board_client_reuses_one_bound_mutation_adapter(self):
        operations = Mock(spec=mutations.BoardGraphQLWrites)
        operations.commit_files.return_value = mutations.CommitReceipt(COMMITTED)
        github = local_sync.GitHub(REPOSITORY, BRANCH, FIELD)
        github.pace_write = Mock()
        with patch.object(
            mutations.BoardGraphQLWrites, "from_cli", return_value=operations
        ) as factory:
            self.assertEqual(
                github.commit_files(EXPECTED, {"a": "text"}, "sync"), COMMITTED
            )
            github.write_blockers(ISSUE, "#3")
            github.write_blockers(ISSUE, None)
            github.change_relationship(ISSUE, BLOCKER, add=True)
            github.change_relationship(ISSUE, BLOCKER, add=False)
        factory.assert_called_once_with(REPOSITORY)
        self.assertEqual(
            operations.method_calls,
            [
                call.commit_files(BRANCH, EXPECTED, {"a": "text"}, "sync"),
                call.set_field(ISSUE, FIELD, "#3"),
                call.clear_field(ISSUE, FIELD),
                call.add_dependency(ISSUE, BLOCKER),
                call.remove_dependency(ISSUE, BLOCKER),
            ],
        )
        self.assertEqual(github.pace_write.call_count, 4)

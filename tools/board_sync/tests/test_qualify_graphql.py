"""Credentialless qualification of exact GraphQL reads, writes and cleanup."""

import hashlib
import io
import json
import unittest
from contextlib import redirect_stderr
from unittest.mock import patch

from tools.board_sync import graphql_reads, graphql_writes, qualify_graphql
from tools.ci.github_transport import ProcessOutput

REPOSITORY = "fixtures/board"
REF = "refs/heads/graphql-check"
BEFORE = "a" * 40
PROBE_HEAD = "b" * 40
RESTORED = "c" * 40
ISSUES = ((17, "target-node"), (29, "probe-node"), (41, "baseline-node"))
TOKEN = "fixture-credential"
APPROVAL = {
    "schema": "aitm.graphql-qualification/v1",
    "exclusive_fixture": True,
    "accept_branch_history": True,
    "repository": REPOSITORY,
    "repository_id": "repository-node",
    "branch": REF,
    "expected_head": BEFORE,
    "file_before": "original \r\n",
    "target": {"number": 17, "id": "target-node"},
    "probe_blocker": {"number": 29, "id": "probe-node"},
    "baseline_blocker": {"number": 41, "id": "baseline-node"},
    "field_id": "field-node",
    "field_before": "original field",
}


def approved(document=APPROVAL):
    raw = json.dumps(document).encode()
    return raw, hashlib.sha256(raw).hexdigest()


class QualificationTests(unittest.TestCase):
    def test_manifest_rejects_unapproved_or_overbroad_coordinates(self):
        raw, digest = approved()
        self.assertEqual(
            qualify_graphql.Approval.parse(raw, digest).repository, REPOSITORY
        )
        with self.assertRaisesRegex(qualify_graphql.QualificationError, "digest"):
            qualify_graphql.Approval.parse(raw + b" ", digest)
        for changes in (
            {"repository": "Kburson/AITM"},
            {"branch": "refs/heads/trunk"},
            {"field_before": "#29"},
            {"probe_blocker": APPROVAL["baseline_blocker"]},
            {"unexpected_target": "anything"},
        ):
            with (
                self.subTest(changes=changes),
                self.assertRaises(qualify_graphql.QualificationError),
            ):
                qualify_graphql.Approval.parse(*approved({**APPROVAL, **changes}))

    def test_cli_blocks_missing_qualification_token_before_transport(self):
        raw, digest = approved()
        error = io.StringIO()
        with (
            patch.object(
                qualify_graphql.sys, "stdin", io.TextIOWrapper(io.BytesIO(raw))
            ),
            patch.dict(
                qualify_graphql.os.environ, {"GH_TOKEN": "ambient-token"}, clear=True
            ),
            patch.object(qualify_graphql, "BoardGraphQLWrites") as transport,
            redirect_stderr(error),
        ):
            self.assertNotEqual(
                qualify_graphql.main(
                    ["--gh", "/fixture/gh", "--approval-sha256", digest, "--apply"]
                ),
                0,
            )
        transport.assert_not_called()
        self.assertIn("qualification credential", error.getvalue())
        self.assertNotIn("ambient-token", error.getvalue())

    def probe(self, *, state=None):
        fixture = Fixture(self, state=state or {})
        client = graphql_writes.BoardGraphQLWrites(
            "/fixture/gh", REPOSITORY, TOKEN, runner=fixture
        )
        approval = qualify_graphql.Approval.parse(*approved())
        return qualify_graphql.Qualification(approval, client), fixture

    def test_preflight_follows_exact_outer_cursor_and_ref_without_mutation(self):
        probe, fixture = self.probe()
        probe.run(apply=False)
        self.assertEqual(fixture.issue_cursors, [None, "issue-2", "issue-3"])
        self.assertEqual(fixture.mutations, [])
        self.assertEqual(fixture.head, BEFORE)

    def test_stale_mapping_or_missing_capability_stops_before_mutation(self):
        for state in (
            {"repo_id": "stale"},
            {"target_id": "foreign"},
            {"unknown_issue_row": True},
            {"can_set": False},
            {"head": "d" * 40},
            {"nested_repository": "foreign/repo"},
        ):
            with self.subTest(state=state):
                probe, fixture = self.probe(state=state)
                with self.assertRaises(qualify_graphql.QualificationError):
                    probe.run(apply=True)
                self.assertEqual(fixture.mutations, [])

    def test_exact_mutation_readbacks_restore_all_known_fixture_state(self):
        probe, fixture = self.probe()
        receipt = probe.run(apply=True)
        self.assertEqual(fixture.nested_cursors, ["dependency-2", "dependency-2"])
        self.assertEqual(
            fixture.mutations,
            [
                "setIssueFieldValue",
                "deleteIssueFieldValue",
                "setIssueFieldValue",
                "addBlockedBy",
                "removeBlockedBy",
                "createCommitOnBranch",
                "stale: createCommitOnBranch",
                "createCommitOnBranch",
            ],
        )
        self.assertEqual(fixture.field, APPROVAL["field_before"])
        self.assertEqual(fixture.blockers, [41])
        self.assertEqual(fixture.blobs[RESTORED], APPROVAL["file_before"])
        self.assertEqual(fixture.head, RESTORED)
        self.assertEqual(receipt.restored_head, RESTORED)

    def test_unacknowledged_field_change_is_observed_and_restored(self):
        probe, fixture = self.probe(state={"lost_field_response": True})
        with self.assertRaises(graphql_writes.GraphQLMutationError):
            probe.run(apply=True)
        self.assertEqual(fixture.field, APPROVAL["field_before"])
        self.assertEqual(
            fixture.mutations, ["setIssueFieldValue", "setIssueFieldValue"]
        )

    def test_unexpected_field_readback_stops_without_retrying_cleanup(self):
        probe, fixture = self.probe(state={"contradictory_field": True})
        with self.assertRaisesRegex(qualify_graphql.CleanupUnconfirmed, "field"):
            probe.run(apply=True)
        self.assertEqual(fixture.mutations, ["setIssueFieldValue"])
        self.assertEqual(fixture.field, "#29")

    def test_unacknowledged_commit_is_not_adopted_as_a_cleanup_head(self):
        probe, fixture = self.probe(state={"lost_branch_response": True})
        with self.assertRaisesRegex(qualify_graphql.CleanupUnconfirmed, "branch"):
            probe.run(apply=True)
        self.assertEqual(fixture.head, PROBE_HEAD)
        self.assertEqual(fixture.mutations.count("createCommitOnBranch"), 1)

    def test_foreign_branch_change_stops_cleanup_without_overwriting(self):
        probe, fixture = self.probe(state={"foreign_head": True})
        with self.assertRaisesRegex(qualify_graphql.CleanupUnconfirmed, "branch"):
            probe.run(apply=True)
        self.assertEqual(fixture.head, "e" * 40)
        self.assertEqual(fixture.mutations.count("createCommitOnBranch"), 1)


class Fixture:
    def __init__(self, test, *, state):
        self.test = test
        self.state = state
        self.issue_cursors = []
        self.nested_cursors = []
        self.mutations = []
        self.head = state.get("head", BEFORE)
        self.field = APPROVAL["field_before"]
        self.blockers = [41]
        self.blobs = {BEFORE: APPROVAL["file_before"]}

    def __call__(self, argv, *, body, credentials, timeout, limit):
        self.test.assertEqual(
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
        self.test.assertEqual(credentials["GH_TOKEN"], TOKEN)
        self.test.assertGreater(timeout, 0)
        self.test.assertGreater(limit, 0)
        request = json.loads(body)
        result, code = self.respond(request["query"], request["variables"])
        return ProcessOutput(
            code, b"HTTP/2 200 OK\r\n\r\n" + json.dumps(result).encode()
        )

    def connection(self, nodes, *, total=None, next_cursor=None):
        return {
            "nodes": nodes,
            "totalCount": len(nodes) if total is None else total,
            "pageInfo": {
                "endCursor": next_cursor,
                "hasNextPage": next_cursor is not None,
            },
        }

    def dependencies(self, numbers, *, total=None, next_cursor=None):
        return self.connection(
            [
                {
                    "number": n,
                    "repository": {
                        "nameWithOwner": self.state.get("nested_repository", REPOSITORY)
                    },
                }
                for n in numbers
            ],
            total=total,
            next_cursor=next_cursor,
        )

    def issue(self, number, node):
        values = []
        if number == 17 and self.field is not None:
            values.append({"value": self.field, "field": {"id": "field-node"}})
        return {
            "number": number,
            "id": self.state.get("target_id", node) if number == 17 else node,
            "state": "OPEN",
            "viewerCanUpdate": True,
            "viewerCanSetFields": self.state.get("can_set", True),
            "issueFieldValues": {"nodes": values, "pageInfo": {"hasNextPage": False}},
        }

    def identity(self):
        return {
            "id": self.state.get("repo_id", "repository-node"),
            "nameWithOwner": REPOSITORY,
            "isPrivate": True,
            "isArchived": False,
            "viewerPermission": "WRITE",
            "defaultBranchRef": {"name": "trunk"},
        }

    def respond(self, query, variables):
        from base64 import b64decode

        test = self.test
        names = {"owner": "fixtures", "name": "board"}
        if query == qualify_graphql.ISSUE_PAGE:
            self.issue_cursors.append(variables["after"])
            index = {None: 0, "issue-2": 1, "issue-3": 2}[variables["after"]]
            test.assertEqual(variables, {**names, "after": variables["after"]})
            cursor = "issue-" + str(index + 2) if index < 2 else None
            page = self.connection(
                [
                    self.issue(999, None)
                    if index == 2 and self.state.get("unknown_issue_row")
                    else self.issue(*ISSUES[index])
                ],
                total=3,
                next_cursor=cursor,
            )
            return {"data": {"repository": {**self.identity(), "issues": page}}}, 0
        if query == qualify_graphql.TARGET_ISSUE:
            test.assertEqual(variables, {**names, "number": 17})
            row = self.issue(*ISSUES[0])
            if self.field == "#29" and self.state.pop("contradictory_field", False):
                row["issueFieldValues"]["nodes"][0]["value"] = "Unexpected field value"
            row["blockedBy"] = self.dependencies(
                self.blockers[:1],
                total=len(self.blockers),
                next_cursor="dependency-2" if len(self.blockers) > 1 else None,
            )
            return {"data": {"repository": {**self.identity(), "issue": row}}}, 0
        if query == graphql_reads.MORE:
            test.assertEqual(
                variables, {"issue": "target-node", "after": "dependency-2"}
            )
            self.nested_cursors.append(variables["after"])
            return {
                "data": {
                    "node": {
                        "id": "target-node",
                        "blockedBy": self.dependencies(
                            self.blockers[1:], total=len(self.blockers)
                        ),
                    }
                }
            }, 0
        if query == graphql_reads.HEAD:
            test.assertEqual(variables, {**names, "ref": REF})
            return {"data": {"repository": {"ref": {"target": {"oid": self.head}}}}}, 0
        if query == qualify_graphql.BRANCH_BLOB:
            selected, path = variables["expression"].split(":", 1)
            test.assertEqual(
                variables,
                {
                    **names,
                    "ref": REF,
                    "expression": f"{selected}:{qualify_graphql.PROBE_FILE}",
                },
            )
            test.assertEqual(path, qualify_graphql.PROBE_FILE)
            content = self.blobs[selected]
            return {
                "data": {
                    "repository": {
                        **self.identity(),
                        "ref": {"target": {"oid": self.head}},
                        "object": {
                            "text": content,
                            "byteSize": len(content.encode()),
                            "isBinary": False,
                            "isTruncated": False,
                        },
                    }
                }
            }, 0
        if query in (graphql_writes.SET_FIELD, graphql_writes.CLEAR_FIELD):
            test.assertEqual(
                {k: v for k, v in variables.items() if k != "text"},
                {"issue": "target-node", "field": "field-node"},
            )
            if query == graphql_writes.SET_FIELD:
                self.mutations.append("setIssueFieldValue")
                self.field = variables["text"]
                if self.state.pop("lost_field_response", False):
                    return {"errors": [{"type": "SERVER_ERROR"}]}, 1
                return {
                    "data": {
                        "setIssueFieldValue": {
                            "issue": {"id": "target-node"},
                            "issueFieldValues": [
                                {"value": self.field, "field": {"id": "field-node"}}
                            ],
                        }
                    }
                }, 0
            self.mutations.append("deleteIssueFieldValue")
            self.field = None
            return {
                "data": {
                    "deleteIssueFieldValue": {
                        "issue": {"id": "target-node"},
                        "success": True,
                    }
                }
            }, 0
        if query in (graphql_writes.ADD, graphql_writes.REMOVE):
            test.assertEqual(
                variables, {"issue": "target-node", "blocker": "probe-node"}
            )
            operation = (
                "addBlockedBy" if query == graphql_writes.ADD else "removeBlockedBy"
            )
            self.mutations.append(operation)
            self.blockers = [41, 29] if query == graphql_writes.ADD else [41]
            return {
                "data": {
                    operation: {
                        "issue": {"id": "target-node"},
                        "blockingIssue": {"id": "probe-node"},
                    }
                }
            }, 0
        test.assertEqual(query, graphql_writes.COMMIT)
        payload = variables["input"]
        test.assertEqual(
            payload["branch"],
            {"repositoryNameWithOwner": REPOSITORY, "branchName": "graphql-check"},
        )
        additions = payload["fileChanges"]["additions"]
        test.assertEqual(
            [file["path"] for file in additions], [qualify_graphql.PROBE_FILE]
        )
        text = b64decode(additions[0]["contents"]).decode()
        if payload["expectedHeadOid"] != self.head:
            test.assertEqual(payload["expectedHeadOid"], BEFORE)
            self.mutations.append("stale: createCommitOnBranch")
            return {
                "data": {"createCommitOnBranch": None},
                "errors": [{"type": "STALE_DATA", "path": ["createCommitOnBranch"]}],
            }, 1
        self.mutations.append("createCommitOnBranch")
        self.head = PROBE_HEAD if self.head == BEFORE else RESTORED
        committed = self.head
        self.blobs[committed] = text
        if self.state.pop("lost_branch_response", False):
            return {"errors": [{"type": "SERVER_ERROR"}]}, 1
        if self.state.get("foreign_head"):
            self.head = "e" * 40
        return {"data": {"createCommitOnBranch": {"commit": {"oid": committed}}}}, 0


if __name__ == "__main__":
    unittest.main()


class QualificationRefusalTests(unittest.TestCase):
    def test_approval_requires_exclusive_history_and_valid_issue_pins(self):
        for changes, message in (
            ({"accept_branch_history": False}, "persistent branch history"),
            ({"target": {"number": True, "id": "target-node"}}, "exact existing issue"),
            ({"file_before": "\ud800"}, "isolated fixture coordinates"),
        ):
            with (
                self.subTest(changes=changes),
                self.assertRaisesRegex(qualify_graphql.QualificationError, message),
            ):
                qualify_graphql.Approval.parse(*approved(APPROVAL | changes))
        bad_json = b"{"
        with self.assertRaisesRegex(
            qualify_graphql.QualificationError, "manifest JSON"
        ):
            qualify_graphql.Approval.parse(
                bad_json, hashlib.sha256(bad_json).hexdigest()
            )

    def test_issue_search_requires_next_page_and_fresh_cursor(self):
        approval = qualify_graphql.Approval.parse(*approved())
        for next_page, cursor in ((False, "cursor"), (True, "")):
            reads = qualify_graphql.QualificationReads(approval, lambda *_: {})
            repository = {
                "issues": {
                    "nodes": [{"number": 17, "id": "target-node", "state": "OPEN"}],
                    "totalCount": 3,
                    "pageInfo": {"hasNextPage": next_page, "endCursor": cursor},
                },
            }
            with (
                self.subTest(next_page=next_page, cursor=cursor),
                patch.object(reads, "_repository", return_value=repository),
                self.assertRaisesRegex(
                    qualify_graphql.QualificationError, "cursor disagrees"
                ),
            ):
                reads.issues()

    def test_target_rejects_ambiguous_fields_and_incomplete_blocker_pages(self):
        approval = qualify_graphql.Approval.parse(*approved())
        field = {"field": {"id": "field-node"}, "value": "fixture value"}
        for fields, count, next_page in (
            ([field, field], 1, False),
            ([field], 0, False),
            ([field], 2, False),
        ):
            reads = qualify_graphql.QualificationReads(approval, lambda *_: {})
            issue = {
                "number": 17,
                "id": "target-node",
                "state": "OPEN",
                "viewerCanUpdate": True,
                "viewerCanSetFields": True,
                "issueFieldValues": {
                    "nodes": fields,
                    "pageInfo": {"hasNextPage": False},
                },
                "blockedBy": {
                    "totalCount": count,
                    "pageInfo": {"hasNextPage": next_page},
                },
            }
            with (
                self.subTest(count=count, fields=len(fields)),
                patch.object(reads, "_repository", return_value={"issue": issue}),
                patch.object(reads.board, "dependency_rows") as dependencies,
                self.assertRaisesRegex(
                    qualify_graphql.QualificationError, "nested relationship disagrees"
                ),
            ):
                reads.target()
            dependencies.assert_not_called()

    def test_cli_reports_preflight_for_the_pinned_repository(self):
        raw, digest = approved()
        output = io.StringIO()
        with (
            patch.object(
                qualify_graphql.sys, "stdin", io.TextIOWrapper(io.BytesIO(raw))
            ),
            patch.object(qualify_graphql.sys, "stdout", output),
            patch.dict(
                qualify_graphql.os.environ,
                {qualify_graphql.TOKEN_ENV: TOKEN},
                clear=True,
            ),
            patch.object(qualify_graphql, "BoardGraphQLWrites") as transport,
            patch.object(
                qualify_graphql.Qualification,
                "run",
                return_value=qualify_graphql.Result(),
            ) as run,
        ):
            self.assertEqual(
                qualify_graphql.main(
                    ["--gh", "/fixture/gh", "--approval-sha256", digest]
                ),
                0,
            )
        transport.assert_called_once()
        run.assert_called_once_with(apply=False)
        self.assertEqual(
            json.loads(output.getvalue()),
            {
                "status": "preflight",
                "repository": REPOSITORY,
                "approval_sha256": digest,
                "before_head": BEFORE,
                "restored_head": None,
            },
        )

    def test_unacknowledged_unchanged_fixture_needs_no_cleanup_mutation(self):
        from unittest.mock import Mock

        from tools.ci.github_transport import GitHubTransportError

        approval = qualify_graphql.Approval.parse(*approved())
        baseline = frozenset({approval.baseline_blocker.number})
        writes = Mock()
        failed = GitHubTransportError("timeout", "mutation acknowledgement unavailable")
        writes.set_field.side_effect = failed
        writes.add_dependency.side_effect = failed
        qualification = qualify_graphql.Qualification(approval, writes)
        qualification.reads = Mock()
        qualification.reads.target.return_value = (approval.field_before, baseline)

        for operation in (qualification._field, qualification._dependency):
            with (
                self.subTest(operation=operation.__name__),
                self.assertRaises(GitHubTransportError) as caught,
            ):
                operation(baseline)
            self.assertIs(caught.exception, failed)
        writes.clear_field.assert_not_called()
        writes.remove_dependency.assert_not_called()
        writes.set_field.assert_called_once()
        writes.add_dependency.assert_called_once()

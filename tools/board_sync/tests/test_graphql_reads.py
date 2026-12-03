"""Exercise selected GitHub read requests and pagination using response fixtures."""

from collections import deque
from unittest import TestCase

from tools.board_sync.graphql_reads import (
    HEAD,
    ISSUES,
    MORE,
    RELATIONSHIPS,
    BoardGraphQLReads,
    GraphQLReadError,
)


def connection(nodes, *, total, cursor=None, more=False):
    return {
        "nodes": nodes,
        "totalCount": total,
        "pageInfo": {"hasNextPage": more, "endCursor": cursor},
    }


class Query:
    def __init__(self, *responses):
        self.responses = deque(responses)
        self.calls = []

    def __call__(self, operation, variables):
        self.calls.append((operation, variables))
        return self.responses.popleft()


def repository_page(*args, **kwargs):
    return {"repository": {"issues": connection(*args, **kwargs)}}


class GraphQLReadsTests(TestCase):
    def test_ref_and_both_issue_selections_request_exact_variables(self):
        head = "a" * 40
        first = {"number": 12, "state": "OPEN"}
        second = {"number": 13, "state": "CLOSED"}
        relation = {"number": 12, "blockedBy": connection([], total=0)}
        query = Query(
            {"repository": {"ref": {"target": {"oid": head}}}},
            repository_page([first], total=2, cursor="issues-2", more=True),
            repository_page([second], total=2),
            repository_page([relation], total=1),
        )
        adapter = BoardGraphQLReads("owner/board", query)

        assert adapter.branch_head("refs/heads/planning") == head
        assert adapter.issue_rows() == (first, second)
        assert adapter.relationship_rows() == (relation,)

        repo = {"owner": "owner", "name": "board"}
        assert query.calls == [
            (HEAD, {**repo, "ref": "refs/heads/planning"}),
            (ISSUES, {**repo, "endCursor": None}),
            (ISSUES, {**repo, "endCursor": "issues-2"}),
            (RELATIONSHIPS, {**repo, "endCursor": None}),
        ]

    def test_nested_relationship_reads_use_exact_node_and_cursor(self):
        first = {"number": 10, "repository": {"nameWithOwner": "owner/board"}}
        second = {"number": 14, "repository": {"nameWithOwner": "owner/board"}}
        query = Query(
            {"node": {"id": "I_12", "blockedBy": connection([second], total=2)}}
        )
        adapter = BoardGraphQLReads("owner/board", query)

        assert adapter.dependency_rows(
            "I_12", connection([first], total=2, cursor="next", more=True)
        ) == (first, second)
        assert query.calls == [(MORE, {"issue": "I_12", "after": "next"})]

    def test_missing_ref_refuses(self):
        for response in ({"repository": None}, {"repository": {"ref": None}}):
            with self.subTest(response=response):
                adapter = BoardGraphQLReads("owner/board", Query(response))
                with self.assertRaisesRegex(GraphQLReadError, "ref"):
                    adapter.branch_head("refs/heads/planning")

    def test_incomplete_outer_scan_refuses(self):
        responses = {
            "count drift": repository_page([{"number": 8}], total=3),
            "duplicate": repository_page([{"number": 7}], total=2),
            "repeated cursor": repository_page(
                [{"number": 8}], total=2, cursor="next", more=True
            ),
            "partial connection": {"repository": {"issues": {"nodes": None}}},
        }
        for case, second in responses.items():
            with self.subTest(case=case):
                first = repository_page(
                    [{"number": 7}], total=2, cursor="next", more=True
                )
                adapter = BoardGraphQLReads("owner/board", Query(first, second))
                with self.assertRaisesRegex(GraphQLReadError, "issue list"):
                    adapter.issue_rows()

    def test_absent_changed_or_incomplete_nested_connection_refuses(self):
        responses = (
            None,
            {"id": "other"},
            {"id": "I_12", "blockedBy": connection([], total=0)},
        )
        for response in responses:
            with self.subTest(response=response):
                adapter = BoardGraphQLReads("owner/board", Query({"node": response}))
                first = connection([{"number": 3}], total=2, cursor="next", more=True)
                with self.assertRaisesRegex(GraphQLReadError, "relationship"):
                    adapter.dependency_rows("I_12", first)

    def test_board_read_port_preserves_projection_and_edge_orientation(self):
        from tools.board_sync.blocked_by import Issue
        from tools.board_sync.local_sync import GitHub

        first = {
            "number": 7,
            "id": "I_7",
            "state": "OPEN",
            "issueFieldValues": {
                "pageInfo": {"hasNextPage": False},
                "nodes": [{"field": {"id": "selected"}, "value": "#8"}],
            },
        }
        second = {
            "number": 8,
            "id": "I_8",
            "state": "CLOSED",
            "issueFieldValues": {"pageInfo": {"hasNextPage": False}, "nodes": []},
        }
        relation = {"number": 8, "repository": {"nameWithOwner": "Owner/Board"}}
        query = Query(
            repository_page([first, second], total=2),
            repository_page(
                [
                    {"number": 7, "blockedBy": connection([relation], total=1)},
                    {"number": 8, "blockedBy": connection([], total=0)},
                ],
                total=2,
            ),
        )
        github = GitHub("owner/board", field="selected", read_query=query)
        issues = github.issues({7, 8})
        assert issues == {7: Issue("I_7", True, "#8"), 8: Issue("I_8", False, None)}
        assert github.relationships(issues) == {(7, 8)}

    def test_default_client_selects_bounded_transport_once(self):
        from unittest.mock import Mock, patch

        from tools.board_sync.blocked_by import GitHub

        expected = "a" * 40
        runner = Mock()
        runner.graphql.return_value = {
            "repository": {"ref": {"target": {"oid": expected}}}
        }
        with (
            patch(
                "tools.board_sync.blocked_by.GhTransport.from_cli", return_value=runner
            ) as load,
            patch("tools.board_sync.blocked_by.command", side_effect=AssertionError),
        ):
            github = GitHub("owner/board")
            assert github.branch_head() == github.branch_head() == expected
        load.assert_called_once_with("owner/board")
        assert runner.graphql.call_count == 2

    def test_pagination_does_not_accept_terminal_after_deadline_or_no_progress(self):
        from unittest.mock import patch

        first = repository_page([{"number": 7}], total=2, cursor="next", more=True)
        final = repository_page([{"number": 8}], total=2)
        for responses, ticks in (
            ((repository_page([], total=0),), (0, 121)),
            ((first, final), (0, 1, 121)),
        ):
            with self.subTest(ticks=ticks):
                query = Query(*responses)
                with (
                    patch(
                        "tools.board_sync.graphql_reads.monotonic", side_effect=ticks
                    ),
                    self.assertRaisesRegex(GraphQLReadError, "issue list"),
                ):
                    BoardGraphQLReads("owner/board", query).issue_rows()

        for count, nodes in ((1, [{"number": 7}]), (2, [])):
            with self.subTest(count=count, nodes=nodes):
                query = Query(
                    repository_page(nodes, total=count, cursor="next", more=True)
                )
                with self.assertRaisesRegex(GraphQLReadError, "issue list"):
                    BoardGraphQLReads("owner/board", query).issue_rows()
                assert len(query.calls) == 1

    def test_incomplete_issue_field_or_node_is_not_a_cleared_field(self):
        from tools.board_sync.blocked_by import GitHub

        for node_id, continuation, rows in (
            ("I_7", None, []),
            (None, False, []),
            ("I_7", False, [{"field": {"id": "selected"}, "value": None}]),
        ):
            with self.subTest(node_id=node_id, continuation=continuation, rows=rows):
                query = Query(
                    repository_page(
                        [
                            {
                                "number": 7,
                                "id": node_id,
                                "state": "OPEN",
                                "issueFieldValues": {
                                    "pageInfo": {"hasNextPage": continuation},
                                    "nodes": rows,
                                },
                            }
                        ],
                        total=1,
                    )
                )
                github = GitHub("owner/board", field="selected", read_query=query)
                with self.assertRaisesRegex(
                    RuntimeError, "Incomplete state or issue field"
                ):
                    github.issues({7})

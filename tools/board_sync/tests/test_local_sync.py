import unittest
from unittest.mock import Mock, call, patch

from tools.board_sync import local_sync as sync
from tools.board_sync.blocked_by import Issue
from tools.board_sync.graphql_writes import MutationMismatch


class ScopeTests(unittest.TestCase):
    def test_single_includes_both_directions_while_batches_use_dependent_state(self):
        issues = {1: Issue("a", True, None), 2: Issue("b", False, None)}
        self.assertTrue(sync.in_scope("single", 2, (1, 2), issues))
        self.assertTrue(sync.in_scope("single", 2, (2, 1), issues))
        self.assertTrue(sync.in_scope("open", None, (1, 2), issues))
        self.assertFalse(sync.in_scope("open", None, (2, 1), issues))
        self.assertTrue(sync.in_scope("closed", None, (2, 1), issues))

    def test_replays_and_disjoint_changes_preserve_prior_result(self):
        edges = {(3, 1), (3, 2), (4, 1)}
        planning = {(3, 2), (4, 1), (4, 2)}
        github = {(3, 1), (4, 1)}
        issues = {n: Issue(str(n), True, None) for n in range(1, 5)}
        desired = sync.reconcile(edges, planning, github, "open", None, issues)
        self.assertEqual(desired, {(4, 1), (4, 2)})
        self.assertEqual(
            sync.reconcile(desired, desired, desired, "open", None, issues), desired
        )

    def test_unselected_drift_is_not_propagated(self):
        issues = {
            1: Issue("a", True, None),
            2: Issue("b", False, None),
            3: Issue("c", True, None),
        }
        self.assertEqual(
            sync.reconcile(set(), {(2, 1)}, {(3, 1)}, "open", None, issues),
            {(3, 1)},
        )


class FileTests(unittest.TestCase):
    def test_updates_only_frontmatter_and_preserves_body_bytes(self):
        original = "---\r\nid: 4\r\nblocked-by: [7, 8]\r\nblocking: []\r\n---\r\nScope references #8.\r\n"
        self.assertEqual(
            sync.update_index(original, "blocked-by", {7}, {8}, {9}),
            original.replace("blocked-by: [7, 8]", "blocked-by: [7, 9]"),
        )

    def test_planning_first_edit_repairs_reverse_index(self):
        paths = {1: "first", 2: "second"}
        files = {
            "first": "---\nid: 1\nblocked-by: []\nblocking: []\n---\n",
            "second": "---\nid: 2\nblocked-by: [1]\nblocking: []\n---\n",
        }
        edges = {(2, 1)}
        changes = sync.story_changes(paths, files, edges, edges, set(), edges)
        self.assertEqual(
            changes, {"first": files["first"].replace("blocking: []", "blocking: [2]")}
        )

    def test_baseline_requires_agreement_to_bootstrap(self):
        self.assertEqual(sync.read_baseline(None, {(2, 1)}, {(2, 1)}), {(2, 1)})
        with self.assertRaisesRegex(ValueError, "baseline"):
            sync.read_baseline(None, {(2, 1)}, set())


class PublicationTests(unittest.TestCase):
    def test_reconciles_again_after_a_concurrent_close_overlaps_board_write(self):
        baseline = '{"schema":"aitm.dependency-baseline/v1","edges":[[1,2]]}\n'
        stories = {
            ".aitm/stories/000/1/story.md": "---\nid: 1\nstate: backlog\nblocked-by: [2]\n---\n",
            ".aitm/stories/000/2/story.md": "---\nid: 2\nstate: backlog\nblocked-by: []\n---\n",
            sync.BASELINE: baseline,
        }
        hosted = {
            **stories,
            sync.board.PROJECTION: sync.board.projection_text({1: (), 2: ()}),
        }
        github = Mock(ref="refs/heads/planning")
        github.branch_head.side_effect = [
            "base",
            "local",
            "hosted",
            "hosted",
            "hosted",
            "hosted",
        ]
        github.issues.side_effect = [
            {1: Issue("a", True, None), 2: Issue("b", True, None)},
            {1: Issue("a", True, "#2"), 2: Issue("b", False, None)},
        ]
        github.relationships.return_value = {(1, 2)}
        github.commit_files.return_value = "local"
        with patch.object(
            sync.board,
            "read_planning_files",
            side_effect=[("base", stories), ("hosted", hosted)],
        ):
            self.assertEqual(sync.run(github, "origin", "open", None), {1: (), 2: ()})

        self.assertEqual(
            github.write_blockers.call_args_list, [call("a", "#2"), call("a", None)]
        )
        github.commit_files.assert_called_once()

    def test_existing_readback_reconciles_only_a_matching_field_after_refusal(self):
        files = {
            ".aitm/stories/000/1/story.md": "---\nid: 1\nstate: backlog\nblocked-by: [2]\n---\n",
            ".aitm/stories/000/2/story.md": "---\nid: 2\nstate: backlog\nblocked-by: []\n---\n",
            sync.BASELINE: '{"schema":"aitm.dependency-baseline/v1","edges":[[1,2]]}\n',
        }
        for value in ("#2", "#3"):
            with self.subTest(value=value):
                github = Mock(ref="refs/heads/planning")
                github.branch_head.side_effect = ["base", "published", "published"]
                github.issues.side_effect = [
                    {1: Issue("a", True, None), 2: Issue("b", True, None)},
                    {1: Issue("a", True, value)},
                ]
                github.relationships.return_value = {(1, 2)}
                github.commit_files.return_value = "published"
                failure = MutationMismatch("Unconfirmed field response")
                github.write_blockers.side_effect = failure
                with patch.object(
                    sync.board, "read_planning_files", return_value=("base", files)
                ):
                    if value == "#2":
                        self.assertEqual(
                            sync.run(github, "origin", "open", None), {1: (2,), 2: ()}
                        )
                    else:
                        with self.assertRaises(MutationMismatch) as raised:
                            sync.run(github, "origin", "open", None)
                        self.assertIs(raised.exception, failure)
                github.write_blockers.assert_called_once_with("a", "#2")
                self.assertEqual(
                    github.issues.call_args_list, [call({1, 2}), call({1})]
                )

    def test_dependency_readback_mismatch_stops_planning_publication(self):
        files = {
            ".aitm/stories/000/1/story.md": "---\nid: 1\nstate: backlog\nblocked-by: [2]\n---\n",
            ".aitm/stories/000/2/story.md": "---\nid: 2\nstate: backlog\nblocked-by: []\n---\n",
            sync.BASELINE: '{"schema":"aitm.dependency-baseline/v1","edges":[]}\n',
        }
        github = Mock(ref="refs/heads/planning")
        github.branch_head.return_value = "base"
        github.issues.return_value = {
            1: Issue("a", True, None),
            2: Issue("b", True, None),
        }
        github.relationships.side_effect = [set(), set()]
        with patch.object(
            sync.board, "read_planning_files", return_value=("base", files)
        ):
            with self.assertRaisesRegex(RuntimeError, "relationships changed"):
                sync.run(github, "origin", "open", None)
        github.change_relationship.assert_called_once_with("a", "b", add=True)
        github.commit_files.assert_not_called()
        github.write_blockers.assert_not_called()


class LocalRefusalTests(unittest.TestCase):
    def test_baseline_rejects_invalid_schema_edges_and_duplicates(self):
        import json

        for schema, edges, reason in (
            ("old", [], "Invalid dependency baseline"),
            (sync.SCHEMA, [[1, True]], "Invalid edge"),
            (sync.SCHEMA, [[1, 2], [1, 2]], "Duplicate edge"),
        ):
            with (
                self.subTest(schema=schema, edges=edges),
                self.assertRaisesRegex(ValueError, reason),
            ):
                sync.read_baseline(
                    json.dumps({"schema": schema, "edges": edges}), set(), set()
                )

    def test_existing_declarations_reject_duplicate_keys_and_invalid_indexes(self):
        for content, reason in (
            ("blocked-by: []\nblocked-by: [1]", "Duplicate"),
            ("blocked-by: [true]", "Invalid"),
            ("blocked-by: [1, 1]", "Invalid"),
        ):
            with (
                self.subTest(content=content),
                self.assertRaisesRegex(ValueError, reason),
            ):
                sync.update_index(
                    f"---\n{content}\n---\n", "blocked-by", set(), set(), {1}
                )
        original = "---\nblocked-by: [1]\n---\n"
        self.assertEqual(
            sync.update_index(original, "blocked-by", {1}, set(), {1}), original
        )

    def test_single_scope_and_unknown_blockers_fail_before_writes(self):
        files = {
            ".aitm/stories/000/1/story.md": "---\nid: 1\nstate: backlog\nblocked-by: []\n---\n"
        }
        github = Mock(ref="refs/heads/planning")
        github.issues.return_value = {1: Issue("one", True, None)}
        github.relationships.return_value = set()
        with patch.object(
            sync.board, "read_planning_files", return_value=("base", files)
        ):
            with self.assertRaisesRegex(ValueError, "outside the planning backlog"):
                sync.run_once(github, "origin", "single", 2)
            with self.assertRaisesRegex(ValueError, "missing planning story"):
                sync.run_once(github, "origin", "single", 1, edit=(1, 2), add=True)
        github.change_relationship.assert_not_called()
        github.commit_files.assert_not_called()

    def test_check_projects_added_and_removed_relationships_without_mutation(self):
        files = {
            f".aitm/stories/000/{number}/story.md": f"---\nid: {number}\nstate: backlog\nblocked-by: {links}\n---\n"
            for number, links in [(1, [2]), (2, []), (3, [])]
        }
        github = Mock(ref="refs/heads/planning")
        github.issues.return_value = {
            number: Issue(str(number), True, None) for number in range(1, 4)
        }
        github.relationships.return_value = {(1, 2)}
        with patch.object(
            sync.board, "read_planning_files", return_value=("base", files)
        ):
            self.assertEqual(
                sync.run_once(
                    github, "origin", "single", 1, edit=(1, 3), add=True, check=True
                )[1],
                (2, 3),
            )
            self.assertEqual(
                sync.run_once(github, "origin", "single", 1, edit=(1, 2), check=True)[
                    1
                ],
                (),
            )
        github.branch_head.assert_not_called()
        github.change_relationship.assert_not_called()
        github.commit_files.assert_not_called()

    def test_cli_parses_edit_and_prints_read_only_backlog(self):
        import io
        from contextlib import redirect_stdout

        for arguments, expected in (
            (
                ["--check", "add", "#1", "2"],
                ("single", 1, {"edit": (1, 2), "add": True, "check": True}),
            ),
            (["backlog"], ("open", None, {"check": False, "details": False})),
        ):
            output = io.StringIO()
            with (
                self.subTest(arguments=arguments),
                patch.object(sync.sys, "argv", ["local_sync", *arguments]),
                patch.dict(sync.os.environ, {}, clear=True),
                patch.object(sync, "GitHub") as transport,
                patch.object(sync, "run", return_value={1: (2,)}) as run,
                redirect_stdout(output),
            ):
                self.assertEqual(sync.main(), 0)
                mode, issue, options = expected
                run.assert_called_once_with(
                    transport.return_value, "origin", mode, issue, **options
                )
            if arguments == ["backlog"]:
                self.assertIn('"blocked_by"', output.getvalue())

    def test_cli_returns_failure_when_sync_is_refused(self):
        import io
        from contextlib import redirect_stderr

        error = io.StringIO()
        with (
            patch.object(sync.sys, "argv", ["local_sync", "closed"]),
            patch.dict(sync.os.environ, {}, clear=True),
            patch.object(sync, "GitHub"),
            patch.object(sync, "run", side_effect=RuntimeError("planning drift")),
            redirect_stderr(error),
        ):
            self.assertEqual(sync.main(), 1)
        self.assertIn("Blocked-By sync failed: planning drift", error.getvalue())


class PreviewTests(unittest.TestCase):
    def preview(self, files, github, details=True):
        import io
        from contextlib import redirect_stderr, redirect_stdout

        out, err = io.StringIO(), io.StringIO()
        args = [
            "local_sync",
            "--check",
            *(["--details"] if details else []),
            "single",
            "1",
        ]
        with (
            patch.object(sync.sys, "argv", args),
            patch.dict(sync.os.environ),
            patch.object(
                sync.board, "read_planning_files", return_value=("base", files)
            ),
            patch.object(sync, "GitHub", return_value=github),
            redirect_stdout(out),
            redirect_stderr(err),
        ):
            code = sync.main()
        github.change_relationship.assert_not_called()
        github.commit_files.assert_not_called()
        github.write_blockers.assert_not_called()
        return code, out.getvalue(), err.getvalue()

    def test_preview_both_formats(self):
        import json

        for planned, current, expected in (
            ([10, 2], [], "Add: #2, #10\nRemove: (none)\n"),
            ([], [10, 2], "Add: (none)\nRemove: #2, #10\n"),
            ([2], [2], "Add: (none)\nRemove: (none)\n"),
            ([10, 2, 3], [11, 3], "Add: #2, #10\nRemove: #11\n"),
        ):
            with self.subTest(planned=planned, current=current):
                github = Mock(ref="refs/heads/planning")
                github.prerequisites.return_value = set(current)
                path = ".aitm/stories/000/1/story.md"
                header = {
                    "schema": "aitm.story/v1",
                    "id": 1,
                    "blocked-by": planned,
                    "blocking": [77],
                }
                migrated = {
                    path: "---\n" + json.dumps(header) + "\n---\n# Unrelated #84\n",
                    ".aitm/stories/000/99/story.md": "unrelated",
                }
                self.assertEqual(
                    self.preview(migrated, github),
                    (0, "GitHub compared with planning\n" + expected, ""),
                )
                github.prerequisites.assert_called_once_with(1)
                github.issues.return_value = {
                    i: Issue(str(i), True, None) for i in (1, 2, 3, 10, 11, 20)
                }
                github.relationships.return_value = {(1, b) for b in current}
                legacy = {
                    f".aitm/stories/000/{i}/story.md": f"---\nid: {i}\nstate: backlog\nblocked-by: {planned if i == 1 else [1] if i == 20 else []}\nblocking: []\n---\n"
                    for i in github.issues.return_value
                }
                legacy[sync.BASELINE] = json.dumps(
                    {"schema": sync.SCHEMA, "edges": [[1, b] for b in current]}
                )
                self.assertEqual(self.preview(legacy, github)[:2], (0, expected))

    def test_legacy_github_addition_is_imported_not_removed(self):
        github = Mock(ref="refs/heads/planning")
        github.issues.return_value = {i: Issue(str(i), True, None) for i in (1, 2)}
        github.relationships.return_value = {(1, 2)}
        files = {
            f".aitm/stories/000/{i}/story.md": f"---\nid: {i}\nstate: backlog\nblocked-by: []\nblocking: []\n---\n"
            for i in (1, 2)
        }
        files[sync.BASELINE] = '{"schema":"aitm.dependency-baseline/v1","edges":[]}'
        self.assertEqual(
            self.preview(files, github, False),
            (
                0,
                "",
                "Blocked-By single: 0 relationship removals, 0 additions, 4 planning files, 1 board fields.\n",
            ),
        )
        self.assertEqual(
            self.preview(files, github)[:2], (0, "Add: (none)\nRemove: (none)\n")
        )

    def test_invalid_details_combinations_stop_before_reads(self):
        import io
        from contextlib import redirect_stderr, redirect_stdout

        for args in (
            "single 1",
            "--check open",
            "--check single",
            "--check single 1 2",
            "--check add 1 2",
        ):
            out = io.StringIO()
            with (
                self.subTest(args=args),
                patch.object(
                    sync.sys, "argv", ["local_sync", "--details", *args.split()]
                ),
                patch.object(sync, "GitHub") as client,
                redirect_stdout(out),
                redirect_stderr(io.StringIO()),
                self.assertRaises(SystemExit) as caught,
            ):
                sync.main()
            self.assertEqual(caught.exception.code, 2)
            client.assert_not_called()
            self.assertEqual(out.getvalue(), "")

    def test_malformed_or_missing_records_have_no_comparison(self):
        github = Mock(ref="refs/heads/planning")
        for text in ("", "missing header", "---\n{}"):
            self.assertEqual(
                self.preview({".aitm/stories/000/1/story.md": text}, github)[:2],
                (1, ""),
            )
        github.prerequisites.assert_not_called()
        for raw in (
            '{"id":2,"schema":"aitm.story/v1","blocked-by":[]}',
            '{"id":1,"schema":"aitm.story/v1"}',
            '{"id":1,"schema":"aitm.story/v1","blocked-by":[true]}',
            "{",
        ):
            github = Mock(ref="refs/heads/planning")
            self.assertEqual(
                self.preview(
                    {".aitm/stories/000/1/story.md": f"---\n{raw}\n---\n"}, github
                )[:2],
                (1, ""),
            )
            github.prerequisites.assert_not_called()
        self.assertEqual(self.preview({}, Mock(ref="refs/heads/planning"))[:2], (1, ""))

    def test_migrated_reads_only_selected_issue_and_refuses_incomplete_data(self):
        github = sync.GitHub()
        blocker = {"number": 10, "repository": {"nameWithOwner": github.repository}}
        page = {
            "nodes": [blocker],
            "pageInfo": {"hasNextPage": False, "endCursor": None},
            "totalCount": 1,
        }
        issue = {"id": "I1", "number": 1, "blockedBy": page}
        with patch.object(
            github, "_read_graphql", return_value={"repository": {"issue": issue}}
        ) as query:
            self.assertEqual(github.prerequisites(1), {10})
            self.assertEqual(query.call_args.args[1]["number"], 1)
            blocker["repository"]["nameWithOwner"] = "other/repo"
            with self.assertRaises(ValueError):
                github.prerequisites(1)
            page["totalCount"] = 2
            with self.assertRaises(RuntimeError):
                github.prerequisites(1)
            query.return_value = {"repository": {"issue": None}}
            with self.assertRaises(ValueError):
                github.prerequisites(1)

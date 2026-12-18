import json
import unittest
from unittest.mock import Mock

from tools.board_sync import blocked_by as sync


class ProjectionTests(unittest.TestCase):
    def test_61_only_keeps_independent_open_blockers(self):
        dependencies = {
            61: [39, 40, 41, 42, 45, 49, 57, 58, 79, 80],
            80: [79],
            79: [40, 41, 42, 45, 49],
            40: [39],
            57: [39],
            58: [40],
        }
        for issue in (39, 41, 42, 45, 49):
            dependencies[issue] = []
        stories = {
            number: sync.Story(tuple(links), False)
            for number, links in dependencies.items()
        }
        self.assertEqual(sync.project(stories, set(stories))[61], (57, 58, 80))

    def test_close_reopen_and_done_records(self):
        stories = {
            1: sync.Story((2, 3), False),
            2: sync.Story((3,), True),
            3: sync.Story((4,), False),
            4: sync.Story((), False),
        }
        self.assertEqual(
            sync.project(stories, {1, 2, 3, 4}), {1: (2,), 2: (), 3: (4,), 4: ()}
        )
        self.assertEqual(sync.project(stories, {1, 3, 4})[1], (3,))
        self.assertEqual(sync.project(stories, {1, 4})[1], ())

    def test_refuses_a_cycle_or_a_missing_prerequisite(self):
        with self.assertRaisesRegex(ValueError, "cycle"):
            sync.project(
                {1: sync.Story((2,), False), 2: sync.Story((1,), False)}, {1, 2}
            )
        with self.assertRaisesRegex(ValueError, "unknown blocker"):
            sync.project({1: sync.Story((2,), False)}, {1})

    def test_reads_dependency_fields_only_from_frontmatter(self):
        raw = '---\nid: 61\nstate: "backlog"\nblocked-by: [58, 80]\n---\nblocked-by: [1]\n'
        self.assertEqual(sync.read_story(raw, 61), sync.Story((58, 80), False))
        with self.assertRaisesRegex(ValueError, "duplicate"):
            sync.read_story(raw.replace("state:", "id: 61\nstate:"), 61)


class PublicationTests(unittest.TestCase):
    def test_publish_same_values_on_both_surfaces_and_skip_equal_values(self):
        github = Mock()
        issues = {
            1: sync.Issue("issue1", True, "#2, #3"),
            2: sync.Issue("issue2", False, "#4"),
            3: sync.Issue("issue3", True, None),
            4: sync.Issue("issue4", True, "#3"),
        }
        desired = {1: (3,), 2: (), 3: (), 4: (3,)}
        github.branch_head.return_value = "abc"
        sync.publish(github, "abc", None, issues, desired, apply=True)
        head, data = github.commit_snapshot.call_args.args
        self.assertEqual(head, "abc")
        self.assertEqual(
            json.loads(data)["blocked_by"], {"1": [3], "2": [], "3": [], "4": [3]}
        )
        self.assertEqual(
            [call.args for call in github.write_blockers.call_args_list],
            [("issue1", "#3"), ("issue2", None)],
        )

    def test_read_only_mode_and_no_writes_after_planning_commit_fails(self):
        github = Mock()
        issues = {1: sync.Issue("issue1", True, "#2")}
        desired = {1: ()}
        sync.publish(github, "abc", None, issues, desired, apply=False)
        github.commit_snapshot.assert_not_called()
        github.write_blockers.assert_not_called()
        github.branch_head.return_value = "abc"
        github.commit_snapshot.side_effect = RuntimeError("head changed")
        with self.assertRaisesRegex(RuntimeError, "head changed"):
            sync.publish(github, "abc", None, issues, desired, apply=True)
        github.write_blockers.assert_not_called()


class BoardInputTests(unittest.TestCase):
    def test_story_refuses_missing_identity_and_invalid_blocker_payload(self):
        for data, reason in (
            ("id: 1", "no frontmatter"),
            (
                "---\nid: 2\nstate: backlog\nblocked-by: []\n---\n",
                "invalid story identity",
            ),
            (
                "---\nid: 1\nstate: backlog\nblocked-by: [true]\n---\n",
                "invalid blocked-by",
            ),
        ):
            with self.subTest(data=data), self.assertRaisesRegex(ValueError, reason):
                sync.read_story(data, 1)

    def test_planning_paths_refuse_empty_and_duplicate_story_numbers(self):
        self.assertEqual(
            sync.story_paths({".aitm/stories/000/1/story.md": "", "README.md": ""}),
            {1: ".aitm/stories/000/1/story.md"},
        )
        with self.assertRaisesRegex(ValueError, "no story records"):
            sync.story_paths({"README.md": ""})
        with self.assertRaisesRegex(ValueError, "Unexpected story path"):
            sync.story_paths(
                {".aitm/stories/000/1/story.md": "", ".aitm/stories/001/1/story.md": ""}
            )

    def test_github_configuration_rejects_nonrepo_and_unqualified_ref(self):
        with self.assertRaisesRegex(ValueError, "OWNER/REPO"):
            sync.GitHub(repository="local-file")
        with self.assertRaisesRegex(ValueError, "planning branch ref"):
            sync.GitHub(ref="planning")

    def test_publisher_reuses_identical_projection_and_refuses_stale_head(self):
        github = Mock()
        issues = {1: sync.Issue("one", True, None)}
        desired = {1: ()}
        prior = sync.projection_text(desired)
        github.branch_head.side_effect = ["fresh", "drifted"]
        sync.publish(github, "fresh", prior, issues, desired, apply=True)
        with self.assertRaisesRegex(RuntimeError, "Planning changed"):
            sync.publish(github, "fresh", prior, issues, desired, apply=True)
        github.commit_snapshot.assert_not_called()
        github.write_blockers.assert_not_called()

    def test_cli_projects_from_pinned_planning_and_keeps_default_read_only(self):
        from unittest.mock import patch

        path = ".aitm/stories/000/1/story.md"
        files = {path: "---\nid: 1\nstate: backlog\nblocked-by: []\n---\n"}
        with (
            patch.object(sync.sys, "argv", ["blocked_by"]),
            patch.dict(sync.os.environ, {}, clear=True),
            patch.object(
                sync, "read_planning_files", return_value=("head", files)
            ) as read,
            patch.object(sync, "GitHub") as transport,
        ):
            transport.return_value.issues.return_value = {
                1: sync.Issue("one", True, None)
            }
            self.assertEqual(sync.main(), 0)
        read.assert_called_once_with("origin", sync.BRANCH)
        transport.return_value.issues.assert_called_once_with({1})
        transport.return_value.commit_snapshot.assert_not_called()
        transport.return_value.write_blockers.assert_not_called()

    def test_cli_reports_planning_read_failure_before_transport(self):
        import io
        from contextlib import redirect_stderr
        from unittest.mock import patch

        error = io.StringIO()
        with (
            patch.object(sync.sys, "argv", ["blocked_by", "--apply"]),
            patch.dict(sync.os.environ, {}, clear=True),
            patch.object(
                sync, "read_planning_files", side_effect=RuntimeError("pin unavailable")
            ),
            patch.object(sync, "GitHub") as transport,
            redirect_stderr(error),
        ):
            self.assertEqual(sync.main(), 1)
        transport.assert_not_called()
        self.assertIn("reconciliation failed: pin unavailable", error.getvalue())

    def test_selected_planning_git_preserves_depth_pin_and_cleanup(self):
        from pathlib import Path

        with self.assertRaisesRegex(ValueError, "absolute planning Git executable"):
            sync.PlanningGit(executable=Path("git"))
        reader = Mock()
        reader.private_commit.return_value = "invalid"
        run = Mock(side_effect=[b"", b"true\n", b"", b""])
        git = sync.PlanningGit(executable=Path("/fixture/git"), run=run, objects=reader)
        with self.assertRaisesRegex(ValueError, "literal names"):
            git.fetch("--unexpected-option", sync.BRANCH)
        run.assert_not_called()
        with self.assertRaisesRegex(ValueError, "exact planning commit"):
            git.fetch("origin", sync.BRANCH)
        pin = reader.private_commit.call_args.args[0]
        self.assertIn("--depth=1", run.call_args_list[2].args)
        self.assertEqual(
            run.call_args_list[3].args, ("/fixture/git", "update-ref", "-d", pin)
        )
        with self.assertRaisesRegex(ValueError, "regular file"):
            git.read(sync.PlanningEntry("story.md", "120000", "blob", "a" * 40))
        reader.blob.assert_not_called()

    def test_issue_projection_refuses_partial_or_ambiguous_field_reads(self):
        from unittest.mock import patch

        github = sync.GitHub(read_query=Mock(), write_operations=Mock())
        field = {"field": {"id": github.field}, "value": "#9"}
        base = {"number": 7, "id": "issue-seven", "state": "OPEN"}
        for rows, next_page, reason in (
            ([], True, "Incomplete"),
            ([field | {"value": 2}], False, "Incomplete"),
            ([field, field], False, "Ambiguous"),
        ):
            values = {"nodes": rows, "pageInfo": {"hasNextPage": next_page}}
            with (
                self.subTest(rows=rows, page=next_page),
                patch.object(
                    github.reads,
                    "issue_rows",
                    return_value=[base | {"issueFieldValues": values}],
                ),
                self.assertRaisesRegex(RuntimeError, reason),
            ):
                github.issues({7})
        with (
            patch.object(github.reads, "issue_rows", return_value=[base]),
            self.assertRaisesRegex(RuntimeError, "did not return planning issues"),
        ):
            github.issues({8})

    def test_mutation_disagreement_preserves_pacing_and_does_not_retry(self):
        from types import SimpleNamespace
        from unittest.mock import patch

        from tools.board_sync.graphql_writes import MutationMismatch

        writes = Mock()
        github = sync.GitHub(read_query=Mock(), write_operations=writes)
        github.last_write = 10.0
        clock = SimpleNamespace(
            monotonic=Mock(side_effect=[10.5, 11.05, 11.25, 13.0, 13.0, 13.1]),
            sleep=Mock(),
        )
        writes.clear_field.side_effect = MutationMismatch("external write disagrees")
        with patch.object(sync, "time", clock):
            with self.assertRaises(MutationMismatch):
                github.write_blockers("issue", None)
            self.assertEqual(github.last_write, 11.25)
            github.write_blockers("issue", "#9")
        self.assertAlmostEqual(clock.sleep.call_args_list[0].args[0], 0.55)
        self.assertEqual(clock.sleep.call_args_list[1].args, (0,))
        writes.clear_field.assert_called_once_with("issue", github.field)
        writes.set_field.assert_called_once_with("issue", github.field, "#9")


class HandoffTests(unittest.TestCase):
    def test_scoped_handoff(self):
        issues = {1: sync.Issue("one", True, "#2"), 2: sync.Issue("two", True, "#1")}
        old = sync.projection_text({1: (2,), 2: (1,)})
        for event, managed in (
            ("before", ""),
            ("closed", "1"),
            ("reopened", "1"),
            ("repository_dispatch", "1"),
            ("workflow_dispatch", "1"),
            ("retry", "1"),
        ):
            issues[1] = sync.Issue("one", event != "closed", "#2")
            github = Mock()
            github.branch_head.return_value = "tip"
            sync.publish(
                github, "tip", old, issues, {1: (), 2: ()}, apply=True, managed=managed
            )
            self.assertEqual(github.write_blockers.call_count, 1 if managed else 2)
            if managed:
                github.write_blockers.assert_called_once_with("two", None)
                github.commit_snapshot.assert_called_once_with(
                    "tip", sync.projection_text({1: (2,), 2: ()})
                )
        for bad in ("0", "unknown", "1,1", "3"):
            github = Mock()
            with self.assertRaises(ValueError):
                sync.publish(
                    github, "tip", old, issues, {1: (), 2: ()}, apply=True, managed=bad
                )
            github.commit_snapshot.assert_not_called()
            github.write_blockers.assert_not_called()
        for malformed in (
            None,
            '{"schema":"other","blocked_by":{}}',
            '{"schema":"aitm.board-blocked-by/v1","blocked_by":[]}',
            '{"schema":"aitm.board-blocked-by/v1","blocked_by":{}}',
            sync.projection_text({1: (0,)}),
            sync.projection_text({1: (True,)}),
        ):
            github = Mock()
            with self.assertRaises(ValueError):
                sync.publish(
                    github,
                    "tip",
                    malformed,
                    issues,
                    {1: (), 2: ()},
                    apply=True,
                    managed="1",
                )
            github.commit_snapshot.assert_not_called()
            github.write_blockers.assert_not_called()

"""Verify planning Git operation shapes without launching installed Git."""

from collections import deque
from unittest import TestCase

from tools.board_sync import blocked_by as board


class PlanningGitTests(TestCase):
    def test_reads_exact_fetched_planning_and_regular_blobs(self):
        pin = "a" * 40
        blob = "b" * 40
        path = ".aitm/stories/006/655/story.md"
        other = ".aitm/stories/006/655/ignored.txt"
        responses = deque(
            (
                b"true\n",
                b"",
                f"{pin}\n".encode(),
                f"100644 blob {blob}\t{path}\0".encode()
                + f"100755 blob {blob}\t{other}\0".encode(),
                "selected story\n".encode(),
            )
        )
        calls = []

        def run(*query):
            calls.append(query)
            return responses.popleft()

        reader = board.PlanningGit(run=run)
        assert board.read_planning_files("origin", board.BRANCH, git_reader=reader) == (
            pin,
            {path: "selected story\n"},
        )
        assert calls == [
            ("git", "rev-parse", "--is-shallow-repository"),
            ("git", "fetch", "--no-tags", "--depth=1", "origin", board.BRANCH),
            ("git", "rev-parse", "--verify", "FETCH_HEAD^{commit}"),
            (
                "git",
                "ls-tree",
                "-r",
                "-z",
                pin,
                "--",
                ".aitm/stories",
                board.PROJECTION,
            ),
            ("git", "cat-file", "blob", blob),
        ]

    def test_selected_nonregular_mode_refuses_before_blob_read(self):
        path = ".aitm/stories/006/655/story.md"
        pin = "a" * 40
        blob = "b" * 40
        responses = deque(
            (
                b"false\n",
                b"",
                f"{pin}\n".encode(),
                f"120000 blob {blob}\t{path}\0".encode(),
            )
        )
        reader = board.PlanningGit(run=lambda *_: responses.popleft())
        with self.assertRaisesRegex(ValueError, "regular file"):
            board.read_planning_files("origin", board.BRANCH, git_reader=reader)

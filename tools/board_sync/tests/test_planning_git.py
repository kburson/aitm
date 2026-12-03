"""Verify planning Git authority separation without launching installed Git."""

from collections import deque
from unittest import TestCase

from tools.board_sync import blocked_by as board
from tools.ci.path_map import GitTreeEntry


class FakeLocalObjects:
    def __init__(self, pin, entries, contents):
        self.pin = pin
        self.listing = entries
        self.contents = contents
        self.calls = []

    def private_commit(self, destination):
        self.calls.append(("private_commit", destination))
        return self.pin

    def entries(self, pin, *paths):
        self.calls.append(("entries", pin, *paths))
        return self.listing

    def blob(self, oid):
        self.calls.append(("blob", oid))
        return self.contents


class PlanningGitTests(TestCase):
    def test_reads_exact_fetched_planning_and_regular_blobs(self):
        pin = "a" * 40
        blob = "b" * 40
        path = ".aitm/stories/006/655/story.md"
        other = ".aitm/stories/006/655/ignored.txt"
        objects = FakeLocalObjects(
            pin,
            (
                GitTreeEntry(path.encode(), "100644", "blob", blob),
                GitTreeEntry(other.encode(), "100755", "blob", blob),
            ),
            b"selected story\n",
        )
        responses = deque((b"", b"true\n", b"", b""))
        branch = "refs/heads/planning+release"
        calls = []

        def run(*query):
            calls.append(query)
            return responses.popleft()

        reader = board.PlanningGit(run=run, objects=objects)
        assert board.read_planning_files("origin", branch, git_reader=reader) == (
            pin,
            {path: "selected story\n"},
        )
        destination = calls[2][-1].split(":")[1]
        self.assertRegex(destination, r"^refs/aitm/board-fetch/[0-9a-f]{32}$")
        assert calls == [
            ("git", "check-ref-format", branch),
            ("git", "rev-parse", "--is-shallow-repository"),
            (
                "git",
                "fetch",
                "--no-tags",
                "--no-write-fetch-head",
                "--refmap=",
                "--depth=1",
                "--",
                "origin",
                f"{branch}:{destination}",
            ),
            ("git", "update-ref", "-d", destination),
        ]
        assert objects.calls == [
            ("private_commit", destination),
            ("entries", pin, ".aitm/stories", board.PROJECTION),
            ("blob", blob),
        ]

    def test_selected_nonregular_mode_refuses_before_blob_read(self):
        path = ".aitm/stories/006/655/story.md"
        pin = "a" * 40
        objects = FakeLocalObjects(
            pin, (GitTreeEntry(path.encode(), "120000", "blob", "b" * 40),), b""
        )
        responses = deque((b"", b"false\n", b"", b""))
        reader = board.PlanningGit(run=lambda *_: responses.popleft(), objects=objects)
        with self.assertRaisesRegex(ValueError, "regular file"):
            board.read_planning_files("origin", board.BRANCH, git_reader=reader)
        assert [call[0] for call in objects.calls] == ["private_commit", "entries"]

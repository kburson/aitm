import hashlib
import json
import tempfile
import unittest
from dataclasses import replace
from datetime import datetime
from pathlib import Path

from dashboard_git_fixture import DashboardGit

from tools.story_dashboard import evidence
from tools.story_dashboard.dependency_source import (
    PRIVATE,
    TrustedApproval,
    load_dependency_profile,
    read_dependency_snapshot,
)

STAMP = "2026-11-10T21:00:00Z"
FUTURE = "2026-11-10T22:00:00Z"
KEY = "team-v1"
DESTINATION = "team-plan"


class DependencySourceTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.git = DashboardGit(STAMP)
        self.repo = self.git.checkout(Path(temp.name) / "checkout")
        self.git.attach(self)

    def story(self, number, *, bucket=None, extra="", **changes):
        root = (
            self.repo
            / ".aitm/stories"
            / (bucket or f"{number // 100:03d}")
            / str(number)
        )
        root.mkdir(parents=True, exist_ok=True)
        fields = dict(
            id=number,
            title=f"Source {number}",
            state="plan",
            parent=None,
            children=[],
            blocking=[],
            blocked_by=[],
        )
        fields.update(changes)
        header = "".join(
            f"{k.replace('_', '-')}: {json.dumps(v)}\n" for k, v in fields.items()
        )
        (root / "story.md").write_text(f"---\n{header}{extra}---\n")
        return root

    def event(self, root, kind, *, ts=STAMP, **data):
        row = dict(story=int(root.name), ts=ts, type=f"core.{kind}", data=data)
        with (root / "events.jsonl").open("a") as journal:
            journal.write(json.dumps(row) + "\n")

    def read(self, pin=None):
        pin = pin or self.git.commit(self.repo)
        return read_dependency_snapshot(
            self.repo, pin, load_dependency_profile(self.repo, pin, PRIVATE, None)
        )

    def profile(self, **changes):
        path = self.repo / f".aitm/visibility/dependency-map-profiles/{KEY}.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        data = dict(
            key=KEY,
            destination=DESTINATION,
            source_pin_visible=True,
            approval="review-1",
            titles={"1": "Approved", "2": "Visible"},
            fields=[
                "id",
                "title",
                "children",
                "parent",
                "blocked-by",
                "state",
                "blocking",
            ],
            links={"1": "https://example.org/issues/1"},
        )
        data.update(changes)
        raw = json.dumps(data).encode()
        path.write_bytes(raw)
        pin = self.git.commit(self.repo)
        return pin, TrustedApproval(
            self.repo, pin, "review-1", hashlib.sha256(raw).hexdigest()
        )

    def load(self, pin, approval):
        return load_dependency_profile(
            self.repo, pin, KEY, DESTINATION, approval=approval
        )

    def test_dependency_source_replays_plan_to_develop(self):
        root = self.story(142)
        before = self.git.commit(self.repo)
        self.event(root, "state.entered", state="develop")
        self.event(root, "state.entered", ts=FUTURE, state="done")
        after = self.git.commit(self.repo)
        (root / "story.md").unlink()
        self.assertEqual(self.read(before).records[142].state, "plan")
        result = self.read(after)
        self.assertEqual(result.cutoff, datetime.fromisoformat(STAMP))
        self.assertEqual(result.records[142].state, "develop")
        self.assertTrue(result.records[142].state_source.endswith("events.jsonl:1"))
        self.assertEqual(result.gaps[142], ("future-event",))
        self.assertFalse(result.profile.attachment)
        self.assertEqual(result.incoming[142], "complete")
        self.assertEqual(result.outgoing[142], "complete")

    def test_dependency_source_indexes_historical_ids(self):
        old = self.story(201, bucket="001")
        self.event(old, "state.entered", state="review")
        self.story(202, id=201)
        self.story(203, bucket="bad")
        pin = self.git.commit(self.repo)
        result = self.read(pin)
        self.assertEqual(set(result.records), {201})
        self.assertEqual(result.records[201].state, "review")
        self.assertIn("invalid-story", result.gaps[202])
        self.assertNotIn(201, evidence.read_tree(self.repo, pin, result.cutoff).stories)
        self.story(201)
        conflict = self.read()
        self.assertNotIn(201, conflict.records)
        self.assertIn("conflicting-id", conflict.gaps[201])

    def test_dependency_source_admits_before_reporting(self):
        hidden = 987654321
        self.story(hidden, children=[2], blocked_by=[1])
        self.story(1, children=[2, hidden], blocking=[hidden], parent=hidden)
        self.story(2, parent=1, blocked_by=[1, hidden])
        pin, approval = self.profile()
        result = read_dependency_snapshot(self.repo, pin, self.load(pin, approval))
        self.assertEqual(result.parents, {2: 1})
        self.assertEqual(result.records[2].blocked_by, (1,))
        self.assertEqual(result.records[1].blocking, ())
        self.assertEqual(result.records[1].title, "Approved")
        self.assertEqual(result.records[1].link, "https://example.org/issues/1")
        self.assertEqual(result.records[1].state_source, "header")
        self.assertEqual(result.outgoing[1], "restricted")
        self.assertNotIn(str(hidden), repr(result))
        self.assertNotIn("Source", repr(result))

    def test_profile_checks_pinned_approval_and_destination(self):
        pin, approval = self.profile()
        profile = self.load(pin, approval)
        self.assertTrue(profile.attachment)
        self.assertEqual(profile.digest, approval.digest)
        for invalid in (
            None,
            replace(approval, reference="different"),
            replace(approval, digest="0" * 64),
            replace(approval, repo=self.repo.parent),
            replace(approval, commit="a" * 40),
        ):
            with self.assertRaises(ValueError):
                self.load(pin, invalid)
        for key, destination in (
            (PRIVATE, DESTINATION),
            (KEY, None),
            (KEY, "other"),
            ("../team-v1", DESTINATION),
            ("missing-v1", DESTINATION),
        ):
            with self.assertRaises(ValueError):
                load_dependency_profile(
                    self.repo, pin, key, destination, approval=approval
                )
        with self.assertRaises(ValueError):
            read_dependency_snapshot(
                self.repo, pin, replace(profile, titles=((3, "extra"),))
            )
        for change in [
            dict(source_pin_visible=False),
            dict(fields=["id"]),
            dict(links={"987654321": "https://example.org/private"}),
            dict(links={"1": "javascript:bad"}),
        ]:
            with self.assertRaises(ValueError) as error:
                self.load(*self.profile(**change))
            self.assertNotIn("987654321", str(error.exception))
        self.assertEqual(self.load(pin, approval), profile)

    def test_disabled_fields_and_superseded_claims(self):
        self.story(1, children=[2])
        child = self.story(2, parent=1, blocking="invalid", state="invalid")
        self.event(child, "link.parent-set", parent=3)
        self.story(3)
        result = self.read()
        self.assertEqual(result.parents, {2: 3})
        self.assertEqual(result.child_claims, {2: (1,)})
        self.assertEqual(result.own_parents[2], (3, True))
        pin, approval = self.profile(
            fields=["id", "title", "children", "parent", "blocked-by"]
        )
        restricted = read_dependency_snapshot(self.repo, pin, self.load(pin, approval))
        self.assertFalse(restricted.parents)
        self.assertEqual(restricted.own_parents[2], (None, True))
        self.assertIsNone(restricted.records[1].state)
        self.assertIsNone(restricted.records[1].blocking)
        self.assertNotIn(2, restricted.gaps)

    def test_gaps_preserve_valid_edges_and_distinguish_empty(self):
        self.story(1, children=[2, 9])
        self.story(2, blocked_by="invalid")
        self.story(3, blocked_by=[1, False, 9], blocking=None, state="unknown")
        self.story(4, created=FUTURE)
        root = self.story(5, updated=FUTURE, parent=1, blocked_by=[1])
        self.event(root, "state.entered", state="test")
        result = self.read()
        self.assertEqual(result.records[1].blocked_by, ())
        self.assertIsNone(result.records[2].blocked_by)
        self.assertEqual(result.records[3].blocked_by, (1, 9))
        self.assertIsNone(result.records[3].state)
        self.assertIn("invalid-blocking", result.gaps[3])
        self.assertIn("invalid-blocked-by", result.gaps[3])
        self.assertEqual(result.gaps[9], ("missing-story",))
        self.assertIn("ancestry-missing", result.gaps[1])
        self.assertEqual(result.outgoing[2], "partial")
        self.assertEqual(result.incoming[3], "partial")
        self.assertNotIn(4, result.records)
        self.assertIn("future-story", result.gaps[4])
        self.assertIn("ineligible-header", result.gaps[5])
        self.assertIsNone(result.records[5].blocked_by)
        self.assertNotIn(5, result.parents)
        self.assertEqual(result.records[5].state, "test")

    def test_unavailable_external_and_unresolved_link(self):
        self.story(1, blocked_by=[2])
        target = self.story(2) / "story.md"
        target.write_bytes(b"x" * (evidence.MAX_BLOB + 1))
        external = self.story(3) / "story.md"
        external.unlink()
        external.symlink_to(target)
        self.story(4, extra="blocked-by: []\n")
        pin = self.git.commit(self.repo)
        result = self.read(pin)
        self.assertEqual(set(result.records), {1})
        self.assertEqual(result.records[1].blocked_by, (2,))
        self.assertEqual(result.incoming[1], "partial")
        self.assertEqual(result.outgoing[1], "partial")
        self.assertIn(4, evidence.read_tree(self.repo, pin, result.cutoff).stories)

    def test_reverse_hints_never_supply_edges_or_drive_coverage(self):
        self.story(1, blocking=[99])
        self.story(2, blocking="bad")
        result = self.read()
        self.assertEqual(result.records[1].blocking, (99,))
        self.assertEqual(result.records[2].blocked_by, ())
        self.assertIn("invalid-blocking", result.gaps[2])
        self.assertEqual(result.outgoing, {1: "complete", 2: "complete"})
        self.story(2, extra="blocking: [99]\n")
        pin, approval = self.profile(
            fields=["id", "title", "children", "parent", "blocked-by"]
        )
        restricted = read_dependency_snapshot(self.repo, pin, self.load(pin, approval))
        self.assertIn(2, restricted.records)
        self.assertIsNone(restricted.records[2].blocking)

    def test_reverse_duplicates_preserve_authoritative_links(self):
        self.story(1, blocking=[2])
        self.story(2, blocked_by=[1], extra="blocking: [7]\nblocking: [8]\n")
        self.story(3, extra="blocked-by: [1]\n")
        result = self.read()
        self.assertEqual(result.records[2].blocked_by, (1,))
        self.assertIsNone(result.records[2].blocking)
        self.assertIn("invalid-blocking", result.gaps[2])
        self.assertNotIn(3, result.records)
        self.assertIn("invalid-story", result.gaps[3])

    def test_hidden_lifecycle_omits_journal_diagnostics(self):
        root = self.story(1, children=[2])
        self.event(root, "state.entered", ts=FUTURE, state="test")
        with (root / "events.jsonl").open("a") as journal:
            journal.write("not-json\n")
        self.story(2, parent=1, blocked_by=None)
        private = self.read()
        self.assertIn("future-event", private.gaps[1])
        self.assertIn("invalid-event", private.gaps[1])
        self.assertIn("missing-journal", private.gaps[2])
        pin, approval = self.profile(
            fields=["id", "title", "children", "parent", "blocked-by"]
        )
        restricted = read_dependency_snapshot(self.repo, pin, self.load(pin, approval))
        self.assertEqual(restricted.gaps, {2: ("invalid-blocked-by",)})
        self.assertEqual(restricted.parents, {2: 1})
        self.assertIsNone(restricted.records[1].state_source)

    def test_conflicting_containment_and_invalid_lifecycle(self):
        self.story(1, children=[2])
        child = self.story(2, parent=3, blocked_by=[1])
        self.event(child, "state.entered", state="bogus")
        self.story(3)
        result = self.read()
        self.assertNotIn(2, result.parents)
        self.assertIn("ancestry-conflict", result.gaps[1])
        self.assertEqual(result.own_parents[2], (3, False))
        self.assertEqual(result.child_claims[2], (1,))
        self.assertEqual(result.records[2].blocked_by, (1,))
        self.assertIsNone(result.records[2].state)
        self.assertIsNone(result.records[2].state_source)

    def test_invalid_pin_or_object(self):
        self.story(1)
        pin = self.git.commit(self.repo)
        for bad in (
            "HEAD",
            pin[:12],
            pin.upper(),
            self.git.commits[pin],
            self.git.tag(self.repo, "draft", pin),
        ):
            with self.assertRaises(ValueError):
                self.read(bad)

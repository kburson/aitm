"""No Git, browser, installed packages or network required."""

import json
import unittest
from unittest.mock import patch

from tools.story_dashboard import synthetic_map as maps


def fixture():
    return {
        "version": "aitm.private-dependencies/v1",
        "lifecycle": "core.native-events/v1",
        "pin": {"commit": "private-revision"},
        "profile_key": "limited-v1",
        "cutoff": "2026-11-04T01:02:03Z",
        "unresolved": [],
        "stories": [
            dict(
                id=i,
                title=f"limited {i}",
                parent=None if i == 1 else 1,
                link="https://github.com/synthetic-scope/map-fixture/issues/2"
                if i == 2
                else None,
                children=[2, 3, 4] if i == 1 else [],
                blocked_by={3: [2], 4: [2, 3]}.get(i, []),
                incoming="restricted",
                outgoing="restricted",
                blockers_incomplete=False,
            )
            for i in range(1, 5)
        ],
    }


class SyntheticMapTests(unittest.TestCase):
    def test_hidden_revision_and_source_time_do_not_change_release(self):
        source = fixture()
        raw = maps.project(source)
        source.update(pin={"tree": "different"}, cutoff="2026-11-07T01:02:03Z")
        self.assertEqual(maps.project(source), raw)
        public = json.loads(raw)
        self.assertEqual(set(public), {"version", "cutoff", "epic", "stories"})
        self.assertEqual(public["stories"][2]["blocked_by"], [2])
        self.assertEqual(public["cutoff"], "2026-12-21T20:00:00Z")
        for row in public["stories"]:
            self.assertEqual(
                set(row), {"id", "title", "parent", "link", "children", "blocked_by"}
            )

    def test_reject_changed_authority_or_record(self):
        for change in [
            dict(id=True),
            dict(id=1.0),
            dict(state="private"),
            dict(title="hidden"),
            dict(blocked_by=[99]),
            dict(blockers_incomplete=True),
            dict(outgoing="complete"),
            dict(link="https://example.org/"),
            dict(children=[2, 3]),
        ]:
            source = fixture()
            source["stories"][0].update(change)
            with self.subTest(change=change), self.assertRaises(ValueError):
                maps.project(source)
        for change in [
            dict(unresolved=[7]),
            dict(profile_key="wide"),
            dict(stories=[]),
        ]:
            with self.assertRaises(ValueError):
                maps.project(fixture() | change)

    def test_only_pinned_assets(self):
        import hashlib

        assets = {"style.css": b"body {}", "private.json": b"hidden"}
        with patch.dict(
            maps.ASSETS,
            {"style.css": hashlib.sha256(assets["style.css"]).hexdigest()},
            clear=True,
        ):
            files = maps.render(fixture(), assets)
            self.assertEqual(
                set(files), {"style.css", "map.json", "map.js", "index.html"}
            )
            self.assertIn(
                hashlib.sha256(files["map.json"]).hexdigest().encode(),
                files["index.html"],
            )
            for bad in [{}, {"style.css": b"changed"}]:
                with self.assertRaises(ValueError):
                    maps.render(fixture(), bad)

"""Public synthetic control, with no planning or network access."""

import hashlib
import json
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from tools.story_dashboard import synthetic_pages as pages


class SyntheticPagesTests(unittest.TestCase):
    def setUp(self):
        self.fixture = pages.FIXTURE.read_bytes()
        self.site = Path("/coverage")
        self.fs = Mock()
        self.fs.read_prospective.return_value = self.fixture

    def test_exact_public_projection(self):
        files = pages.render(self.fixture)
        self.assertEqual(set(files), {"index.html", "fixture.json"})
        self.assertEqual(files["fixture.json"], self.fixture)
        fixture = json.loads(self.fixture)
        self.assertEqual(
            set(fixture), {"cutoff", "source", "issue_namespace", "story", "synthetic"}
        )
        self.assertIs(fixture["synthetic"], True)
        self.assertEqual(fixture["issue_namespace"], "321")
        self.assertEqual(
            fixture["story"],
            {
                "id": 139,
                "title": "Synthetic timing fixture",
                "state": "test",
                "descendant_count": 0,
                "url": "https://github.com/synthetic-scope/map-fixture/issues/139",
            },
        )
        html = files["index.html"].decode()
        self.assertEqual(html.count("href="), 1)
        self.assertIn(f'href="{fixture["story"]["url"]}"', html)
        self.assertIn(fixture["source"], html)
        self.assertIn(fixture["cutoff"], html)
        self.assertNotIn("kburson/aitm", html)

    def test_reject_changed_fixture_before_writes(self):
        for raw in (
            self.fixture + b" ",
            self.fixture.replace(b"321", b"654"),
            self.fixture.replace(b"synthetic-scope/map-fixture", b"kburson/aitm"),
            b'{"synthetic":false}',
            b'{"secret":"omitted"}',
        ):
            self.fs.read_prospective.return_value = raw
            with self.assertRaises(ValueError):
                pages.build(self.site, self.fs)
        self.fs.publish.assert_not_called()

    def test_collision_keeps_existing_site(self):
        with patch.object(Path, "exists", return_value=True):
            with self.assertRaises(FileExistsError):
                pages.build(self.site, self.fs)
        self.fs.publish.assert_not_called()

    def test_manifest_and_coverage_isolation(self):
        with (
            patch.object(Path, "exists", return_value=False),
            patch.object(Path, "is_symlink", return_value=False),
        ):
            pages.build(self.site, self.fs)
        release, current = self.fs.publish.call_args_list
        root = self.site / "viewer"
        self.assertEqual(current.args[0], root)
        self.assertEqual(set(current.args[1]), {"index.html", "manifest.json"})
        manifest = current.args[1]["manifest.json"]
        self.assertEqual(release.args[0], root / hashlib.sha256(manifest).hexdigest())
        files = release.args[1]
        self.assertEqual(
            files, {**pages.render(self.fixture), "manifest.json": manifest}
        )
        self.assertEqual(files["index.html"], current.args[1]["index.html"])
        self.assertEqual(
            json.loads(manifest),
            {
                name: hashlib.sha256(files[name]).hexdigest()
                for name in ("index.html", "fixture.json")
            },
        )

"""No real release material, Git checkout or network."""

import hashlib
import json
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from tools.story_dashboard import release_pages as pages


class ReleasePagesTests(unittest.TestCase):
    def setUp(self):
        self.fs = Mock()
        self.site = Path("/coverage")
        self.files = {"index.html": b"a", "snapshot.json": b"{}"}
        hashes = {k: hashlib.sha256(v).hexdigest() for k, v in self.files.items()}
        self.manifest = (
            json.dumps(hashes, sort_keys=True, separators=(",", ":")) + "\n"
        ).encode()
        self.pin = hashlib.sha256(self.manifest).hexdigest()
        self.input = "YQ==.e30="

    @patch.object(Path, "exists", return_value=False)
    @patch.object(Path, "is_symlink", return_value=False)
    def test_release(self, *_):
        with patch.object(pages, "APPROVED", self.pin):
            pages.build(self.site, self.fs, self.input)
        release, root = self.fs.publish.call_args_list
        self.assertEqual(root.args[0], self.site / "viewer")
        self.assertEqual(release.args[0], root.args[0] / self.pin)
        self.assertEqual(
            release.args[1], {**self.files, "manifest.json": self.manifest}
        )
        self.assertEqual(
            root.args[1], {"index.html": b"a", "manifest.json": self.manifest}
        )

    def test_reject_before_publish(self):
        with self.assertRaises(ValueError):
            pages.build(self.site, self.fs, self.input)
        with patch.object(pages, "APPROVED", self.pin):
            for bad in (
                "",
                ".",
                "synthetic ",
                "YQ==",
                "YQ==.e30=.extra",
                "YR==.e30=",
                "YQ==.e31=",
                "YQ==.e30=\n",
                "Yg==.e30=",
                "YQ==.e10=",
                "YQ==.☃",
                "x" * 8193,
            ):
                with self.assertRaisesRegex(ValueError, "^Invalid Pages release$"):
                    pages.build(self.site, self.fs, bad)
        self.fs.publish.assert_not_called()

    def test_rollback(self):
        with patch.object(pages.synthetic_pages, "build") as build:
            pages.build(self.site, self.fs, "synthetic")
            build.assert_called_once_with(self.site, self.fs, expected=pages.ROLLBACK)

    def test_reject_changed_rollback(self):
        with patch.object(pages.synthetic_pages, "render", return_value=self.files):
            with self.assertRaises(ValueError):
                pages.build(self.site, self.fs, "synthetic")
        self.fs.publish.assert_not_called()

    def test_collision(self):
        with (
            patch.object(pages, "APPROVED", self.pin),
            patch.object(Path, "exists", return_value=True),
        ):
            with self.assertRaises(FileExistsError):
                pages.build(self.site, self.fs, self.input)
        self.fs.publish.assert_not_called()

    def test_second_pin(self):
        with (
            patch.object(pages, "REFRESH", self.pin),
            patch.object(Path, "exists", return_value=False),
            patch.object(Path, "is_symlink", return_value=False),
        ):
            pages.build(self.site, self.fs, self.input)
        self.assertEqual(
            self.fs.publish.call_args_list[0].args[1]["manifest.json"], self.manifest
        )

    def test_generation(self):
        for value in ("withdraw", "synthetic", self.input):
            expected = hashlib.sha256(value.encode()).hexdigest()
            with (
                patch.object(pages, "build") as build,
                patch.object(Path, "is_file", return_value=True),
            ):
                for bad in ("", "old", expected + "\n"):
                    with self.assertRaises(ValueError):
                        pages.stage(self.site, self.fs, value, bad)
                build.assert_not_called()
                self.assertEqual(
                    pages.stage(self.site, self.fs, value, expected), expected
                )
                build.assert_called_once_with(self.site, self.fs, value)

    def test_withdraw(self):
        with (
            patch.object(Path, "exists", return_value=False),
            patch.object(Path, "is_symlink", return_value=False),
        ):
            with patch.object(Path, "is_file", return_value=False):
                with self.assertRaises(ValueError):
                    pages.stage(self.site, self.fs, "withdraw", None)
            with patch.object(Path, "is_file", return_value=True):
                pages.stage(self.site, self.fs, "withdraw", None)
        self.fs.publish.assert_not_called()

    def test_withdraw_collision(self):
        for exists in (True, False):
            with (
                patch.object(Path, "exists", return_value=exists),
                patch.object(Path, "is_symlink", return_value=not exists),
            ):
                with self.assertRaises(FileExistsError):
                    pages.build(self.site, self.fs, "withdraw")
        self.fs.publish.assert_not_called()

    @patch.object(Path, "is_file", return_value=True)
    @patch.object(pages, "build")
    @patch.object(pages.hosted_map, "stage")
    def test_map_opt_in(self, stage, build, _):
        value = "operator"
        generation = hashlib.sha256(value.encode()).hexdigest()
        pages.stage(self.site, self.fs, value, generation, rehearsal="fixture")
        stage.assert_not_called()
        with self.assertRaises(ValueError):
            pages.stage(self.site, self.fs, value, "stale", map_generation="requested")
        stage.assert_not_called()
        pages.stage(
            self.site,
            self.fs,
            value,
            generation,
            rehearsal="fixture",
            map_generation="requested",
        )
        stage.assert_called_once_with(
            self.site, self.fs, "fixture", "requested", pages.REFRESH
        )

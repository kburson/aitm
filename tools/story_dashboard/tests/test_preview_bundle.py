"""Offline publication protocol with synthetic metrics and injected lineage."""

import json
import tempfile
import unittest
from contextlib import redirect_stderr
from io import StringIO
from pathlib import Path
from unittest.mock import Mock, patch

from tools.story_dashboard import preview
from tools.story_dashboard import preview_data as data


def fixture(pin=data.BEFORE, cutoff=data.CUTOFF, built="2026-11-13T00:00:00Z"):
    return data.build_preview(
        *data._serialize(*data._synthetic(pin, cutoff)),
        builder_sha=data.CURRENT,
        built_at_utc=built,
    )


class BundleTests(unittest.TestCase):
    def test_render_and_manifest(self):
        obj = fixture()
        files = preview._bundle(obj, 12)
        page = files["index.html"].decode()
        for marker in (
            "Not yet verified",
            "Pending response",
            "Recorded subtotal",
            "Evidence through",
            "Unpriced usage",
            "Working wall",
            "Direct Actual",
            "Timing through",
            "Usage through",
            data.BEFORE,
        ):
            self.assertIn(marker, page)
        self.assertNotIn("script src", page)
        self.assertEqual(json.loads(files["preview.json"]), obj)
        manifest = json.loads(files["manifest.json"])
        for name in ("index.html", "preview.json"):
            self.assertEqual(manifest["files"][name], data._sha(files[name]))
        self.assertNotEqual(manifest["planning_sha"], manifest["files"]["preview.json"])
        self.assertEqual(files, preview._bundle(obj, 12))
        with self.assertRaises(ValueError):
            preview._bundle(obj, 0)

    def test_channel_and_order(self):
        first = fixture()
        later = fixture(cutoff="2026-11-12T01:00:00Z")
        self.assertTrue(preview._advance(first, later, False, Mock()))
        self.assertFalse(preview._advance(first, first, True, Mock()))
        for old, new in ((later, first), (first, first)):
            with self.assertRaises(ValueError):
                preview._advance(old, new, False, Mock())
        self.assertNotEqual(
            preview._channel(first),
            preview._channel(
                first | {"visibility": "local-review", "reader_sha": data.HISTORICAL}
            ),
        )

    def test_escaped_text(self):
        obj = fixture()
        obj["stories"][0]["title"] = "<img onerror='x'>"
        page = preview._render(obj, 1)
        self.assertNotIn(b"<img", page)
        self.assertIn(b"&lt;img", page)

    def test_controlled_cli_errors(self):
        stderr = StringIO()
        with redirect_stderr(stderr), self.assertRaises(SystemExit):
            preview.main(["--private-canary"])
        self.assertNotIn("private-canary", stderr.getvalue())


class PublisherTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.git = Mock()
        self.path = self.publish(fixture())
        self.pointer = self.path.parent.parent / "current.json"
        self.prior = self.pointer.read_bytes()

    def publish(self, obj):
        return preview._publish(obj, 24, self.root, self.git)

    def test_replay_and_reversed_publish(self):
        self.assertEqual(self.publish(fixture()), self.path)
        self.assertEqual(self.prior, self.pointer.read_bytes())
        next_path = self.publish(fixture(data.AFTER))
        self.git.run.assert_called_with(
            "merge-base", "--is-ancestor", data.BEFORE, data.AFTER
        )
        self.assertTrue(next_path.is_file() and self.path.is_file())
        current = self.pointer.read_bytes()
        self.git.run.side_effect = ValueError("diverged")
        with self.assertRaises(ValueError):
            self.publish(fixture())
        self.assertEqual(current, self.pointer.read_bytes())

    def test_conflict_and_interruption_preserve_last_valid(self):
        with self.assertRaises(ValueError):
            self.publish(fixture(built="2026-11-14T00:00:00Z"))
        with (
            patch.object(preview, "atomic_write", side_effect=OSError()),
            self.assertRaises(OSError),
        ):
            self.publish(fixture(data.AFTER))
        self.assertEqual(self.prior, self.pointer.read_bytes())
        self.assertTrue(self.path.exists())
        self.assertTrue(self.publish(fixture(data.AFTER)).exists())

    def test_malformed_or_partial_previous_bundle(self):
        for raw in (b"{}", b"null", b"[]", b"bad"):
            self.pointer.write_bytes(raw)
            with self.assertRaises(ValueError):
                self.publish(fixture(data.AFTER))
            self.assertEqual(raw, self.pointer.read_bytes())
        self.pointer.write_bytes(self.prior)
        self.path.write_bytes(b"changed")
        with self.assertRaises(ValueError):
            self.publish(fixture(data.AFTER))
        self.assertEqual(self.prior, self.pointer.read_bytes())

    def test_competing_older_build_waits_and_rereads(self):
        from concurrent.futures import ThreadPoolExecutor
        from threading import Event

        entered = Event()
        release = Event()
        contender = Event()
        write = preview.atomic_write

        def pause(pointer, raw):
            entered.set()
            self.assertTrue(release.wait(5))
            write(pointer, raw)

        def older():
            contender.set()
            return self.publish(fixture(cutoff="2026-11-12T01:00:00Z"))

        with (
            patch.object(preview, "atomic_write", side_effect=pause),
            ThreadPoolExecutor(2) as pool,
        ):
            winner = pool.submit(self.publish, fixture(cutoff="2026-11-12T02:00:00Z"))
            self.assertTrue(entered.wait(5))
            loser = pool.submit(older)
            self.assertTrue(contender.wait(5))
            release.set()
            page = winner.result(timeout=5)
            with self.assertRaises(ValueError):
                loser.result(timeout=5)
        self.assertEqual(
            json.loads(self.pointer.read_bytes())["bundle"], page.parent.name
        )

    def test_no_canaries_or_raw_evidence(self):
        snapshot, validation = data._synthetic(data.AFTER, data.CUTOFF)
        row = snapshot["stories"][0]
        row["title"] = "private-canary"
        row["timing"]["contributions"] = [{"actor": "private-canary"}]
        row["timing"]["actual"]["evidence"] = [{"source_ref": "private-canary"}]
        snapshot["stories"].append(
            {"id": 6789, "title": "private-canary", "parent": None, "descendants": []}
        )
        obj = data.build_preview(
            *data._serialize(snapshot, validation),
            builder_sha=data.CURRENT,
            built_at_utc=data.CUTOFF,
        )
        for raw in preview._bundle(obj, 24).values():
            self.assertNotIn(b"private-canary", raw)
        with self.assertRaises(ValueError):
            preview._publish(obj, 24, Path.cwd(), self.git)

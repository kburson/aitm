"""Isolated M6 projection checks. No live repositories or operator data."""

import json
import unittest
from unittest.mock import Mock, patch

from tools.story_dashboard import preview_data as data

BUILD = {"builder_sha": "a" * 40, "built_at_utc": "2026-11-13T00:00:00Z"}


class ProjectionTests(unittest.TestCase):
    def setUp(self):
        self.snap, self.report = data._synthetic(data.AFTER, data.CUTOFF)
        self.row = self.snap["stories"][0]

    def project(self, **kwargs):
        return data.build_preview(
            *data._serialize(self.snap, self.report), **(BUILD | kwargs)
        )

    def test_distinct_watermarks_zero_pending_cost_and_redaction(self):
        self.row["title"] = "private"
        self.row["timing"]["contributions"] = [{"actor": "private"}]
        self.row["timing"]["actual"]["evidence_through_utc"] = "2026-11-11T01:00:00Z"
        self.row["cost"]["direct"]["evidence_through_utc"] = "2026-11-11T02:00:00Z"
        self.row["cost"]["direct"]["gaps"].append({"code": "private"})
        output = self.project()
        self.assertNotIn("private", json.dumps(output))
        self.assertEqual(output["timing_through_utc"], "2026-11-11T01:00:00Z")
        self.assertEqual(output["usage_through_utc"], "2026-11-11T02:00:00Z")
        metrics = output["stories"][0]["metrics"]
        self.assertEqual(metrics["direct_actual"]["value"], 0)
        self.assertEqual(metrics["actual"]["coverage"], "partial")
        self.assertTrue(metrics["owner_wait"]["pending"])
        self.assertIsNone(metrics["owner_wait"]["value"])
        self.assertEqual(metrics["direct_cost"]["basis"], "API-equivalent USD")
        self.assertIn("Unpriced usage", metrics["direct_cost"]["reasons"])
        self.assertEqual(
            metrics["descendant_actual"]["reasons"], ["No descendants in this scope"]
        )
        self.assertFalse(any(m["last_verified_at_utc"] for m in metrics.values()))

    def test_reasons_are_ordered(self):
        metric = self.row["timing"]["actual"]
        metric["reasons"] = [
            "open-elapsed-scope",
            "missing-work-evidence",
            "invalid-ancestry",
            "private",
        ]
        self.assertEqual(
            self.project()["stories"][0]["metrics"]["actual"]["reasons"],
            [
                "Unresolved scope",
                "No work receipt",
                "Open elapsed boundary",
                "No qualifying evidence",
            ],
        )
        metric["reasons"] = []
        self.assertEqual(
            self.project()["stories"][0]["metrics"]["actual"]["reasons"],
            ["No qualifying evidence"],
        )

    def test_excluded_descendant(self):
        self.snap["stories"].append(
            {"id": 6789, "parent": 139, "descendants": [], "title": "private"}
        )
        with self.assertRaises(ValueError):
            self.project()
        self.row["descendants"] = [6789]
        output = self.project()
        self.assertNotIn("6789", json.dumps(output))
        for key in (
            "actual",
            "working_wall",
            "owner_wait",
            "descendant_actual",
            "inclusive_cost",
        ):
            metric = output["stories"][0]["metrics"][key]
            self.assertEqual(metric["reasons"], ["Scope excluded"])
            self.assertIsNone(metric["value"])
            self.assertIsNone(metric["evidence_through_utc"])

    def test_malformed_fails_closed(self):
        for obj, key, value in [
            (self.snap, "repository", "private"),
            (self.snap, "schema", "private"),
            (self.row, "id", 139.0),
            (self.row, "state", "private"),
            (self.row, "parent", 139),
            (self.row, "descendants", [999]),
            (self.row, "descendants", None),
            (self.row["timing"]["actual"], "milliseconds", True),
            (
                self.row["timing"]["actual"],
                "evidence_through_utc",
                "2026-11-13T00:00:00Z",
            ),
            (self.row["cost"]["direct"], "basis", "private"),
            (self.row["cost"]["direct"], "priced_usd", "private"),
        ]:
            with (
                self.subTest(key=key),
                patch.dict(obj, {key: value}),
                self.assertRaisesRegex(ValueError, "^Invalid preview input$"),
            ):
                self.project()

    def test_bad_digest_noncanonical_untrusted_and_conflicting_stamps(self):
        snap, report = data._serialize(self.snap, self.report)
        for pair in ((snap + b" ", report), (snap, report + b" "), (snap, b"{}")):
            with self.assertRaises(ValueError):
                data.build_preview(*pair, **BUILD)
        for records in ([b"{}"], [b"{}", b"{}"]):
            with self.assertRaises(ValueError):
                self.project(metric_verifications=records)

    def test_production_requires_oracle_and_git_ancestry(self):
        git = Mock()
        with (
            patch.object(data, "_Git", return_value=git),
            patch.object(
                data,
                "_reader_bytes",
                return_value=data._serialize(self.snap, self.report),
            ),
        ):
            git.run.return_value = b"a" * 40 + b"\n"
            with self.assertRaises(ValueError):
                data.rebuild_preview(
                    ".", data.AFTER, data.CUTOFF, visibility="local-review", **BUILD
                )
        git.run.side_effect = ValueError("private")
        with self.assertRaises(ValueError):
            data._read_verification(git, data.AFTER)
        git.run.assert_called_with(
            "merge-base", "--is-ancestor", data.AFTER, data.VERIFICATION_PIN
        )

    def test_precise_verification_binding(self):
        receipt = "1" * 64
        through = "2026-11-11T00:00:00Z"
        keys = ["actual", "working_wall"]
        for key in keys:
            self.row["timing"][key].update(
                milliseconds=1208,
                coverage="partial",
                evidence_through_utc=through,
                evidence=[
                    {"path": "private", "receipt_sha256": receipt, "reason": None}
                ],
            )
        pair = data._serialize(self.snap, self.report)
        digest = data._sha(pair[0])
        record = {
            "schema": "aitm.m6-preview-metric-verification/v1",
            "repository": data.REPOSITORY,
            "project": "aitm",
            "story": 139,
            "after_pin": data.AFTER,
            "as_of_utc": data.CUTOFF,
            "snapshot_sha256": digest,
            "verified_metrics": keys,
            "metric_scopes": dict.fromkeys(keys, "inclusive-story"),
            "verified_at_utc": "2026-11-12T00:17:47.654Z",
            "receipt_sha256": receipt,
            "receipt_path": "private",
            "timing": self.row["timing"],
        }

        def verify(**changes):
            raw = json.dumps(record | changes).encode()
            with (
                patch.object(data, "_RECORD_SHA", data._sha(raw)),
                patch.dict(
                    data._ORACLES,
                    {(data.HISTORICAL, data.AFTER): tuple(map(data._sha, pair))},
                ),
            ):
                return data._project(
                    *pair,
                    **BUILD,
                    reader_sha=data.HISTORICAL,
                    metric_verifications=[raw],
                )

        output = verify()
        self.assertNotIn("private", json.dumps(output))
        metrics = output["stories"][0]["metrics"]
        self.assertEqual(
            {
                k: m["last_verified_at_utc"]
                for k, m in metrics.items()
                if m["last_verified_at_utc"]
            },
            dict.fromkeys(keys, record["verified_at_utc"]),
        )
        for change in [
            {"project": "other"},
            {"story": 209},
            {"after_pin": data.BEFORE},
            {"verified_metrics": ["actual", "owner_wait"]},
            {"metric_scopes": {}},
            {"snapshot_sha256": "2" * 64},
            {"receipt_sha256": "3" * 64},
            {"verified_at_utc": through},
            {"verified_at_utc": "2026-11-14T00:00:00Z"},
            {"timing": {"actual": record["timing"]["actual"] | {"milliseconds": 1209}}},
        ]:
            with self.subTest(change=change), self.assertRaises(ValueError):
                verify(**change)

    def test_reader_requires_approved_module_digests(self):
        source = Mock()
        source.run.return_value = b"private"
        with patch.object(data.subprocess, "run") as run, self.assertRaises(ValueError):
            data._reader_bytes(source, data.HISTORICAL, None, data.AFTER)
        run.assert_not_called()

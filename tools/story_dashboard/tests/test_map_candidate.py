"""In-memory, invented records only."""

import hashlib
import json
import unittest
from unittest.mock import patch

from tools.story_dashboard import map_candidate as candidate


def digest(data):
    return hashlib.sha256(data).hexdigest()


class CandidateTests(unittest.TestCase):
    def setUp(self):
        ids = (11, 15, 20)
        links = tuple(f"https://github.com/example/fixture/issues/{n}" for n in ids)
        cutoff = "2026-01-02T03:04:05Z"
        notice = "Restricted view. Children and dependencies may be omitted, even when lists are empty. Readiness is withheld."
        rows = [
            dict(
                id=n,
                title=f"Row {n}",
                link=url,
                parent=None if n == 11 else 11,
                children=[15, 20] if n == 11 else [],
                blocked_by=[15] if n == 20 else [],
            )
            for n, url in zip(ids, links, strict=True)
        ]
        self.raw = json.dumps(
            dict(
                version="aitm.public-dependencies/v1",
                epic=11,
                coverage=notice,
                cutoff=cutoff,
                stories=rows,
            ),
            sort_keys=True,
            separators=(",", ":"),
        ).encode()
        self.records = [
            {
                "schema": "aitm.story/v0",
                "kind": "epic" if r["parent"] is None else "story",
                "issue": r["link"],
                "blocked-by": r["blocked_by"],
                "id": r["id"],
                "title": r["title"],
                "parent": r["parent"],
                "children": r["children"],
            }
            for r in rows
        ]
        self.assets = {"style.css": b"test", "private.json": b"excluded"}
        self.opts = dict(
            ids=ids,
            links=links,
            cutoff=cutoff,
            expected=digest(self.raw),
            assets=self.assets,
        )
        pins = patch.dict(candidate.ASSETS, {"style.css": digest(b"test")}, clear=True)
        pins.start()
        self.addCleanup(pins.stop)

    def test_closed_inventory_and_hidden_edits(self):
        files = candidate.render(self.records, **self.opts)
        self.assertEqual(set(files), {"index.html", "map.js", "style.css", "map.json"})
        self.assertEqual(files["map.json"], self.raw)
        self.assertIn(json.loads(self.raw)["coverage"].encode(), files["index.html"])
        self.assertIn(digest(self.raw).encode(), files["index.html"])
        self.assertNotIn(b"Synthetic", files["index.html"])
        self.records[0].update(
            children=[99, 20, 15], commit="excluded", state="excluded"
        )
        self.records[1].update({"blocked-by": [99], "blocking": [99, 11]})
        self.assertEqual(candidate.render(self.records, **self.opts), files)

    def test_source_and_relationship_drift(self):
        for idx, mutation in [
            (0, dict(children=[15])),
            (0, dict(children=[15, 20, 20])),
            (0, dict(id=11.0)),
            (1, dict(parent=99)),
            (1, dict(issue="https://example.org/")),
            (2, dict(kind="epic")),
            (2, dict(title="different")),
            (2, dict(schema="unknown")),
            (2, {"blocked-by": []}),
            (2, {"blocked-by": [15.0]}),
            (1, {"blocked-by": [20]}),
        ]:
            records = self.records.copy()
            records[idx] = records[idx] | mutation
            with self.subTest(change=mutation), self.assertRaises(ValueError):
                candidate.render(records, **self.opts)
        with self.assertRaises(ValueError):
            candidate.render(self.records + [self.records[0]], **self.opts)

    def test_wrong_authority_or_assets(self):
        for change in [
            dict(links=self.opts["links"][::-1]),
            dict(expected="0" * 64),
            dict(ids=(11, 15, 15)),
            dict(cutoff="2026-01-02T03:04:06Z"),
            dict(assets={}),
            dict(assets={"style.css": b"altered"}),
        ]:
            with self.subTest(change=change), self.assertRaises(ValueError):
                candidate.render(self.records, **(self.opts | change))

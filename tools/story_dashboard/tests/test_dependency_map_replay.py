"""Opt-in end-to-end replay with real planning objects and Graphviz."""

import json
import os
import re
import shutil
import tempfile
import unittest
import xml.etree.ElementTree as ET
from itertools import pairwise
from pathlib import Path

from tools.story_dashboard.dependency_map import main
from tools.story_dashboard.evidence import _Git

PINS = (
    ("05d33307c0164557359cb605e78158fc73d177d5", "2026-11-12T13:02:14Z", "plan"),
    ("ea4a8384255e6ad8f28c69ffbd54f5399be0e78c", "2026-11-12T13:02:20Z", "develop"),
)
RECEIPT = ".aitm/stories/001/133/plan/leaf-issue-receipt.json"


def _contents(path):
    return {p.name: p.read_bytes() for p in path.iterdir()}


class DependencyMapReplayTests(unittest.TestCase):
    def test_epic_133_at_both_planning_pins(self):
        repo = os.getenv("AITM_DEPENDENCY_REPLAY_REPO")
        if repo is None:
            self.skipTest("historical replay not requested")
        self.assertTrue(repo.strip(), "provide a planning repository root")
        self.assertIsNotNone(shutil.which("dot"), "Graphviz dot is required")
        git = _Git(Path(repo))
        for pin, _, _ in PINS:
            git.commit_bytes(pin)
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        baseline = None
        for pin, cutoff, state in PINS:
            with self.subTest(pin=pin):
                leaves = json.loads(git.read(git.tree(pin, RECEIPT)[RECEIPT]))["leaves"]
                ids = {row["key"]: row["number"] for row in leaves}
                declared = {
                    (ids[key], row["number"]) for row in leaves for key in row["deps"]
                }
                self.assertEqual(len(set(ids.values())), 41)
                self.assertEqual(len(declared), 64)
                self.assertNotIn((160, 162), declared)
                output = root / pin
                self.assertEqual(
                    main(
                        [
                            "--repo",
                            repo,
                            "--commit",
                            pin,
                            "--epic",
                            "133",
                            "--visibility-profile",
                            "private-local-v1",
                            "--output",
                            str(output),
                        ]
                    ),
                    0,
                )
                files = _contents(output)
                for data in files.values():
                    for token in (pin, cutoff, "private-local-v1"):
                        self.assertIn(token.encode(), data)
                displayed = self._renderings(files, ids, state)
                paths = self._audit(files, declared, displayed)
                if baseline is None:
                    baseline = displayed, paths, output, files
                else:
                    old_edges, old_paths, old_output, old_files = baseline
                    self.assertEqual(displayed, old_edges)
                    self.assertEqual(paths, old_paths)
                    self.assertEqual(_contents(old_output), old_files)

    def _renderings(self, files, ids, state):
        chart = (
            files["dependency-map.md"]
            .decode()
            .split("flowchart TB\n")[1]
            .split("```")[0]
        )
        svg = ET.fromstring(files["dependency-map.svg"])
        audit = files["dependency-audit.md"].decode()
        nodes = {f"n{i}" for i in (*ids.values(), 133, 2)}
        self.assertCountEqual(re.findall(r"^  (n\d+)\[", chart, re.M), nodes)
        self.assertCountEqual(
            [g.findtext("{*}title") for g in svg.findall(".//{*}g[@class='node']")],
            nodes,
        )
        for text in (chart, "".join(svg.itertext()), audit):
            self.assertIn(f"#142 · {state} · Child", text)
            self.assertIn("Epic gate", text)
        self.assertIn('n133 -->|"Epic gate"| n2', chart)
        self.assertIn("Epic gate #133 → #2", audit)
        arrows = re.findall(r"^  n(\d+) --> n(\d+)$", chart, re.M)
        displayed = {(int(a), int(b)) for a, b in arrows}
        self.assertEqual(chart.count("-->"), 56)
        self.assertEqual(len(arrows), 55)
        self.assertEqual(len(displayed), 55)
        self.assertCountEqual(
            [g.findtext("{*}title") for g in svg.findall(".//{*}g[@class='edge']")],
            [f"n{a}->n{b}" for a, b in displayed | {(133, 2)}],
        )
        return displayed

    def _audit(self, files, declared, displayed):
        audit = files["dependency-audit.md"].decode()
        paths = {}
        for a, b, path in re.findall(r"^- #(\d+) → #(\d+) via (.+)$", audit, re.M):
            edge = int(a), int(b)
            route = tuple(int(x.removeprefix("#")) for x in path.split(" → "))
            self.assertNotIn(edge, paths)
            self.assertEqual((route[0], route[-1]), edge)
            self.assertGreaterEqual(len(route), 3)
            self.assertTrue(set(pairwise(route)) <= displayed)
            paths[edge] = route
        self.assertEqual(len(paths), 9)
        self.assertEqual(set(paths), declared - displayed)
        return paths

import io
import re
import shutil
import tempfile
import unittest
import xml.etree.ElementTree as ET
from contextlib import redirect_stderr
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

from dashboard_git_fixture import DashboardGit
from dependency_fixture import CASES, admit_case, pin_case, read_case

from tools.story_dashboard import dependency_map as cli
from tools.story_dashboard.dependency_graph import project_dependencies
from tools.story_dashboard.dependency_source import (
    load_dependency_profile,
    read_dependency_snapshot,
)

STAMP = "2026-11-10T21:00:00Z"
with_dot = unittest.skipUnless(shutil.which("dot"), "Graphviz unavailable")


def contents(path):
    return {p.name: p.read_bytes() for p in path.iterdir()}


class DependencyMapCliTests(unittest.TestCase):
    def setUp(self):
        self.git = DashboardGit(STAMP)
        self.git.attach(self)
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.out = self.root / "bundle"

    def pin(self, name, title=None):
        case = read_case(CASES / f"{name}.json")
        if title:
            case["records"][1]["title"] = title
        repo, commit, approval = pin_case(self.git, self.root / name, case)
        policy = case["profile"]
        self.args = [
            "--repo",
            str(repo),
            "--commit",
            commit,
            "--epic",
            "1",
            "--visibility-profile",
            policy["key"],
        ]
        if approval:
            self.args += ["--attachment-destination", policy["destination"]]
        self.profile = load_dependency_profile(
            repo, commit, policy["key"], policy["destination"], approval=approval
        )
        self.snapshot = read_dependency_snapshot(repo, commit, self.profile)
        return case["expected"]

    def invoke(self, path, success=True):
        with redirect_stderr(io.StringIO()) as errors:
            status = cli.main([*self.args, "--output", str(path)])
        self.assertEqual(status == 0, success, errors.getvalue())
        self.assertEqual(
            errors.getvalue(), "" if success else "Dependency map unavailable.\n"
        )

    @with_dot
    def test_cli_bundle_renderers_agree(self):
        expected = self.pin("diamond")
        self.invoke(self.out)
        first = contents(self.out)
        self.assertEqual(
            set(first),
            {"dependency-map.md", "dependency-map.svg", "dependency-audit.md"},
        )
        for data in first.values():
            for token in (
                STAMP,
                self.profile.commit,
                self.profile.key,
                self.profile.digest,
                "incoming complete",
                "outgoing complete",
            ):
                self.assertIn(token, data.decode())
        chart = first["dependency-map.md"].decode()
        svg = ET.fromstring(first["dependency-map.svg"])
        edges = [f"n{a}->n{b}" for a, b in expected["displayed"]]
        self.assertCountEqual(
            [g.findtext("{*}title") for g in svg.findall(".//{*}g[@class='edge']")],
            edges,
        )
        self.assertCountEqual(
            re.findall(r"n\d+ --> n\d+", chart),
            [e.replace("->", " --> ") for e in edges],
        )
        for n in expected["nodes"]:
            label = f"#{n['id']} · {n['state']}"
            self.assertIn(label, chart)
            self.assertIn(label, "".join(svg.itertext()))
        self.assertIn(
            "#2 → #21 via #2 → #4 → #20 → #21", first["dependency-audit.md"].decode()
        )
        again = self.root / "again"
        self.invoke(again)
        for name in ("dependency-map.md", "dependency-audit.md"):
            self.assertEqual(first[name], (again / name).read_bytes())

    @with_dot
    def test_cli_keeps_prior_bundle_on_failure(self):
        self.pin("diamond")
        self.invoke(self.out)
        prior = contents(self.out)
        self.invoke(self.out, False)
        target = self.root / "new"
        write = Path.write_bytes

        def fail_second(path, data):
            if path.suffix == ".svg":
                self.assertTrue((path.parent / "dependency-map.md").exists())
                raise OSError("private path")
            return write(path, data)

        with patch.object(Path, "write_bytes", fail_second):
            self.invoke(target, False)
        with patch.object(
            cli.subprocess,
            "run",
            return_value=cli.subprocess.CompletedProcess([], 0, b"<svg/>"),
        ):
            self.invoke(target, False)
        self.assertEqual(contents(self.out), prior)
        self.assertEqual(set(self.root.iterdir()), {self.out, self.root / "diamond"})

    def test_exclusive_publish_preserves_racing_empty_directory(self):
        stage = self.root / "stage"
        stage.mkdir()
        (stage / "file").touch()
        self.out.mkdir()
        with self.assertRaises(FileExistsError):
            cli._publish(stage, self.out)
        self.assertEqual(contents(self.out), {})
        self.assertTrue((stage / "file").exists())

    def test_cli_holds_without_owner_approval(self):
        self.pin("restricted-intermediate")
        self.invoke(self.out, False)
        self.args += ["--unrecognized", "Secret"]
        self.invoke(self.out, False)
        self.assertFalse(self.out.exists())

    @with_dot
    def test_restricted_bundle_matches_only_admitted_input(self):
        self.pin("restricted-intermediate")
        admitted = project_dependencies(self.snapshot, 1)
        cli.write_bundle(admitted, self.out)
        clean = self.root / "clean"
        case = read_case(CASES / "restricted-intermediate.json")
        case["records"] = [r for r in case["records"] if r["id"] != 987654321]
        for record in case["records"]:
            for field in ("children", "blocked-by", "blocking"):
                record[field] = [i for i in record[field] if i != 987654321]
        baseline = admit_case(self.git, self.root / "baseline", case)
        # The source pin is explicitly authorized and necessarily changes with the tree.
        projection = replace(project_dependencies(baseline, 1), commit=admitted.commit)
        cli.write_bundle(projection, clean)
        self.assertEqual(contents(self.out), contents(clean))
        for data in contents(self.out).values():
            self.assertNotIn(b"Secret", data)
            self.assertNotIn(b"987654321", data)
            self.assertIn(b"https://example.org/issues/227", data)
            self.assertIn(b"team-plan", data)
            self.assertIn(b"incoming restricted", data)
        self.assertIn(
            "Missing reverse #193 → #227",
            (self.out / "dependency-audit.md").read_text(),
        )

    @with_dot
    def test_labels_are_inert(self):
        title = r'"] --> n7 [<script>&amp; \N' + chr(96)
        self.pin("diamond", title)
        self.invoke(self.out)
        for name, data in contents(self.out).items():
            self.assertNotIn(b"<script>", data)
            if name.endswith(".svg"):
                self.assertIn(title, "".join(ET.fromstring(data).itertext()))
            else:
                self.assertNotIn(b"] --> n7", data)

    @with_dot
    def test_boundary_gate_and_partial_labels(self):
        for case, labels in (
            ("nested-boundary", ["Boundary within #4"]),
            ("epic-gates", ["Epic gate"]),
            ("partial-incoming", ["incoming partial", "#9 · Unknown"]),
        ):
            self.pin(case)
            out = self.root / (case + "-out")
            self.invoke(out)
            for data in contents(out).values():
                for label in labels:
                    self.assertIn(label, data.decode())

    @with_dot
    def test_invalid_xml_character_cannot_publish_broken_svg(self):
        self.pin("diamond")
        graph = project_dependencies(self.snapshot, 1)
        broken = replace(graph.nodes[0], title="broken" + chr(1) + "label")
        with self.assertRaises(ValueError):
            cli.write_bundle(replace(graph, nodes=(broken, *graph.nodes[1:])), self.out)
        self.assertFalse(self.out.exists())

import json
import tempfile
import unittest
from pathlib import Path

from dashboard_git_fixture import DashboardGit
from dependency_fixture import CASES, admit_case, read_case


class DependencyGraphTests(unittest.TestCase):
    def setUp(self):
        self.maxDiff = None
        self.git = DashboardGit("2026-11-10T21:00:00Z")
        self.git.attach(self)
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))

    def test_projection_matches_shared_contract(self):
        from tools.story_dashboard.dependency_graph import project_dependencies

        paths = sorted(CASES.glob("*.json"))
        self.assertTrue(paths)
        for path in paths:
            with self.subTest(case=path.stem):
                case = read_case(path)
                snapshot = admit_case(self.git, self.root / path.stem, case)
                expected = case["expected"]
                if "error" in expected:
                    with self.assertRaisesRegex(ValueError, expected["error"]) as held:
                        project_dependencies(snapshot, case["epic_id"])
                    if "participants" in expected:
                        self.assertEqual(
                            list(held.exception.participants), expected["participants"]
                        )
                    continue

                projection = project_dependencies(snapshot, case["epic_id"])
                self.assertEqual(projection.as_dict(), expected)
                if snapshot.profile.attachment:
                    self.assertNotIn("987654321", repr(projection))
                    self.assertNotIn("Secret", json.dumps(projection.as_dict()))

    def test_restricted_intermediate_is_removed_by_source_admission(self):
        case = read_case(CASES / "restricted-intermediate.json")
        admitted = admit_case(self.git, self.root / "restricted", case)
        self.assertEqual(set(admitted.records), {1, 193, 227})
        self.assertEqual(admitted.records[227].blocked_by, (193,))
        self.assertEqual(admitted.records[193].blocking, ())
        self.assertNotIn("987654321", repr(admitted))

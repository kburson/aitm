import unittest
from dataclasses import replace
from datetime import UTC, datetime

from tools.story_dashboard.dependency_graph import DependencyCycle, project_dependencies
from tools.story_dashboard.dependency_source import (
    PRIVATE,
    AdmittedSnapshot,
    Profile,
    Record,
)


def snapshot(children, blockers):
    parents = dict.fromkeys(children, 1)
    records = {
        i: Record(i, f"Story {i}", None, None, blockers.get(i, ()), (), None)
        for i in {1, *children, *blockers}
    }
    pin = "a" * 40
    return AdmittedSnapshot(
        pin,
        datetime(2026, 12, 1, tzinfo=UTC),
        Profile(pin, PRIVATE, "b" * 64, None, frozenset({"blocking", "state"})),
        records,
        parents,
        {},
        {},
        {},
        dict.fromkeys(records, "complete"),
        dict.fromkeys(records, "complete"),
    )


class DependencyProjectionTests(unittest.TestCase):
    def test_witness_uses_final_edges_and_prefers_fewer_hops(self):
        source = snapshot(
            (2, 3, 4, 5, 6, 10),
            {3: (2,), 4: (2, 3), 5: (4,), 6: (2, 5, 10), 10: (2,)},
        )
        result = project_dependencies(source, 1).as_dict()
        self.assertEqual(
            result["omitted"],
            [
                {"edge": [2, 4], "path": [2, 3, 4]},
                {"edge": [2, 6], "path": [2, 10, 6]},
            ],
        )
        self.assertIn([2, 6], result["declared"])

    def test_witness_cannot_reuse_a_shortcut(self):
        source = snapshot((2, 3, 4, 5), {3: (2,), 4: (2, 3), 5: (2, 4)})
        self.assertEqual(
            project_dependencies(source, 1).as_dict()["omitted"][-1],
            {"edge": [2, 5], "path": [2, 3, 4, 5]},
        )

    def test_cycle_reports_only_incident_participants(self):
        source = snapshot(
            (2, 3), {1: (4,), 2: (1,), 3: (2,), 4: (2,), 5: (6,), 6: (5,)}
        )
        with self.assertRaises(DependencyCycle) as error:
            project_dependencies(source, 1)
        self.assertEqual(error.exception.participants, (1, 2, 4))

    def test_chain_beyond_boundary_is_out_of_scope(self):
        source = snapshot((2,), {2: (4,), 3: (2,), 4: (3,)})
        result = project_dependencies(source, 1).as_dict()
        self.assertEqual(result["declared"], [[2, 3], [4, 2]])

    def test_explicit_removal_overrides_epic_claim(self):
        source = snapshot((2,), {3: (2,)})
        source = replace(source, child_claims={3: (1,)}, own_parents={3: (None, True)})
        result = project_dependencies(source, 1).as_dict()
        self.assertEqual(result["children"], [2])
        self.assertEqual(
            result["boundary"], [{"edge": [2, 3], "containing_child": None}]
        )

    def test_ambiguous_external_ancestry_leaves_only_affected_direction_partial(self):
        source = snapshot((2,), {2: (3,), 3: ()})
        source = replace(source, gaps={3: ("ancestry-conflict",)})
        result = project_dependencies(source, 1).as_dict()
        self.assertEqual(
            result["coverage"][-1],
            {"id": 2, "incoming": "partial", "outgoing": "complete"},
        )

    def test_malformed_required_list_with_known_edges_still_holds(self):
        source = snapshot((2, 3), {2: (3,)})
        with self.assertRaises(ValueError):
            project_dependencies(replace(source, gaps={2: ("invalid-blocked-by",)}), 1)

    def test_reverse_fields_do_not_prove_missing_edges_when_declaration_damaged(self):
        source = snapshot((2,), {3: (2,), 4: ()})
        source.records[2] = replace(source.records[2], blocking=(4,))
        source.records[4] = replace(source.records[4], blocked_by=None)
        source = replace(source, gaps={4: ("invalid-blocked-by",)})
        result = project_dependencies(source, 1).as_dict()
        self.assertEqual(result["missing_reverse"], [[2, 3]])
        self.assertEqual(result["extra_reverse"], [])

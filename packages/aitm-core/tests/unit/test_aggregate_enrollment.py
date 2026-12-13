from uuid import UUID

import pytest

from aitm_core.delivery.aggregate_enrollment import AggregateEnrollment


def test_enrollment_binds_exact_roster_without_replacing_the_cycle_identity():
    fields = {
        "store": "native-store",
        "project": UUID(int=1),
        "story": 44,
        "cycle": UUID(int=2),
        "planning_commit": "a" * 40,
        "cycle_first_sequence": 1,
        "policy": "b" * 64,
        "workflow": "c" * 64,
        "binding": "accepted-planning-holder",
        "session": "epic-planning",
        "generation": 1,
    }
    enrollment = AggregateEnrollment(**fields, children=((45, UUID(int=3)),))
    assert AggregateEnrollment.model_validate_json(enrollment.content) == enrollment
    different = AggregateEnrollment(**fields, children=((45, UUID(int=4)),))
    assert enrollment.path == different.path
    assert enrollment.content != different.content
    assert enrollment.path.endswith(f"/{enrollment.operation}.json")


@pytest.mark.parametrize("stories", [(), (44,), (46, 45), (45, 45)])
def test_enrollment_refuses_rosters_that_cannot_pin_unique_direct_children(stories):
    with pytest.raises(ValueError, match="unique accepted direct-child roster"):
        AggregateEnrollment(
            store="native-store",
            project=UUID(int=1),
            story=44,
            cycle=UUID(int=2),
            planning_commit="a" * 40,
            cycle_first_sequence=1,
            policy="b" * 64,
            workflow="c" * 64,
            binding="accepted-planning-holder",
            session="epic-planning",
            generation=1,
            children=tuple((story, UUID(int=3)) for story in stories),
        )

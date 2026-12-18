import pytest

from aitm_core.migration.v0 import map_v0

from .test_c46_mapping import TIMESTAMP, header, inventory, record, records


def mapped(*events):
    return map_v0(
        inventory(
            {
                ".aitm/stories/000/1/story.md": header(1, "epic"),
                ".aitm/stories/000/1/events.jsonl": records(*events),
            }
        )
    )


def test_manual_notes_and_orphan():
    m = mapped(
        record(1, "core.story.note", {"state": "done"}),
        record(1, "core.children.added", {"children": [2]}),
    )
    assert {b.code for b in m.blockers} == {"unpaired-parentage"}
    assert not m.parentage


def test_unknown_core_stays_blocked():
    assert "unsupported-required-legacy-event" in {
        b.code for b in mapped(record(1, "core.unknown", {})).blockers
    }


@pytest.mark.parametrize("name", ["manual-planning", "manual-checkpoint"])
def test_unversioned_witness_is_only_opaque(name):
    row = {
        "issue": 1,
        "type": name,
        "at": TIMESTAMP,
        "from": "dev",
        "to": "test",
        "evidence": "plan/pr.json",
    }
    m = mapped(row)
    assert not m.events and not m.blockers
    assert m.opaque[0].actor is None and m.opaque[0].data == row
    for bad in [
        {"issue": 2},
        {"v": 1},
        {"at": "yesterday"},
        {"actor": {}},
        {"issue": True},
    ]:
        assert "unresolved-legacy-envelope" in {
            b.code for b in mapped(row | bad).blockers
        }


def test_explicit_manual_split():
    split = record(
        1,
        "core.kind.changed",
        {"from": "story", "to": "epic", "evidence": ["plan/research.md"]},
        provenance={"route": "manual-bootstrap", "runtime_transition": False},
    )
    assert mapped(split).stories[0].kind.kind == "story"
    for events in [
        (split, split),
        (record(1, "core.story.graduated", {"kind": "defect"}), split),
        (split | {"provenance": {}},),
    ]:
        assert "legacy-kind-contradictory" in {b.code for b in mapped(*events).blockers}

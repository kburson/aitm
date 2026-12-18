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
    assert mapped(split).stories[0].current_kind == "epic"
    assert "legacy-kind-contradictory" in {
        b.code
        for b in mapped(split | {"data": split["data"] | {"to": "defect"}}).blockers
    }
    for events in [
        (split, split),
        (record(1, "core.story.graduated", {"kind": "defect"}), split),
        (split | {"provenance": {}},),
    ]:
        assert "legacy-kind-contradictory" in {b.code for b in mapped(*events).blockers}


def test_exact_offset_witness():
    from aitm_core.migration.apply import _timestamp

    assert _timestamp("2026-12-08T00:26:47-06:00") == "2026-12-08T06:26:47Z"
    assert _timestamp("2026-12-08T06:26:47+00:00") == "2026-12-08T06:26:47+00:00"
    with pytest.raises(ValueError):
        _timestamp("2026-12-08T00:26:47")


def test_observed_predecessor_only_for_first_terminal():
    from types import SimpleNamespace as NS

    from aitm_core.migration.apply import initial_observation

    def resolve(raw):
        if raw not in ("done", "backlog", "dev"):
            raise ValueError()
        return NS(terminal=raw == "done", state_id=raw)

    assert (
        initial_observation({"state": "done", "from": "backlog"}, resolve).state_id
        == "backlog"
    )
    assert (
        initial_observation({"state": "dev", "from": "backlog"}, resolve).state_id
        == "dev"
    )
    with pytest.raises(ValueError, match="missing recorded predecessor"):
        initial_observation({"state": "done"}, resolve)
    for source in (None, "done", "unknown"):
        with pytest.raises(ValueError):
            initial_observation({"state": "done", "from": source}, resolve)


def test_fence_only_potentially_reissued_identity():
    from aitm_core.migration.v0 import entry_reserved

    data = {"source_kind": "plan-entry", "plan_key": "old"}
    m = mapped(record(1, "core.story.graduated", data))
    assert entry_reserved(m, 2, "old")
    assert not entry_reserved(m, 2, "new")
    missing = mapped(record(1, "core.story.graduated", {"source_kind": "plan-entry"}))
    assert entry_reserved(missing, 2, "any")
    assert not entry_reserved(mapped(record(1, "core.story.note", data)), 2, "old")


def test_cutover_uses_verified_snapshot_for_reservation(monkeypatch):
    from types import SimpleNamespace as NS

    from aitm_core import graduation
    from aitm_core.migration import apply
    from aitm_core.migration import inventory as source
    from aitm_core.models.plan_entry import PlanEntrySource

    from .test_c46_mapping import TIP

    inventory_row = inventory(
        {
            ".aitm/stories/000/1/story.md": header(1, "epic"),
            ".aitm/stories/000/1/events.jsonl": records(
                record(
                    1,
                    "core.story.graduated",
                    {"source_kind": "plan-entry", "plan_key": "old"},
                )
            ),
        }
    )
    seen = []

    class Repo:
        def read_blobs(self, tree, paths):
            assert tree == "pinned"
            return {
                key: b"receipt" if key == apply.RECEIPT_PATH else None for key in paths
            }

    def load(tip, reader):
        seen.append(tip)
        return inventory_row

    monkeypatch.setattr(source, "inventory_v0", load)
    monkeypatch.setattr(
        apply.CutoverReceipt, "model_validate_json", lambda raw: NS(input_tip=TIP)
    )

    def attempt(key):
        return graduation.completed_record(
            Repo(),
            NS(tree="pinned"),
            PlanEntrySource.model_construct(parent=2, entry_key=key),
        )

    with pytest.raises(graduation.GraduationConflict, match="reconciliation"):
        attempt("old")
    assert attempt("other") is None
    assert seen == [TIP, TIP]

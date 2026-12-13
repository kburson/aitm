"""Exercise disputed legacy facts without invoking Git or a network."""

import json

import pytest

from aitm_core.cli.migrate import describe_migration
from aitm_core.migration.inventory import inventory_v0
from aitm_core.migration.v0 import map_v0
from aitm_core.models.migration import (
    CutoverBuildContext,
    CutoverTree,
    MigrationDeclarationRef,
)
from aitm_core.models.migration_kind import ResolvedKind

TIP = "1" * 40
TREE = "2" * 40
DIGEST = "3" * 64
TIMESTAMP = "2026-01-01T00:00:00.123456Z"
ACTOR = {"kind": "agent", "on-behalf-of": "fixture"}


class MemoryReader:
    def __init__(self, files: dict[str, bytes]):
        self.files = files

    def resolve_commit_ref(self, ref):
        assert ref == TIP
        return ref

    def history_with_parents(self, revision):
        assert revision == TIP
        return [[TIP]]

    def is_shallow(self):
        return False

    def commit_tree_oid(self, commit):
        assert commit == TIP
        return TREE

    def read_tree_entries(self, tree):
        assert tree == TREE
        return b"".join(
            f"100644 blob {'4' * 40}\t{path}\0".encode() for path in self.files
        )

    def read_blobs(self, tree, paths):
        assert tree == TREE
        return {path: self.files[path] for path in paths}


def header(story, kind):
    return f"---\nschema: aitm.story/v0\nid: {story}\nkind: {kind}\n---\n".encode()


def record(story, event_type, data, **envelope):
    return {
        "v": 0,
        "story": story,
        "ts": TIMESTAMP,
        "type": event_type,
        "data": data,
        **envelope,
    }


def records(*rows):
    return b"".join(json.dumps(row).encode() + b"\n" for row in rows)


def inventory(files):
    return inventory_v0(TIP, reader=MemoryReader(files))


def test_preserves_older_bucket_and_actorless_state_observation():
    source = ".aitm/stories/001/201/"
    found = inventory(
        {
            source + "story.md": header(201, "story"),
            source + "events.jsonl": records(
                record(201, "core.state.entered", {"state": "test"})
            ),
        }
    )

    mapped = map_v0(found)

    assert len(found.records) == 1
    assert found.shapes[0].occurrences == 1
    assert mapped.stories[0].state == "test"
    assert mapped.events[0].origin.path == source + "events.jsonl"
    assert mapped.events[0].actor is None
    assert mapped.events[0].occurred_at == TIMESTAMP


@pytest.mark.parametrize("destination_key", ["to", "kind"])
def test_preserves_recorded_split_without_backfilling_original_kind(destination_key):
    source = ".aitm/stories/000/53/"
    mapped = map_v0(
        inventory(
            {
                source + "story.md": header(53, "epic"),
                source + "events.jsonl": records(
                    record(53, "core.story.graduated", {"kind": "story"}, actor=ACTOR),
                    record(
                        53,
                        "core.kind.changed",
                        {"from": "story", destination_key: "epic"},
                        actor=ACTOR,
                    ),
                ),
            }
        )
    )

    story = mapped.stories[0]
    assert isinstance(story.kind, ResolvedKind)
    assert story.kind.kind == "story"
    assert story.kind.basis == "historical-fact"
    assert story.current_kind == "epic"
    assert [event.event_type for event in mapped.events] == [
        "core.story.graduated",
        "core.kind.changed",
    ]
    assert not mapped.blockers


def test_duplicate_legacy_story_path_holds_materialization():
    found = inventory(
        {
            ".aitm/stories/001/201/story.md": header(201, "story"),
            ".aitm/stories/002/201/story.md": header(201, "epic"),
        }
    )

    mapped = map_v0(found)

    assert not mapped.stories
    assert len(found.headers) == 2
    assert "ambiguous-legacy-story-path" in {row.code for row in mapped.blockers}


def test_dependencies_require_reciprocal_pair_and_refuse_cycle():
    def links(story, other):
        return records(
            record(
                story, "core.link.dependency-added", {"blocked_by": other}, actor=ACTOR
            ),
            record(
                story, "core.link.dependent-added", {"blocking": other}, actor=ACTOR
            ),
        )

    mapped = map_v0(
        inventory(
            {
                ".aitm/stories/000/1/story.md": header(1, "epic"),
                ".aitm/stories/000/2/story.md": header(2, "epic"),
                ".aitm/stories/000/1/events.jsonl": links(1, 2),
                ".aitm/stories/000/2/events.jsonl": links(2, 1),
            }
        )
    )

    assert len(mapped.dependencies) == 2
    assert {row.code for row in mapped.blockers} == {"cyclic-dependency"}


def test_corrupt_core_event_and_ambiguous_issuance_are_required():
    found = inventory(
        {
            ".aitm/stories/000/1/story.md": header(1, "epic"),
            ".aitm/stories/000/2/story.md": header(2, "epic"),
            ".aitm/stories/000/1/events.jsonl": records(
                record(
                    1,
                    "core.story.graduated",
                    {"idempotency_key": "fixture-issuance"},
                    actor=ACTOR,
                ),
                record(1, "core.unknown.changed", {}, actor=ACTOR),
            ),
            ".aitm/stories/000/2/events.jsonl": records(
                record(
                    2,
                    "core.story.graduated",
                    {"idempotency_key": "fixture-issuance"},
                    actor=ACTOR,
                ),
                record(2, "core.link.dependent-added", {"blocking": 1}, actor=ACTOR),
            ),
        }
    )

    mapped = map_v0(found)

    assert {row.code for row in mapped.blockers} == {
        "unsupported-required-legacy-event",
        "ambiguous-issuance-alias",
        "unpaired-dependency",
    }
    assert mapped.opaque[0].event_type == "core.unknown.changed"


def test_preview_requires_current_declaration_and_no_unresolved_inventory():
    found = inventory({".aitm/stories/000/1/story.md": header(1, "epic")})
    declaration = MigrationDeclarationRef(
        input_tip=TIP, approved_prefix=TIP, declaration_hash=DIGEST
    )
    build_context = CutoverBuildContext(
        serialization_version="fixture", workflow_digest=DIGEST
    )
    calls = []

    class Builder:
        def preview(self, actual, declared, context):
            calls.append((actual, declared, context))
            return CutoverTree(payload_tree_hash=DIGEST, file_hashes={})

    builder = Builder()
    withheld = describe_migration(found, builder=builder, build_context=build_context)
    assert withheld["predicted_output"]["payload_tree_hash"] is None
    assert calls == []
    available = describe_migration(
        found, declaration=declaration, builder=builder, build_context=build_context
    )
    assert available["predicted_output"]["payload_tree_hash"] == DIGEST
    assert calls == [(found, declaration, build_context)]
    with pytest.raises(ValueError, match="does not bind"):
        describe_migration(
            found, declaration=declaration.model_copy(update={"input_tip": "5" * 40})
        )

    unresolved = inventory({".aitm/stories/000/1/story.md": header(1, "unknown")})
    withheld = describe_migration(
        unresolved,
        declaration=declaration,
        builder=builder,
        build_context=build_context,
    )
    assert withheld["predicted_output"]["payload_tree_hash"] is None
    assert calls == [(found, declaration, build_context)]


def test_reciprocal_header_fills_absent_fact_and_cannot_replace_removal():
    one = ".aitm/stories/000/1/"
    two = ".aitm/stories/000/2/"
    add = record(1, "core.link.dependency-added", {"blocked_by": 2}, actor=ACTOR)
    remove = record(2, "core.link.dependent-removed", {"blocking": 1}, actor=ACTOR)
    files = {
        one + "story.md": header(1, "epic"),
        one + "events.jsonl": records(add),
        two + "story.md": header(2, "epic").removesuffix(b"---\n")
        + b"blocking: [1]\n---\n",
    }

    backfilled = map_v0(inventory(files))

    assert not backfilled.blockers
    assert len(backfilled.dependencies) == 1
    assert backfilled.dependencies[0].reverse.path == two + "story.md"

    files[two + "events.jsonl"] = records(remove)
    conflict = map_v0(inventory(files))

    assert not conflict.dependencies
    assert {row.code for row in conflict.blockers} == {"conflicting-dependency"}


def test_legacy_state_replays_append_order_when_observed_timestamp_goes_backwards():
    source = ".aitm/stories/000/1/"
    first = record(1, "core.state.entered", {"state": "backlog"}, actor=ACTOR)
    backfill = record(
        1,
        "core.state.entered",
        {"state": "refine"},
        actor=ACTOR,
        ts="2026-01-01T00:00:00.1234559Z",
    )
    mapped = map_v0(
        inventory(
            {
                source + "story.md": header(1, "epic"),
                source + "events.jsonl": records(first, backfill),
            }
        )
    )
    assert [row.data["state"] for row in mapped.events] == ["backlog", "refine"]
    assert mapped.events[1].occurred_at == "2026-01-01T00:00:00.1234559Z"
    assert mapped.stories[0].state == "refine"


def test_reciprocal_parentage_and_plan_entry_keep_source_provenance():
    root = ".aitm/stories/000/"
    issue_data = {
        "origin_kind": "accepted-parent-decomposition",
        "plan_key": "C46",
        "from": ".aitm/stories/000/1/plan/example.md",
        "section_sha256": DIGEST,
        "issue": "https://example.invalid/issues/53",
    }
    mapped = map_v0(
        inventory(
            {
                root + "1/story.md": header(1, "epic"),
                issue_data["from"]: b"pinned plan",
                root + "1/events.jsonl": records(
                    record(1, "core.link.child-added", {"child": 53}, actor=ACTOR),
                ),
                root + "53/story.md": header(53, "story"),
                root + "53/events.jsonl": records(
                    record(53, "core.story.graduated", issue_data, actor=ACTOR),
                    record(53, "core.link.parent-set", {"parent": 1}, actor=ACTOR),
                ),
            }
        )
    )

    assert not mapped.blockers
    (pair,) = mapped.parentage
    assert (pair.child, pair.parent) == (53, 1)
    assert pair.child_fact.path == root + "53/events.jsonl"
    assert pair.parent_fact.path == root + "1/events.jsonl"
    graduation = next(
        row for row in mapped.events if row.event_type == "core.story.graduated"
    )
    assert graduation.data == {**issue_data, "source_kind": "plan-entry"}


def test_plan_entry_alias_requires_a_unique_pinned_source_and_identity():
    source = ".aitm/stories/000/1/plan/example.md"
    graduation = {
        "origin_kind": "accepted-parent-decomposition",
        "plan_key": "C46",
        "from": source,
    }
    files = {
        source: b"pinned plan",
        ".aitm/stories/000/53/story.md": header(53, "story"),
        ".aitm/stories/000/53/events.jsonl": records(
            record(53, "core.story.graduated", graduation, actor=ACTOR)
        ),
    }

    unique = map_v0(inventory(files))

    (alias,) = unique.issuance_aliases
    assert (alias.plan_story, alias.plan_key, alias.story) == (1, "C46", 53)
    assert alias.source_path == source
    assert alias.source_blob == "4" * 40

    files[".aitm/stories/000/54/story.md"] = header(54, "story")
    files[".aitm/stories/000/54/events.jsonl"] = records(
        record(54, "core.story.graduated", graduation, actor=ACTOR)
    )
    ambiguous = map_v0(inventory(files))

    assert not ambiguous.issuance_aliases
    assert "ambiguous-plan-entry-alias" in {item.code for item in ambiguous.blockers}

    del files[source]
    missing = map_v0(inventory(files))
    assert not missing.issuance_aliases
    assert "unresolved-plan-entry-source" in {item.code for item in missing.blockers}


def test_inventory_refuses_missing_or_nonlinear_legacy_history():
    class MergeHistory(MemoryReader):
        def history_with_parents(self, revision):
            return [["6" * 40], [TIP, "6" * 40, "7" * 40]]

    with pytest.raises(ValueError, match="linear history"):
        inventory_v0(TIP, reader=MergeHistory({}))

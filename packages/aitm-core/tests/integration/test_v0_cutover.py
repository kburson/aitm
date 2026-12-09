"""Qualify bound migration, fresh history and adopted index queries."""

import json
import os
import shutil
from collections import Counter
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path

import pytest
import rfc8785

from aitm_core.events import core_reducers, fold
from aitm_core.index.build import index_snapshot
from aitm_core.index.query import Query, query
from aitm_core.migration.inventory import inventory_v0
from aitm_core.migration.v0 import map_v0
from aitm_core.models.common import LocalOutcome, StoreAnchor
from aitm_core.models.lifecycle import LifecycleState
from aitm_core.models.operations import story_event_path
from aitm_core.store.objects import Repository
from aitm_core.store.validation import validate_history
from tests.integration.test_c46 import FIXTURE
from tests.integration.test_c47 import commit, git, legacy_repository, prepare
from tests.integration.test_c48 import migrate, repository_bytes
from tests.integration.test_c98 import workflow
from tests.support.c07 import WORKFLOW

PINNED_LEGACY = "f7ad4bf57ea712ca02961ed3157718cd7ac865bc"
PINNED_TREE = "e3f84d44d9f45d27174a876ad23aed73476dc939"
ARCHIVE = ".aitm/migration/legacy-input/index.json"
RECEIPT = ".aitm/migration-receipt.json"
PLAN_SOURCE = ".aitm/stories/000/2/plan/fixture-plan.md"
DESIGN = ".aitm/stories/000/2/design/design.md"
DESIGN_BYTES = b"---\nschema: aitm.design/v0\n---\n\n# Exact fixture design\n"


@dataclass(frozen=True, slots=True)
class LegacyFixture:
    writer: Path
    origin: Path
    tip: str


@dataclass(frozen=True, slots=True)
class QualificationReport:
    landed: str
    replayed: bool
    store_uuid: str
    namespace: str
    preview_hash: str
    payload_hash: str
    preview_files: dict[str, str]
    applied_files: dict[str, str]
    source_occurrences_checked: int
    historical_snapshots_checked: int
    indexed_stories: tuple[int, ...]
    rejected: frozenset[str]


def _projections(writer: Path, kind: str) -> None:
    shutil.copytree(FIXTURE / ".aitm", writer / ".aitm", dirs_exist_ok=True)
    files = {
        PLAN_SOURCE: b"# Exact fixture plan\n",
        DESIGN: DESIGN_BYTES,
        "README.md": b"# Original planning instructions\n",
    }
    for path, data in files.items():
        target = writer / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)

    for story, leaf_kind in ((70, "defect"), (71, "spike")):
        folder = (writer / story_event_path(story)).parent
        folder.mkdir()
        (folder / "story.md").write_text(
            f'---\nschema: aitm.story/v0\nid: {story}\nkind: "{leaf_kind}"\n'
            f"state: backlog\n---\n\n# Fixture {leaf_kind}\n"
        )
        (folder / "events.jsonl").write_text(
            json.dumps(
                {
                    "v": 0,
                    "ts": "2026-01-03T12:24:20.123456789Z",
                    "story": story,
                    "type": "core.story.graduated",
                    "actor": {"kind": "agent", "harness": "fixture"},
                    "data": {
                        "from": PLAN_SOURCE,
                        "issue": f"https://example.invalid/issues/{story}",
                    },
                }
            )
            + "\n"
        )

    for story in (1, 2, 53):
        target = writer / story_event_path(story)
        rows = [json.loads(line) for line in target.read_bytes().splitlines()]
        for entry in rows:
            data = entry["data"]
            if story == 2 and entry["type"] == "core.doc.accepted":
                data["raw_digest"] = sha256(DESIGN_BYTES).hexdigest()
            if story == 53 and entry["type"] == "core.story.graduated":
                data["from"] = PLAN_SOURCE
                if kind == "contradictory":
                    data["kind"] = "epic"
            if story == 53 and entry["type"] == "core.estimate.set":
                data.update(size="S", priority="P1")
            if story == 53 and entry["type"] == "core.jit.recorded":
                data["attempt"] = "historical-fixture-attempt"
                data["candidate"] = "historical-fixture-candidate"
            if story == 53 and entry["type"] == "core.resource.observed":
                data["operation_id"] = "historical-fixture-operation"
        if story == 2:
            rows.append(
                {
                    "v": 0,
                    "ts": rows[-1]["ts"],
                    "story": 2,
                    "type": "core.estimate.set",
                    "actor": rows[-1]["actor"],
                    "data": {
                        "phase": "plan",
                        "agent_hours": 180,
                        "size": "XL",
                        "priority": "P1",
                    },
                }
            )
        target.write_text("".join(json.dumps(row) + "\n" for row in rows))
    if kind in {"missing", "unknown"}:
        header = writer / ".aitm/stories/000/53/story.md"
        raw = header.read_text().replace(
            'kind: "story"\n', "" if kind == "missing" else 'kind: "unknown"\n'
        )
        header.write_text(raw)


def legacy_fixture(
    tmp_path: Path, *, kind: str = "story"
) -> tuple[LegacyFixture, StoreAnchor]:
    writer = tmp_path / "writer"
    _, root = legacy_repository(writer)
    _projections(writer, kind)
    tip = commit(writer, "Pin the legacy qualification projection")
    git(writer, "switch", "trunk")
    before = repository_bytes(writer)
    unbound = migrate(writer, "--dry-run", "--tip", tip)
    assert unbound.returncode == 0, unbound.stderr
    assert json.loads(unbound.stdout)["predicted_output"] == {
        "status": "unavailable",
        "payload_tree_hash": None,
    }
    assert repository_bytes(writer) == before
    prepared = prepare(writer, tip)
    assert prepared.returncode == 0, prepared.stderr
    proposal = json.loads(prepared.stdout)
    path = writer / ".aitm.toml"
    raw = (
        path.read_text()
        .replace("fixture-store", proposal["store_uuid"])
        .replace("a" * 40, root)
    )
    raw = raw.replace("[store]\n", '[store]\nremote = "origin"\n')
    path.write_text(
        raw + "\n[store.legacy_root]\n"
        f'root_commit = "{root}"\napproved_tip = "{tip}"\n'
        'adapter_version = "aitm-v0/v1"\n'
        'allowed_deviations = ["opaque-optional-legacy-events"]\n'
    )
    workflow_path = writer / WORKFLOW
    workflow_path.parent.mkdir(parents=True)
    workflow_path.write_bytes(
        workflow(
            ("backlog", "refine", "plan", "dev", "test", "review", "done"),
            design="refine",
            dev="dev",
        )
    )
    commit(writer, "Commit the fixture-only adoption policy")
    origin = tmp_path / "origin.git"
    git(tmp_path, "init", "--bare", str(origin))
    git(writer, "remote", "add", "origin", str(origin))
    git(writer, "push", "origin", "trunk", "planning")
    return LegacyFixture(writer, origin, tip), StoreAnchor(
        store_uuid=proposal["store_uuid"],
        root_commit=root,
        code_default_ref="refs/heads/trunk",
        planning_ref="refs/heads/planning",
        planning_remote="origin",
    )


def _clone(fixture: LegacyFixture, label: str) -> Path:
    target = fixture.writer.parent / label
    git(
        target.parent,
        "clone",
        "--no-local",
        "-b",
        "trunk",
        str(fixture.origin),
        str(target),
    )
    git(target, "branch", "planning", "origin/planning")
    return target


def _blobs(repo: Repository, tree: str) -> dict[str, bytes]:
    paths = tuple(
        entry.split(b"\t", 1)[1].decode()
        for entry in repo.read_tree_entries(tree).split(b"\0")
        if entry
    )
    blobs = repo.read_blobs(tree, paths)
    assert all(raw is not None for raw in blobs.values())
    return blobs


def _indexed_stories(
    repo: Repository, revision: str, database: Path, stories: tuple[int, ...]
) -> tuple[int, ...]:
    view = index_snapshot(repo.read_tree(revision), repository=repo, database=database)
    filters = (
        Query(),
        Query(stories_only=True),
        Query(text="fixture"),
        *(Query(story=story) for story in stories),
    )
    for filter in filters:
        indexed = query(view, filter)
        assert indexed.source == "index"
        assert indexed.rows == view.storage.exact(
            view.snapshot.tree, filter, view.project
        )
    return tuple(row.story_id for row in query(view, Query(stories_only=True)).rows)


def _reject_forgery(
    repo: Repository,
    anchor: StoreAnchor,
    fixture: LegacyFixture,
    landed: str,
    old: dict[str, bytes],
    new: dict[str, bytes],
) -> frozenset[str]:
    base = repo.read_tree(fixture.tip)
    writes = {path: None for path in old} | new
    bad_receipt = repo.create_commit(
        base,
        {**writes, RECEIPT: b"{}\n"},
        "forged receipt",
        fixed_author_time=1_800_000_000,
    )
    extension = repo.create_commit(
        base,
        {},
        "extra legacy commit",
        fixed_author_time=1_800_000_000,
    )
    extra = repo.create_commit(
        extension,
        writes,
        "forged cutover predecessor",
        fixed_author_time=1_800_000_000,
    )
    for candidate in (bad_receipt, extra):
        assert (
            validate_history(anchor, candidate.revision, repository=repo).outcome
            != LocalOutcome.COMPLETED
        )
    policy = repo.root / ".aitm.toml"
    policy.write_text(
        policy.read_text().replace(
            '"opaque-optional-legacy-events"]',
            '"opaque-optional-legacy-events", "legacy-actor-unavailable"]',
        )
    )
    commit(repo.root, "Change the fixture legacy deviation declaration")
    assert (
        validate_history(anchor, landed, repository=repo).outcome
        != LocalOutcome.COMPLETED
    )
    return frozenset({"declaration", "receipt", "extra-legacy-commit"})


def qualify_cutover(
    legacy_fixture: LegacyFixture, declared_policy: StoreAnchor
) -> QualificationReport:
    """Compare one declared preview and apply, then observe its exact result from two clones."""
    fixture, anchor = legacy_fixture, declared_policy
    before_clone = _clone(fixture, "before")
    repo = Repository(fixture.writer, anchor.planning_ref)
    inventory = inventory_v0(fixture.tip, reader=repo)
    mapped = map_v0(inventory)
    original = _blobs(repo, inventory.input_tree)
    untouched = repository_bytes(fixture.writer), repository_bytes(fixture.origin)
    preview = migrate(fixture.writer, "--dry-run", "--tip", fixture.tip)
    assert preview.returncode == 0, preview.stderr
    predicted = json.loads(preview.stdout)["predicted_output"]
    assert predicted["status"] == "available"
    assert (
        repository_bytes(fixture.writer),
        repository_bytes(fixture.origin),
    ) == untouched
    apply = migrate(fixture.writer, "--apply", "--expected-tip", fixture.tip)
    assert apply.returncode == 0, apply.stderr
    applied = json.loads(apply.stdout)
    assert not applied["replayed"]
    landed = applied["landed"]
    after_clone = _clone(fixture, "after")
    results = []
    for clone in (before_clone, after_clone):
        result = migrate(clone, "--apply", "--expected-tip", fixture.tip)
        assert result.returncode == 0, result.stderr
        replay = json.loads(result.stdout)
        assert replay["landed"] == landed and replay["replayed"]
        assert replay["migration_id"] == applied["migration_id"]
        assert git(clone, "rev-parse", anchor.planning_ref) == landed
        inspected = Repository(clone, anchor.planning_ref)
        assert (
            validate_history(anchor, landed, repository=inspected).outcome
            == LocalOutcome.COMPLETED
        )
        results.append(replay)

    fresh = Repository(after_clone, anchor.planning_ref)
    output = _blobs(fresh, fresh.commit_tree_oid(landed))
    receipt = json.loads(output[RECEIPT])
    applied_files = {
        path: sha256(raw).hexdigest() for path, raw in output.items() if path != RECEIPT
    }
    assert applied_files == predicted["file_hashes"]
    payload_digest = sha256(rfc8785.dumps(applied_files) + b"\n").hexdigest()
    assert (
        payload_digest
        == receipt["payload_tree_hash"]
        == predicted["payload_tree_hash"]
        == applied["payload_tree_hash"]
    )
    assert receipt["input_hashes"] == {
        path: sha256(raw).hexdigest() for path, raw in original.items()
    }
    archived = json.loads(output[ARCHIVE])["files"]
    for path, raw in original.items():
        assert output[archived[path]["copy"] if path in archived else path] == raw

    origins = []
    by_story = {}
    for story in mapped.stories:
        path = (
            story_event_path(story.story).removesuffix("events.jsonl")
            + "evidence/migration/origin.json"
        )
        origin = json.loads(output[path])
        by_story[story.story] = origin
        origins.extend(origin["legacy_occurrences"] + origin["opaque_occurrences"])
    assert Counter(origins) == Counter(
        row.identity
        for row in (*mapped.events, *mapped.opaque)
        if row.story is not None
    )
    assert (
        len(mapped.issuance_aliases)
        == len({(row.plan_story, row.plan_key) for row in mapped.issuance_aliases})
        == 1
    )
    (alias,) = mapped.issuance_aliases
    assert (alias.story, alias.plan_story, alias.plan_key, alias.source_path) == (
        53,
        2,
        "C46",
        PLAN_SOURCE,
    )
    assert by_story[53]["issuance_aliases"] == [alias.model_dump(mode="json")]
    expected_provenance = {
        "core.jit.recorded": {
            "attempt": "historical-fixture-attempt",
            "candidate": "historical-fixture-candidate",
        },
        "core.resource.observed": {"operation_id": "historical-fixture-operation"},
    }
    for event_type, expected in expected_provenance.items():
        (event,) = (
            row
            for row in mapped.events
            if row.story == 53 and row.event_type == event_type
        )
        assert event.identity in by_story[53]["legacy_occurrences"]
        assert {key: event.data[key] for key in expected} == expected
        location = event.origin
        original_row = output[archived[location.path]["copy"]].splitlines(
            keepends=True
        )[location.line - 1]
        assert sha256(original_row).hexdigest() == location.raw_digest
        original_values = json.loads(original_row)["data"]
        assert {key: original_values[key] for key in expected} == expected
    bindings = tuple(
        json.loads(raw) for path, raw in output.items() if "/bindings/" in path
    )
    snapshots = [row for row in bindings if row["snapshot_path"] is not None]
    assert any(output[row["snapshot_path"]] == DESIGN_BYTES for row in snapshots)
    assert any(row["acceptance"] == "unresolved" for row in bindings)
    assert all(
        row["acceptance"] in {"historical-only", "unresolved"} for row in bindings
    )
    store = json.loads(output[".aitm/store.json"])
    stories = tuple(story.story for story in mapped.stories)
    indexed = _indexed_stories(fresh, landed, after_clone.parent / "index.db", stories)
    rejected = _reject_forgery(fresh, anchor, fixture, landed, original, output)
    return QualificationReport(
        landed,
        all(row["replayed"] for row in results),
        store["store_uuid"],
        store["provider"]["numbering_namespace"],
        predicted["payload_tree_hash"],
        receipt["payload_tree_hash"],
        predicted["file_hashes"],
        applied_files,
        len(origins),
        len(snapshots),
        indexed,
        rejected,
    )


def test_full_corpus_inventory(tmp_path):
    selected = os.getenv("AITM_C51_LEGACY_REPOSITORY")
    if selected is None:
        writer = tmp_path / "legacy"
        legacy_repository(writer)
        _projections(writer, "story")
        tip = commit(writer, "Retain hosted representative inputs")
        repo = Repository(writer, "refs/heads/planning")
    else:
        repo = Repository(Path(selected), "refs/heads/planning")
        tip = PINNED_LEGACY
    inventory = inventory_v0(tip, reader=repo)
    mapped = map_v0(inventory)
    manifest = json.loads((FIXTURE / "manifest.json").read_text())
    assert manifest["origin_commit"] == PINNED_LEGACY
    assert {1, 2, 53}.issubset({story.story for story in mapped.stories})
    assert len(mapped.events) + len(mapped.opaque) == len(inventory.records)
    assert len(mapped.stories) == len(inventory.headers)
    assert sum(
        row.occurrences for row in inventory.shapes if row.category == "event"
    ) == len(inventory.records)
    assert Counter(
        (row.origin.path, row.origin.line, row.origin.raw_digest)
        for row in inventory.records
    ) == Counter(
        (row.origin.path, row.origin.line, row.origin.raw_digest)
        for row in (*mapped.events, *mapped.opaque)
    )
    original_events = {row.origin: row.envelope for row in inventory.records}
    required = {
        origin
        for origin, row in original_events.items()
        if str(row.get("type", row.get("event", ""))).startswith("core.")
    }
    assert required
    assert required <= {row.origin for row in mapped.events}
    assert not required.intersection(row.origin for row in mapped.opaque)
    assert len({row.event_type for row in mapped.opaque}) == int(selected is None)

    representative = (53, 2) if selected is None else (53, 78)
    prerequisite, dependent = representative[1], representative[0]
    (edge,) = (
        edge
        for edge in mapped.dependencies
        if (edge.story, edge.prerequisite) == representative
    )
    assert original_events[edge.forward]["data"]["blocked_by"] == prerequisite
    assert original_events[edge.reverse]["data"]["blocking"] == dependent
    manual = [
        event
        for event in mapped.events
        if event.story == dependent
        and isinstance(event.provenance, dict)
        and event.provenance.get("route") == "manual-bootstrap"
    ]
    assert manual
    for event in manual:
        assert event.provenance == original_events[event.origin]["provenance"]
        assert event.provenance["runtime_transition"] is False
    assert any(
        row.story == dependent
        and row.data.get("phase") == "decomposition"
        and original_events[row.origin]["data"]["phase"] == "parent-plan-decomposition"
        for row in mapped.events
    )
    paths = {
        header.story: header.fields.get("last-worktree") for header in inventory.headers
    }
    with_worktree = [
        row
        for row in mapped.stories
        if row.story == dependent and row.legacy_worktree_id
    ]
    assert len(with_worktree) == 1 and paths[dependent].startswith("/")
    assert with_worktree[0].legacy_host_association == "unresolved"
    assert paths[dependent] not in with_worktree[0].model_dump_json()
    assert len(mapped.issuance_aliases) == len(
        {(row.plan_story, row.plan_key) for row in mapped.issuance_aliases}
    )
    if selected is not None:
        originals = repo.read_blobs(
            inventory.input_tree,
            tuple(item["source_path"] for item in manifest["files"]),
        )
        for item in manifest["files"]:
            raw = originals[item["source_path"]]
            assert raw is not None and sha256(raw).hexdigest() == item["source_sha256"]
        assert inventory.input_tree == PINNED_TREE
        assert len(inventory.records) == 8078
        assert len(inventory.headers) == 590
        assert Counter(row.affected_operation for row in mapped.blockers) == {
            "cutover": 30,
            "issuance": 52,
        }


@pytest.fixture(scope="module")
def qualified_migration(tmp_path_factory):
    fixture, anchor = legacy_fixture(tmp_path_factory.mktemp("qualified-cutover"))
    return fixture, anchor, qualify_cutover(fixture, anchor)


def test_cutover_fresh_clone(qualified_migration):
    _, anchor, report = qualified_migration
    assert report.replayed
    assert report.store_uuid == anchor.store_uuid
    assert report.namespace == "fixture-ids"
    assert report.preview_hash == report.payload_hash
    assert report.preview_files == report.applied_files
    assert report.source_occurrences_checked > 0
    assert report.historical_snapshots_checked > 0
    assert report.indexed_stories == (1, 2, 53, 70, 71)
    assert report.rejected == {"declaration", "receipt", "extra-legacy-commit"}


def test_migrated_kinds(qualified_migration):
    fixture, anchor, report = qualified_migration
    repo = Repository(fixture.writer, anchor.planning_ref)
    inventory = inventory_v0(fixture.tip, reader=repo)
    source_kinds = {row.story: row.kind for row in map_v0(inventory).stories}
    committed = repo.read_tree(report.landed)
    paths = tuple(story_event_path(story) for story in source_kinds)
    output = repo.read_blobs(committed.tree, paths)
    assert source_kinds[1].kind == source_kinds[2].kind == "epic"
    assert {row.kind for row in source_kinds.values()} == {
        "epic",
        "story",
        "defect",
        "spike",
    }
    for story, recorded in source_kinds.items():
        path = story_event_path(story)
        folded = fold(output[path].splitlines(keepends=True), core_reducers())
        life = folded.domains["lifecycle"]
        assert isinstance(life, LifecycleState)
        assert life.kind == recorded.kind
        assert life.split is None
        origin = path.removesuffix("events.jsonl") + "evidence/migration/origin.json"
        source = json.loads(repo.read_blobs(committed.tree, (origin,))[origin])
        assert (
            source["mapped_story"]["kind"]["provenance"]["raw_digest"]
            == recorded.provenance.raw_digest
        )
        if story == 2:
            assert life.estimates["plan"].agent_hours == 180
        if story == 53:
            assert life.estimates["decomposition"].agent_hours == 4
    assert (
        validate_history(anchor, report.landed, repository=repo).outcome
        == LocalOutcome.COMPLETED
    )


@pytest.mark.parametrize("kind", ("missing", "unknown", "contradictory"))
def test_unresolved_kind_cannot_mutate_the_fixture(tmp_path, kind):
    fixture, anchor = legacy_fixture(tmp_path, kind=kind)
    before = repository_bytes(fixture.writer), repository_bytes(fixture.origin)
    output = migrate(fixture.writer, "--dry-run", "--tip", fixture.tip)
    assert output.returncode == 0, output.stderr
    preview = json.loads(output.stdout)
    assert preview["predicted_output"]["status"] == "unavailable"
    assert any(
        item["code"] == f"legacy-kind-{kind}" and item["story"] == 53
        for item in preview["deviations"]["required"]
    )
    assert before == (
        repository_bytes(fixture.writer),
        repository_bytes(fixture.origin),
    )
    blocked = migrate(fixture.writer, "--apply", "--expected-tip", fixture.tip)
    assert blocked.returncode != 0
    assert "Required legacy inventory is unresolved" in blocked.stderr
    assert before == (
        repository_bytes(fixture.writer),
        repository_bytes(fixture.origin),
    )
    assert git(fixture.writer, "rev-parse", anchor.planning_ref) == fixture.tip

"""C18 behavior at fake Git and index boundaries.

The adapter integration tests own the old WAL, write contention, corrupt
main file, sidecar preservation, and active-generation reopen assertions.
The tests below own exact fallback, filtering, and CLI freshness/transport.
"""

from dataclasses import replace
from hashlib import sha256
from json import dumps, loads

from aitm_core.cli import read
from aitm_core.cli.read import handle
from aitm_core.description import DescriptionInput, DescriptionTarget, describe
from aitm_core.index.build import index_snapshot
from aitm_core.index.query import Query, query
from aitm_core.services import refresh
from tests.support.c07 import DEFAULT, PLANNING
from tests.support.history_reader import anchor_inputs
from tests.support.history_reader import topology as topology
from tests.support.replay import replay_commands as replay_commands
from tests.unit.test_c15 import DESCRIPTION, EVENTS, OWNER, POLICY, STAMP, graduated

IDEA = ".aitm/ideas/2026-11/idea.md"
DRAFT = ".aitm/drafts/2026-11/session/draft.md"


def seed(topology):
    initial = graduated()
    operation = describe(
        DescriptionTarget(
            16, {EVENTS: initial, DESCRIPTION: None}, OWNER, POLICY, "desc", STAMP
        ),
        DescriptionInput(
            title="Pinned orchard",
            actor="operator",
            want="deterministic readback",
            so_that="I can verify",
            scope="Select the pear snapshot.",
        ),
    )
    events = initial + operation.change.events[0].records[0] + b"\n"
    lesson = {
        "v": 1,
        "story": 16,
        "id": "first-lesson",
        "ts": STAMP,
        "type": "core.outcome.recorded",
        "actor": {"kind": "tool"},
        "operation_id": "outcome",
        "sequence": 3,
        "prior_log_digest": sha256(events).hexdigest(),
        "data": {
            "phase": "refine",
            "workflow": loads(initial)["data"]["initial_state"],
            "disposition": "refined",
            "actual_agent_hours": None,
            "qualification": "unknown",
            "lessons": ["Pineapple verification"],
            "proof_refs": [],
        },
    }
    events += dumps(lesson).encode() + b"\n"
    topology.advance_planning(EVENTS, events)
    topology.advance_planning(DESCRIPTION, operation.change.writes[0].content)
    topology.advance_planning(IDEA, b"# Lemon idea\n\nCitrus scouting.")
    topology.advance_planning(DRAFT, b"# Orange draft\n\nReview the proposal.")
    installation = topology.policy.installation
    assert refresh(installation).shared.status == "verified"
    return installation


class FakeIndex:
    def __init__(self):
        self.views = {}
        self.errors = {}

    def _project(self, cached, tree, project):
        from aitm_core.index.storage import IndexBasis

        previous, owners = cached
        updated = dict(owners)
        if previous != tree:
            for item in project(IndexBasis(previous, frozenset(owners))):
                updated[item.owner] = item.row
        return tree, updated

    def replace(self, database, tree, project):
        self.views[database] = self._project(
            self.views.get(database, ("", {})), tree, project
        )
        return database

    def _select(self, owners, filter):
        expected = tuple((filter.text or "").casefold().split())
        return tuple(
            row
            for row in sorted(
                (row for row in owners.values() if row is not None),
                key=lambda row: (row.story_id is None, row.story_id or 0, row.key),
            )
            if (not filter.stories_only or row.kind == "story")
            and (filter.story is None or row.story_id == filter.story)
            and all(
                word in " ".join((row.title, row.text, *row.lessons)).casefold()
                for word in expected
            )
        )

    def read(self, database, tree, filter):
        from aitm_core.index.storage import IndexStorageError

        if database in self.errors:
            raise IndexStorageError(self.errors[database], "fixture failure")
        if database not in self.views:
            raise IndexStorageError("unavailable", "fixture absent")
        previous, owners = self.views[database]
        return self._select(owners, filter) if previous == tree else None

    def exact(self, tree, filter, project):
        _, owners = self._project(("", {}), tree, project)
        return self._select(owners, filter)


def test_pinned_index_and_exact_tree_fallback_keep_snapshot_results(topology, tmp_path):
    installation = seed(topology)
    repo = installation.repository
    storage = FakeIndex()
    database = tmp_path / "index.sqlite"
    original = index_snapshot(
        repo.tip(), repository=repo, database=database, storage=storage
    )

    for search, kind in (
        ("orchard", "story"),
        ("pear", "story"),
        ("pineapple", "story"),
        ("citrus", "idea"),
        ("proposal", "draft"),
    ):
        indexed = query(original, Query(text=search))
        assert indexed.source == "index"
        assert [item.kind for item in indexed.rows] == [kind]
        absent = replace(original, database=tmp_path / "absent")
        assert query(absent, Query(text=search)).rows == indexed.rows

    corrupt = tmp_path / "corrupt"
    storage.errors[corrupt] = "corrupt"
    recovered = query(replace(original, database=corrupt), Query(text="lemon"))
    assert recovered.source == "tree"
    assert recovered.rows == query(original, Query(text="lemon")).rows

    topology.advance_planning(IDEA, b"# Fig idea\n\nNew orchard notes.")
    assert refresh(installation).shared.status == "verified"
    new = replace(original, snapshot=repo.tip())
    assert query(new, Query(text="fig")).source == "index"
    assert not query(new, Query(text="lemon")).rows
    historical = query(original, Query(text="lemon"))
    assert historical.source == "tree" and historical.rows
    assert storage.views[database][0] == new.snapshot.tree

    storage.errors[database] = "busy"
    locked = query(new, Query(text="fig"))
    assert locked.source == "tree"
    assert (
        locked.rows
        == query(replace(new, database=tmp_path / "absent"), Query(text="fig")).rows
    )


def test_queries_pin_freshness_without_transport(
    topology, tmp_path, replay_commands, monkeypatch
):
    monkeypatch.setattr(read, "SQLITE_INDEX", FakeIndex())
    installation = seed(topology)
    repo = installation.repository
    options = anchor_inputs(tmp_path / "explicit", installation)
    repo.transport.clear()

    def invoke(*route):
        return replay_commands.cli(topology.local, *route, *options)

    rebuilt = invoke("index", "rebuild")
    assert rebuilt["local"] == "completed", rebuilt
    before = installation.repository.tip()
    for route in (("show", "16"), ("list",), ("search", "pear")):
        found = invoke(*route)
        assert found["local"] == "completed", found
        assert found["read"]["tree"] == before.tree
        assert found["read"]["rows"][0]["title"] == "Pinned orchard"
        assert found["read"]["commit"] == before.revision

    explained = invoke("explain", "16")
    assert explained["local"] == "unavailable"
    assert explained["read"]["tree"] == before.tree
    unregistered = handle(
        ("explain",),
        (
            "16",
            *options,
            "--repository",
            str(topology.local),
        ),
        explanation=None,
    )
    assert unregistered.local == "unavailable"
    assert unregistered.read.tree == before.tree
    assert not unregistered.read.rows
    assert any("explanation" in line for line in explained["evidence"])
    discussed = invoke("discuss", "16")
    assert discussed["local"] == "completed"
    assert discussed["read"]["context"]["suggested_invocation"]
    assert "Pinned orchard" in discussed["read"]["context"]["title"]
    assert repo.transport == []
    assert repo.refs[PLANNING] == before.revision

    topology.advance_planning(IDEA, b"# Lime idea\n\nNext observed view.")
    updated = invoke("search", "lime", "--refresh")
    assert updated["local"] == "completed", updated
    assert updated["read"]["tree"] != before.tree
    assert {step[0] for step in repo.transport} == {"observe", "fetch"}
    assert {ref for action, _, ref in repo.transport if action == "observe"} == {
        DEFAULT,
        PLANNING,
    }

    shared = installation.repository.tip()
    unpublished = installation.repository.create_commit(
        shared, {IDEA: b"# Unpublished nectarine idea"}, "unpublished-idea"
    )
    assert repo.compare_and_swap(unpublished.revision, shared.revision)
    diverged = invoke("search", "nectarine", "--refresh")
    assert diverged["read"]["tree"] == unpublished.tree
    assert diverged["read"]["shared_freshness"] == "verified"
    assert diverged["read"]["shared_commit"] == shared.revision
    assert diverged["read"]["matches_shared_tip"] is False
    assert all(step[0] != "push" for step in repo.transport)

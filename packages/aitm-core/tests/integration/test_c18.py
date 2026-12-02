"""Exercise pinned snapshot readback, WAL replacement and installed read commands."""

from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from hashlib import sha256
from json import dumps, loads
from sqlite3 import connect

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


def test_index_snapshot_is_atomic_with_exact_fallback(topology, tmp_path):
    installation = seed(topology)
    repo = installation.repository
    database = tmp_path / "index.sqlite"
    original = index_snapshot(repo.tip(), repository=repo, database=database)

    for search, kind in (
        ("orchard", "story"),
        ("pear", "story"),
        ("pineapple", "story"),
        ("citrus", "idea"),
        ("proposal", "draft"),
    ):
        indexed = query(original, Query(text=search))
        assert [item.kind for item in indexed.rows] == [kind]
        absent = replace(original, database=tmp_path / "absent" / "index.sqlite")
        assert query(absent, Query(text=search)).rows == indexed.rows

    corrupt = tmp_path / "corrupt.sqlite"
    corrupt.write_bytes(b"not a database")
    assert query(replace(original, database=corrupt), Query(text="lemon")).rows == (
        query(original, Query(text="lemon")).rows
    )
    connection = connect(database)
    try:
        assert connection.execute("PRAGMA journal_mode").fetchone()[0] == "wal"
        connection.execute("BEGIN")
        assert (
            connection.execute("SELECT tree FROM metadata").fetchone()[0]
            == original.snapshot.tree
        )
        topology.advance_planning(IDEA, b"# Fig idea\n\nNew orchard notes.")
        assert refresh(installation).shared.status == "verified"
        with ThreadPoolExecutor(max_workers=1) as workers:
            new = workers.submit(
                index_snapshot, repo.tip(), repository=repo, database=database
            ).result()
        assert (
            connection.execute("SELECT tree FROM metadata").fetchone()[0]
            == original.snapshot.tree
        )
        assert query(original, Query(text="lemon")).rows
        assert not query(new, Query(text="lemon")).rows
        assert query(new, Query(text="fig")).rows
        old_wal = database.with_name(database.name + "-wal").read_bytes()
        stale_wal = corrupt.with_name(corrupt.name + "-wal")
        stale_wal.write_bytes(old_wal)
        rebuilt = index_snapshot(original.snapshot, repository=repo, database=corrupt)
        assert rebuilt.database != corrupt
        assert corrupt.read_bytes() == b"not a database"
        assert stale_wal.read_bytes() == old_wal
        with connect(rebuilt.database) as recovered:
            assert (
                recovered.execute("SELECT tree FROM metadata").fetchone()[0]
                == original.snapshot.tree
            )
        reopened = query(replace(new, database=corrupt), Query(text="fig"))
        assert (
            reopened.source == "index"
            and reopened.rows == query(new, Query(text="fig")).rows
        )
    finally:
        connection.close()

    index_snapshot(original.snapshot, repository=repo, database=database)
    writer = connect(database)
    try:
        writer.execute("BEGIN IMMEDIATE")
        locked = query(new, Query(text="fig"))
        assert locked.source == "tree"
        assert (
            locked.rows
            == query(
                replace(new, database=tmp_path / "missing" / "index.sqlite"),
                Query(text="fig"),
            ).rows
        )
    finally:
        writer.close()


def test_installed_queries_pin_freshness_without_transport(
    topology, tmp_path, replay_commands
):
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

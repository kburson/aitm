import json
from types import SimpleNamespace

import pytest
from aitm_core.cli.read import ReadEvidence
from aitm_core.index.schema import IndexRow
from aitm_core.models.lifecycle import Relationships
from aitm_core.models.operations import story_event_path

from aitm_viewer import local

C, T = "a" * 40, "b" * 40


def row(i, **links):
    return IndexRow(
        key=f"story/{i}",
        kind="story",
        story_id=i,
        state="dev",
        path=story_event_path(i),
        title="PRIVATE",
        text="PRIVATE",
        lessons=("PRIVATE",),
        relationships=Relationships(**links),
    )


def source(*rows):
    return ReadEvidence(
        commit=C,
        tree=T,
        rows=rows,
        source="index",
        code_freshness="local-only",
        shared_freshness="unknown",
        shared_commit=None,
        matches_shared_tip=None,
    )


def test_project_reciprocal_visible_edges_only():
    record = source(
        row(1, children=(2, 9876), blocking=(2,)),
        row(2, parent=1, blocked_by=(1,)),
        row(9876, parent=1),
        row(3, parent=9876),
    )
    view = local.project(record, C, T, {1: "One", 2: "Two", 3: "Three"})
    assert view == local.project(record, C, T, {3: "Three", 2: "Two", 1: "One"})
    assert view["status"] == "ready" and view["tree"] == T
    first, child, hidden = view["stories"]
    assert first["title"] == "One" and first["metrics"] == {}
    assert child["parent"] == 1 and child["dependencies"] == [1]
    assert hidden["held"] and hidden["parent"] is None
    for forbidden in ("9876", "PRIVATE", ".aitm", "lessons", "children"):
        assert forbidden not in json.dumps(view)


def test_one_way_links_are_not_exported():
    first, second = local.project(
        source(row(1), row(2, parent=1, blocked_by=(1,))), C, T, {1: "One", 2: "Two"}
    )["stories"]
    assert second["held"] and second["parent"] is None and not second["dependencies"]


@pytest.mark.parametrize(
    "change",
    [
        {"tree": C},
        {"commit": T},
        {"source": "other"},
        {"rows": (row(1), row(1))},
        {"rows": (row(1).model_copy(update={"state": "PRIVATE"}),)},
    ],
)
def test_bad_snapshot(change):
    with pytest.raises(ValueError):
        local.project(source(row(1)).model_copy(update=change), C, T, {1: "One"})


@pytest.mark.parametrize(
    "argument",
    [
        "1",
        "1=",
        "1=  ",
        "1=/private/path",
        "0=test",
        "1=secret\n",
        "1=" + "x" * 121,
        "01=abc",
        "9007199254740992=x",
    ],
)
def test_bad_approvals(argument):
    with pytest.raises(ValueError):
        local.approvals([argument])


def test_empty_and_missing():
    assert local.project(source(row(1)), C, T, {})["stories"] == []
    assert local.project(source(), C, T, {})["status"] == "ready"
    assert local.snapshot(None, None, None, [])["status"] == "unavailable"
    with pytest.raises(ValueError):
        local.approvals(["1=One", "1=Two"])
    with pytest.raises(ValueError):
        local.project(source(), C, T, {1: "One"})


def test_schema_admission(monkeypatch):
    local.check_contract()
    monkeypatch.setattr(local, "INDEX_VERSION", 2)
    with pytest.raises(ValueError):
        local.check_contract()
    monkeypatch.setattr(local, "INDEX_VERSION", 1)
    monkeypatch.setattr(IndexRow, "model_json_schema", lambda: {})
    with pytest.raises(ValueError):
        local.check_contract()


def test_discuss_only_for_matching_packet():
    packet = SimpleNamespace(
        story=1,
        commit=C,
        tree=T,
        suggested_invocation=f"codex 'Discuss AITM story 1 using the exported packet from planning tree {T}.'",
    )
    assert local.suggestion(packet, 1, C, T) == packet.suggested_invocation
    assert local.suggestion(packet, 2, C, T) is None
    assert local.suggestion(packet, 1, T, T) is None
    assert local.suggestion(packet, 1, C, C) is None
    packet.suggested_invocation += "PRIVATE"
    assert local.suggestion(packet, 1, C, T) is None


def test_snapshot_repeats_then_restarts_on_new_pin(monkeypatch):
    from pathlib import Path
    from unittest.mock import Mock
    from contextlib import nullcontext

    repo = Mock()
    repo.read_blobs.return_value = {story_event_path(1): None}
    repo.read_tree.side_effect = lambda commit: SimpleNamespace(
        revision=commit, tree=T if commit == C else "d" * 40
    )
    views = SimpleNamespace(
        shared=None,
        planning=SimpleNamespace(observed_commit=C),
        code_freshness=local.Freshness.LOCAL_ONLY,
    )
    monkeypatch.setattr(local, "STATE_FILESYSTEM", Mock(read=Mock(return_value=b"{}")))
    monkeypatch.setattr(local, "StoreAnchor", Mock())
    monkeypatch.setattr(local, "Repository", Mock(return_value=repo))
    monkeypatch.setattr(local, "load_installation", Mock())
    monkeypatch.setattr(local, "refresh", Mock(return_value=views))
    monkeypatch.setattr(local, "TemporaryDirectory", lambda: nullcontext("tmp"))
    monkeypatch.setattr(
        local,
        "validate_history",
        Mock(return_value=SimpleNamespace(outcome=local.LocalOutcome.COMPLETED)),
    )
    monkeypatch.setattr(
        local,
        "IndexView",
        lambda pin, repo, path: SimpleNamespace(snapshot=pin, repository=repo),
    )
    monkeypatch.setattr(
        local,
        "query",
        lambda view, query: source(row(1)).model_copy(
            update=dict(commit=view.snapshot.revision, tree=view.snapshot.tree)
        ),
    )
    monkeypatch.setattr(local, "discuss", Mock(side_effect=ValueError))
    args = (Path("."), Path("anchor"), None, ["1=Public"])
    first = local.snapshot(*args)
    assert first["commit"] == C and first["tree"] == T
    assert local.snapshot(*args) == first
    assert local.snapshot(*args, Path("absent.pin"))["status"] == "unavailable"
    views.planning.observed_commit = "c" * 40
    assert local.snapshot(*args)["tree"] == "d" * 40
    assert first["tree"] == T

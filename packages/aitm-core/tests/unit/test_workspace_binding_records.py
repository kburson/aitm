"""Keep binding lookup policy on the selected workspace filesystem."""

from json import dumps
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, call

import pytest

from aitm_core.models.binding import Binding, EntityRef, StoryRef
from aitm_core.models.common import StoreAnchor
from aitm_core.store import workspace as workspace_store
from aitm_core.store.workspace import BindingConflict, Workspace
from aitm_core.store.workspace_filesystem import WorkspaceFilesystem

COMMIT = "a" * 40
TREE = "b" * 40


@pytest.fixture
def selected():
    scope = EntityRef(identity="idea", document=".aitm/ideas/2026-11/idea.md")
    store = StoreAnchor(
        store_uuid="fixture",
        code_default_ref="refs/heads/trunk",
        planning_ref="refs/heads/records",
        planning_remote=None,
        root_commit=COMMIT,
    )
    repo = SimpleNamespace(
        common_directory=Mock(return_value=Path("/fixture/.git")),
        tip=Mock(return_value=SimpleNamespace(tree=TREE)),
        read_blobs=Mock(
            return_value={
                scope.document: b"---\nschema: aitm.intake/v1\nidentity: idea\n---\n",
            }
        ),
    )
    filesystem = Mock(spec=WorkspaceFilesystem)
    filesystem.has_entry.return_value = False
    workspace = Workspace(
        SimpleNamespace(repository=repo, store=store), filesystem=filesystem
    )
    record = Binding(
        identity="receipt",
        generation=1,
        anchor=store,
        scope=scope,
        purpose="planning",
        session="fixture",
        worktree="/fixture",
        git_directory="/fixture/.git",
        planning={"commit": COMMIT, "tree": TREE},
        paths=(),
    )
    return workspace, filesystem, record


def test_binding_lookup_uses_selected_record_read_and_current_entity(selected):
    workspace, filesystem, record = selected
    filesystem.read_stable.side_effect = FileNotFoundError
    assert workspace.lookup(record.scope) is None
    filesystem.read_stable.assert_called_once_with(
        workspace.state, workspace._record(record.scope).name
    )
    workspace.repo.tip.assert_not_called()

    filesystem.read_stable.side_effect = None
    for foreign in (
        record.model_copy(update={"scope": StoryRef(story=17)}),
        record.model_copy(
            update={"anchor": record.anchor.model_copy(update={"store_uuid": "other"})}
        ),
    ):
        filesystem.read_stable.return_value = (
            foreign.model_dump_json().encode(),
            False,
        )
        with pytest.raises(BindingConflict, match="another scope or routing anchor"):
            workspace.lookup(record.scope)
    workspace.repo.tip.assert_not_called()

    filesystem.read_stable.return_value = (record.model_dump_json().encode(), False)
    assert workspace.lookup(record.scope) == record
    workspace.repo.read_blobs.assert_called_once_with(TREE, (record.scope.document,))
    workspace.repo.read_blobs.return_value = {record.scope.document: None}
    assert workspace.lookup(record.scope) == record.model_copy(update={"active": False})


def test_entity_scope_uses_selected_records_and_requires_exact_receipt(selected):
    workspace, filesystem, record = selected
    other = record.model_copy(update={"identity": "other"})
    filesystem.list_binding_records.return_value = ("other.json", "wanted.json")
    contents = {"other.json": other, "wanted.json": record}
    filesystem.read_stable.side_effect = lambda root, path: (
        contents[path].model_dump_json().encode(),
        False,
    )

    assert (
        workspace.entity_scope(record.scope.document, record.identity) == record.scope
    )
    filesystem.list_binding_records.assert_called_once_with(workspace.state)
    assert filesystem.read_stable.call_args_list == [
        call(workspace.state, "other.json"),
        call(workspace.state, "wanted.json"),
    ]
    with pytest.raises(BindingConflict, match="do not match"):
        workspace.entity_scope(record.scope.document, "unknown")
    filesystem.read_stable.side_effect = FileNotFoundError
    with pytest.raises(FileNotFoundError):
        workspace.entity_scope(record.scope.identity, record.identity)


def test_persist_lookup_and_listing_share_selected_binding_bytes(selected, monkeypatch):
    workspace, filesystem, record = selected
    records = {}

    def read(root, name):
        return records[root, name], False

    filesystem.replace_binding = Mock(
        side_effect=lambda root, name, data: records.__setitem__((root, name), data)
    )
    filesystem.read_stable.side_effect = read
    filesystem.list_binding_records.side_effect = lambda root: tuple(
        name for directory, name in records if directory == root
    )
    monkeypatch.setattr(
        workspace_store,
        "_atomic_write",
        Mock(side_effect=AssertionError("binding persist bypassed its selected port")),
    )

    workspace.persist(record)
    expected = (dumps(record.model_dump(mode="json"), sort_keys=True) + "\n").encode()
    filesystem.replace_binding.assert_called_once_with(
        workspace.state, workspace._record(record.scope).name, expected
    )
    assert workspace.lookup(record.scope) == record
    assert (
        workspace.entity_scope(record.scope.identity, record.identity) == record.scope
    )

    successor = record.model_copy(update={"generation": 2})
    workspace.persist(successor)
    assert len(records) == 1
    assert workspace.lookup(record.scope) == successor

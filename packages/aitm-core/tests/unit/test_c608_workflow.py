"""Qualify durable implementation authority through seeded Git and installed binding."""

from json import dumps, loads
from pathlib import Path, PurePosixPath

import pytest

from aitm_core.cli.bind import handle
from aitm_core.events import core_reducers, fold
from aitm_core.models.attempts import BindingPurpose
from aitm_core.models.binding import Binding, EntityRef
from aitm_core.models.operations import story_event_path
from aitm_core.reducers import evidence
from aitm_core.reviews.topology import Participant
from aitm_core.services import preflight_policy
from aitm_core.store import binding_history
from aitm_core.store import workspace as workspace_store
from aitm_core.store.workspace import BindingConflict, BindRequest, Workspace
from aitm_core.store.workspace_filesystem import PosixWorkspaceFilesystem
from tests.support.c608 import seed_implementation
from tests.support.workspace_publication import (
    workspace_publication as workspace_publication,
)


class MemoryClaims(PosixWorkspaceFilesystem):
    def __init__(self):
        self.claims = {}

    def read(self, root, path):
        if path.startswith("implementation-claims/"):
            return self.claims.get((root, path))
        return super().read(root, path)

    def has_entry(self, root, path):
        if path.startswith("implementation-claims/"):
            return (root, path) in self.claims
        return super().has_entry(root, path)

    def read_stable(self, root, path):
        if not path.startswith("implementation-claims/"):
            return super().read_stable(root, path)
        raw = self.read(root, path)
        if raw is None:
            raise FileNotFoundError(path)
        return raw, False

    def stage_claim(self, root, path, data):
        assert self.claims.setdefault((root, path), data) == data

    def finish_claim(self, root, path, completed, observed):
        assert self.claims[root, path] == observed
        completed_path = PurePosixPath(path).with_name(completed).as_posix()
        assert self.claims.setdefault((root, completed_path), observed) == observed
        del self.claims[root, path]


def test_installed_recovery_replays_every_implementer(
    publication_workspace, monkeypatch
):
    fixture, first = seed_implementation(publication_workspace, monkeypatch)
    installation, cli = fixture.installation, fixture.cli
    filesystem = MemoryClaims()
    monkeypatch.setattr(workspace_store, "_WORKSPACE_FILESYSTEM", filesystem)
    root = Path(first.worktree)
    args = (
        "bind",
        "16",
        "--implementation",
        "--session",
        "second-implementer",
        "--session-namespace",
        "declared",
        "--session-provider",
        "second",
        "--attempt",
        first.attempt,
        "--branch",
        first.branch,
        "--branch-mode",
        "refactor",
        "--commit",
        first.source.commit,
        "--tree",
        first.source.tree,
        "--recover",
        first.identity,
        "--generation",
        str(first.generation),
    )
    # Interrupt before the append and after its verified publication.
    monkeypatch.chdir(root)
    workspace = Workspace(installation)
    preflight_policy(installation)
    before = installation.repository.tip()
    transact = binding_history.mutate
    claim_path = (
        workspace._claim_path(first.scope).relative_to(workspace.state).as_posix()
    )

    def interrupted(*_args, **_kwargs):
        raise OSError("interrupted before the authoritative append")

    monkeypatch.setattr(binding_history, "mutate", interrupted)
    stopped = handle(("bind",), args[1:])
    assert stopped.local == "unavailable"
    assert installation.repository.tip() == installation.repository.shared == before
    raw = filesystem.read(workspace.state, claim_path)
    assert raw == (dumps(loads(raw), sort_keys=True) + "\n").encode()
    assert binding_history.ImplementationClaim.model_validate_json(raw).prior == first

    def reject_read(*_args):
        pytest.fail("lookup should check the pending name without reading its bytes")

    with monkeypatch.context() as context:
        context.setattr(filesystem, "read_stable", reject_read)
        with pytest.raises(BindingConflict, match="awaits verification"):
            workspace.lookup(first.scope)

    def lost_ack(*operation_args, **operation_kwargs):
        published = transact(*operation_args, **operation_kwargs)
        assert published.command.local == "completed"
        assert published.command.publication == "verified"
        raise OSError("lookup interrupted after the verified append")

    monkeypatch.setattr(binding_history, "mutate", lost_ack)
    pending = handle(("bind",), args[1:])
    assert pending.local == "unavailable"
    assert installation.repository.tip() == installation.repository.shared
    assert (
        installation.repository.parent(installation.repository.tip()) == before.revision
    )
    assert filesystem.read(workspace.state, claim_path) == raw
    with pytest.raises(BindingConflict, match="awaits verification"):
        workspace.lookup(first.scope)
    monkeypatch.setattr(binding_history, "mutate", transact)

    result = cli(root, *args)
    assert filesystem.read(workspace.state, claim_path) is None
    assert list(filesystem.claims.values()) == [raw]
    assert result["local"] == "completed", result["evidence"]
    second = Binding.model_validate_json(result["evidence"][0])
    exported = Path(result["evidence"][1])
    assert (exported / "receipt.json").is_file()
    assert second.generation == first.generation + 1
    assert second.session == "second-implementer"
    latest = preflight_policy(installation).views.shared.valid_tip
    assert latest == installation.repository.tip().revision
    second_result = cli(root, *args)
    assert second_result["local"] == "completed", second_result["evidence"]
    assert second_result["evidence"] == result["evidence"]
    assert installation.repository.tip().revision == latest
    path = story_event_path(16)
    raw = installation.repository.read_blobs(
        installation.repository.tip().tree, (path,)
    )[path]
    story = fold(raw.splitlines(keepends=True), core_reducers())
    attempt = story.domains["attempts"].attempts[first.attempt]
    assert attempt.generation == second.generation and attempt.clock_mode == "active"
    assert attempt.allowance_millis == 3000 and attempt.used_millis == 0
    assert evidence.implementation_participants(
        story, attempt, second.generation, authority_store=installation.store.store_uuid
    ) == (
        Participant("declared", "writer", "author"),
        Participant("declared", "second-implementer", "second"),
    )
    assert Workspace(installation).lookup(first.scope) == second
    stale = cli(
        root,
        "sync",
        "16",
        "--binding",
        first.identity,
        "--generation",
        str(first.generation),
        "--session",
        first.session,
    )
    assert stale["local"] == "conflict", stale


def test_duplicate_entity_holder_comes_from_selected_filesystem(
    publication_workspace, monkeypatch
):
    fixture, first = seed_implementation(publication_workspace, monkeypatch)
    scope = EntityRef(identity="new", document=".aitm/ideas/2026-11/idea.md")
    prior = first.model_copy(
        update={
            "scope": scope.model_copy(update={"identity": "prior"}),
            "purpose": BindingPurpose.PLANNING,
            "attempt": None,
            "branch": None,
            "source": None,
        }
    )

    class Records(MemoryClaims):
        def list_binding_records(self, root):
            assert root == workspace.state
            return ("prior.json",)

        def read_stable(self, root, path):
            if path == "prior.json":
                assert root == workspace.state
                return prior.model_dump_json().encode(), False
            return super().read_stable(root, path)

    workspace = Workspace(fixture.installation, filesystem=Records())
    request = BindRequest(fixture.installation, scope, "planning", "new-writer")
    with pytest.raises(BindingConflict, match="already has an active holder"):
        workspace.bind(request)

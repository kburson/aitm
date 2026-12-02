"""Qualify durable implementation authority through seeded Git and installed binding."""

from pathlib import Path

import pytest

from aitm_core.cli.bind import handle
from aitm_core.events import core_reducers, fold
from aitm_core.models.binding import Binding
from aitm_core.models.operations import story_event_path
from aitm_core.reducers import evidence
from aitm_core.reviews.topology import Participant
from aitm_core.services import preflight_policy
from aitm_core.store import binding_history
from aitm_core.store.workspace import BindingConflict, Workspace
from tests.support.c608 import seed_implementation
from tests.support.workspace_publication import (
    workspace_publication as workspace_publication,
)


def test_installed_recovery_replays_every_implementer(
    publication_workspace, monkeypatch
):
    fixture, first = seed_implementation(publication_workspace, monkeypatch)
    installation, cli = fixture.installation, fixture.cli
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
    claim_path = workspace._claim_path(first.scope)

    def interrupted(*_args, **_kwargs):
        raise OSError("interrupted before the authoritative append")

    monkeypatch.setattr(binding_history, "mutate", interrupted)
    stopped = handle(("bind",), args[1:])
    assert stopped.local == "unavailable"
    assert installation.repository.tip() == installation.repository.shared == before
    assert claim_path.is_file()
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
    assert claim_path.is_file()
    with pytest.raises(BindingConflict, match="awaits verification"):
        workspace.lookup(first.scope)
    monkeypatch.setattr(binding_history, "mutate", transact)

    result = cli(root, *args)
    assert not claim_path.exists()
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

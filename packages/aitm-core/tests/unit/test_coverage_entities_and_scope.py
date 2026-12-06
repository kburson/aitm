"""Isolated entity finalization and aggregate scope refusals."""

from hashlib import sha256
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from aitm_core import aggregation, entities
from aitm_core.models.attempts import BindingPurpose
from aitm_core.models.binding import EntityRef, StoryRef
from aitm_core.store import sync, workspace

REF = EntityRef(identity="fixture-id", document=".aitm/drafts/2026-12/fixture/draft.md")
SOURCE = b'---\n{"schema":"aitm.intake/v1","identity":"fixture-id"}\n---\nDraft\n'


def test_entity_matches_only_parseable_bound_document():
    assert not entities.entity_matches(REF, b"No frontmatter")
    assert entities.entity_matches(REF, SOURCE)


def test_entity_sync_rejects_a_story_binding_before_workspace_io():
    with pytest.raises(ValueError, match="requires an entity binding"):
        entities.sync_entity(Mock(), SimpleNamespace(scope=StoryRef(story=1)), Mock())


@pytest.fixture
def finalization(monkeypatch):
    state = SimpleNamespace(tree="pinned")
    binding = SimpleNamespace(
        active=True,
        purpose=BindingPurpose.PLANNING,
        worktree="/fixture",
        identity="bound",
        generation=1,
        paths=(SimpleNamespace(path=REF.document, digest=sha256(SOURCE).hexdigest()),),
    )
    repo = Mock()
    repo.tip.return_value = state
    repo.read_blobs.return_value = {REF.document: SOURCE}
    work = Mock(repo=repo)
    work.lookup.return_value = binding
    pending = Mock()
    pending.exists.return_value = False
    monkeypatch.setattr(sync, "_receipt", Mock(return_value=pending))
    monkeypatch.setattr(
        workspace, "read_workspace", Mock(return_value=SOURCE + b"Local edits")
    )
    return work, state, binding, pending


@pytest.mark.parametrize(
    "problem, message",
    [
        ("moved", "Planning moved"),
        ("purpose", "incompatible binding purpose"),
        ("pending", "pending publication"),
        ("stale", "frozen entity source"),
        ("dirty", "operation identity is required"),
    ],
)
def test_finalize_refuses_unsafe_or_unattributed_entity_state(
    finalization, problem, message
):
    work, state, binding, pending = finalization
    if problem == "moved":
        work.repo.tip.return_value = object()
    elif problem == "purpose":
        binding.purpose = BindingPurpose.IMPLEMENTATION
    elif problem == "pending":
        pending.exists.return_value = True
    elif problem == "stale":
        work.repo.read_blobs.return_value = {REF.document: b"Unrelated source"}
    with pytest.raises(workspace.BindingConflict, match=message):
        entities.finalize_entity_binding(work, REF, "graduated", state)


def test_finalize_rejects_nonleaf_recovery_identity(finalization):
    work, state, _, _ = finalization
    with pytest.raises(ValueError, match="single path component"):
        entities.finalize_entity_binding(
            work, REF, "discarded", state, operation_id="relative/folder"
        )


def test_finalize_absent_binding_needs_no_source_read(finalization):
    work, state, _, _ = finalization
    work.lookup.return_value = None
    assert entities.finalize_entity_binding(work, REF, "discarded", state) is None
    work.repo.read_blobs.assert_not_called()


@pytest.mark.parametrize(
    "fields, reason",
    [
        ({"disposition": "duplicate"}, "replacement disagree"),
        ({"disposition": "duplicate", "replacement": 7}, "same story"),
        (
            {"disposition": "abandoned", "resolved_dependents": ("a", "a")},
            "repeats a dependent",
        ),
    ],
)
def test_aggregate_resolution_refuses_inconsistent_or_self_referential_plan(
    fields, reason
):
    with pytest.raises(ValueError, match=reason):
        aggregation.ScopeResolution(story=7, reason="owner decision", **fields)


def test_aggregate_requires_upstream_and_integration_owner_together():
    with pytest.raises(ValueError, match="both owner and upstream target"):
        aggregation.AggregatePlan(integration_owner="child")


def test_aggregate_requires_current_design_and_accepted_child_map(monkeypatch):
    story = SimpleNamespace(kind="epic", story_id=7, accepted_documents={})
    call = SimpleNamespace(story=story, policy_digest="policy", blobs={})
    assert aggregation.pin_aggregate_scope(call).code == "aggregate-design-unavailable"
    design = SimpleNamespace(path="design.md", policy_digest="policy")
    story.accepted_documents = {"design": design}
    pin = Mock(return_value=({}, Mock()))
    monkeypatch.setattr(aggregation, "pin_accepted_document", pin)
    with pytest.raises(
        aggregation.DecompositionUnavailable, match="Current accepted aggregate plan"
    ):
        aggregation.pin_aggregate_scope(call)
    story.accepted_documents["plan"] = SimpleNamespace(
        path="plan.md", policy_digest="policy"
    )
    assert (
        aggregation.pin_aggregate_scope(call).code
        == "accepted-decomposition-unavailable"
    )


def test_nested_epic_needs_terminal_aggregate_guard_evidence():
    before = SimpleNamespace(
        life=SimpleNamespace(kind="epic", transitions=[]), terminal=None
    )
    assert aggregation._delivery_reads(before, {}) is None
    delivered = SimpleNamespace(
        life=SimpleNamespace(
            kind="epic", transitions=[SimpleNamespace(disposition="delivered")]
        ),
        state=SimpleNamespace(domains={}),
        terminal=SimpleNamespace(operation_id="terminal"),
    )
    assert aggregation._delivery_reads(delivered, {}) is None

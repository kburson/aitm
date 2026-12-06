"""Reject incoherent graph facts before constructing a relationship transaction."""

import pytest

from aitm_core.graduation import (
    FinalizerRegistry,
    GraduationConflict,
    ordinary_finalization,
)
from aitm_core.models.identity import FrozenFinalization
from aitm_core.models.lifecycle import Relationships
from aitm_core.models.operations import FinalizationIntent, RelatedWriteSet
from aitm_core.relationships import GraphConflict, validate_graph


@pytest.mark.parametrize(
    ("graph", "kinds", "replacements", "message"),
    [
        ({1: Relationships(parent=1)}, {1: "epic"}, {}, "itself"),
        ({1: Relationships(blocking=(1,))}, {1: "story"}, {}, "itself"),
        ({1: Relationships()}, {1: "story"}, {1: 1}, "itself"),
        ({1: Relationships(children=(2,))}, {1: "epic"}, {}, "initialized"),
        ({1: Relationships(blocked_by=(2,))}, {1: "story"}, {}, "initialized"),
        ({1: Relationships()}, {1: "story"}, {1: 2}, "replacement"),
        (
            {1: Relationships(children=(2,)), 2: Relationships(parent=1)},
            {1: "story", 2: "story"},
            {},
            "epic parent",
        ),
        (
            {1: Relationships(), 2: Relationships(parent=1)},
            {1: "epic", 2: "story"},
            {},
            "reciprocal child",
        ),
        (
            {1: Relationships(children=(2,)), 2: Relationships()},
            {1: "epic", 2: "story"},
            {},
            "reciprocal parent",
        ),
        (
            {1: Relationships(blocked_by=(2,)), 2: Relationships()},
            {1: "story", 2: "story"},
            {},
            "reciprocal",
        ),
        (
            {
                1: Relationships(parent=2, children=(2,)),
                2: Relationships(parent=1, children=(1,)),
            },
            {1: "epic", 2: "epic"},
            {},
            "parent graph",
        ),
        (
            {
                1: Relationships(blocked_by=(2,), blocking=(2,)),
                2: Relationships(blocked_by=(1,), blocking=(1,)),
            },
            {1: "story", 2: "story"},
            {},
            "dependency",
        ),
        (
            {1: Relationships(), 2: Relationships()},
            {1: "story", 2: "story"},
            {1: 2, 2: 1},
            "replacement",
        ),
        (
            {1: Relationships(blocked_by=(2,)), 2: Relationships(blocking=(1,))},
            {1: "story", 2: "story"},
            {2: 1},
            "replacement",
        ),
    ],
)
def test_relationship_graph_rejects_conflicts(graph, kinds, replacements, message):
    with pytest.raises(GraphConflict, match=message):
        validate_graph(graph, kinds, replacements)


def test_finalizer_dispatch_is_versioned_and_receives_the_chosen_candidate():
    request = FinalizationIntent(
        kind="core.related", version=2, related_preconditions=(), payload=b"\x00binary"
    )
    frozen = FrozenFinalization.from_intent(request)
    assert (
        FrozenFinalization.model_validate_json(frozen.model_dump_json()).to_intent()
        == request
    )
    observed = []
    registry = FinalizerRegistry().register_finalizer(
        request.kind,
        request.version,
        lambda intent, child, snapshot: (
            observed.append((intent, child, snapshot)) or RelatedWriteSet(read_set=())
        ),
    )
    registry.materialize_finalization(request, 42, "pin")
    assert observed == [(request, 42, "pin")]
    assert registry.materialize_finalization(
        ordinary_finalization(), 43, "pin"
    ) == RelatedWriteSet(read_set=())
    with pytest.raises(GraduationConflict, match="unregistered"):
        registry.materialize_finalization(
            request.model_copy(update={"version": 1}), 42, "pin"
        )


def test_candidate_finalizer_receives_context_without_rebinding_legacy_dispatch():
    from aitm_core.events import StoryState
    from aitm_core.graduation import CandidateFinalization
    from aitm_core.models.events import EventActor
    from aitm_core.models.operations import OperationOwner
    from aitm_core.relationships import EventContext
    from aitm_core.store.backend import Snapshot

    request = FinalizationIntent(
        kind="core.related", version=2, related_preconditions=(), payload=b"frozen"
    )
    snapshot = Snapshot("planning", "a" * 40, "b" * 40)
    event_context = EventContext(
        "attempt-operation",
        OperationOwner(actor=EventActor(kind="tool", harness="fixture")),
        "2026-11-28T13:00:00Z",
        "c" * 64,
    )
    candidate = CandidateFinalization(42, snapshot, event_context, {42: StoryState()})
    received = []

    def finalize(intent, context):
        received.append((intent, context))
        return RelatedWriteSet(read_set=())

    registry = FinalizerRegistry().register_candidate_finalizer(
        "core.related", 2, finalize
    )
    assert registry.materialize_finalization(
        request, 42, snapshot, candidate=candidate
    ) == RelatedWriteSet(read_set=())
    assert received == [(request, candidate)]
    with pytest.raises(GraduationConflict, match="candidate context"):
        registry.materialize_finalization(request, 42, snapshot)
    with pytest.raises(ValueError, match="duplicate"):
        registry.register_finalizer(
            "core.related", 2, lambda *_: RelatedWriteSet(read_set=())
        )


def test_frozen_finalizer_rejects_noncanonical_base64_that_decodes_to_same_bytes():
    with pytest.raises(ValueError, match="canonical base64"):
        FrozenFinalization(
            kind="core.related",
            version=2,
            related_preconditions=(),
            payload_base64="AB==",
        )


def test_reparenting_rewrites_reciprocal_links_in_all_three_pinned_stories():
    from types import SimpleNamespace

    from aitm_core.relationships import LinkRequest, StoryGraph, link_changes

    graph = StoryGraph(
        stories={
            1: SimpleNamespace(
                relationships=Relationships(children=(3,)), kind="epic", transitions=()
            ),
            2: SimpleNamespace(
                relationships=Relationships(), kind="epic", transitions=()
            ),
            3: SimpleNamespace(
                relationships=Relationships(parent=1), kind="story", transitions=()
            ),
        },
        states={},
        logs={},
    )
    changes = link_changes(graph, LinkRequest(story=3, other=2, relation="parent"))
    assert changes == {
        1: Relationships(),
        2: Relationships(children=(3,)),
        3: Relationships(parent=2),
    }
    assert graph.stories[3].relationships.parent == 1

    with pytest.raises(GraphConflict, match="selected epic is not the current parent"):
        link_changes(
            graph, LinkRequest(story=3, other=2, relation="parent", remove=True)
        )

    assert link_changes(
        graph, LinkRequest(story=3, other=1, relation="parent", remove=True)
    ) == {1: Relationships(), 3: Relationships()}


@pytest.mark.parametrize(
    ("other", "message"), [(1, "itself"), (42, "initialized stories")]
)
def test_relationship_admission_rejects_missing_or_reflexive_endpoint(other, message):
    from aitm_core.relationships import LinkRequest, StoryGraph, link_changes

    with pytest.raises(GraphConflict, match=message):
        link_changes(
            StoryGraph(stories={}, states={}, logs={}),
            LinkRequest(story=1, other=other, relation="blocked-by"),
        )

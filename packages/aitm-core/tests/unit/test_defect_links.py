"""Defect reports are one-way references, with investigative prerequisites."""

from json import dumps
from types import SimpleNamespace as NS

import pytest

from aitm_core.events import StoryState
from aitm_core.models.attempts import AttemptState
from aitm_core.models.lifecycle import LifecycleState, Relationships
from aitm_core.relationships import GraphConflict, LinkRequest, StoryGraph, link_changes

REPORT = dict(
    affected=2,
    revision="b" * 40,
    expected="saved",
    observed="lost",
    reproduction="save then reload",
    investigations=[3, 4],
)


def report(**updates):
    return LinkRequest.model_validate_json(
        dumps(
            dict(
                story=1,
                relation="defect-evidence",
                other=updates.get("affected", 2),
                evidence={**REPORT, **updates},
            )
        )
    )


def graph():
    stories = {}
    states = {}
    for i, kind in enumerate(("defect", "story", "spike", "spike", "story"), 1):
        terminal = i in (2, 4)
        view = NS(terminal=terminal)
        transition = NS(
            to_state=view,
            disposition="delivered" if terminal else None,
            replacement_story=None,
        )
        stories[i] = LifecycleState.model_construct(
            story_id=i, kind=kind, transitions=(transition,)
        )
        states[i] = StoryState(story_id=i)
    return StoryGraph(stories, states, {})


def block(g, dependent, blocker):
    changes = link_changes(
        g, LinkRequest(story=dependent, other=blocker, relation="blocked-by")
    )
    for i, links in changes.items():
        g.stories[i] = g.stories[i].model_copy(update={"relationships": links})


def test_report_preserves_targets_blockers_and_replay():
    g = graph()
    block(g, 2, 1)
    block(g, 1, 5)
    changes = link_changes(g, report())
    assert set(changes) == {1}
    links = Relationships.model_validate_json(changes[1].model_dump_json())
    assert links.defect_evidence.model_dump(mode="json") == REPORT
    assert links.blocked_by == (5,) and links.blocking == (2,)
    assert "defect_evidence" not in g.stories[2].relationships.model_dump()
    g.stories[1] = g.stories[1].model_copy(update={"relationships": links})
    assert link_changes(g, report()) == {}
    new = link_changes(g, report(investigations=[4]))[1]
    assert new.defect_evidence.investigations == (4,)
    with pytest.raises(GraphConflict, match="cycle"):
        block(g, 3, 1)


def test_active_attempt_and_indirect_cycle():
    g = graph()
    attempts = AttemptState.model_construct(
        story_id=5, current_attempt="x", attempts={"x": NS(closed=False)}
    )
    g.states[5] = StoryState(story_id=5, domains={"attempts": attempts})
    assert link_changes(g, report(affected=5))[1].defect_evidence.affected == 5
    attempts.attempts["x"].closed = True
    with pytest.raises(GraphConflict):
        link_changes(g, report(affected=5))
    block(g, 4, 5)
    block(g, 5, 1)
    with pytest.raises(GraphConflict, match="cycle"):
        link_changes(g, report())


@pytest.mark.parametrize(
    "change",
    [
        dict(affected=1),
        dict(affected=3),
        dict(affected=9),
        dict(affected=5),
        dict(investigations=[1]),
        dict(investigations=[3, 2]),
        dict(investigations=[8]),
    ],
)
def test_reject_invalid_targets(change):
    with pytest.raises(GraphConflict):
        link_changes(graph(), report(**change))


@pytest.mark.parametrize("i", [2, 4])
def test_reject_abandoned_target(i):
    g = graph()
    g.stories[i].transitions[-1].disposition = "abandoned"
    with pytest.raises(GraphConflict):
        link_changes(g, report())


@pytest.mark.parametrize(
    "changes", [dict(kind="story"), dict(accepted_documents={"plan": object()})]
)
def test_reject_wrong_source(changes):
    g = graph()
    g.stories[1] = g.stories[1].model_copy(update=changes)
    with pytest.raises(GraphConflict):
        link_changes(g, report())


@pytest.mark.parametrize(
    "change",
    [
        dict(investigations=[]),
        dict(investigations=[3, 3]),
        dict(investigations=[True]),
        dict(observed=" "),
        dict(revision="HEAD"),
        dict(expected=None),
        dict(reproduction=""),
        dict(extra="bad"),
    ],
)
def test_reject_invalid_failure(change):
    with pytest.raises(ValueError):
        report(**change)


def test_existing_link_event_round_trip():
    from aitm_core.models.events import EventActor, validate_envelope
    from aitm_core.models.operations import OperationOwner
    from aitm_core.reducers.lifecycle import fold_lifecycle
    from aitm_core.relationships import EventContext, reciprocal_events

    g = graph()
    context = EventContext(
        "record",
        OperationOwner(actor=EventActor(kind="tool")),
        "2026-12-29T00:00:00Z",
        "a" * 64,
    )
    (append,) = reciprocal_events(g, link_changes(g, report()), context)
    assert append.story == 1
    event = validate_envelope(append.records[0])
    assert event.type == "core.link.changed"
    state = StoryState(story_id=1, domains={"lifecycle": g.stories[1]})
    updated = fold_lifecycle(state, event).domains["lifecycle"]
    assert updated.relationships.defect_evidence.model_dump(mode="json") == REPORT


@pytest.mark.parametrize(
    "override",
    [{"remove": True}, {"other": 5}, {"relation": "blocked-by"}, {"evidence": None}],
)
def test_cannot_route_a_report_as_a_different_link(override):
    with pytest.raises(ValueError):
        LinkRequest.model_validate({**report().model_dump(), **override})


def test_active_and_terminal_defects_cannot_replace_reports():
    g = graph()
    attempts = AttemptState.model_construct(
        story_id=1, current_attempt="x", attempts={"x": NS(closed=False)}
    )
    g.states[1] = StoryState(story_id=1, domains={"attempts": attempts})
    with pytest.raises(GraphConflict):
        link_changes(g, report())
    attempts.attempts["x"].closed = True
    g.stories[1].workflow_state.terminal = True
    with pytest.raises(GraphConflict):
        link_changes(g, report())

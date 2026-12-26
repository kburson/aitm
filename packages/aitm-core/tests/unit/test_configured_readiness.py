"""Readiness is selected by the consumer and checked against current child facts."""

from dataclasses import replace
from json import loads

import pytest

from aitm_core.machine.guards import core_guard
from aitm_core.machine.profile import ProfileUnavailable, load_profile
from aitm_core.models.operations import story_event_path
from tests.unit.test_c28_transitions import context as context
from tests.unit.test_c62 import FIRST, OWNER, POLICY, SECOND, candidate
from tests.unit.test_c71_split import append_events
from tests.unit.test_c90_profile import WORKFLOW, snapshot

GUARD = "core.epic.children-ready"


@pytest.mark.parametrize("checkpoint", ["queued", "selected"])
def test_profile_selects_checkpoint_without_dev(checkpoint):
    raw = WORKFLOW.replace(
        'onExit = ["core.plan.current"]',
        f'onExit = ["{GUARD}"]\nchildReadyState = "{checkpoint}"',
    )
    with pytest.raises(ProfileUnavailable):
        load_profile(snapshot(raw))
    extra = f'[[states]]\nid = "{checkpoint}"\nlabel = "Different label"\n'
    for index in (0, 1):
        pos = (
            raw.index("[[states]]")
            if index == 0
            else raw.index('[[states]]\nid = "review"')
        )
        profile = load_profile(snapshot(raw[:pos] + extra + raw[pos:]))
        assert (
            next(s for s in profile.states if GUARD in s.on_exit).child_ready_state
            == checkpoint
        )
    with pytest.raises(ProfileUnavailable):
        load_profile(snapshot(raw.replace("childReadyState", "unknownSetting")))


def evaluate(call):
    return core_guard(
        call, leaf_hours=4, kind_requirements=None, story_exit_guards=None
    )


@pytest.mark.parametrize(
    "fault",
    [
        "",
        "checkpoint",
        "revision",
        "scope",
        "missing",
        "zero",
        "oversize",
        "absent",
        "empty",
    ],
)
def test_all_children_need_current_scope_and_refinement(fault):
    call, _ = candidate()
    for number, scope in (
        (FIRST, "First deliverable"),
        (SECOND, "Dependent deliverable"),
    ):
        path = story_event_path(number)
        graduation = loads(call.blobs[path].splitlines()[0])["data"]
        change = fault if number == SECOND else ""
        graduation["initial_state"].update(
            state_id="waiting" if change == "checkpoint" else "queued", label="Any"
        )
        if change == "revision":
            graduation["initial_state"]["revision"] = "f" * 64
        rows = [
            ("core.story.graduated", graduation),
            (
                "core.description.set",
                {
                    "title": "Scope",
                    "as": "Owner",
                    "want": "Value",
                    "so_that": "Benefit",
                    "scope": "changed" if change == "scope" else scope,
                    "content_hash": "a" * 64,
                },
            ),
        ]
        if change != "missing":
            rows.append(
                (
                    "core.estimate.set",
                    dict(
                        phase="refine",
                        agent_hours={"zero": 0, "oversize": 5}.get(change, 2),
                        size="S",
                        priority="P1",
                    ),
                )
            )
        call.blobs[path] = append_events(
            b"", OWNER, number, "fixture", rows, policy=POLICY
        )
    if fault == "absent":
        del call.blobs[story_event_path(SECOND)]
    if fault == "empty":
        call = replace(
            call,
            story=call.story.model_copy(
                update={
                    "relationships": call.story.relationships.model_copy(
                        update={"children": ()}
                    )
                }
            ),
        )
    call = replace(
        call,
        identifier=GUARD,
        phase="onExit",
        child_ready_state="queued",
        workflow_id="project",
        workflow_revision="c" * 64,
    )
    result = evaluate(call)
    if fault:
        assert result.status in {"blocked", "unavailable"}
    else:
        assert result.status == "pass", result
        assert {story_event_path(FIRST), story_event_path(SECOND)} <= {
            x.path for x in result.reads
        }


def test_shared_slot_does_not_require_children_for_leaf():
    call, _ = candidate()
    leaf = call.story.model_copy(update={"kind": "story"})
    assert (
        evaluate(
            replace(call, story=leaf, phase="onExit", identifier=GUARD, blobs={})
        ).status
        == "pass"
    )


@pytest.mark.parametrize("checkpoint", ["queued", "triaged"])
def test_exit_dispatch_uses_selected_checkpoint_and_transition(context, checkpoint):
    from json import dumps
    from types import SimpleNamespace as NS

    from aitm_core.ext.registry import load_extensions
    from aitm_core.machine.guards import GuardDecision
    from aitm_core.machine.profile import WorkflowProfile
    from aitm_core.machine.slots import WORKFLOW_BUILTINS
    from aitm_core.machine.transitions import explain
    from tests.unit.test_c91 import document

    raw = document()
    raw["states"][-2]["action"] = []
    raw["edges"].pop(1)
    raw = loads(dumps(raw).replace('"dev"', '"construct"'))
    source = next(state for state in raw["states"] if state["id"] == "plan")
    source.update(childReadyState=checkpoint, onExit=[GUARD, *source["onExit"]])
    raw["states"].insert(0, {"id": checkpoint, "label": "An arbitrary queue"})
    profile = WorkflowProfile.model_validate(raw)
    registry = load_extensions(
        NS(config=NS(extensions=NS(enabled=()))), builtins=WORKFLOW_BUILTINS
    )
    calls = []

    def observe(call):
        calls.append(call)
        return (
            evaluate(call)
            if call.identifier == GUARD
            else GuardDecision("blocked", "unbound")
        )

    request = replace(
        context,
        profile=profile,
        registry=registry,
        contract=replace(context.contract, implementation="construct"),
        guard=observe,
    )
    result = explain(request)
    assert result.target == "construct", result
    (slot,) = [c for c in calls if c.identifier == GUARD]
    assert (slot.child_ready_state, slot.workflow_id, slot.workflow_revision) == (
        checkpoint,
        profile.id,
        profile.source.digest,
    )
    assert next(g for g in result.guards if g.guard == GUARD).ok

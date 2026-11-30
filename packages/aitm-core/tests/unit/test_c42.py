"""Closeout retains exact authored facts without fabricating a measured duration."""

import pytest

from aitm_core.models.lifecycle import SigningAgent, WorkflowObservation
from aitm_core.outcomes import CloseOutcomeInput, build_close_outcome
from aitm_core.signoff import RetroInput


def test_close_outcome_keeps_missing_engagement_unknown():
    destination = WorkflowObservation(
        workflow_id="project",
        revision="c" * 64,
        state_id="closed",
        label="Done",
        terminal=True,
    )
    outcome = build_close_outcome(
        CloseOutcomeInput(destination, "delivered", None, False, ("proof:exact",))
    )
    assert outcome.actual_agent_hours is None
    assert outcome.qualification == "unknown"
    assert outcome.proof_refs == ("proof:exact",)


@pytest.mark.parametrize(
    "path",
    [
        ".aitm/stories/000/17/retro/wrong.md",
        ".aitm/stories/000/16/plan/incorrect.md",
        "../retro.md",
    ],
)
def test_closeout_refuses_a_retrospective_outside_the_story(path):
    with pytest.raises(ValueError):
        RetroInput(
            story=16,
            path=path,
            content=b"# Retrospective\n\nLesson.\n",
            confidence=4,
            by=SigningAgent(kind="agent", session="writer"),
        )


@pytest.mark.parametrize(
    ("mode", "explicit", "expected"),
    [
        ("enforce", False, None),
        ("enforce", True, None),
        ("advisory", False, None),
        ("advisory", True, "unverified"),
    ],
)
def test_missing_delivery_needs_explicit_advisory_disposition(mode, explicit, expected):
    from aitm_core.evidence import CloseEvidence, EvidenceRequirement
    from aitm_core.signoff import _disposition

    assert (
        _disposition(
            CloseEvidence(requirement=EvidenceRequirement.DELIVERY), mode, explicit
        )
        == expected
    )

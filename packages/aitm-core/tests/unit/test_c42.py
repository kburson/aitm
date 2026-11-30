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


def test_existing_close_receipt_without_action_intents_keeps_its_bytes():
    import rfc8785

    from aitm_core.signoff import CloseReceipt

    original = rfc8785.dumps(
        {
            "schema": "aitm.close-receipt/v1",
            "operation": "closeout-before-actions",
            "story": 16,
            "attempt": "attempt-16",
            "generation": 1,
            "policy": "a" * 64,
            "workflow": {
                "workflow_id": "project",
                "revision": "c" * 64,
                "state_id": "closed",
                "label": "Done",
                "terminal": True,
                "capability": None,
            },
            "disposition": "delivered",
            "retro": ".aitm/stories/000/16/retro/signed.md",
            "retro_digest": "b" * 64,
            "confidence": 4,
            "author": {
                "kind": "agent",
                "session": "writer",
                "harness": None,
                "on_behalf_of": None,
            },
            "delivery_digest": "d" * 64,
            "proof_refs": ["proof:original"],
            "expansion_origin": None,
        }
    )
    restored = CloseReceipt.model_validate_json(original)
    assert restored.pending_actions == ()
    assert restored.content == original

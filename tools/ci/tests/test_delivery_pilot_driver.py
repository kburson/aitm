from types import SimpleNamespace

import pytest

from delivery_pilot import pilot_claim, pilot_sender
from delivery_pilot_evidence import WORKFLOW_PATH
from verify_pr import Hold


def scope(path=WORKFLOW_PATH):
    return SimpleNamespace(
        repository_id=123,
        workflow_id=456,
        workflow_path=path,
        ref="refs/heads/pilot",
        commit="a" * 40,
        tree="b" * 40,
        workflow_blob="c" * 40,
        workflow_sha256="d" * 64,
        actor_id=789,
    )


def test_driver_checks_exact_ref_at_effect_boundary_and_sends_pinned_inputs(
    monkeypatch,
):
    from unittest.mock import Mock

    github = Mock()
    selected = scope()
    calls = []

    def validate(reader, claim):
        assert reader is github
        calls.append(("verify", claim))

    github._client.return_value.dispatch_delivery_workflow.side_effect = (
        lambda workflow, ref, value, **inputs: (
            calls.append(("send", workflow, ref, value, inputs)) or 12
        )
    )
    monkeypatch.setattr("delivery_pilot.validate_pilot_ref", validate)
    assert pilot_sender(github)(selected, "e" * 64) == 12
    assert calls == [
        ("verify", pilot_claim(selected)),
        (
            "send",
            456,
            "pilot",
            "e" * 64,
            {"candidate_commit": "a" * 40, "candidate_tree": "b" * 40},
        ),
    ]
    with pytest.raises(Hold, match="workflow"):
        pilot_claim(scope(".github/workflows/other.yml"))

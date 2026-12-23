"""Planning risk belongs to one user, store and provider."""

import pytest

from aitm_core.models.config import EnforcementConfig
from aitm_core.providers.githost import ProtectionRules, ProtectResult, RemoteRef
from aitm_core.store.refs import RefIdentity

TIP = "a" * 40
TARGET = RemoteRef(
    repository="owner/project", ref=RefIdentity("refs/heads/planning"), remote="origin"
)
GAP = dict(
    provider="other",
    host="git.example",
    actor="7",
    repository_id="1",
    visibility="private",
    missing=("deletion", "non_fast_forward", "required_linear_history"),
    reason="plan",
    tip=TIP,
    authorized=True,
    remaining_verified=True,
)


def observed(**changes):
    return ProtectResult(
        target=TARGET,
        rules=ProtectionRules(),
        status="unsupported",
        limitation=GAP | changes,
        instructions=("Provider guidance",),
    )


def test_required_by_default():
    assert EnforcementConfig(mode="enforce").planning_protection == "required"
    with pytest.raises(ValueError):
        EnforcementConfig(mode="enforce", planning_protection="ignore")
    assert EnforcementConfig(
        mode="enforce", planning_protection="allow_acknowledgement"
    )


def test_only_positive_evidence_is_eligible():
    assert observed().limitation.actor == "7"
    for change in [
        dict(authorized=False),
        dict(remaining_verified=False),
        dict(missing=()),
        dict(missing=("deletion", "deletion")),
        dict(missing=("unknown",)),
        dict(actor=""),
    ]:
        with pytest.raises(ValueError):
            observed(**change)
    for status in ["manual", "pending", "already-protected"]:
        with pytest.raises(ValueError):
            ProtectResult(
                target=TARGET,
                rules=ProtectionRules(),
                status=status,
                limitation=GAP,
                evidence=("proof",),
                instructions=("verify",),
            )

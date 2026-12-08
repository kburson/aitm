"""Keep installation readiness facets independent and pin protection evidence."""

from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from aitm_core.models.common import LocalOutcome
from aitm_core.providers.githost import ProtectionRules, ProtectResult, RemoteRef
from aitm_core.services import ServicePorts
from aitm_core.setup import doctor
from aitm_core.store.gate import RefIdentity


@pytest.fixture
def installation():
    reads = Mock(return_value={".gitignore": b"/.aitm/\n.aitm/\n"})
    repo = SimpleNamespace(
        root=Path("/checkout"),
        _run=lambda *_: SimpleNamespace(stdout=b"refs/heads/other"),
        read_blobs=reads,
    )
    store = SimpleNamespace(
        planning_ref="refs/heads/planning",
        planning_remote="origin",
        code_default_ref="refs/heads/trunk",
    )
    return SimpleNamespace(
        repository=repo, store=store, planning_repository="owner/repo"
    )


def test_doctor_preserves_independent_pending_facets_when_planning_history_is_absent(
    installation, monkeypatch
):
    refusal = SimpleNamespace(
        outcome=LocalOutcome.UNAVAILABLE,
        evidence=("No cached policy",),
        views=SimpleNamespace(
            planning=SimpleNamespace(observed_commit=None), shared=None
        ),
        policy=None,
    )
    monkeypatch.setattr(doctor, "preflight_policy", lambda _, cached: refusal)
    monkeypatch.setattr(
        doctor,
        "_diagnose_protection",
        lambda _: (("Protection needs confirmation",), True),
    )
    monkeypatch.setattr(doctor, "_worktrees", lambda *_: ())
    monkeypatch.setattr(
        doctor,
        "inspect_hooks",
        lambda _: SimpleNamespace(
            installed=doctor.NAMES, chained=("pre-push",), path=".git/hooks"
        ),
    )
    lane_probe = Mock(return_value=("Injected qualified lane",))
    result = doctor.doctor(
        installation, ServicePorts(lane_selection=SimpleNamespace(probe=lane_probe))
    )
    assert result.pending == (
        "policy",
        "local-integrity",
        "publication",
        "protection",
        "ignore",
    )
    assert "Local planning history is unavailable." in result.evidence
    assert "Chained existing pre-push hook." in result.evidence
    assert result.evidence[-1] == "Injected qualified lane"
    lane_probe.assert_called_once_with(installation)
    installation.repository.read_blobs.assert_not_called()


def test_doctor_reads_ignore_at_the_pinned_policy_tree_when_checkout_differs(
    installation, monkeypatch
):
    policy = SimpleNamespace(tree="policy-pin")
    preflight = SimpleNamespace(
        outcome=LocalOutcome.COMPLETED,
        evidence=(),
        policy=policy,
        views=SimpleNamespace(
            planning=SimpleNamespace(observed_commit="planning-pin"),
            shared=SimpleNamespace(fences_shared=False),
        ),
    )
    monkeypatch.setattr(doctor, "preflight_policy", lambda _, cached: preflight)
    monkeypatch.setattr(
        doctor,
        "validate_history",
        lambda *_args, **_kw: SimpleNamespace(
            outcome=LocalOutcome.CONFLICT, reason="stale"
        ),
    )
    monkeypatch.setattr(doctor, "_diagnose_protection", lambda _: ((), False))
    monkeypatch.setattr(doctor, "_worktrees", lambda *_: ())
    monkeypatch.setattr(
        doctor,
        "inspect_hooks",
        lambda _: SimpleNamespace(
            installed=doctor.NAMES, chained=(), path=".git/hooks"
        ),
    )
    report = doctor.doctor(installation)
    installation.repository.read_blobs.assert_called_once_with(
        "policy-pin", (".gitignore",)
    )
    assert report.pending == ("local-integrity", "lane-probe")
    assert (
        "The unanchored .aitm/ entry also hides nested fixture paths."
        in report.evidence
    )


def test_protection_receipt_cannot_satisfy_another_literal_target(
    installation, monkeypatch
):
    wrong = ProtectResult(
        status="applied",
        target=RemoteRef(
            repository="owner/repo",
            ref=RefIdentity("refs/heads/other"),
            remote="origin",
        ),
        rules=ProtectionRules(),
        evidence=("fixture:other-ref",),
    )
    save = Mock()
    monkeypatch.setattr(doctor, "_atomic_write", save)
    with pytest.raises(ValueError, match="evidence for another request"):
        doctor.retain_protection(installation, wrong)
    save.assert_not_called()
    monkeypatch.setattr(
        doctor, "_protection_receipt", lambda *_: Path("/virtual/proof.json")
    )
    monkeypatch.setattr(
        doctor,
        "STATE_FILESYSTEM",
        SimpleNamespace(read=lambda _: wrong.model_dump_json().encode()),
    )
    evidence, uncertain = doctor._diagnose_protection(installation)
    assert uncertain
    assert "manual confirmation" in evidence[0]

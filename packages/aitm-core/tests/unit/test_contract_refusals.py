"""Fail closed at the typed boundaries for planning and evidence."""

from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

import pytest

from aitm_core import context
from aitm_core.cli import bind, expand, pivot, test_prepare, trips
from aitm_core.ext.api import CapabilitySlot, DirectiveRegistration
from aitm_core.models.attempts import BindingPurpose, ClockChanged, SourceSnapshot
from aitm_core.models.common import LocalOutcome
from aitm_core.models.evidence import (
    ExpansionCustody,
    ImplementationSession,
    SessionStarted,
)
from aitm_core.models.source_review import ReviewBundleFile


@pytest.mark.parametrize("path", ["C:relative.md", "review/line\nbreak.md"])
def test_review_bundle_refuses_paths_with_drive_or_control_characters(path):
    with pytest.raises(ValueError, match="portable bundle path"):
        ReviewBundleFile(path=path, digest="0" * 64)


def test_clock_boundary_refuses_an_offset_even_when_the_instant_is_known():
    local_with_offset = datetime(2026, 11, 27, tzinfo=timezone(timedelta(hours=1)))
    with pytest.raises(ValueError, match="requires UTC"):
        ClockChanged.model_validate(
            {
                "attempt": "a1",
                "generation": 1,
                "cause_event_id": "event-1",
                "from": None,
                "to": "active",
                "observed_at": local_with_offset,
                "used_millis": 0,
            }
        )


def test_session_admission_binds_implementation_details_to_its_head():
    implementation = ImplementationSession(
        authority_store="planning",
        source=SourceSnapshot(commit="1" * 40, tree="2" * 40),
    )
    with pytest.raises(ValueError, match="authority disagrees"):
        SessionStarted(
            session="session",
            generation=1,
            attempt="a1",
            purpose=BindingPurpose.IMPLEMENTATION,
            binding="binding",
            worktree="worktree",
            branch="story-42",
            head="3" * 40,
            allowed_paths=(),
            implementation=implementation,
        )


def test_provider_claim_absence_requires_the_claim_it_resolves():
    with pytest.raises(ValueError, match="custody"):
        ExpansionCustody(
            attempt="a1",
            generation=1,
            reservation="reservation",
            semantic_key="0" * 64,
            disposition="no-child",
            authority="provider-claim",
            verified_at="1" * 40,
            absence="missing",
            proof_refs=("provider-proof",),
        )


def test_extension_capability_requires_unique_placement():
    with pytest.raises(ValueError, match="duplicate capability placement"):
        CapabilitySlot(
            id="extension.guard",
            version=1,
            kind="guard",
            placements=("onEnter", "onEnter"),
        )


def test_extension_directive_refuses_a_non_markdown_source():
    slot = CapabilitySlot(
        id="extension.directive", version=1, kind="directive", placements=("action",)
    )
    with pytest.raises(ValueError, match="Markdown"):
        DirectiveRegistration(slot=slot, markdown="guide.txt")


def test_discussion_refuses_non_positive_story_before_query(monkeypatch):
    def unexpected_query(*_):
        pytest.fail("a non-positive story reached the index")

    monkeypatch.setattr(context, "query", unexpected_query)
    with pytest.raises(ValueError, match="positive story ID"):
        context.discuss(0, None)


def test_discussion_reports_story_absent_from_the_supplied_snapshot(monkeypatch):
    snapshot = object()

    def absent(view, query):
        assert view is snapshot and query.story == 42
        return SimpleNamespace(rows=())

    monkeypatch.setattr(context, "query", absent)
    with pytest.raises(ValueError, match="absent from the pinned"):
        context.discuss(42, snapshot)


def test_pivot_exposes_the_attempt_control_handler():
    assert pivot.handle is trips.handle


def test_bind_refuses_incomplete_coordinates_before_discovery(monkeypatch):
    def unexpected_installation(_):
        pytest.fail("invalid coordinates reached installation discovery")

    monkeypatch.setattr(bind, "Repository", lambda *_: object())
    monkeypatch.setattr(bind, "_active_installation", unexpected_installation)
    result = bind.handle(
        ("bind",), ("42", "--session", "operator", "--commit", "1" * 40)
    )
    assert result.local == LocalOutcome.INTEGRITY_ERROR
    assert result.evidence == ("Provide complete source or recovery coordinates.",)


def test_bind_refuses_comparable_session_claim_without_implementation(monkeypatch):
    monkeypatch.setattr(bind, "Repository", lambda *_: object())
    monkeypatch.setattr(bind, "_active_installation", lambda _: (object(), None))
    result = bind.handle(
        ("bind",), ("42", "--session", "operator", "--session-provider", "provider")
    )
    assert result.local == LocalOutcome.INTEGRITY_ERROR
    assert "require implementation" in result.evidence[0]


def test_bind_reports_missing_authority_lookup_without_opening_a_workspace(monkeypatch):
    monkeypatch.setattr(bind, "Repository", lambda *_: object())
    monkeypatch.setattr(bind, "_active_installation", lambda _: (object(), None))
    result = bind.handle(
        ("bind",), ("42", "--session", "operator", "--evidence", "--authority", "grant")
    )
    assert result.local == LocalOutcome.UNAVAILABLE
    assert result.evidence == ("Evidence authority lookup is unavailable.",)


def test_expand_reports_unavailable_when_installation_cannot_be_opened(monkeypatch):
    def missing(_):
        raise OSError("installation unreadable")

    monkeypatch.setattr(expand, "Repository", lambda *_: object())
    monkeypatch.setattr(expand, "_active_installation", missing)
    args = (
        "42",
        "--kind",
        "story",
        "--draft",
        "draft",
        "--reason",
        "scope",
        "--binding",
        "bind",
        "--generation",
        "1",
        "--session",
        "session",
    )
    result = expand.handle(("expand",), args)
    assert result.local == LocalOutcome.UNAVAILABLE
    assert result.evidence == ("installation unreadable",)
    refused = expand.handle(("expand",), (*args[:-3], "bad", *args[-2:]))
    assert refused.local == LocalOutcome.REFUSED
    assert "invalid int value" in refused.evidence[0]


def test_prepare_uses_cached_policy_and_reports_exact_retry_if_policy_unavailable(
    monkeypatch,
):
    installation = object()
    monkeypatch.setattr(test_prepare, "Repository", lambda *_: object())
    monkeypatch.setattr(
        test_prepare, "_active_installation", lambda _: (installation, None)
    )

    def preflight(selected, *, cached):
        assert selected is installation and cached
        return SimpleNamespace(
            outcome=LocalOutcome.UNAVAILABLE,
            policy=None,
            evidence=("No cached policy",),
        )

    monkeypatch.setattr(test_prepare, "preflight_policy", preflight)
    args = ("42", "--binding", "bind", "--generation", "1", "--session", "session")
    result = test_prepare.handle(("test", "prepare"), args)
    assert result.local == LocalOutcome.UNAVAILABLE
    assert result.evidence == (
        "No cached policy",
        "Retry with `aitm test prepare 42 --binding bind --generation 1 --session session` after preparation is available.",
    )


def test_expand_requires_a_current_holder_for_an_expansion(monkeypatch):
    from contextlib import nullcontext

    workspace = SimpleNamespace(
        lock=nullcontext,
        require=lambda *_: SimpleNamespace(purpose=BindingPurpose.EVIDENCE),
    )
    monkeypatch.setattr(expand, "Repository", lambda *_: object())
    monkeypatch.setattr(expand, "_active_installation", lambda _: (object(), None))
    monkeypatch.setattr(expand, "Workspace", lambda _: workspace)
    result = expand.handle(
        ("expand",),
        (
            "42",
            "--kind",
            "defect",
            "--draft",
            "draft",
            "--reason",
            "scope",
            "--binding",
            "bind",
            "--generation",
            "1",
            "--session",
            "session",
        ),
    )
    assert result.local == LocalOutcome.CONFLICT
    assert result.evidence == ("Expansion requires the current implementation holder.",)

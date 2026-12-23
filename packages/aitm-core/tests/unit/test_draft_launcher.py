"""Root graduation authority is opt-in and limited to its command pair."""

import sys
from types import SimpleNamespace as NS
from unittest.mock import Mock

import pytest

from aitm_core.cli import app, stories


@pytest.mark.parametrize("argv", [["--draft", "d"], ["resume", "key"]])
def test_main_limits_grant_to_one_call(monkeypatch, argv):
    seen = []

    def handle(path, args, **options):
        seen.append((path, args, options.get("draft_issuer")))
        return stories._unavailable("held")

    monkeypatch.setattr(stories, "handle", handle)
    monkeypatch.setattr(sys, "argv", ["aitm", "graduate", *argv])
    grant = object()
    assert app.main(draft_issuer=grant) != 0
    assert app.main() != 0
    assert seen == [
        (
            ("graduate", "resume") if argv[0] == "resume" else ("graduate",),
            tuple(argv[1:] if argv[0] == "resume" else argv),
            g,
        )
        for g in (grant, None)
    ]


def test_denied_intent_never_reserves(monkeypatch):
    install = NS(
        issuer=NS(backlog="github"),
        code_repository="example/repo",
        code_remote_ref="refs/heads/trunk",
    )
    service = Mock()
    monkeypatch.setattr(stories, "Repository", Mock())
    monkeypatch.setattr(stories, "_active_installation", lambda repo: (install, None))
    monkeypatch.setattr(stories, "GraduationService", lambda *args, **kw: service)
    authority = Mock()
    monkeypatch.setattr(stories, "IdentityAuthority", authority)
    grant = Mock()
    grant.allows.return_value = False
    result = stories.handle(("graduate",), ("--draft", "d"), draft_issuer=grant)
    assert result.local == "unavailable"
    grant.allows.assert_called_once_with(service.prepare_draft.return_value)
    authority.assert_not_called()


def test_expired_resume_stops_before_finalization(monkeypatch):
    service = Mock()
    service.installation.repository.read_blobs.return_value = {"path": b"retained"}
    monkeypatch.setattr(
        stories, "_entries", lambda *_: [".aitm/identity/key/reservation.json"]
    )
    record = Mock()
    intent = record.model_validate_json.return_value.reservation.intent
    intent.operation_id = "op"
    monkeypatch.setattr(stories, "ReservationRecord", record)
    finalize = Mock()
    monkeypatch.setattr(stories, "_external", finalize)
    authorize = Mock(return_value=False)
    result = stories.resume_external(service, Mock(), "op", authorize=authorize)
    authorize.assert_called_once_with(intent)
    assert result.local == "unavailable"
    finalize.assert_not_called()

"""Evidence custody binds only its installed, published recovery subject."""

from unittest.mock import Mock

from aitm_core.cli import evidence
from aitm_core.models.common import CommandResult, LocalOutcome


def test_installed_reopen_dispatches_exact_attributable_request(monkeypatch):
    installation = object()
    result = CommandResult(
        operation_id="retained-operation", local=LocalOutcome.COMPLETED
    )
    opener = Mock(return_value=result)
    monkeypatch.setattr(evidence, "Repository", Mock())
    monkeypatch.setattr(
        evidence, "_active_installation", lambda _: (installation, None)
    )
    monkeypatch.setattr(evidence, "reopen_evidence", opener, raising=False)

    command = evidence.handle(
        ("reopen",),
        ("17", "--for", "evidence", "--reason", "Restore proof", "--session", "author"),
    )

    assert command == result
    opener.assert_called_once_with(
        installation, story=17, reason="Restore proof", session="author", ports=None
    )


def test_installed_bind_dispatches_only_derived_evidence_subject(monkeypatch):
    from aitm_core.cli import bind

    installation = object()
    result = CommandResult(
        operation_id="retained-consumption", local=LocalOutcome.COMPLETED
    )
    consumer = Mock(return_value=result)
    monkeypatch.setattr(bind, "Repository", Mock())
    monkeypatch.setattr(bind, "_active_installation", lambda _: (installation, None))
    monkeypatch.setattr(bind, "bind_evidence", consumer, raising=False)

    command = bind.handle(
        ("bind",),
        ("17", "--evidence", "--authority", "authority", "--session", "author"),
    )

    assert command == result
    consumer.assert_called_once_with(
        installation, story=17, identity="authority", session="author"
    )
    blocked = bind.handle(
        ("bind",),
        (
            "17",
            "--evidence",
            "--authority",
            "authority",
            "--session",
            "author",
            "--branch",
            "refs/heads/forged",
        ),
    )
    assert blocked.local != LocalOutcome.COMPLETED
    assert consumer.call_count == 1

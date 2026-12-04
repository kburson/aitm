"""Check the installed command contract at the selected anchor filesystem."""

from types import SimpleNamespace
from unittest.mock import Mock, call

import pytest

from aitm_core.cli import deliver, describe, drafts, planning, read, review_turns
from aitm_core.models.common import LocalOutcome
from aitm_core.store.state_filesystem import STATE_FILESYSTEM


@pytest.mark.parametrize(
    ("handle", "route", "arguments"),
    [
        pytest.param(
            describe.handle,
            ("describe",),
            (
                "16",
                "--title",
                "Fixture",
                "--as",
                "maintainer",
                "--want",
                "an outcome",
                "--so-that",
                "the user can act",
                "--scope-file",
                "{scope}",
            ),
            id="describe",
        ),
        pytest.param(drafts.handle, ("draft", "list"), (), id="draft"),
        pytest.param(planning.handle, ("planning", "validate"), (), id="planning"),
        pytest.param(read.handle, ("read", "show"), ("16",), id="read"),
        pytest.param(
            review_turns.handle,
            ("review", "open"),
            ("--story", "16", "--doc", "description.md", "--level", "sar"),
            id="review",
        ),
    ],
)
def test_explicit_missing_anchor_preserves_selected_read_error(
    handle, route, arguments, tmp_path, monkeypatch
):
    scope = tmp_path / "scope.md"
    anchor = tmp_path / "missing.json"
    detail = "The selected store anchor is unavailable."

    def read_selected(path):
        if path == scope:
            return b"The scope covers the requested story.\r\n"
        raise FileNotFoundError(detail)

    reader = Mock(side_effect=read_selected)
    monkeypatch.setattr(STATE_FILESYSTEM, "read", reader)
    argv = tuple(str(scope) if item == "{scope}" else item for item in arguments)

    result = handle(route, (*argv, "--anchor", str(anchor)))

    expected = [call(scope), call(anchor)] if route == ("describe",) else [call(anchor)]
    assert reader.call_args_list == expected
    assert result.local == LocalOutcome.UNAVAILABLE
    assert result.evidence == (detail,)
    if route == ("describe",):
        reader.reset_mock()
        reader.side_effect = None
        reader.return_value = b"\xff"
        malformed = handle(route, (*argv, "--anchor", str(anchor)))
        assert malformed.local == LocalOutcome.INTEGRITY_ERROR
        reader.assert_called_once_with(scope)


def test_delivery_cli_routes_exact_bytes_for_managed_and_reconcile_intents(
    monkeypatch, tmp_path
):
    path = tmp_path / "intent.json"
    payload = '{"evidence":"café"}\r\n'.encode("utf-8")
    reader = Mock(return_value=payload)
    authority = object()
    intent = SimpleNamespace(content=payload, operation="fixture")
    parse = Mock(return_value=intent)
    status = SimpleNamespace(status="refused", planning=None, reason=None, proof=None)
    managed, reconcile = Mock(return_value=status), Mock(return_value=status)
    filesystem = SimpleNamespace(read=reader)
    monkeypatch.setattr(deliver, "STATE_FILESYSTEM", filesystem)
    monkeypatch.setattr(deliver, "Repository", Mock())
    monkeypatch.setattr(
        deliver, "_active_installation", Mock(return_value=(None, None))
    )
    monkeypatch.setattr(deliver, "Workspace", Mock())
    monkeypatch.setattr(deliver, "ReviewAuthority", Mock(return_value=authority))
    monkeypatch.setattr(
        deliver, "DeliveryIntent", SimpleNamespace(model_validate_json=parse)
    )
    monkeypatch.setattr(deliver, "execute_delivery", managed)
    monkeypatch.setattr(deliver, "reconcile_delivery", reconcile)
    base = (
        "--story",
        "12",
        "--binding",
        "binding",
        "--generation",
        "1",
        "--session",
        "session",
    )

    for mode, action in (
        ("--managed-intent", managed),
        ("--reconcile-intent", reconcile),
    ):
        reader.reset_mock()
        parse.reset_mock()
        result = deliver.handle(("deliver",), (*base, mode, str(path)))
        assert (
            result.operation_id == intent.operation
            and result.local == LocalOutcome.REFUSED
        )
        reader.assert_called_once_with(path)
        parse.assert_called_once_with(payload)
        action.assert_called_once_with(authority, intent)

    reader.reset_mock()
    parse.reset_mock()
    refused = deliver.handle(
        ("deliver",), (*base, "--managed-intent", str(path), "--review", "duplicate")
    )
    assert "supplies its own exact review" in refused.evidence[0]
    reader.assert_not_called()
    parse.assert_not_called()
    reader.side_effect = PermissionError("fixture intent unavailable")
    unavailable = deliver.handle(("deliver",), (*base, "--reconcile-intent", str(path)))
    assert unavailable.local == LocalOutcome.UNAVAILABLE
    assert unavailable.evidence == ("fixture intent unavailable",)
    parse.assert_not_called()

    reader.side_effect = None
    parse.return_value = SimpleNamespace(content=payload.rstrip(), operation="fixture")
    noncanonical = deliver.handle(("deliver",), (*base, "--managed-intent", str(path)))
    assert noncanonical.local == LocalOutcome.REFUSED
    assert noncanonical.evidence == (
        "Managed intent bytes must be in their canonical retained form.",
    )
    managed.assert_called_once_with(authority, intent)
    reconcile.assert_called_once_with(authority, intent)

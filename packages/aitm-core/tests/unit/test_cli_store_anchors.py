"""Check the installed command contract at the selected anchor filesystem."""

from unittest.mock import Mock

import pytest

from aitm_core.cli import describe, drafts, planning, read, review_turns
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
    scope.write_text("The scope covers the requested story.", encoding="utf-8")
    anchor = tmp_path / "missing.json"
    detail = "The selected store anchor is unavailable."
    reader = Mock(side_effect=FileNotFoundError(detail))
    monkeypatch.setattr(STATE_FILESYSTEM, "read", reader)
    argv = tuple(str(scope) if item == "{scope}" else item for item in arguments)

    result = handle(route, (*argv, "--anchor", str(anchor)))

    reader.assert_called_once_with(anchor)
    assert result.local == LocalOutcome.UNAVAILABLE
    assert result.evidence == (detail,)

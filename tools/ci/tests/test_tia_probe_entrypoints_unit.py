"""Verify exact PR inputs and module invocation with isolated CLI collaborators."""

import json
import runpy
import sys
from contextlib import nullcontext
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from tools.ci.tia import probe


def test_module_entrypoint_fails_closed_on_incomplete_cli_arguments(
    monkeypatch, capsys
):
    monkeypatch.setattr(sys, "argv", ["probe", "--input", "head"])
    monkeypatch.delitem(sys.modules, probe.__name__)

    with pytest.raises(SystemExit) as result:
        runpy.run_module(probe.__name__, run_name="__main__")

    assert result.value.code == 2
    receipt = json.loads(capsys.readouterr().out)
    assert receipt["plan"]["mode"] == "unavailable"
    assert receipt["plan"]["selected"] == []
    assert "invalid-arguments" in receipt["plan"]["reasons"][0]


def test_accepts_complete_pr_coordinates_and_rechecks_both_resolved_digests(
    monkeypatch, capsys
):
    checkout = Path("/checkout")
    private = Path("/private")
    before, after = SimpleNamespace(digest="before"), SimpleNamespace(digest="after")
    resolve = Mock(return_value=(before, after))
    plan = Mock(return_value=({"mode": "selected", "selected": ["c17"]}, None))
    recheck = Mock()
    monkeypatch.setattr(Path, "resolve", lambda self, *, strict: self)
    monkeypatch.setattr(probe, "resolve", resolve)
    monkeypatch.setattr(
        probe, "_scratch_workspace", Mock(return_value=nullcontext(private))
    )
    monkeypatch.setattr(probe, "_capabilities", Mock())
    monkeypatch.setattr(probe, "_plan", plan)
    monkeypatch.setattr(probe, "_recheck", recheck)
    parent, head, tested, tree = ("0" * 40, "1" * 40, "2" * 40, "3" * 40)

    assert (
        probe.main(
            [
                "--repo",
                str(checkout),
                "--input",
                "pr",
                "--parent",
                parent,
                "--pr-head",
                head,
                "--tested-commit",
                tested,
                "--tested-tree",
                tree,
            ]
        )
        == 0
    )

    request = probe.ProbeRequest("local/checkout", "pr", parent, head, tested, tree)
    resolve.assert_called_once_with(checkout, request)
    plan.assert_called_once_with(before, after, private, inspected_checkout=checkout)
    recheck.assert_called_once_with(checkout, request, ("before", "after"))
    assert json.loads(capsys.readouterr().out)["plan"]["selected"] == ["c17"]

"""Exercise review command input selection with fake workflow ports."""

from types import SimpleNamespace

import pytest

from aitm_core.cli import review_turns
from aitm_core.models.common import CommandResult, LocalOutcome
from aitm_core.store.state_filesystem import STATE_FILESYSTEM


@pytest.mark.parametrize("case", ["open", "turn", "escaped-open"])
def test_review_reads_selected_input_after_path_checks(case, tmp_path, monkeypatch):
    checkout = tmp_path / "checkout"
    checkout.mkdir()
    inside = checkout / "actual.md"
    outside = tmp_path / "external.md"
    for path in (inside, outside):
        path.write_bytes(b"ambient bytes")
    alias = checkout / "alias.md"
    alias.symlink_to(outside if case == "escaped-open" else inside)
    anchor = tmp_path / "anchor.json"
    selected_path = outside if case == "turn" else inside
    expected = b"selected review bytes\x00"
    seen = []

    def read(path):
        seen.append(path)
        if path == anchor:
            return b"fake anchor"
        assert path == selected_path
        return expected

    monkeypatch.setattr(STATE_FILESYSTEM, "read", read)
    monkeypatch.setattr(
        review_turns,
        "StoreAnchor",
        SimpleNamespace(
            model_validate_json=lambda raw: SimpleNamespace(
                planning_ref="refs/heads/planning"
            ),
        ),
    )
    monkeypatch.setattr(
        review_turns, "Repository", lambda root, ref: SimpleNamespace(root=root)
    )
    monkeypatch.setattr(review_turns, "load_installation", lambda *_: None)
    monkeypatch.setattr(
        review_turns,
        "preflight_policy",
        lambda _: SimpleNamespace(
            outcome=LocalOutcome.COMPLETED,
            views=SimpleNamespace(planning=SimpleNamespace(observed_commit="current")),
            policy=SimpleNamespace(source=SimpleNamespace(digest="policy")),
        ),
    )
    monkeypatch.setattr(
        review_turns,
        "backend",
        lambda *_: SimpleNamespace(read_tree=lambda _: "snapshot"),
    )
    record = "review-16-0123456789abcdef01234567"
    level = SimpleNamespace(record_id=record)

    def accepted(raw):
        assert raw == expected
        return SimpleNamespace(
            reason=None,
            command=CommandResult(operation_id="fixture", local=LocalOutcome.COMPLETED),
        )

    def open_review(request):
        return SimpleNamespace(record_id=record, result=accepted(request.document))

    monkeypatch.setattr(review_turns, "open_review", open_review)
    monkeypatch.setattr(review_turns, "load_level", lambda *_: level)
    monkeypatch.setattr(review_turns, "record_turn", lambda _, raw: accepted(raw))

    common = ("--anchor", str(anchor), "--repository", str(checkout))
    if case == "turn":
        reply = review_turns.handle(
            ("review", "turn"),
            (*common, "--record", record, "--response", str(outside)),
        )
    else:
        reply = review_turns.handle(
            ("review", "open"),
            (*common, "--story", "16", "--doc", alias.name, "--level", "sar"),
        )

    if case == "escaped-open":
        assert reply.local == LocalOutcome.INTEGRITY_ERROR
        assert seen == [anchor]
    else:
        assert reply.local == LocalOutcome.COMPLETED
        assert seen == [anchor, selected_path]

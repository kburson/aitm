from pathlib import Path

import pytest
import qualified as q


def test_historical(tmp_path):
    source = q.adopted(Path("epic-fresh"), 181)
    assert source.rows[181].actual.milliseconds == 10605711
    assert source.rows[181].actual.coverage == "partial"
    assert (
        q.adopted(Path("story-fresh"), 111)
        .rows[111]
        .implementation_elapsed.milliseconds
        == 774000
    )
    assert source.alias(".aitm/drafts/2026-11/20261108-1310-core") == 2
    with pytest.raises(ValueError):
        source.alias("unverified")
    q.exercise_publication(source, tmp_path)


def test_native():
    assert q.native(Path("reader"))["483"]["actual"] == [2797033, "partial"]


def test_controls():
    assert q.controls()


def test_draft_and_usage():
    assert q.draft_and_usage(q.adopted(Path("epic-fresh"), 181)) == 1200000

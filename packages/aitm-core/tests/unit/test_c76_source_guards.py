"""Qualify the exact, canonical story marker on a Git commit subject."""

import pytest

from aitm_core.machine import source_guards


@pytest.mark.parametrize(
    ("subject", "matches"),
    [
        (b"[#16] Implement", True),
        (b"[#16] \xe2\x9c\x93", True),
        (b"[#16]Implement", False),
        (b"[#16]\tImplement", False),
        (b" [#16] Implement", False),
        (b"Fix [#16] Implement", False),
        (b"[#160] Implement", False),
        (b"[#016] Implement", False),
        (b"[#0] Implement", False),
        (b"[#-16] Implement", False),
        (b"[#sixteen] Implement", False),
        (b"Implement\n\n[#16] Tagged body", False),
        (b"[#16]", False),
    ],
)
def test_only_an_exact_subject_prefix_identifies_the_story(subject, matches):
    assert source_guards._has_story_subject(subject, 16) is matches

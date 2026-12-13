from collections.abc import Mapping

import pytest

from aitm_core.migration.kinds import map_legacy_kind
from aitm_core.models.lifecycle import StoryKind
from aitm_core.models.migration_kind import (
    KindProvenance,
    ResolvedKind,
    UnresolvedKind,
)


@pytest.mark.parametrize(
    ("story", "kind"),
    [(1, "epic"), (2, "epic"), (78, "story"), (99, "defect"), (100, "spike")],
)
def test_legacy_kind_mapping(story: int, kind: StoryKind) -> None:
    provenance = KindProvenance(
        header_path=f".aitm/stories/{story // 100:03d}/{story}/story.md",
        raw_digest="a" * 64,
    )

    assert map_legacy_kind({"id": story, "kind": kind}, (), provenance) == ResolvedKind(
        kind=kind, provenance=provenance, basis="header-backfill"
    )


def test_matching_historical_kind_keeps_authority() -> None:
    provenance = KindProvenance(header_path="story.md", raw_digest="b" * 64)

    assert map_legacy_kind(
        {"kind": "epic"}, ("epic", "epic"), provenance
    ) == ResolvedKind(kind="epic", provenance=provenance, basis="historical-fact")


@pytest.mark.parametrize(
    ("header", "facts", "reason"),
    [
        ({}, (), "missing"),
        ({}, ("epic",), "missing"),
        ({"kind": "feature"}, (), "unknown"),
        ({"kind": None}, (), "unknown"),
        ({"kind": ["epic"]}, (), "unknown"),
        ({"kind": "story"}, ("epic",), "contradictory"),
        ({"kind": "epic"}, ("epic", "story"), "contradictory"),
    ],
)
def test_invalid_kind_requires_inventory(
    header: Mapping[str, object], facts: tuple[StoryKind, ...], reason: str
) -> None:
    provenance = KindProvenance(header_path="story.md", raw_digest="c" * 64)

    result = map_legacy_kind(header, facts, provenance)

    assert isinstance(result, UnresolvedKind)
    assert result.required
    assert result.reason == reason
    assert result.provenance == provenance

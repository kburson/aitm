"""Resolve initial kind from an explicit legacy header and historical facts."""

from collections.abc import Mapping, Sequence
from typing import cast, get_args

from aitm_core.models.lifecycle import StoryKind
from aitm_core.models.migration_kind import (
    KindMapping,
    KindProvenance,
    ResolvedKind,
    UnresolvedKind,
)

_LEGACY_KINDS = get_args(StoryKind)


def map_legacy_kind(
    header: Mapping[str, object],
    existing_facts: Sequence[StoryKind],
    source_provenance: KindProvenance,
) -> KindMapping:
    """Preserve matching historical facts or backfill from a pinned header."""
    if "kind" not in header:
        return UnresolvedKind(reason="missing", provenance=source_provenance)

    raw_kind = header["kind"]
    if not isinstance(raw_kind, str) or raw_kind not in _LEGACY_KINDS:
        return UnresolvedKind(reason="unknown", provenance=source_provenance)

    kind = cast(StoryKind, raw_kind)
    if any(fact != kind for fact in existing_facts):
        return UnresolvedKind(reason="contradictory", provenance=source_provenance)

    return ResolvedKind(
        kind=kind,
        provenance=source_provenance,
        basis="historical-fact" if existing_facts else "header-backfill",
    )

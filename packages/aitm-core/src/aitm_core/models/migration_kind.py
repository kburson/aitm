"""Typed kind facts and unresolved inventory for legacy migration."""

from typing import Literal

from aitm_core.models.lifecycle import Digest, LifecycleFact, RepositoryPath, StoryKind


class KindProvenance(LifecycleFact):
    """Identify the exact legacy header inspected by the mapper."""

    header_path: RepositoryPath
    raw_digest: Digest


class ResolvedKind(LifecycleFact):
    """The kind component of an initial graduation fact."""

    kind: StoryKind
    provenance: KindProvenance
    basis: Literal["historical-fact", "header-backfill"]


class UnresolvedKind(LifecycleFact):
    """A required inventory entry that prevents migration with an unknown kind."""

    reason: Literal["missing", "unknown", "contradictory"]
    provenance: KindProvenance
    required: Literal[True] = True


type KindMapping = ResolvedKind | UnresolvedKind

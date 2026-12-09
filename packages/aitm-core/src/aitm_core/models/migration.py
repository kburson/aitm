"""Read-only legacy inventory and deterministic cutover preview contracts."""

from typing import Literal, Protocol

from pydantic import Field, JsonValue

from aitm_core.models.events import EventActor
from aitm_core.models.lifecycle import (
    Commit,
    Digest,
    LifecycleFact,
    Positive,
    RepositoryPath,
    StoryKind,
    Text,
)
from aitm_core.models.migration_kind import KindMapping


class LegacyFile(LifecycleFact):
    path: RepositoryPath
    blob: Commit
    raw_digest: Digest | None = None


class LegacyOccurrence(LifecycleFact):
    path: RepositoryPath
    line: Positive
    raw_digest: Digest


class LegacyHeader(LifecycleFact):
    story: Positive
    path: RepositoryPath
    raw_digest: Digest
    fields: dict[str, JsonValue]


class LegacyRecord(LifecycleFact):
    file_story: Positive
    origin: LegacyOccurrence
    envelope: dict[str, JsonValue]


class LegacyShape(LifecycleFact):
    category: Literal["header", "event"]
    name: str
    fields: tuple[str, ...]
    data_fields: tuple[str, ...] = ()
    occurrences: Positive


class MigrationBlocker(LifecycleFact):
    code: str
    affected_operation: Literal["cutover", "issuance"] = "cutover"
    path: RepositoryPath
    line: Positive | None = None
    story: Positive | None = None


class MigrationInventory(LifecycleFact):
    input_tip: Commit
    legacy_root: Commit
    input_tree: Commit
    files: tuple[LegacyFile, ...]
    headers: tuple[LegacyHeader, ...]
    records: tuple[LegacyRecord, ...]
    shapes: tuple[LegacyShape, ...]
    blockers: tuple[MigrationBlocker, ...]


class MappedLegacyEvent(LifecycleFact):
    identity: Text
    story: Positive | None
    event_type: Text
    occurred_at: Text
    actor: EventActor | None
    origin: LegacyOccurrence
    data: dict[str, JsonValue]
    provenance: JsonValue = None


class MappedLegacyStory(LifecycleFact):
    story: Positive
    kind: KindMapping
    current_kind: StoryKind | None
    state: str | None
    priority: str | None
    plan_origin: JsonValue = None
    legacy_worktree_id: Digest | None = None
    legacy_host_association: Literal["unresolved"] | None = None


class MappedLegacyDependency(LifecycleFact):
    story: Positive
    prerequisite: Positive
    forward: LegacyOccurrence
    reverse: LegacyOccurrence


class MappedLegacyParentage(LifecycleFact):
    child: Positive
    parent: Positive
    child_fact: LegacyOccurrence
    parent_fact: LegacyOccurrence


class MappedLegacyIssuanceAlias(LifecycleFact):
    plan_story: Positive
    plan_key: Text
    story: Positive
    source_path: RepositoryPath
    source_blob: Commit
    origin: LegacyOccurrence


class MappedRecords(LifecycleFact):
    stories: tuple[MappedLegacyStory, ...]
    events: tuple[MappedLegacyEvent, ...]
    dependencies: tuple[MappedLegacyDependency, ...]
    parentage: tuple[MappedLegacyParentage, ...]
    issuance_aliases: tuple[MappedLegacyIssuanceAlias, ...]
    opaque: tuple[MappedLegacyEvent, ...]
    blockers: tuple[MigrationBlocker, ...]


class MigrationReceiptV1(LifecycleFact):
    schema_version: Literal["aitm.migration-receipt/v1"] = Field(
        default="aitm.migration-receipt/v1", alias="schema"
    )
    input_tip: Commit
    approved_prefix: Commit
    declaration_hash: Digest
    adapter: Text
    deviations: tuple[str, ...]
    input_hashes: dict[RepositoryPath, Digest]
    payload_tree_hash: Digest


class MigrationDeclarationRef(LifecycleFact):
    input_tip: Commit
    approved_prefix: Commit
    declaration_hash: Digest


class CutoverBuildContext(LifecycleFact):
    serialization_version: Text
    workflow_digest: Digest


class CutoverTree(LifecycleFact):
    """Predicted file identities with the receipt excluded from payload hashing."""

    payload_tree_hash: Digest
    file_hashes: dict[RepositoryPath, Digest]


class CutoverBuilder(Protocol):
    def preview(
        self,
        inventory: MigrationInventory,
        declaration: MigrationDeclarationRef,
        build_context: CutoverBuildContext,
    ) -> CutoverTree: ...

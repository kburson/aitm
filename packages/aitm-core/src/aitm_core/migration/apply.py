"""Build and publish one cutover from an independently committed declaration."""

from collections import defaultdict
from dataclasses import dataclass
from datetime import UTC, datetime
from hashlib import sha256
from pathlib import PurePosixPath

import rfc8785
from pydantic import Field, ValidationError

from aitm_core.config import CONFIG_PATH, PolicySnapshot, _committed_file
from aitm_core.events import core_reducers, fold
from aitm_core.machine.profile import WorkflowProfile, load_profile
from aitm_core.migration.bindings import preserve_accepted_bindings
from aitm_core.migration.inventory import inventory_v0
from aitm_core.migration.prepare import (
    AdoptionConflict,
    AdoptionProposal,
    _configuration,
    adoption_installation,
    prepare_adoption,
)
from aitm_core.migration.v0 import map_v0
from aitm_core.models.common import LocalOutcome, PublicationOutcome, StoreAnchor
from aitm_core.models.config import BacklogIssuer, CommittedConfig, LegacyRoot, Routing
from aitm_core.models.documents import DocumentSchema
from aitm_core.models.events import BackfillRecord, EventActor, EventEnvelope
from aitm_core.models.lifecycle import (
    Commit,
    Digest,
    Estimate,
    Graduation,
    KindSplit,
    LifecycleFact,
    LinkChange,
    Relationships,
    StateChange,
    WorkflowEdge,
    WorkflowObservation,
)
from aitm_core.models.migration import (
    CutoverBuildContext,
    CutoverTree,
    LegacyHeader,
    MappedLegacyEvent,
    MappedLegacyIssuanceAlias,
    MappedLegacyStory,
    MigrationDeclarationRef,
    MigrationInventory,
    MigrationReceiptV1,
)
from aitm_core.models.migration_kind import ResolvedKind
from aitm_core.store.backend import Snapshot
from aitm_core.store.gate import RefMutationKind, ref_gate
from aitm_core.store.installation import Installation
from aitm_core.store.objects import GitCommandError, Repository
from aitm_core.store.refs import RefIdentity, RefUpdate
from aitm_core.store.remote import ExactRemoteRef, GitRemoteAdapter
from aitm_core.store.render import ViewState, render

RECEIPT_PATH = ".aitm/migration-receipt.json"
_IMPORTER = EventActor(kind="tool", harness="aitm-migration")


def _bytes(data: object) -> bytes:
    return rfc8785.dumps(data) + b"\n"


def _digest(data: bytes | bytearray) -> str:
    return sha256(data).hexdigest()


class CutoverReceipt(MigrationReceiptV1):
    code_revision: Commit
    workflow_digest: Digest
    migration_id: Digest


class BuiltCutover(CutoverTree):
    files: dict[str, bytes] = Field(exclude=True, repr=False)
    receipt: CutoverReceipt


class MigrationResult(LifecycleFact):
    migration_id: Digest
    landed: Commit
    tree: Commit
    payload_tree_hash: Digest
    replayed: bool
    publication: PublicationOutcome = PublicationOutcome.NOT_APPLICABLE


@dataclass(frozen=True, slots=True)
class SourceContext:
    profile: WorkflowProfile
    inputs: dict[str, bytes]
    evidence_cutoff: str


def _timestamp(raw: object) -> str:
    if not isinstance(raw, str):
        raise ValueError("A required legacy occurrence has no timestamp.")
    parsed = datetime.fromisoformat(raw)
    if parsed.utcoffset() != UTC.utcoffset(None):
        raise ValueError("A required legacy occurrence has no original UTC timestamp.")
    return raw


def _state(raw: object, profile: WorkflowProfile) -> WorkflowObservation:
    aliases = {
        "ready-for-planning": "ready-for-plan",
        "planning": "plan",
        "develop": "dev",
        "in-review": "review",
        "discarded": profile.lifecycle.non_delivery,
    }
    if not isinstance(raw, str):
        raise ValueError("A required legacy state is missing.")
    selected = {state.id: state for state in profile.states}
    state = selected.get(raw) or selected.get(aliases.get(raw, ""))
    if state is None:
        raise ValueError("A required legacy state has no configured mapping.")
    return WorkflowObservation(
        workflow_id=profile.id,
        revision=profile.source.digest,
        state_id=state.id,
        label=state.label,
        terminal=state.id == profile.lifecycle.terminal,
    )


def _story_files(
    header: LegacyHeader,
    story: MappedLegacyStory,
    events: tuple[MappedLegacyEvent, ...],
    relations: Relationships,
    context: SourceContext,
    operation_id: str,
    *,
    opaque: tuple[MappedLegacyEvent, ...],
    aliases: tuple[MappedLegacyIssuanceAlias, ...],
) -> dict[str, bytes]:
    if not isinstance(story.kind, ResolvedKind):
        raise ValueError("An unresolved required legacy kind blocks cutover.")
    graduation = next(
        (row for row in events if row.event_type == "core.story.graduated"), None
    )
    entries = tuple(
        row
        for row in events
        if row.event_type in {"core.state.entered", "core.lifecycle.transitioned"}
    )
    initial_state = (
        entries[0].data.get("state", entries[0].data.get("to"))
        if entries
        else story.state
    )
    initial = _state(initial_state, context.profile)
    first_time = _timestamp(
        graduation.occurred_at if graduation else header.fields.get("created")
    )
    data = graduation.data if graduation else {}
    issue = data.get("issue") or header.fields.get("issue")
    source_id = data.get("from") or header.fields.get("origin") or header.path
    if (
        not isinstance(issue, str)
        or not issue
        or not isinstance(source_id, str)
        or not source_id
    ):
        raise ValueError("The story lacks a provable legacy issue or source identity.")

    stream = bytearray()
    sequence = 0
    original_ids: list[str] = []

    def append(
        event_type: str,
        payload: LifecycleFact,
        evidence: MappedLegacyEvent | None,
        *,
        timestamp: str = first_time,
    ) -> None:
        nonlocal sequence
        sequence += 1
        if evidence is None:
            actor = _IMPORTER
            part_path, part_digest = header.path, header.raw_digest
        else:
            actor = evidence.actor or _IMPORTER
            timestamp = _timestamp(evidence.occurred_at)
            part_path, part_digest = evidence.origin.path, evidence.origin.raw_digest
            original_ids.append(evidence.identity)
        envelope = EventEnvelope(
            v=1,
            id=f"{operation_id}:{story.story}:{sequence}",
            ts=timestamp,
            type=event_type,
            story=story.story,
            actor=actor,
            operation_id=operation_id,
            sequence=sequence,
            prior_log_digest=_digest(stream),
            data=payload.model_dump(mode="json", by_alias=True, exclude_none=True),
            backfill=BackfillRecord(
                recorded_at=context.evidence_cutoff,
                by=_IMPORTER,
                source=part_path,
                source_digest=part_digest,
            ),
        )
        stream.extend(
            _bytes(envelope.model_dump(mode="json", by_alias=True, exclude_none=True))
        )

    append(
        "core.story.graduated",
        Graduation(
            kind=story.kind.kind,
            source_kind="plan-entry"
            if data.get("source_kind") == "plan-entry"
            else "draft",
            source_id=source_id,
            source_digest=story.kind.provenance.raw_digest,
            issue=issue,
            parent=relations.parent,
            initial_state=initial,
        ),
        graduation,
    )
    if relations != Relationships():
        append(
            "core.link.changed",
            LinkChange(before=Relationships(parent=relations.parent), after=relations),
            None,
        )

    previous = initial
    active_kind = story.kind.kind
    active_estimates: set[str] = set()
    for row in events:
        if row.event_type in {"core.state.entered", "core.lifecycle.transitioned"}:
            raw_state = row.data.get("state", row.data.get("to"))
            target = _state(raw_state, context.profile)
            if target == previous:
                continue
            if previous.terminal and target.terminal:
                raise ValueError("A legacy transition joins two terminal observations.")
            edge_kind = (
                "reopen"
                if previous.terminal
                else "terminal"
                if target.terminal
                else "normal"
            )
            append(
                "core.state.changed",
                StateChange.model_validate(
                    {
                        "from": previous,
                        "to": target,
                        "edge": WorkflowEdge.model_validate(
                            {
                                "id": _digest(row.identity.encode()),
                                "workflow_id": previous.workflow_id,
                                "revision": previous.revision,
                                "source": previous.state_id,
                                "target": target.state_id,
                                "kind": edge_kind,
                            }
                        ),
                        "mode": "advisory",
                        "reason": "Imported legacy observation",
                        "disposition": "unverified" if target.terminal else None,
                    }
                ),
                row,
            )
            previous = target
        elif (
            row.event_type == "core.kind.changed" and active_kind != story.current_kind
        ):
            append(
                "core.kind.changed",
                KindSplit.model_validate(
                    {
                        "from": active_kind,
                        "to": story.current_kind,
                        "reason": "Imported recorded legacy split",
                        "scope_digest": row.origin.raw_digest,
                        "invalidated_acceptances": (),
                        "invalidated_estimates": tuple(sorted(active_estimates)),
                        "decomposition_required": True,
                    }
                ),
                row,
            )
            active_kind = story.current_kind
            active_estimates.clear()
        elif row.event_type == "core.estimate.set":
            try:
                estimate = Estimate.model_validate(
                    {
                        key: value
                        for key, value in row.data.items()
                        if key in Estimate.model_fields
                    }
                )
            except ValidationError:
                # Retain incomplete historic estimates in the immutable input history.
                continue
            append("core.estimate.set", estimate, row)
            active_estimates.add(estimate.phase)

    replay = fold(bytes(stream).splitlines(keepends=True), core_reducers())
    folder = f".aitm/stories/{story.story // 100:03d}/{story.story}/"
    files = {
        folder + "events.jsonl": bytes(stream),
        folder + "evidence/migration/origin.json": _bytes(
            {
                "schema": "aitm.legacy-origin/v1",
                "header": header.path,
                "header_digest": header.raw_digest,
                "legacy_occurrences": [row.identity for row in events],
                "projected_occurrences": original_ids,
                "mapped_story": story.model_dump(mode="json", exclude_none=True),
                "issuance_aliases": [row.model_dump(mode="json") for row in aliases],
                "opaque_occurrences": [row.identity for row in opaque],
            }
        ),
    }
    files.update(
        render(
            ViewState(replay, worktree_label=story.legacy_worktree_id),
            {},
            DocumentSchema(),
        )
    )
    return files


def build_cutover(
    inventory: MigrationInventory,
    declaration: AdoptionProposal,
    build_context: SourceContext,
) -> BuiltCutover:
    """Construct the same complete payload for preview, apply, and validation."""
    if (
        declaration.authority != "committed"
        or declaration.renewal_required
        or declaration.expected_tip != inventory.input_tip
        or declaration.legacy_root != inventory.legacy_root
        or declaration.declaration_hash is None
        or declaration.code_revision is None
    ):
        raise AdoptionConflict(
            "The exact committed declaration does not cover this input."
        )
    mapped = map_v0(inventory)
    if any(blocker.affected_operation == "cutover" for blocker in mapped.blockers):
        raise AdoptionConflict("Required legacy inventory is unresolved.")
    headers = {header.story: header for header in inventory.headers}
    events: dict[int, list[MappedLegacyEvent]] = defaultdict(list)
    for row in mapped.events:
        if row.story is not None:
            events[row.story].append(row)
    opaque: dict[int, list[MappedLegacyEvent]] = defaultdict(list)
    for row in mapped.opaque:
        if row.story is not None:
            opaque[row.story].append(row)
    aliases: dict[int, list[MappedLegacyIssuanceAlias]] = defaultdict(list)
    for row in mapped.issuance_aliases:
        aliases[row.story].append(row)
    parents = {link.child: link.parent for link in mapped.parentage}
    children: dict[int, list[int]] = defaultdict(list)
    blocking: dict[int, list[int]] = defaultdict(list)
    blocked_by: dict[int, list[int]] = defaultdict(list)
    for link in mapped.parentage:
        children[link.parent].append(link.child)
    for link in mapped.dependencies:
        blocking[link.prerequisite].append(link.story)
        blocked_by[link.story].append(link.prerequisite)

    deviations = set()
    if any(row.actor is None for row in mapped.events):
        deviations.add("legacy-actor-unavailable")
    if any(
        header.path.split("/")[2] != f"{header.story // 100:03d}"
        for header in inventory.headers
    ):
        deviations.add("legacy-bucket-alias")
    if mapped.opaque:
        deviations.add("opaque-optional-legacy-events")
    if deviations - set(declaration.deviations):
        raise AdoptionConflict(
            "The committed declaration does not cover observed deviations."
        )

    from aitm_core.store.validation import PlanningPath, classify_planning_path

    files = preserve_accepted_bindings(mapped, build_context.inputs)
    folders = {
        header.path.removesuffix(
            "story.md"
        ): f".aitm/stories/{header.story // 100:03d}/{header.story}/"
        for header in inventory.headers
    }
    for path, raw in build_context.inputs.items():
        parts = path.split("/", 4)
        if len(parts) < 5 or not parts[-1].startswith(
            ("attachments/", "design/", "plan/", "retro/")
        ):
            continue
        folder = folders.get("/".join(parts[:4]) + "/")
        if folder is None:
            continue
        target = folder + parts[-1]
        try:
            role = classify_planning_path(target)
        except ValueError:
            continue
        if role == PlanningPath.DATA:
            files[target] = raw
    for story in mapped.stories:
        files.update(
            _story_files(
                headers[story.story],
                story,
                tuple(events[story.story]),
                Relationships(
                    parent=parents.get(story.story),
                    children=tuple(sorted(children[story.story])),
                    blocking=tuple(sorted(blocking[story.story])),
                    blocked_by=tuple(sorted(blocked_by[story.story])),
                ),
                build_context,
                declaration.migration_id,
                opaque=tuple(opaque[story.story]),
                aliases=tuple(aliases[story.story]),
            )
        )

    readme = build_context.inputs.get(".aitm/README.md", b"# AITM planning store\n")
    root_readme = build_context.inputs.get("README.md")
    if root_readme is not None:
        readme = readme.rstrip(b"\n") + b"\n\n" + root_readme
    files[".aitm/README.md"] = readme
    files[".aitm/store.json"] = _bytes(
        {
            "schema": "aitm.store/v1",
            "store_uuid": declaration.store_uuid,
            "root_commit": declaration.legacy_root,
            "provider": _issuer(declaration.configuration).model_dump(mode="json"),
            "operation_id": declaration.migration_id,
        }
    )
    files_hashes = {path: _digest(raw) for path, raw in sorted(files.items())}
    payload_hash = _digest(_bytes(files_hashes))
    receipt = CutoverReceipt(
        input_tip=inventory.input_tip,
        approved_prefix=declaration.expected_tip,
        declaration_hash=declaration.declaration_hash,
        adapter=declaration.adapter,
        deviations=tuple(sorted(deviations)),
        input_hashes={
            path: _digest(raw) for path, raw in sorted(build_context.inputs.items())
        },
        payload_tree_hash=payload_hash,
        code_revision=declaration.code_revision,
        workflow_digest=build_context.profile.source.digest,
        migration_id=declaration.migration_id,
    )
    files[RECEIPT_PATH] = _bytes(receipt.model_dump(mode="json", by_alias=True))
    return BuiltCutover(
        payload_tree_hash=payload_hash,
        file_hashes=files_hashes,
        files=files,
        receipt=receipt,
    )


class BoundCutoverBuilder:
    """Implement the C46 preview port for one exact committed declaration."""

    def __init__(
        self, declaration: AdoptionProposal, source_context: SourceContext
    ) -> None:
        self.declaration = declaration
        self.source_context = source_context

    def preview(
        self,
        inventory: MigrationInventory,
        declaration: MigrationDeclarationRef,
        build_context: CutoverBuildContext,
    ) -> CutoverTree:
        if (
            declaration.input_tip != self.declaration.expected_tip
            or declaration.approved_prefix != self.declaration.expected_tip
            or declaration.declaration_hash != self.declaration.declaration_hash
            or build_context.workflow_digest
            != self.source_context.profile.source.digest
            or build_context.serialization_version != "aitm-cutover/v1"
        ):
            raise AdoptionConflict("Bound preview inputs changed.")
        return build_cutover(inventory, self.declaration, self.source_context)


def _issuer(configuration: CommittedConfig) -> BacklogIssuer:
    return BacklogIssuer.model_validate(
        configuration.providers.model_dump(
            include={"backlog", "backlog_repository", "numbering_namespace"}
        )
    )


def _anchor(declaration: AdoptionProposal, code_default_ref: str) -> StoreAnchor:
    return StoreAnchor(
        store_uuid=declaration.store_uuid,
        root_commit=declaration.legacy_root,
        code_default_ref=code_default_ref,
        planning_ref=declaration.planning_ref,
        planning_remote=declaration.configuration.store.remote,
    )


def _read_declaration(
    repository: Repository, inventory: MigrationInventory, code_revision: str
) -> AdoptionProposal | None:
    tree = repository.commit_tree_oid(code_revision)
    raw = repository.read_blobs(tree, (CONFIG_PATH,))[CONFIG_PATH]
    if raw is None:
        return None
    source = _committed_file(repository, tree, CONFIG_PATH)
    config = _configuration(source.content)
    if config.store.legacy_root is None:
        return None
    return prepare_adoption(
        inventory,
        inventory.input_tip,
        configuration=config,
        planning_ref=repository.ref,
        code_revision=code_revision,
        declaration_hash=source.digest,
    )


def configured_legacy_root(
    repository: Repository, anchor: StoreAnchor, current_code: str
) -> LegacyRoot | None:
    """Resolve only the independently committed bounded prefix for this store."""
    tree = repository.read_tree(current_code).tree
    raw = repository.read_blobs(tree, (CONFIG_PATH,))[CONFIG_PATH]
    if raw is None:
        return None
    config = _configuration(_committed_file(repository, tree, CONFIG_PATH).content)
    legacy = config.store.legacy_root
    if legacy is None:
        return None
    if (
        legacy.root_commit != anchor.root_commit
        or config.store.root_commit != anchor.root_commit
        or config.store.uuid != anchor.store_uuid
        or f"refs/heads/{config.store.branch}" != anchor.planning_ref
        or config.store.remote != anchor.planning_remote
    ):
        raise AdoptionConflict(
            "The committed legacy root disagrees with the store anchor."
        )
    return legacy


def _source_context(
    repository: Repository,
    inventory: MigrationInventory,
    declaration: AdoptionProposal,
    code_default_ref: str,
) -> SourceContext:
    code_revision = declaration.code_revision
    if code_revision is None:
        raise AdoptionConflict("Cutover requires an exact committed configuration.")
    tree = repository.commit_tree_oid(code_revision)
    config_blob = _committed_file(repository, tree, CONFIG_PATH)
    if config_blob.digest != declaration.declaration_hash:
        raise AdoptionConflict("The committed declaration changed.")
    config = declaration.configuration
    routing = Routing(
        store=_anchor(declaration, code_default_ref),
        code_repository=config.store.code_repository,
        planning_repository=config.store.repository,
        trunk=config.store.trunk,
        issuer=_issuer(config),
        legacy_root=config.store.legacy_root,
    )
    profile = load_profile(
        PolicySnapshot(
            code_revision,
            tree,
            config_blob,
            _committed_file(repository, tree, config.workflow.file),
            config,
            routing,
            routing,
        )
    )
    pinned = repository.read_blobs(
        inventory.input_tree, tuple(file.path for file in inventory.files)
    )
    inputs = {}
    for file in inventory.files:
        data = pinned.get(file.path)
        if data is None or (
            file.raw_digest is not None and _digest(data) != file.raw_digest
        ):
            raise AdoptionConflict(
                "The input files disagree with the pinned inventory."
            )
        inputs[file.path] = data
    headers = repository.read_commit_object(code_revision).partition(b"\n\n")[0]
    timestamps = [
        line.rsplit(b" ", 2)[1]
        for line in headers.splitlines()
        if line.startswith(b"committer ")
    ]
    if len(timestamps) != 1:
        raise AdoptionConflict(
            "The committed declaration has no single committer time."
        )
    cutoff = datetime.fromtimestamp(int(timestamps[0]), UTC)
    return SourceContext(profile, inputs, cutoff.isoformat())


def _code_authority(repository: Repository, code_default_ref: str) -> tuple[str, str]:
    if (
        not code_default_ref.startswith("refs/heads/")
        or code_default_ref == repository.ref
    ):
        raise AdoptionConflict(
            "Cutover requires distinct literal code and planning refs."
        )
    installation = adoption_installation(repository)
    if installation is None:
        authority_ref = code_default_ref
    else:
        if (
            installation.store.code_default_ref != code_default_ref
            or installation.store.planning_ref != repository.ref
        ):
            raise AdoptionConflict(
                "The selected refs disagree with installed authority."
            )
        authority_ref = installation.validated_code_ref or code_default_ref
    return authority_ref, repository.require_direct_ref(authority_ref)


def cutover_preview(
    repository: Repository,
    inventory: MigrationInventory,
    code_default_ref: str,
) -> tuple[BoundCutoverBuilder, MigrationDeclarationRef, CutoverBuildContext] | None:
    _, code_revision = _code_authority(repository, code_default_ref)
    declaration = _read_declaration(repository, inventory, code_revision)
    if declaration is None or declaration.renewal_required:
        return None
    digest = declaration.declaration_hash
    assert digest is not None
    source_context = _source_context(
        repository, inventory, declaration, code_default_ref
    )
    return (
        BoundCutoverBuilder(declaration, source_context),
        MigrationDeclarationRef(
            input_tip=inventory.input_tip,
            approved_prefix=inventory.input_tip,
            declaration_hash=digest,
        ),
        CutoverBuildContext(
            serialization_version="aitm-cutover/v1",
            workflow_digest=source_context.profile.source.digest,
        ),
    )


def validate_cutover_snapshot(
    repository: Repository,
    anchor: StoreAnchor,
    current_code: str,
    approved_tip: str,
    candidate: Snapshot,
) -> None:
    """Rebuild the declared cutover independently and verify its complete tree."""
    raw = repository.read_blobs(candidate.tree, (RECEIPT_PATH,))[RECEIPT_PATH]
    if raw is None or not repository.has_regular_blob(candidate.tree, RECEIPT_PATH):
        raise ValueError("The approved prefix is not followed by a migration receipt.")
    receipt = CutoverReceipt.model_validate_json(raw)
    if (
        receipt.input_tip != approved_tip
        or receipt.approved_prefix != approved_tip
        or repository.commit_header_parents(candidate.revision) != (approved_tip,)
        or not repository.is_ancestor(receipt.code_revision, current_code)
    ):
        raise ValueError("The cutover receipt disagrees with anchored source history.")
    inventory = inventory_v0(approved_tip, reader=repository)
    observed = configured_legacy_root(repository, anchor, current_code)
    declaration = _read_declaration(repository, inventory, receipt.code_revision)
    if (
        observed is None
        or declaration is None
        or declaration.configuration.store.legacy_root != observed
        or declaration.store_uuid != anchor.store_uuid
        or declaration.legacy_root != anchor.root_commit
        or declaration.declaration_hash != receipt.declaration_hash
    ):
        raise ValueError("The cutover declaration is outside committed authority.")
    context = _source_context(
        repository, inventory, declaration, anchor.code_default_ref
    )
    expected = build_cutover(inventory, declaration, context)
    remaining = {path: b"100644 blob" for path in expected.files}
    for path in expected.files:
        for parent in PurePosixPath(path).parents:
            if parent.parts:
                remaining[parent.as_posix()] = b"040000 tree"
    entries = repository.read_tree_entries(candidate.tree, include_trees=True)
    for entry in entries.split(b"\0"):
        if entry:
            header, raw_path = entry.split(b"\t", 1)
            name = raw_path.decode("utf-8")
            mode_and_type = header.rsplit(b" ", 1)[0]
            if remaining.pop(name, None) != mode_and_type:
                raise ValueError(
                    f"The migrated tree contains an unapproved entry: {name}"
                )
    if remaining:
        raise ValueError("The migrated tree is missing declared entries.")
    if repository.read_blobs(candidate.tree, tuple(expected.files)) != expected.files:
        raise ValueError("The migrated tree differs from its exact declared payload.")


def _result(
    repository: Repository,
    declaration: AdoptionProposal,
    anchor: StoreAnchor,
    current_code: str,
    landed: str,
    *,
    replayed: bool,
) -> MigrationResult:
    # Locate the unique first successor of the approved legacy prefix. Later
    # ordinary v1 commits do not change the identity of this cutover.
    history = repository.history_with_parents(landed)
    head = next(
        (row[0] for row in history if row[1:] == [declaration.expected_tip]), None
    )
    if head is None:
        raise AdoptionConflict("No migration matches the requested legacy tip.")
    candidate = repository.read_tree(head)
    validate_cutover_snapshot(
        repository, anchor, current_code, declaration.expected_tip, candidate
    )
    raw = repository.read_blobs(candidate.tree, (RECEIPT_PATH,))[RECEIPT_PATH]
    assert raw is not None
    receipt = CutoverReceipt.model_validate_json(raw)
    if (
        receipt.migration_id != declaration.migration_id
        or receipt.declaration_hash != declaration.declaration_hash
    ):
        raise AdoptionConflict("The retained migration identity differs.")
    return MigrationResult(
        migration_id=receipt.migration_id,
        landed=candidate.revision,
        tree=candidate.tree,
        payload_tree_hash=receipt.payload_tree_hash,
        replayed=replayed,
    )


def _shared_observation(
    transport: GitRemoteAdapter,
    declaration: AdoptionProposal,
    anchor: StoreAnchor,
    expected_tip: str,
    candidate: str,
) -> ExactRemoteRef | None:
    from aitm_core.store.fetch import require_migration_frontier

    if anchor.planning_remote is None:
        return None
    shared = transport.observe_ref(anchor.planning_remote, anchor.planning_ref)
    if not isinstance(shared, ExactRemoteRef) or shared.revision not in (
        expected_tip,
        candidate,
    ):
        raise AdoptionConflict("The published planning ref is unavailable or changed.")
    installation = adoption_installation(transport.repository)
    configuration = declaration.configuration
    if installation is not None and (
        installation.store != anchor
        or installation.planning_repository != configuration.store.repository
    ):
        raise AdoptionConflict(
            "The declaration disagrees with the installed planning route."
        )
    if installation is None:
        installation = Installation(
            transport.repository,
            anchor,
            configuration.store.code_repository,
            configuration.store.repository,
            _issuer(configuration),
            "committed migration declaration",
            legacy_root=configuration.store.legacy_root,
        )
    try:
        require_migration_frontier(installation, expected_tip, shared.revision)
    except ValueError as error:
        raise AdoptionConflict(str(error)) from error
    return shared


def _publish_cutover(
    transport: GitRemoteAdapter,
    shared: ExactRemoteRef | None,
    expected_tip: str,
    candidate: str,
) -> PublicationOutcome:
    if shared is None:
        return PublicationOutcome.NOT_APPLICABLE
    if shared.revision == candidate:
        return PublicationOutcome.VERIFIED
    try:
        transport.push_literal(shared.endpoint, candidate, expected_tip)
        readback = transport.readback(shared.endpoint, shared.target)
    except (GitCommandError, OSError):
        return PublicationOutcome.PENDING
    if isinstance(readback, ExactRemoteRef) and readback.revision == candidate:
        return PublicationOutcome.VERIFIED
    return PublicationOutcome.PENDING


def apply_adoption(
    declaration: AdoptionProposal,
    expected_tip: str,
    *,
    repository: Repository,
    code_default_ref: str,
) -> MigrationResult:
    """Publish one verified cutover or recover the matching landed result."""
    from aitm_core.store.validation import validate_history

    if declaration.expected_tip != expected_tip or declaration.renewal_required:
        raise AdoptionConflict(
            "Renew the committed adoption declaration before applying."
        )
    anchor = _anchor(declaration, code_default_ref)
    installation = adoption_installation(repository)
    if installation is not None and installation.store != anchor:
        raise AdoptionConflict(
            "The declaration disagrees with the installed store anchor."
        )
    authorization, current_code = _code_authority(repository, code_default_ref)
    if current_code != declaration.code_revision:
        raise AdoptionConflict("The committed code default changed before apply.")
    inventory = inventory_v0(expected_tip, reader=repository)
    context = _source_context(repository, inventory, declaration, code_default_ref)
    built = build_cutover(inventory, declaration, context)
    ref = RefIdentity(repository.ref)
    transport = GitRemoteAdapter(repository)
    with ref_gate(repository, ref, RefMutationKind.PLANNING) as gate:
        observed = repository.require_direct_ref(repository.ref)
        if _code_authority(repository, code_default_ref) != (
            authorization,
            current_code,
        ):
            raise AdoptionConflict("The committed code default changed during apply.")
        if observed == expected_tip:
            base = repository.read_tree(expected_tip)
            old_paths = {
                row.split(b"\t", 1)[1].decode("utf-8")
                for row in repository.read_tree_entries(base.tree).split(b"\0")
                if row
            }
            writes = {
                path: built.files.get(path) for path in old_paths | built.files.keys()
            }
            candidate = repository.create_commit(
                base,
                writes,
                declaration.migration_id,
                fixed_author_time=int(
                    datetime.fromisoformat(context.evidence_cutoff).timestamp()
                ),
            )
            target = candidate.revision
        else:
            base = candidate = None
            target = observed
        proof = validate_history(anchor, target, repository=repository)
        if proof.outcome != LocalOutcome.COMPLETED:
            raise AdoptionConflict(
                proof.reason or "The cutover payload did not validate."
            )
        result = _result(
            repository, declaration, anchor, current_code, target, replayed=base is None
        )
        shared = _shared_observation(
            transport, declaration, anchor, expected_tip, result.landed
        )
        did_replay = result.replayed or (
            shared is not None and shared.revision == result.landed
        )
        if base is not None:
            gate.before, gate.candidate = base, candidate
            gate.assert_excluded()
            try:
                gate.refs.apply_transaction(
                    (RefUpdate(ref, target, expected_tip),),
                    verifications=((RefIdentity(authorization), current_code),),
                )
            except GitCommandError:
                if repository.require_direct_ref(repository.ref) != target:
                    raise
                did_replay = True
            if repository.require_direct_ref(repository.ref) != target:
                raise AdoptionConflict(
                    "The planning ref moved after cutover publication."
                )
        gate.assert_excluded()
        publication = _publish_cutover(transport, shared, expected_tip, result.landed)
    return result.model_copy(
        update={"replayed": did_replay, "publication": publication}
    )


def apply_installed_cutover(
    repository: Repository, expected_tip: str, code_default_ref: str
) -> MigrationResult:
    """Use the selected committed declaration, never a private proposal, for apply."""
    _, code_revision = _code_authority(repository, code_default_ref)
    inventory = inventory_v0(expected_tip, reader=repository)
    declaration = _read_declaration(repository, inventory, code_revision)
    if declaration is None:
        raise AdoptionConflict(
            "Commit an exact legacy adoption declaration before apply."
        )
    return apply_adoption(
        declaration,
        expected_tip,
        repository=repository,
        code_default_ref=code_default_ref,
    )

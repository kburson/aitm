"""Prepare a durable, clone-local proposal for a bounded legacy adoption."""

import re
import tomllib
from hashlib import sha256
from pathlib import Path
from typing import Literal
from uuid import NAMESPACE_URL, UUID, uuid5

import rfc8785
from pydantic import Field

from aitm_core.config import select_config
from aitm_core.migration.inventory import inventory_v0
from aitm_core.models.config import CommittedConfig, LegacyRoot
from aitm_core.models.lifecycle import Commit, Digest, LifecycleFact, Text
from aitm_core.models.migration import MigrationInventory
from aitm_core.setup.init import _active_installation
from aitm_core.setup.journal import state_directory
from aitm_core.store.gate import _atomic_write
from aitm_core.store.installation import Installation
from aitm_core.store.objects import Repository
from aitm_core.store.state_filesystem import STATE_FILESYSTEM

ADAPTER = "aitm-v0/v1"
_IDENTITY = "aitm:legacy-adoption/v1"
_OID = re.compile(r"(?:[a-f0-9]{40}|[a-f0-9]{64})")


class AdoptionConflict(ValueError):
    """The selected live references or retained proposal disagree."""


class AdoptionProposal(LifecycleFact):
    schema_version: Literal["aitm.legacy-adoption-proposal/v1"] = Field(
        default="aitm.legacy-adoption-proposal/v1", alias="schema"
    )
    adoption_id: Text
    store_uuid: Text
    migration_id: Digest
    planning_ref: Text
    legacy_root: Commit
    expected_tip: Commit
    adapter: Text
    deviations: tuple[str, ...]
    configuration: CommittedConfig
    authority: Literal["proposal", "committed"]
    code_revision: Commit | None = None
    declaration_hash: Digest | None = None
    renewal_required: bool = False
    issuance: Literal["inactive", "unavailable"]


def _adoption_id(store_uuid: UUID) -> str:
    return str(uuid5(store_uuid, f"{_IDENTITY}:adoption"))


def _validate_retained(retained: AdoptionProposal, root: str) -> None:
    store = retained.configuration.store
    legacy = store.legacy_root
    if (
        retained.legacy_root != root
        or store.root_commit != root
        or legacy is None
        or legacy.root_commit != root
        or legacy.approved_tip != retained.expected_tip
        or legacy.adapter_version != retained.adapter
        or legacy.allowed_deviations != retained.deviations
        or retained.planning_ref != f"refs/heads/{store.branch}"
        or store.uuid != retained.store_uuid
        or retained.adoption_id != _adoption_id(UUID(retained.store_uuid))
    ):
        raise AdoptionConflict(
            "The retained proposal does not identify this legacy store."
        )


def prepare_adoption(
    inventory: MigrationInventory,
    expected_tip: str,
    *,
    configuration: CommittedConfig,
    planning_ref: str = "refs/heads/planning",
    retained: AdoptionProposal | None = None,
    deviations: tuple[str, ...] = (),
    code_revision: str | None = None,
    declaration_hash: str | None = None,
) -> AdoptionProposal:
    """Build the proposal from the validated inventory and selected policy."""
    if inventory.input_tip != expected_tip:
        raise AdoptionConflict("The inventory does not match the expected legacy tip.")
    if any(file.path == ".aitm/store.json" for file in inventory.files):
        raise AdoptionConflict("The selected planning history already has a store.")
    branch = planning_ref.removeprefix("refs/heads/")
    if branch == planning_ref or not branch or branch.startswith("-"):
        raise ValueError("Adoption requires a full planning branch ref.")

    root = inventory.legacy_root
    declared = configuration.store.legacy_root
    if declared is None:
        if retained is None:
            algorithm = "sha1" if len(root) == 40 else "sha256"
            store_uuid = uuid5(
                NAMESPACE_URL, f"{_IDENTITY}:{algorithm}:{root}:{planning_ref}"
            )
        else:
            _validate_retained(retained, root)
            store_uuid = UUID(retained.store_uuid)
        declaration = LegacyRoot(
            root_commit=root,
            approved_tip=expected_tip,
            adapter_version=ADAPTER,
            allowed_deviations=tuple(sorted(set(deviations))),
        )
        store = configuration.store.model_copy(
            update={
                "branch": branch,
                "uuid": str(store_uuid),
                "root_commit": root,
                "legacy_root": declaration,
            }
        )
        configuration = configuration.model_copy(update={"store": store})
        authority = "proposal"
        declaration_hash = None
    else:
        if (
            configuration.store.root_commit != root
            or declared.root_commit != root
            or configuration.store.branch != branch
        ):
            raise AdoptionConflict(
                "The committed declaration names another legacy root or ref."
            )
        if declared.adapter_version != ADAPTER:
            raise ValueError("The committed legacy adapter is unavailable.")
        if declaration_hash is None or code_revision is None:
            raise ValueError(
                "The committed declaration needs an exact source observation."
            )
        store_uuid = UUID(configuration.store.uuid)
        declaration = declared
        authority = "committed"

    adoption_id = _adoption_id(store_uuid)
    identity = {
        "version": _IDENTITY,
        "adoption_id": adoption_id,
        "approved_tip": declaration.approved_tip,
        "adapter": declaration.adapter_version,
        "deviations": list(declaration.allowed_deviations),
        "numbering": configuration.providers.model_dump(
            mode="json",
            include={"backlog", "backlog_repository", "numbering_namespace"},
        ),
    }
    return AdoptionProposal(
        adoption_id=adoption_id,
        store_uuid=str(store_uuid),
        migration_id=sha256(rfc8785.dumps(identity)).hexdigest(),
        planning_ref=planning_ref,
        legacy_root=root,
        expected_tip=declaration.approved_tip,
        adapter=declaration.adapter_version,
        deviations=declaration.allowed_deviations,
        configuration=configuration,
        authority=authority,
        code_revision=code_revision,
        declaration_hash=declaration_hash,
        renewal_required=declaration.approved_tip != expected_tip,
        issuance="inactive"
        if configuration.providers.backlog == "local"
        else "unavailable",
    )


def _configuration(raw: bytes) -> CommittedConfig:
    try:
        return CommittedConfig.model_validate(tomllib.loads(raw.decode("utf-8")))
    except (ValueError, UnicodeError) as error:
        raise ValueError("The adoption configuration is malformed.") from error


def adoption_installation(repository: Repository) -> Installation | None:
    """Read existing routing authority without installing or refreshing it."""
    try:
        installation, _ = _active_installation(repository)
    except FileNotFoundError:
        return None
    return installation


def _observe_refs(repository: Repository, code_ref: str, expected_tip: str) -> str:
    if repository.require_direct_ref(repository.ref) != expected_tip:
        raise AdoptionConflict("The live planning ref differs from the expected tip.")
    return repository.require_direct_ref(code_ref)


def prepare_repository_adoption(
    repository: Repository,
    expected_tip: str,
    *,
    code_ref: str,
    template_path: Path | None = None,
    retained_path: Path | None = None,
    deviations: tuple[str, ...] = (),
) -> AdoptionProposal:
    """Select committed authority or record an exact private proposal under the bootstrap lock."""
    if _OID.fullmatch(expected_tip) is None:
        raise ValueError("Adoption preparation requires an exact commit object ID.")
    repository.validate_ref_name(code_ref)
    if not code_ref.startswith("refs/heads/") or code_ref == repository.ref:
        raise ValueError("Adoption needs a distinct local code default branch.")
    state = state_directory(repository)
    with STATE_FILESYSTEM.lock(state / "ref-mutation.lock"):
        installation = adoption_installation(repository)
        policy_ref = code_ref
        if installation is not None:
            anchor = installation.store
            if (
                anchor.planning_ref != repository.ref
                or anchor.code_default_ref != code_ref
            ):
                raise AdoptionConflict(
                    "The selected refs differ from the installed legacy anchor."
                )
            policy_ref = installation.validated_code_ref or code_ref
        code_revision = _observe_refs(repository, policy_ref, expected_tip)
        if (
            not repository.is_commit(code_revision)
            or repository.is_ancestor(
                code_revision, repository.require_direct_ref(policy_ref)
            )
            is not True
        ):
            raise AdoptionConflict("Unverified code default ancestry.")
        inventory = inventory_v0(expected_tip, reader=repository)
        if (
            installation is not None
            and inventory.legacy_root != installation.store.root_commit
        ):
            raise AdoptionConflict(
                "The selected root differs from the installed legacy anchor."
            )
        code_tree = repository.commit_tree_oid(code_revision)
        committed = select_config(repository, code_tree)
        if committed is not None:
            configuration = _configuration(committed.content)
        elif template_path is None:
            raise ValueError("Supply a complete C07 configuration template.")

        if installation is not None and (
            committed is None
            or configuration.store.legacy_root is None
            or configuration.store.uuid != installation.store.store_uuid
        ):
            raise AdoptionConflict(
                "The declaration disagrees with the installed legacy anchor."
            )
        if committed is not None and configuration.store.legacy_root is not None:
            proposal = prepare_adoption(
                inventory,
                expected_tip,
                configuration=configuration,
                planning_ref=repository.ref,
                code_revision=code_revision,
                declaration_hash=committed.digest,
            )
            if _observe_refs(repository, policy_ref, expected_tip) != code_revision:
                raise AdoptionConflict(
                    "The code default changed during declaration selection."
                )
            return proposal

        if template_path is not None and (
            committed is None or committed.path == ".aitm.toml"
        ):
            configuration = _configuration(STATE_FILESYSTEM.read(template_path))
        if configuration.store.legacy_root is not None:
            raise ValueError(
                "A local template cannot select a committed legacy declaration."
            )

        journal = state / f"adoption-v0-{inventory.legacy_root}.json"
        try:
            prior = AdoptionProposal.model_validate_json(STATE_FILESYSTEM.read(journal))
            _validate_retained(prior, inventory.legacy_root)
        except FileNotFoundError:
            prior = None
        imported = None
        if retained_path is not None:
            imported = AdoptionProposal.model_validate_json(
                STATE_FILESYSTEM.read(retained_path)
            )
            _validate_retained(imported, inventory.legacy_root)
            if prior is not None and imported.store_uuid != prior.store_uuid:
                raise AdoptionConflict(
                    "The imported identity disagrees with the private journal."
                )

        previous = prior or imported
        proposal = prepare_adoption(
            inventory,
            expected_tip,
            configuration=configuration,
            planning_ref=repository.ref,
            retained=previous,
            deviations=deviations,
            code_revision=code_revision,
        )
        if _observe_refs(repository, policy_ref, expected_tip) != code_revision:
            raise AdoptionConflict(
                "The code default changed during proposal preparation."
            )
        if previous is not None:
            if previous.expected_tip == expected_tip:
                previous_config = previous.configuration.model_dump(
                    exclude={"store": {"branch"}}
                )
                proposed_config = proposal.configuration.model_dump(
                    exclude={"store": {"branch"}}
                )
                if previous_config != proposed_config:
                    raise AdoptionConflict(
                        "The same tip already has a different private proposal."
                    )
                if prior is not None and previous.planning_ref == repository.ref:
                    return prior
            elif not repository.is_ancestor(previous.expected_tip, expected_tip):
                raise AdoptionConflict(
                    "The proposed tip does not advance the retained legacy tip."
                )

        _atomic_write(journal, proposal.model_dump(mode="json", by_alias=True))
        return proposal

"""Import only generation-bound authored data through Core's normal store service."""

from dataclasses import dataclass, replace
from json import loads
from pathlib import Path, PurePosixPath
from typing import Iterable
from uuid import uuid4

from aitm_core.documents import _GENERATED_KEYS, _parse, canonicalize
from aitm_core.entities import entity_matches, validate_entity_authorship
from aitm_core.events import core_reducers, fold
from aitm_core.models.attempts import BindingPurpose
from aitm_core.models.binding import Binding, EntityRef, StoryRef, allows_authored
from aitm_core.models.common import CommandResult, LocalOutcome, PublicationOutcome
from aitm_core.models.documents import DocumentSchema
from aitm_core.models.events import EventActor
from aitm_core.models.operations import (
    AuthorityOrigin,
    BlobWrite,
    FinalizationIntent,
    Operation,
    OperationCategory,
    OperationOwner,
    ReadExpectation,
    RelatedWriteSet,
    WriteAuthorization,
    repository_path,
    story_event_path,
)
from aitm_core.reducers.evidence import qualify_deliverable_holder
from aitm_core.rules.trips import current_attempt
from aitm_core.services import (
    INSTALLED_ATTEMPT_PREFLIGHT,
    INSTALLED_PENDING_ACTIONS,
    ServicePorts,
    mutate,
    preflight_policy,
)
from aitm_core.store.backend import Blobs, Snapshot
from aitm_core.store.continuity import ContinuityStatus
from aitm_core.store.gate import _atomic_write
from aitm_core.store.objects import GitCommandError
from aitm_core.store.publication import PublicationStatus, Publisher
from aitm_core.store.reconcile import Resolution, reconcile
from aitm_core.store.workspace import (
    BindingConflict,
    Workspace,
    digest,
)

CATEGORIES = {("workspace-sync", 1): OperationCategory.AUTHORED_SYNC}


@dataclass(frozen=True, slots=True)
class PathSelection:
    paths: tuple[str, ...] = ()
    deletions: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class SyncResult:
    command: CommandResult
    binding: Binding
    changed: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class UnbindResult(SyncResult):
    """Return the sync outcome with the binding's final release disposition."""


def _select(binding: Binding, selected: PathSelection) -> tuple[str, ...]:
    if binding.purpose == BindingPurpose.EVIDENCE:
        raise ValueError("Evidence-only bindings have no authored sync authority.")
    allowed = {item.path for item in binding.paths}
    paths = tuple(dict.fromkeys((*selected.paths, *selected.deletions)))
    for path in paths:
        repository_path(path)
        if path not in allowed or not allows_authored(binding.scope, path):
            raise ValueError(f"Unbound or non-authored selection {path}.")
    return paths or tuple(sorted(allowed))


def _validate_authored(
    binding: Binding, path: str, previous: bytes | None, content: bytes
) -> None:
    if isinstance(binding.scope, EntityRef):
        if path == binding.scope.document:
            content.decode("utf-8")
            validate_entity_authorship(binding.scope, previous, content)
        return
    if not path.endswith(".md"):
        return
    content.decode("utf-8")
    typed = content.startswith((b"---\n", b"---\r\n"))
    typed_before = previous is not None and previous.startswith((b"---\n", b"---\r\n"))
    if not typed and not typed_before:
        return
    if not typed:
        raise ValueError(f"Cannot strip authored document identity at {path}.")
    parsed = _parse(content)
    canonicalize(content, DocumentSchema())
    if (
        isinstance(binding.scope, StoryRef)
        and parsed.header["story"] != binding.scope.story
    ):
        raise ValueError(f"Authored document belongs to another story at {path}.")
    prior_header = _parse(previous).header if typed_before else {}
    for key in _GENERATED_KEYS:
        if parsed.header.get(key) != prior_header.get(key):
            raise ValueError(
                f"Generated field {key} cannot be written by sync at {path}."
            )
    if typed_before and parsed.header.get("role") != prior_header.get("role"):
        raise ValueError(f"Document role is immutable at {path}.")


def _diagnostics(
    binding: Binding, current: Snapshot, workspace: Workspace
) -> tuple[str, ...]:
    root = Path(binding.worktree)
    if isinstance(binding.scope, StoryRef):
        prefix = PurePosixPath(story_event_path(binding.scope.story)).parent.as_posix()
    else:
        prefix = str(PurePosixPath(binding.scope.document).parent)
    known = {entry.path for entry in binding.paths}

    others = tuple(
        path
        for path in workspace.filesystem.list_files(root, prefix)
        if path not in known
    )
    valid = []
    evidence = []
    for path in others:
        try:
            normalized = repository_path(path)
            normalized.encode("utf-8")
        except (ValueError, UnicodeError):
            evidence.append(
                "Ignored an unbound workspace path with an unsupported name."
            )
        else:
            valid.append(normalized)
    others = tuple(valid)
    committed = workspace.repo.read_blobs(current.tree, others)
    for path in others:
        try:
            actual = workspace.filesystem.read(root, path)
        except BindingConflict:
            actual = object()
        if actual != committed[path]:
            evidence.append(f"Ignored unbound workspace path {path}.")
    return tuple(evidence)


def _recovery(
    workspace: Workspace,
    binding: Binding,
    versions: dict[str, tuple[bytes | None, bytes | None]],
    identity: str,
) -> Path:
    root = workspace.state / "sync-recovery" / binding.identity / identity
    workspace.sync_receipts.create_directory(root)
    manifest = {}
    for path, (local, shared) in versions.items():
        for label, data in (("local", local), ("shared", shared)):
            if data is not None:
                workspace.filesystem.materialize(root, f"{label}/{path}", data)
        manifest[path] = {"local": digest(local), "shared": digest(shared)}
    _atomic_write(
        root / "receipt.json",
        {
            "binding": binding.identity,
            "generation": binding.generation,
            "paths": manifest,
        },
        filesystem=workspace.sync_receipts,
    )
    return root


def _receipt(workspace: Workspace, binding: Binding) -> Path:
    return (
        workspace.state
        / "sync-pending"
        / f"{binding.identity}-{binding.generation}.json"
    )


def _registered_write_denial(workspace, binding, snapshot, writes):
    if (
        binding.purpose != BindingPurpose.DELIVERABLE
        or not isinstance(binding.scope, StoryRef)
        or not writes
    ):
        return None
    repo = workspace.repo
    event = story_event_path(binding.scope.story)
    unavailable = (LocalOutcome.UNAVAILABLE, "deliverable-registration-unavailable")
    try:
        raw = repo.read_blobs(snapshot.tree, (event,))[event]
        if not raw:
            return unavailable
        state = fold(raw.splitlines(keepends=True), core_reducers())
        life = state.domains["lifecycle"]
        attempt = current_attempt(state)
        if life.kind != "spike" or attempt is None or attempt.closed:
            return None
        registrations = tuple(
            item
            for item in life.deliverables.values()
            if item.attempt == attempt.started.attempt
        )
        selected = tuple(item for item in registrations if item.path in writes)
        if not selected:
            return None
        if len(registrations) != 1 or not qualify_deliverable_holder(
            state,
            binding,
            authority_store=workspace.installation.store.store_uuid,
            authority_ref=repo.ref,
        ):
            return unavailable
        (item,) = selected
        observed = state.domains["evidence"].deliverable_registration_events
        if len(observed.get(item.deliverable_id, ())) != 1 or not repo.has_regular_blob(
            snapshot.tree, item.path
        ):
            return unavailable
        retained = repo.read_blobs(snapshot.tree, (item.path,))[item.path]
        if digest(retained) != item.raw_digest:
            return unavailable
        if writes[item.path] != retained:
            return LocalOutcome.REFUSED, "deliverable-registration-immutable"
    except (GitCommandError, OSError, ValueError):
        return unavailable
    return None


def _ports(binding: Binding, ports: ServicePorts, workspace: Workspace) -> ServicePorts:
    allowed = {item.path for item in binding.paths}

    def authorize(owner: OperationOwner, change: RelatedWriteSet) -> WriteAuthorization:
        accepted = (
            owner.binding == binding.identity
            and owner.generation == binding.generation
            and owner.actor.session == binding.session
            and owner.extension is None
            and not change.events
            and all(
                item.path in allowed and allows_authored(binding.scope, item.path)
                for item in change.writes
            )
        )
        reason = None if accepted else "Outside the active authored binding."
        if accepted and binding.purpose == BindingPurpose.DELIVERABLE and change.writes:
            denial = _registered_write_denial(
                workspace,
                binding,
                workspace.repo.tip(),
                {item.path: item.content for item in change.writes},
            )
            if denial is not None:
                accepted, reason = False, denial[1]
        return WriteAuthorization(
            allowed=accepted,
            origin=AuthorityOrigin.REGISTERED,
            reason=reason,
        )

    return replace(ports, write_authorization=authorize)


def _operation(
    binding: Binding,
    policy: str,
    shared: dict[str, bytes | None],
    writes: dict[str, bytes | None],
    identity: str,
) -> Operation:
    reads = tuple(
        ReadExpectation(path=path, digest=digest(data))
        for path, data in sorted(shared.items())
    )
    return Operation(
        operation_id=identity,
        owner=OperationOwner(
            actor=EventActor(kind="tool", harness="aitm-cli", session=binding.session),
            binding=binding.identity,
            generation=binding.generation,
        ),
        policy_digest=policy,
        category=OperationCategory.AUTHORED_SYNC,
        intent=FinalizationIntent(
            kind="workspace-sync",
            version=1,
            related_preconditions=reads,
            payload=b"explicit bound authored selection",
        ),
        change=RelatedWriteSet(
            read_set=reads,
            writes=tuple(
                BlobWrite(path=path, content=data)
                for path, data in sorted(writes.items())
            ),
        ),
    )


def _verify(workspace: Workspace, binding: Binding) -> Binding:
    return workspace.require(
        binding.scope, binding.identity, binding.generation, binding.session
    )


def _pin(workspace: Workspace, binding: Binding, paths: Iterable[str]) -> Binding:
    current = workspace.repo.tip()
    paths = set(paths)
    data = workspace.repo.read_blobs(current.tree, tuple(sorted(paths)))
    updated = tuple(
        item.model_copy(
            update={"digest": digest(data[item.path]), "revision": current.revision}
        )
        if item.path in paths
        and workspace.filesystem.read(Path(binding.worktree), item.path)
        == data[item.path]
        else item
        for item in binding.paths
    )
    value = binding.model_copy(update={"paths": updated})
    workspace.persist(value)
    return value


def _actions[T: SyncResult](workspace: Workspace, result: T, ports: ServicePorts) -> T:
    command = result.command
    if (
        command.local != LocalOutcome.COMPLETED
        or command.publication == PublicationOutcome.PENDING
    ):
        return result
    runner = ports.action_retry
    if runner is INSTALLED_PENDING_ACTIONS:
        if not isinstance(result.binding.scope, StoryRef):
            return result
        from aitm_core.machine.actions import ActionRunner

        runner = ActionRunner(workspace.installation, result.binding.scope.story, ports)
    return replace(result, command=_run_actions(runner, workspace.repo.tip(), command))


def _run_actions(
    runner: object, snapshot: Snapshot, command: CommandResult
) -> CommandResult:
    if not callable(runner):
        return command.model_copy(
            update={
                "evidence": (
                    *command.evidence,
                    "Pending action runner is unavailable.",
                ),
                "pending": tuple(dict.fromkeys((*command.pending, "action-retry"))),
            }
        )
    try:
        results = runner(snapshot)
    except (OSError, RuntimeError, ValueError) as error:
        return command.model_copy(
            update={
                "evidence": (
                    *command.evidence,
                    f"Pending action runner failed after the store result. {error}",
                ),
                "pending": tuple(dict.fromkeys((*command.pending, "action-retry"))),
            }
        )
    return command.model_copy(
        update={
            "evidence": (
                *command.evidence,
                *(line for result in results for line in result.evidence),
            ),
            "pending": tuple(
                dict.fromkeys(
                    (
                        *command.pending,
                        *(item for result in results for item in result.pending),
                        *(
                            f"action:{result.operation_id}"
                            for result in results
                            if result.local != LocalOutcome.COMPLETED
                            or result.publication == PublicationOutcome.PENDING
                        ),
                    )
                )
            ),
        }
    )


def _retry_pending(
    workspace: Workspace, binding: Binding, ports: ServicePorts, authority=None
) -> SyncResult | None:
    pending = _receipt(workspace, binding)
    try:
        content = workspace.sync_receipts.read(pending)
    except FileNotFoundError:
        return None
    data = loads(content)
    identity = data["operation"]
    publisher = Publisher(
        workspace.installation, _ports(binding, ports, workspace), CATEGORIES
    )
    operation = publisher.request(identity)
    if (
        operation.owner.binding != binding.identity
        or operation.owner.generation != binding.generation
    ):
        raise BindingConflict("Pending publication belongs to a stale binding.")
    if authority is not None and binding.purpose == BindingPurpose.DELIVERABLE:
        shared = authority.views.shared
        stable = (
            workspace.repo.read_tree(shared.valid_tip)
            if shared is not None
            and shared.status == ContinuityStatus.VERIFIED
            and shared.valid_tip is not None
            else None
        )
        if stable is None or publisher.record(stable, operation) is None:
            proposed = {entry.path: entry.content for entry in operation.change.writes}
            for snapshot in (workspace.repo.tip(), stable):
                if snapshot is None:
                    continue
                denial = _registered_write_denial(
                    workspace, binding, snapshot, proposed
                )
                if denial is not None:
                    return SyncResult(
                        CommandResult(
                            operation_id=identity,
                            local=denial[0],
                            evidence=(denial[1],),
                        ),
                        binding,
                    )
    result = publisher.publish(identity)
    if result.status != PublicationStatus.PUBLISHED:
        if result.recovery_ref is not None and result.recovery_ref != data.get(
            "recovery"
        ):
            _atomic_write(
                pending,
                {"operation": identity, "recovery": result.recovery_ref},
                filesystem=workspace.sync_receipts,
            )
        return SyncResult(
            CommandResult(
                operation_id=identity,
                local=LocalOutcome.COMPLETED
                if result.local_completed
                else LocalOutcome.CONFLICT,
                publication=PublicationOutcome.PENDING,
                pending=("publication",),
                evidence=(result.reason or "Bound publication remains pending.",),
                recovery=result.recovery_ref,
            ),
            binding,
        )
    updated = _pin(
        workspace, binding, (write.path for write in operation.change.writes)
    )
    workspace.sync_receipts.remove(pending)
    return SyncResult(
        CommandResult(
            operation_id=identity,
            local=LocalOutcome.COMPLETED,
            publication=PublicationOutcome.VERIFIED,
            evidence=("Verified the retained authored publication.",),
        ),
        updated,
        tuple(write.path for write in operation.change.writes),
    )


def _entity_source(workspace: Workspace, binding: Binding, snapshot: Snapshot) -> Blobs:
    scope = binding.scope
    if not isinstance(scope, EntityRef):
        return {}
    pinned = workspace.repo.read_blobs(snapshot.tree, (scope.document,))
    if not entity_matches(scope, pinned[scope.document]):
        raise BindingConflict(
            "The entity is finalized or its document identity has changed."
        )
    return pinned


def _sync(
    workspace: Workspace, binding: Binding, selected: PathSelection, ports: ServicePorts
) -> SyncResult:
    from aitm_core.rules.provisional_plan import ProvisionalPlanIntake, plan_path

    identity = uuid4().hex
    paths = _select(binding, selected)
    provisional_path = (
        paths[0]
        if binding.purpose == BindingPurpose.PLANNING
        and len(paths) == 1
        and selected.paths == paths
        and not selected.deletions
        and plan_path(paths[0])
        else None
    )
    if (
        isinstance(binding.scope, EntityRef)
        and binding.scope.document in selected.deletions
    ):
        raise BindingConflict("Finalize the entity to remove its canonical document.")
    authority = preflight_policy(workspace.installation, ports=ports)
    if authority.outcome != LocalOutcome.COMPLETED or authority.policy is None:
        return SyncResult(
            CommandResult(
                operation_id=identity,
                local=LocalOutcome.INTEGRITY_ERROR,
                publication=authority.publication,
                evidence=authority.evidence,
            ),
            binding,
        )
    repo = workspace.repo
    current = repo.tip()
    if authority.views.planning.observed_commit != current.revision:
        raise BindingConflict("The planning view changed while authoring was pinned.")
    if (
        isinstance(binding.scope, StoryRef)
        and ports.attempt_preflight is INSTALLED_ATTEMPT_PREFLIGHT
    ):
        from aitm_core.models.operations import PreflightOutcome
        from aitm_core.store.backend import OperationContext, _preflight, _read_attempts

        event = story_event_path(binding.scope.story)
        pinned = repo.read_blobs(current.tree, (event,))
        attempts = _read_attempts(pinned)
        if attempts:
            probe = _operation(
                binding, authority.policy.source.digest, pinned, {}, identity
            )
            checked = _preflight(
                OperationContext(probe, current, attempts),
                replace(
                    ports,
                    attempt_installation=workspace.installation,
                    provisional_plan=ProvisionalPlanIntake(
                        workspace,
                        authority,
                        current,
                        probe.owner,
                        probe,
                        provisional_path,
                        sync_probe=True,
                    )
                    if provisional_path is not None
                    else None,
                ),
            )
            if checked.outcome in {
                PreflightOutcome.BLOCKED,
                PreflightOutcome.UNAVAILABLE,
            }:
                return SyncResult(
                    CommandResult(
                        operation_id=identity,
                        local=LocalOutcome.REFUSED
                        if checked.outcome == PreflightOutcome.BLOCKED
                        else LocalOutcome.UNAVAILABLE,
                        evidence=(
                            checked.reason or "Attempt preflight did not admit sync.",
                        ),
                    ),
                    binding,
                )
            if repo.tip() != current:
                return SyncResult(
                    CommandResult(
                        operation_id=identity,
                        local=LocalOutcome.CONFLICT,
                        evidence=(
                            "The attempt observation advanced planning. Retry sync.",
                        ),
                    ),
                    binding,
                )
    retried = _retry_pending(workspace, binding, ports, authority)
    if retried is not None:
        return retried
    shared = {
        **repo.read_blobs(current.tree, paths),
        **_entity_source(workspace, binding, current),
    }
    evidence = _diagnostics(binding, current, workspace)
    base = {item.path: item.digest for item in binding.paths}
    root = Path(binding.worktree)
    conflicts = {}
    writes = {}
    for path in paths:
        local = workspace.filesystem.read(root, path)
        if path in selected.deletions and local is not None:
            return SyncResult(
                CommandResult(
                    operation_id=identity,
                    local=LocalOutcome.REFUSED,
                    evidence=(
                        *evidence,
                        f"Remove the workspace file before selecting its deletion at {path}.",
                    ),
                ),
                binding,
            )
        if local == shared[path] or digest(local) == base[path]:
            continue
        denial = _registered_write_denial(workspace, binding, current, {path: local})
        if denial is not None:
            return SyncResult(
                CommandResult(
                    operation_id=identity, local=denial[0], evidence=(denial[1],)
                ),
                binding,
            )
        if local is None and path not in selected.deletions:
            return SyncResult(
                CommandResult(
                    operation_id=identity,
                    local=LocalOutcome.REFUSED,
                    evidence=(
                        *evidence,
                        f"Deletion requires explicit selection for {path}.",
                    ),
                ),
                binding,
            )
        if digest(shared[path]) != base[path]:
            conflicts[path] = (local, shared[path])
            continue
        if local is not None:
            _validate_authored(binding, path, shared[path], local)
        writes[path] = local
    if conflicts:
        saved = _recovery(workspace, binding, conflicts, identity)
        return SyncResult(
            CommandResult(
                operation_id=identity,
                local=LocalOutcome.CONFLICT,
                evidence=(*evidence, "Authored bases changed. Preserved both bodies."),
                recovery=str(saved),
            ),
            binding,
        )
    if not writes:
        updated = _pin(workspace, binding, paths)
        return SyncResult(
            CommandResult(
                operation_id=identity,
                local=LocalOutcome.COMPLETED,
                evidence=(*evidence, "No selected authored changes."),
            ),
            updated,
        )
    if isinstance(binding.scope, StoryRef):
        event = story_event_path(binding.scope.story)
        shared.update(repo.read_blobs(current.tree, (event,)))
    operation = _operation(
        binding, authority.policy.source.digest, shared, writes, identity
    )
    if provisional_path is not None:
        ports = replace(
            ports,
            provisional_plan=ProvisionalPlanIntake(
                workspace,
                authority,
                current,
                operation.owner,
                operation,
                provisional_path,
            ),
        )
    result = mutate(
        workspace.installation,
        operation,
        current,
        ports=_ports(binding, ports, workspace),
        categories=CATEGORIES,
    )
    command = result.command.model_copy(
        update={"evidence": (*result.command.evidence, *evidence)}
    )
    if command.local != LocalOutcome.COMPLETED:
        return SyncResult(command, binding)
    if command.publication == PublicationOutcome.PENDING:
        _atomic_write(
            _receipt(workspace, binding),
            {"operation": identity, "recovery": command.recovery},
            filesystem=workspace.sync_receipts,
        )
        command = command.model_copy(
            update={"pending": (*command.pending, "publication")}
        )
    else:
        binding = _pin(workspace, binding, writes)
    return SyncResult(command, binding, tuple(writes))


def sync(
    workspace: Workspace,
    binding: Binding,
    selected: PathSelection,
    *,
    ports: ServicePorts | None = None,
) -> SyncResult:
    ports = ports or ServicePorts()
    with workspace.lock():
        result = _sync(workspace, _verify(workspace, binding), selected, ports)
    return _actions(workspace, result, ports)


def unbind(
    workspace: Workspace,
    binding: Binding,
    selected: PathSelection = PathSelection(),
    *,
    ports: ServicePorts | None = None,
) -> UnbindResult:
    ports = ports or ServicePorts()
    result = _unbind(workspace, binding, selected, ports=ports)
    if binding.purpose == BindingPurpose.EVIDENCE:
        return result
    return _actions(workspace, result, ports)


def _unbind(
    workspace: Workspace,
    binding: Binding,
    selected: PathSelection,
    *,
    ports: ServicePorts,
) -> UnbindResult:
    with workspace.lock():
        binding = _verify(workspace, binding)
        if binding.purpose == BindingPurpose.EVIDENCE:
            if selected.paths or selected.deletions:
                raise ValueError(
                    "Evidence-only bindings have no authored sync authority."
                )
            closed = binding.model_copy(update={"active": False})
            workspace.persist(closed)
            return UnbindResult(
                CommandResult(
                    operation_id=uuid4().hex,
                    local=LocalOutcome.COMPLETED,
                    evidence=("Released the evidence-only binding.",),
                ),
                closed,
            )
        result = _sync(workspace, binding, selected, ports)
        outcome = UnbindResult(result.command, result.binding, result.changed)
        if (
            outcome.command.local != LocalOutcome.COMPLETED
            or outcome.command.publication == PublicationOutcome.PENDING
        ):
            return outcome
        remaining = Path(binding.worktree)
        if any(
            digest(workspace.filesystem.read(remaining, item.path)) != item.digest
            for item in outcome.binding.paths
        ):
            return replace(
                outcome,
                command=outcome.command.model_copy(
                    update={
                        "local": LocalOutcome.CONFLICT,
                        "evidence": (
                            *outcome.command.evidence,
                            "Unselected authored changes remain. The binding stays active.",
                        ),
                    }
                ),
            )
        closed = outcome.binding.model_copy(update={"active": False})
        workspace.persist(closed)
        return replace(outcome, binding=closed)


def reconcile_sync(
    workspace: Workspace,
    binding: Binding,
    original_id: str,
    retained: str | None,
    expected_shared: str | None,
    selected: PathSelection,
    resolve: bool,
    *,
    ports: ServicePorts | None = None,
) -> SyncResult:
    ports = ports or ServicePorts()
    result = _reconcile_sync(
        workspace,
        binding,
        original_id,
        retained,
        expected_shared,
        selected,
        resolve,
        ports=ports,
    )
    return _actions(workspace, result, ports)


def _reconcile_sync(
    workspace: Workspace,
    binding: Binding,
    original_id: str,
    retained: str | None,
    expected_shared: str | None,
    selected: PathSelection,
    resolve: bool,
    *,
    ports: ServicePorts,
) -> SyncResult:
    with workspace.lock():
        binding = _verify(workspace, binding)
        repo = workspace.repo
        publisher = Publisher(
            workspace.installation, _ports(binding, ports, workspace), CATEGORIES
        )
        original = publisher.request(original_id)
        paths = {row.path for row in original.change.writes}
        selected_paths = (
            _select(binding, selected)
            if selected.paths or selected.deletions
            else _select(binding, PathSelection(tuple(sorted(paths))))
        )
        if (
            original.intent.kind != "workspace-sync"
            or original.owner.binding != binding.identity
            or original.owner.generation != binding.generation
            or not paths
            or paths != set(selected_paths)
        ):
            raise BindingConflict(
                "The retained operation does not match the selected bound scope."
            )
        authority = preflight_policy(workspace.installation, ports=ports)
        frontier = authority.views.shared
        if (
            authority.outcome != LocalOutcome.COMPLETED
            or authority.policy is None
            or frontier is None
            or frontier.status != ContinuityStatus.VERIFIED
            or frontier.valid_tip is None
            or (expected_shared is not None and frontier.valid_tip != expected_shared)
        ):
            raise BindingConflict(
                "Reconciliation requires the current verified shared tip."
            )
        if retained is None:
            intent = loads(workspace.sync_receipts.read(_receipt(workspace, binding)))
            reference = intent.get("recovery")
            if intent.get("operation") != original_id or not isinstance(reference, str):
                raise BindingConflict(
                    "No retained bound publication matches this operation."
                )
            if not reference.startswith("refs/aitm/recovery/"):
                raise BindingConflict("The retained recovery ref is not recognized.")
            retained = repo.read_exact_ref(reference)
        kept = repo.read_tree(retained)
        published = repo.read_tree(frontier.valid_tip)
        retained_ref = publisher._recovery_ref(kept.revision)
        if (
            repo.read_exact_ref(retained_ref) != kept.revision
            or publisher.record(kept, original) is None
        ):
            raise BindingConflict(
                "The retained revision does not contain the original operation."
            )
        saved = repo.read_blobs(kept.tree, tuple(sorted(paths)))
        shared = repo.read_blobs(published.tree, tuple(sorted(paths)))
        identity = uuid4().hex
        if not resolve:
            path = _recovery(
                workspace,
                binding,
                {key: (saved[key], shared[key]) for key in sorted(paths)},
                identity,
            )
            return SyncResult(
                CommandResult(
                    operation_id=original_id,
                    local=LocalOutcome.CONFLICT,
                    evidence=(
                        "Review both retained versions and submit the explicit scoped resolution.",
                    ),
                    recovery=str(path),
                ),
                binding,
            )
        bodies = {**shared, **_entity_source(workspace, binding, published)}
        if (
            isinstance(binding.scope, EntityRef)
            and binding.scope.document in selected.deletions
        ):
            raise BindingConflict(
                "Finalize the entity to remove its canonical document."
            )
        writes = {}
        for path in sorted(paths):
            content = workspace.filesystem.read(Path(binding.worktree), path)
            if content is not None and path in selected.deletions:
                raise BindingConflict(
                    f"Remove the workspace file before selecting its deletion at {path}."
                )
            if content is None and path not in selected.deletions:
                raise BindingConflict(
                    f"Resolution requires a body or explicit deletion for {path}."
                )
            if content is not None:
                _validate_authored(binding, path, shared[path], content)
            writes[path] = content
        if isinstance(binding.scope, StoryRef):
            event = story_event_path(binding.scope.story)
            bodies.update(repo.read_blobs(published.tree, (event,)))
        operation = _operation(
            binding, authority.policy.source.digest, bodies, writes, identity
        )
        outcome = reconcile(
            workspace.installation,
            original_id,
            Resolution(kept.revision, published.revision, operation),
            ports=_ports(binding, ports, workspace),
            categories=CATEGORIES,
        )
        if outcome.command.local != LocalOutcome.COMPLETED:
            return SyncResult(outcome.command, binding)
        if outcome.command.publication == PublicationOutcome.PENDING:
            _atomic_write(
                _receipt(workspace, binding),
                {"operation": identity, "recovery": outcome.command.recovery},
                filesystem=workspace.sync_receipts,
            )
        else:
            workspace.sync_receipts.remove(
                _receipt(workspace, binding), missing_ok=True
            )
            binding = _pin(workspace, binding, paths)
        return SyncResult(
            outcome.command,
            binding,
            tuple(sorted(paths)),
        )

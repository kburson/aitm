"""Replay retained resident actions from verified planning history."""

from collections.abc import Callable
from dataclasses import dataclass, replace
from datetime import UTC, datetime
from hashlib import sha256
from typing import Literal
from uuid import uuid4

from aitm_core.config import PolicySnapshot
from aitm_core.events import StoryState, core_reducers, fold
from aitm_core.ext.api import CapabilitySlot
from aitm_core.ext.registry import Registry, load_extensions
from aitm_core.models.common import CommandResult, LocalOutcome, PublicationOutcome
from aitm_core.models.events import EventActor, validate_envelope
from aitm_core.models.evidence import ActionCompleted, ActionFailed, ActionScope
from aitm_core.models.lifecycle import LifecycleState, WorkflowObservation
from aitm_core.models.operations import (
    AuthorityOrigin,
    EventAppend,
    FinalizationIntent,
    Operation,
    OperationCategory,
    OperationOwner,
    PreflightOutcome,
    ReadExpectation,
    RelatedWriteSet,
    WriteAuthorization,
    story_event_path,
)
from aitm_core.reducers.evidence import ActionRecord, EvidenceState
from aitm_core.relationships import EventContext
from aitm_core.rules.trips import current_attempt
from aitm_core.services import ServicePorts, mutate, preflight_policy
from aitm_core.store.backend import (
    OperationContext,
    Snapshot,
    _preflight,
    _read_attempts,
)
from aitm_core.store.continuity import ContinuityStatus
from aitm_core.store.fetch import Freshness
from aitm_core.store.installation import Installation
from aitm_core.store.publication import PublicationStatus, Publisher, ReplayConflict

PROJECTION = CapabilitySlot(
    id="core.backlog.project",
    version=1,
    kind="action",
    placements=("action",),
    execution="queued",
)


@dataclass(frozen=True, slots=True)
class ActionKey:
    story: int
    origin_operation: str
    owner: str
    action_id: str
    target_version: int
    owner_version: str

    @classmethod
    def retained(cls, story: int, scope: ActionScope) -> "ActionKey":
        return cls(story, *scope.key, scope.owner_version)


@dataclass(frozen=True, slots=True)
class ActionRequest:
    story: int
    scope: ActionScope
    frontier: Snapshot
    state: LifecycleState
    previous: ActionFailed | None
    excluded_fields: tuple[str, ...] = ()


def projection_input(life, checks):
    if "core.closeout.update-blocked" not in checks:
        return life
    return life.model_copy(
        update={
            "relationships": life.relationships.model_copy(
                update={"blocked_by": (), "blocking": ()}
            )
        }
    )


type ActionOutcome = ActionCompleted | ActionFailed
type ActionResult = CommandResult
type ActionBatchResult = tuple[ActionResult, ...]


@dataclass(frozen=True, slots=True)
class ActionAdapter:
    owner: str
    owner_version: str
    action_id: str
    target_version: int
    replay: Literal["monotonic", "fenced"]
    reconcile: Callable[[ActionRequest], ActionOutcome]


def pending_scope(
    registry: Registry,
    slot: CapabilitySlot,
    operation: str,
    attempt: str | None,
    workflow: WorkflowObservation,
) -> ActionScope:
    """Pin the reviewed workflow and both independent version coordinates."""
    namespace = slot.id.split(".", 1)[0]
    if namespace == "core":
        owner, version = "core", str(slot.version)
    else:
        manifest = next(
            (entry for entry in registry.ordered if entry.namespace == namespace),
            None,
        )
        if manifest is None:
            raise ValueError(f"The action owner is unavailable: {slot.id}.")
        owner, version = manifest.name, manifest.version
    return ActionScope(
        origin_operation=operation,
        owner=owner,
        owner_version=version,
        action_id=slot.id,
        target_version=slot.version,
        attempt=attempt,
        workflow=workflow,
    )


def _no_op(request: ActionRequest) -> ActionCompleted:
    return ActionCompleted(
        **request.scope.model_dump(),
        outcome="completed",
        proof_refs=("projection:local-no-op",),
    )


def terminal_audit(host, story, installation, repo, operation):
    from aitm_core.housekeeping.audit import audit

    scope, reader = host.housekeeping_audit(story)
    return (
        scope.mode == "hosted"
        and scope.story == story
        and scope.repo == repo
        and scope.installation == installation
        and scope.outcome not in ("open", "reopened")
        and host.published_manifest(scope, operation) is True
        and callable(getattr(reader, "drift_decisions", None))
        and audit(scope, ServicePorts(housekeeping=reader)).ok
    )


def _adapter(
    scope: ActionScope, policy: PolicySnapshot, registry: Registry, ports: ServicePorts
) -> Callable[[ActionRequest], ActionOutcome] | None:
    slot = registry.resolve(
        scope.action_id, version=scope.target_version, placement="action"
    ).registration
    if (
        not isinstance(slot, CapabilitySlot)
        or slot.execution != "queued"
        or slot.scope.state_ids
        and scope.workflow.state_id not in slot.scope.state_ids
    ):
        return None
    namespace = scope.action_id.split(".", 1)[0]
    if namespace == "core":
        if (
            scope.owner == "core"
            and scope.owner_version == str(slot.version)
            and slot == PROJECTION
            and policy.routing.issuer.backlog == "local"
        ):
            return _no_op
        if (
            scope.owner == "core"
            and scope.owner_version == str(slot.version)
            and slot == PROJECTION
            and scope.workflow.terminal
            and policy.routing.issuer.backlog == "github"
            and policy.source.path in ("aitm.default.toml", "aitm.user.toml")
        ):

            def verify(request):
                try:
                    provider = registry.extension_status(
                        "github"
                    ).registration.backlog_factory()
                    if not terminal_audit(
                        provider,
                        request.story,
                        policy.routing.store.store_uuid,
                        policy.routing.code_repository,
                        request.scope.origin_operation,
                    ):
                        raise ValueError("unconfirmed terminal audit")
                except (
                    ValueError,
                    RuntimeError,
                    KeyError,
                    TypeError,
                    AttributeError,
                ) as exc:
                    raise OSError("terminal audit unavailable") from exc
                return ActionCompleted(
                    **request.scope.model_dump(),
                    outcome="completed",
                    proof_refs=("projection:verified-readback",),
                )

            return verify
        if scope.owner != "core" or scope.owner_version != str(slot.version):
            return None
    elif not any(
        manifest.namespace == namespace
        and scope.owner in {manifest.name, manifest.namespace}
        and scope.owner_version == manifest.version
        for manifest in registry.ordered
    ):
        return None
    matches = [
        entry
        for entry in ports.resident_actions
        if entry.owner == scope.owner
        and entry.owner_version == scope.owner_version
        and entry.action_id == scope.action_id
        and entry.target_version == scope.target_version
        and entry.replay in {"monotonic", "fenced"}
    ]
    return matches[0].reconcile if len(matches) == 1 else None


def _records(state: StoryState) -> tuple[ActionRecord, ...]:
    evidence = state.domains.get("evidence")
    return (
        tuple(evidence.actions.values()) if isinstance(evidence, EvidenceState) else ()
    )


def _terminal_incarnation(raw: bytes) -> tuple[str, str | None] | None:
    for line in reversed(raw.splitlines()):
        event = validate_envelope(line)
        if event.type == "core.state.changed":
            return event.operation_id, event.data.get("attempt")
    return None


def _current(request: ActionRequest, state: StoryState, raw: bytes) -> bool:
    scope = request.scope
    if scope.workflow.terminal:
        return request.state.workflow_state == scope.workflow and _terminal_incarnation(
            raw
        ) == (scope.origin_operation, scope.attempt)
    if request.state.workflow_state.terminal:
        return False
    if scope.attempt is None:
        return True
    attempt = current_attempt(state)
    return (
        attempt is not None
        and not attempt.closed
        and attempt.started.attempt == scope.attempt
    )


@dataclass(frozen=True, slots=True)
class ActionRunner:
    installation: Installation
    story: int
    ports: ServicePorts

    def _qualified(self) -> tuple[Snapshot, PolicySnapshot] | None:
        authority = preflight_policy(self.installation, ports=self.ports)
        shared = authority.views.shared
        repo = self.installation.repository
        snapshot = repo.tip()
        if (
            authority.outcome != LocalOutcome.COMPLETED
            or authority.policy is None
            or authority.views.code_freshness
            not in {Freshness.FRESH, Freshness.LOCAL_ONLY}
            or authority.views.planning.observed_commit != snapshot.revision
            or (
                self.installation.store.planning_remote is not None
                and (
                    shared is None
                    or shared.status != ContinuityStatus.VERIFIED
                    or shared.valid_tip != snapshot.revision
                )
            )
        ):
            return None
        return snapshot, authority.policy

    def _read(self, snapshot: Snapshot) -> tuple[bytes, StoryState]:
        path = story_event_path(self.story)
        raw = self.installation.repository.read_blobs(snapshot.tree, (path,))[path]
        return raw or b"", fold((raw or b"").splitlines(keepends=True), core_reducers())

    def _hold(self, reason: str, *, local: LocalOutcome = LocalOutcome.UNAVAILABLE):
        return CommandResult(operation_id=uuid4().hex, local=local, evidence=(reason,))

    def __call__(self, snapshot: Snapshot) -> ActionBatchResult:
        return self.run_pending(snapshot)

    def run_pending(self, snapshot: Snapshot) -> ActionBatchResult:
        local_snapshot = self.installation.repository.tip()
        if local_snapshot.store != snapshot.store:
            return (self._hold("Pending actions belong to another planning store."),)
        _, local = self._read(local_snapshot)
        local_records = _records(local)
        if not local_records:
            return ()
        verified = self._qualified()
        if verified is None:
            pending_publications = tuple(
                key
                for record in local_records
                if record.results
                and self._recover_result(
                    local_snapshot,
                    key := ActionKey.retained(self.story, record.pending),
                )
            )
            if not pending_publications:
                return (
                    self._hold("Pending actions require verified planning history."),
                )
            return tuple(self.retry_action(key) for key in pending_publications)
        current, _ = verified
        if current.store != snapshot.store:
            return (self._hold("Pending actions belong to another planning store."),)
        _, state = self._read(current)
        results = []
        for record in _records(state):
            if not isinstance(record.result, ActionCompleted):
                results.append(
                    self.retry_action(ActionKey.retained(self.story, record.pending))
                )
        return tuple(results)

    def retry_action(self, key: ActionKey) -> ActionResult:
        verified = self._qualified()
        if verified is None:
            if (
                self.installation.store.planning_remote is not None
                and self._recover_result(self.installation.repository.tip(), key)
            ):
                verified = self._qualified()
            if verified is None:
                return self._hold("Pending actions require verified planning history.")
        snapshot, policy = verified
        raw, state = self._read(snapshot)
        record = next(
            (
                row
                for row in _records(state)
                if ActionKey.retained(self.story, row.pending) == key
            ),
            None,
        )
        life = state.domains.get("lifecycle")
        if record is None or not isinstance(life, LifecycleState):
            return self._hold(
                "No retained action matches that exact key.", local=LocalOutcome.REFUSED
            )
        result = record.result
        if isinstance(result, ActionCompleted):
            return CommandResult(
                operation_id=key.origin_operation,
                local=LocalOutcome.COMPLETED,
                publication=(
                    PublicationOutcome.VERIFIED
                    if self.installation.store.planning_remote is not None
                    else PublicationOutcome.NOT_APPLICABLE
                ),
                evidence=result.proof_refs,
            )
        request = ActionRequest(self.story, record.pending, snapshot, life, result)
        if not _current(request, state, raw):
            return self._hold(
                "The retained action's attempt or terminal incarnation has changed."
            )
        # Resolve from the current admitted configuration, even when a batch began
        # under an older policy.
        registry = load_extensions(
            policy, self.ports.extension_declarations, builtins=(PROJECTION,)
        )
        reconcile = _adapter(record.pending, policy, registry, self.ports)
        if reconcile is None:
            return self._hold(
                "The retained action version or replay-safe adapter is unavailable."
            )
        path = story_event_path(self.story)
        reads = (ReadExpectation(path=path, digest=sha256(raw).hexdigest()),)
        operation = Operation(
            operation_id=uuid4().hex,
            owner=OperationOwner(
                actor=EventActor(kind="tool", harness="aitm-action-runner")
            ),
            policy_digest=policy.source.digest,
            category=OperationCategory.NORMAL,
            intent=FinalizationIntent(
                kind="core.action.result",
                version=1,
                related_preconditions=reads,
                payload=record.pending.model_dump_json().encode(),
            ),
            change=RelatedWriteSet(read_set=reads),
        )
        preflight = _preflight(
            OperationContext(operation, snapshot, _read_attempts({path: raw})),
            replace(self.ports, attempt_installation=self.installation),
        )
        if preflight.outcome == PreflightOutcome.BLOCKED:
            return self._hold(
                preflight.reason or "Action replay was refused.",
                local=LocalOutcome.REFUSED,
            )
        if preflight.outcome == PreflightOutcome.UNAVAILABLE:
            return self._hold(preflight.reason or "Action replay is unavailable.")
        if (
            record.pending.action_id == PROJECTION.id
            and record.pending.workflow.terminal
        ):
            from json import loads

            from aitm_core.housekeeping.routes import manifest_path

            p = manifest_path(self.story, record.pending.origin_operation)
            manifest = self.installation.repository.read_blobs(snapshot.tree, (p,))[p]
            if manifest:
                checks = tuple(
                    row["decision"]["code"] for row in loads(manifest)["results"]
                )
                masked = projection_input(life, checks)
                if masked is not life:
                    request = replace(
                        request, state=masked, excluded_fields=("blocked",)
                    )
        try:
            outcome = reconcile(request)
        except OSError:
            outcome = ActionFailed(
                **record.pending.model_dump(),
                outcome="uncertain",
                proof_refs=("provider:acknowledgement-unavailable",),
            )
        if (
            not isinstance(outcome, (ActionCompleted, ActionFailed))
            or ActionScope.model_validate(
                outcome.model_dump(include=set(ActionScope.model_fields))
            )
            != record.pending
        ):
            return self._hold(
                "The provider result does not match the retained action scope."
            )
        current = self._qualified()
        if current != verified:
            return self._hold(
                "Planning or policy advanced during replay. Retry the same action key.",
                local=LocalOutcome.CONFLICT,
            )
        return self._record(snapshot, state, operation, outcome)

    def _recover_result(self, local: Snapshot, key: ActionKey) -> bool:
        """Retry a retained result publication without calling its provider."""
        if self.installation.store.planning_remote is None:
            return False
        _, state = self._read(local)
        matched = next(
            (
                item
                for item in _records(state)
                if ActionKey.retained(self.story, item.pending) == key
            ),
            None,
        )
        if matched is None or not matched.results:
            return False
        identity = next(reversed(matched.results))
        publisher = Publisher(
            self.installation,
            replace(self.ports, attempt_installation=self.installation),
        )
        try:
            operation = publisher.request(identity)
            if (
                (operation.intent.kind, operation.intent.version)
                != ("core.action.result", 1)
                or operation.intent.payload != matched.result.model_dump_json().encode()
                or publisher.record(local, operation) is None
            ):
                return False
            return publisher.publish(identity).status == PublicationStatus.PUBLISHED
        except ReplayConflict:
            return False

    def _record(
        self,
        snapshot: Snapshot,
        state: StoryState,
        operation: Operation,
        outcome: ActionOutcome,
    ) -> CommandResult:
        completed = isinstance(outcome, ActionCompleted)
        context = EventContext(
            operation.operation_id,
            operation.owner,
            datetime.now(UTC).isoformat(),
            operation.policy_digest,
        )
        event = context.encode(
            self.story,
            "core.action.completed" if completed else "core.action.failed",
            state,
            outcome,
            "action-result",
            include_null_data=True,
        )
        operation = operation.model_copy(
            update={
                "intent": operation.intent.model_copy(
                    update={"payload": outcome.model_dump_json().encode()}
                ),
                "change": operation.change.model_copy(
                    update={
                        "events": (EventAppend(story=self.story, records=(event,)),),
                    }
                ),
            }
        )

        def authorize(candidate, change):
            return WriteAuthorization(
                allowed=(candidate, change) == (operation.owner, operation.change),
                origin=AuthorityOrigin.REGISTERED,
            )

        command = mutate(
            self.installation,
            operation,
            snapshot,
            ports=replace(self.ports, write_authorization=authorize),
        ).command
        if command.local == LocalOutcome.COMPLETED and not completed:
            return command.model_copy(
                update={
                    "local": LocalOutcome.REFUSED
                    if outcome.outcome == "failed"
                    else LocalOutcome.UNAVAILABLE,
                    "evidence": (*command.evidence, *outcome.proof_refs),
                }
            )
        return command.model_copy(
            update={"evidence": (*command.evidence, *outcome.proof_refs)}
        )

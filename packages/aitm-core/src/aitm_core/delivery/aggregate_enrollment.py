"""Prospectively register the managed producer for an accepted native epic roster."""

from dataclasses import replace
from hashlib import sha256
from pathlib import PurePosixPath
from uuid import UUID

import rfc8785
from pydantic import model_validator

from aitm_core.aggregation import PinnedScope, pin_aggregate_scope
from aitm_core.delivery.dispatch_ledger import (
    Digest,
    DispatchHold,
    DispatchLedger,
    Identity,
    ObjectID,
    Positive,
)
from aitm_core.delivery.source_inventory import cycle_first_sequence
from aitm_core.events import core_reducers, fold
from aitm_core.machine.guards import GuardCall
from aitm_core.machine.obligations import HOSTED_DELIVERY
from aitm_core.machine.profile import WorkflowEdge
from aitm_core.models.attempts import BindingPurpose
from aitm_core.models.common import LocalOutcome, PublicationOutcome
from aitm_core.models.events import EventActor, validate_envelope
from aitm_core.models.operations import (
    AuthorityOrigin,
    BlobWrite,
    FinalizationIntent,
    Operation,
    OperationCategory,
    OperationFact,
    OperationOwner,
    ReadExpectation,
    RelatedWriteSet,
    WriteAuthorization,
    story_event_path,
)
from aitm_core.reviews.activation import ReviewAuthority
from aitm_core.services import mutate, preflight_policy
from aitm_core.setup.journal import state_directory
from aitm_core.store.continuity import ContinuityStatus
from aitm_core.store.git_backend import _Record, _record_path


class AggregateEnrollment(OperationFact):
    store: Identity
    project: UUID
    story: Positive
    cycle: UUID
    planning_commit: ObjectID
    cycle_first_sequence: Positive
    policy: Digest
    workflow: Digest
    binding: Identity
    session: Identity
    generation: Positive
    children: tuple[tuple[Positive, UUID], ...]

    @property
    def operation(self) -> str:
        return sha256(
            rfc8785.dumps(
                (
                    "aitm.aggregate-enroll/v1",
                    self.store,
                    str(self.project),
                    self.story,
                    str(self.cycle),
                )
            )
        ).hexdigest()

    @property
    def path(self) -> str:
        return str(
            PurePosixPath(story_event_path(self.story)).parent
            / "evidence"
            / "aggregate-enrollment"
            / (self.operation + ".json")
        )

    @property
    def content(self) -> bytes:
        return self.model_dump_json().encode()

    @model_validator(mode="after")
    def check_roster(self):
        numbers = [child[0] for child in self.children]
        if not numbers or numbers != sorted(set(numbers)) or self.story in numbers:
            raise ValueError(
                "Aggregate enrollment needs a unique accepted direct-child roster."
            )
        return self


def _preimage(repo, snapshot, enrollment: AggregateEnrollment):
    path = story_event_path(enrollment.story)
    raw = repo.read_blobs(snapshot.tree, (path,))[path]
    if not raw:
        raise DispatchHold("The epic source journal is unavailable.")
    rows = tuple(validate_envelope(line) for line in raw.splitlines(keepends=True))
    state = fold(rows, core_reducers())
    life = state.domains.get("lifecycle")
    if (
        state.story_id != enrollment.story
        or life is None
        or life.kind != "epic"
        or life.workflow_state.state_id != "plan"
        or life.workflow_state.revision != enrollment.workflow
        or cycle_first_sequence(rows) != enrollment.cycle_first_sequence
    ):
        raise DispatchHold(
            "Aggregate enrollment requires the same pre-pickup native epic."
        )
    paths = (
        *(doc.path for doc in life.accepted_documents.values()),
        *(story_event_path(number) for number in life.relationships.children),
    )
    blobs = repo.read_blobs(snapshot.tree, paths)
    call = GuardCall(
        HOSTED_DELIVERY.terminal_guard,
        1,
        "edge",
        snapshot,
        life,
        WorkflowEdge.model_validate({"from": "plan", "to": "dev"}),
        blobs,
        enrollment.policy,
    )
    scope = pin_aggregate_scope(call)
    if (
        not isinstance(scope, PinnedScope)
        or {child.life.story_id for child in scope.children.values()}
        != {number for number, _ in enrollment.children}
        or not all(
            repo.has_regular_blob(snapshot.tree, read.path) for read in scope.reads
        )
    ):
        raise DispatchHold(
            "The managed roster does not match current accepted epic scope."
        )
    return (ReadExpectation(path=path, digest=sha256(raw).hexdigest()), *scope.reads)


def aggregate_owner(enrollment: AggregateEnrollment) -> OperationOwner:
    return OperationOwner(
        actor=EventActor(kind="tool", harness="aitm-cli", session=enrollment.session),
        binding=enrollment.binding,
        generation=enrollment.generation,
    )


def _operation(repo, snapshot, enrollment):
    reads = (
        *_preimage(repo, snapshot, enrollment),
        ReadExpectation(path=enrollment.path, digest=None),
    )
    return Operation(
        operation_id=enrollment.operation,
        owner=aggregate_owner(enrollment),
        policy_digest=enrollment.policy,
        category=OperationCategory.NORMAL,
        intent=FinalizationIntent(
            kind="delivery.aggregate-enroll",
            version=1,
            related_preconditions=reads,
            payload=enrollment.content,
        ),
        change=RelatedWriteSet(
            read_set=reads,
            writes=(BlobWrite(path=enrollment.path, content=enrollment.content),),
        ),
    )


def verify_aggregate_enrollment(repo, snapshot, enrollment: AggregateEnrollment):
    path = _record_path(enrollment.operation)
    raw = repo.read_blobs(snapshot.tree, (path,))[path]
    if not raw:
        raise DispatchHold("The epic producer has no registered enrollment operation.")
    record = _Record.model_validate_json(raw)
    origin = repo.record_origin(snapshot, path)
    original = repo.read_blobs(origin.tree, (path, enrollment.path))
    before = repo.read_tree(enrollment.planning_commit)
    previous = repo.read_blobs(before.tree, (path, enrollment.path))
    if (
        record.command.operation_id != enrollment.operation
        or record.base != enrollment.planning_commit
        or repo.parent(origin) != record.base
        or record.command.local != LocalOutcome.COMPLETED
        or record.authorization is None
        or not record.authorization.allowed
        or record.authorization.origin != AuthorityOrigin.REGISTERED
        or record.authorization.extension is not None
        or any(value is not None for value in previous.values())
        or original[path] != raw
        or original[enrollment.path] != enrollment.content
        or repo.read_blobs(snapshot.tree, (enrollment.path,))[enrollment.path]
        != enrollment.content
        or not all(
            repo.has_regular_blob(tree, item)
            for tree in (snapshot.tree, origin.tree)
            for item in (path, enrollment.path)
        )
    ):
        raise DispatchHold("Aggregate enrollment custody disagrees.")
    if record.request_digest != _operation(repo, before, enrollment).request_digest:
        raise DispatchHold(
            "Aggregate enrollment request does not match its exact preimage."
        )
    return origin


def enroll_aggregate(
    authority: ReviewAuthority, enrollment: AggregateEnrollment
) -> str:
    workspace = authority.workspace
    install = workspace.installation
    binding = authority.require()
    checked = preflight_policy(install, ports=authority.ports)
    shared = checked.views.shared
    if (
        authority.story != enrollment.story
        or binding.purpose != BindingPurpose.PLANNING
        or (binding.identity, binding.generation, binding.session)
        != (enrollment.binding, enrollment.generation, enrollment.session)
        or authority.owner != aggregate_owner(enrollment)
        or install.store.store_uuid != enrollment.store
        or checked.outcome != LocalOutcome.COMPLETED
        or checked.policy is None
        or checked.policy.source.digest != enrollment.policy
        or checked.policy.workflow.digest != enrollment.workflow
        or shared is None
        or shared.status != ContinuityStatus.VERIFIED
        or shared.valid_tip is None
        or shared.valid_tip != checked.views.planning.observed_commit
    ):
        raise DispatchHold("The current epic planning authority is unavailable.")
    repo = workspace.repo
    snapshot = repo.read_tree(shared.valid_tip)
    ledger = DispatchLedger(state_directory(install.repository))
    root = str(PurePosixPath(enrollment.path).parent)
    for path in repo.scoped_tree_path_names(snapshot.tree, root):
        retained = AggregateEnrollment.model_validate_json(
            repo.read_blobs(snapshot.tree, (path,))[path]
        )
        if retained.cycle_first_sequence != enrollment.cycle_first_sequence:
            continue
        if retained != enrollment or path != enrollment.path:
            raise DispatchHold(
                "A different managed epic producer is already registered."
            )
        ledger.producer_database(enrollment.operation)
        return verify_aggregate_enrollment(repo, snapshot, enrollment).revision
    if snapshot.revision != enrollment.planning_commit:
        raise DispatchHold("Planning changed before aggregate enrollment.")
    operation = _operation(repo, snapshot, enrollment)
    ledger.producer_database(enrollment.operation, create=True)

    def authorize(owner, change):
        return WriteAuthorization(
            allowed=(owner, change) == (operation.owner, operation.change)
            and authority.require() == binding,
            origin=AuthorityOrigin.REGISTERED,
        )

    result = mutate(
        install,
        operation,
        snapshot,
        ports=replace(authority.ports, write_authorization=authorize),
    )
    if (
        result.command.local != LocalOutcome.COMPLETED
        or result.command.publication != PublicationOutcome.VERIFIED
    ):
        raise DispatchHold("Native aggregate enrollment publication is uncertain.")
    return verify_aggregate_enrollment(repo, result.snapshot, enrollment).revision

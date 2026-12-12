"""Enroll a native story before its implementation attempt begins."""

from dataclasses import replace
from pathlib import PurePosixPath

from aitm_core.delivery.dispatch_ledger import (
    Digest,
    DispatchHold,
    DispatchLedger,
    DispatchScope,
    Identity,
    ObjectID,
    Positive,
    dispatch_operation,
)
from aitm_core.delivery.source_inventory import read_source_inventory
from aitm_core.events import core_reducers, fold
from aitm_core.models.attempts import BindingPurpose
from aitm_core.models.common import LocalOutcome, PublicationOutcome
from aitm_core.models.events import validate_envelope
from aitm_core.models.operations import (
    AuthorityOrigin,
    BlobWrite,
    FinalizationIntent,
    Operation,
    OperationCategory,
    OperationFact,
    ReadExpectation,
    RelatedWriteSet,
    WriteAuthorization,
    story_event_path,
)
from aitm_core.services import mutate, preflight_policy
from aitm_core.setup.journal import state_directory
from aitm_core.store.continuity import ContinuityStatus
from aitm_core.store.git_backend import _Record, _record_path


class HostedEnrollment(OperationFact):
    store: Identity
    project: Identity
    story: Positive
    cycle: Identity
    planning_commit: ObjectID
    cycle_first_sequence: Positive = 1
    policy: Digest
    core_workflow: Digest
    repository_id: Positive
    workflow_id: Positive
    workflow_path: Identity
    workflow_blob: ObjectID
    workflow_sha256: Digest
    actor_id: Positive

    @property
    def operation(self) -> str:
        return dispatch_operation(self.store, self.project, self.story, self.cycle)

    @property
    def path(self) -> str:
        root = PurePosixPath(story_event_path(self.story)).parent
        return f"{root}/evidence/hosted-enrollment/{self.operation}.json"

    @property
    def content(self) -> bytes:
        return self.model_dump_json().encode()

    def matches(self, scope: DispatchScope) -> bool:
        coordinates = set(HostedEnrollment.model_fields) - {
            "planning_commit",
            "cycle_first_sequence",
        }
        return self.model_dump(include=coordinates) == scope.model_dump(
            include=coordinates
        )


def scoped_hosted_enrollment_paths(repo, tree, story, first_sequence, *, paths=None):
    """Select enrollment by its native lifecycle cycle, preserving historical records."""
    if paths is None:
        root = PurePosixPath(story_event_path(story)).parent
        paths = repo.scoped_tree_path_names(tree, f"{root}/evidence/hosted-enrollment")
    if not paths:
        return ()
    retained = repo.read_blobs(tree, paths)
    selected = []
    for path in paths:
        payload = retained[path]
        if payload is None or not repo.has_regular_blob(tree, path):
            raise DispatchHold("Native hosted enrollment is unavailable.")
        record = HostedEnrollment.model_validate_json(payload)
        if (record.story, record.path, record.content) != (story, path, payload):
            raise DispatchHold(
                "Native hosted enrollment bytes disagree with their path."
            )
        if record.cycle_first_sequence == first_sequence:
            selected.append(path)
    return tuple(selected)


def verify_enrollment_origin(repository, snapshot, enrollment: HostedEnrollment):
    identity = enrollment.operation + ":hosted-enroll"
    record_path = _record_path(identity)
    raw = repository.read_blobs(snapshot.tree, (record_path,))[record_path]
    if raw is None:
        raise DispatchHold(
            "Native hosted enrollment has no registered operation receipt."
        )
    record = _Record.model_validate_json(raw)
    origin = repository.record_origin(snapshot, record_path)
    original = repository.read_blobs(origin.tree, (enrollment.path, record_path))
    if (
        record.base != enrollment.planning_commit
        or repository.parent(origin) != enrollment.planning_commit
        or record.command.operation_id != identity
        or record.command.local != LocalOutcome.COMPLETED
        or record.authorization is None
        or not record.authorization.allowed
        or record.authorization.origin != AuthorityOrigin.REGISTERED
        or original[enrollment.path] != enrollment.content
        or original[record_path] != raw
    ):
        raise DispatchHold("Native hosted enrollment operation custody disagrees.")
    enrollment_base = repository.read_tree(enrollment.planning_commit)
    event_path = story_event_path(enrollment.story)
    _ready_code_inventory(
        enrollment,
        enrollment_base.revision,
        repository.read_blobs(enrollment_base.tree, (event_path,)),
    )
    return origin


def _ready_code_inventory(enrollment, revision, retained):
    inventory = read_source_inventory(
        enrollment.story, revision, enrollment.policy, retained.get
    )
    if (
        inventory.cycle_first_sequence != enrollment.cycle_first_sequence
        or inventory.lifecycle_state not in {"ready-for-plan", "ready-for-planning"}
        or {"backlog", "ready"} & set(inventory.missing)
        or "pickup" not in inventory.missing
    ):
        raise DispatchHold(
            "Enrollment requires verified Backlog and Ready before pickup."
        )
    raw = retained[story_event_path(enrollment.story)]
    state = fold(
        (validate_envelope(line) for line in raw.splitlines(keepends=True)),
        core_reducers(),
    )
    if state.domains["lifecycle"].kind not in {"story", "defect"}:
        raise DispatchHold("Hosted enrollment requires a native code story.")
    return inventory


def enroll_before_pickup(authority, enrollment: HostedEnrollment) -> str:
    workspace = authority.workspace
    installation = workspace.installation
    binding = authority.require()
    checked = preflight_policy(installation, ports=authority.ports)
    shared = checked.views.shared
    if (
        authority.story != enrollment.story
        or binding.purpose != BindingPurpose.PLANNING
        or installation.store.store_uuid != enrollment.store
        or checked.outcome != LocalOutcome.COMPLETED
        or checked.policy is None
        or checked.policy.source.digest != enrollment.policy
        or checked.policy.workflow.digest != enrollment.core_workflow
        or shared is None
        or shared.status != ContinuityStatus.VERIFIED
        or shared.valid_tip is None
        or shared.valid_tip != checked.views.planning.observed_commit
    ):
        raise DispatchHold(
            "Current native planning authority is unavailable for enrollment."
        )
    repo = workspace.repo
    snapshot = repo.read_tree(shared.valid_tip)
    event_path = story_event_path(enrollment.story)
    paths = scoped_hosted_enrollment_paths(
        repo, snapshot.tree, enrollment.story, enrollment.cycle_first_sequence
    )
    if paths and paths != (enrollment.path,):
        raise DispatchHold("A different native hosted enrollment already exists.")
    ledger = DispatchLedger(state_directory(installation.repository))
    retained = repo.read_blobs(snapshot.tree, (event_path, enrollment.path))
    if retained[enrollment.path] is not None:
        if retained[enrollment.path] != enrollment.content:
            raise DispatchHold("Existing hosted enrollment has conflicting bytes.")
        ledger.producer_database(enrollment.operation)
        return verify_enrollment_origin(repo, snapshot, enrollment).revision
    if snapshot.revision != enrollment.planning_commit:
        raise DispatchHold("Shared planning changed before hosted enrollment.")
    inventory = _ready_code_inventory(enrollment, snapshot.revision, retained)
    ledger.producer_database(enrollment.operation, create=True)
    reads = (
        ReadExpectation(path=event_path, digest=inventory.journal_sha256),
        ReadExpectation(path=enrollment.path, digest=None),
    )
    change = RelatedWriteSet(
        read_set=reads,
        writes=(BlobWrite(path=enrollment.path, content=enrollment.content),),
    )
    operation = Operation(
        operation_id=enrollment.operation + ":hosted-enroll",
        owner=authority.owner,
        policy_digest=enrollment.policy,
        category=OperationCategory.NORMAL,
        intent=FinalizationIntent(
            kind="delivery.hosted-enroll",
            version=1,
            related_preconditions=reads,
            payload=enrollment.content,
        ),
        change=change,
    )

    def authorize(owner, proposed):
        return WriteAuthorization(
            allowed=(owner, proposed) == (operation.owner, operation.change)
            and authority.require() == binding,
            origin=AuthorityOrigin.REGISTERED,
        )

    result = mutate(
        installation,
        operation,
        snapshot,
        ports=replace(authority.ports, write_authorization=authorize),
    )
    if (
        result.command.local != LocalOutcome.COMPLETED
        or result.command.publication != PublicationOutcome.VERIFIED
    ):
        raise DispatchHold("Hosted enrollment publication is uncertain.")
    return verify_enrollment_origin(repo, result.snapshot, enrollment).revision

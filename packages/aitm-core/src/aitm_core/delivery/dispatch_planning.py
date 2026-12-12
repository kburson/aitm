"""Publish a hosted dispatch claim through installed Core planning."""

from dataclasses import replace
from hashlib import sha256
from pathlib import PurePosixPath

from aitm_core.delivery.dispatch_ledger import (
    DispatchHold,
    DispatchLedger,
    DispatchScope,
)
from aitm_core.delivery.hosted_dispatch import (
    DispatchRecord,
    DispatchSnapshot,
    dispatch_once,
)
from aitm_core.delivery.hosted_enrollment import (
    HostedEnrollment,
    verify_enrollment_origin,
)
from aitm_core.delivery.source_inventory import cycle_first_sequence
from aitm_core.models.common import LocalOutcome, PublicationOutcome
from aitm_core.models.events import validate_envelope
from aitm_core.models.operations import (
    AuthorityOrigin,
    BlobWrite,
    FinalizationIntent,
    Operation,
    OperationCategory,
    ReadExpectation,
    RelatedWriteSet,
    WriteAuthorization,
    story_event_path,
)
from aitm_core.reviews.activation import _load
from aitm_core.services import mutate
from aitm_core.setup.journal import state_directory
from aitm_core.store.git_backend import _Record, _record_path


class NativeDispatchPlanning:
    def __init__(self, authority, scope: DispatchScope):
        self.authority = authority
        self.scope = scope
        self.event_path = story_event_path(scope.story)
        root = PurePosixPath(self.event_path).parent
        self.path = f"{root}/evidence/hosted-dispatch/{scope.operation}.json"

    def _load(self):
        scope = self.scope
        view = _load(self.authority)
        installation = self.authority.workspace.installation
        if (
            view.publication != PublicationOutcome.VERIFIED
            or view.story != scope.story
            or installation.store.store_uuid != scope.store
            or view.policy.source.digest != scope.policy
            or view.policy.workflow.digest != scope.core_workflow
            or view.attempt is None
            or view.binding.branch != scope.ref
            or (
                view.attempt.started.attempt,
                view.binding.generation,
                view.binding.identity,
            )
            != (scope.attempt, scope.generation, scope.assignment)
        ):
            raise DispatchHold(
                "Hosted dispatch differs from the verified Core attempt."
            )
        root = PurePosixPath(self.event_path).parent
        path = f"{root}/evidence/hosted-enrollment/{scope.operation}.json"
        raw = view.repo.read_blobs(view.snapshot.tree, (path,))[path]
        if raw is None:
            raise DispatchHold("No prospective native hosted enrollment is published.")
        enrollment = HostedEnrollment.model_validate_json(raw)
        rows = (validate_envelope(line) for line in view.raw.splitlines(keepends=True))
        if (
            enrollment.content != raw
            or not enrollment.matches(scope)
            or enrollment.cycle_first_sequence != cycle_first_sequence(rows)
        ):
            raise DispatchHold(
                "Published hosted enrollment disagrees with the dispatch scope."
            )
        verify_enrollment_origin(view.repo, view.snapshot, enrollment)
        return view

    def _read(self, view):
        raw = view.repo.read_blobs(view.snapshot.tree, (self.path,))[self.path]
        if raw is None:
            return DispatchSnapshot(view.snapshot.revision), None
        record = DispatchRecord.model_validate_json(raw)
        if record.claim.scope != self.scope or self._content(record) != raw:
            raise DispatchHold(
                "Retained hosted dispatch record is malformed or out of scope."
            )
        return DispatchSnapshot(view.snapshot.revision, record), raw

    @staticmethod
    def _content(record: DispatchRecord) -> bytes:
        return record.model_dump_json().encode()

    def read(self, operation: str) -> DispatchSnapshot:
        if operation != self.scope.operation:
            raise DispatchHold(
                "Hosted dispatch operation does not match its bound scope."
            )
        return self._read(self._load())[0]

    def publish(
        self, expected: DispatchSnapshot, record: DispatchRecord
    ) -> DispatchSnapshot:
        view = self._load()
        if view.snapshot.revision != expected.revision:
            raise DispatchHold(
                "Verified shared planning changed before hosted dispatch."
            )
        current, raw = self._read(view)
        if current != expected or record.claim.scope != self.scope:
            raise DispatchHold("Hosted dispatch does not match the verified claim.")
        if current.record is None:
            valid = record.sent_at is None
            stage = "prepare"
        else:
            valid = (
                current.record.sent_at is None
                and record.sent_at is not None
                and record.claim == current.record.claim
            )
            stage = "send"
        if not valid:
            raise DispatchHold("Hosted dispatch state change is invalid.")
        content = self._content(record)
        reads = (
            ReadExpectation(path=self.event_path, digest=sha256(view.raw).hexdigest()),
            ReadExpectation(
                path=self.path,
                digest=sha256(raw).hexdigest() if raw is not None else None,
            ),
        )
        change = RelatedWriteSet(
            read_set=reads,
            writes=(BlobWrite(path=self.path, content=content),),
        )
        operation = Operation(
            operation_id=f"{self.scope.operation}:hosted-{stage}",
            owner=self.authority.owner,
            policy_digest=self.scope.policy,
            category=OperationCategory.NORMAL,
            intent=FinalizationIntent(
                kind=f"delivery.hosted-{stage}",
                version=1,
                related_preconditions=reads,
                payload=content,
            ),
            change=change,
        )

        def authorize(owner, requested):
            return WriteAuthorization(
                allowed=(owner, requested) == (operation.owner, change)
                and self.authority.require() == view.binding,
                origin=AuthorityOrigin.REGISTERED,
            )

        result = mutate(
            self.authority.workspace.installation,
            operation,
            view.snapshot,
            ports=replace(self.authority.ports, write_authorization=authorize),
        )
        if (
            result.command.local != LocalOutcome.COMPLETED
            or result.command.publication != PublicationOutcome.VERIFIED
        ):
            raise DispatchHold("Hosted dispatch publication is uncertain.")
        published = self.read(self.scope.operation)
        if published != DispatchSnapshot(result.snapshot.revision, record):
            raise DispatchHold("Exact hosted dispatch publication cannot be verified.")
        return published


def dispatch_installed(authority, scope: DispatchScope, send):
    """Dispatch through the selected installation and its verified shared planning."""
    installation = authority.workspace.installation
    ledger = DispatchLedger(state_directory(installation.repository))
    return dispatch_once(ledger, NativeDispatchPlanning(authority, scope), scope, send)


def verify_dispatch_origin(repository, snapshot, sent: DispatchRecord):
    """Read the registered send and its prepared predecessor from their original commits."""
    if sent.send_id is None:
        raise DispatchHold("Only a sent dispatch has provider custody.")
    scope = sent.claim.scope
    root = PurePosixPath(story_event_path(scope.story)).parent
    path = f"{root}/evidence/hosted-dispatch/{scope.operation}.json"

    def original(selected, stage, expected):
        identity = f"{scope.operation}:hosted-{stage}"
        operation_path = _record_path(identity)
        raw = repository.read_blobs(selected.tree, (operation_path,))[operation_path]
        if raw is None:
            raise DispatchHold("Hosted dispatch has no registered operation receipt.")
        record = _Record.model_validate_json(raw)
        origin = repository.record_origin(selected, path)
        operation_origin = repository.record_origin(selected, operation_path)
        payloads = repository.read_blobs(origin.tree, (path, operation_path))
        if (
            origin.revision != operation_origin.revision
            or repository.parent(origin) != record.base
            or payloads[operation_path] != raw
            or payloads[path] != expected.model_dump_json().encode()
            or record.command.operation_id != identity
            or record.command.local != LocalOutcome.COMPLETED
            or record.authorization is None
            or record.authorization.origin != AuthorityOrigin.REGISTERED
            or not record.authorization.allowed
        ):
            raise DispatchHold(
                "Hosted dispatch publication lacks exact registered custody."
            )
        return origin, repository.read_tree(record.base)

    origin, before_send = original(snapshot, "send", sent)
    original(before_send, "prepare", DispatchRecord(claim=sent.claim))
    return origin

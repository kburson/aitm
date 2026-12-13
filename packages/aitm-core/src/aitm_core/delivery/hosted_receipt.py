"""The authenticated validation receipt retained before native delivery closes."""

from collections.abc import Callable
from datetime import UTC, datetime
from hashlib import sha256
from pathlib import PurePosixPath
from typing import TYPE_CHECKING, Literal, Self
from urllib.parse import urlsplit

import rfc8785
from pydantic import AliasChoices, Field, model_validator

from aitm_core.delivery.dispatch_ledger import (
    Digest,
    DispatchHold,
    DispatchLedger,
    DispatchScope,
    Identity,
    Positive,
)
from aitm_core.delivery.hosted_dispatch import DispatchRecord
from aitm_core.models.common import PublicationOutcome
from aitm_core.models.events import validate_envelope
from aitm_core.models.operations import OperationFact, ReadExpectation, story_event_path

if TYPE_CHECKING:
    from aitm_core.delivery.proofs import VerifiedDeliveryProof
    from aitm_core.reviews.activation import _View


def _utc(raw: str) -> datetime:
    instant = datetime.fromisoformat(raw)
    if instant.utcoffset() != UTC.utcoffset(None):
        raise ValueError("Hosted validation time must be UTC.")
    return instant


class HostedJobEvidence(OperationFact):
    job: Positive
    name: Literal["pilot"]
    started_at: Identity
    completed_at: Identity
    jobs_endpoint: Identity
    check_endpoint: Identity
    jobs_record_sha256: Digest
    check_record_sha256: Digest


class HostedRunEvidence(OperationFact):
    """Nonsecret metadata produced by the registered authenticated observer."""

    run_id: Positive
    run_attempt: Literal[1]
    check_suite_id: Positive
    artifact_id: Positive
    archive_sha256: Digest
    subject_sha256: Digest
    bundle_sha256: Digest
    invocation: Identity
    run_url: Identity
    attempt_record_sha256: Digest
    started_at: Identity
    job: HostedJobEvidence

    @model_validator(mode="after")
    def exact_invocation(self) -> Self:
        url = urlsplit(self.run_url)
        if (
            url.scheme != "https"
            or url.netloc != "github.com"
            or len(url.path.split("/")) != 6
            or not url.path.endswith(f"/actions/runs/{self.run_id}")
            or url.query
            or url.fragment
            or self.invocation != f"{self.run_url}/attempts/1"
            or self.job.jobs_endpoint
            != f"actions/runs/{self.run_id}/attempts/1/jobs?per_page=100"
            or self.job.check_endpoint != f"check-runs/{self.job.job}"
            or not (
                _utc(self.started_at)
                <= _utc(self.job.started_at)
                <= _utc(self.job.completed_at)
            )
        ):
            raise ValueError("Hosted validation invocation or job boundaries disagree.")
        return self


type HostedValidationObserver = Callable[
    [DispatchScope, str, str, int | None], HostedRunEvidence | None
]


class HostedValidationReceipt(OperationFact):
    schema_version: Literal["aitm.hosted-validation/v1"] = Field(
        default="aitm.hosted-validation/v1",
        validation_alias=AliasChoices("schema", "schema_version"),
        serialization_alias="schema",
    )
    sent: DispatchRecord
    evidence: HostedRunEvidence

    @model_validator(mode="after")
    def after_send(self) -> Self:
        if self.sent.sent_at is None or _utc(self.evidence.started_at) < _utc(
            self.sent.sent_at
        ).replace(microsecond=0):
            raise ValueError("Hosted validation does not follow the retained send.")
        return self

    @property
    def content(self) -> bytes:
        return rfc8785.dumps(self.model_dump(mode="json", by_alias=True))

    @property
    def digest(self) -> str:
        return sha256(self.content).hexdigest()


class HostedValidationBinding(OperationFact):
    digest: Digest
    receipt: HostedValidationReceipt

    @model_validator(mode="after")
    def exact_digest(self) -> Self:
        if self.digest != self.receipt.digest:
            raise ValueError("Hosted validation receipt digest disagrees.")
        return self


def hosted_enrollment_paths(view: "_View") -> tuple[str, ...]:
    from aitm_core.delivery.hosted_enrollment import scoped_hosted_enrollment_paths
    from aitm_core.delivery.source_inventory import cycle_first_sequence

    root = PurePosixPath(story_event_path(view.story)).parent
    paths = view.repo.scoped_tree_path_names(
        view.snapshot.tree, f"{root}/evidence/hosted-enrollment"
    )
    if not paths:
        return ()
    rows = (validate_envelope(line) for line in view.raw.splitlines(keepends=True))
    return scoped_hosted_enrollment_paths(
        view.repo,
        view.snapshot.tree,
        view.story,
        cycle_first_sequence(rows),
        paths=paths,
    )


def _read_sent(
    view: "_View",
) -> tuple[DispatchRecord, tuple[ReadExpectation, ...]] | None:
    from aitm_core.delivery.dispatch_planning import (
        NativeDispatchPlanning,
        verify_dispatch_origin,
    )
    from aitm_core.delivery.hosted_enrollment import (
        HostedEnrollment,
        verify_enrollment_origin,
    )

    repo, snapshot = view.repo, view.snapshot
    root = PurePosixPath(story_event_path(view.story)).parent
    paths = hosted_enrollment_paths(view)
    if not paths:
        return None
    if len(paths) != 1 or view.publication != PublicationOutcome.VERIFIED:
        raise DispatchHold("Exactly one verified native hosted enrollment is required.")
    (path,) = paths
    raw = repo.read_blobs(snapshot.tree, (path,))[path]
    if raw is None or not repo.has_regular_blob(snapshot.tree, path):
        raise DispatchHold("The native hosted enrollment is unavailable.")
    enrollment = HostedEnrollment.model_validate_json(raw)
    if (
        (enrollment.story, enrollment.path, enrollment.content)
        != (view.story, path, raw)
        or enrollment.store != view.binding.anchor.store_uuid
        or enrollment.policy != view.policy.source.digest
        or enrollment.core_workflow != view.policy.workflow.digest
        or view.attempt is None
    ):
        raise DispatchHold("Native hosted enrollment differs from the current story.")
    verify_enrollment_origin(repo, snapshot, enrollment)
    sent_path = f"{root}/evidence/hosted-dispatch/{enrollment.operation}.json"
    sent_raw = repo.read_blobs(snapshot.tree, (sent_path,))[sent_path]
    if sent_raw is None or not repo.has_regular_blob(snapshot.tree, sent_path):
        raise DispatchHold("The exact native sent claim is unavailable.")
    sent = DispatchRecord.model_validate_json(sent_raw)
    scope = sent.claim.scope
    if (
        sent.sent_at is None
        or sent_raw != NativeDispatchPlanning._content(sent)
        or not enrollment.matches(scope)
        or (scope.attempt, scope.generation, scope.assignment)
        != (
            view.attempt.started.attempt,
            view.binding.generation,
            view.binding.identity,
        )
    ):
        raise DispatchHold("The native sent claim differs from the current attempt.")
    verify_dispatch_origin(repo, snapshot, sent)
    return sent, (
        ReadExpectation(path=path, digest=sha256(raw).hexdigest()),
        ReadExpectation(path=sent_path, digest=sha256(sent_raw).hexdigest()),
    )


def _installed_ledger(view: "_View") -> DispatchLedger:
    from aitm_core.setup.journal import state_directory

    return DispatchLedger(
        state_directory(view.authority.workspace.installation.repository)
    )


def observe_hosted_validation(
    view: "_View", proof: "VerifiedDeliveryProof"
) -> tuple["VerifiedDeliveryProof", tuple[ReadExpectation, ...]]:
    """Use only the installed observer and private custody to bind this delivery."""
    if proof.hosted_validation is not None:
        raise DispatchHold("A new delivery observation cannot supply a hosted receipt.")
    found = _read_sent(view)
    if found is None:
        return proof, ()
    sent, reads = found
    observer = view.authority.ports.hosted_validation_observation
    if observer is None:
        raise DispatchHold("The registered hosted validation observer is unavailable.")
    ledger = _installed_ledger(view)
    value = ledger.recover(sent.claim)
    assert sent.send_id is not None and sent.sent_at is not None
    acknowledged = ledger.acknowledged(sent.claim, sent.send_id)
    try:
        evidence = observer(sent.claim.scope, value, sent.sent_at, acknowledged)
    except (OSError, RuntimeError, ValueError) as error:
        raise DispatchHold("The registered hosted validation read failed.") from error
    if not isinstance(evidence, HostedRunEvidence) or (
        acknowledged is not None and evidence.run_id != acknowledged
    ):
        raise DispatchHold("No exact hosted validation was confirmed.")
    receipt = HostedValidationReceipt(sent=sent, evidence=evidence)
    return proof.with_hosted_validation(receipt), reads


def read_hosted_validation(
    view: "_View", proof: "VerifiedDeliveryProof"
) -> tuple[ReadExpectation, ...]:
    """Rebuild the immutable hosted source dependency at native closeout."""
    found = _read_sent(view)
    binding = proof.hosted_validation
    if found is None:
        if binding is not None:
            raise DispatchHold("Hosted validation has no verified native enrollment.")
        return ()
    sent, reads = found
    if binding is None or binding.receipt.sent != sent:
        raise DispatchHold(
            "Native delivery lacks the exact enrolled hosted validation."
        )
    return reads

"""Command adapters for retrying and resolving planning publication."""

from aitm_core.models.common import CommandResult, LocalOutcome, PublicationOutcome
from aitm_core.store.installation import Installation
from aitm_core.store.publication import PublicationStatus, Publisher
from aitm_core.store.reconcile import Resolution, reconcile


def publish(installation: Installation, operation_id: str) -> CommandResult:
    result = Publisher(installation).publish(operation_id)
    publication = {
        PublicationStatus.PUBLISHED: PublicationOutcome.VERIFIED,
        PublicationStatus.NOT_APPLICABLE: PublicationOutcome.NOT_APPLICABLE,
        PublicationStatus.PENDING: PublicationOutcome.PENDING,
        PublicationStatus.CONFLICT: PublicationOutcome.PENDING,
    }[result.status]
    return CommandResult(
        operation_id=operation_id,
        local=LocalOutcome.COMPLETED
        if result.local_completed
        else LocalOutcome.UNAVAILABLE,
        publication=publication,
        evidence=(f"Publication {result.status}: {result.reason}",)
        if result.reason
        else (),
        recovery=result.recovery_ref,
    )


def resolve(
    installation: Installation, operation_id: str, resolution: Resolution
) -> CommandResult:
    return reconcile(installation, operation_id, resolution).command


def metrics_dispatch(service, occurrence):
    """Only a newly persisted, admitted assignment permits host dispatch."""
    return service.dispatch(occurrence)


def reconciliation(host, story, key, choice, revision, installation):
    from aitm_core.housekeeping.drift import LABELS, decide, preview

    row = host.decision(key)
    if (
        row.key != key
        or row.tip != revision
        or row.scope.story != story
        or row.scope.installation != installation
        or host.actor != row.actor
    ):
        raise ValueError("foreign or stale decision")
    if choice is None:
        return (row.warning(), *(LABELS[c] for c in preview(host, row)))
    baseline = decide(host, row, choice)
    return (
        LABELS[choice],
        row.warning()
        if choice == "defer"
        else f"Readback verified. Baseline {baseline}. Regenerate affected approvals.",
    )

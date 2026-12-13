"""Qualify executable obligations from the exact accepted Spike plan."""

from hashlib import sha256
from json import dumps
from typing import Literal, Self

from pydantic import Field, model_validator

from aitm_core.decomposition import pin_accepted_document
from aitm_core.events import StoryState
from aitm_core.models.attempts import AttemptFact, Text
from aitm_core.models.lifecycle import DocumentAcceptance, LifecycleState
from aitm_core.models.operations import ReadExpectation
from aitm_core.models.verification import DeliverableVerificationSubject
from aitm_core.store.backend import Snapshot
from aitm_core.store.objects import Repository
from aitm_core.verification.lanes import managed_command_args


class ManagedDeliverableCheck(AttemptFact):
    check_id: Text
    command: Text

    @model_validator(mode="after")
    def managed_command(self) -> Self:
        if not self.check_id.strip() or self.check_id != self.check_id.strip():
            raise ValueError("The check requires an exact nonempty ID.")
        managed_command_args(self.command)
        return self


class _DeliverableChecks(AttemptFact):
    schema_version: Literal["aitm.deliverable-checks/v1"] = Field(alias="schema")
    checks: tuple[ManagedDeliverableCheck, ...]

    @model_validator(mode="after")
    def unique_checks(self) -> Self:
        if len({check.check_id for check in self.checks}) != len(self.checks):
            raise ValueError("Deliverable check IDs must be unique.")
        return self


def pin_deliverable_checks(
    story: int,
    plan: DocumentAcceptance,
    raw: bytes | None,
    *,
    expected_plan_digest: str,
    policy_digest: str,
) -> tuple[tuple[ManagedDeliverableCheck, ...], ReadExpectation]:
    if (
        plan.role != "plan"
        or plan.canonical_digest != expected_plan_digest
        or plan.policy_digest != policy_digest
    ):
        raise ValueError("The accepted deliverable plan is stale.")
    header, read = pin_accepted_document(story, plan, raw)
    return _DeliverableChecks.model_validate_json(
        dumps(header.get("deliverable-checks"))
    ).checks, read


def pin_deliverable_subject(
    repository: Repository,
    snapshot: Snapshot,
    state: StoryState,
    subject: DeliverableVerificationSubject,
    policy: str,
) -> tuple[ReadExpectation, ReadExpectation]:
    life = state.domains.get("lifecycle")
    if (
        not isinstance(life, LifecycleState)
        or state.story_id != subject.story
        or life.kind != "spike"
    ):
        raise ValueError("A managed deliverable check requires the exact Spike story.")
    plan = life.accepted_documents.get("plan")
    current = tuple(
        entry
        for entry in life.deliverables.values()
        if entry.attempt == subject.attempt
    )
    pin = subject.pin
    if (
        plan is None
        or len(current) != 1
        or (
            current[0].deliverable_id,
            current[0].path,
            current[0].raw_digest,
            current[0].source_snapshot,
        )
        != (pin.deliverable_id, pin.path, pin.raw_digest, subject.source.commit)
    ):
        raise ValueError(
            "The exact accepted plan or registered deliverable is unavailable."
        )
    blobs = repository.read_blobs(snapshot.tree, (plan.path, pin.path))
    checks, read = pin_deliverable_checks(
        subject.story,
        plan,
        blobs[plan.path],
        expected_plan_digest=pin.plan_digest,
        policy_digest=policy,
    )
    if (
        ManagedDeliverableCheck(check_id=subject.check_id, command=subject.command)
        not in checks
    ):
        raise ValueError("The exact managed check is absent from the accepted plan.")
    artifact = blobs[pin.path]
    if artifact is None or sha256(artifact).hexdigest() != pin.raw_digest:
        raise ValueError("The registered deliverable bytes changed.")
    return read, ReadExpectation(path=pin.path, digest=pin.raw_digest)

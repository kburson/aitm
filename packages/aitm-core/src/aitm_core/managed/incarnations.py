"""Publish resource reservations and effect authority through the planning CAS."""

from collections.abc import Callable
from dataclasses import dataclass
from hashlib import sha256
from typing import Literal, Self
from uuid import uuid4

import rfc8785
from pydantic import Field, model_validator

from aitm_core.managed.claims import Custody as Custody
from aitm_core.managed.claims import Effect, EffectClaim, EffectProof
from aitm_core.managed.claims import ManagedConflict as ManagedConflict
from aitm_core.managed.governed_state import GovernedState, check_governed_successor
from aitm_core.managed.retirement_fence import (
    RetirementState,
    check_retirement_successor,
)
from aitm_core.models.common import LocalOutcome, PublicationOutcome
from aitm_core.models.config import DeliveryTarget, Name, Oid
from aitm_core.models.events import EventActor
from aitm_core.models.operations import (
    AuthorityOrigin,
    BlobWrite,
    FinalizationIntent,
    Operation,
    OperationCategory,
    OperationFact,
    OperationOwner,
    Positive,
    ReadExpectation,
    RelatedWriteSet,
    WriteAuthorization,
)
from aitm_core.services import ServicePorts, mutate, preflight_policy
from aitm_core.store.backend import Snapshot
from aitm_core.store.continuity import ContinuityStatus
from aitm_core.store.fetch import Freshness
from aitm_core.store.installation import Installation
from aitm_core.store.publication import PublicationStatus, Publisher, ReplayConflict
from aitm_core.store.refs import RefIdentity

Action = Literal[
    "reserve", "release-custody", "accept-custody", "prepare", "dispatch", "reconcile"
]


def _digest(value: object) -> str:
    return sha256(rfc8785.dumps(value)).hexdigest()


class ManagedPublicationPending(ManagedConflict):
    """An exact managed operation is retained for publication recovery."""

    def __init__(self, operation_id: str, recovery_ref: str | None) -> None:
        super().__init__(f"Managed planning publication is pending for {operation_id}.")
        self.operation_id = operation_id
        self.recovery_ref = recovery_ref


class ResourceKey(OperationFact):
    story: Positive
    repository: Name
    role: Name

    @property
    def digest(self) -> str:
        return _digest([self.story, self.repository, self.role])


class Incarnation(OperationFact):
    key: ResourceKey
    operation: Name
    identity: Name
    source: DeliveryTarget
    target: DeliveryTarget
    source_head: Oid
    target_base: Oid
    target_incarnation: Name | None = None

    @model_validator(mode="after")
    def check_refs(self) -> Self:
        if (
            self.source.repository != self.key.repository
            or self.target.repository != self.key.repository
            or self.source.ref == self.target.ref
        ):
            raise ValueError("a resource needs distinct literal refs in its repository")
        RefIdentity(self.source.ref)
        RefIdentity(self.target.ref)
        return self

    def claim_identity(self, effect: Effect) -> str:
        return _digest([self.key.digest, self.identity, effect])


def _slot_root(key: ResourceKey) -> str:
    return f".aitm/managed/{key.digest}"


class IncarnationRecord(OperationFact):
    schema_version: Literal["aitm.managed-incarnation/v1"] = (
        "aitm.managed-incarnation/v1"
    )
    incarnation: Incarnation
    custody: Custody
    revision: Positive = 1
    branch: EffectClaim | None = None
    draft: EffectClaim | None = None
    governed: GovernedState | None = Field(
        default=None, exclude_if=lambda value: value is None
    )
    retirement: RetirementState = Field(
        default_factory=RetirementState,
        exclude_if=lambda value: not (value.fence or value.admissions),
    )

    @property
    def path(self) -> str:
        return f"{_slot_root(self.incarnation.key)}/revision-{self.revision}.json"

    @property
    def settled_branch_proof(self) -> EffectProof | None:
        branch = self.branch
        if (
            branch is not None
            and branch.state == "settled"
            and branch.proof is not None
            and branch.proof.result == self.incarnation.source.ref
        ):
            return branch.proof
        return None

    @model_validator(mode="after")
    def check_claim_scope(self) -> Self:
        for effect, claim in (("branch", self.branch), ("draft", self.draft)):
            if claim is not None and (
                claim.effect != effect
                or claim.identity != self.incarnation.claim_identity(effect)
            ):
                raise ValueError("claim belongs to a different resource effect")
        if self.governed is not None:
            scope = self.governed.slot.intent.request.scope
            if (
                (scope.story, scope.source.repository, scope.role)
                != (
                    self.incarnation.key.story,
                    self.incarnation.key.repository,
                    self.incarnation.key.role,
                )
                or scope.source != self.incarnation.source
                or scope.incarnation != self.incarnation.identity
                or self.settled_branch_proof is None
                or self.draft is None
                or self.draft.state != "settled"
                or self.draft.proof is None
                or self.draft.proof.result != scope.expected.pull_request
                or self.governed.uncertain
                and (
                    self.custody.kind != "session" or self.retirement.fence is not None
                )
            ):
                raise ValueError(
                    "Governed effects must belong to the provisioned resource."
                )
        parents = [admission.parent for admission in self.retirement.admissions]
        if self.retirement.fence is not None:
            parents.append(self.retirement.fence.parent)
        if any(
            parent.source != self.incarnation.source
            or parent.incarnation != self.incarnation.identity
            for parent in parents
        ) or any(
            admission.dependent.story == self.incarnation.key.story
            for admission in self.retirement.admissions
        ):
            raise ValueError(
                "retirement records must match the exact parent and an external dependent"
            )
        return self


class _SourceOwner(OperationFact):
    schema_version: Literal["aitm.managed-source-owner/v1"] = (
        "aitm.managed-source-owner/v1"
    )
    source: DeliveryTarget
    key: ResourceKey
    incarnation: Name

    @property
    def path(self) -> str:
        identity = _digest([self.source.repository, self.source.ref])
        return f".aitm/managed/{identity}/owner.json"

    @classmethod
    def from_incarnation(cls, incarnation: Incarnation) -> Self:
        return cls(
            source=incarnation.source,
            key=incarnation.key,
            incarnation=incarnation.identity,
        )


def _check_successor(previous: IncarnationRecord, current: IncarnationRecord) -> None:
    if previous.incarnation != current.incarnation:
        raise ValueError("an active reservation cannot change incarnation")
    changed = tuple(
        (old, new)
        for old, new in (
            (previous.branch, current.branch),
            (previous.draft, current.draft),
        )
        if old != new
    )
    if previous.governed != current.governed:
        if (
            previous.custody != current.custody
            or changed
            or previous.retirement != current.retirement
        ):
            raise ValueError("A governed effect cannot bundle other resource changes.")
        if previous.retirement.fence is not None:
            raise ValueError("The retirement fence excludes new governed changes.")
        if previous.governed is None:
            original = previous.incarnation
            assert current.governed is not None
            effective = current.governed.effective
            if (
                effective.source.commit != original.source_head
                or effective.target != original.target
                or effective.target_incarnation != original.target_incarnation
                or effective.authorization_epoch != 0
                or not effective.draft
            ):
                raise ValueError(
                    "The initial governed scope must match its settled provisioning."
                )
        check_governed_successor(previous.governed, current.governed, current.custody)
        return
    if previous.retirement != current.retirement:
        if (
            previous.governed is not None
            and previous.governed.uncertain
            and previous.governed.slot.intent.request.route in ("push", "refresh")
            and len(current.retirement.admissions) > len(previous.retirement.admissions)
        ):
            raise ValueError(
                "An uncertain parent source write holds new dependent admission."
            )
        if previous.settled_branch_proof is None:
            raise ValueError("retirement requires its settled parent branch receipt")
        if changed or previous.custody != current.custody:
            raise ValueError("retirement cannot change custody or the parent's effects")
        check_retirement_successor(
            previous.retirement, current.retirement, current.custody
        )
        return
    if previous.custody != current.custody:
        if (
            changed
            or previous.governed is not None
            and previous.governed.uncertain
            or not previous.custody.can_transfer_to(current.custody)
        ):
            raise ValueError("invalid resource custody transfer")
        return
    if len(changed) != 1:
        raise ValueError("a claim transition must update exactly one effect")
    ((old, new),) = changed
    if new is None:
        raise ValueError("an effect claim cannot be removed")
    if old is None:
        if (
            new.state == "prepared"
            and new.proof is None
            and current.custody.kind != "terminal"
        ):
            return
    elif (
        old.state == "prepared"
        and new.dispatch is not None
        and new == old.mark_sent(new.dispatch, current.custody)
        and current.custody.kind != "terminal"
    ):
        return
    elif (
        old.state == "sent"
        and new.proof is not None
        and new == old.reconcile(new.proof)
    ):
        return
    raise ValueError("invalid managed effect claim transition")


def validate_managed_record(
    path: str,
    content: bytes,
    read_previous: Callable[[str], bytes | None],
    read_current: Callable[[str], bytes | None],
) -> None:
    if path.endswith("/owner.json"):
        owner = _SourceOwner.model_validate_json(content)
        first = read_current(f"{_slot_root(owner.key)}/revision-1.json")
        if (
            owner.path != path
            or first is None
            or owner
            != _SourceOwner.from_incarnation(
                IncarnationRecord.model_validate_json(first).incarnation
            )
        ):
            raise ValueError("a literal source owner requires its matching reservation")
        return

    record = IncarnationRecord.model_validate_json(content)
    if record.path != path:
        raise ValueError("managed record does not match its storage identity")
    if record.revision == 1:
        owner = _SourceOwner.from_incarnation(record.incarnation)
        stored = read_current(owner.path)
        if (
            stored is None
            or _SourceOwner.model_validate_json(stored) != owner
            or record.branch is not None
            or record.draft is not None
            or record.custody.kind != "provisioning"
            or record.governed is not None
            or record.retirement.admissions
            or record.retirement.fence is not None
        ):
            raise ValueError("an initial reservation requires its exact source owner")
        return
    previous_path = (
        f"{_slot_root(record.incarnation.key)}/revision-{record.revision - 1}.json"
    )
    previous = read_previous(previous_path)
    if previous is None:
        raise ValueError("managed reservation history has a missing predecessor")
    _check_successor(IncarnationRecord.model_validate_json(previous), record)


@dataclass(frozen=True, slots=True)
class _View:
    snapshot: Snapshot
    policy: str
    workflow_digest: str | None = None


class ManagedAuthority:
    """Trusted service boundary for obtaining custody and issuing host effects."""

    def __init__(
        self,
        installation: Installation,
        authorize: Callable[[Incarnation, Custody, Action, str], bool],
    ) -> None:
        self.installation = installation
        self.repo = installation.repository
        self.authorize = authorize

    def _view(self) -> _View:
        prepared = preflight_policy(self.installation)
        shared = prepared.views.shared
        if (
            prepared.outcome != LocalOutcome.COMPLETED
            or prepared.policy is None
            or prepared.views.code_freshness
            not in {Freshness.FRESH, Freshness.LOCAL_ONLY}
            or self.installation.store.planning_remote is None
            or shared is None
            or shared.status != ContinuityStatus.VERIFIED
            or shared.valid_tip is None
        ):
            raise ManagedConflict("Verified shared resource authority is unavailable.")
        return _View(
            self.repo.read_tree(shared.valid_tip),
            prepared.policy.source.digest,
            prepared.policy.workflow.digest,
        )

    def _read(self, view: _View, key: ResourceKey) -> IncarnationRecord | None:
        paths = self.repo.scoped_tree_path_names(view.snapshot.tree, _slot_root(key))
        revisions = sorted(
            (path for path in paths if not path.endswith("/owner.json")),
            key=lambda path: int(path.rsplit("-", 1)[1].removesuffix(".json")),
        )
        if not revisions:
            return None
        path = revisions[-1]
        content = self.repo.read_blobs(view.snapshot.tree, (path,))[path]
        assert content is not None
        current = IncarnationRecord.model_validate_json(content)
        ownership = _SourceOwner.from_incarnation(current.incarnation)
        owner = self.repo.read_blobs(view.snapshot.tree, (ownership.path,))[
            ownership.path
        ]
        if (
            current.path != path
            or current.incarnation.key != key
            or current.revision != len(revisions)
            or owner is None
            or _SourceOwner.model_validate_json(owner) != ownership
        ):
            raise ManagedConflict("Retained resource ownership is inconsistent.")
        return current

    def read(self, key: ResourceKey) -> IncarnationRecord | None:
        return self._read(self._view(), key)

    def _require(
        self, view: _View, key: ResourceKey, custody: Custody, action: Action
    ) -> IncarnationRecord:
        current = self._read(view, key)
        if (
            current is None
            or current.custody != custody
            or self.authorize(current.incarnation, custody, action, view.policy)
            is not True
        ):
            raise ManagedConflict("The request lacks current managed custody.")
        return current

    def _pending(
        self, view: _View, record: IncarnationRecord, effect: Effect | None
    ) -> tuple[IncarnationRecord, str] | None:
        local = self.repo.tip()
        if local.revision == view.snapshot.revision:
            return None
        raw = self.repo.read_blobs(local.tree, (record.path,))[record.path]
        if raw is None:
            return None
        retained = IncarnationRecord.model_validate_json(raw)
        if effect is not None:
            proposed = getattr(record, effect)
            current = getattr(retained, effect)
            if current is not None and current.dispatch is not None:
                record = record.model_copy(
                    update={
                        effect: proposed.model_copy(
                            update={"dispatch": current.dispatch}
                        )
                    }
                )
        if retained != record:
            raise ManagedConflict(
                "Another local managed change is awaiting publication."
            )
        origin = self.repo.record_origin(local, record.path)
        subject = self.repo.commit_subject(origin.revision)
        prefix = "AITM operation "
        if not subject.startswith(prefix):
            raise ManagedConflict("The managed change lacks a retained operation.")
        return retained, subject.removeprefix(prefix)

    def _write(
        self,
        view: _View,
        record: IncarnationRecord,
        previous: IncarnationRecord | None,
        preconditions: tuple[ReadExpectation, ...] = (),
        effect: Effect | None = None,
    ) -> Literal["published", "recovered"] | None:
        pending = self._pending(view, record, effect)
        if pending is None:
            operation_id = uuid4().hex
        else:
            record, operation_id = pending
        payload = record.model_dump_json().encode()
        writes = {record.path: payload}
        ownership = _SourceOwner.from_incarnation(record.incarnation)
        if previous is None:
            writes[ownership.path] = ownership.model_dump_json().encode()
            pins = ()
        else:
            pins = (previous.path, ownership.path)
        paths = tuple(
            dict.fromkeys((*writes, *pins, *(pin.path for pin in preconditions)))
        )
        bodies = self.repo.read_blobs(view.snapshot.tree, paths)
        if any(bodies[path] is not None for path in writes):
            return None
        reads = tuple(
            ReadExpectation(
                path=path, digest=sha256(raw).hexdigest() if raw is not None else None
            )
            for path, raw in bodies.items()
        )
        if not set(preconditions).issubset(reads):
            return None
        change = RelatedWriteSet(
            read_set=reads,
            writes=tuple(
                BlobWrite(path=path, content=raw) for path, raw in writes.items()
            ),
        )
        owner = OperationOwner(actor=EventActor(kind="tool", harness="core-managed"))
        operation = Operation(
            operation_id=operation_id,
            owner=owner,
            policy_digest=view.policy,
            category=OperationCategory.NORMAL,
            intent=FinalizationIntent(
                kind="core.managed.record",
                version=1,
                related_preconditions=reads,
                payload=payload,
            ),
            change=change,
        )

        def authorize(candidate, requested):
            return WriteAuthorization(
                allowed=candidate == owner and requested == change,
                origin=AuthorityOrigin.REGISTERED,
            )

        ports = ServicePorts(write_authorization=authorize)
        if pending is not None:
            publisher = Publisher(self.installation, ports)
            try:
                retained = publisher.request(operation_id)
            except ReplayConflict as error:
                raise ManagedConflict(str(error)) from error
            if retained != operation:
                raise ManagedConflict(
                    "The retained operation does not match current authority."
                )
            published = publisher.publish(operation_id)
            if published.status is PublicationStatus.PUBLISHED:
                return "recovered"
            raise ManagedPublicationPending(operation_id, published.recovery_ref)
        result = mutate(
            self.installation, operation, view.snapshot, ports=ports
        ).command
        if result.local == LocalOutcome.COMPLETED:
            if result.publication == PublicationOutcome.VERIFIED:
                return "published"
            raise ManagedPublicationPending(operation_id, result.recovery)
        return None

    def reserve(self, incarnation: Incarnation, custody: Custody) -> IncarnationRecord:
        view = self._view()
        if (
            incarnation.key.repository != self.installation.code_repository
            or custody.kind != "provisioning"
            or self.authorize(incarnation, custody, "reserve", view.policy) is not True
        ):
            raise ManagedConflict("The request lacks resource reservation authority.")
        current = self._read(view, incarnation.key)
        if current is None:
            proposal = IncarnationRecord(incarnation=incarnation, custody=custody)
            if self._write(view, proposal, None):
                return proposal
            current = self.read(incarnation.key)
        if current is None or (current.incarnation, current.custody) != (
            incarnation,
            custody,
        ):
            raise ManagedConflict("The proposal conflicts with published ownership.")
        return current

    def _advance(
        self,
        view: _View,
        previous: IncarnationRecord,
        *,
        preconditions: tuple[ReadExpectation, ...] = (),
        dispatch_effect: Effect | None = None,
        **change,
    ) -> tuple[IncarnationRecord, bool]:
        successor = IncarnationRecord.model_validate(
            {**previous.model_dump(), "revision": previous.revision + 1, **change}
        )
        outcome = self._write(view, successor, previous, preconditions, dispatch_effect)
        if outcome is None:
            raise ManagedConflict("The managed authority changed before publication.")
        return successor, outcome == "published"

    def rebind(
        self, key: ResourceKey, custody: Custody, replacement: Custody
    ) -> IncarnationRecord:
        view = self._view()
        current = self._require(view, key, custody, "release-custody")
        if (
            not custody.can_transfer_to(replacement)
            or self.authorize(
                current.incarnation, replacement, "accept-custody", view.policy
            )
            is not True
        ):
            raise ManagedConflict("The replacement lacks a current custody grant.")
        updated, _ = self._advance(view, current, custody=replacement)
        return updated

    def prepare(
        self, key: ResourceKey, custody: Custody, effect: Effect
    ) -> EffectClaim:
        view = self._view()
        current = self._require(view, key, custody, "prepare")
        if custody.kind == "terminal":
            raise ManagedConflict(
                "Terminal custody can only reconcile prior provisioning."
            )
        prior = getattr(current, effect)
        if prior is not None:
            return prior
        claim = EffectClaim(
            identity=current.incarnation.claim_identity(effect),
            effect=effect,
            policy=view.policy,
        )
        try:
            self._advance(view, current, **{effect: claim})
        except ManagedConflict:
            latest = self._view()
            replay = getattr(self._require(latest, key, custody, "prepare"), effect)
            if (
                replay is None
                or replay.identity != claim.identity
                or replay.policy != claim.policy
            ):
                raise
            return replay
        return claim

    def dispatch[T](
        self,
        key: ResourceKey,
        custody: Custody,
        effect: Effect,
        send: Callable[[Incarnation, EffectClaim], T],
        *,
        preconditions: tuple[ReadExpectation, ...] = (),
        workflow_digest: str | None = None,
        policy_digest: str | None = None,
    ) -> T | None:
        view = self._view()
        if policy_digest is not None and view.policy != policy_digest:
            raise ManagedConflict("The committed provisioning policy changed.")
        if workflow_digest is not None and view.workflow_digest != workflow_digest:
            raise ManagedConflict("The committed provisioning workflow changed.")
        current = self._require(view, key, custody, "dispatch")
        claim = getattr(current, effect)
        if custody.kind == "terminal" or claim is None or claim.policy != view.policy:
            raise ManagedConflict("There is no qualified provisioning claim to send.")
        if claim.state != "prepared":
            return None
        sent = claim.mark_sent(uuid4().hex, custody)
        _, newly_published = self._advance(
            view,
            current,
            preconditions=preconditions,
            dispatch_effect=effect,
            **{effect: sent},
        )
        if newly_published:
            if workflow_digest is not None or policy_digest is not None:
                published = self._view()
                retained = self._require(published, key, custody, "dispatch")
                bodies = self.repo.read_blobs(
                    published.snapshot.tree, tuple(pin.path for pin in preconditions)
                )
                if (
                    (
                        workflow_digest is not None
                        and published.workflow_digest != workflow_digest
                    )
                    or published.policy != view.policy
                    or retained.incarnation != current.incarnation
                    or getattr(retained, effect) != sent
                    or any(
                        (
                            sha256(raw).hexdigest()
                            if (raw := bodies[pin.path]) is not None
                            else None
                        )
                        != pin.digest
                        for pin in preconditions
                    )
                ):
                    raise ManagedConflict(
                        "Published dispatch requires reconciliation after scope drift."
                    )
            return send(current.incarnation, sent)
        return None

    def reconcile(
        self,
        key: ResourceKey,
        custody: Custody,
        effect: Effect,
        proof: EffectProof,
        verify: Callable[[Incarnation, EffectClaim, EffectProof], bool],
    ) -> EffectClaim:
        view = self._view()
        current = self._require(view, key, custody, "reconcile")
        claim = getattr(current, effect)
        if claim is None:
            raise ManagedConflict("The provisioning claim has not been published.")
        if claim.state != "sent" and claim.proof == proof:
            return claim
        try:
            updated = claim.reconcile(proof)
        except ValueError as error:
            raise ManagedConflict(str(error)) from error
        if verify(current.incarnation, claim, proof) is not True:
            raise ManagedConflict("The provider could not verify this recovery proof.")
        self._advance(view, current, **{effect: updated})
        return updated

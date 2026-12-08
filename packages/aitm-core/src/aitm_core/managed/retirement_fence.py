"""Order dependent admissions and retirement in one published parent slot."""

from __future__ import annotations

from collections.abc import Callable
from hashlib import sha256
from typing import TYPE_CHECKING, Literal, Self

from pydantic import model_validator

from aitm_core.managed.claims import Custody, EffectProof, ManagedConflict
from aitm_core.models.config import DeliveryTarget, Name, Oid
from aitm_core.models.events import DIGEST
from aitm_core.models.operations import OperationFact, Positive, ReadExpectation
from aitm_core.store.refs import RefIdentity

if TYPE_CHECKING:
    from aitm_core.managed.incarnations import (
        IncarnationRecord,
        ManagedAuthority,
        ResourceKey,
        _View,
    )

DependentRoute = Literal["provision", "reparent", "retarget"]
FenceAction = Literal[
    "admit-dependent", "dispatch-dependent", "resolve-dependent", "fence", "retirement"
]
HostRoute = Literal[
    "automatic-deletion",
    "manual-deletion",
    "provider-deletion",
    "host-base-change",
    "host-closure",
]
HOST_ROUTES = frozenset(
    (
        "automatic-deletion",
        "manual-deletion",
        "provider-deletion",
        "host-base-change",
        "host-closure",
    )
)
HoldReason = Literal[
    "parent-unverified",
    "fence-unavailable",
    "dependents-unresolved",
    "effects-unresolved",
    "host-control-unverified",
]


class ParentResource(OperationFact):
    source: DeliveryTarget
    incarnation: Name
    head: Oid

    @model_validator(mode="after")
    def check_literal_ref(self) -> Self:
        RefIdentity(self.source.ref)
        return self


class ParentBranchObservation(OperationFact):
    """Qualified host attribution of a current branch to its provision receipt."""

    parent: ParentResource
    status: Literal["owned", "foreign", "unknown"]
    claim: DIGEST | None = None
    dispatch: Name | None = None
    receipt_digest: DIGEST | None = None
    evidence: Name | None = None

    @model_validator(mode="after")
    def check_attribution(self) -> Self:
        if self.status == "owned" and not all(
            (self.claim, self.dispatch, self.receipt_digest, self.evidence)
        ):
            raise ValueError("owned branch readback requires qualified attribution")
        return self


class Dependent(OperationFact):
    story: Positive
    resource: Name
    operation: Name
    route: DependentRoute
    pull_request: Name | None = None

    @model_validator(mode="after")
    def check_route(self) -> Self:
        if self.route == "retarget" and self.pull_request is None:
            raise ValueError("retarget requires the exact dependent pull request")
        return self


class DependentResolution(OperationFact):
    parent: ParentResource
    dependent: Dependent
    custody: Custody
    kind: Literal["terminal", "governed-retarget"]
    evidence: Name
    destination: ParentResource | None = None

    @model_validator(mode="after")
    def check_destination(self) -> Self:
        if (self.kind == "governed-retarget") != (self.destination is not None):
            raise ValueError("a retarget proof requires its exact destination")
        if self.destination is not None and (
            self.destination.source == self.parent.source
            or self.destination.source.repository != self.parent.source.repository
        ):
            raise ValueError(
                "a governed retarget requires a different ref in the repository"
            )
        return self


class DependentAdmission(OperationFact):
    parent: ParentResource
    dependent: Dependent
    custody: Custody
    resolution_custody: Custody | None = None
    resolution: DependentResolution | None = None

    @model_validator(mode="after")
    def check_proof(self) -> Self:
        if (
            self.resolution_custody is not None
            and self.resolution_custody != self.custody
        ):
            raise ValueError("resolution custody must match the admitted custody")
        if self.resolution is not None and (
            self.resolution_custody is None
            or self.resolution.parent != self.parent
            or self.resolution.dependent != self.dependent
            or self.resolution.custody != self.resolution_custody
        ):
            raise ValueError(
                "dependent resolution does not match the admitted route and custody"
            )
        return self


class RetirementFence(OperationFact):
    parent: ParentResource
    custody: Custody

    @model_validator(mode="after")
    def check_custody(self) -> Self:
        if self.custody.kind != "terminal":
            raise ValueError("a retirement fence requires terminal custody")
        return self


class RetirementState(OperationFact):
    admissions: tuple[DependentAdmission, ...] = ()
    fence: RetirementFence | None = None

    @model_validator(mode="after")
    def check_operations(self) -> Self:
        if len({admission.dependent.operation for admission in self.admissions}) != len(
            self.admissions
        ):
            raise ValueError("dependent operation identity cannot be reused")
        return self

    def admission(self, operation: str) -> DependentAdmission | None:
        return next(
            (
                entry
                for entry in self.admissions
                if entry.dependent.operation == operation
            ),
            None,
        )

    def update_admission(self, replacement: DependentAdmission) -> Self:
        return self.model_copy(
            update={
                "admissions": tuple(
                    replacement if entry.dependent == replacement.dependent else entry
                    for entry in self.admissions
                )
            }
        )


class HostControlProof(OperationFact):
    fence: RetirementFence
    evidence: Name
    routes: tuple[HostRoute, ...]
    deletion: Literal["expected-oid", "exclusive-writer"]
    receipt_digest: DIGEST | None = None
    retention: Literal["continuous", "unknown"] = "unknown"


class RetirementReadiness(OperationFact):
    status: Literal["ready", "held"]
    reason: HoldReason | None = None
    dependents: tuple[Dependent, ...] = ()
    preconditions: tuple[ReadExpectation, ...] = ()


def check_retirement_successor(
    previous: RetirementState, current: RetirementState, custody: Custody
) -> None:
    if previous.fence is None and current.fence is not None:
        if (
            current.admissions == previous.admissions
            and current.fence.custody == custody
        ):
            return
        raise ValueError("retirement must publish its own terminal custody fence")
    if previous.fence != current.fence:
        raise ValueError("a retained retirement fence cannot be replaced or removed")
    if (
        previous.fence is None
        and len(current.admissions) == len(previous.admissions) + 1
        and current.admissions[:-1] == previous.admissions
        and current.admissions[-1].resolution_custody is None
    ):
        return
    if len(current.admissions) == len(previous.admissions):
        changes = [
            (before, after)
            for before, after in zip(
                previous.admissions, current.admissions, strict=True
            )
            if before != after
        ]
        if len(changes) == 1:
            ((before, after),) = changes
            if (
                before.resolution_custody is None
                and after.resolution_custody is not None
                and before == after.model_copy(update={"resolution_custody": None})
            ) or (
                before.resolution_custody is not None
                and before.resolution is None
                and after.resolution is not None
                and before == after.model_copy(update={"resolution": None})
            ):
                return
    raise ValueError(
        "a retirement record must append an admission or resolve one dependent"
    )


class RetirementAuthority:
    """Publish parent admissions and fences, and qualify cleanup without deleting a ref."""

    def __init__(
        self,
        managed: ManagedAuthority,
        authorize: Callable[
            [FenceAction, ParentResource, Custody, Dependent | None, str], bool
        ],
        observe_branch: Callable[
            [ParentResource, EffectProof], ParentBranchObservation | None
        ],
    ) -> None:
        # The verifier attributes current host ownership to the retained provision receipt.
        self.managed = managed
        self.authorize = authorize
        self.observe_branch = observe_branch

    def _checked_parent(
        self, key: ResourceKey, parent: ParentResource
    ) -> tuple[_View, IncarnationRecord]:
        view = self.managed._view()
        record = self.managed._read(view, key)
        if (
            record is None
            or record.incarnation.source != parent.source
            or record.incarnation.identity != parent.incarnation
        ):
            raise ManagedConflict("The requested parent incarnation is unavailable.")
        receipt = record.settled_branch_proof
        if receipt is None:
            raise ManagedConflict(
                "The parent branch lacks its settled provision receipt."
            )
        observation = self.observe_branch(parent, receipt)
        if (
            not isinstance(observation, ParentBranchObservation)
            or observation.status != "owned"
            or observation.parent != parent
            or observation.claim != receipt.claim
            or observation.dispatch != receipt.dispatch
            or observation.receipt_digest != receipt.receipt_digest
            or not observation.evidence
        ):
            raise ManagedConflict("Current parent branch ownership is unverified.")
        return view, record

    def _require(
        self,
        action: FenceAction,
        view: _View,
        parent: ParentResource,
        custody: Custody,
        dependent: Dependent | None = None,
    ) -> None:
        if self.authorize(action, parent, custody, dependent, view.policy) is not True:
            raise ManagedConflict(
                "The caller lacks authority for this parent operation."
            )

    def _pins(
        self, view: _View, record: IncarnationRecord
    ) -> tuple[ReadExpectation, ...]:
        next_path = record.model_copy(update={"revision": record.revision + 1}).path
        blobs = self.managed.repo.read_blobs(
            view.snapshot.tree, (record.path, next_path)
        )
        content = blobs[record.path]
        if content is None or blobs[next_path] is not None:
            raise ManagedConflict(
                "The parent order no longer admits an exact dispatch pin."
            )
        return (
            ReadExpectation(path=record.path, digest=sha256(content).hexdigest()),
            ReadExpectation(path=next_path, digest=None),
        )

    def admit(
        self,
        key: ResourceKey,
        parent: ParentResource,
        dependent: Dependent,
        custody: Custody,
        *,
        preconditions: tuple[ReadExpectation, ...] = (),
    ) -> DependentAdmission:
        """Order a dependent admission with its caller's exact reservation pins."""
        view, record = self._checked_parent(key, parent)
        self._require("admit-dependent", view, parent, custody, dependent)
        if dependent.story == key.story:
            raise ManagedConflict(
                "A resource cannot admit its own story as a dependent."
            )
        state = record.retirement
        admitted = DependentAdmission(
            parent=parent, dependent=dependent, custody=custody
        )
        existing = state.admission(dependent.operation)
        if existing is not None:
            if existing == admitted:
                return existing
            raise ManagedConflict(
                "The dependent operation already has a different admission."
            )
        if state.fence is not None:
            raise ManagedConflict(
                "The parent retirement fence excludes new dependents."
            )
        successor = state.model_copy(
            update={"admissions": (*state.admissions, admitted)}
        )
        self.managed._advance(
            view, record, preconditions=preconditions, retirement=successor
        )
        return admitted

    def admission_preconditions(
        self,
        key: ResourceKey,
        parent: ParentResource,
        dependent: Dependent,
        custody: Custody,
    ) -> tuple[ReadExpectation, ...]:
        """Bind a dependent send to the current published parent order.

        The provider must also enforce the exact observed host coordinates.
        """
        view, record = self._checked_parent(key, parent)
        self._require("dispatch-dependent", view, parent, custody, dependent)
        admitted = record.retirement.admission(dependent.operation)
        if (
            admitted is None
            or admitted.parent != parent
            or admitted.dependent != dependent
            or admitted.custody != custody
            or admitted.resolution_custody is not None
        ):
            raise ManagedConflict("The exact dependent dispatch is no longer admitted.")
        return self._pins(view, record)

    def resolve(
        self,
        key: ResourceKey,
        parent: ParentResource,
        dependent: Dependent,
        custody: Custody,
        proof: DependentResolution,
        verify: Callable[[DependentAdmission, DependentResolution], bool],
    ) -> DependentAdmission:
        """Release only after verified terminal or governed migration evidence.

        The verifier must rule out delayed writes against the exact admitted parent.
        A restart must retain the custody that published the resolution mark.
        """
        view, record = self._checked_parent(key, parent)
        self._require("resolve-dependent", view, parent, custody, dependent)
        state = record.retirement
        admitted = state.admission(dependent.operation)
        if (
            admitted is None
            or admitted.dependent != dependent
            or admitted.parent != parent
            or admitted.custody != custody
            or admitted.resolution_custody not in (None, custody)
            or proof.parent != parent
            or proof.dependent != dependent
            or proof.custody != custody
        ):
            raise ManagedConflict(
                "The proof must match the exact admitted parent, dependent and custody."
            )
        if admitted.resolution == proof:
            return admitted
        if admitted.resolution is not None:
            raise ManagedConflict(
                "The dependent already has different terminal evidence."
            )
        if admitted.resolution_custody is None:
            marked = admitted.model_copy(update={"resolution_custody": custody})
            self.managed._advance(
                view, record, retirement=state.update_admission(marked)
            )
            view, record = self._checked_parent(key, parent)
            self._require("resolve-dependent", view, parent, custody, dependent)
            state = record.retirement
            admitted = state.admission(dependent.operation)
            if admitted == marked.model_copy(update={"resolution": proof}):
                return admitted
            if admitted != marked:
                raise ManagedConflict("The dependent changed during recovery.")
        if verify(admitted, proof) is not True:
            raise ManagedConflict("The dependent effect remains unresolved.")
        current_view, current_record = self._checked_parent(key, parent)
        self._require("resolve-dependent", current_view, parent, custody, dependent)
        if current_record != record or current_view.policy != view.policy:
            raise ManagedConflict(
                "The parent authority changed during proof verification."
            )
        settled = admitted.model_copy(update={"resolution": proof})
        self.managed._advance(
            current_view, current_record, retirement=state.update_admission(settled)
        )
        return settled

    def begin_retirement(
        self, key: ResourceKey, parent: ParentResource, custody: Custody
    ) -> RetirementFence:
        view, record = self._checked_parent(key, parent)
        self._require("fence", view, parent, custody)
        if record.custody != custody or custody.kind != "terminal":
            raise ManagedConflict(
                "Current terminal custody is required to fence retirement."
            )
        state = record.retirement
        fence = RetirementFence(parent=parent, custody=custody)
        if state.fence is not None:
            if state.fence == fence:
                return fence
            raise ManagedConflict(
                "The parent has a fence for different retirement coordinates."
            )
        self.managed._advance(
            view, record, retirement=state.model_copy(update={"fence": fence})
        )
        return fence

    def readiness(
        self,
        key: ResourceKey,
        parent: ParentResource,
        custody: Custody,
        proof: HostControlProof | None,
        verify: Callable[[RetirementFence, HostControlProof], bool],
    ) -> RetirementReadiness:
        """Qualify host routes and continuous branch retention through deletion.

        Even an OID-conditioned deletion needs control that excludes replacing
        the owned branch with a foreign branch at the same ref and OID.
        """
        try:
            view, record = self._checked_parent(key, parent)
        except ManagedConflict:
            return RetirementReadiness(status="held", reason="parent-unverified")
        self._require("retirement", view, parent, custody)
        fence = record.retirement.fence
        if (
            fence is None
            or fence.parent != parent
            or fence.custody != custody
            or record.custody != custody
        ):
            return RetirementReadiness(status="held", reason="fence-unavailable")
        unresolved = tuple(
            entry.dependent
            for entry in record.retirement.admissions
            if entry.resolution is None
        )
        if unresolved:
            return RetirementReadiness(
                status="held", reason="dependents-unresolved", dependents=unresolved
            )
        if any(
            claim is not None and claim.state == "sent"
            for claim in (record.branch, record.draft)
        ):
            return RetirementReadiness(status="held", reason="effects-unresolved")
        receipt = record.settled_branch_proof
        assert receipt is not None
        if (
            proof is None
            or proof.fence != fence
            or proof.receipt_digest != receipt.receipt_digest
            or proof.retention != "continuous"
            or frozenset(proof.routes) != HOST_ROUTES
            or verify(fence, proof) is not True
        ):
            return RetirementReadiness(status="held", reason="host-control-unverified")
        return RetirementReadiness(
            status="ready", preconditions=self._pins(view, record)
        )

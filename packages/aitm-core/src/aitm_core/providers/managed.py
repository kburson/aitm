"""Versioned managed Git host port and evidence-bound capability selection."""

from collections.abc import Callable
from dataclasses import dataclass
from enum import StrEnum
from typing import TYPE_CHECKING, Annotated, Literal, Protocol, Self, runtime_checkable

from pydantic import BaseModel, ConfigDict, Field, model_validator

from aitm_core.config import PolicySnapshot
from aitm_core.managed.claims import EffectProof
from aitm_core.models.attempts import SourceSnapshot
from aitm_core.models.common import RefObservation
from aitm_core.models.config import DeliveryTarget, Name, Oid
from aitm_core.models.events import DIGEST
from aitm_core.models.operations import Positive
from aitm_core.providers.githost import GitHostProvider, RemoteRef, _check_observed_ref
from aitm_core.store.refs import RefIdentity

if TYPE_CHECKING:
    from aitm_core.ext.registry import Registry

type Evidence = Annotated[tuple[Name, ...], Field(min_length=1)]


class ManagedOperation(StrEnum):
    PROVISION = "provision"
    OBSERVE = "observe"
    READINESS = "readiness"
    DELIVER = "deliver"
    RETIRE = "retire"


class _ManagedContract(BaseModel):
    model_config = ConfigDict(
        extra="forbid", frozen=True, strict=True, revalidate_instances="always"
    )
    schema_version: Literal[1] = 1


class ManagedRequest(_ManagedContract):
    operation: ManagedOperation = Field(strict=False)
    provider: Name
    capability_version: Positive
    operation_id: Name
    story: Positive
    role: Name
    incarnation: Name
    source: RemoteRef
    target: RemoteRef
    source_head: Oid
    target_base: Oid
    pull_request: Name | None = None
    draft: bool | None = None

    @model_validator(mode="after")
    def check_scope(self) -> Self:
        if (
            self.source.repository != self.target.repository
            or self.source.ref == self.target.ref
        ):
            raise ValueError(
                "managed source and target require distinct refs in one repository"
            )
        if (
            self.operation is ManagedOperation.PROVISION
            and self.pull_request is not None
        ):
            raise ValueError(
                "provisioning takes a new PR identity from verified readback"
            )
        if (
            self.operation
            in (
                ManagedOperation.READINESS,
                ManagedOperation.DELIVER,
                ManagedOperation.RETIRE,
            )
            and self.pull_request is None
        ):
            raise ValueError("managed operation requires the exact pull request")
        if (self.operation is ManagedOperation.READINESS) != (self.draft is not None):
            raise ValueError("only readiness requests specify the desired draft flag")
        return self


class ManagedQualification(_ManagedContract):
    provider: Name
    repository: Name
    operation: ManagedOperation = Field(strict=False)
    version: Positive
    evidence: Evidence


class ManagedReceipt(_ManagedContract):
    request: ManagedRequest
    source: RefObservation
    target: RefObservation
    pull_request: Name | None = None
    draft: bool | None = None
    protected: bool | None = None
    landed_commit: Oid | None = None
    evidence: Evidence

    @model_validator(mode="after")
    def check_readback(self) -> Self:
        request = self.request
        _check_observed_ref(request.source, self.source)
        _check_observed_ref(request.target, self.target)
        if (
            request.pull_request is not None
            and self.pull_request != request.pull_request
        ):
            raise ValueError("readback belongs to a different pull request")

        operation = request.operation
        if operation is ManagedOperation.RETIRE:
            if self.source.observed_commit is not None:
                raise ValueError("retirement requires positive source-ref absence")
        elif self.source.observed_commit != request.source_head:
            raise ValueError("source readback differs from the exact requested head")

        if operation is ManagedOperation.DELIVER:
            if (
                self.landed_commit is None
                or self.landed_commit != self.target.observed_commit
            ):
                raise ValueError("delivery requires the exact landed target commit")
        elif (
            self.landed_commit is not None
            or self.target.observed_commit != request.target_base
        ):
            raise ValueError("target readback differs from the exact requested base")

        if operation is ManagedOperation.PROVISION and (
            self.pull_request is None
            or self.draft is not True
            or self.protected is not True
        ):
            raise ValueError(
                "provisioning requires the draft PR and protected-source readback"
            )
        if operation is ManagedOperation.READINESS and self.draft != request.draft:
            raise ValueError("readiness requires the requested draft flag readback")
        return self


class ManagedResult(_ManagedContract):
    request: ManagedRequest
    status: Literal["verified", "pending", "unsupported", "refused"]
    receipt: ManagedReceipt | None = None
    reason: Name | None = None
    evidence: tuple[Name, ...] = ()

    @model_validator(mode="after")
    def check_outcome(self) -> Self:
        if self.status == "verified":
            if self.receipt is None or self.receipt.request != self.request:
                raise ValueError(
                    "verified outcome requires a receipt for the exact request"
                )
        elif self.receipt is not None or self.reason is None:
            raise ValueError(
                "unverified outcome requires a reason and carries no verified receipt"
            )
        return self


class ManagedGitHostProvider(GitHostProvider, Protocol):
    def perform_managed(
        self, request: ManagedRequest, qualification: ManagedQualification
    ) -> ManagedResult: ...


OrderedRoute = Literal["push", "refresh", "ready", "redraft", "retarget", "merge"]


class ManagedPrCoordinates(_ManagedContract):
    source: SourceSnapshot
    target: DeliveryTarget
    target_base: Oid
    pull_request: Name
    draft: bool
    target_incarnation: Name | None = None
    authorization_epoch: int = Field(
        default=0, ge=0, exclude_if=lambda value: value == 0
    )


class OrderedHold(_ManagedContract):
    """The protected-default decision that must still win at the host mutation."""

    ref: Name
    revision: Oid
    decision: Literal["clear", "hold", "repair"]
    repair_pull_request: Name | None = None
    repair_head: Oid | None = None

    @model_validator(mode="after")
    def check_nomination(self) -> Self:
        RefIdentity(self.ref)
        has_nomination = (
            self.repair_pull_request is not None and self.repair_head is not None
        )
        if (self.decision == "repair") != has_nomination or (
            (self.repair_pull_request is None) != (self.repair_head is None)
        ):
            raise ValueError(
                "A repair hold must nominate an exact pull request and head."
            )
        return self


class OrderedScope(_ManagedContract):
    provider: Name
    capability_version: Positive
    operation_id: Name
    story: Positive
    role: Name
    incarnation: Name
    source: DeliveryTarget
    expected: ManagedPrCoordinates
    proof_refs: Evidence
    hold: OrderedHold | None = None

    @model_validator(mode="after")
    def exact_refs(self) -> Self:
        target = self.expected.target
        if self.source.repository != target.repository or self.source.ref == target.ref:
            raise ValueError(
                "Ordered source and target must be distinct refs in one repository."
            )
        if not all(
            ref.startswith("refs/heads/") for ref in (self.source.ref, target.ref)
        ):
            raise ValueError("Ordered effects require literal branch refs.")
        RefIdentity(self.source.ref)
        RefIdentity(target.ref)
        return self


class _ManagedSourceWrite(_ManagedContract):
    scope: OrderedScope
    result: SourceSnapshot

    @model_validator(mode="after")
    def source_changes(self) -> Self:
        if self.result.commit == self.scope.expected.source.commit:
            raise ValueError(
                "An ordered source write needs a different exact source tip."
            )
        return self


class PushManagedSource(_ManagedSourceWrite):
    route: Literal["push"] = "push"


class RefreshManagedSource(_ManagedSourceWrite):
    route: Literal["refresh"] = "refresh"


class ChangeManagedReadiness(_ManagedContract):
    route: Literal["ready", "redraft"]
    scope: OrderedScope

    @model_validator(mode="after")
    def draft_changes(self) -> Self:
        if (self.route == "ready") != self.scope.expected.draft:
            raise ValueError("A readiness effect must change the observed draft flag.")
        return self


class RetargetManagedPullRequest(_ManagedContract):
    route: Literal["retarget"] = "retarget"
    scope: OrderedScope
    destination: DeliveryTarget
    destination_base: Oid
    destination_incarnation: Name | None = None

    @model_validator(mode="after")
    def scoped_destination(self) -> Self:
        RefIdentity(self.destination.ref)
        if (
            not self.scope.expected.draft
            or not self.destination.ref.startswith("refs/heads/")
            or self.destination.repository != self.scope.source.repository
            or self.destination in (self.scope.source, self.scope.expected.target)
        ):
            raise ValueError(
                "Retarget requires a draft and distinct literal destination."
            )
        return self


class MergeManagedPullRequest(_ManagedContract):
    route: Literal["merge"] = "merge"
    scope: OrderedScope
    claim: DIGEST
    method: Literal["fast-forward", "merge", "squash", "rebase"]
    result: SourceSnapshot

    @model_validator(mode="after")
    def scoped_landing(self) -> Self:
        if (
            self.scope.expected.draft
            or self.result.commit == self.scope.expected.target_base
        ):
            raise ValueError(
                "Merge requires a ready PR and a different exact target result."
            )
        return self


OrderedManagedRequest = Annotated[
    PushManagedSource
    | RefreshManagedSource
    | ChangeManagedReadiness
    | RetargetManagedPullRequest
    | MergeManagedPullRequest,
    Field(discriminator="route"),
]


class OrderedManagedQualification(_ManagedContract):
    provider: Name
    repository: Name
    route: OrderedRoute
    version: Positive
    intent: DIGEST
    evidence: Evidence

    def matches(self, request: OrderedManagedRequest, intent: str) -> bool:
        scope = request.scope
        return (
            self.provider,
            self.repository,
            self.route,
            self.version,
            self.intent,
        ) == (
            scope.provider,
            scope.source.repository,
            request.route,
            scope.capability_version,
            intent,
        )


class OrderedManagedDispatch(_ManagedContract):
    request: OrderedManagedRequest
    intent: DIGEST
    claim: DIGEST
    dispatch: Name
    delivery_claim: DIGEST | None = None

    @model_validator(mode="after")
    def exact_delivery_authority(self) -> Self:
        if isinstance(self.request, MergeManagedPullRequest) != (
            self.delivery_claim is not None
        ):
            raise ValueError(
                "Only ordered merge requires a published C41 claim digest."
            )
        return self


class OrderedManagedReceipt(_ManagedContract):
    send: OrderedManagedDispatch
    coordinates: ManagedPrCoordinates
    evidence: Evidence
    landed: SourceSnapshot | None = None
    source_retained: Literal[True] | None = None

    @model_validator(mode="after")
    def scoped_result(self) -> Self:
        request = self.send.request
        expected = request.scope.expected
        if isinstance(request, (PushManagedSource, RefreshManagedSource)):
            expected = expected.model_copy(
                update={
                    "source": request.result,
                    "authorization_epoch": expected.authorization_epoch + 1,
                }
            )
        elif isinstance(request, ChangeManagedReadiness):
            expected = expected.model_copy(update={"draft": request.route == "redraft"})
        elif isinstance(request, RetargetManagedPullRequest):
            expected = expected.model_copy(
                update={
                    "target": request.destination,
                    "target_base": request.destination_base,
                    "target_incarnation": request.destination_incarnation,
                    "authorization_epoch": expected.authorization_epoch + 1,
                }
            )
        elif isinstance(request, MergeManagedPullRequest):
            expected = expected.model_copy(
                update={"target_base": request.result.commit}
            )
            if self.landed != request.result or self.source_retained is not True:
                raise ValueError(
                    "Exact merge readback needs its landed result and retained source."
                )
        if (
            self.coordinates != expected
            or not isinstance(request, MergeManagedPullRequest)
            and (self.landed is not None or self.source_retained is not None)
        ):
            raise ValueError(
                "Ordered readback differs from the requested effect and scope."
            )
        return self


@runtime_checkable
class OrderedManagedGitHostProvider(ManagedGitHostProvider, Protocol):
    def qualify_ordered(
        self, request: OrderedManagedRequest, intent: str
    ) -> OrderedManagedQualification | None: ...

    def dispatch_ordered(
        self, send: OrderedManagedDispatch, qualification: OrderedManagedQualification
    ) -> None:
        """Conditionally enforce all live predicates at the host mutation."""
        ...

    def observe_ordered(
        self, request: OrderedManagedRequest, claim: str, dispatch: str
    ) -> OrderedManagedReceipt | EffectProof | None:
        """Read attributable exact evidence without issuing a host mutation."""
        ...


class ManagedProviderRegistration(_ManagedContract):
    factory: Callable[[], ManagedGitHostProvider]
    capabilities: Annotated[
        tuple[tuple[ManagedOperation, Positive], ...], Field(min_length=1)
    ]

    ordered_capabilities: tuple[tuple[OrderedRoute, Positive], ...] = Field(
        default=(), exclude_if=lambda value: not value
    )

    @model_validator(mode="after")
    def check_capabilities(self) -> Self:
        if len(set(self.capabilities)) != len(self.capabilities) or len(
            set(self.ordered_capabilities)
        ) != len(self.ordered_capabilities):
            raise ValueError("duplicate managed capability and version")
        return self


@dataclass(frozen=True, slots=True)
class ManagedAvailability:
    status: Literal["available", "unavailable"]
    reason: str | None = None
    factory: Callable[[], ManagedGitHostProvider] | None = None
    qualification: ManagedQualification | None = None


def resolve_managed(
    policy: PolicySnapshot,
    registry: "Registry",
    request: ManagedRequest,
    qualification: ManagedQualification | None,
) -> ManagedAvailability:
    """Select a qualified declared port without instantiating the provider."""
    if (
        request.provider == "none"
        or policy.config.providers.githost != request.provider
    ):
        return ManagedAvailability("unavailable", reason="Git host is not selected")
    if request.target.repository != policy.routing.code_repository:
        return ManagedAvailability(
            "unavailable", reason="repository differs from the routing anchor"
        )
    if policy.writes_fenced and request.operation is not ManagedOperation.OBSERVE:
        return ManagedAvailability(
            "unavailable", reason="managed mutation is blocked by the routing fence"
        )
    declared = registry.extension_status(request.provider)
    manifest = declared.registration
    if manifest is None:
        return ManagedAvailability("unavailable", reason=declared.reason)
    if request.provider not in policy.config.extensions.enabled:
        return ManagedAvailability(
            "unavailable", reason="Git host is disabled by committed policy"
        )
    port = manifest.managed_provider
    if port is None:
        return ManagedAvailability(
            "unavailable", reason="managed Git host is unsupported"
        )
    if (request.operation, request.capability_version) not in port.capabilities:
        return ManagedAvailability(
            "unavailable", reason="managed capability version is unsupported"
        )
    if qualification is None or (
        qualification.provider,
        qualification.repository,
        qualification.operation,
        qualification.version,
    ) != (
        request.provider,
        request.target.repository,
        request.operation,
        request.capability_version,
    ):
        return ManagedAvailability(
            "unavailable", reason="exact scope requires a matching qualification"
        )
    return ManagedAvailability(
        "available", factory=port.factory, qualification=qualification
    )


def resolve_ordered_managed(
    policy: PolicySnapshot,
    registry: "Registry",
    request: OrderedManagedRequest,
    *,
    observe_only: bool = False,
) -> OrderedManagedGitHostProvider | None:
    """Resolve an explicitly opted-in route through the configured C80 registration."""
    scope = request.scope
    if (
        scope.provider == "none"
        or policy.config.providers.githost != scope.provider
        or scope.source.repository != policy.routing.code_repository
        or scope.provider not in policy.config.extensions.enabled
        or policy.writes_fenced
        and not observe_only
    ):
        return None
    manifest = registry.extension_status(scope.provider).registration
    port = None if manifest is None else manifest.managed_provider
    if (
        port is None
        or (request.route, scope.capability_version) not in port.ordered_capabilities
    ):
        return None
    provider = port.factory()
    return provider if isinstance(provider, OrderedManagedGitHostProvider) else None

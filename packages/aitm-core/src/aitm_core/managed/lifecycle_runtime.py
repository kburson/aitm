"""Trusted runtime projections for the installed managed lifecycle commands."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, Literal, Protocol, runtime_checkable

if TYPE_CHECKING:
    from collections.abc import Callable

    from aitm_core.cli.managed_catalog import ManagedArguments, PrReviewDetail
    from aitm_core.managed.governed_state import GovernedIntent
    from aitm_core.managed.integration_resource import IntegrationResourceRequest
    from aitm_core.managed.operations import GovernedPrService, ObservationScope
    from aitm_core.managed.provision import ProvisioningService, ProvisionRequest
    from aitm_core.managed.retire import RetirementIntent, RetirementService
    from aitm_core.managed.targets import (
        AuthorizeTarget,
        ObserveTarget,
        TargetBackfillRequest,
    )
    from aitm_core.models.operations import ReadExpectation
    from aitm_core.providers.managed import OrderedManagedRequest
    from aitm_core.services import PolicyPreflight, ServicePorts
    from aitm_core.store.backend import Snapshot
    from aitm_core.store.installation import Installation


@dataclass(frozen=True, slots=True)
class ManagedLifecycleAccess:
    """Authenticated coordinates produced by an installed runtime, never CLI fields."""

    installation: Installation
    story: int
    session: str
    capability: str
    version: int = 1
    binding: str | None = None
    generation: int | None = None
    operation_id: str | None = None


@dataclass(frozen=True, slots=True)
class ProvisionInvocation:
    access: ManagedLifecycleAccess
    service: ProvisioningService
    request: ProvisionRequest | IntegrationResourceRequest


@dataclass(frozen=True, slots=True)
class PickupInvocation:
    access: ManagedLifecycleAccess
    ports: ServicePorts


@dataclass(frozen=True, slots=True)
class BackfillInvocation:
    access: ManagedLifecycleAccess
    request: TargetBackfillRequest
    authorize: AuthorizeTarget
    observe: ObserveTarget
    ports: ServicePorts


@dataclass(frozen=True, slots=True)
class RetirementInvocation:
    access: ManagedLifecycleAccess
    service: RetirementService
    intent: RetirementIntent


@dataclass(frozen=True, slots=True)
class GovernedPrEffectInvocation:
    access: ManagedLifecycleAccess
    service: GovernedPrService
    request: OrderedManagedRequest


@dataclass(frozen=True, slots=True)
class ScopedReviewEvidence:
    scope: ObservationScope
    detail: PrReviewDetail


@dataclass(frozen=True, slots=True)
class GovernedPrReadInvocation:
    access: ManagedLifecycleAccess
    service: GovernedPrService
    scope: ObservationScope
    review_evidence: (
        Callable[[ObservationScope], ScopedReviewEvidence | None] | None
    ) = None


@dataclass(frozen=True, slots=True)
class RetainedGovernedIntent:
    intent: GovernedIntent
    snapshot: Snapshot
    record: ReadExpectation


@dataclass(frozen=True, slots=True)
class GovernedPrRecoveryInvocation:
    access: ManagedLifecycleAccess
    service: GovernedPrService
    original: RetainedGovernedIntent


type ManagedLifecycleInvocation = (
    ProvisionInvocation
    | PickupInvocation
    | BackfillInvocation
    | RetirementInvocation
    | GovernedPrEffectInvocation
    | GovernedPrReadInvocation
    | GovernedPrRecoveryInvocation
)


@runtime_checkable
class ManagedLifecycleRuntime(Protocol):
    def resolve(
        self, operation: str, expected: ManagedArguments
    ) -> ManagedLifecycleInvocation | None:
        """Authenticate the caller and derive scoped authority from verified current state."""
        ...


type HostedPhase = Literal[
    "promote",
    "demote",
    "review.pass",
    "review.changes",
    "evidence.reconcile",
    "signoff",
    "dispose",
    "test",
]


@dataclass(frozen=True, slots=True)
class HostedPhaseRequest:
    """Expected input to one existing installed phase command."""

    operation: HostedPhase
    story: int
    binding: str
    generation: int
    session: str


@dataclass(frozen=True, slots=True)
class HostedPhaseInvocation:
    access: ManagedLifecycleAccess
    ports: ServicePorts


@runtime_checkable
class HostedPhaseRuntime(Protocol):
    def resolve_hosted_phase(
        self, request: HostedPhaseRequest
    ) -> HostedPhaseInvocation | None:
        """Find authenticated authority for the exact phase and holder."""
        ...


@dataclass(frozen=True, slots=True)
class InstalledManagedRuntime:
    """Keep the installed provider's projected authority inside its selected anchor."""

    installation: Installation
    runtime: ManagedLifecycleRuntime

    def resolve(
        self, operation: str, expected: ManagedArguments
    ) -> ManagedLifecycleInvocation | None:
        invocation = self.runtime.resolve(operation, expected)
        access = getattr(invocation, "access", None)
        if (
            not isinstance(access, ManagedLifecycleAccess)
            or access.installation != self.installation
        ):
            return None
        return invocation

    def resolve_hosted_phase(
        self, request: HostedPhaseRequest
    ) -> HostedPhaseInvocation | None:
        if request.operation == "delivery.observe" or not isinstance(
            self.runtime, HostedPhaseRuntime
        ):
            return None
        invocation = self.runtime.resolve_hosted_phase(request)
        if not isinstance(invocation, HostedPhaseInvocation) or not isinstance(
            invocation.access, ManagedLifecycleAccess
        ):
            return None
        if invocation.access.installation != self.installation:
            from aitm_core.store.workspace import BindingConflict

            raise BindingConflict(
                "The authenticated hosted phase uses a different installation."
            )
        return invocation


def select_installed_managed_runtime(
    installation: Installation, preflight: PolicyPreflight
) -> InstalledManagedRuntime | None:
    """Mount a registered runtime from an already selected installed policy."""
    from aitm_core.ext.discovery import discover_installed
    from aitm_core.ext.registry import RegistrationError
    from aitm_core.models.common import LocalOutcome
    from aitm_core.store.fetch import Freshness
    from aitm_core.store.objects import GitCommandError

    policy = preflight.policy
    if (
        preflight.outcome != LocalOutcome.COMPLETED
        or policy is None
        or policy.writes_fenced
        or preflight.views.code_freshness not in (Freshness.FRESH, Freshness.LOCAL_ONLY)
    ):
        return None
    provider = policy.config.providers.githost
    if provider == "none" or provider not in policy.config.extensions.enabled:
        return None
    try:
        extension = discover_installed(policy).extension_status(provider).registration
        if extension is None or extension.managed_lifecycle is None:
            return None
        runtime = extension.managed_lifecycle.factory(installation, policy)
    except (OSError, GitCommandError, RegistrationError, ValueError):
        return None
    if not isinstance(runtime, ManagedLifecycleRuntime):
        return None
    return InstalledManagedRuntime(installation, runtime)

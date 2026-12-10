"""Trusted runtime projections for the installed managed lifecycle commands."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, Protocol, runtime_checkable

if TYPE_CHECKING:
    from aitm_core.cli.managed_catalog import ManagedArguments
    from aitm_core.managed.integration_resource import IntegrationResourceRequest
    from aitm_core.managed.provision import ProvisioningService, ProvisionRequest
    from aitm_core.managed.retire import RetirementIntent, RetirementService
    from aitm_core.managed.targets import (
        AuthorizeTarget,
        ObserveTarget,
        TargetBackfillRequest,
    )
    from aitm_core.services import ServicePorts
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


type ManagedLifecycleInvocation = (
    ProvisionInvocation | PickupInvocation | BackfillInvocation | RetirementInvocation
)


@runtime_checkable
class ManagedLifecycleRuntime(Protocol):
    def resolve(
        self, operation: str, expected: ManagedArguments
    ) -> ManagedLifecycleInvocation | None:
        """Authenticate the caller and derive scoped authority from verified current state."""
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

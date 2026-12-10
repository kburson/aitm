"""Data-only contracts for managed CLI and receiving transports."""

from collections.abc import Iterable
from dataclasses import dataclass
from types import MappingProxyType
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field

from aitm_core.models.common import CommandResult, LocalOutcome

from .catalog import MANAGED_MODULE

Text = Annotated[str, Field(min_length=1, pattern=r"\S")]
Positive = Annotated[int, Field(gt=0)]
Branch = Annotated[str, Field(pattern=r"^refs/heads/[^\s]+$")]


class ManagedFact(BaseModel):
    model_config = ConfigDict(
        extra="forbid", frozen=True, strict=True, serialize_by_alias=True
    )


class ManagedArguments(ManagedFact):
    version: Literal[1] = Field(default=1, description="Managed operation version.")


class CatalogArguments(ManagedArguments):
    operation_id: Text | None = Field(
        default=None, description="Describe only this operation."
    )


class ScopedArguments(ManagedArguments):
    story: Positive = Field(description="Exact story number.")
    session: Text = Field(description="Expected authenticated session.")


class CreateArguments(ScopedArguments):
    operation_id: Text | None = Field(
        default=None, description="Expected resource operation."
    )


class ReconcileArguments(ScopedArguments):
    operation_id: Text = Field(description="Original operation or recovery identity.")


class PickupArguments(ScopedArguments):
    binding: Text = Field(description="Current planning binding.")
    generation: Positive = Field(description="Current binding generation.")
    target: Text | None = Field(
        default=None, description="Expected configured Develop state."
    )


class BackfillArguments(ScopedArguments):
    source: Branch = Field(description="Literal working branch ref.")
    target: Branch = Field(description="Literal delivery target ref.")
    target_incarnation: Text | None = Field(
        default=None, description="Expected target incarnation."
    )
    operation_id: Text | None = Field(
        default=None, description="Expected publication operation."
    )


class RetireArguments(ScopedArguments):
    operation_id: Text = Field(
        description="Exact terminal intent or recovery identity."
    )


class ProvisionDetail(ManagedFact):
    status: Literal["verified", "pending", "refused", "unsupported"]
    story: Positive
    source: Branch
    target: Branch
    incarnation: Text
    pull_request: Text | None = None
    proof_refs: tuple[str, ...] = ()


class PickupDetail(ManagedFact):
    story: Positive
    binding: Text
    generation: Positive
    target: Text


class BackfillDetail(ManagedFact):
    story: Positive
    source: Branch
    target: Branch
    target_incarnation: Text | None = None


class RetirementDetail(ManagedFact):
    status: Literal["verified", "pending", "held", "unsupported"]
    story: Positive
    source: Branch
    incarnation: Text
    pull_request: Text
    invalidate_host_evidence: bool = False


class CatalogEntry(ManagedFact):
    operation: Text
    command: tuple[str, str]
    help: Text
    effect: Text
    capability: Text | None
    version: Positive
    arguments: dict[str, object]
    result: dict[str, object]


class CatalogDetail(ManagedFact):
    schema_version: Literal["aitm.managed-operation-catalog/v1"] = Field(
        default="aitm.managed-operation-catalog/v1", alias="schema"
    )
    operations: tuple[CatalogEntry, ...]


class ManagedLifecycleResult[Detail: ManagedFact](ManagedFact):
    schema_version: Literal["aitm.managed-operation-result/v1"] = Field(
        default="aitm.managed-operation-result/v1", alias="schema"
    )
    operation: Text
    result: CommandResult
    detail: Detail | None = None

    @property
    def exit_code(self) -> int:
        return self.result.exit_code

    @property
    def local(self):
        return self.result.local

    @property
    def evidence(self) -> tuple[str, ...]:
        return self.result.evidence


@dataclass(frozen=True, slots=True)
class ManagedRouteSpec:
    operation: str
    command: tuple[str, str]
    help: str
    effect: str
    capability: str | None
    arguments: type[ManagedArguments]
    result: type[ManagedLifecycleResult]
    handler: str
    module: str = MANAGED_MODULE
    version: int = 1

    def describe(self) -> CatalogEntry:
        return CatalogEntry(
            operation=self.operation,
            command=self.command,
            help=self.help,
            effect=self.effect,
            capability=self.capability,
            version=self.version,
            arguments=self.arguments.model_json_schema(),
            result=self.result.model_json_schema(),
        )


def build_managed_registry(
    specs: Iterable[ManagedRouteSpec],
) -> MappingProxyType[str, ManagedRouteSpec]:
    entries = {}
    paths = set()
    for spec in specs:
        if spec.operation in entries or spec.command in paths or spec.version != 1:
            raise ValueError("Conflicting managed operation, command or version.")
        entries[spec.operation] = spec
        paths.add(spec.command)
    return MappingProxyType(entries)


MANAGED_OPERATIONS = build_managed_registry(
    (
        ManagedRouteSpec(
            "core.managed.catalog",
            ("managed", "catalog"),
            "Describe the versioned managed operations.",
            "read",
            None,
            CatalogArguments,
            ManagedLifecycleResult[CatalogDetail],
            "describe_catalog",
        ),
        ManagedRouteSpec(
            "core.managed.create",
            ("managed", "create"),
            "Prepare the exact declared managed branch and draft.",
            "provision",
            "core.managed.create",
            CreateArguments,
            ManagedLifecycleResult[ProvisionDetail],
            "create",
        ),
        ManagedRouteSpec(
            "core.managed.reconcile",
            ("managed", "reconcile"),
            "Reconcile the original managed resource operation.",
            "recover",
            "core.managed.reconcile",
            ReconcileArguments,
            ManagedLifecycleResult[ProvisionDetail],
            "reconcile",
        ),
        ManagedRouteSpec(
            "core.managed.pickup",
            ("managed", "pickup"),
            "Enter Develop through the configured managed preparation.",
            "transition",
            "core.managed.pickup",
            PickupArguments,
            ManagedLifecycleResult[PickupDetail],
            "pickup",
        ),
        ManagedRouteSpec(
            "core.managed.backfill",
            ("managed", "backfill"),
            "Record an authorized literal delivery target.",
            "planning-write",
            "core.managed.backfill",
            BackfillArguments,
            ManagedLifecycleResult[BackfillDetail],
            "backfill",
        ),
        ManagedRouteSpec(
            "core.managed.retire",
            ("managed", "retire"),
            "Resume qualified terminal cleanup for the exact resource.",
            "terminal-cleanup",
            "core.managed.retire",
            RetireArguments,
            ManagedLifecycleResult[RetirementDetail],
            "retire",
        ),
    )
)

MANAGED_COMMANDS = MappingProxyType(
    {spec.command: spec for spec in MANAGED_OPERATIONS.values()}
)


def group_help(identity: str) -> ManagedLifecycleResult:
    children = ", ".join(sorted(command[1] for command in MANAGED_COMMANDS))
    return ManagedLifecycleResult(
        operation="core.managed.catalog",
        result=CommandResult(
            operation_id=identity,
            local=LocalOutcome.COMPLETED,
            evidence=(f"Managed Core commands. Subcommands: {children}.",),
        ),
    )

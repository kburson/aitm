"""Data-only contracts for managed CLI and receiving transports."""

from collections.abc import Iterable
from dataclasses import dataclass
from types import MappingProxyType
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field

from aitm_core.models.attempts import SourceSnapshot
from aitm_core.models.common import CommandResult, LocalOutcome
from aitm_core.models.config import Oid
from aitm_core.models.events import DIGEST
from aitm_core.models.source_review import CodeReviewSource, SourceFinding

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


class PrArguments(ScopedArguments):
    binding: Text = Field(description="Expected implementation binding.")
    generation: Positive = Field(description="Expected binding generation.")
    pull_request: Text = Field(description="Expected managed pull request.")
    incarnation: Text = Field(description="Expected managed resource incarnation.")


class PrOperationArguments(PrArguments):
    operation_id: Text = Field(description="Exact governed operation identity.")


class PrSourceArguments(PrOperationArguments):
    head: Oid = Field(description="Proposed exact source commit.")
    tree: Oid = Field(description="Proposed exact source tree.")


class PrRetargetArguments(PrOperationArguments):
    destination: Branch = Field(description="Literal target branch.")
    destination_base: Oid = Field(description="Expected destination tip.")
    destination_incarnation: Text | None = Field(
        default=None, description="Expected managed destination incarnation."
    )


class PrMergeArguments(PrOperationArguments):
    head: Oid = Field(description="Proposed exact landed commit.")
    tree: Oid = Field(description="Proposed exact landed tree.")
    method: Literal["fast-forward", "merge", "squash", "rebase"] = Field(
        description="Independently authorized delivery method."
    )


class PrObserveArguments(PrArguments):
    fields: tuple[Literal["state", "ci", "review"], ...] = Field(
        strict=False, description="JSON array of the requested scoped evidence fields."
    )


class PrDetail(ManagedFact):
    story: Positive
    repository: Text
    pull_request: Text
    incarnation: Text


class PrEffectDetail(PrDetail):
    operation_id: Text
    status: Literal[
        "admitted",
        "blocked",
        "unavailable",
        "prepared",
        "pending",
        "verified",
        "unsupported",
        "held",
        "refused",
        "conflict",
        "historical",
    ]
    reason: Text | None = None
    dispatch: Text | None = None
    ordered_claim: DIGEST | None = None
    delivery_claim: DIGEST | None = None
    source: SourceSnapshot | None = None
    target: Branch | None = None
    target_base: Oid | None = None
    draft: bool | None = None
    result: SourceSnapshot | None = None
    proof_refs: tuple[Text, ...] = ()


class PrRefreshDetail(PrDetail):
    status: Literal["retained", "rework", "unchanged", "unavailable"]
    reason: Text | None = None
    previous_base: Oid | None = None
    current_base: Oid | None = None
    review_id: Text | None = None
    activation_event: Text | None = None
    proof_ref: Text | None = None


class PrReviewDetail(ManagedFact):
    review_id: Text
    source: CodeReviewSource
    verdict: Literal["pass", "changes"]
    findings: tuple[SourceFinding, ...]
    projection: Literal["pending", "verified", "unavailable"]
    projection_refs: tuple[Text, ...] = ()


class PrObserveDetail(PrDetail):
    state: Literal["draft", "open", "closed", "merged"] | None = None
    ci: Literal["pending", "passed", "failed", "unavailable"] | None = None
    review: (
        Literal["pending", "approved", "changes-requested", "unavailable"] | None
    ) = None
    independent_review: PrReviewDetail | None = None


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


def _pr_spec(suffix, help_text, effect, arguments, detail, handler) -> ManagedRouteSpec:
    operation = f"core.managed.pr.{suffix}"
    return ManagedRouteSpec(
        operation,
        ("managed", f"pr-{suffix}"),
        help_text,
        effect,
        operation,
        arguments,
        ManagedLifecycleResult[detail],
        handler,
        module="aitm_core.cli.managed_pr",
    )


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
        _pr_spec(
            "push",
            "Push the exact locally qualified source.",
            "host-write",
            PrSourceArguments,
            PrEffectDetail,
            "push",
        ),
        _pr_spec(
            "refresh-source",
            "Refresh the source through its exact grant.",
            "host-write",
            PrSourceArguments,
            PrEffectDetail,
            "refresh_source",
        ),
        _pr_spec(
            "refresh-target",
            "Refresh same-target evidence on the exact pull request.",
            "evidence",
            PrArguments,
            PrRefreshDetail,
            "refresh_target",
        ),
        _pr_spec(
            "ready",
            "Mark the current qualified pull request ready.",
            "host-write",
            PrOperationArguments,
            PrEffectDetail,
            "ready",
        ),
        _pr_spec(
            "retarget",
            "Retarget the exact draft with destination authority.",
            "host-write",
            PrRetargetArguments,
            PrEffectDetail,
            "retarget",
        ),
        _pr_spec(
            "merge",
            "Deliver through exact governed merge and C41 admission.",
            "host-write",
            PrMergeArguments,
            PrEffectDetail,
            "merge",
        ),
        _pr_spec(
            "reconcile",
            "Reconcile an original governed pull request effect.",
            "recover",
            PrOperationArguments,
            PrEffectDetail,
            "reconcile",
        ),
        _pr_spec(
            "observe",
            "Read scoped pull request, Review and Test evidence.",
            "read",
            PrObserveArguments,
            PrObserveDetail,
            "observe",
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

"""Managed PR commands keep typed scope and outcome on the shared CLI."""

from dataclasses import replace
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from typer.testing import CliRunner

from aitm_core.cli.app import build_cli
from aitm_core.cli.managed_lifecycle import dispatch_managed
from aitm_core.managed.lifecycle_runtime import ManagedLifecycleAccess
from aitm_core.managed.operations import ObservationScope
from aitm_core.models.common import LocalOutcome
from aitm_core.services import ServicePorts
from tests.unit.test_managed_lifecycle_cli import FixtureRuntime

PR_OBSERVE = "core.managed.pr.observe"
BASE_ARGS = {
    "story": 42,
    "session": "writer",
    "binding": "lease",
    "generation": 2,
    "pull_request": "123",
    "incarnation": "inc-42",
}


def test_managed_pr_catalog_shares_installed_schema_and_keeps_c87_arguments():
    runner = CliRunner()
    catalog = runner.invoke(build_cli(), ["managed", "catalog", "--json"])
    from json import loads

    assert catalog.exit_code == 0, catalog.output
    operations = {
        entry["operation"]: entry
        for entry in loads(catalog.output)["detail"]["operations"]
    }
    assert "binding" not in operations["core.managed.create"]["arguments"]["required"]
    for suffix in (
        "push",
        "refresh-source",
        "refresh-target",
        "ready",
        "retarget",
        "merge",
        "reconcile",
        "observe",
    ):
        spec = operations[f"core.managed.pr.{suffix}"]
        assert {
            "story",
            "session",
            "binding",
            "generation",
            "pull_request",
            "incarnation",
        } <= set(spec["arguments"]["required"])
        help_result = runner.invoke(build_cli(), [*spec["command"], "--help"])
        assert help_result.exit_code == 0 and "--binding" in help_result.output
        unavailable = dispatch_managed(spec["operation"], BASE_ARGS)
        assert unavailable.operation == spec["operation"]


@pytest.mark.parametrize("drift", [None, "generation", "pull_request", "repository"])
def test_scoped_pr_observation_checks_identity_before_service(drift):
    from aitm_core.managed.lifecycle_runtime import GovernedPrReadInvocation

    scope = ObservationScope("team/repo", "123", "inc-42", 42, "lease", 2)
    access = ManagedLifecycleAccess(
        SimpleNamespace(code_repository="team/repo"),
        42,
        "writer",
        PR_OBSERVE,
        binding="lease",
        generation=2,
    )
    service = Mock()
    service.observe_pr.return_value = {"state": "open", "review": "approved"}
    raw = BASE_ARGS | {"fields": ("state", "review")}
    if drift == "generation":
        raw["generation"] = 1
    if drift == "pull_request":
        raw["pull_request"] = "777"
    if drift == "repository":
        scope = replace(scope, repository="other/repo")
    invocation = GovernedPrReadInvocation(access, service, scope)
    runtime = FixtureRuntime({PR_OBSERVE: invocation})
    result = dispatch_managed(PR_OBSERVE, raw, runtime=runtime)
    if drift:
        assert result.local == LocalOutcome.REFUSED
        service.observe_pr.assert_not_called()
    else:
        assert result.local == LocalOutcome.COMPLETED
        assert result.detail.state == "open"
        assert result.detail.review == "approved"
        service.observe_pr.assert_called_once_with(
            "writer", scope, frozenset({"state", "review"})
        )
        mounted = CliRunner().invoke(
            build_cli(ports=ServicePorts(managed_lifecycle=runtime)),
            [
                "managed",
                "pr-observe",
                "42",
                "--session",
                "writer",
                "--binding",
                "lease",
                "--generation",
                "2",
                "--pull-request",
                "123",
                "--incarnation",
                "inc-42",
                "--fields",
                '["state","review"]',
                "--json",
            ],
        )
        assert mounted.exit_code == 0, mounted.output
        assert type(result).model_validate_json(mounted.output).detail == result.detail


@pytest.mark.parametrize(
    ("family", "status", "local", "publication", "retry"),
    [
        ("decision", "admitted", "unavailable", "not-applicable", False),
        ("decision", "blocked", "refused", "not-applicable", False),
        ("decision", "unavailable", "unavailable", "not-applicable", False),
        ("effect", "prepared", "unavailable", "pending", True),
        ("effect", "pending", "unavailable", "pending", True),
        ("effect", "unsupported", "unavailable", "not-applicable", False),
        ("effect", "held", "conflict", "not-applicable", False),
        ("effect", "verified", "completed", "verified", False),
        ("delivery", "verified", "completed", "verified", False),
        ("delivery", "pending", "unavailable", "pending", True),
        ("delivery", "refused", "refused", "not-applicable", False),
        ("delivery", "conflict", "conflict", "not-applicable", False),
        ("delivery", "historical", "conflict", "not-applicable", False),
    ],
)
def test_pr_outcome_preserves_typed_status_and_only_verified_effect(
    family, status, local, publication, retry
):
    from aitm_core.cli.managed_pr import _project
    from aitm_core.delivery.proofs import RevisionMapping, VerifiedDeliveryProof
    from aitm_core.delivery.reconcile import ManagedDeliveryResult
    from aitm_core.managed.governed_effects import GovernedEffectResult
    from aitm_core.managed.operations import GovernedPrDecision
    from aitm_core.models.attempts import SourceSnapshot
    from aitm_core.models.common import CommandResult
    from aitm_core.providers.managed import OrderedManagedDispatch, PushManagedSource
    from aitm_core.store.backend import OperationResult, Snapshot
    from tests.unit.test_c88_hosted_refresh import delivery_material, intent_for
    from tests.unit.test_governed_effects import NEW_SOURCE, Host, scope

    material = delivery_material()
    _, review, target, result = material
    selected = ObservationScope(
        target.repository, "17", "incarnation", review.story, "binding", 1
    )
    operation = "original-effect"
    if family == "decision":
        reply = GovernedPrDecision(status, "qualified-policy-result")
    elif family == "effect":
        receipt = None
        if status == "verified":
            host = Host()
            request = PushManagedSource(scope=scope(operation), result=NEW_SOURCE)
            bound = request.scope
            selected = ObservationScope(
                bound.source.repository,
                bound.expected.pull_request,
                bound.incarnation,
                bound.story,
                "binding",
                1,
            )
            digest = "1" * 64
            send = OrderedManagedDispatch(
                request=request, intent=digest, claim=digest, dispatch="dispatch"
            )
            host.dispatch_ordered(send, host.qualify_ordered(request, digest))
            receipt = host.receipts[send.dispatch]
        reply = GovernedEffectResult(status, receipt=receipt)
    else:
        proof = planning = None
        if status in ("verified", "historical"):
            intent = intent_for(material, False)
            source = SourceSnapshot(
                commit=review.reviewed.head, tree=review.reviewed.tree
            )
            proof = VerifiedDeliveryProof(
                review=review,
                target=target,
                authority="managed-git",
                method=intent.method,
                previous_target=intent.previous_target,
                merge_base=intent.merge_base,
                result=result,
                ordered_parents=(intent.previous_target, source.commit),
                mapping=(RevisionMapping(source=source, result=result),),
                proof_refs=("delivery-proof",),
            )
        if status == "verified":
            planning = OperationResult(
                CommandResult(
                    operation_id="delivery-proof",
                    local="completed",
                    publication="verified",
                ),
                Snapshot("store", "revision", "tree"),
            )
        reply = ManagedDeliveryResult(status, proof=proof, planning=planning)
    command, detail = _project(reply, selected, operation)
    assert (command.local, command.publication, detail.status) == (
        local,
        publication,
        status,
    )
    assert command.recovery == (operation if retry else None)
    assert command.operation_id == operation
    if status == "historical":
        assert detail.result == result


@pytest.mark.parametrize(
    ("status", "local", "publication"),
    [
        ("retained", "completed", "verified"),
        ("rework", "refused", "verified"),
        ("unchanged", "completed", "not-applicable"),
        ("unavailable", "unavailable", "not-applicable"),
    ],
)
def test_target_refresh_projects_comparison_separately_from_effect(
    status, local, publication
):
    from aitm_core.cli.managed_catalog import PrArguments
    from aitm_core.cli.managed_pr import refresh_target
    from aitm_core.managed.lifecycle_runtime import GovernedPrReadInvocation
    from aitm_core.managed.operations import RefreshDecision
    from aitm_core.verification.review_equivalence import (
        ReviewCandidate,
        compare_review_scope,
    )
    from tests.unit.test_c99_review_equivalence import scopes

    previous, current = scopes()
    if status == "unchanged":
        current = ReviewCandidate(previous.scope)
    elif status == "rework":
        current = replace(
            current,
            scope=current.scope.model_copy(update={"diff_digest": "7" * 64}),
        )
    comparison = (
        None if status == "unavailable" else compare_review_scope(previous, current)
    )
    hosted = current.scope
    repository = hosted.source.repository
    scope = ObservationScope(
        repository,
        str(hosted.pull_request),
        hosted.incarnation,
        hosted.story,
        "lease",
        hosted.generation,
    )
    access = ManagedLifecycleAccess(
        SimpleNamespace(code_repository=repository),
        scope.story,
        "writer",
        "core.managed.pr.refresh-target",
        binding=scope.binding,
        generation=scope.generation,
    )
    arguments = BASE_ARGS | {
        "story": scope.story,
        "pull_request": scope.pull_request,
        "incarnation": scope.incarnation,
        "generation": scope.generation,
    }
    service = Mock()
    service.refresh_target.return_value = RefreshDecision(
        status,
        "candidate-policy-result",
        comparison,
        "published-refresh" if status in ("retained", "rework") else None,
    )
    command, detail = refresh_target(
        PrArguments(**arguments),
        GovernedPrReadInvocation(access, service, scope),
        "read",
    )
    assert (command.local, command.publication, detail.status) == (
        local,
        publication,
        status,
    )
    assert detail.proof_ref == service.refresh_target.return_value.proof_ref


@pytest.mark.parametrize("family", ["effect", "delivery", "unknown"])
def test_verified_command_requires_consistent_delivered_evidence(family):
    from aitm_core.cli.managed_pr import _project
    from aitm_core.delivery.reconcile import ManagedDeliveryResult
    from aitm_core.managed.governed_effects import GovernedEffectResult

    reply = {
        "effect": GovernedEffectResult("verified"),
        "delivery": ManagedDeliveryResult("verified"),
        "unknown": object(),
    }[family]
    with pytest.raises(ValueError, match="evidence|receipt|Unexpected"):
        _project(
            reply,
            ObservationScope("team/repo", "123", "inc-42", 42, "lease", 2),
            "original",
        )


def test_missing_pr_handler_is_discoverable_without_resolving_runtime(monkeypatch):
    from aitm_core.cli import managed_pr

    monkeypatch.delattr(managed_pr, "observe")
    runtime = Mock()
    result = dispatch_managed(
        PR_OBSERVE, BASE_ARGS | {"fields": ["state"]}, runtime=runtime
    )
    assert result.local == LocalOutcome.UNAVAILABLE
    assert "handler is unavailable" in result.evidence[0]
    runtime.resolve.assert_not_called()
    reply = dispatch_managed("core.managed.catalog", {"operation_id": PR_OBSERVE})
    assert reply.detail.operations[0].operation == PR_OBSERVE


@pytest.mark.parametrize(
    ("fields", "projected", "local"),
    [
        (["review"], {"review": []}, "integrity-error"),
        (["state"], {"state": "open"}, "completed"),
        (["review"], {}, "completed"),
        (["review"], None, "unavailable"),
    ],
)
def test_scoped_review_adapter_runs_only_for_allowed_observation(
    fields, projected, local
):
    from aitm_core.managed.lifecycle_runtime import GovernedPrReadInvocation

    scope = ObservationScope("team/repo", "123", "inc-42", 42, "lease", 2)
    access = ManagedLifecycleAccess(
        SimpleNamespace(code_repository="team/repo"),
        42,
        "writer",
        PR_OBSERVE,
        binding="lease",
        generation=2,
    )
    service = Mock()
    service.observe_pr.return_value = projected
    reader = Mock()
    invocation = GovernedPrReadInvocation(access, service, scope, reader)
    reply = dispatch_managed(
        PR_OBSERVE,
        BASE_ARGS | {"fields": fields},
        runtime=FixtureRuntime({PR_OBSERVE: invocation}),
    )
    assert reply.local == local
    reader.assert_not_called()

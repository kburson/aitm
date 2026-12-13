"""Versioned managed commands share one catalog, help and dispatch contract."""

import json

import pytest
from typer.testing import CliRunner

from aitm_core.cli.app import build_cli
from tests.unit.test_c20_workflow import boundary as boundary
from tests.unit.test_c83 import scope as scope
from tests.unit.test_c85 import cleanup_fixture as cleanup_fixture
from tests.unit.test_c85 import retirement_api as retirement_api


def test_registered_managed_route_has_one_argument_help_and_result_contract(
    monkeypatch,
):
    from aitm_core.setup import init
    from aitm_core.store import objects

    def no_installation(_repository):
        raise OSError("No managed launcher in this test.")

    monkeypatch.setattr(objects, "Repository", lambda *_: object())
    monkeypatch.setattr(init, "_active_installation", no_installation)
    runner = CliRunner()
    catalog = runner.invoke(build_cli(), ["managed", "catalog", "--json"])
    assert catalog.exit_code == 0, catalog.output
    envelope = json.loads(catalog.stdout)
    assert envelope["schema"] == "aitm.managed-operation-result/v1"
    assert envelope["result"]["schema"] == "aitm.command-result/v1"
    detail = envelope["detail"]
    assert detail["schema"] == "aitm.managed-operation-catalog/v1"
    create = next(
        entry
        for entry in detail["operations"]
        if entry["operation"] == "core.managed.create"
    )
    assert create["command"] == ["managed", "create"]
    assert "session" in create["arguments"]["required"]
    assert "ProvisionDetail" in create["result"]["$defs"]

    help_text = runner.invoke(build_cli(), ["managed", "create", "--help"])
    assert help_text.exit_code == 0
    assert "--session" in help_text.output
    assert "--version" in help_text.output
    assert "story" in help_text.output


@pytest.mark.parametrize("via_cli", [True, False])
@pytest.mark.parametrize(
    ("changed", "outcome"),
    [
        ({"story": 999}, "refused"),
        ({"session": "other"}, "refused"),
        ({"version": 2}, "integrity-error"),
        ({"capability": "core.managed.retire"}, "refused"),
        ({"target": "refs/heads/trunk", "unknown": "grant"}, "integrity-error"),
    ],
)
def test_managed_dispatch_rejects_stale_or_foreign_runtime_before_service(
    via_cli, changed, outcome, monkeypatch
):
    from dataclasses import replace
    from types import SimpleNamespace

    from aitm_core.cli import managed_lifecycle
    from aitm_core.managed.lifecycle_runtime import (
        ManagedLifecycleAccess,
        ProvisionInvocation,
    )
    from aitm_core.services import ServicePorts

    access = ManagedLifecycleAccess(
        SimpleNamespace(code_repository="repository"),
        42,
        "writer",
        "core.managed.create",
    )
    args = {"story": 42, "session": "writer"}
    access = replace(access, **{k: v for k, v in changed.items() if k == "capability"})
    args.update({k: v for k, v in changed.items() if k != "capability"})

    def no_effect(*_):
        pytest.fail("An unqualified request reached the owning adapter.")

    monkeypatch.setattr(managed_lifecycle, "create", no_effect)
    runtime = FixtureRuntime(
        {"core.managed.create": ProvisionInvocation(access, None, None)}
    )
    if via_cli:
        flags = [
            f"--{name.replace('_', '-')}={value}"
            for name, value in args.items()
            if name != "story"
        ]
        response = CliRunner().invoke(
            build_cli(ports=ServicePorts(managed_lifecycle=runtime)),
            ["managed", "create", str(args["story"]), *flags, "--json"],
        )
        assert json.loads(response.output)["result"]["local"] == outcome
    else:
        result = managed_lifecycle.dispatch_managed(
            "core.managed.create", args, runtime=runtime
        )
        assert result.result.local == outcome
    if outcome == "integrity-error":
        assert runtime.calls == []


class FixtureRuntime:
    def __init__(self, invocations):
        self.invocations = invocations
        self.calls = []

    def resolve(self, operation, expected):
        self.calls.append((operation, expected))
        return self.invocations.get(operation)


def test_missing_managed_handler_or_capability_is_discoverable_and_unavailable(
    monkeypatch,
):
    from aitm_core.cli import managed_lifecycle

    args = {"story": 42, "session": "writer"}
    runtime = FixtureRuntime({})
    assert (
        managed_lifecycle.dispatch_managed(
            "core.managed.create", args, runtime=runtime
        ).local
        == "unavailable"
    )
    assert len(runtime.calls) == 1
    monkeypatch.delattr(managed_lifecycle, "create")
    missing = managed_lifecycle.dispatch_managed(
        "core.managed.create", args, runtime=runtime
    )
    assert missing.local == "unavailable"
    assert "handler" in missing.evidence[0]
    assert len(runtime.calls) == 1
    operations = managed_lifecycle.dispatch_managed(
        "core.managed.catalog", {}
    ).detail.operations
    assert any(entry.operation == "core.managed.create" for entry in operations)


def test_stock_managed_effects_are_explicitly_unavailable(monkeypatch):
    from aitm_core.cli import managed_lifecycle

    monkeypatch.setattr(managed_lifecycle, "_installed_runtime", lambda: None)
    runner = CliRunner()
    for argv in (
        ["managed", "create", "42", "--session", "writer", "--json"],
        [
            "--json",
            "managed",
            "pickup",
            "42",
            "--session",
            "writer",
            "--binding",
            "lease",
            "--generation",
            "1",
        ],
    ):
        response = runner.invoke(build_cli(), argv)
        assert response.exit_code == 5
        body = json.loads(response.stdout)
        assert body["result"]["local"] == "unavailable"
        assert body["detail"] is None

    assert runner.invoke(build_cli(), ["managed", "--help"]).exit_code == 0
    assert runner.invoke(build_cli(), ["managed", "invented", "--json"]).exit_code == 5


@pytest.mark.parametrize(
    "case",
    [
        "writes fenced",
        "disabled extension",
        "missing port",
        "invalid factory",
        "qualified",
    ],
)
def test_installed_runtime_requires_selected_committed_provider_and_typed_factory(
    case, monkeypatch
):
    from types import SimpleNamespace

    from aitm_core import services
    from aitm_core.cli.managed_lifecycle import _installed_runtime
    from aitm_core.ext import discovery
    from aitm_core.models.common import LocalOutcome
    from aitm_core.setup import init
    from aitm_core.store import objects
    from aitm_core.store.fetch import Freshness

    installation = object()
    runtime = FixtureRuntime({})
    factories = []
    calls = []
    policy = SimpleNamespace(
        writes_fenced=case == "writes fenced",
        config=SimpleNamespace(
            providers=SimpleNamespace(githost="fixture"),
            extensions=SimpleNamespace(
                enabled=() if case == "disabled extension" else ("fixture",)
            ),
        ),
    )

    def factory(current, committed):
        factories.append((current, committed))
        return object() if case == "invalid factory" else runtime

    def discover(committed):
        calls.append(committed)
        port = None if case == "missing port" else SimpleNamespace(factory=factory)
        return SimpleNamespace(
            extension_status=lambda provider: SimpleNamespace(
                registration=SimpleNamespace(managed_lifecycle=port)
            )
        )

    monkeypatch.setattr(objects, "Repository", lambda *_: object())
    monkeypatch.setattr(init, "_active_installation", lambda _: (installation, None))
    monkeypatch.setattr(
        services,
        "preflight_policy",
        lambda _: SimpleNamespace(
            policy=policy,
            outcome=LocalOutcome.COMPLETED,
            views=SimpleNamespace(code_freshness=Freshness.FRESH),
        ),
    )
    monkeypatch.setattr(discovery, "discover_installed", discover)
    loaded = _installed_runtime()
    if case == "qualified":
        from aitm_core.cli.managed_catalog import CreateArguments
        from aitm_core.managed.lifecycle_runtime import (
            ManagedLifecycleAccess,
            ProvisionInvocation,
        )

        operation = "core.managed.create"
        args = CreateArguments(story=42, session="writer")
        current = ProvisionInvocation(
            ManagedLifecycleAccess(installation, 42, "writer", operation), None, None
        )
        foreign = ProvisionInvocation(
            ManagedLifecycleAccess(object(), 42, "writer", operation), None, None
        )
        runtime.invocations[operation] = current
        assert loaded.resolve(operation, args) == current
        runtime.invocations[operation] = foreign
        assert loaded.resolve(operation, args) is None
    else:
        assert loaded is None
    assert calls == (
        [] if case in ("writes fenced", "disabled extension") else [policy]
    )
    assert factories == (
        [(installation, policy)] if case in ("qualified", "invalid factory") else []
    )


def test_create_and_reconcile_use_the_same_scoped_provision(scope):
    from aitm_core.cli.managed_lifecycle import dispatch_managed
    from aitm_core.managed.lifecycle_runtime import (
        ManagedLifecycleAccess,
        ProvisionInvocation,
    )
    from aitm_core.managed.provision import ProvisionRequest
    from tests.unit.test_c81 import CUSTODY
    from tests.unit.test_c83 import DEFAULT

    host, provision, cold = scope
    host.lost.add("branch")
    request = ProvisionRequest(DEFAULT, CUSTODY)
    base = {
        "story": DEFAULT.key.story,
        "session": "writer",
        "operation_id": DEFAULT.operation,
    }

    recovered = cold()

    def runtime(operation, service):
        access = ManagedLifecycleAccess(
            service.managed.installation,
            DEFAULT.key.story,
            "writer",
            operation,
            operation_id=DEFAULT.operation,
        )
        return FixtureRuntime(
            {operation: ProvisionInvocation(access, service, request)}
        )

    create = dispatch_managed(
        "core.managed.create", base, runtime=runtime("core.managed.create", provision)
    )
    assert create.local == "unavailable"
    assert create.detail.status == "pending"
    sent = host.transmissions[0]
    reconcile = dispatch_managed(
        "core.managed.reconcile",
        base,
        runtime=runtime("core.managed.reconcile", recovered),
    )
    assert reconcile.local == "completed", reconcile
    assert reconcile.detail.status == "verified"
    assert reconcile.detail.pull_request == f"pr-{DEFAULT.key.story}"
    assert host.transmissions[0] == sent
    assert [kind for kind, _identity in host.transmissions] == ["branch", "draft"]


def test_backfill_carries_the_literal_target_and_no_host_effect(boundary):
    from aitm_core.cli.managed_lifecycle import dispatch_managed
    from aitm_core.managed.lifecycle_runtime import (
        BackfillInvocation,
        ManagedLifecycleAccess,
    )
    from aitm_core.services import ServicePorts
    from tests.unit.test_c82 import SOURCE, STORY, TARGET, observation, request, seed

    seed(boundary)
    installation = boundary.sender.installation
    operation = request()
    observations = []

    def observe(target):
        observations.append(target)
        return observation(target)

    access = ManagedLifecycleAccess(
        installation,
        STORY,
        "writer",
        "core.managed.backfill",
        operation_id=operation.operation_id,
    )
    runtime = FixtureRuntime(
        {
            "core.managed.backfill": BackfillInvocation(
                access, operation, lambda *_: True, observe, ServicePorts()
            )
        }
    )
    args = {
        "story": STORY,
        "session": "writer",
        "source": SOURCE.ref,
        "target": TARGET.ref,
        "operation_id": operation.operation_id,
    }
    reply = dispatch_managed("core.managed.backfill", args, runtime=runtime)
    assert reply.result.publication == "verified", reply
    assert reply.detail.target == TARGET.ref
    assert observations == [TARGET]
    assert (
        dispatch_managed(
            "core.managed.backfill",
            args | {"target": "refs/heads/elsewhere"},
            runtime=runtime,
        ).local
        == "refused"
    )
    assert observations == [TARGET]


def test_pickup_retains_exact_preparation_and_binding(monkeypatch):
    from aitm_core.cli import lifecycle
    from aitm_core.cli.managed_lifecycle import dispatch_managed
    from aitm_core.managed.lifecycle_runtime import (
        ManagedLifecycleAccess,
        PickupInvocation,
    )
    from aitm_core.models.common import CommandResult, LocalOutcome
    from aitm_core.services import ServicePorts

    installation = object()
    transition_ports = ServicePorts(
        transition_preparation=lambda _intent: None,
        implementation_binding=lambda *_: None,
    )
    access = ManagedLifecycleAccess(
        installation, 42, "writer", "core.managed.pickup", binding="lease", generation=2
    )
    runtime = FixtureRuntime(
        {"core.managed.pickup": PickupInvocation(access, transition_ports)}
    )
    calls = []

    def promote(route, argv, *, ports, installed, managed_pickup):
        assert route == ("promote",)
        assert argv == (
            "42",
            "--binding=lease",
            "--generation=2",
            "--session=writer",
            "--target=dev",
        )
        assert (
            ports is transition_ports and installed is installation and managed_pickup
        )
        calls.append(route)
        return CommandResult(operation_id="transition", local=LocalOutcome.COMPLETED)

    monkeypatch.setattr(lifecycle, "handle", promote)
    args = {"story": 42, "session": "writer", "binding": "lease", "generation": 2}
    assert (
        dispatch_managed("core.managed.pickup", args, runtime=runtime).detail.target
        == "dev"
    )
    assert (
        dispatch_managed(
            "core.managed.pickup", args | {"generation": 1}, runtime=runtime
        ).local
        == "refused"
    )
    assert (
        dispatch_managed(
            "core.managed.pickup", args | {"target": "review"}, runtime=runtime
        ).local
        == "refused"
    )
    assert calls == [("promote",)]


def test_retirement_requires_attested_terminal_intent(cleanup_fixture):
    from aitm_core.cli.managed_lifecycle import dispatch_managed
    from aitm_core.managed.lifecycle_runtime import (
        ManagedLifecycleAccess,
        RetirementInvocation,
    )

    service, intent, host, worktrees = cleanup_fixture
    story = intent.incarnation.key.story
    access = ManagedLifecycleAccess(
        service.authority.managed.installation,
        story,
        "writer",
        "core.managed.retire",
        operation_id=intent.digest,
    )
    runtime = FixtureRuntime(
        {"core.managed.retire": RetirementInvocation(access, service, intent)}
    )
    args = {"story": story, "session": "writer", "operation_id": intent.digest}

    service.verify_terminal = lambda *_: False
    denied = dispatch_managed("core.managed.retire", args, runtime=runtime)
    assert denied.detail.status == "held"
    assert not host.effects and not worktrees.effects
    service.verify_terminal = lambda *_: True
    verified = dispatch_managed("core.managed.retire", args, runtime=runtime)
    assert verified.detail.status == "verified"
    assert verified.detail.pull_request == intent.pull_request
    assert len(host.effects) == 2 and len(worktrees.effects) == 1

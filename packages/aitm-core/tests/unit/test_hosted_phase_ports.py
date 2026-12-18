"""Host runtime phase access stays inside the committed installation and lease."""

from dataclasses import replace
from types import SimpleNamespace
from unittest.mock import MagicMock, Mock

import pytest

from aitm_core.cli import phase_ports
from aitm_core.managed.lifecycle_runtime import (
    HostedPhaseInvocation,
    HostedPhaseRequest,
    InstalledManagedRuntime,
    ManagedLifecycleAccess,
)
from aitm_core.models.attempts import BindingPurpose
from aitm_core.models.common import LocalOutcome
from aitm_core.services import ServicePorts
from aitm_core.store.workspace import AuthorityUnavailable, BindingConflict

REQUEST = HostedPhaseRequest("promote", 16, "binding", 2, "actor")


class Runtime:
    def __init__(self, invocation):
        self.invocation = invocation
        self.requests = []

    def resolve(self, *_):
        return None

    def resolve_hosted_phase(self, request):
        self.requests.append(request)
        return self.invocation


@pytest.fixture
def phase(monkeypatch):
    installation = object()
    policy = SimpleNamespace(
        config=SimpleNamespace(providers=SimpleNamespace(githost="fixture"))
    )
    checked = SimpleNamespace(outcome=LocalOutcome.COMPLETED, policy=policy)
    life = SimpleNamespace(kind="story", workflow_state=SimpleNamespace(state_id="dev"))
    binding = SimpleNamespace(purpose=BindingPurpose.IMPLEMENTATION)
    candidate = object()
    source = object()
    implementation = object()
    ports = ServicePorts(
        candidate_verification=candidate,
        composed_source_observation=source,
        implementation_binding=implementation,
        write_authorization=object(),
        policy_refresh=object(),
        policy_resolution=object(),
        attempt_preflight=object(),
        post_delivery_fence=object(),
        extension_declarations=(),
    )
    access = ManagedLifecycleAccess(
        installation,
        REQUEST.story,
        REQUEST.session,
        REQUEST.operation,
        binding=REQUEST.binding,
        generation=REQUEST.generation,
    )
    runtime = Runtime(HostedPhaseInvocation(access, ports))
    select = Mock(return_value=InstalledManagedRuntime(installation, runtime))
    monkeypatch.setattr(phase_ports, "select_installed_managed_runtime", select)
    require = Mock(return_value=binding)
    monkeypatch.setattr(phase_ports, "_require_binding", require)
    monkeypatch.setattr(phase_ports, "_pinned_life", lambda *_: life)
    return SimpleNamespace(
        installation=installation,
        checked=checked,
        life=life,
        binding=binding,
        runtime=runtime,
        select=select,
        require=require,
        ports=ports,
    )


def test_phase_uses_current_committed_runtime_and_exact_binding(phase):
    value = phase_ports.installed_hosted_phase_ports(
        phase.installation, REQUEST, checked=phase.checked
    )
    phase.select.assert_called_once_with(phase.installation, phase.checked)
    phase.require.assert_called_once_with(phase.installation, REQUEST)
    assert phase.runtime.requests == [REQUEST]
    assert value.candidate_verification is phase.ports.candidate_verification


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("installation", object()),
        ("story", 17),
        ("session", "foreign"),
        ("binding", "older-lease"),
        ("generation", 1),
        ("capability", "demote"),
        ("version", 2),
    ],
)
def test_foreign_phase_projection_refuses_before_handler(phase, field, value):
    invocation = phase.runtime.invocation
    phase.runtime.invocation = replace(
        invocation, access=replace(invocation.access, **{field: value})
    )
    with pytest.raises(BindingConflict, match="authenticated hosted phase"):
        phase_ports.installed_hosted_phase_ports(
            phase.installation, REQUEST, checked=phase.checked
        )


@pytest.mark.parametrize(
    ("operation", "committed", "message"),
    [
        ("pickup", True, "operation"),
        ("promote", False, "committed policy"),
    ],
)
def test_phase_refuses_unqualified_operation_or_policy(
    phase, operation, committed, message
):
    if not committed:
        phase.checked.outcome = LocalOutcome.UNAVAILABLE
    with pytest.raises(AuthorityUnavailable, match=message):
        phase_ports.installed_hosted_phase_ports(
            phase.installation,
            replace(REQUEST, operation=operation),
            checked=phase.checked,
        )
    phase.select.assert_not_called()
    phase.require.assert_not_called()


@pytest.mark.parametrize("missing", ["runtime", "phase method", "phase scope", "ports"])
def test_selected_host_without_qualified_phase_holds(phase, missing):
    if missing == "runtime":
        phase.select.return_value = None
    elif missing == "phase method":
        phase.select.return_value = InstalledManagedRuntime(
            phase.installation, SimpleNamespace(resolve=lambda *_: None)
        )
    elif missing == "phase scope":
        phase.runtime.invocation = None
    else:
        phase.runtime.invocation = replace(phase.runtime.invocation, ports=None)
    with pytest.raises(AuthorityUnavailable, match="Hosted phase"):
        phase_ports.installed_hosted_phase_ports(
            phase.installation, REQUEST, checked=phase.checked
        )


@pytest.mark.parametrize(
    "legacy", ["local", "spike", "epic", "evidence", "review edge", "injected"]
)
def test_existing_phase_paths_keep_core_ports_and_do_not_load_runtime(phase, legacy):
    explicit = (
        ServicePorts(write_authorization=object()) if legacy == "injected" else None
    )
    if legacy == "local":
        phase.checked.policy.config.providers.githost = "none"
    elif legacy in {"spike", "epic"}:
        phase.life.kind = legacy
    elif legacy == "evidence":
        phase.binding.purpose = BindingPurpose.EVIDENCE
    elif legacy == "review edge":
        phase.life.workflow_state.state_id = "design"
    value = phase_ports.installed_hosted_phase_ports(
        phase.installation,
        REQUEST,
        checked=phase.checked,
        existing=explicit,
    )
    assert value == (explicit or ServicePorts())
    phase.select.assert_not_called()


@pytest.mark.parametrize(
    ("operation", "forwarded"),
    [
        (
            "promote",
            (
                "candidate_verification",
                "composed_source_observation",
                "implementation_binding",
            ),
        ),
        (
            "demote",
            (
                "candidate_verification",
                "composed_source_observation",
                "implementation_binding",
            ),
        ),
        ("review.pass", ("candidate_verification", "composed_source_observation")),
        ("review.changes", ("candidate_verification", "composed_source_observation")),
        (
            "evidence.reconcile",
            ("candidate_verification", "composed_source_observation"),
        ),
        ("signoff", ()),
        ("test", ()),
    ],
)
def test_phase_projects_existing_ports_without_replacing_core_authority(
    phase, operation, forwarded
):
    request = replace(REQUEST, operation=operation)
    invocation = phase.runtime.invocation
    phase.runtime.invocation = replace(
        invocation, access=replace(invocation.access, capability=operation)
    )
    if operation == "demote":
        phase.life.workflow_state.state_id = "review"
    selected = phase_ports.installed_hosted_phase_ports(
        phase.installation, request, checked=phase.checked
    )
    assert selected == replace(
        ServicePorts(), **{field: getattr(phase.ports, field) for field in forwarded}
    )


@pytest.mark.parametrize(
    "operation",
    [
        "promote",
        "demote",
        "review.pass",
        "review.changes",
        "evidence.reconcile",
        "signoff",
        "test",
    ],
)
@pytest.mark.parametrize(
    ("error", "outcome"),
    [
        (AuthorityUnavailable, LocalOutcome.UNAVAILABLE),
        (BindingConflict, LocalOutcome.CONFLICT),
    ],
)
def test_native_phase_passes_parsed_scope_and_preserves_refusal(
    monkeypatch, tmp_path, operation, error, outcome
):
    from aitm_core.cli import evidence, lifecycle, review_source, test

    route = tuple(operation.split("."))
    installation = SimpleNamespace(
        repository=SimpleNamespace(root=tmp_path), store=object()
    )
    resolve = Mock(side_effect=error("offline authority refusal"))
    protect = Mock(side_effect=AssertionError("a protected handler ran"))
    if operation in {"promote", "demote"}:
        module = lifecycle
        workspace = MagicMock()
        workspace.require.return_value.purpose = BindingPurpose.IMPLEMENTATION
        monkeypatch.setattr(module, "Workspace", lambda _: workspace)
        monkeypatch.setattr(
            module,
            "preflight_policy",
            lambda *_args, **_kwargs: SimpleNamespace(
                policy=object(), outcome=LocalOutcome.COMPLETED
            ),
        )
        monkeypatch.setattr(
            module,
            "load_profile",
            lambda _: SimpleNamespace(
                contract="core.hosted-delivery/v1",
                recovery=SimpleNamespace(design_rework="design"),
            ),
        )
        monkeypatch.setattr(module, "backend", protect)
        args = ("16",)
        if operation == "demote":
            args += ("--reason", "current review changed")
    elif operation.startswith("review."):
        module = review_source
        raw = tmp_path / "review.json"
        raw.write_bytes(b"{}")
        monkeypatch.setattr(
            module.SourceReviewRecord,
            "model_validate_json",
            lambda _: SimpleNamespace(
                story=16, verdict=route[-1], proof=None, responses=()
            ),
        )
        monkeypatch.setattr(module, "record_source_review", protect)
        args = ("--story", "16", "--evidence", str(raw), "--identity-map", str(raw))
    elif operation == "test":
        module = test
        monkeypatch.setattr(module, "run_verification", protect)
        args = ("16",)
    else:
        module = evidence
        monkeypatch.setattr(module, "signoff", protect)
        monkeypatch.setattr(module, "reconcile_evidence", protect)
        args = ("16",)
        if operation == "signoff":
            monkeypatch.setattr(
                module, "read_workspace", lambda *_: b"# Recorded retrospective\n"
            )
            args += (
                "--retro",
                ".aitm/stories/000/16/retro/fixture.md",
                "--confidence",
                "4",
            )
    monkeypatch.setattr(module, "Repository", lambda *_: object())
    monkeypatch.setattr(module, "_active_installation", lambda _: (installation, None))
    monkeypatch.setattr(module, "installed_hosted_phase_ports", resolve, raising=False)

    value = module.handle(
        route,
        (*args, "--binding", "binding", "--generation", "2", "--session", "actor"),
    )

    assert value.local == outcome
    assert value.evidence == ("offline authority refusal",)
    assert resolve.call_args.args == (
        installation,
        replace(REQUEST, operation=operation),
    )
    protect.assert_not_called()


@pytest.mark.parametrize(
    "operation,kind,purpose",
    [
        ("signoff", "epic", BindingPurpose.PLANNING),
        ("dispose", "story", BindingPurpose.PLANNING),
        ("evidence.reconcile", "story", BindingPurpose.EVIDENCE),
    ],
)
def test_housekeeping_phase(phase, operation, kind, purpose):
    request = replace(REQUEST, operation=operation)
    phase.life.kind = kind
    phase.binding.purpose = purpose
    wrapper = phase.runtime.invocation
    phase.runtime.invocation = replace(
        wrapper,
        access=replace(wrapper.access, capability=operation),
        ports=replace(
            phase.ports, housekeeping="qualified", housekeeping_basis="source"
        ),
    )
    selected = phase_ports.installed_hosted_phase_ports(
        phase.installation, request, checked=phase.checked
    )
    assert (
        selected.housekeeping == "qualified" and selected.housekeeping_basis == "source"
    )
    assert selected.write_authorization is None

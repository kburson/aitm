"""Qualify lifecycle command routing and source fences before state changes."""

from contextlib import nullcontext
from dataclasses import replace
from types import SimpleNamespace

import pytest

from aitm_core import splitting
from aitm_core.cli import lifecycle
from aitm_core.models.attempts import BindingPurpose, SourceSnapshot
from aitm_core.models.common import CommandResult, LocalOutcome, PublicationOutcome
from aitm_core.services import ServicePorts


@pytest.fixture
def qualified_lifecycle(monkeypatch):
    source = SourceSnapshot(commit="1" * 40, tree="2" * 40)
    lease = SimpleNamespace(
        purpose=BindingPurpose.PLANNING,
        source=source,
        branch="refs/heads/work",
        attempt="attempt",
    )
    repo = SimpleNamespace(
        try_read_exact_ref=lambda _: source.commit,
        commit_tree_oid=lambda _: source.tree,
    )
    workspace = SimpleNamespace(repo=repo, lock=nullcontext, require=lambda *_: lease)
    installation = SimpleNamespace(store=object(), code_remote="origin")
    digest = "a" * 64
    selected_policy = SimpleNamespace(
        revision="current-policy",
        source=SimpleNamespace(digest=digest),
        workflow=SimpleNamespace(digest=digest),
        config=SimpleNamespace(
            limits=SimpleNamespace(leaf_agent_hours=1),
            enforcement=SimpleNamespace(mode="strict"),
        ),
    )
    prepared = SimpleNamespace(
        outcome=LocalOutcome.COMPLETED,
        policy=selected_policy,
        publication=PublicationOutcome.VERIFIED,
        evidence=(),
        views=SimpleNamespace(planning=SimpleNamespace(observed_commit="planning-tip")),
    )
    profile = SimpleNamespace(
        contract="legacy-test-fixture",
        source=SimpleNamespace(digest=digest),
        recovery=SimpleNamespace(design_rework="design"),
    )
    monkeypatch.setattr(lifecycle, "Repository", lambda *_: repo)
    monkeypatch.setattr(
        lifecycle, "_active_installation", lambda _: (installation, None)
    )
    monkeypatch.setattr(lifecycle, "Workspace", lambda _: workspace)
    monkeypatch.setattr(lifecycle, "preflight_policy", lambda _, *, ports: prepared)
    monkeypatch.setattr(lifecycle, "load_profile", lambda _: profile)
    monkeypatch.setattr(lifecycle, "load_extensions", lambda *_, **__: object())
    monkeypatch.setattr(
        lifecycle,
        "backend",
        lambda *_, **__: SimpleNamespace(read_tree=lambda rev: rev),
    )
    monkeypatch.setattr(
        lifecycle, "mutate", lambda *_, **__: pytest.fail("unqualified mutation")
    )
    args = ("42", "--binding", "binding", "--generation", "1", "--session", "session")
    return workspace, lease, prepared, args


@pytest.mark.parametrize(
    ("case", "route", "arguments", "outcome", "reason"),
    [
        (
            "wrong purpose",
            "promote",
            (),
            LocalOutcome.CONFLICT,
            "planning or implementation binding",
        ),
        (
            "preflight refused",
            "promote",
            (),
            LocalOutcome.UNAVAILABLE,
            "authority unavailable",
        ),
        (
            "split implementation",
            "split",
            ("--scope-file", "scope.md", "--reason", "split"),
            LocalOutcome.CONFLICT,
            "binding is required for split",
        ),
        (
            "rework implementation",
            "demote",
            ("--target", "design"),
            LocalOutcome.CONFLICT,
            "required for Design rework",
        ),
    ],
)
def test_lifecycle_route_requires_current_authority_for_requested_action(
    qualified_lifecycle, case, route, arguments, outcome, reason
):
    _, lease, prepared, args = qualified_lifecycle
    if case == "wrong purpose":
        lease.purpose = BindingPurpose.EVIDENCE
    elif case == "preflight refused":
        prepared.outcome = LocalOutcome.UNAVAILABLE
        prepared.evidence = (reason,)
    else:
        lease.purpose = BindingPurpose.IMPLEMENTATION
    result = lifecycle.handle((route,), (*args, *arguments))
    assert result.local == outcome
    assert reason in result.evidence[0]


@pytest.mark.parametrize(
    ("case", "outcome", "reason"),
    [
        ("policy drift", LocalOutcome.UNAVAILABLE, "policy_refresh"),
        ("binding changed", LocalOutcome.CONFLICT, "binding changed before mutation"),
        ("missing source", LocalOutcome.CONFLICT, "source changed before mutation"),
        ("source moved", LocalOutcome.CONFLICT, "source changed before mutation"),
        ("current source", LocalOutcome.COMPLETED, "recorded"),
    ],
)
def test_lifecycle_mutation_rechecks_source_and_limits_registered_write_grant(
    qualified_lifecycle, case, outcome, reason, monkeypatch
):
    workspace, lease, prepared, args = qualified_lifecycle
    lease.purpose = BindingPurpose.IMPLEMENTATION
    expected = CommandResult(
        operation_id="recorded", local=LocalOutcome.COMPLETED, evidence=("recorded",)
    )
    change = object()

    def run(request):
        assert request.story == 42 and request.direction == "forward"
        assert request.latest_snapshot() == "planning-tip"
        if case == "policy drift":
            prepared.views.planning.observed_commit = None
            request.latest_snapshot()
        if case == "binding changed":
            workspace.require = lambda *_: SimpleNamespace(
                **(vars(lease) | {"attempt": "other"})
            )
        elif case == "source moved":
            workspace.repo.try_read_exact_ref = lambda _: "3" * 40
        elif case == "missing source":
            lease.branch = None
        operation = SimpleNamespace(
            guards=(
                SimpleNamespace(
                    guard=lifecycle.HOSTED_DELIVERY.binding_guard,
                    ok=True,
                    source_commits=None,
                    candidate_admission=None,
                ),
            ),
            change=change,
            owner=request.owner,
        )
        return request.transact(operation, "planning-tip")

    def mutate(installation, operation, snapshot, *, ports):
        assert snapshot == "planning-tip"
        assert ports.write_authorization(operation.owner, change).allowed
        assert not ports.write_authorization(operation.owner, object()).allowed
        return SimpleNamespace(command=expected)

    monkeypatch.setattr(lifecycle, "transition", run)
    if case == "current source":
        monkeypatch.setattr(lifecycle, "mutate", mutate)
    result = lifecycle.handle(("promote",), args)
    assert result.local == outcome
    assert reason in result.evidence[0]


def test_design_rework_routes_through_specialized_planning_operation(
    qualified_lifecycle, monkeypatch
):
    _, _, _, args = qualified_lifecycle
    selected = CommandResult(operation_id="design-rework", local=LocalOutcome.COMPLETED)
    ports = replace(ServicePorts(), attempt_preflight=None)

    def rework(request):
        assert request.story == 42 and request.target == "design"
        assert request.direction == "rework"
        return SimpleNamespace(command=selected)

    monkeypatch.setattr(splitting, "rework_design", rework)
    assert (
        lifecycle.handle(("demote",), (*args, "--target", "design"), ports=ports)
        == selected
    )


@pytest.mark.parametrize("route", ["promote", "demote"])
@pytest.mark.parametrize(
    ("options", "expected"),
    [
        (("--target", "plan"), "plan"),
        (("--to", "plan"), "plan"),
        (("--t", "plan"), "plan"),
        (("--t=plan",), "plan"),
        (("--target", "plan", "--to", "build"), "build"),
        (("--to", "build", "--t=plan"), "plan"),
        ((), None),
    ],
)
def test_transition_target_spellings_share_one_argument(
    monkeypatch, route, options, expected
):
    def capture(selected, args, identity, _ports):
        assert selected == (route,)
        assert (args.story, args.binding, args.generation, args.session) == (
            42,
            "holder",
            3,
            "author",
        )
        assert (args.target, args.reason) == (expected, "preserve reason")
        return CommandResult(operation_id=identity, local=LocalOutcome.COMPLETED)

    monkeypatch.setattr(lifecycle, "_run", capture)
    result = lifecycle.handle(
        (route,),
        (
            "42",
            "--binding",
            "holder",
            "--generation",
            "3",
            "--session",
            "author",
            "--reason",
            "preserve reason",
            *options,
        ),
    )
    assert result.local == LocalOutcome.COMPLETED


@pytest.mark.parametrize(
    ("route", "args", "diagnostic"),
    [
        (
            "promote",
            ("42", "--generation", "3", "--session", "author", "--to", "plan"),
            "--binding",
        ),
        (
            "split",
            (
                "42",
                "--binding",
                "holder",
                "--generation",
                "3",
                "--session",
                "author",
                "--reason",
                "split",
                "--scope-file",
                "scope.md",
                "--to",
                "plan",
            ),
            "unrecognized arguments: --to plan",
        ),
    ],
)
def test_transition_target_alias_preserves_parser_boundaries(
    monkeypatch, route, args, diagnostic
):
    monkeypatch.setattr(
        lifecycle, "_run", lambda *args: pytest.fail("unexpected handler dispatch")
    )
    result = lifecycle.handle((route,), args)
    assert result.local == LocalOutcome.INTEGRITY_ERROR
    assert any(diagnostic in line for line in result.evidence)


@pytest.mark.parametrize(
    ("route", "options", "expected"),
    [
        ("duplicate", ("--replacement", "2"), 2),
        ("duplicate", ("--of", "2"), 2),
        ("duplicate", ("--replacement", "2", "--of", "3"), 3),
        ("duplicate", ("--of", "3", "--replacement", "2"), 2),
        ("supersede", ("--replacement", "2"), 2),
    ],
)
def test_disposition_replacement_spellings_share_one_integer_argument(
    monkeypatch, route, options, expected
):
    def capture(selected, args, identity, _ports):
        assert selected == (route,)
        assert (args.story, args.binding, args.generation, args.session) == (
            42,
            "holder",
            3,
            "author",
        )
        assert type(args.replacement) is int and args.replacement == expected
        assert args.reason == "preserve reason"
        return CommandResult(operation_id=identity, local=LocalOutcome.COMPLETED)

    monkeypatch.setattr(lifecycle, "_run", capture)
    result = lifecycle.handle(
        (route,),
        (
            "42",
            "--binding",
            "holder",
            "--generation",
            "3",
            "--session",
            "author",
            "--reason",
            "preserve reason",
            *options,
        ),
    )
    assert result.local == LocalOutcome.COMPLETED


@pytest.mark.parametrize(
    ("route", "options", "diagnostic"),
    [
        ("duplicate", (), "the following arguments are required: --replacement"),
        ("duplicate", ("--of", "invalid"), "invalid int value"),
        (
            "supersede",
            ("--replacement", "2", "--of", "3"),
            "unrecognized arguments: --of 3",
        ),
    ],
)
def test_duplicate_alias_preserves_replacement_validation(
    monkeypatch, route, options, diagnostic
):
    monkeypatch.setattr(
        lifecycle, "_run", lambda *args: pytest.fail("unexpected handler dispatch")
    )
    result = lifecycle.handle(
        (route,),
        (
            "42",
            "--binding",
            "holder",
            "--generation",
            "3",
            "--session",
            "author",
            "--reason",
            "preserve reason",
            *options,
        ),
    )
    assert result.local == LocalOutcome.INTEGRITY_ERROR
    assert any(diagnostic in line for line in result.evidence)


@pytest.mark.parametrize(
    ("source_state", "expected"),
    [
        ("missing provider", "composed-source-provider-unavailable"),
        ("capture unavailable", "candidate-source-unavailable"),
        ("changed source", "candidate-source-stale"),
        ("exact source", "fixture-qualified"),
    ],
)
def test_composed_review_dispatch_requires_current_source_and_provider(
    qualified_lifecycle, source_state, expected, monkeypatch
):
    workspace, lease, _prepared, args = qualified_lifecycle
    lease.purpose = BindingPurpose.IMPLEMENTATION
    basis = SimpleNamespace(candidate=SimpleNamespace(source=lease.source))
    call, composed = object(), object()
    provider_calls = []
    evaluated = []
    callbacks = {}

    def source(_installation, current, _policy):
        assert current is lease
        if source_state == "capture unavailable":
            raise lifecycle.CaptureUnavailable("The worktree capture vanished.")
        if source_state == "changed source":
            return SourceSnapshot(commit="3" * 40, tree="4" * 40)
        return lease.source

    def provider(observed):
        provider_calls.append(observed)
        return composed

    def evaluate(observed, repo, current, captured, *, composed, store):
        evaluated.append((observed, repo, current, captured, composed))
        return lifecycle.GuardDecision("passed", "fixture-qualified")

    def wire(_ports, captured, **supplied):
        assert captured == lease.source
        callbacks.update(supplied)
        return None, None

    def transition(_request):
        decision = callbacks["composed_source"](call, basis)
        assert decision.code == expected
        if source_state == "changed source":
            assert decision.status == "blocked"
        elif source_state == "exact source":
            assert decision.status == "passed"
        else:
            assert decision.status == "unavailable"
        return SimpleNamespace(
            command=CommandResult(operation_id="observed", local=LocalOutcome.COMPLETED)
        )

    ports = replace(
        ServicePorts(),
        composed_source_observation=None
        if source_state == "missing provider"
        else provider,
    )
    monkeypatch.setattr(lifecycle, "_source", source)
    monkeypatch.setattr(lifecycle, "evaluate_source_exit", evaluate)
    monkeypatch.setattr(ServicePorts, "workflow_guard_ports", wire)
    monkeypatch.setattr(lifecycle, "transition", transition)

    assert (
        lifecycle.handle(("promote",), args, ports=ports).local
        == LocalOutcome.COMPLETED
    )
    assert provider_calls == ([] if source_state == "missing provider" else [call])
    assert evaluated == (
        [(call, workspace.repo, lease, lease.source, composed)]
        if source_state == "exact source"
        else []
    )


@pytest.mark.parametrize(
    ("authority_store", "authority_ref"),
    [
        ("other-store", "refs/heads/planning"),
        ("planning-store", "refs/heads/other"),
    ],
)
def test_managed_capture_callback_rejects_foreign_store_or_ref(
    qualified_lifecycle, authority_store, authority_ref, monkeypatch
):
    workspace, lease, _prepared, args = qualified_lifecycle
    lease.purpose = BindingPurpose.IMPLEMENTATION
    lease.anchor = SimpleNamespace(store_uuid="planning-store")
    workspace.repo.ref = "refs/heads/planning"
    execution = SimpleNamespace(
        authority_store=authority_store, authority_ref=authority_ref
    )
    callbacks = {}

    def wire(_ports, _source, **supplied):
        callbacks.update(supplied)
        return None, None

    def transition(_request):
        assert callbacks["managed_capture"](execution) is False
        return SimpleNamespace(
            command=CommandResult(operation_id="observed", local=LocalOutcome.COMPLETED)
        )

    monkeypatch.setattr(
        lifecycle,
        "read_retained_capture",
        lambda *_args, **_kwargs: pytest.fail(
            "A foreign capture reached retained evidence"
        ),
    )
    monkeypatch.setattr(ServicePorts, "workflow_guard_ports", wire)
    monkeypatch.setattr(lifecycle, "transition", transition)
    assert lifecycle.handle(("promote",), args).local == LocalOutcome.COMPLETED


@pytest.mark.parametrize(
    "defect",
    [
        None,
        "wrong contract",
        "wrong source",
        "wrong target",
        "wrong operation",
        "missing prepare",
    ],
)
def test_attested_managed_pickup_requires_the_committed_preparation_edge(
    qualified_lifecycle, defect, monkeypatch
):
    workspace, lease, prepared, args = qualified_lifecycle
    lease.purpose = BindingPurpose.IMPLEMENTATION
    installation, _revision = lifecycle._active_installation(workspace.repo)
    profile = lifecycle.load_profile(prepared.policy)
    profile.contract = lifecycle.HOSTED_DELIVERY.id
    profile.lifecycle = SimpleNamespace(reopen_plan="plan")
    edge = SimpleNamespace(
        source="plan",
        target=lifecycle.HOSTED_DELIVERY.implementation,
        operation=lifecycle.HOSTED_DELIVERY.start,
        prepare=(lifecycle.BINDING_PREPARATION.id,),
    )
    profile.ordinary_edges = (edge,)
    if defect == "wrong contract":
        profile.contract = "unrelated"
    elif defect == "wrong source":
        edge.source = "design"
    elif defect == "wrong target":
        edge.target = "review"
    elif defect == "wrong operation":
        edge.operation = "unrelated"
    elif defect == "missing prepare":
        edge.prepare = ()
    dispatched = []

    def transition(request):
        dispatched.append(request)
        assert request.target == lifecycle.HOSTED_DELIVERY.implementation
        return SimpleNamespace(
            command=CommandResult(operation_id="recorded", local=LocalOutcome.COMPLETED)
        )

    monkeypatch.setattr(lifecycle, "transition", transition)
    result = lifecycle.handle(
        ("promote",),
        (*args, "--target", lifecycle.HOSTED_DELIVERY.implementation),
        installed=installation,
        managed_pickup=True,
    )
    if defect is None:
        assert result.local == LocalOutcome.COMPLETED
        assert len(dispatched) == 1
    else:
        assert result.local == LocalOutcome.UNAVAILABLE
        assert result.evidence == (
            "The committed workflow lacks scoped managed pickup preparation.",
        )
        assert dispatched == []

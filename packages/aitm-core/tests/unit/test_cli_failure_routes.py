"""Qualify CLI outcomes before an external effect can run."""

from pathlib import Path
from types import SimpleNamespace

import pytest

from aitm_core.cli import (
    actions,
    deliver,
    describe,
    doctor,
    evidence,
    review_source,
    review_turns,
    sync,
)
from aitm_core.models.common import (
    CommandResult,
    LocalOutcome,
    PublicationOutcome,
    StoreAnchor,
)
from aitm_core.services import ServicePorts

_BIND = ("--binding", "binding", "--generation", "1", "--session", "session")
_ANCHOR = StoreAnchor(
    store_uuid="local",
    code_default_ref="refs/heads/trunk",
    planning_ref="refs/heads/planning",
    planning_remote=None,
    root_commit="1" * 40,
)


def _installed_anchor(module, monkeypatch, preflight):
    monkeypatch.setattr(module, "Repository", lambda *_: object())
    monkeypatch.setattr(module, "load_installation", lambda *_: object())
    monkeypatch.setattr(module, "preflight_policy", lambda *_: preflight)
    monkeypatch.setattr(
        module,
        "STATE_FILESYSTEM",
        SimpleNamespace(
            read=lambda path: (
                _ANCHOR.model_dump_json().encode()
                if path.name == "anchor.json"
                else b"Scope"
            ),
        ),
    )


def _installed_binding(module, monkeypatch, installation=None):
    if installation is None:
        installation = object()
    monkeypatch.setattr(module, "Repository", lambda *_: object())
    monkeypatch.setattr(module, "_active_installation", lambda _: (installation, None))
    monkeypatch.setattr(module, "Workspace", lambda _: object())


def _blocked_preflight():
    return SimpleNamespace(
        local=LocalOutcome.CONFLICT,
        outcome=LocalOutcome.CONFLICT,
        publication=PublicationOutcome.PENDING,
        evidence=("Policy conflict",),
    )


def _missing_policy():
    return SimpleNamespace(
        outcome=LocalOutcome.COMPLETED,
        policy=None,
        views=SimpleNamespace(planning=SimpleNamespace(observed_commit="2" * 40)),
    )


@pytest.mark.parametrize(
    ("story", "preflight", "expected", "reason"),
    [
        (0, None, LocalOutcome.INTEGRITY_ERROR, "positive story ID"),
        (42, _blocked_preflight(), LocalOutcome.CONFLICT, "Policy conflict"),
        (42, _missing_policy(), LocalOutcome.UNAVAILABLE, "policy_refresh"),
    ],
)
def test_describe_refuses_invalid_story_or_unqualified_planning(
    story, preflight, expected, reason, monkeypatch
):
    _installed_anchor(describe, monkeypatch, preflight)
    args = (
        str(story),
        "--title",
        "title",
        "--as",
        "operator",
        "--want",
        "details",
        "--so-that",
        "I can review",
        "--scope-file",
        "scope.md",
        "--anchor",
        "anchor.json",
    )
    result = describe.handle(("describe",), args)
    assert result.local == expected
    assert reason in result.evidence[0]


@pytest.mark.parametrize("proposal", [False, True])
def test_doctor_distinguishes_pending_bootstrap_from_missing_installation(
    proposal, monkeypatch
):
    class InstallationState:
        def __truediv__(self, name):
            assert name == "installation.json"
            return SimpleNamespace(exists=lambda: False)

    monkeypatch.setattr(doctor, "Repository", lambda *_: object())
    monkeypatch.setattr(doctor, "state_directory", lambda _: InstallationState())
    monkeypatch.setattr(
        doctor, "read_proposal", lambda _: object() if proposal else None
    )
    result = doctor.handle(("doctor",), ())
    assert result.local == (
        LocalOutcome.COMPLETED if proposal else LocalOutcome.UNAVAILABLE
    )
    assert result.publication == (
        PublicationOutcome.PENDING if proposal else PublicationOutcome.NOT_APPLICABLE
    )
    assert result.pending == ("installation",)
    assert ("Bootstrap awaits" if proposal else "Run aitm init") in result.evidence[0]


def test_doctor_rejects_path_as_argument():
    result = doctor.handle(("doctor",), ("elsewhere",))
    assert result.local == LocalOutcome.UNAVAILABLE
    assert "desired repository worktree" in result.evidence[0]


def test_delivery_observation_requires_review_merge_base_and_method(monkeypatch):
    _installed_binding(deliver, monkeypatch)
    result = deliver.handle(
        ("deliver",), ("--story", "42", *_BIND, "--review", "review")
    )
    assert result.local == LocalOutcome.REFUSED
    assert "review, merge base and method" in result.evidence[0]


def test_managed_delivery_passes_settled_command_from_planning(monkeypatch):
    _installed_binding(deliver, monkeypatch)
    raw = b"intent"
    intent = SimpleNamespace(content=raw, operation="claim")
    settled = CommandResult(
        operation_id="published",
        local=LocalOutcome.COMPLETED,
        publication=PublicationOutcome.VERIFIED,
        evidence=("retained",),
    )
    monkeypatch.setattr(
        deliver, "STATE_FILESYSTEM", SimpleNamespace(read=lambda _: raw)
    )
    monkeypatch.setattr(
        deliver, "DeliveryIntent", SimpleNamespace(model_validate_json=lambda _: intent)
    )
    monkeypatch.setattr(
        deliver,
        "execute_delivery",
        lambda *_: SimpleNamespace(
            status="verified", planning=SimpleNamespace(command=settled)
        ),
    )
    result = deliver.handle(
        ("deliver",), ("--story", "42", *_BIND, "--managed-intent", "intent.json")
    )
    assert result == settled


def test_historical_delivery_evidence_includes_proof_and_retained_reason(monkeypatch):
    _installed_binding(deliver, monkeypatch)
    raw = b"intent"
    intent = SimpleNamespace(content=raw, operation="claim")
    planning = CommandResult(
        operation_id="retained", local=LocalOutcome.COMPLETED, evidence=("retained",)
    )
    monkeypatch.setattr(
        deliver, "STATE_FILESYSTEM", SimpleNamespace(read=lambda _: raw)
    )
    monkeypatch.setattr(
        deliver, "DeliveryIntent", SimpleNamespace(model_validate_json=lambda _: intent)
    )
    monkeypatch.setattr(
        deliver,
        "reconcile_delivery",
        lambda *_: SimpleNamespace(
            status="historical",
            planning=SimpleNamespace(command=planning),
            reason="target moved",
            proof=SimpleNamespace(digest="historical-proof"),
        ),
    )
    result = deliver.handle(
        ("deliver",), ("--story", "42", *_BIND, "--reconcile-intent", "intent.json")
    )
    assert (result.operation_id, result.local) == ("retained", LocalOutcome.CONFLICT)
    assert result.evidence == (
        "retained",
        "target moved",
        "Exact historical delivery historical-proof.",
    )


@pytest.mark.parametrize("mismatched", [True, False])
def test_source_review_refuses_mismatched_envelope_or_reports_retention_pending(
    mismatched, monkeypatch
):
    _installed_binding(review_source, monkeypatch)
    monkeypatch.setattr(Path, "resolve", lambda self, *, strict: self)
    monkeypatch.setattr(
        review_source, "STATE_FILESYSTEM", SimpleNamespace(read=lambda _: b"envelope")
    )
    record = SimpleNamespace(
        story=41 if mismatched else 42, verdict="pass", proof=None, responses=()
    )
    monkeypatch.setattr(
        review_source,
        "SourceReviewRecord",
        SimpleNamespace(model_validate_json=lambda _: record),
    )
    monkeypatch.setattr(review_source, "_mapping", lambda _: None)
    pending = CommandResult(
        operation_id="retained",
        local=LocalOutcome.COMPLETED,
        publication=PublicationOutcome.PENDING,
    )
    monkeypatch.setattr(
        review_source,
        "record_source_review",
        lambda *_: SimpleNamespace(command=pending),
    )

    def unexpected_reconcile(*_):
        pytest.fail("unsettled source review reached activation")

    monkeypatch.setattr(review_source, "reconcile_review", unexpected_reconcile)
    result = review_source.handle(
        ("review", "pass"),
        (
            "--story",
            "42",
            *_BIND,
            "--evidence",
            "review.json",
            "--identity-map",
            "identities.json",
        ),
        ports=ServicePorts(),
    )
    if mismatched:
        assert result.local == LocalOutcome.REFUSED
        assert "must match" in result.evidence[0]
    else:
        assert result == pending


@pytest.mark.parametrize(
    ("raw", "message"),
    [
        (b'{"bindings":[],"evidence":9}', "requires an evidence reference"),
        (
            b'{"bindings":[{"participant":{"namespace":"native","session":"s","provider":"x"},"session_id":0,"provider_family":"x"}],"evidence":"source"}',
            "fields must be strings",
        ),
        (b'{"evidence":"source"}', "invalid review identity mapping"),
    ],
)
def test_review_turn_identity_mapping_validates_the_supplied_wire_payload(raw, message):
    with pytest.raises(ValueError, match=message):
        review_turns._mapping_from_bytes(raw)


@pytest.mark.parametrize(
    ("preflight", "record", "status", "message"),
    [
        (_blocked_preflight(), "gone", LocalOutcome.CONFLICT, "Policy conflict"),
        (_missing_policy(), "gone", LocalOutcome.UNAVAILABLE, "policy_refresh"),
        (
            SimpleNamespace(
                outcome=LocalOutcome.COMPLETED,
                policy=SimpleNamespace(source=SimpleNamespace(digest="a" * 64)),
                views=SimpleNamespace(
                    planning=SimpleNamespace(observed_commit="2" * 40)
                ),
            ),
            "gone",
            LocalOutcome.INTEGRITY_ERROR,
            "live review capsule",
        ),
    ],
)
def test_review_turn_checks_policy_and_record_before_loading_capsule(
    preflight, record, status, message, monkeypatch
):
    _installed_anchor(review_turns, monkeypatch, preflight)
    monkeypatch.setattr(
        review_turns,
        "backend",
        lambda *_: SimpleNamespace(read_tree=lambda _: object()),
    )
    result = review_turns.handle(
        ("review", "turn"),
        ("--anchor", "anchor.json", "--record", record, "--response", "response.json"),
    )
    assert result.local == status
    assert message in result.evidence[0]


def test_action_retry_requires_exact_positive_story_and_target_version():
    result = actions.handle(
        ("actions", "retry"), ("-1", "origin", "owner", "action", "1", "v1")
    )
    assert result.local == LocalOutcome.INTEGRITY_ERROR
    assert "Provide the story" in result.evidence[0]


def test_action_retry_maps_unreadable_installation_to_unavailable(monkeypatch):
    monkeypatch.setattr(actions, "Repository", lambda *_: object())

    def unreadable(_):
        raise OSError("installation unreadable")

    monkeypatch.setattr(actions, "_active_installation", unreadable)
    result = actions.handle(
        ("actions", "retry"), ("1", "origin", "owner", "action", "1", "v1")
    )
    assert result.local == LocalOutcome.UNAVAILABLE
    assert result.evidence == ("installation unreadable",)


def test_reopening_refuses_an_unsupported_purpose():
    result = evidence.handle(
        ("reopen",),
        ("42", "--for", "implementation", "--reason", "scope", "--session", "operator"),
    )
    assert result.local == LocalOutcome.REFUSED
    assert "implementation" in result.evidence[0]


def test_reopening_reports_unavailable_installation(monkeypatch):
    def missing(_):
        raise OSError("installation unreadable")

    monkeypatch.setattr(evidence, "Repository", lambda *_: object())
    monkeypatch.setattr(evidence, "_active_installation", missing)
    result = evidence.handle(
        ("reopen",),
        ("42", "--for", "evidence", "--reason", "scope", "--session", "operator"),
    )
    assert result.local == LocalOutcome.UNAVAILABLE
    assert result.evidence == ("installation unreadable",)


def test_signoff_requires_exactly_one_story():
    result = evidence.handle(
        ("signoff",),
        ("42", "--story", "43", *_BIND, "--retro", "retro.md", "--confidence", "80"),
    )
    assert result.local == LocalOutcome.REFUSED
    assert "Select one story" in result.evidence[0]


def test_signoff_reports_absent_retrospective_before_workflow_dispatch(monkeypatch):
    _installed_binding(
        evidence,
        monkeypatch,
        SimpleNamespace(repository=SimpleNamespace(root=Path("/fake"))),
    )
    monkeypatch.setattr(evidence, "read_workspace", lambda *_: None)
    result = evidence.handle(
        ("signoff",), ("42", *_BIND, "--retro", "retro.md", "--confidence", "80")
    )
    assert result.local == LocalOutcome.UNAVAILABLE
    assert "authored retrospective" in result.evidence[0]


def test_entity_sync_refuses_an_unqualified_extension_result():
    result = sync.handle(
        ("sync",),
        ("--entity", "draft"),
        ports=ServicePorts(entity_sync=lambda *_: object()),
    )
    assert result.local == LocalOutcome.INTEGRITY_ERROR
    assert "unqualified evidence" in result.evidence[0]


def test_sync_refuses_multiple_scopes_and_resolution_without_reconciliation(
    monkeypatch,
):
    _installed_binding(sync, monkeypatch)
    monkeypatch.setattr(
        sync, "Workspace", lambda _: SimpleNamespace(require=lambda *_: object())
    )
    both = sync.handle(("sync",), ("42", "--entity", "draft", *_BIND))
    missing = sync.handle(("sync",), ("42", *_BIND, "--resolve"))
    assert both.local == missing.local == LocalOutcome.INTEGRITY_ERROR
    assert both.evidence == ("Select one story or entity binding scope.",)
    assert missing.evidence == ("Resolution options require --reconcile.",)


def test_retry_refuses_when_the_installed_action_port_is_unavailable():
    result = actions.handle(
        ("actions", "retry"),
        ("42", "origin", "owner", "action", "1", "v1"),
        ports=ServicePorts(action_retry=lambda *_: None),
    )
    assert result.local == LocalOutcome.UNAVAILABLE
    assert "action_retry" in result.evidence[0]


@pytest.mark.parametrize("pending", [True, False])
def test_evidence_reconciliation_exposes_pending_activation_or_qualified_proof(
    pending, monkeypatch
):
    _installed_binding(evidence, monkeypatch)
    activation = (
        CommandResult(
            operation_id="activation",
            local=LocalOutcome.COMPLETED,
            publication=PublicationOutcome.PENDING,
        )
        if pending
        else None
    )
    monkeypatch.setattr(
        evidence,
        "reconcile_evidence",
        lambda _: SimpleNamespace(
            activation=SimpleNamespace(command=activation) if pending else None,
            spike=False,
            evidence=SimpleNamespace(
                requirement=None, proof=SimpleNamespace(digest="exact-proof")
            ),
        ),
    )
    result = evidence.handle(("reconcile",), ("42", *_BIND), ports=ServicePorts())
    if pending:
        assert result == activation
    else:
        assert result.local == LocalOutcome.COMPLETED
        assert result.evidence == ("Exact retained delivery exact-proof.",)


def test_entity_sync_returns_the_registered_typed_receipt():
    receipt = CommandResult(
        operation_id="entity",
        local=LocalOutcome.COMPLETED,
        evidence=("captured entity",),
    )
    route = ("sync",)
    arguments = ("--entity", "draft")

    def qualified_route(actual_route, actual_arguments):
        assert actual_route == route and actual_arguments == arguments
        return receipt

    assert (
        sync.handle(route, arguments, ports=ServicePorts(entity_sync=qualified_route))
        == receipt
    )


@pytest.mark.parametrize(
    ("route", "message"),
    [
        (("unbind",), "requires sync"),
        (("sync",), "explicit paths"),
    ],
)
def test_reconciliation_checks_scope_and_resolution_inputs_before_writing(
    route, message, monkeypatch
):
    _installed_binding(sync, monkeypatch)
    monkeypatch.setattr(
        sync, "Workspace", lambda _: SimpleNamespace(require=lambda *_: object())
    )
    result = sync.handle(route, ("42", *_BIND, "--reconcile", "operation", "--resolve"))
    assert result.local == LocalOutcome.INTEGRITY_ERROR
    assert message in result.evidence[0]


def _planning_binding(module, monkeypatch, binding, preflight):
    from contextlib import nullcontext

    _installed_binding(module, monkeypatch, SimpleNamespace(store=object()))
    mock = SimpleNamespace(repo=object(), lock=nullcontext, require=lambda *_: binding)
    monkeypatch.setattr(module, "Workspace", lambda _: mock)
    monkeypatch.setattr(module, "preflight_policy", lambda _: preflight)
    monkeypatch.setattr(
        module, "backend", lambda *_: SimpleNamespace(read_tree=lambda _: object())
    )


def _ready_planning():
    return SimpleNamespace(
        outcome=LocalOutcome.COMPLETED,
        policy=SimpleNamespace(source=SimpleNamespace(digest="a" * 64)),
        views=SimpleNamespace(planning=SimpleNamespace(observed_commit="1" * 40)),
    )


def test_estimation_carries_clock_basis_and_exact_scope_to_planning(monkeypatch):
    from aitm_core.cli import plan
    from aitm_core.models.attempts import BindingPurpose

    binding = SimpleNamespace(purpose=BindingPurpose.PLANNING, source=None)
    _planning_binding(plan, monkeypatch, binding, _ready_planning())

    def observe(context, estimate, *, source, rationale):
        assert context.scope.story == 42
        assert estimate.basis == "clock" and estimate.agent_hours == 2.5
        assert (source, rationale) == ("source-plan", "reviewed")
        return SimpleNamespace(
            command=CommandResult(
                operation_id="estimate", local=LocalOutcome.COMPLETED
            ),
            reason="retained",
        )

    monkeypatch.setattr(plan, "run_estimate", observe)
    result = plan.handle(
        ("estimate",),
        (
            "--story",
            "42",
            *_BIND,
            "--phase",
            "plan",
            "--hours",
            "2.5",
            "--size",
            "M",
            "--priority",
            "P0",
            "--source",
            "source-plan",
            "--rationale",
            "reviewed",
        ),
    )
    assert result.local == LocalOutcome.COMPLETED
    assert result.evidence == ("retained",)


@pytest.mark.parametrize(
    ("case", "outcome", "message"),
    [
        ("other holder", LocalOutcome.REFUSED, "current implementation binding"),
        ("pending preflight", LocalOutcome.CONFLICT, "Policy conflict"),
        ("missing policy", LocalOutcome.UNAVAILABLE, "policy_refresh"),
    ],
)
def test_attempt_reconcile_checks_holder_and_planning_authority(
    case, outcome, message, monkeypatch
):
    from aitm_core.cli import plan
    from aitm_core.models.attempts import BindingPurpose

    purpose = (
        BindingPurpose.PLANNING
        if case == "other holder"
        else BindingPurpose.IMPLEMENTATION
    )
    binding = SimpleNamespace(purpose=purpose, source=object(), attempt="a1")
    preflight = _missing_policy() if case == "missing policy" else _blocked_preflight()
    _planning_binding(plan, monkeypatch, binding, preflight)
    result = plan.handle(
        ("attempt", "reconcile"),
        ("--story", "42", *_BIND, "--attempt", "a1", "--attempt-generation", "1"),
    )
    assert result.local == outcome
    assert message in result.evidence[0]


def test_jit_refuses_when_the_bound_source_has_no_current_accepted_plan(monkeypatch):
    from aitm_core.cli import plan
    from aitm_core.models.attempts import BindingPurpose, SourceSnapshot

    source = SourceSnapshot(commit="1" * 40, tree="2" * 40)
    binding = SimpleNamespace(purpose=BindingPurpose.IMPLEMENTATION, source=source)
    _planning_binding(plan, monkeypatch, binding, _ready_planning())
    monkeypatch.setattr(
        plan, "_state", lambda _: (None, None, SimpleNamespace(accepted_documents={}))
    )
    result = plan.handle(
        ("jit",),
        (
            "--story",
            "42",
            *_BIND,
            "--attempt",
            "a1",
            "--attempt-generation",
            "1",
            "--baseline",
            source.commit,
            "--coverage",
            "src/api.py",
        ),
    )
    assert result.local == LocalOutcome.REFUSED
    assert result.evidence == ("No current accepted plan or baseline.",)


@pytest.mark.parametrize("planning_advanced", [False, True])
def test_pivot_refuses_preflight_or_snapshot_drift_without_loading_graph(
    planning_advanced, monkeypatch
):
    from aitm_core.cli import pivot, trips

    repo = SimpleNamespace(tip=lambda: SimpleNamespace(revision="observed-old"))
    _installed_binding(trips, monkeypatch, SimpleNamespace(repository=repo))
    preflight = _ready_planning() if planning_advanced else _blocked_preflight()
    preflight.publication = PublicationOutcome.PENDING
    monkeypatch.setattr(trips, "preflight_policy", lambda _: preflight)
    result = pivot.handle(
        ("pivot",), ("42", "--reason", "new work", "--scope-change", "accepted intent")
    )
    assert result.local == LocalOutcome.CONFLICT
    assert result.evidence == (
        ("The planning snapshot advanced.",)
        if planning_advanced
        else ("Policy conflict",)
    )


def test_pivot_carries_human_context_and_limits_write_grant_to_that_operation(
    monkeypatch,
):
    from aitm_core.cli import trips
    from aitm_core.pivots import HumanContext

    preflight = _ready_planning()
    preflight.policy.config = SimpleNamespace(
        enforcement=SimpleNamespace(mode="strict")
    )
    snapshot = SimpleNamespace(revision=preflight.views.planning.observed_commit)
    repo = SimpleNamespace(tip=lambda: snapshot)
    installation = SimpleNamespace(repository=repo)
    _installed_binding(trips, monkeypatch, installation)
    monkeypatch.setattr(trips, "preflight_policy", lambda _: preflight)
    monkeypatch.setattr(
        trips, "os", SimpleNamespace(isatty=lambda fd: fd in (0, 1), environ={})
    )
    graph, profile, change = object(), object(), object()
    monkeypatch.setattr(trips, "read_graph", lambda *_: graph)
    monkeypatch.setattr(trips, "load_profile", lambda _: profile)
    captured_owner = []

    def prepare(
        context,
        observed_graph,
        observed_profile,
        mode,
        owner,
        digest,
        story,
        reason,
        scope,
        expansion,
        *,
        repository,
        snapshot,
    ):
        assert context == HumanContext(True, False, True)
        assert (observed_graph, observed_profile, mode) == (graph, profile, "strict")
        assert owner.actor.kind == "human"
        assert (digest, story, reason, scope, expansion) == (
            preflight.policy.source.digest,
            42,
            "new intent",
            "updated scope",
            "fold",
        )
        assert repository is repo and snapshot is repo.tip()
        captured_owner.append(owner)
        return SimpleNamespace(change=change)

    expected = CommandResult(operation_id="pivoted", local=LocalOutcome.COMPLETED)

    def mutate(observed_installation, operation, basis, *, ports):
        assert (observed_installation, operation.change, basis) == (
            installation,
            change,
            snapshot,
        )
        (owner,) = captured_owner
        assert ports.write_authorization(owner, change).allowed
        assert not ports.write_authorization(owner, object()).allowed
        return SimpleNamespace(command=expected)

    monkeypatch.setattr(trips, "pivot", prepare)
    monkeypatch.setattr(trips, "mutate", mutate)
    assert (
        trips.handle(
            ("pivot",),
            (
                "42",
                "--reason",
                "new intent",
                "--scope-change",
                "updated scope",
                "--as-human",
                "--expansion",
                "fold",
            ),
        )
        == expected
    )


def test_design_exemption_rejects_implementation_binding(monkeypatch):
    from aitm_core.cli import plan
    from aitm_core.models.attempts import BindingPurpose

    binding = SimpleNamespace(purpose=BindingPurpose.IMPLEMENTATION, source=None)
    _planning_binding(plan, monkeypatch, binding, _ready_planning())
    result = plan.handle(("design", "exempt"), ("--story", "42", *_BIND))
    assert result.local == LocalOutcome.REFUSED
    assert "planning binding" in result.evidence[0]

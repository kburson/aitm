"""Ordinary local pickup retains the configured guard and preparation semantics."""

from contextlib import nullcontext
from dataclasses import replace
from json import dumps, loads
from pathlib import Path
from types import SimpleNamespace

import pytest

from aitm_core.ext.api import CapabilitySlot
from aitm_core.ext.registry import load_extensions
from aitm_core.machine.guards import BUILTIN_GUARDS, GuardCall, GuardDecision
from aitm_core.machine.obligations import HOSTED_DELIVERY
from aitm_core.machine.preparation import BINDING_PREPARATION
from aitm_core.machine.transitions import explain, transition
from aitm_core.models.attempts import BindingPurpose
from aitm_core.models.common import LocalOutcome, PublicationOutcome
from tests.unit.test_c28_transitions import context as context
from tests.unit.test_c28_transitions import replay
from tests.unit.test_c97 import prepared_context as prepared_context

EXTRA = CapabilitySlot(
    id="core.fixture.prepare-extra",
    version=1,
    kind="action",
    placements=("action",),
    execution="requested",
)


def preparing(context, *prepare):
    edges = tuple(
        edge.model_copy(update={"prepare": prepare}) if edge.source == "plan" else edge
        for edge in context.profile.edges
    )
    profile = context.profile.model_copy(update={"edges": edges})
    registry = load_extensions(
        SimpleNamespace(config=SimpleNamespace(extensions=SimpleNamespace(enabled=()))),
        builtins=(*BUILTIN_GUARDS, BINDING_PREPARATION, EXTRA),
    )
    # Keep the same committed profile coordinate for these isolated guard tests.
    return replace(context, profile=profile, registry=registry)


@pytest.mark.parametrize("mode", ("enforce", "advisory"))
def test_missing_local_preparation_is_a_typed_hold(context, mode):
    request = preparing(context, BINDING_PREPARATION.id)
    request = replace(
        request,
        mode=mode,
        local_pickup=lambda call: GuardDecision(
            "unavailable", "local-pickup-lease-unavailable", "No active local lease."
        ),
    )
    details = explain(request)
    assert details.outcome == LocalOutcome.UNAVAILABLE
    local = {guard.slot: guard for guard in details.guards}
    assert (
        local["prepare"].code
        == local["onEnter"].code
        == ("unavailable:local-pickup-lease-unavailable")
    )
    result = transition(request)
    assert result.command.local == LocalOutcome.UNAVAILABLE
    assert "local-pickup-lease-unavailable" in " ".join(result.command.evidence)
    assert "attempts" not in replay(request).domains


@pytest.fixture
def installed_pickup(context, monkeypatch, tmp_path):
    """Use retained wire rows and replace native observations at the repository boundary."""
    from aitm_core.cli import explanation, lifecycle
    from aitm_core.documents import canonicalize
    from aitm_core.events import core_reducers, fold
    from aitm_core.machine import local_pickup
    from aitm_core.models.attempts import SourceSnapshot
    from aitm_core.models.binding import Binding, StoryRef
    from aitm_core.models.common import CommandResult, RefObservation, StoreAnchor
    from aitm_core.models.documents import DocumentSchema
    from aitm_core.models.operations import story_event_path
    from aitm_core.services import PolicyPreflight
    from aitm_core.store.fetch import Freshness, RefreshedViews
    from aitm_core.store.memory_backend import MemoryBackend
    from aitm_core.store.workspace import BindingConflict
    from tests.integration.test_c29 import append

    events = story_event_path(1)
    plan = ".aitm/stories/000/1/plan/pickup.md"
    code = "a" * 40
    tree = "b" * 40
    code_ref = "refs/heads/trunk"
    planning_ref = "refs/heads/records"
    work_ref = "refs/heads/work"
    target_ref = "refs/heads/alternate"
    target = "c" * 40
    worktree = str(tmp_path)
    source = SourceSnapshot(commit=code, tree=tree)
    anchor = StoreAnchor(
        store_uuid="11111111-1111-4111-8111-111111111111",
        root_commit="d" * 40,
        code_default_ref=code_ref,
        planning_ref=planning_ref,
        planning_remote=None,
    )
    lease = Binding(
        scope=StoryRef(story=1),
        identity="local-holder",
        generation=2,
        anchor=anchor,
        session="author",
        purpose="implementation",
        worktree=worktree,
        git_directory=worktree,
        branch=work_ref,
        attempt="local-attempt",
        source=source,
        planning=source,
        paths=(dict(path=plan, digest=None),),
    )
    initial = context.backend.read(context.backend.snapshot(), (events,))[events]
    row = loads(initial)
    row["policy_digest"] = context.policy_digest
    row["data"]["delivery_target"] = {"repository": "destination", "ref": target_ref}
    original = dumps(row).encode() + b"\n"
    document = (
        f"---\nschema: aitm.doc/v1\nstory: 1\nrole: plan\n"
        f"source: source:{code}:{tree}\n---\nLocal Plan\n"
    ).encode()
    digest = canonicalize(document, DocumentSchema())
    acceptance = dict(
        role="plan",
        path=plan,
        canonical_version=digest.schema_version,
        canonical_digest=digest.canonical_sha256,
        raw_digest=digest.raw_sha256,
        policy_digest=context.policy_digest,
        source_planning_sha=code,
        review_refs=["source-review"],
        levels=["sar"],
        plan_generation=1,
    )
    holder = dict(
        session=lease.session,
        generation=lease.generation,
        attempt=lease.attempt,
        binding=lease.identity,
        purpose="implementation",
        branch=work_ref,
        head=code,
        worktree=worktree,
        allowed_paths=[plan],
        implementation=dict(
            authority_store=anchor.store_uuid, source=source.model_dump()
        ),
    )
    jit = dict(
        plan_digest=digest.canonical_sha256,
        plan_generation=1,
        attempt=lease.attempt,
        attempt_generation=lease.generation,
        code_baseline=code,
        coverage_paths=[plan],
        coverage_status="complete",
        outcome="accepted",
        reviewed_revisions=[code],
        baseline_kind="source",
        baseline_snapshot=source.model_dump(),
    )
    profile = preparing(context, BINDING_PREPARATION.id).profile
    state = SimpleNamespace(
        lease=lease,
        original=original,
        acceptance=acceptance,
        holder=holder,
        jit=jit,
        document=document,
        extra=(),
        trail=(),
        refs={work_ref: code, code_ref: code, target_ref: target},
        noncommits=(),
        read_error=None,
        worktree_paths=(),
    )

    def refresh_state():
        history = state.original
        for kind, fact in (
            ("core.doc.accepted", state.acceptance),
            ("core.session.started", state.holder),
            ("core.jit.recorded", state.jit),
            *state.extra,
        ):
            if fact is not None:
                history = append(history, kind, fact)
        state.raw = history
        state.memory = MemoryBackend({events: history, plan: state.document})
        state.memory.read_tree = lambda revision: state.memory.snapshot()
        repo.identity = state.memory.snapshot().store

    def direct_ref(repo, name):
        if name == work_ref and state.read_error is not None:
            raise state.read_error
        if name == planning_ref:
            return state.memory.snapshot().revision
        return state.refs.get(name)

    repo = SimpleNamespace(
        root=tmp_path,
        ref=planning_ref,
        commit_tree_oid=lambda commit: (
            state.memory.snapshot().tree
            if commit == state.memory.snapshot().revision
            else tree
        ),
        is_commit=lambda commit: commit not in state.noncommits,
        try_read_exact_ref=lambda name: state.refs.get(name),
        is_ancestor=lambda older, newer: False,
        has_common_ancestor=lambda left, right: True,
    )
    refresh_state()
    installation = SimpleNamespace(
        store=anchor,
        repository=repo,
        code_remote=None,
        code_repository="destination",
        policy_ref=lambda observation: (
            code_ref if observation.ref == code_ref else None
        ),
    )
    policy = SimpleNamespace(
        revision=code,
        tree=tree,
        writes_fenced=False,
        source=SimpleNamespace(digest=context.policy_digest),
        workflow=SimpleNamespace(digest=profile.source.digest),
        config=SimpleNamespace(
            extensions=SimpleNamespace(enabled=()),
            limits=SimpleNamespace(leaf_agent_hours=1),
            enforcement=SimpleNamespace(mode="enforce"),
        ),
    )

    def refresh_policy(*args, **kwargs):
        views = RefreshedViews(
            local=RefObservation(ref=code_ref, observed_commit=code),
            planning=RefObservation(
                ref=planning_ref, observed_commit=state.memory.snapshot().revision
            ),
            shared=None,
            code_freshness=Freshness.LOCAL_ONLY,
        )
        return PolicyPreflight(
            views, policy, LocalOutcome.COMPLETED, PublicationOutcome.NOT_APPLICABLE
        )

    def require(scope, identity, generation, session):
        observed = state.lease
        if (
            observed is None
            or not observed.active
            or observed.worktree != worktree
            or observed.git_directory != worktree
            or (
                observed.scope,
                observed.identity,
                observed.generation,
                observed.session,
            )
            != (scope, identity, generation, session)
        ):
            raise BindingConflict(
                "The binding receipt is stale or belongs to another holder."
            )
        return observed

    workspace = SimpleNamespace(
        installation=installation,
        repo=repo,
        lock=nullcontext,
        require=require,
        lookup=lambda scope: state.lease,
    )
    for module in (lifecycle, explanation):
        monkeypatch.setattr(module, "Workspace", lambda anchor: workspace)
        monkeypatch.setattr(module, "load_profile", lambda checked: profile)
        monkeypatch.setattr(module, "backend", lambda *args, **kw: state.memory)
    monkeypatch.setattr(lifecycle, "preflight_policy", refresh_policy)
    monkeypatch.setattr(lifecycle, "Repository", lambda *args: repo)
    monkeypatch.setattr(
        lifecycle, "_active_installation", lambda repo: (installation, None)
    )
    monkeypatch.setattr(lifecycle, "preflight_transition", lambda *args: None)
    monkeypatch.setattr(
        lifecycle,
        "sync",
        lambda *args, **kw: SimpleNamespace(
            command=CommandResult(
                operation_id="authored-sync", local=LocalOutcome.COMPLETED
            )
        ),
    )
    monkeypatch.setattr(explanation, "preflight_policy_observation", refresh_policy)
    monkeypatch.setattr(local_pickup, "preflight_policy_observation", refresh_policy)
    monkeypatch.setattr(local_pickup, "read_enumerated_direct_ref", direct_ref)
    monkeypatch.setattr(
        local_pickup,
        "GitRefAdapter",
        lambda repo: SimpleNamespace(
            checked_out_paths=lambda ref: state.worktree_paths
        ),
    )

    def explain_view():
        detail, evidence = explanation.explain_installed(
            "explain", 1, state.memory.snapshot(), installation, refresh_policy().views
        )
        assert detail is not None, evidence
        return detail

    def promote():
        return lifecycle.handle(
            ("promote",),
            (
                "1",
                "--target",
                "dev",
                "--binding",
                lease.identity,
                "--generation",
                str(lease.generation),
                "--session",
                lease.session,
            ),
        )

    def inspect_adapter():
        snap = state.memory.snapshot()
        raw = state.memory.read(snap, (events, plan))
        story = fold(raw[events].splitlines(keepends=True), core_reducers())
        edge = next(edge for edge in profile.edges if edge.source == "plan")
        call = GuardCall(
            HOSTED_DELIVERY.binding_guard,
            1,
            "onEnter",
            snap,
            story.domains["lifecycle"],
            edge,
            raw,
            context.policy_digest,
        )
        return local_pickup.observe_local_pickup(
            workspace, state.lease, call, views=refresh_policy().views, policy=policy
        )

    state.inspect = inspect_adapter
    state.update = refresh_state
    state.explain = explain_view
    state.promote = promote
    state.installation = installation
    state.repo = repo
    state.lease_original = lease
    state.workspace = workspace
    state.events = events
    state.plan = plan
    state.work_ref = work_ref
    state.target_ref = target_ref
    return state


@pytest.mark.parametrize(
    ("case", "status", "code"),
    (
        ("missing-lease", "unavailable", "local-pickup-lease-unavailable"),
        ("released", "blocked", "local-pickup-custody-conflict"),
        ("wrong-purpose", "blocked", "local-pickup-custody-conflict"),
        ("worktree", "blocked", "local-pickup-custody-conflict"),
        ("paths", "blocked", "local-pickup-custody-conflict"),
        ("authority-store", "blocked", "local-pickup-custody-conflict"),
        ("missing-holder", "unavailable", "local-pickup-evidence-unavailable"),
        ("legacy-holder", "unavailable", "local-pickup-evidence-unavailable"),
        ("mixed-holders", "blocked", "local-pickup-custody-conflict"),
        ("ended", "blocked", "local-pickup-custody-conflict"),
        ("missing-jit", "unavailable", "local-pickup-evidence-unavailable"),
        ("stale-jit", "blocked", "local-pickup-plan-stale"),
        ("partial-jit", "blocked", "local-pickup-plan-stale"),
        ("stale-plan", "blocked", "local-pickup-plan-stale"),
        ("wrong-target", "blocked", "local-pickup-ref-invalid"),
        ("noncommit-target", "blocked", "local-pickup-ref-invalid"),
        ("malformed-branch", "blocked", "local-pickup-ref-invalid"),
        ("symbolic", "blocked", "local-pickup-ref-invalid"),
        ("missing-ref", "unavailable", "local-pickup-evidence-unavailable"),
        ("unreadable-ref", "unavailable", "local-pickup-evidence-unavailable"),
        ("different-worktree", "blocked", "local-pickup-custody-conflict"),
    ),
)
def test_pickup_holds_share_explain_and_promote_evidence(
    installed_pickup, case, status, code
):
    from aitm_core.store.git_backend import ValidationRejected
    from aitm_core.store.objects import GitCommandError

    view = installed_pickup
    match case:
        case "missing-lease":
            view.lease = None
        case "released":
            view.lease = view.lease.model_copy(update={"active": False})
        case "wrong-purpose":
            view.lease = view.lease.model_copy(
                update={"purpose": BindingPurpose.PLANNING}
            )
        case "worktree":
            view.lease = view.lease.model_copy(update={"worktree": "/different"})
        case "paths":
            view.holder["allowed_paths"] = []
        case "authority-store":
            view.holder["implementation"]["authority_store"] = "another-store"
        case "missing-holder":
            view.holder = None
        case "legacy-holder":
            view.holder.pop("implementation")
        case "mixed-holders":
            view.extra = (
                ("core.session.started", view.holder | {"binding": "another"}),
            )
        case "ended":
            view.extra = (
                (
                    "core.session.ended",
                    {
                        key: view.holder[key]
                        for key in ("session", "generation", "attempt", "binding")
                    }
                    | {"reason": "released"},
                ),
            )
        case "missing-jit":
            view.jit = None
        case "stale-jit":
            view.jit["attempt_generation"] += 1
        case "partial-jit":
            view.jit["coverage_status"] = "partial"
        case "stale-plan":
            view.document += b"\nChanged scope\n"
        case "wrong-target":
            row = loads(view.original)
            row["data"]["delivery_target"]["repository"] = "other"
            view.original = dumps(row).encode() + b"\n"
        case "noncommit-target":
            view.noncommits = (view.refs[view.target_ref],)
        case "malformed-branch":
            view.lease = view.lease.model_copy(
                update={"branch": "refs/heads/work..other"}
            )
        case "symbolic":
            view.read_error = ValidationRejected("The implementation ref is symbolic.")
        case "missing-ref":
            view.refs.pop(view.work_ref)
        case "unreadable-ref":
            view.read_error = GitCommandError("for-each-ref", b"read denied")
        case "different-worktree":
            view.worktree_paths = (Path("/different"),)
    view.update()
    observed = view.inspect()
    assert (observed.status, observed.code) == (status, code)
    details = view.explain()
    guards = {guard.slot: guard for guard in details.guards}
    assert details.outcome == LocalOutcome.UNAVAILABLE
    for slot in ("prepare", "onEnter"):
        assert (guards[slot].status, guards[slot].code, guards[slot].reason) == (
            "unknown" if status == "unavailable" else "fail",
            code,
            observed.reason,
        )
    result = view.promote()
    if case in {"missing-lease", "released", "worktree"}:
        assert result.local == LocalOutcome.CONFLICT
    else:
        assert result.local == LocalOutcome.UNAVAILABLE
        assert f"{code}. {observed.reason}" in result.evidence
    raw = view.memory.read(view.memory.snapshot(), (view.events,))[view.events]
    assert raw == view.raw


def test_local_pickup_qualifies_alternate_target_and_retained_authority(
    installed_pickup,
):
    view = installed_pickup
    proof = view.inspect()
    assert proof.holder == "proof-3"
    assert proof.jit == "proof-4"
    assert proof.binding.target.ref == view.target_ref
    assert proof.target_commit == view.refs[view.target_ref]
    assert {read.path for read in proof.reads} == {view.events, view.plan}


@pytest.mark.parametrize(
    ("drift", "code"),
    (
        ("symbolic", "local-pickup-ref-invalid"),
        ("target", "local-pickup-custody-conflict"),
        ("default", "local-pickup-custody-conflict"),
        ("receipt", "local-pickup-custody-conflict"),
        ("unchanged", None),
    ),
)
def test_same_proof_is_required_inside_pinned_write_authorization(
    installed_pickup, monkeypatch, drift, code
):
    from aitm_core.cli import lifecycle
    from aitm_core.services import ServicePorts
    from aitm_core.store.git_backend import ValidationRejected

    view = installed_pickup
    matching = view.explain()
    assert matching.outcome == LocalOutcome.COMPLETED
    original = view.memory.snapshot()
    attempted = []

    def mutate(anchor, operation, expected, *, ports):
        assert expected == original
        # Move authority after the guard and fresh preflight, immediately before
        # the backend's authorization callback inside the mutation gate.
        if drift == "symbolic":
            view.read_error = ValidationRejected("The implementation ref is symbolic.")
        elif drift == "target":
            view.refs[view.target_ref] = "e" * 40
        elif drift == "default":
            view.refs["refs/heads/trunk"] = "e" * 40
        elif drift == "receipt":
            view.lease = view.lease.model_copy(update={"active": False})

        def authorize(owner, change):
            decision = ports.write_authorization(owner, change)
            attempted.append(decision)
            return decision

        view.memory._ports = ServicePorts(write_authorization=authorize)
        return view.memory.transact(operation, expected)

    monkeypatch.setattr(lifecycle, "mutate", mutate)
    result = view.promote()
    (decision,) = attempted
    raw = view.memory.read(view.memory.snapshot(), (view.events,))[view.events]
    if code is None:
        assert result.local == LocalOutcome.COMPLETED and decision.allowed
        assert raw.startswith(view.raw) and raw != view.raw
        assert b"core.attempt.started" in raw[len(view.raw) :]
    else:
        assert result.local == LocalOutcome.REFUSED and not decision.allowed
        assert decision.reason.startswith(code)
        assert any(evidence.startswith(code) for evidence in result.evidence)
        assert raw == view.raw


@pytest.mark.parametrize(
    "case", ("hosted", "planning-remote", "spike", "epic", "plan-entry")
)
def test_native_assembly_does_not_offer_local_pickup_on_other_authority(
    installed_pickup, monkeypatch, case
):
    from aitm_core.cli import explanation, lifecycle

    view = installed_pickup
    if case == "hosted":
        view.installation.code_remote = "origin"
    elif case == "planning-remote":
        view.installation.store = view.installation.store.model_copy(
            update={"planning_remote": "origin"}
        )
    else:
        initial = loads(view.original)
        if case == "plan-entry":
            initial["data"]["source_kind"] = "plan-entry"
        else:
            initial["data"]["kind"] = case
        view.original = dumps(initial).encode() + b"\n"
        view.update()

    def reject(*args, **kwargs):
        pytest.fail("A different pickup authority reached the local proof adapter.")

    for module in (lifecycle, explanation):
        monkeypatch.setattr(module, "observe_local_pickup", reject)
    details = view.explain()
    assert details.outcome != LocalOutcome.COMPLETED
    assert all(not guard.code.startswith("local-pickup-") for guard in details.guards)
    result = view.promote()
    assert result.local != LocalOutcome.COMPLETED
    assert (
        view.memory.read(view.memory.snapshot(), (view.events,))[view.events]
        == view.raw
    )


def test_local_preparation_holds_other_actions_and_leaves_their_intent_intact(
    prepared_context,
):
    from aitm_core.machine.guards import ImplementationBinding

    request, _, effects, publications = prepared_context
    request = preparing(request, BINDING_PREPARATION.id, EXTRA.id)
    admission = []

    def local(call):
        admission.append(call.phase)
        proof = ImplementationBinding(
            call.snapshot,
            1,
            request.owner.binding,
            request.owner.generation,
            request.binding_ref,
            request.source,
            call.story.delivery_target,
            request.binding_attempt,
        )
        return GuardDecision(
            "pass",
            "qualified-local-binding-preparation"
            if call.phase == "prepare"
            else "qualified-implementation-binding",
            binding=proof if call.phase == "onEnter" else None,
        )

    held = transition(
        replace(
            request,
            mode="advisory",
            local_pickup=lambda call: GuardDecision(
                "unavailable", "local-pickup-evidence-unavailable", "No retained JIT."
            ),
        )
    )
    assert held.command.local == LocalOutcome.UNAVAILABLE
    assert not publications and not effects
    result = transition(replace(request, local_pickup=local))
    assert result.command.local == LocalOutcome.COMPLETED, result
    (intent,) = effects
    assert tuple(action.identifier for action in intent.actions) == (EXTRA.id,)
    assert admission[0] == "prepare" and admission[-2:] == ["prepare", "onEnter"]


def test_plain_advisory_local_pickup_preserves_unbound_provisional_entry(context):
    request = replace(
        preparing(context),
        mode="advisory",
        local_pickup=lambda call: GuardDecision(
            "unavailable", "local-pickup-lease-unavailable", "No active local lease."
        ),
    )
    result = transition(request)
    assert result.command.local == LocalOutcome.COMPLETED
    state = replay(request)
    attempts = state.domains["attempts"]
    attempt = attempts.attempts[attempts.current_attempt]
    assert attempt.started.provisional and attempt.started.binding is None
    (clock,) = attempt.clocks
    assert clock.to_mode == "active"


@pytest.mark.parametrize(
    ("move", "code"),
    (
        ("lost", "local-pickup-lease-unavailable"),
        ("replacement", "local-pickup-custody-conflict"),
        ("handoff", "local-pickup-custody-conflict"),
        ("unreadable", "local-pickup-evidence-unavailable"),
    ),
)
def test_promote_holds_when_custody_moves_between_credentials_and_pickup(
    installed_pickup, move, code
):
    from aitm_core.store.workspace import BindingConflict

    view = installed_pickup

    def lookup(scope):
        if move == "handoff":
            raise BindingConflict("A binding handoff awaits verification.")
        if move == "unreadable":
            raise OSError("A binding record cannot be read.")
        if move == "replacement":
            return view.lease.model_copy(update={"identity": "another-holder"})
        return None

    assert view.explain().outcome == LocalOutcome.COMPLETED
    view.workspace.lookup = lookup
    result = view.promote()
    assert result.local == LocalOutcome.UNAVAILABLE
    assert any(message.startswith(code) for message in result.evidence)
    assert (
        view.memory.read(view.memory.snapshot(), (view.events,))[view.events]
        == view.raw
    )


@pytest.mark.parametrize("slot", ("onExit", "onEnter"))
@pytest.mark.parametrize("reason", ("Held by the provider's policy.", None))
def test_nonlocal_provider_code_keeps_ordinary_refusal(context, slot, reason):
    def guard(call):
        if call.phase == slot:
            return GuardDecision("blocked", "local-pickup-external-policy", reason)
        # This fixture has no installed binding. A passing exit guard is enough
        # to isolate the entry guard when that is the injected refusal.
        return GuardDecision("pass", "provider-policy-current")

    request = replace(context, guard=guard)
    explained = explain(request)
    result = transition(request)
    assert explained.outcome == result.command.local == LocalOutcome.REFUSED
    assert explained.reason == result.reason == "guard-refused"
    assert result.command.evidence == ()
    observed = next(row for row in explained.guards if row.slot == slot)
    assert observed.code == "blocked:local-pickup-external-policy"
    assert observed.reason == reason
    assert "attempts" not in replay(request).domains


def test_plain_local_hold_uses_registered_callback_provenance(context):
    def provider(call):
        return GuardDecision(
            "blocked", "local-pickup-external-policy", "Provider hold."
        )

    request = replace(
        preparing(context),
        guard=provider,
        local_pickup=lambda call: GuardDecision(
            "blocked", "local-pickup-plan-stale", "The accepted Plan changed."
        ),
    )
    explained = explain(request)
    result = transition(request)
    expected = "local-pickup-plan-stale. The accepted Plan changed."
    assert explained.outcome == result.command.local == LocalOutcome.REFUSED
    assert explained.reason == expected
    assert result.command.evidence == (expected,)
    assert "attempts" not in replay(request).domains

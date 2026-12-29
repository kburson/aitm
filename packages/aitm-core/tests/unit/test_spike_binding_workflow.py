"""Verify installed branchless binding qualification and retained holder evidence."""

from json import dumps, loads
from subprocess import CompletedProcess

import pytest

from aitm_core.events import core_reducers, fold
from aitm_core.models.attempts import BindingPurpose, SourceSnapshot
from aitm_core.models.binding import Binding
from aitm_core.models.operations import story_event_path
from tests.support.workspace_publication import (
    workspace_publication as workspace_publication,
)
from tests.unit.test_c15 import graduated

EVENTS = story_event_path(16)


@pytest.fixture
def spike_workspace(publication_workspace, monkeypatch):
    def setup(files):
        fixture = publication_workspace(files)
        repo = fixture.repo
        original = repo._run

        def run(*args, data=None):
            match args:
                case ("rev-parse", "--verify", coordinate) if (
                    coordinate.endswith("^{commit}") and coordinate[:-9] in repo.commits
                ):
                    return CompletedProcess(args, 0, coordinate[:-9].encode(), b"")
                case _:
                    return original(*args, data=data)

        monkeypatch.setattr(repo, "_run", run)
        return fixture

    return setup


def _initial(kind="spike"):
    event = loads(graduated())
    event["data"]["kind"] = kind
    return dumps(event).encode() + b"\n"


def _argv(source, **changes):
    options = (
        dict(
            session="author-session",
            session_namespace="declared",
            session_provider="author-provider",
            attempt="spike-attempt",
            commit=source.commit,
            tree=source.tree,
        )
        | changes
    )
    return (
        "bind",
        "16",
        "--deliverable",
        *(
            value
            for key, option in options.items()
            if option is not None
            for value in (f"--{key.replace('_', '-')}", option)
        ),
    )


@pytest.mark.parametrize(
    ("kind", "changes"),
    (
        ("story", {}),
        ("spike", {"branch": "refs/heads/spike"}),
        ("spike", {"branch_mode": "create"}),
        ("spike", {"attempt": None}),
        ("spike", {"session_namespace": None}),
        ("spike", {"session_provider": None}),
        ("spike", {"commit": None, "tree": None}),
        ("spike", {"tree": "f" * 40}),
        ("spike", {"commit": "f" * 40}),
    ),
)
def test_deliverable_binding_requires_spike_exact_tree_and_comparable_participant(
    spike_workspace, kind, changes
):
    fixture = spike_workspace({EVENTS: _initial(kind)})
    repo = fixture.repo
    before = repo.tip()
    source = SourceSnapshot(commit=repo.code.revision, tree=repo.code.tree)
    branch_refs = {
        ref: rev for ref, rev in repo.outbound.items() if ref.startswith("refs/heads/")
    }
    result = fixture.cli(repo.root, *_argv(source, **changes))
    assert result["local"] in {"unavailable", "integrity-error", "conflict"}
    assert repo.tip() == before
    assert {
        ref: rev for ref, rev in repo.outbound.items() if ref.startswith("refs/heads/")
    } == branch_refs


def test_deliverable_claim_persists_comparable_holder_on_authority_ref(
    spike_workspace,
):
    fixture = spike_workspace({EVENTS: _initial()})
    repo = fixture.repo
    source = SourceSnapshot(commit=repo.code.revision, tree=repo.code.tree)
    branch_refs = {
        ref: rev for ref, rev in repo.outbound.items() if ref.startswith("refs/heads/")
    }
    result = fixture.cli(repo.root, *_argv(source))
    assert result["local"] == "completed", result["evidence"]
    lease = Binding.model_validate_json(result["evidence"][0])
    assert lease.branch is None
    assert lease.generation == 1
    assert lease.purpose == BindingPurpose.DELIVERABLE
    assert repo.tip() == repo.shared
    raw = repo.read_blobs(repo.shared.tree, (EVENTS,))[EVENTS]
    facts = (
        fold(raw.splitlines(keepends=True), core_reducers()).domains["evidence"].facts
    )
    (row,) = facts["core.session.started"]
    assert (
        row.payload.session,
        row.payload.attempt,
        row.payload.binding,
        row.payload.generation,
    ) == (lease.session, lease.attempt, lease.identity, lease.generation)
    holder = row.payload.deliverable
    assert holder.source == lease.source == source
    assert holder.authority_store == lease.anchor.store_uuid
    assert holder.authority_ref == repo.ref
    assert holder.participant.namespace == "declared"
    assert holder.participant.session == lease.session
    assert holder.participant.provider == "author-provider"
    assert {
        ref: rev for ref, rev in repo.outbound.items() if ref.startswith("refs/heads/")
    } == branch_refs


@pytest.fixture
def ready_spike(spike_workspace, monkeypatch):
    from hashlib import sha256

    from aitm_core.cli import lifecycle, plan
    from aitm_core.documents import canonicalize
    from aitm_core.models.documents import DocumentSchema
    from aitm_core.models.lifecycle import DocumentAcceptance
    from aitm_core.relationships import EventContext
    from aitm_core.rules.trips import _append
    from aitm_core.services import preflight_policy
    from tests.integration.test_c22 import OWNER, STAMP
    from tests.integration.test_c28 import PROFILE
    from tests.support.c07 import WORKFLOW
    from tests.support.lifecycle_workflows import seed_planning
    from tests.unit.test_c102_workflow import REWORK

    fixture = spike_workspace({})
    repo, installation = fixture.repo, fixture.installation
    profile = PROFILE + REWORK
    repo.code = repo.create_commit(
        repo.code, {WORKFLOW: profile}, "Fixture Spike policy"
    )
    policy = preflight_policy(installation).policy
    assert policy is not None
    source = SourceSnapshot(commit=repo.code.revision, tree=repo.code.tree)
    event = loads(_initial())
    event["data"]["initial_state"] = {
        "workflow_id": "project",
        "revision": sha256(profile).hexdigest(),
        "state_id": "plan",
        "label": "Prepare work",
    }
    first = dumps(event).encode() + b"\n"
    path = ".aitm/stories/000/16/plan/accepted.md"
    document = (
        "---\nschema: aitm.doc/v1\nstory: 16\nrole: plan\n"
        f"source: deliverable:{source.commit}:{source.tree}\n---\nAccepted Spike plan\n"
    ).encode()
    name = canonicalize(document, DocumentSchema())
    acceptance = DocumentAcceptance(
        role="plan",
        path=path,
        canonical_version="aitm.authored-content/v1",
        canonical_digest=name.canonical_sha256,
        raw_digest=name.raw_sha256,
        review_refs=("accepted-plan-review",),
        levels=("xpr",),
        policy_digest=policy.source.digest,
        source_planning_sha=repo.tip().revision,
        plan_generation=1,
    )
    append = _append(
        EventContext("spike-plan", OWNER, STAMP, policy.source.digest),
        fold([first], core_reducers()),
        first,
        [("core.doc.accepted", acceptance, "plan")],
    )
    seed_planning(
        repo, {EVENTS: first + b"\n".join(append.records) + b"\n", path: document}
    )
    for route in (lifecycle, plan):
        monkeypatch.setattr(route, "Repository", lambda *_: repo)
        monkeypatch.setattr(
            route, "_active_installation", lambda _: (installation, source.commit)
        )
    initial = fixture.cli(
        repo.root, "bind", "16", "--session", "planner", "--path", path
    )
    assert initial["local"] == "completed", initial
    planning = Binding.model_validate_json(initial["evidence"][0])
    delivered = fixture.cli(
        repo.root,
        *_argv(source, recover=planning.identity, generation=str(planning.generation)),
    )
    assert delivered["local"] == "completed", delivered["evidence"]
    holder = Binding.model_validate_json(delivered["evidence"][0])
    assert holder.generation == 2 and holder.branch is None
    return fixture, holder, path, policy


def _credentials(holder):
    return (
        "--binding",
        holder.identity,
        "--generation",
        str(holder.generation),
        "--session",
        holder.session,
    )


def _read(repo):
    raw = repo.read_blobs(repo.tip().tree, (EVENTS,))[EVENTS]
    return raw, fold(raw.splitlines(keepends=True), core_reducers())


def _jit(fixture, holder, path, *, attempt=None, generation=None):
    return fixture.cli(
        fixture.repo.root,
        "jit",
        "--story",
        "16",
        *_credentials(holder),
        "--attempt",
        attempt or holder.attempt,
        "--attempt-generation",
        str(generation or holder.generation),
        "--baseline",
        holder.source.commit,
        "--coverage",
        path,
    )


def test_spike_jit_and_promote_use_same_nonfirst_lease_generation(ready_spike):
    from aitm_core.cli.explanation import explain_installed
    from aitm_core.rules.trips import current_attempt
    from aitm_core.services import preflight_policy

    fixture, holder, path, _ = ready_spike
    repo, installation = fixture.repo, fixture.installation

    def explanation():
        views = preflight_policy(installation).views
        details, _ = explain_installed(
            "fixture-explain", 16, repo.tip(), installation, views
        )
        return details

    before = repo.tip()
    refused = fixture.cli(repo.root, "promote", "16", *_credentials(holder))
    assert refused["local"] == "refused", refused
    assert repo.tip() == before
    missing = explanation()
    assert missing.outcome == "refused"
    assert any(guard.code == "deliverable-jit-unqualified" for guard in missing.guards)

    stale = _jit(fixture, holder, path, generation=1)
    assert stale["local"] == "refused"
    assert repo.tip() == before
    jit = _jit(fixture, holder, path)
    assert jit["local"] == "completed", jit["evidence"]
    available = explanation()
    assert available.outcome == "completed"
    assert (
        holder.identity in available.next_command
        and holder.session in available.next_command
    )

    promoted = fixture.cli(repo.root, "promote", "16", *_credentials(holder))
    assert promoted["local"] == "completed", promoted["evidence"]
    _, state = _read(repo)
    attempt = current_attempt(state)
    assert attempt is not None
    assert attempt.started.attempt == holder.attempt
    assert attempt.generation == attempt.started.generation == holder.generation
    assert attempt.binding == holder.identity
    assert attempt.source == holder.source
    assert len(attempt.clocks) == 1
    assert attempt.clocks[0].generation == holder.generation
    assert attempt.clock_mode == "active"


def test_deliverable_prestart_release_requires_unused_attempt(ready_spike):
    fixture, first, path, _ = ready_spike
    repo = fixture.repo
    assert (
        fixture.cli(repo.root, "unbind", "16", *_credentials(first))["local"]
        == "completed"
    )
    assert fixture.cli(repo.root, *_argv(first.source))["local"] == "conflict"
    response = fixture.cli(
        repo.root, *_argv(first.source, attempt="replacement-attempt")
    )
    assert response["local"] == "completed", response["evidence"]
    new = Binding.model_validate_json(response["evidence"][0])
    assert new.generation == 3 and new.branch is None
    assert _jit(fixture, new, path, attempt=first.attempt)["local"] == "refused"
    jit = _jit(fixture, new, path)
    assert jit["local"] == "completed", jit["evidence"]


@pytest.mark.parametrize(
    "published", [False, True], ids=["before-append", "after-publication"]
)
def test_deliverable_claim_recovers_after_publication_ack_is_lost(
    spike_workspace, monkeypatch, published
):
    from aitm_core.store import binding_history
    from aitm_core.store.workspace import BindingConflict, Workspace

    fixture = spike_workspace({EVENTS: _initial()})
    repo, installation = fixture.repo, fixture.installation
    workspace = Workspace(installation)
    source = SourceSnapshot(commit=repo.code.revision, tree=repo.code.tree)
    execute = binding_history.mutate
    before = repo.tip()

    def interrupt_claim(*args, **kwargs):
        if published:
            result = execute(*args, **kwargs)
            assert result.command.local == "completed"
            assert result.command.publication == "verified"
        raise OSError("holder acknowledgement lost")

    with monkeypatch.context() as patch:
        patch.setattr(binding_history, "mutate", interrupt_claim)
        assert fixture.cli(repo.root, *_argv(source))["local"] == "unavailable"
    assert (repo.tip() != before) is published
    assert repo.tip() == repo.shared

    from aitm_core.models.binding import StoryRef

    with pytest.raises(BindingConflict, match="awaits verification"):
        workspace.lookup(StoryRef(story=16))
    wrong = fixture.cli(repo.root, *_argv(source, session="different-holder"))
    assert wrong["local"] == "conflict"
    current = fixture.cli(repo.root, *_argv(source))
    assert current["local"] == "completed", current["evidence"]
    assert fixture.cli(repo.root, *_argv(source)) == current
    _, state = _read(repo)
    assert len(state.domains["evidence"].facts["core.session.started"]) == 1


def test_deliverable_competing_clone_claims_cannot_reuse_attempt_identity(
    spike_workspace,
):
    from dataclasses import replace

    from aitm_core.models.binding import StoryRef
    from aitm_core.reviews.topology import Participant
    from aitm_core.store.binding_history import (
        claim_identity,
        complete_claim,
        prepare_claim,
    )
    from aitm_core.store.workspace import AuthorityUnavailable, BindRequest, Workspace

    fixture = spike_workspace({EVENTS: _initial()})
    repo, installation = fixture.repo, fixture.installation
    source = SourceSnapshot(commit=repo.code.revision, tree=repo.code.tree)
    first = BindRequest(
        installation,
        StoryRef(story=16),
        BindingPurpose.DELIVERABLE,
        "first",
        attempt="spike-attempt",
        source=source,
        participant=Participant("fixture", "first", "provider"),
    )
    second = replace(
        first,
        session="second",
        participant=Participant("fixture", "second", "provider"),
    )
    workspace = Workspace(installation)
    with workspace.lock():
        candidate = workspace._claim(second, None, stage=True).model_copy(
            update={"identity": "different-clone-holder"}
        )
        staged = prepare_claim(
            workspace,
            second,
            candidate,
            None,
            claim_identity(workspace, second, None),
            None,
        )
    winner = workspace.bind(first)
    with workspace.lock(), pytest.raises(AuthorityUnavailable):
        complete_claim(workspace, staged)
    assert workspace.lookup(first.scope) == winner
    _, state = _read(repo)
    assert len(state.domains["evidence"].facts["core.session.started"]) == 1


def _develop(ready_spike):
    fixture, holder, path, _ = ready_spike
    assert _jit(fixture, holder, path)["local"] == "completed"
    result = fixture.cli(fixture.repo.root, "promote", "16", *_credentials(holder))
    assert result["local"] == "completed", result["evidence"]


def test_deliverable_recovery_replays_every_holder(ready_spike):
    from aitm_core.reducers.evidence import deliverable_participants
    from aitm_core.rules.trips import current_attempt

    fixture, first, _, _ = ready_spike
    repo = fixture.repo
    _develop(ready_spike)
    original_attempt = current_attempt(_read(repo)[1])
    recover = {"recover": first.identity, "generation": str(first.generation)}
    foreign_attempt = fixture.cli(
        repo.root, *_argv(first.source, **recover, attempt="other")
    )
    assert foreign_attempt["local"] == "conflict"
    converted = fixture.cli(
        repo.root,
        "bind",
        "16",
        "--session",
        "planner",
        "--recover",
        first.identity,
        "--generation",
        str(first.generation),
    )
    assert converted["local"] == "conflict"
    result = fixture.cli(
        repo.root, *_argv(first.source, **recover, session="successor")
    )
    assert result["local"] == "completed", result["evidence"]
    second = Binding.model_validate_json(result["evidence"][0])
    assert second.generation == first.generation + 1
    _, state = _read(repo)
    attempt = current_attempt(state)
    assert attempt.clocks == original_attempt.clocks
    assert attempt.source == first.source == second.source
    coords = {"authority_store": second.anchor.store_uuid, "authority_ref": repo.ref}
    prior = deliverable_participants(state, attempt, first.generation, **coords)
    current = deliverable_participants(state, attempt, second.generation, **coords)
    assert [item.session for item in prior] == [first.session]
    assert [item.session for item in current] == [first.session, second.session]
    assert (
        deliverable_participants(
            state,
            attempt,
            second.generation,
            **(coords | {"authority_ref": "refs/heads/foreign"}),
        )
        is None
    )
    refusal = fixture.cli(repo.root, "promote", "16", *_credentials(first))
    assert refusal["local"] == "conflict"


def _append_at_active_clock(fixture, policy, operation, rows):
    from aitm_core.relationships import EventContext
    from aitm_core.rules.trips import _append, current_attempt
    from tests.integration.test_c22 import OWNER
    from tests.support.lifecycle_workflows import seed_planning

    repo = fixture.repo
    raw, state = _read(repo)
    attempt = current_attempt(state)
    at = attempt.clocks[-1].observed_at.isoformat()
    ctx = EventContext(operation, OWNER, at, policy.source.digest)
    append = _append(ctx, state, raw, rows)
    seed_planning(repo, {EVENTS: raw + b"\n".join(append.records) + b"\n"})


def test_spike_jit_after_closed_attempt_requires_fresh_reservation(
    ready_spike, monkeypatch
):
    from aitm_core.models.attempts import AttemptClosed, ClockChanged
    from aitm_core.rules.trips import current_attempt

    fixture, first, path, policy = ready_spike
    repo = fixture.repo
    _develop(ready_spike)
    active = current_attempt(_read(repo)[1])
    coords = {"attempt": first.attempt, "generation": first.generation}
    _append_at_active_clock(
        fixture,
        policy,
        "clock-close",
        [
            (
                "core.attempt.closed",
                AttemptClosed(
                    **coords,
                    from_clock="active",
                    disposition="trip",
                    reason="fixture stop",
                ),
                "stop",
            ),
            (
                "core.attempt.clock.changed",
                ClockChanged(
                    **coords,
                    cause_event_id="clock-close:stop:16",
                    **{"from": "active", "to": "terminal-closed"},
                    observed_at=active.clocks[-1].observed_at,
                    used_millis=0,
                ),
                "clock",
            ),
        ],
    )
    response = fixture.cli(
        repo.root,
        *_argv(
            first.source,
            recover=first.identity,
            generation=str(first.generation),
            attempt="fresh-attempt",
        ),
    )
    assert response["local"] == "completed", response["evidence"]
    new = Binding.model_validate_json(response["evidence"][0])
    before = repo.tip()
    assert _jit(fixture, new, path, attempt=first.attempt)["local"] == "refused"
    assert _jit(fixture, new, path, generation=first.generation)["local"] == "refused"
    assert repo.tip() == before
    from aitm_core.cli import plan
    from aitm_core.models.lifecycle import JitEvidence
    from aitm_core.models.operations import BlobWrite, RelatedWriteSet
    from aitm_core.reducers.evidence import fresh_deliverable_owner

    mutate = plan.mutate

    def check_forgery(installation, operation, snapshot, *, ports):
        _, state = _read(repo)
        closed = current_attempt(state)
        assert fresh_deliverable_owner(state, closed, operation)
        forged_owner = operation.owner.model_copy(
            update={
                "actor": operation.owner.actor.model_copy(update={"session": "forged"}),
            }
        )
        assert not fresh_deliverable_owner(
            state, closed, operation.model_copy(update={"owner": forged_owner})
        )
        jit = JitEvidence.model_validate_json(operation.intent.payload)
        wrong_source = jit.model_copy(
            update={
                "baseline_snapshot": holder_source.model_copy(update={"tree": "c" * 40})
            }
        )
        forged_intent = operation.intent.model_copy(
            update={"payload": wrong_source.model_dump_json().encode()}
        )
        assert not fresh_deliverable_owner(
            state, closed, operation.model_copy(update={"intent": forged_intent})
        )
        probe = operation.model_copy(
            update={
                "intent": operation.intent.model_copy(
                    update={
                        "kind": "state.transition",
                        "payload": state.domains["lifecycle"]
                        .workflow_state.model_dump_json()
                        .encode(),
                    }
                ),
                "change": RelatedWriteSet(read_set=operation.change.read_set[:1]),
            }
        )
        assert fresh_deliverable_owner(state, closed, probe)
        writes_only = probe.change.model_copy(
            update={
                "writes": (BlobWrite(path=path, content=b"forged"),),
            }
        )
        assert not fresh_deliverable_owner(
            state, closed, probe.model_copy(update={"change": writes_only})
        )
        return mutate(installation, operation, snapshot, ports=ports)

    holder_source = new.source
    monkeypatch.setattr(plan, "mutate", check_forgery)
    jit = _jit(fixture, new, path)
    assert jit["local"] == "completed", jit["evidence"]
    attempt = current_attempt(_read(repo)[1])
    assert attempt.started.attempt == first.attempt and attempt.closed
    assert (
        fixture.cli(repo.root, "unbind", "16", *_credentials(new))["local"]
        == "completed"
    )
    monkeypatch.setattr(
        plan,
        "mutate",
        lambda *_args, **_kwargs: pytest.fail("released holder reached mutation"),
    )
    assert _jit(fixture, new, path)["local"] == "refused"
    assert (
        fixture.cli(repo.root, "promote", "16", *_credentials(new))["local"]
        == "conflict"
    )


@pytest.mark.parametrize(
    ("approval", "explicit_reason", "blocked"),
    [
        (None, True, None),
        ("changes", False, "rework-signal-required"),
        ("changes", True, None),
        ("effective", True, "deliverable-review-rework-unavailable"),
    ],
)
def test_installed_spike_demote_uses_branchless_custody_without_code_capture(
    ready_spike, monkeypatch, approval, explicit_reason, blocked
):
    from aitm_core.cli import lifecycle
    from aitm_core.models.attempts import ClockChanged
    from aitm_core.models.evidence import ReviewActivated, ReviewRecorded
    from aitm_core.models.lifecycle import StateChange, WorkflowEdge
    from aitm_core.rules.trips import current_attempt

    fixture, holder, _, policy = ready_spike
    repo = fixture.repo
    _develop(ready_spike)
    _, state = _read(repo)
    active = current_attempt(state)
    dev = state.domains["lifecycle"].workflow_state
    review = dev.model_copy(update={"state_id": "review", "label": "Check"})
    rows = [
        (
            "core.state.changed",
            StateChange(
                **{"from": dev, "to": review},
                edge=WorkflowEdge(
                    id="dev->review",
                    workflow_id=dev.workflow_id,
                    revision=dev.revision,
                    source="dev",
                    target="review",
                    kind="normal",
                ),
                attempt=holder.attempt,
                mode="enforce",
            ),
            "review",
        )
    ]
    coords = {"attempt": holder.attempt, "generation": holder.generation}
    if approval == "changes":
        rows.append(
            (
                "core.review.recorded",
                ReviewRecorded(
                    **coords,
                    review_id="code-review",
                    reviewer_ref="code",
                    verdict="changes",
                    source=holder.source,
                    proof_refs=("code-proof",),
                ),
                "code-review",
            )
        )
    elif approval == "effective":
        rows.extend(
            [
                (
                    "core.review.recorded",
                    ReviewRecorded(
                        **coords,
                        review_id="code-review",
                        reviewer_ref="code",
                        verdict="pass",
                        source=holder.source,
                        proof_refs=("code-proof",),
                    ),
                    "code-receipt",
                ),
                (
                    "core.review.activated",
                    ReviewActivated(
                        **coords,
                        review_id="code-review",
                        source=holder.source,
                        policy_digest=policy.source.digest,
                        proof_refs=("code-proof",),
                        reason="historical code approval",
                    ),
                    "code-review",
                ),
                (
                    "core.attempt.clock.changed",
                    ClockChanged(
                        **coords,
                        cause_event_id="enter-review:code-review:16",
                        **{"from": "active", "to": "review-stopped"},
                        observed_at=active.clocks[-1].observed_at,
                        used_millis=0,
                    ),
                    "clock",
                ),
            ]
        )
    _append_at_active_clock(fixture, policy, "enter-review", rows)
    monkeypatch.setattr(
        lifecycle, "_source", lambda *_: pytest.fail("code capture used by Spike")
    )
    before = repo.tip()
    result = fixture.cli(
        repo.root,
        "demote",
        "16",
        *_credentials(holder),
        "--target",
        "dev",
        *(("--reason", "Extend the research") if explicit_reason else ()),
    )
    if blocked is not None:
        assert result["local"] == "refused", result["evidence"]
        assert any(blocked in item for item in result["evidence"])
        assert repo.tip() == before
    else:
        assert result["local"] == "completed", result["evidence"]
        _, state = _read(repo)
        assert state.domains["lifecycle"].workflow_state.state_id == "dev"
        resumed = current_attempt(state)
        assert (
            resumed.started == active.started
            and resumed.generation == holder.generation
        )
        assert resumed.clocks == active.clocks
        assert "core.review.invalidated" not in state.domains["evidence"].facts


@pytest.mark.parametrize("forged", ["tip", "route", "unrelated"])
def test_deliverable_source_rejects_forged_observation(
    spike_workspace, monkeypatch, forged
):
    from dataclasses import replace

    from aitm_core.store import deliverable_binding
    from aitm_core.store.workspace import AuthorityUnavailable

    fixture = spike_workspace({EVENTS: _initial()})
    repo = fixture.repo
    current = deliverable_binding.preflight_policy(fixture.installation, cached=True)
    if forged == "unrelated":
        revision = repo.create_commit(None, {}, "Foreign history")
        source = SourceSnapshot(commit=revision.revision, tree=revision.tree)
    else:
        source = SourceSnapshot(commit=repo.code.revision, tree=repo.code.tree)
        planning = current.views.planning.model_copy(
            update=(
                {"observed_commit": repo.code.revision}
                if forged == "tip"
                else {"ref": "refs/heads/foreign"}
            ),
        )
        observation = replace(
            current, views=current.views.model_copy(update={"planning": planning})
        )
        monkeypatch.setattr(
            deliverable_binding, "preflight_policy", lambda *_, **__: observation
        )
    with pytest.raises(AuthorityUnavailable):
        deliverable_binding.observe_deliverable_source(fixture.installation, source)


def test_spike_advisory_refuses_noncurrent_pickup_authority(ready_spike, monkeypatch):
    from dataclasses import replace

    from aitm_core.cli import lifecycle
    from aitm_core.machine.guards import GuardDecision

    fixture, holder, path, _ = ready_spike
    repo = fixture.repo
    assert _jit(fixture, holder, path)["local"] == "completed"
    transition = lifecycle.transition

    def advisory(request):
        guard = request.guard

        def fail_pickup(call):
            if call.identifier == request.contract.pickup_guard:
                return GuardDecision("blocked", "accepted-plan-source-drifted")
            return guard(call)

        return transition(replace(request, mode="advisory", guard=fail_pickup))

    monkeypatch.setattr(lifecycle, "transition", advisory)
    before = repo.tip()
    refused = fixture.cli(repo.root, "promote", "16", *_credentials(holder))
    assert refused["local"] == "refused", refused["evidence"]
    assert repo.tip() == before


def test_installed_spike_reobserves_baseline_under_lock_before_mutation(
    ready_spike, monkeypatch
):
    from dataclasses import replace

    from aitm_core.cli import lifecycle

    fixture, holder, path, _ = ready_spike
    repo = fixture.repo
    assert _jit(fixture, holder, path)["local"] == "completed"
    transition = lifecycle.transition

    def drift_before_apply(request):
        apply = request.transact

        def drift(operation, expected):
            # Retain the same policy bytes on a disjoint history.
            repo.code = repo.create_commit(
                None, dict(repo.trees[repo.code.tree]), "Rewritten fixture code history"
            )
            return apply(operation, expected)

        return transition(replace(request, transact=drift))

    monkeypatch.setattr(lifecycle, "transition", drift_before_apply)
    before = repo.tip()
    result = fixture.cli(repo.root, "promote", "16", *_credentials(holder))
    assert result["local"] == "conflict", result["evidence"]
    assert "authority changed before mutation" in result["evidence"][0]
    assert repo.tip() == before


def test_deliverable_rebound_requires_explicit_utc_observation():
    from datetime import datetime

    from pydantic import ValidationError

    from aitm_core.models.attempts import DeliverableRebound

    with pytest.raises(
        ValidationError, match="deliverable handoff observation requires UTC"
    ):
        DeliverableRebound(
            attempt="spike-attempt",
            generation=3,
            prior_generation=2,
            prior_binding="prior",
            binding="replacement",
            source=SourceSnapshot(commit="a" * 40, tree="b" * 40),
            recovery_id="handoff",
            observed_at=datetime.fromisoformat("2026-12-08T21:00:00-06:00"),
        )


def test_prestart_deliverable_reservation_cannot_rebound_without_open_attempt(
    ready_spike,
):
    fixture, first, _, _ = ready_spike
    repo = fixture.repo
    before = repo.tip()
    result = fixture.cli(
        repo.root,
        *_argv(
            first.source,
            session="replacement",
            recover=first.identity,
            generation=str(first.generation),
        ),
    )
    assert result["local"] == "conflict"
    assert "retained active branchless predecessor" in result["evidence"][0]
    assert repo.tip() == before


@pytest.mark.parametrize("handoff", [False, True], ids=["fresh-reservation", "rebound"])
def test_deliverable_claim_requalifies_source_inside_planning_write_fence(
    ready_spike, monkeypatch, handoff
):
    from aitm_core.services import preflight_policy
    from aitm_core.store import binding_history

    fixture, holder, _, _ = ready_spike
    repo = fixture.repo
    if handoff:
        _develop(ready_spike)
        details = {"recover": holder.identity, "generation": str(holder.generation)}
    else:
        released = fixture.cli(repo.root, "unbind", "16", *_credentials(holder))
        assert released["local"] == "completed"
        details = {"attempt": "fresh-attempt"}

    original = repo.tip()
    source = holder.source
    execute = binding_history.mutate

    def rewrite_before_transaction(installation, operation, expected, *, ports):
        assert operation.intent.kind == "core.binding.deliverable"
        repo.code = repo.create_commit(
            None, dict(repo.trees[repo.code.tree]), "Rewritten code same policy"
        )
        observed = preflight_policy(installation)
        assert observed.outcome == "completed"
        assert observed.policy.revision != source.commit
        assert observed.policy.source.digest == operation.policy_digest
        assert repo.is_ancestor(source.commit, observed.policy.revision) is False
        return execute(installation, operation, expected, ports=ports)

    monkeypatch.setattr(binding_history, "mutate", rewrite_before_transaction)
    response = fixture.cli(repo.root, *_argv(source, session="replacement", **details))
    assert response["local"] == "unavailable", response["evidence"]
    assert "deliverable source authority is stale" in response["evidence"][0]
    assert repo.tip() == repo.shared == original


def test_deliverable_holder_pins_retained_worktree_and_authoring_paths(ready_spike):
    from aitm_core.models.binding import BoundPath
    from aitm_core.reducers.evidence import qualify_deliverable_holder

    fixture, holder, _, _ = ready_spike
    _, state = _read(fixture.repo)
    authority = {
        "authority_store": holder.anchor.store_uuid,
        "authority_ref": fixture.repo.ref,
    }
    assert qualify_deliverable_holder(state, holder, **authority)
    changed_worktree = holder.model_copy(
        update={"worktree": holder.worktree + "-other"}
    )
    widened = holder.model_copy(
        update={
            "paths": (
                *holder.paths,
                BoundPath(
                    path=".aitm/stories/000/16/attachments/extra.md", digest=None
                ),
            )
        }
    )
    assert not qualify_deliverable_holder(state, changed_worktree, **authority)
    assert not qualify_deliverable_holder(state, widened, **authority)
    current_paths = tuple(
        path.model_copy(update={"digest": "f" * 64, "revision": "f" * 40})
        for path in holder.paths
    )
    assert qualify_deliverable_holder(
        state, holder.model_copy(update={"paths": current_paths}), **authority
    )


@pytest.mark.parametrize("mixed", [False, True])
def test_legacy_deliverable_replays_without_membership_and_mixed_detail_is_invalid(
    mixed,
):
    from datetime import datetime

    from aitm_core.models.attempts import AttemptStarted, ClockChanged
    from aitm_core.models.evidence import SessionStarted
    from aitm_core.reducers.evidence import (
        EvidenceIntegrityError,
        deliverable_participants,
    )
    from aitm_core.relationships import EventContext
    from aitm_core.rules.trips import _append, current_attempt
    from tests.integration.test_c22 import OWNER, STAMP

    raw = _initial()
    state = fold([raw], core_reducers())
    source = SourceSnapshot(commit="1" * 40, tree="2" * 40)
    session = SessionStarted(
        session="legacy",
        generation=1,
        attempt="attempt",
        purpose=BindingPurpose.DELIVERABLE,
        binding="legacy-binding",
        worktree="/legacy",
        branch=None,
        head=source.commit,
        allowed_paths=(),
    )
    started = AttemptStarted(
        attempt=session.attempt,
        generation=session.generation,
        plan_generation=1,
        source=source,
        binding=session.binding,
        allowance_millis=1000,
    )
    clock = ClockChanged(
        attempt=session.attempt,
        generation=session.generation,
        cause_event_id="legacy:attempt:16",
        **{"from": None, "to": "active"},
        observed_at=datetime.fromisoformat(STAMP),
        used_millis=0,
    )
    rows = _append(
        EventContext("legacy", OWNER, STAMP, "a" * 64),
        state,
        raw,
        [
            ("core.session.started", session, "holder"),
            ("core.attempt.started", started, "attempt"),
            ("core.attempt.clock.changed", clock, "clock"),
        ],
        include_null_data=True,
    ).records
    if mixed:
        forged = loads(rows[0])
        common = {"authority_store": "store", "source": source.model_dump(mode="json")}
        forged["data"]["implementation"] = common
        forged["data"]["deliverable"] = common | {
            "authority_ref": "refs/heads/records",
            "participant": {
                "namespace": "fixture",
                "session": "legacy",
                "provider": "author",
            },
        }
        with pytest.raises(EvidenceIntegrityError, match="invalid evidence payload"):
            fold([raw, dumps(forged).encode() + b"\n"], core_reducers())
    else:
        projected = fold([raw, *(row + b"\n" for row in rows)], core_reducers())
        attempt = current_attempt(projected)
        assert attempt.clock_mode == "active"
        assert (
            deliverable_participants(
                projected,
                attempt,
                1,
                authority_store="store",
                authority_ref="refs/heads/records",
            )
            is None
        )


def test_spike_explanation_discards_local_source_for_mismatched_lease(
    ready_spike, monkeypatch
):
    from aitm_core.cli import explanation
    from aitm_core.services import preflight_policy
    from aitm_core.store.workspace import Workspace

    fixture, holder, path, _ = ready_spike
    assert _jit(fixture, holder, path)["local"] == "completed"
    repo, installation = fixture.repo, fixture.installation
    workspace = Workspace(installation)
    monkeypatch.setattr(
        workspace,
        "lookup",
        lambda _: holder.model_copy(
            update={"branch": installation.store.code_default_ref}
        ),
    )
    monkeypatch.setattr(workspace, "require", lambda *_: holder)
    monkeypatch.setattr(explanation, "Workspace", lambda _: workspace)
    monkeypatch.setattr(
        repo,
        "commit_tree_oid",
        lambda _: pytest.fail("used implementation source fallback"),
    )
    views = preflight_policy(installation).views
    result, _ = explanation.explain_installed(
        "mismatched-lease", 16, repo.tip(), installation, views
    )
    assert result.outcome == "unavailable"
    assert result.reason == "deliverable-binding-unavailable"


@pytest.mark.parametrize("drift", ["attempt", "branch", "worktree", "anchor"])
def test_spike_promotion_rechecks_exact_lease_at_mutation(
    ready_spike, monkeypatch, drift
):
    from dataclasses import replace

    from aitm_core.cli import lifecycle
    from aitm_core.store.workspace import Workspace

    fixture, holder, path, _ = ready_spike
    repo = fixture.repo
    assert _jit(fixture, holder, path)["local"] == "completed"
    transition = lifecycle.transition
    require = Workspace.require

    def change_during_apply(request):
        apply = request.transact

        def mutated_apply(operation, expected):
            def forged(workspace, *coordinates):
                exact = require(workspace, *coordinates)
                values = {
                    "attempt": "forged-attempt",
                    "branch": "refs/heads/other",
                    "worktree": exact.worktree + "-forged",
                    "anchor": exact.anchor.model_copy(
                        update={"store_uuid": "foreign-store"}
                    ),
                }
                return exact.model_copy(update={drift: values[drift]})

            with monkeypatch.context() as patch:
                patch.setattr(Workspace, "require", forged)
                return apply(operation, expected)

        return transition(replace(request, transact=mutated_apply))

    monkeypatch.setattr(lifecycle, "transition", change_during_apply)
    before = repo.tip()
    result = fixture.cli(repo.root, "promote", "16", *_credentials(holder))
    assert result["local"] == "conflict", result["evidence"]
    assert "before mutation" in result["evidence"][0]
    assert repo.tip() == before


def test_spike_jit_refuses_a_planning_lease_that_can_record_estimate(ready_spike):
    fixture, holder, path, _ = ready_spike
    repo = fixture.repo
    released = fixture.cli(repo.root, "unbind", "16", *_credentials(holder))
    assert released["local"] == "completed"
    planning = fixture.cli(
        repo.root,
        "bind",
        "16",
        "--session",
        "planner",
        "--commit",
        holder.source.commit,
        "--tree",
        holder.source.tree,
    )
    assert planning["local"] == "completed", planning["evidence"]
    lease = Binding.model_validate_json(planning["evidence"][0])
    before = repo.tip()
    refused = _jit(fixture, lease, path, attempt="never-reserved")
    assert refused["local"] == "refused"
    assert refused["evidence"] == [
        "Spike JIT requires a retained deliverable reservation."
    ]
    assert repo.tip() == before
    estimate = fixture.cli(
        repo.root,
        "estimate",
        "--story",
        "16",
        *_credentials(lease),
        "--phase",
        "plan",
        "--hours",
        "1",
        "--size",
        "S",
        "--priority",
        "P1",
        "--source",
        "fixture",
        "--rationale",
        "Observed scope",
    )
    assert estimate["local"] == "completed", estimate["evidence"]


def test_registered_spike_cannot_move_cleanup_to_a_clean_worktree(ready_spike):
    from aitm_core.models.lifecycle import Deliverable
    from aitm_core.reviews.topology import Participant
    from aitm_core.store.binding_history import prepare_claim
    from aitm_core.store.workspace import BindingConflict, BindRequest, Workspace

    fixture, first, path, policy = ready_spike
    _develop(ready_spike)
    record = Deliverable(
        deliverable_id="research",
        path=path,
        raw_digest="a" * 64,
        canonical_digest="a" * 64,
        attempt=first.attempt,
        source_snapshot=first.source.commit,
        prototype_sha256="b" * 64,
    )
    _append_at_active_clock(
        fixture,
        policy,
        "registration",
        [("core.deliverable.added", record, "register")],
    )
    tip = fixture.repo.tip()
    candidate = first.model_copy(
        update={
            "generation": first.generation + 1,
            "worktree": first.worktree + "-clean",
            "planning": first.planning.model_copy(
                update={"commit": tip.revision, "tree": tip.tree}
            ),
        }
    )
    request = BindRequest(
        fixture.installation,
        first.scope,
        first.purpose,
        first.session,
        attempt=first.attempt,
        source=first.source,
        participant=Participant("declared", first.session, "author-provider"),
    )
    workspace = Workspace(fixture.installation)
    same = candidate.model_copy(update={"worktree": first.worktree})
    assert (
        prepare_claim(workspace, request, same, first, "recovery", None).binding == same
    )
    with pytest.raises(BindingConflict, match="registered prototype"):
        prepare_claim(workspace, request, candidate, first, "recovery", None)
    assert fixture.repo.tip() == tip

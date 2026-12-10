"""Reconcile ordered verified component receipts against literal Git history."""

from dataclasses import replace
from json import dumps, loads
from types import SimpleNamespace

import pytest

from aitm_core.delivery.observe import (
    DeliveryInputs,
    DeliveryObservation,
    verify_integration,
)
from aitm_core.delivery.record import _verified_fact, delivery_proof_path
from aitm_core.events import core_reducers, fold
from aitm_core.machine.guards import GuardCall
from aitm_core.machine.profile import WorkflowEdge
from aitm_core.machine.source_guards import evaluate_source_exit
from aitm_core.managed import composed_source
from aitm_core.managed.claims import Custody, EffectClaim
from aitm_core.managed.incarnations import (
    Incarnation,
    IncarnationRecord,
    ResourceKey,
    _SourceOwner,
)
from aitm_core.managed.provision import (
    BootstrapProvenance,
    ProvisioningService,
    ProvisionQualification,
    ProvisionReadback,
    _ProvisionIntent,
)
from aitm_core.models.attempts import BindingPurpose, ExecutionCandidate
from aitm_core.models.binding import Binding, StoryRef
from aitm_core.models.common import StoreAnchor
from aitm_core.models.config import DeliveryTarget
from aitm_core.models.operations import story_event_path
from aitm_core.services import ServicePorts
from aitm_core.store.memory_backend import MemoryBackend
from aitm_core.store.objects import Repository
from aitm_core.verification.guards import (
    CandidateVerification,
    HostedCandidate,
    LocalCandidateProof,
    VerificationBasis,
)
from tests.integration.test_c08 import git
from tests.integration.test_c29 import epic_fixture
from tests.integration.test_c76 import source
from tests.unit.test_c15 import OWNER
from tests.unit.test_c62 import proof as fixture_proof
from tests.unit.test_c71_split import NOW, append_events
from tests.unit.test_c72 import ENTRIES, POLICY
from tests.unit.test_c82 import observation

UPSTREAM = DeliveryTarget(repository="fixture", ref="refs/heads/nested/epic/upstream")
WORK = DeliveryTarget(repository="fixture", ref="refs/heads/nested/epic/integration")


def commit(path, name):
    (path / name).write_text(name)
    git(path, "add", name)
    git(path, "commit", "-qm", name)


def delivered(repo, previous, reviewed, result, method, story):
    review = fixture_proof().review
    reviewed = review.reviewed.model_copy(
        update={
            "repository": WORK.repository,
            "scope": WORK.ref,
            "base": previous.commit,
            "head": reviewed.commit,
            "tree": reviewed.tree,
        }
    )
    review = review.model_copy(update={"reviewed": reviewed, "story": story})
    tested = verify_integration(
        repo,
        DeliveryInputs(
            review=review,
            target=WORK,
            previous_target=previous.commit,
            merge_base=previous.commit,
            method=method,
        ),
        DeliveryObservation(
            target=WORK,
            previous=previous.commit,
            result=result.commit,
            method=method,
            authority="ordinary-git",
            proof_refs=("git:fixture",),
        ),
    )
    assert tested.status == "verified", tested
    return tested.proof


@pytest.fixture
def histories(tmp_path):
    git(tmp_path, "init", "-q", "-b", UPSTREAM.ref.removeprefix("refs/heads/"))
    git(tmp_path, "config", "user.name", "Fixture")
    git(tmp_path, "config", "user.email", "fixture@example.invalid")
    repo = Repository(tmp_path, WORK.ref)
    commit(tmp_path, "base")
    base = source(repo)
    git(tmp_path, "switch", "-qc", WORK.ref.removeprefix("refs/heads/"))
    git(tmp_path, "commit", "--allow-empty", "-qm", "Recorded provisioning")
    bootstrap = source(repo)
    provision = BootstrapProvenance(
        commit=bootstrap.commit,
        parent=base.commit,
        unchanged_tree=base.tree,
        principal="fixture-provisioner",
    )
    git(tmp_path, "switch", "-qc", "component")
    commit(tmp_path, "first-component")
    first = source(repo)
    git(tmp_path, "switch", "-q", WORK.ref.removeprefix("refs/heads/"))
    git(tmp_path, "merge", "--no-ff", "-qm", "First child", "component")
    merged = source(repo)
    first_receipt = delivered(repo, bootstrap, first, merged, "merge", 17)
    commit(tmp_path, "second-component")
    candidate = source(repo)
    second_receipt = delivered(repo, merged, candidate, candidate, "fast-forward", 18)
    resource = Incarnation(
        key=ResourceKey(story=19, repository=WORK.repository, role="integration"),
        operation="provision",
        identity="integration-v1",
        source=WORK,
        target=UPSTREAM,
        source_head=bootstrap.commit,
        target_base=base.commit,
        target_incarnation="epic-v1",
    )
    return SimpleNamespace(
        path=tmp_path,
        repo=repo,
        base=base,
        bootstrap=provision,
        candidate=candidate,
        receipts=(first_receipt, second_receipt),
        resource=resource,
    )


def reconcile(histories, **changes):
    inputs = {
        "repo": histories.repo,
        "resource": histories.resource,
        "current_upstream": histories.base,
        "candidate": histories.candidate,
        "proofs": tuple(reversed(histories.receipts)),
        "bootstrap": histories.bootstrap,
    }
    return composed_source.reconcile_history(**(inputs | changes))


def test_exact_component_composition_explains_the_source_ref(histories):
    observed = reconcile(histories)

    assert observed.deliveries == tuple(proof.digest for proof in histories.receipts)
    assert observed.bootstrap == histories.bootstrap.commit
    assert observed.refresh is None


def test_composition_requires_all_history_and_the_exact_recorded_bootstrap(histories):
    with pytest.raises(ValueError, match="unexplained"):
        reconcile(histories, proofs=histories.receipts[1:])
    foreign = histories.bootstrap.model_copy(update={"commit": histories.base.commit})
    with pytest.raises(ValueError, match="bootstrap"):
        reconcile(histories, bootstrap=foreign)
    with pytest.raises(ValueError, match="bootstrap"):
        reconcile(histories, bootstrap=None)
    with pytest.raises(ValueError, match="stale"):
        reconcile(histories, candidate=histories.base)
    commit(histories.path, "unexplained-content")
    with pytest.raises(ValueError, match="unexplained"):
        reconcile(histories, candidate=source(histories.repo))


def test_composition_requires_the_clean_exact_refreshed_upstream(histories):
    git(histories.path, "switch", "-q", UPSTREAM.ref.removeprefix("refs/heads/"))
    commit(histories.path, "upstream-advance")
    new_upstream = source(histories.repo)
    git(histories.path, "switch", "-q", WORK.ref.removeprefix("refs/heads/"))
    with pytest.raises(ValueError, match="upstream"):
        reconcile(histories, current_upstream=new_upstream)
    git(histories.path, "merge", "--no-ff", "-qm", "Refresh", UPSTREAM.ref)
    candidate = source(histories.repo)

    observed = reconcile(histories, current_upstream=new_upstream, candidate=candidate)

    assert observed.refresh == candidate.commit
    assert observed.deliveries == tuple(proof.digest for proof in histories.receipts)
    with pytest.raises(ValueError, match="unexplained"):
        reconcile(histories, candidate=candidate)


def component_history(raw, proof):
    initial = loads(raw)
    initial["data"]["delivery_target"] = WORK.model_dump()
    start = initial["data"]["initial_state"]
    terminal = start | {"state_id": "closed", "label": "Close", "terminal": True}
    story = proof.review.story
    path = delivery_proof_path(story, proof.digest)
    raw = append_events(
        dumps(initial).encode() + b"\n",
        OWNER,
        story,
        "verified",
        [("core.delivery.verified", _verified_fact(proof).model_dump(mode="json"))],
        policy=POLICY,
    )
    return append_events(
        raw,
        OWNER,
        story,
        "close",
        [
            (
                "core.state.changed",
                {
                    "from": start,
                    "to": terminal,
                    "edge": {
                        "id": "core.story.finalize-delivery",
                        "workflow_id": start["workflow_id"],
                        "revision": start["revision"],
                        "source": start["state_id"],
                        "target": terminal["state_id"],
                        "kind": "terminal",
                    },
                    "mode": "enforce",
                    "disposition": "delivered",
                    "attempt": proof.review.attempt,
                },
            ),
            (
                "core.outcome.recorded",
                {
                    "phase": "close",
                    "workflow": terminal,
                    "disposition": "delivered",
                    "actual_agent_hours": None,
                    "qualification": "unknown",
                    "proof_refs": ["delivery:verified:1", path],
                },
            ),
        ],
        policy=POLICY,
    )


def provisioned_resource(histories, custody):
    resource = histories.resource
    intent = _ProvisionIntent(
        incarnation=resource,
        qualification=ProvisionQualification(
            repository=WORK.repository,
            mode="ahead-only",
            policy=POLICY,
            evidence=("qualified",),
        ),
        bootstrap=histories.bootstrap,
    )
    slots, files = {}, {intent.path: intent.model_dump_json().encode()}
    created = custody.model_copy(
        update={
            "kind": "provisioning",
            "principal": "fixture-provisioner",
            "attempt": None,
        }
    )
    for effect in ("branch", "draft"):
        claim = EffectClaim(
            identity=resource.claim_identity(effect), effect=effect, policy=POLICY
        )
        sent = claim.mark_sent(f"sent-{effect}", created)
        readback = ProvisionReadback(
            effect=effect,
            incarnation=resource,
            claim=sent.identity,
            dispatch=sent.dispatch,
            protected=True,
            drafts=("23",) if effect == "draft" else (),
            draft=effect == "draft",
            evidence="fixture:authenticated",
        )
        slots[effect] = sent.reconcile(ProvisioningService._proof(readback))
        files[readback.path] = readback.content
    record = IncarnationRecord(incarnation=resource, custody=custody, **slots)
    owner = _SourceOwner.from_incarnation(resource)
    files[record.path] = record.model_dump_json().encode()
    files[owner.path] = owner.model_dump_json().encode()
    return record, files


def component_files(histories):
    _, component = next(iter(ENTRIES.items()))
    files, _, _ = epic_fixture(
        POLICY,
        entries={**ENTRIES, "owner": component | {"dependencies": ["first", "second"]}},
        aggregation={"integration_owner": "owner", "upstream": UPSTREAM.model_dump()},
    )
    for proof in histories.receipts:
        story = proof.review.story
        path = story_event_path(story)
        files[path] = component_history(files[path], proof)
        files[delivery_proof_path(story, proof.digest)] = proof.content
    return files


def candidate_scope(histories):
    files = component_files(histories)
    number = histories.resource.key.story
    path = story_event_path(number)
    initial = loads(files[path])
    initial["data"]["delivery_target"] = UPSTREAM.model_dump()
    initial["data"]["initial_state"].update(state_id="dev", label="Develop")
    binding = Binding(
        identity="holder",
        generation=1,
        anchor=StoreAnchor(
            store_uuid="fixture",
            code_default_ref="refs/heads/trunk",
            planning_ref="refs/heads/planning",
            planning_remote="origin",
            root_commit=histories.base.commit,
        ),
        scope=StoryRef(story=number),
        purpose=BindingPurpose.IMPLEMENTATION,
        session="session",
        worktree="fixture",
        git_directory="fixture",
        planning=histories.base,
        paths=(),
        attempt="integration-attempt",
        branch=WORK.ref,
        source=histories.candidate,
    )
    fields = {"attempt": binding.attempt, "generation": binding.generation}
    raw = append_events(
        dumps(initial).encode() + b"\n",
        OWNER,
        number,
        "start",
        [
            (
                "core.attempt.started",
                fields
                | {
                    "plan_generation": 1,
                    "binding": binding.identity,
                    "allowance_millis": 1000,
                    "source": {
                        "commit": histories.bootstrap.commit,
                        "tree": histories.base.tree,
                    },
                },
            ),
            (
                "core.attempt.clock.changed",
                fields
                | {
                    "cause_event_id": "start:1",
                    "from": None,
                    "to": "active",
                    "observed_at": NOW,
                    "used_millis": 0,
                },
            ),
        ],
        policy=POLICY,
    )
    files[path] = raw
    lifecycle = fold(raw.splitlines(keepends=True), core_reducers()).domains[
        "lifecycle"
    ]
    resource, retained = provisioned_resource(
        histories, Custody(kind="session", principal=binding.session, **fields)
    )
    store = MemoryBackend(files | retained)
    snapshot = store.snapshot()
    call = GuardCall(
        "core.dev.review-candidate-current",
        1,
        "onExit",
        snapshot,
        lifecycle,
        WorkflowEdge.model_validate({"from": "dev", "to": "review", "kind": "normal"}),
        {path: raw},
        POLICY,
    )
    observe = composed_source.ComposedSourceObservation(
        snapshot,
        resource,
        observation(UPSTREAM, commit=histories.base.commit),
        histories.resource.target_incarnation,
    )
    return store, call, observe, binding


def test_dev_exit_uses_the_exact_accepted_component_proofs(histories):
    store, call, observed, binding = candidate_scope(histories)
    candidate = ExecutionCandidate(
        source=histories.candidate, capture_manifest="a" * 64
    )
    hosted = HostedCandidate(
        UPSTREAM.repository,
        23,
        UPSTREAM.ref,
        histories.base.commit,
        histories.candidate,
        histories.candidate,
    )
    basis = VerificationBasis(
        call.story.story_id,
        binding.attempt,
        binding.generation,
        candidate,
        POLICY,
        "composed",
        True,
        hosted,
    )

    def source_guard(basis, *, observed=observed, binding=binding, call=call):
        return evaluate_source_exit(
            call,
            histories.repo,
            binding,
            basis.candidate.source,
            composed=observed,
            store=store,
        )

    def local(basis):
        return LocalCandidateProof(
            basis.story,
            basis.attempt,
            basis.generation,
            basis.candidate,
            basis.policy,
            "passed",
        )

    def check(
        basis=basis,
        *,
        qualify=source_guard,
        local=local,
        host=lambda target: (target, "passed"),
    ):
        ports = ServicePorts(
            candidate_verification=CandidateVerification(lambda _: basis, local, host)
        )
        _, guard = ports.workflow_guard_ports(
            binding.source,
            composed_source=(
                None if qualify is None else lambda _call, basis: qualify(basis)
            ),
        )
        return guard(call)

    exact = check()
    assert exact.status == "pass", exact
    assert exact.source_commits is None
    assert exact.composed_source.deliveries == tuple(
        proof.digest for proof in histories.receipts
    )
    for proof in histories.receipts:
        assert delivery_proof_path(proof.review.story, proof.digest) in {
            read.path for read in exact.reads
        }
    assert check(qualify=None).code == "composed-source-provider-unavailable"
    assert check(local=lambda _: None).code == "local-verification-pending"
    assert check(host=lambda _: None).code == "hosted-verification-pending"
    stale_base = replace(basis, hosted=replace(hosted, base=histories.bootstrap.commit))
    assert check(stale_base).code == "composed-source-candidate-stale"
    for other in ("refs/heads/trunk", "refs/heads/nested/epic/sibling"):
        replacement = replace(
            observed,
            upstream=observation(
                UPSTREAM.model_copy(update={"ref": other}), commit=histories.base.commit
            ),
        )
        assert check(qualify=lambda b: source_guard(b, observed=replacement)).code == (
            "composed-source-resource-mismatch"
        )
    stale = replace(observed, upstream_incarnation="older")
    assert check(qualify=lambda b: source_guard(b, observed=stale)).code == (
        "composed-source-resource-mismatch"
    )
    assert check(
        qualify=lambda b: source_guard(
            b, binding=binding.model_copy(update={"identity": "other"})
        )
    ).code == ("candidate-attempt-or-expansion-stale")


def test_composed_review_activation_and_c41_admission(histories, tmp_path, monkeypatch):
    from aitm_core.delivery.intent import DeliveryIntent
    from aitm_core.delivery.mutate import execute_delivery
    from aitm_core.delivery.record import _effective
    from aitm_core.models.common import LocalOutcome
    from aitm_core.reviews.activation import ReviewAuthority, _load
    from aitm_core.rules.trips import current_attempt
    from aitm_core.store.workspace import Workspace
    from tests.unit.test_c38 import build_source_boundary

    custody = Custody(
        kind="session", principal="writer", generation=1, attempt="fixture-attempt"
    )
    resource, resource_files = provisioned_resource(histories, custody)
    source = histories.candidate
    base = histories.base
    upstream = observation(UPSTREAM, commit=base.commit)

    def observe(call, incarnation=histories.resource.target_incarnation):
        return composed_source.ComposedSourceObservation(
            call.snapshot, resource, upstream, incarnation
        )

    boundary = build_source_boundary(
        tmp_path,
        monkeypatch,
        composed=SimpleNamespace(
            story=histories.resource.key.story,
            repo=histories.repo,
            files=component_files(histories) | resource_files,
            source=source,
            baseline=base.model_copy(update={"commit": histories.bootstrap.commit}),
            target=UPSTREAM,
            branch=WORK.ref,
            upstream_head=base.commit,
            observe=observe,
        ),
    )
    assert boundary.enter_review().local == LocalOutcome.COMPLETED
    guard_rows = boundary.repo.state().domains["evidence"].facts["core.guard.evaluated"]
    assert any(row.payload.composed_source is not None for row in guard_rows)

    # An unchanged hosted test alone does not authorize the stale incarnation.
    stale = replace(
        boundary.ports,
        composed_source_observation=lambda call: observe(call, "other-incarnation"),
    )
    refused = boundary.review(selected=stale)
    assert refused.local == LocalOutcome.UNAVAILABLE
    assert any(
        "composed-source-resource-mismatch" in reason for reason in refused.evidence
    )
    state = boundary.repo.state()
    assert not state.domains["evidence"].effective_reviews
    assert current_attempt(state).clock_mode == "active"

    provider = boundary.ports.candidate_verification
    assert provider is not None
    tagged = replace(
        boundary.ports,
        candidate_verification=replace(
            provider,
            basis=lambda call: replace(
                provider.basis(call), source_proof="story-tagged"
            ),
        ),
    )
    assert boundary.review(selected=tagged).local == LocalOutcome.UNAVAILABLE
    assert not boundary.repo.state().domains["evidence"].effective_reviews

    # A real review capsule is retained and activated against the current typed proof.
    assert boundary.review().local == LocalOutcome.COMPLETED
    state = boundary.repo.state()
    assert current_attempt(state).clock_mode == "review-stopped"
    (active,) = state.domains["evidence"].effective_reviews.values()
    assert active.candidate_admission.hosted_tested == source
    activated_reads = boundary.repo.checked[-1][1]
    assert {
        delivery_proof_path(p.review.story, p.digest) for p in histories.receipts
    } <= {read.path for read in activated_reads}

    binding = boundary.binding
    authority = ReviewAuthority(
        Workspace(boundary.anchor),
        boundary.story,
        binding.identity,
        binding.generation,
        binding.session,
        boundary.ports,
    )
    review = _effective(_load(authority), active.review_id)
    intent = DeliveryIntent(
        review=review,
        target=UPSTREAM,
        previous_target=base.commit,
        merge_base=base.commit,
        method="fast-forward",
        result=source,
    )
    before = boundary.repo.tip()
    result = execute_delivery(authority, intent)

    assert result.status == "pending"
    assert result.reason == "Explicit target mutation authority is unavailable."
    assert boundary.repo.tip() == before
    assert (
        source != base
        and histories.repo.resolve_commit_ref(UPSTREAM.ref) == base.commit
    )
    assert (
        not boundary.repo.state()
        .domains["evidence"]
        .facts.get("core.delivery.admitted")
    )

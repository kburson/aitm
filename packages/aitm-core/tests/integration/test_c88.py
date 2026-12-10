"""Exercise refreshed hosted admission with stored claims and native Git."""

from dataclasses import replace
from hashlib import sha256
from types import SimpleNamespace

import pytest

from aitm_core.delivery import mutate, record
from aitm_core.delivery.intent import DeliveryIntent, TargetMutationGrant
from aitm_core.delivery.reconcile import read_claim
from aitm_core.delivery.record import (
    _effective,
    delivery_proof_path,
    read_delivery_proof,
)
from aitm_core.delivery.refresh import HostedCheckReceipt, RefreshedDeliveryApplication
from aitm_core.evidence import inspect_close_evidence
from aitm_core.managed import incarnations
from aitm_core.managed.claims import Custody, EffectProof
from aitm_core.managed.governed_effects import OrderedEffectAuthority
from aitm_core.managed.incarnations import Incarnation, ManagedAuthority, ResourceKey
from aitm_core.managed.operations import (
    GovernedPrBasis,
    GovernedPrPolicy,
    GovernedPrService,
    ObservationScope,
    RefreshPublication,
)
from aitm_core.models.common import LocalOutcome
from aitm_core.models.config import DeliveryTarget
from aitm_core.models.operations import ReadExpectation
from aitm_core.providers.managed import (
    ManagedPrCoordinates,
    MergeManagedPullRequest,
    OrderedScope,
)
from aitm_core.reviews import activation
from aitm_core.reviews.activation import ReviewAuthority
from aitm_core.store.fetch import Freshness
from aitm_core.store.objects import Repository
from aitm_core.store.workspace import Workspace
from aitm_core.verification.guards import LocalCandidateProof
from aitm_core.verification.review_equivalence import (
    ObservedTargetAdvance,
    ReviewCandidate,
    ReviewedScope,
    ReviewScope,
)
from tests.integration.test_c08 import git
from tests.integration.test_c76 import source
from tests.unit.test_c38 import build_source_boundary
from tests.unit.test_governed_effects import Host

TARGET = DeliveryTarget(repository="fixtures/core", ref="refs/heads/epic/reviewed")
WORK = DeliveryTarget(repository=TARGET.repository, ref="refs/heads/epic/work")
REFRESH_PATH = ".aitm/fixture/current-review-refresh.json"
CHECK_PROOF = "host:authenticated-current-check"


def write_commit(root, name, subject):
    (root / name).write_text(name)
    git(root, "add", name)
    git(root, "commit", "-qm", subject)


def settle_managed(managed, resource, session):
    created = Custody(kind="provisioning", principal="provisioner", generation=1)
    managed.reserve(resource, created)
    for effect, result in (("branch", WORK.ref), ("draft", "123")):
        managed.prepare(resource.key, created, effect)
        managed.dispatch(resource.key, created, effect, lambda *_: None)
        sent = getattr(managed.read(resource.key), effect)
        proof = EffectProof(
            claim=sent.identity,
            dispatch=sent.dispatch,
            kind="adopted",
            evidence="fixture:provisioned",
            result=result,
            receipt_digest="1" * 64,
        )
        managed.reconcile(resource.key, created, effect, proof, lambda *_: True)
    managed.rebind(resource.key, created, session)


@pytest.fixture
def governed_boundary(tmp_path, monkeypatch):
    return build_governed_boundary(tmp_path, monkeypatch)


def build_governed_boundary(tmp_path, monkeypatch, *, findings=()):
    code = tmp_path / "code"
    code.mkdir()
    git(code, "init", "-q", "-b", TARGET.ref.removeprefix("refs/heads/"))
    git(code, "config", "user.name", "Fixture")
    git(code, "config", "user.email", "fixture@example.invalid")
    write_commit(code, "common", "Prior target")
    repo = Repository(code, WORK.ref)
    old_base = source(repo)
    git(code, "switch", "-qc", WORK.ref.removeprefix("refs/heads/"))
    write_commit(code, "change", "[#16] Implement")
    work = source(repo)
    b = build_source_boundary(
        tmp_path,
        monkeypatch,
        code=SimpleNamespace(
            story=16,
            generation=2,
            target=TARGET,
            source=work,
            baseline=old_base,
            branch=WORK.ref,
            upstream_head=old_base.commit,
            files={},
            repo=repo,
        ),
    )
    assert b.enter_review().local == LocalOutcome.COMPLETED
    assert b.review(findings=findings).local == LocalOutcome.COMPLETED

    # The shared planning transport uses real Core authorization, operation
    # evaluation and evidence folding. Host observations are deterministic.
    planning = b.repo
    planning.scoped_tree_path_names = lambda tree, prefix: tuple(
        path for path in planning.files[tree] if path.startswith(f"{prefix}/")
    )
    review_preflight = activation.preflight_policy

    def preflight(installation, **kwargs):
        observed = review_preflight(installation, **kwargs)
        observed.views.code_freshness = Freshness.FRESH
        return observed

    monkeypatch.setattr(incarnations, "preflight_policy", preflight)
    for module in (incarnations, mutate, record):
        monkeypatch.setattr(module, "mutate", planning.mutate)

    binding = b.binding
    session = Custody(
        kind="session",
        principal=binding.session,
        generation=binding.generation,
        attempt=binding.attempt,
    )
    key = ResourceKey(story=b.story, repository=WORK.repository, role="working")
    resource = Incarnation(
        key=key,
        operation="provisioned",
        identity="resource-incarnation",
        source=WORK,
        target=TARGET,
        source_head=work.commit,
        target_base=old_base.commit,
    )
    managed = ManagedAuthority(b.anchor, lambda *_: True)
    settle_managed(managed, resource, session)
    git(code, "switch", "-q", TARGET.ref.removeprefix("refs/heads/"))
    write_commit(code, "new-target", "Advance same target")
    next_base = source(repo)
    assert repo.is_ancestor(old_base.commit, next_base.commit)
    git(code, "switch", "-qc", "host-merge-result")
    git(code, "merge", "--no-ff", "-qm", "Exact host merge", WORK.ref)
    merge = source(repo)

    grants = []
    runtime = SimpleNamespace(stale_grant=False, intent=None, refresh=None)

    def grant(intent):
        grants.append(intent.digest)
        return TargetMutationGrant(
            intent=old_intent.digest if runtime.stale_grant else intent.digest,
            authorization="fixture independent exact grant",
            proof_refs=("authenticated:target-mutation",),
        )

    authority = ReviewAuthority(
        Workspace(b.anchor),
        b.story,
        binding.identity,
        binding.generation,
        binding.session,
        replace(b.ports, delivery_mutation_authority=grant),
    )
    original = activation._load(authority)
    (row,) = original.evidence.facts["core.review.activated"]
    active = row.payload
    reviewed = _effective(original, active.review_id)
    original_capsule = original.capsules[active.review_id][0]
    origin = active.candidate_admission
    digest = sha256(
        repo._git("diff", "--binary", f"{old_base.commit}...{work.commit}")
    ).hexdigest()
    assert (
        digest
        == sha256(
            repo._git("diff", "--binary", f"{next_base.commit}...{work.commit}")
        ).hexdigest()
    )
    former = ReviewScope(
        story=b.story,
        attempt=binding.attempt,
        generation=binding.generation,
        incarnation=resource.identity,
        pull_request=123,
        source=reviewed.reviewed,
        tested=origin.hosted_tested,
        diff_digest=digest,
        requirements_digest="b" * 64,
        policy_digest=reviewed.policy_digest,
    )
    advanced = former.model_copy(
        update={
            "source": former.source.model_copy(update={"base": next_base.commit}),
            "tested": merge,
        }
    )
    candidate = ReviewCandidate(
        advanced,
        ObservedTargetAdvance(
            previous=former.hosted,
            candidate=advanced.hosted,
            proof_ref="host:forward-ancestry",
        ),
    )
    old_intent = DeliveryIntent(
        review=reviewed,
        target=TARGET,
        previous_target=old_base.commit,
        merge_base=old_base.commit,
        method="fast-forward",
        result=work,
    )
    prior = ReviewedScope(former, active, row.envelope.id)
    runtime.ci = (advanced.hosted, "pending")

    class Broker(Host):
        def dispatch_ordered(self, send, qualification):
            opened = activation._load(authority)
            claim = read_claim(opened, runtime.intent)
            assert claim is not None and claim.digest == send.delivery_claim
            assert claim.hosted.dispatch == send.dispatch
            assert claim.intent == runtime.intent
            assert repo.resolve_commit_ref(TARGET.ref) == next_base.commit
            super().dispatch_ordered(send, qualification)
            git(code, "update-ref", TARGET.ref, merge.commit, next_base.commit)
            raise ConnectionError("lost acknowledged test-host response")

    host = Broker()
    coordinates = ManagedPrCoordinates(
        source=work,
        target=TARGET,
        target_base=next_base.commit,
        pull_request="123",
        draft=False,
    )
    access = ObservationScope(
        WORK.repository,
        "123",
        resource.identity,
        b.story,
        binding.identity,
        session.generation,
    )

    def current(caller, snapshot):
        assert caller == binding.session
        view = activation._load(authority)
        if snapshot is not None and view.snapshot != snapshot:
            return None
        check = replace(
            b.ports.candidate_verification.basis(activation._review_guard_call(view)),
            hosted=advanced.hosted,
        )
        local = LocalCandidateProof(
            check.story,
            check.attempt,
            check.generation,
            check.candidate,
            check.policy,
            "passed",
        )
        reads = ()
        if runtime.refresh is not None:
            raw = planning.read_blobs(view.snapshot.tree, (REFRESH_PATH,))[REFRESH_PATH]
            assert raw == runtime.refresh.result.model_dump_json().encode()
            reads = (runtime.refresh.read,)
        return GovernedPrBasis(
            session=caller,
            snapshot=view.snapshot,
            access=access,
            provider="host",
            role=key.role,
            source=WORK,
            expected=coordinates,
            custody=session,
            policy_digest=view.policy.source.digest,
            workflow_digest=view.policy.workflow.digest,
            policy=GovernedPrPolicy(
                DeliveryTarget(repository=WORK.repository, ref="refs/heads/trunk")
            ),
            capabilities=frozenset({("refresh-target", 1), ("merge", 1)}),
            proof_refs=(origin.execution_proof, CHECK_PROOF),
            read_pins=reads,
            attempt=view.attempt,
            verification=check,
            local=local,
            hosted=lambda _: runtime.ci,
            hosted_pr=123,
            retained_refresh=runtime.refresh,
            reviewed=prior,
            candidate=candidate,
            review_authority=authority,
            delivery_intent=runtime.intent,
            delivery_fenced=bool(view.evidence.facts.get("core.delivery.admitted", ())),
        )

    def retain_refresh(view, result):
        assert view.snapshot == planning.tip()
        raw = result.model_dump_json().encode()
        planning.publish({**planning.files[view.snapshot.tree], REFRESH_PATH: raw})
        runtime.refresh = RefreshPublication(
            result, ReadExpectation(path=REFRESH_PATH, digest=sha256(raw).hexdigest())
        )
        return runtime.refresh

    def default_hold(*_):
        pytest.fail("The non-default path must not request trunk hold evidence.")

    service = GovernedPrService(
        current,
        default_hold,
        lambda authorize, reconcile: OrderedEffectAuthority(
            managed, authorize, lambda *_: host, authorize_reconcile=reconcile
        ),
        retain_refresh,
        lambda *_: {},
    )

    def approve(application):
        intent = DeliveryIntent(
            review=reviewed,
            target=TARGET,
            previous_target=next_base.commit,
            merge_base=old_base.commit,
            method="merge",
            result=merge,
            application=application,
        )
        runtime.intent = intent
        scope = OrderedScope(
            provider="host",
            capability_version=1,
            operation_id="exact-host-merge",
            story=b.story,
            role=key.role,
            incarnation=resource.identity,
            source=WORK,
            expected=coordinates,
            proof_refs=("request",),
        )
        return intent, MergeManagedPullRequest(
            scope=scope, claim=intent.digest, method="merge", result=merge
        )

    return SimpleNamespace(
        actor=binding.session,
        service=service,
        access=access,
        candidate=candidate,
        original=original_capsule,
        repo=repo,
        planning=planning,
        managed=managed,
        key=key,
        authority=authority,
        prior=prior,
        old_intent=old_intent,
        host=host,
        grants=grants,
        approve=approve,
        runtime=runtime,
        activation=active,
    )


def test_target_advance_requires_fresh_ci_and_new_exact_claim(governed_boundary):
    b = governed_boundary
    refresh = b.service.refresh_target(b.actor, b.access)
    assert refresh.status == "retained", refresh
    comparison = refresh.result
    assert comparison.requires_fresh_ci and not comparison.requires_fresh_xpr
    assert comparison.invalidated_admission == b.activation.candidate_admission
    current = b.candidate.scope.hosted
    qualified = comparison.invalidated_admission.model_copy(
        update={"base": current.base, "hosted_tested": current.tested}
    )
    application = RefreshedDeliveryApplication(
        equivalence=comparison,
        admission=qualified,
        ci=HostedCheckReceipt(
            candidate=current, outcome="passed", proof_ref=CHECK_PROOF
        ),
    )
    intent, request = b.approve(application)
    assert intent.digest != b.old_intent.digest
    pending = b.service.run(b.actor, request)
    assert pending.reason == "hosted-verification-pending", pending
    b.runtime.ci = (b.prior.scope.hosted, "passed")
    stale = b.service.run(b.actor, request)
    assert stale.reason == "hosted-verification-failed-or-stale", stale
    assert not b.host.sends and not b.grants
    assert b.planning.state().domains["evidence"].effective_reviews == {
        b.activation.review_id: b.activation
    }

    b.runtime.ci = (current, "passed")
    decision, _ = b.service._admit(b.actor, request)
    assert decision.status == "admitted", decision
    b.runtime.stale_grant = True
    old = b.service.run(b.actor, request)
    assert old.status in {"blocked", "unavailable", "pending"}, old
    assert not b.host.sends
    assert read_claim(activation._load(b.authority), intent) is None

    b.runtime.stale_grant = False
    dispatched = b.service.run(b.actor, request)
    assert dispatched.status == "pending", dispatched
    assert len(b.host.sends) == 1, dispatched
    competing = b.service.run(b.actor, request)
    assert competing.reason == "managed-delivery-fenced", competing
    assert len(b.host.sends) == 1
    delivered = b.service.reconcile(b.actor, decision.intent)
    assert delivered.status == "verified", delivered
    view = activation._load(b.authority)
    claim = read_claim(view, intent)
    assert claim is not None and claim.grant.intent == intent.digest
    (row,) = view.evidence.facts["core.delivery.verified"]
    proof = delivered.proof
    path = delivery_proof_path(view.story, proof.digest)
    assert (
        read_delivery_proof(
            view.repo.read_blobs(view.snapshot.tree, (path,))[path], row.payload
        )
        == proof
    )
    assert proof.application == application
    assert proof.review == b.old_intent.review
    assert proof.ordered_parents == (current.base, current.source.commit)
    assert b.repo.resolve_commit_ref(TARGET.ref) == proof.result.commit
    assert b.repo.resolve_commit_ref(WORK.ref) == current.source.commit
    [admitted] = view.evidence.facts["core.delivery.admitted"]
    assert admitted.payload.claim == claim.digest
    assert view.capsules[b.activation.review_id][0] == b.original
    closure = inspect_close_evidence(view)
    assert closure.proof == proof, closure
    assert b.service.reconcile(b.actor, decision.intent).proof == proof
    assert b.planning.tip() == view.snapshot
    assert len(b.host.sends) == 1

"""A managed effect needs one published owner and one qualified dispatch."""

from dataclasses import replace
from unittest.mock import Mock

import pytest

from aitm_core.managed import incarnations
from aitm_core.managed.claims import EffectProof
from aitm_core.managed.incarnations import (
    Custody,
    Incarnation,
    ManagedAuthority,
    ManagedConflict,
    ManagedPublicationPending,
    ResourceKey,
)
from aitm_core.models.common import LocalOutcome, RefObservation
from aitm_core.models.config import DeliveryTarget
from aitm_core.models.operations import ReadExpectation
from aitm_core.store import fetch
from aitm_core.store.continuity import ContinuityStatus, SharedFrontier
from aitm_core.store.fetch import Freshness, RefreshedViews
from aitm_core.store.publication import Publisher
from aitm_core.store.validation import validate_history
from tests.support.c07 import (
    DEFAULT,
    PLANNING,
    WORKFLOW,
    WORKFLOW_BYTES,
    installation,
    settings_at,
)
from tests.support.pickup import no_processes as no_processes
from tests.support.shared_store import SharedStoreFixture
from tests.unit.test_c20_workflow import boundary as boundary

KEY = ResourceKey(story=234, repository="fixture-code", role="working")
CUSTODY = Custody(kind="provisioning", principal="service", generation=1)
SESSION = Custody(kind="session", principal="session", generation=2, attempt="attempt")
PROPOSAL = Incarnation(
    key=KEY,
    operation="initial",
    identity="incarnation",
    source=DeliveryTarget(repository=KEY.repository, ref="refs/heads/managed"),
    target=DeliveryTarget(repository=KEY.repository, ref="refs/heads/integration"),
    source_head="a" * 40,
    target_base="b" * 40,
)


@pytest.fixture
def authorities(boundary):
    def build(identity):
        return ManagedAuthority(
            identity.installation,
            authorize=lambda _resource, custody, _action, _policy: (
                custody.principal != "intruder"
            ),
        )

    return (
        build(boundary.sender),
        build(boundary.observer),
        lambda: build(boundary.cold()),
    )


def test_competing_reservations_share_one_permanent_role(authorities):
    left, right, cold = authorities
    assert left.reserve(PROPOSAL, CUSTODY).incarnation == PROPOSAL
    guess = PROPOSAL.model_copy(update={"identity": "other", "operation": "other"})
    with pytest.raises(ManagedConflict):
        right.reserve(guess, CUSTODY)
    assert cold().reserve(PROPOSAL, CUSTODY).incarnation == PROPOSAL


def test_another_story_cannot_reserve_the_same_host_ref(authorities):
    left, right, _ = authorities
    left.reserve(PROPOSAL, CUSTODY)
    other = PROPOSAL.model_copy(update={"key": KEY.model_copy(update={"story": 235})})
    with pytest.raises(ManagedConflict):
        right.reserve(other, CUSTODY)


def test_rebind_preserves_incarnation_and_fences_unsent_effect(authorities):
    left, right, cold = authorities
    left.reserve(PROPOSAL, CUSTODY)
    branch = left.prepare(KEY, CUSTODY, "branch")
    assert branch.state == "prepared"
    assert right.rebind(KEY, CUSTODY, SESSION).incarnation == PROPOSAL
    send = Mock()
    with pytest.raises(ManagedConflict):
        left.dispatch(KEY, CUSTODY, "branch", send)
    send.assert_not_called()
    assert cold().prepare(KEY, SESSION, "branch").identity == branch.identity


def test_unauthorized_actor_cannot_reserve(authorities):
    left, _, cold = authorities
    intruder = CUSTODY.model_copy(update={"principal": "intruder"})
    with pytest.raises(ManagedConflict):
        left.reserve(PROPOSAL, intruder)
    assert cold().read(KEY) is None


def test_lost_response_holds_same_ref_and_requires_exact_provider_attribution(
    authorities,
):
    left, right, cold = authorities
    left.reserve(PROPOSAL, CUSTODY)
    branch = left.prepare(KEY, CUSTODY, "branch")
    assert right.prepare(KEY, CUSTODY, "branch") == branch
    draft = right.prepare(KEY, CUSTODY, "draft")
    assert draft.identity != branch.identity

    def lose_ack(_operation, _claim):
        raise ConnectionError("lost reply")

    with pytest.raises(ConnectionError):
        left.dispatch(KEY, CUSTODY, "branch", lose_ack)
    observe = cold()
    current = observe.read(KEY).branch
    assert current.state == "sent"
    assert current.identity == branch.identity
    send = Mock()
    assert observe.dispatch(KEY, CUSTODY, "branch", send) is None
    send.assert_not_called()
    foreign = EffectProof(
        claim=current.identity,
        dispatch="foreign",
        kind="adopted",
        evidence="matching ref and head alone",
        result="refs/heads/managed",
        receipt_digest="d" * 64,
    )
    qualify = Mock(return_value=True)
    with pytest.raises(ManagedConflict):
        observe.reconcile(KEY, CUSTODY, "branch", foreign, qualify)
    qualify.assert_not_called()
    correct = foreign.model_copy(update={"dispatch": current.dispatch})
    with pytest.raises(ManagedConflict):
        observe.reconcile(KEY, CUSTODY, "branch", correct, lambda *_: False)
    assert (
        observe.reconcile(KEY, CUSTODY, "branch", correct, qualify).state == "settled"
    )
    assert cold().read(KEY).draft.state == "prepared"


def test_safe_replay_uses_same_claim_and_a_new_send_token(authorities):
    left, right, cold = authorities
    left.reserve(PROPOSAL, CUSTODY)
    left.prepare(KEY, CUSTODY, "branch")
    send = Mock(return_value="provider response")
    assert left.dispatch(KEY, CUSTODY, "branch", send) == "provider response"
    previous = left.read(KEY).branch
    proof = EffectProof(
        claim=previous.identity,
        dispatch=previous.dispatch,
        kind="fenced-absence",
        evidence="qualified no-outstanding-request proof",
    )
    assert (
        right.reconcile(KEY, CUSTODY, "branch", proof, lambda *_: True).state
        == "prepared"
    )
    assert cold().dispatch(KEY, CUSTODY, "branch", send) == "provider response"
    current = left.read(KEY).branch
    assert current.identity == previous.identity
    assert current.dispatch != previous.dispatch
    assert send.call_count == 2
    with pytest.raises(ManagedConflict):
        right.reconcile(KEY, CUSTODY, "branch", proof, lambda *_: True)


def test_competing_clones_publish_at_most_one_incarnation(
    tmp_path, monkeypatch, no_processes
):
    with SharedStoreFixture.create(
        tmp_path, tmp_path / "race.json", with_planning_root=True
    ) as fixture:
        left, right = fixture.clones
        base = left.tip().revision
        root = left.parent(left.tip())
        policy = (
            settings_at(root)
            .replace('branch = "records"', 'branch = "records"\nremote = "origin"')
            .encode()
        )
        for repo in fixture.clones:
            configured = repo.facts.seed(
                None, {".aitm.toml": policy, WORKFLOW: WORKFLOW_BYTES}, "Policy"
            )
            repo.facts.refs[DEFAULT] = configured.revision
            repo.facts.checkouts[repo.root] = DEFAULT
            repo.facts.head = DEFAULT

        def refresh(request):
            repo = request.installation.repository
            repo._git("fetch", "origin")
            observed = repo._git("rev-parse", "FETCH_HEAD").strip().decode()
            local = repo.tip().revision
            if local != observed and repo.is_ancestor(local, observed):
                assert repo.compare_and_swap(observed, local)
                local = observed
            remote = RefObservation(
                ref=PLANNING, remote="origin", observed_commit=observed
            )
            return RefreshedViews(
                local=RefObservation(
                    ref=DEFAULT, observed_commit=repo.facts.refs[DEFAULT]
                ),
                planning=RefObservation(ref=PLANNING, observed_commit=local),
                shared=SharedFrontier(
                    ContinuityStatus.VERIFIED, root, observed, remote, False
                ),
                code_freshness=Freshness.FRESH,
            )

        def authority(repo):
            anchor = installation(repo, root)
            anchor = replace(
                anchor,
                store=anchor.store.model_copy(update={"planning_remote": "origin"}),
            )
            return ManagedAuthority(anchor, lambda *_: True)

        monkeypatch.setattr(fetch, "refresh_refs", refresh)
        first, second = authority(left), authority(right)
        competing = PROPOSAL.model_copy(
            update={"identity": "competing", "operation": "alternate"}
        )
        push = Publisher._push
        competing_landings = []
        mutations = []
        mutate = incarnations.mutate

        def retain_mutation(*args, **kwargs):
            result = mutate(*args, **kwargs)
            mutations.append(result)
            return result

        monkeypatch.setattr(incarnations, "mutate", retain_mutation)

        def interleave(publisher, candidate, expected):
            if publisher.repository is left and not competing_landings:
                assert expected == base
                competing_landings.append(second.reserve(competing, CUSTODY))
            return push(publisher, candidate, expected)

        monkeypatch.setattr(Publisher, "_push", interleave)
        with pytest.raises(ManagedConflict):
            first.reserve(PROPOSAL, CUSTODY)
        assert len(competing_landings) == 1, [m.reason for m in mutations]
        assert authority(right).read(KEY).incarnation == competing


def test_dispatch_refuses_a_changed_required_target_without_sending(authorities):
    left, _, cold = authorities
    left.reserve(PROPOSAL, CUSTODY)
    left.prepare(KEY, CUSTODY, "branch")
    send = Mock()
    pin = ReadExpectation(path=".aitm/target.json", digest="f" * 64)
    with pytest.raises(ManagedConflict):
        left.dispatch(KEY, CUSTODY, "branch", send, preconditions=(pin,))
    send.assert_not_called()
    assert cold().read(KEY).branch.state == "prepared"


def test_history_refuses_a_rebinding_that_replaces_the_incarnation(authorities):
    left, _, _ = authorities
    current = left.reserve(PROPOSAL, CUSTODY)
    replacement = PROPOSAL.model_copy(update={"identity": "replacement"})
    forged = current.model_copy(
        update={"incarnation": replacement, "custody": SESSION, "revision": 2}
    )
    repo = left.repo
    candidate = repo.create_commit(
        repo.shared, {forged.path: forged.model_dump_json().encode()}, "Forged rebind"
    )
    report = validate_history(
        left.installation.store, candidate.revision, repository=repo
    )
    assert report.outcome == LocalOutcome.INTEGRITY_ERROR


@pytest.mark.parametrize("action", ["reserve", "dispatch"])
def test_restart_recovers_exact_pending_planning_publication(
    authorities, monkeypatch, action
):
    left, right, _ = authorities
    send = Mock()
    if action == "dispatch":
        left.reserve(PROPOSAL, CUSTODY)
        left.prepare(KEY, CUSTODY, "branch")

    def operate(service):
        if action == "reserve":
            return service.reserve(PROPOSAL, CUSTODY)
        return service.dispatch(KEY, CUSTODY, "branch", send)

    shared_before = left.repo.shared

    def link_unavailable(*_):
        raise OSError("planning transport unavailable before update")

    with monkeypatch.context() as offline:
        offline.setattr(Publisher, "_push", link_unavailable)
        with pytest.raises(ManagedPublicationPending) as pending:
            operate(left)
    local_pending = left.repo.tip()
    assert left.repo.commit_subject(local_pending.revision) == (
        f"AITM operation {pending.value.operation_id}"
    )
    assert left.repo.shared == shared_before
    assert local_pending.revision != shared_before.revision
    restarted = ManagedAuthority(left.installation, left.authorize)
    result = operate(restarted)
    assert left.repo.shared == local_pending
    assert right.read(KEY).incarnation == PROPOSAL
    if action == "dispatch":
        assert result is None
        assert right.read(KEY).branch.state == "sent"
    send.assert_not_called()

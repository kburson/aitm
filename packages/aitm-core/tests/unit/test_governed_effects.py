"""Ordered C88 effects retain attribution and fence prior claims."""

from importlib.util import find_spec

import pytest

from aitm_core.managed.claims import EffectProof, ManagedConflict
from aitm_core.managed.governed_effects import (
    GovernedIntent,
    MergeDispatchAuthority,
    OrderedEffectAuthority,
    verify_merge_reservation,
)
from aitm_core.managed.incarnations import ManagedAuthority
from aitm_core.models.attempts import SourceSnapshot
from aitm_core.models.config import DeliveryTarget
from aitm_core.providers.managed import (
    ChangeManagedReadiness,
    ManagedPrCoordinates,
    MergeManagedPullRequest,
    OrderedManagedQualification,
    OrderedManagedReceipt,
    OrderedScope,
    PushManagedSource,
    RefreshManagedSource,
    RetargetManagedPullRequest,
)
from tests.unit.test_c20_workflow import boundary as boundary
from tests.unit.test_c81 import CUSTODY, KEY, PROPOSAL, SESSION
from tests.unit.test_c84 import TERMINAL
from tests.unit.test_c85 import settle_branch_and_draft

TREE = "1" * 40
NEW_SOURCE = SourceSnapshot(commit="2" * 40, tree="3" * 40)
LANDING = SourceSnapshot(commit="4" * 40, tree="5" * 40)
CURRENT = ManagedPrCoordinates(
    source=SourceSnapshot(commit=PROPOSAL.source_head, tree=TREE),
    target=PROPOSAL.target,
    target_base=PROPOSAL.target_base,
    pull_request="PR-123",
    draft=True,
)


def scope(operation, expected=CURRENT):
    return OrderedScope(
        provider="fixture",
        capability_version=1,
        operation_id=operation,
        story=KEY.story,
        role=KEY.role,
        incarnation=PROPOSAL.identity,
        source=PROPOSAL.source,
        expected=expected,
        proof_refs=("exact scope proof",),
    )


class Host:
    def __init__(self):
        self.sends = []
        self.qualified = True
        self.receipts = {}
        self.lose_ack = False

    def qualify_ordered(self, request, digest):
        if not self.qualified:
            return None
        return OrderedManagedQualification(
            provider=request.scope.provider,
            repository=request.scope.source.repository,
            route=request.route,
            version=request.scope.capability_version,
            intent=digest,
            evidence=("qualified host route",),
        )

    def dispatch_ordered(self, send, qualification):
        assert qualification.matches(send.request, send.intent)
        self.sends.append(send)
        request = send.request
        coords = request.scope.expected
        landed = None
        source_retained = None
        if isinstance(request, (PushManagedSource, RefreshManagedSource)):
            coords = coords.model_copy(
                update={
                    "source": request.result,
                    "authorization_epoch": coords.authorization_epoch + 1,
                }
            )
        elif isinstance(request, RetargetManagedPullRequest):
            coords = coords.model_copy(
                update={
                    "target": request.destination,
                    "target_base": request.destination_base,
                    "target_incarnation": request.destination_incarnation,
                    "authorization_epoch": coords.authorization_epoch + 1,
                }
            )
        elif isinstance(request, ChangeManagedReadiness):
            coords = coords.model_copy(update={"draft": request.route == "redraft"})
        else:
            assert isinstance(request, MergeManagedPullRequest)
            landed = request.result
            coords = coords.model_copy(update={"target_base": landed.commit})
            source_retained = True
        self.receipts[send.dispatch] = OrderedManagedReceipt(
            send=send,
            coordinates=coords,
            evidence=("attributed receipt",),
            landed=landed,
            source_retained=source_retained,
        )
        if self.lose_ack:
            raise ConnectionError("lost effect response")

    def observe_ordered(self, request, claim, dispatch):
        return self.receipts.get(dispatch)


@pytest.fixture
def ordered(boundary):
    host = Host()

    def service(actor):
        managed = ManagedAuthority(actor.installation, lambda *_args: True)
        return OrderedEffectAuthority(managed, lambda *_: True, lambda *_: host)

    first = service(boundary.sender)
    settle_branch_and_draft(first.managed)
    first.managed.rebind(KEY, CUSTODY, SESSION)

    def intent(request):
        view = first.managed._view()
        return GovernedIntent(
            request=request,
            custody=SESSION,
            policy=view.policy,
            workflow=view.workflow_digest,
        )

    return first, intent, host, lambda: service(boundary.cold())


def test_ordered_effect_authority_is_available():
    assert find_spec("aitm_core.managed.governed_effects") is not None


def test_ordered_effect_reconciles_lost_ack_and_retains_exact_send_marker(ordered):
    authority, intent, host, cold = ordered
    work = intent(PushManagedSource(scope=scope("publish-source"), result=NEW_SOURCE))
    assert authority.prepare(work).status == "prepared"
    assert not host.sends
    host.lose_ack = True
    assert authority.execute(work).status == "pending"
    original = authority.original_send(work)
    assert original.dispatch == host.sends[0].dispatch
    assert original.read.digest
    assert authority.effective(KEY) == CURRENT

    restart = cold()
    competing = intent(ChangeManagedReadiness(route="ready", scope=scope("ready")))
    assert restart.execute(competing).status == "held"
    with pytest.raises(ManagedConflict):
        restart.managed.rebind(KEY, SESSION, TERMINAL)
    assert len(host.sends) == 1
    proof = restart.reconcile(work)
    assert proof.status == "verified"
    assert proof.publication == original
    assert proof.receipt.coordinates.source == NEW_SOURCE
    assert restart.effective(KEY) == proof.receipt.coordinates
    assert restart.execute(work) == proof
    assert len(host.sends) == 1


def test_late_scope_change_refuses_after_publication_without_host_send(ordered):
    authority, intent, host, _cold = ordered
    work = intent(PushManagedSource(scope=scope("publish-source"), result=NEW_SOURCE))
    assert authority.prepare(work).status == "prepared"

    def exact_scope(_intent, _snapshot):
        return authority.managed.read(KEY).governed.slot.claim.state != "sent"

    authority.authorize = exact_scope
    assert authority.execute(work).status == "held"
    assert authority.managed.read(KEY).governed.slot.claim.state == "sent"
    assert not host.sends


def test_wrong_or_unsupported_host_cannot_record_an_adopted_outcome(ordered):
    authority, intent, host, _cold = ordered
    work = intent(PushManagedSource(scope=scope("publish-source"), result=NEW_SOURCE))
    host.qualified = False
    assert authority.execute(work).status == "unsupported"
    assert authority.managed.read(KEY).governed is None
    host.qualified = True
    host.lose_ack = True
    assert authority.execute(work).status == "pending"
    sent = host.sends[0]
    receipt = host.receipts[sent.dispatch]
    host.receipts[sent.dispatch] = receipt.model_copy(
        update={"send": sent.model_copy(update={"dispatch": "foreign-send"})}
    )
    assert authority.reconcile(work).status == "held"
    assert authority.effective(KEY) == CURRENT


def test_rearm_under_positive_fenced_absence_reuses_same_claim(ordered):
    authority, intent, host, _cold = ordered
    work = intent(PushManagedSource(scope=scope("publish-source"), result=NEW_SOURCE))
    actual_send = host.dispatch_ordered

    def uncertain(send, proof):
        host.sends.append(send)
        raise ConnectionError("transport lost before mutation")

    host.dispatch_ordered = uncertain
    assert authority.execute(work).status == "pending"
    prior = host.sends[0]
    host.receipts[prior.dispatch] = EffectProof(
        claim=prior.claim,
        dispatch=prior.dispatch,
        kind="fenced-absence",
        evidence="provider fence",
    )
    assert authority.reconcile(work).status == "prepared"
    host.dispatch_ordered = actual_send
    assert authority.execute(work).status == "verified"
    completed = host.sends[-1]
    assert completed.claim == prior.claim
    assert completed.dispatch != prior.dispatch


def test_retarget_projects_proven_target_and_preserves_original_provisioning(ordered):
    authority, intent, host, cold = ordered
    ready = intent(ChangeManagedReadiness(route="ready", scope=scope("ready")))
    first = authority.execute(ready)
    assert first.status == "verified"
    redraft = intent(
        ChangeManagedReadiness(
            route="redraft", scope=scope("redraft", first.receipt.coordinates)
        )
    )
    drafted = authority.execute(redraft)
    assert drafted.status == "verified"
    destination = DeliveryTarget(
        repository=KEY.repository, ref="refs/heads/review-destination"
    )
    retarget = intent(
        RetargetManagedPullRequest(
            scope=scope("retarget", drafted.receipt.coordinates),
            destination=destination,
            destination_base="7" * 40,
        )
    )
    assert authority.execute(retarget).status == "verified"
    reread = cold()
    assert reread.effective(KEY).target == destination
    assert reread.managed.read(KEY).incarnation == PROPOSAL
    assert reread.execute(ready) == first
    assert [send.request.route for send in host.sends] == [
        "ready",
        "redraft",
        "retarget",
    ]


def test_merge_hook_reads_the_current_sent_marker_before_host_mutation(ordered):
    authority, intent, host, cold = ordered
    ready = intent(ChangeManagedReadiness(route="ready", scope=scope("ready")))
    prior = authority.execute(ready)
    merge = intent(
        MergeManagedPullRequest(
            scope=scope("merge", prior.receipt.coordinates),
            claim="8" * 64,
            method="merge",
            result=LANDING,
        )
    )
    marker = []
    hooks = []

    def publish(authorized, sent):
        if marker:
            return None
        hooks.append(authorized)
        assert [row.request.route for row in host.sends] == ["ready"]
        snapshot = authority.managed.repo.tip()
        content = authority.managed.repo.read_blobs(snapshot.tree, (sent.read.path,))[
            sent.read.path
        ]
        assert verify_merge_reservation(
            content,
            path=sent.read.path,
            repository=KEY.repository,
            pull_request=CURRENT.pull_request,
            incarnation=PROPOSAL.identity,
            dispatch=sent.dispatch,
            delivery_intent=merge.request.claim,
        )
        marker.append(sent)
        return MergeDispatchAuthority(delivery_claim="9" * 64, newly_published=True)

    host.lose_ack = True
    assert authority.execute(merge, before_send=publish).status == "pending"
    fresh = cold()
    assert fresh.execute(merge, before_send=publish).status == "pending"
    assert hooks == [merge]
    assert fresh.reconcile(merge, delivery_claim="f" * 64).status == "held"
    delivered = fresh.reconcile(merge, delivery_claim="9" * 64)
    assert delivered.status == "verified"
    assert delivered.publication == marker[0]
    assert fresh.original_send(merge) == marker[0]
    assert fresh.execute(merge, before_send=publish) == delivered
    assert [send.request.route for send in host.sends] == ["ready", "merge"]


def test_reconcile_uses_independent_read_authority_after_effect(ordered):
    authority, intent, host, _cold = ordered
    work = intent(PushManagedSource(scope=scope("publish-source"), result=NEW_SOURCE))
    authority.authorize = lambda *_: not host.sends
    authority.authorize_reconcile = lambda *_: True
    assert authority.execute(work).status == "verified"
    assert len(host.sends) == 1


def test_default_hold_cannot_authorize_ordinary_ready_at_ordered_boundary(ordered):
    from aitm_core.providers.managed import OrderedHold

    authority, intent, host, _cold = ordered
    held = OrderedHold(ref="refs/aitm/default-hold", revision="6" * 40, decision="hold")
    staged = scope("ready-on-held-default").model_copy(update={"hold": held})
    work = intent(ChangeManagedReadiness(route="ready", scope=staged))
    assert authority.execute(work).status == "held"
    assert authority.managed.read(KEY).governed is None
    assert not host.sends


def test_pending_c41_admission_resumes_the_same_marker_without_duplicate_send(ordered):
    authority, intent, host, cold = ordered
    ready = intent(ChangeManagedReadiness(route="ready", scope=scope("ready")))
    prior = authority.execute(ready)
    merge = intent(
        MergeManagedPullRequest(
            scope=scope("merge", prior.receipt.coordinates),
            claim="8" * 64,
            method="merge",
            result=LANDING,
        )
    )
    first = authority.execute(merge, before_send=lambda *_: None)
    assert first.status == "pending"
    assert first.publication == authority.original_send(merge)
    assert [send.request.route for send in host.sends] == ["ready"]

    observed = []
    fresh = cold()

    def loser(_intent, marker):
        assert marker == first.publication
        return MergeDispatchAuthority(delivery_claim="9" * 64, newly_published=False)

    def winner(_intent, marker):
        assert marker == first.publication
        observed.append(authority.execute(merge, before_send=loser))
        assert [send.request.route for send in host.sends] == ["ready"]
        return MergeDispatchAuthority(delivery_claim="9" * 64, newly_published=True)

    finished = fresh.execute(merge, before_send=winner)
    assert [outcome.status for outcome in observed] == ["pending"]
    assert finished.status == "verified"
    assert finished.publication == first.publication
    assert finished.receipt.send.dispatch == first.publication.dispatch
    assert [send.request.route for send in host.sends] == ["ready", "merge"]
    assert cold().execute(merge, before_send=loser) == finished


@pytest.mark.parametrize("route", ["push", "retarget"])
def test_returned_coordinates_do_not_revive_an_old_authorization_epoch(ordered, route):
    authority, intent, host, cold = ordered
    destination = DeliveryTarget(repository=KEY.repository, ref="refs/heads/other")

    if route == "push":
        outbound = intent(PushManagedSource(scope=scope("outbound"), result=NEW_SOURCE))

        def inbound(expected):
            return PushManagedSource(
                scope=scope("inbound", expected), result=CURRENT.source
            )
    else:
        outbound = intent(
            RetargetManagedPullRequest(
                scope=scope("outbound"),
                destination=destination,
                destination_base="7" * 40,
            )
        )

        def inbound(expected):
            return RetargetManagedPullRequest(
                scope=scope("inbound", expected),
                destination=CURRENT.target,
                destination_base=CURRENT.target_base,
            )

    changed = authority.execute(outbound)
    assert changed.status == "verified"
    assert changed.receipt.coordinates.authorization_epoch == 1
    restored = cold().execute(intent(inbound(changed.receipt.coordinates)))
    assert restored.status == "verified"
    assert restored.receipt.coordinates.authorization_epoch == 2
    assert restored.receipt.coordinates.source == CURRENT.source
    assert restored.receipt.coordinates.target == CURRENT.target

    stale = outbound.request.model_copy(
        update={"scope": scope("stale-new-operation", CURRENT)}
    )
    assert cold().execute(intent(stale)).status == "held"
    assert cold().execute(outbound).receipt == changed.receipt
    assert len(host.sends) == 2

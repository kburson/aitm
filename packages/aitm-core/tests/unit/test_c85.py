"""Terminal retirement admits exact host and worktree effects only."""

from importlib import import_module
from importlib.util import find_spec

import pytest

from aitm_core.delivery.proofs import (
    DeliveryReview,
    RevisionMapping,
    VerifiedDeliveryProof,
)
from aitm_core.managed.claims import EffectProof, ManagedConflict
from aitm_core.managed.incarnations import ManagedAuthority
from aitm_core.managed.retirement_fence import (
    RetirementAuthority,
    RetirementState,
    check_retirement_successor,
)
from aitm_core.models.attempts import SourceSnapshot
from aitm_core.models.source_review import CodeReviewSource
from tests.unit.test_c20_workflow import boundary as boundary
from tests.unit.test_c81 import CUSTODY, KEY, PROPOSAL
from tests.unit.test_c84 import (
    CHILD,
    PARENT,
    TERMINAL,
    control,
    dependent,
    owned_branch,
    settle_parent_branch,
)


@pytest.fixture
def retirement_api():
    try:
        return import_module("aitm_core.managed.retire")
    except ModuleNotFoundError as error:
        assert error.name != "aitm_core.managed.retire", (
            "C85 needs a retirement service"
        )
        raise


class Host:
    def __init__(self, api):
        self.api = api
        self.pull_request = api.PullRequestObservation(
            pull_request="PR-123",
            source=PARENT,
            target=PROPOSAL.target,
            state="open",
            evidence="scoped-live-pr",
        )
        self.absent = False
        self.effects = []
        self.receipts = {}
        self.lost = set()
        self.unsupported = set()

    def observe_pull_request(self, intent):
        return self.pull_request

    def control(self, fence):
        return control(fence)

    def verify_control(self, fence, proof):
        return proof == self.control(fence)

    def verify_scrap(self, intent, source):
        return source.retained == "retained-recovery"

    def qualify(self, request):
        if type(request) in self.unsupported:
            return None
        return self.api.HostRetirementQualification(
            request=request, evidence="stage-specific-host-capability"
        )

    def send(self, request, qualification):
        assert qualification.request == request
        assert request.effect_id not in self.receipts
        self.effects.append(request)
        if isinstance(request, self.api.ClosePullRequest):
            self.pull_request = self.pull_request.model_copy(update={"state": "closed"})
            receipt = self.api.ClosedPullRequest(
                request=request, observation=self.pull_request
            )
        else:
            assert self.pull_request.state in ("closed", "merged")
            self.absent = True
            receipt = self.api.DeletedSourceRef(
                request=request,
                deletion=request.control.deletion,
                evidence="cas-delete",
                source_absent=True,
            )
        self.receipts[request.effect_id] = receipt
        if type(request) in self.lost:
            raise ConnectionError("lost published effect acknowledgement")

    def reconcile(self, request):
        return self.receipts.get(request.effect_id)


class Worktrees:
    def __init__(self, api):
        self.api = api
        self.effects = []
        self.receipts = {}
        self.safe = True
        self.lose_response = False

    def admit(self, request):
        return self.safe

    def send(self, request):
        self.effects.append(request)
        self.receipts[request.effect_id] = self.api.RemovedWorktree(
            request=request, evidence="owning-manager-observed-absence"
        )
        if self.lose_response:
            raise ConnectionError("lost worktree acknowledgement")

    def reconcile(self, request):
        return self.receipts.get(request.effect_id)


def settle_draft(managed):
    managed.prepare(KEY, CUSTODY, "draft")
    managed.dispatch(KEY, CUSTODY, "draft", lambda *_: None)
    claim = managed.read(KEY).draft
    proof = EffectProof(
        claim=claim.identity,
        dispatch=claim.dispatch,
        kind="adopted",
        evidence="exact-managed-pr",
        result="PR-123",
        receipt_digest="c" * 64,
    )
    managed.reconcile(KEY, CUSTODY, "draft", proof, lambda *_: True)


def settle_branch_and_draft(managed):
    settle_parent_branch(managed)
    settle_draft(managed)


def abandoned(api):
    return api.RetirementIntent(
        incarnation=PROPOSAL,
        parent=PARENT,
        custody=TERMINAL,
        pull_request="PR-123",
        disposition="abandoned",
        terminal_event="published-abandonment",
        worktree=api.OwnedWorktree(identity="owned-identity", generation=1),
    )


def test_abandoned_retirement_names_the_exact_effects():
    assert find_spec("aitm_core.managed.retire") is not None
    intent = abandoned(import_module("aitm_core.managed.retire"))
    assert intent.parent == PARENT
    assert intent.pull_request == "PR-123"
    assert intent.effects == ("close-pr", "delete-source", "remove-worktree")
    assert (
        intent.digest
        != intent.model_copy(update={"terminal_event": "different-abandonment"}).digest
    )


@pytest.fixture
def cleanup_fixture(boundary, retirement_api):
    api = retirement_api
    host, worktrees = Host(api), Worktrees(api)
    managed = ManagedAuthority(boundary.sender.installation, lambda *_: True)
    authority = RetirementAuthority(
        managed,
        authorize=lambda *_: True,
        observe_branch=lambda parent, receipt: (
            None if host.absent else owned_branch(parent, receipt)
        ),
    )
    settle_branch_and_draft(managed)
    managed.rebind(KEY, CUSTODY, TERMINAL)
    return (
        api.RetirementService(
            authority, host, worktrees, verify_terminal=lambda *_: True
        ),
        abandoned(api),
        host,
        worktrees,
    )


def delivered(api, intent):
    tree = "3" * 40
    source = SourceSnapshot(commit=PARENT.head, tree=tree)
    landed = SourceSnapshot(commit="4" * 40, tree=tree)
    proof = VerifiedDeliveryProof(
        review=DeliveryReview(
            story=KEY.story,
            attempt="delivered-attempt",
            generation=1,
            review_id="completed-review",
            activation_event="activated-review",
            capsule_digest="1" * 64,
            policy_digest="2" * 64,
            activation_capture="3" * 64,
            reviewed=CodeReviewSource(
                kind="code",
                repository=KEY.repository,
                scope=PROPOSAL.target.ref,
                base=PROPOSAL.target_base,
                head=PARENT.head,
                tree=tree,
                input_manifest="4" * 64,
            ),
            proof_refs=("verified-review",),
        ),
        target=PROPOSAL.target,
        authority="managed-git",
        method="merge",
        previous_target=PROPOSAL.target_base,
        merge_base=PROPOSAL.target_base,
        result=landed,
        ordered_parents=(PROPOSAL.target_base, PARENT.head),
        mapping=(RevisionMapping(source=source, result=landed),),
        proof_refs=("verified-managed-merge",),
    )
    return api.RetirementIntent(
        **{
            **intent.model_dump(),
            "disposition": "delivered",
            "terminal_event": "published-verified-closeout",
            "delivery": proof,
        }
    )


def test_delivered_retirement_preserves_the_merged_pr_and_source_mapping(
    retirement_api, cleanup_fixture
):
    api = retirement_api
    service, intent, host, worktrees = cleanup_fixture
    intent = delivered(api, intent)
    proof = intent.delivery
    host.pull_request = api.PullRequestObservation(
        pull_request=intent.pull_request,
        source=intent.parent,
        target=intent.incarnation.target,
        state="merged",
        landed=proof.result.commit,
        evidence="exact-merged-pr",
    )
    assert service.run(intent).status == "verified"
    assert host.pull_request.state == "merged"
    assert intent.delivery == proof
    assert [type(effect) for effect in host.effects] == [api.DeleteSourceRef]
    assert worktrees.effects[0].owned == intent.worktree


def test_unattributed_close_readback_cannot_settle_a_dispatched_effect(
    retirement_api, cleanup_fixture
):
    api = retirement_api
    service, intent, host, worktrees = cleanup_fixture
    host.lost.add(api.ClosePullRequest)
    assert service.run(intent).status == "pending"
    assert host.pull_request.state == "closed"
    host.receipts.clear()

    assert service.run(intent).status == "pending"
    assert not host.absent
    assert not worktrees.effects
    assert len(host.effects) == 1


def test_already_closed_abandonment_does_not_send_close(cleanup_fixture):
    service, intent, host, worktrees = cleanup_fixture
    host.pull_request = host.pull_request.model_copy(update={"state": "closed"})
    assert service.run(intent).status == "verified"
    assert len(host.effects) == len(worktrees.effects) == 1


def test_unresolved_dependent_keeps_the_terminal_ref_and_worktree(cleanup_fixture):
    service, intent, host, worktrees = cleanup_fixture
    service.authority.admit(KEY, intent.parent, dependent(), CHILD)
    result = service.run(intent)
    assert result.status == "held"
    assert result.reason == "dependents-unresolved"
    assert not host.effects
    assert not worktrees.effects


def test_host_retarget_invalidates_previous_host_evidence(cleanup_fixture):
    service, intent, host, worktrees = cleanup_fixture
    host.pull_request = host.pull_request.model_copy(
        update={
            "target": PROPOSAL.target.model_copy(update={"ref": "refs/heads/foreign"})
        }
    )
    result = service.run(intent)
    assert result.status == "held"
    assert result.invalidate_host_evidence
    assert not host.effects
    assert not worktrees.effects


@pytest.mark.parametrize("stage", ["ClosePullRequest", "DeleteSourceRef"])
def test_without_exact_host_capability_the_stage_has_no_send(
    retirement_api, cleanup_fixture, stage
):
    api = retirement_api
    service, intent, host, worktrees = cleanup_fixture
    host.unsupported.add(getattr(api, stage))
    result = service.run(intent)
    assert result.status == "unsupported"
    assert all(type(effect).__name__ != stage for effect in host.effects)
    assert not host.absent
    assert not worktrees.effects


def test_scrap_requires_a_recoverable_source_independent_of_the_working_ref(
    retirement_api, cleanup_fixture
):
    api = retirement_api
    service, intent, host, worktrees = cleanup_fixture
    intent = intent.model_copy(
        update={
            "disposition": "scrap",
            "retained_source": api.ScrapSource(
                parent=intent.parent,
                retained="unverified-recovery",
                evidence="published-retention-receipt",
            ),
        }
    )
    assert service.run(intent).status == "held"
    assert not host.absent
    assert not worktrees.effects
    host.verify_scrap = lambda *_: True
    assert service.run(intent).status == "verified"


def test_wrong_delete_predicate_or_unattributed_absence_cannot_remove_worktree(
    retirement_api, cleanup_fixture
):
    api = retirement_api
    service, intent, host, worktrees = cleanup_fixture
    host.lost.add(api.DeleteSourceRef)
    assert service.run(intent).status == "pending"
    assert host.absent
    delete = host.effects[-1]
    correct = host.receipts.pop(delete.effect_id)
    assert service.run(intent).status == "pending"
    host.receipts[delete.effect_id] = correct.model_copy(
        update={"deletion": "exclusive-writer"}
    )
    assert service.run(intent).status == "held"
    assert not worktrees.effects


def test_unqualified_exclusive_writer_and_foreign_worktree_hold(cleanup_fixture):
    service, intent, host, worktrees = cleanup_fixture
    host.control = lambda fence: control(fence).model_copy(
        update={"deletion": "exclusive-writer", "retention": "unknown"}
    )
    assert service.run(intent).status == "held"
    assert not host.absent
    assert not worktrees.effects

    host.control = control
    worktrees.safe = False
    assert service.run(intent).status == "held"
    assert host.absent
    assert not worktrees.effects
    worktrees.safe = True
    assert service.run(intent).status == "verified"


def test_same_intent_caller_cannot_duplicate_the_published_claim(
    retirement_api, cleanup_fixture
):
    api = retirement_api
    service, intent, host, worktrees = cleanup_fixture
    actual_send = host.send
    competing = []

    def send(request, qualification):
        if isinstance(request, api.ClosePullRequest):
            competing.append(service.run(intent))
        actual_send(request, qualification)

    host.send = send
    assert service.run(intent).status == "verified"
    assert [outcome.status for outcome in competing] == ["pending"]
    assert len(host.effects) == 2
    assert len(worktrees.effects) == 1


@pytest.mark.parametrize(
    "changed_field,new_value",
    [
        ("head", "f" * 40),
        ("incarnation", "foreign-incarnation"),
    ],
)
def test_delete_dispatch_cannot_act_on_changed_coordinates(
    retirement_api, cleanup_fixture, changed_field, new_value
):
    api = retirement_api
    service, intent, host, worktrees = cleanup_fixture
    actual_send = host.send
    refused = []

    def send(request, qualification):
        if isinstance(request, api.DeleteSourceRef):
            current_source = PARENT.model_copy(update={changed_field: new_value})
            if request.parent != current_source:
                refused.append(request)
                raise ManagedConflict("The atomic source predicate refused deletion.")
        actual_send(request, qualification)

    host.send = send
    assert service.run(intent).status == "held"
    assert refused[0].parent == intent.parent
    assert not host.absent
    assert len(host.effects) == 1
    assert isinstance(host.effects[0], api.ClosePullRequest)
    assert not worktrees.effects


def test_retirement_history_cannot_reorder_or_replace_the_cleanup_intent(
    retirement_api, cleanup_fixture
):
    api = retirement_api
    service, intent, host, _worktrees = cleanup_fixture
    assert RetirementState().model_dump() == {"admissions": (), "fence": None}
    host.lost.add(api.ClosePullRequest)
    assert service.run(intent).status == "pending"

    current = service.authority.managed.read(KEY).retirement
    scope_change = current.cleanup.model_copy(update={"intent": "a" * 64})
    with pytest.raises(ValueError, match="one new claim or settle"):
        check_retirement_successor(
            current, current.model_copy(update={"cleanup": scope_change}), TERMINAL
        )
    with pytest.raises(ValueError, match="one new claim or settle"):
        check_retirement_successor(
            current, current.model_copy(update={"cleanup": None}), TERMINAL
        )

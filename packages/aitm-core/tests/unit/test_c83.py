"""C83 provisions an exact branch and draft with independently recoverable effects."""

from dataclasses import replace
from hashlib import sha256
from json import dumps, loads

import pytest

from aitm_core.managed.incarnations import Incarnation, ManagedAuthority, ResourceKey
from aitm_core.managed.provision import (
    ProvisioningService,
    ProvisionQualification,
    ProvisionReadback,
    ProvisionRequest,
)
from aitm_core.models.operations import ReadExpectation, story_event_path
from tests.unit.test_c20_workflow import boundary as boundary
from tests.unit.test_c81 import CUSTODY, SESSION
from tests.unit.test_c82 import (
    PATH,
    SOURCE,
    STORY,
    TARGET,
    TIP,
    observation,
    seed,
)

DEFAULT = Incarnation(
    key=ResourceKey(story=STORY, repository=SOURCE.repository, role="working"),
    operation="pickup",
    identity="stable-incarnation",
    source=SOURCE,
    target=TARGET,
    source_head=TIP,
    target_base=TIP,
)


class Host:
    def __init__(self):
        self.initial = None
        self.mode = "same-base"
        self.qualification_evidence = "fixture-capability"
        self.lost = set()
        self.transmissions = []
        self.observed = {}
        self.draft_ids = None

    def qualify(self, incarnation, policy):
        return ProvisionQualification(
            repository=incarnation.key.repository,
            mode=self.mode,
            policy=policy,
            evidence=(self.qualification_evidence,),
        )

    def observe_target(self, incarnation):
        return observation(incarnation.target, commit=incarnation.target_base)

    def send(self, incarnation, claim):
        assert claim.state == "sent"
        self.transmissions.append((claim.effect, claim.dispatch))
        self.observed[incarnation.key, claim.effect] = ProvisionReadback(
            effect=claim.effect,
            incarnation=incarnation,
            claim=claim.identity,
            dispatch=claim.dispatch,
            protected=True,
            drafts=(
                (() if claim.effect != "draft" else (f"pr-{incarnation.key.story}",))
                if self.draft_ids is None
                else (self.draft_ids if claim.effect == "draft" else ())
            ),
            draft=claim.effect == "draft",
            evidence=f"fixture:{claim.effect}",
        )
        if claim.effect in self.lost:
            self.lost.remove(claim.effect)
            raise ConnectionError("lost acknowledgement")

    def send_branch(self, incarnation, claim):
        assert claim.effect == "branch"
        self.send(incarnation, claim)

    def send_draft(self, incarnation, claim, branch):
        assert claim.effect == "draft" and branch.incarnation == incarnation
        current = self.observed.get((incarnation.key, "branch"))
        if current is None or (
            current.claim,
            current.dispatch,
            current.incarnation,
        ) != (branch.claim, branch.dispatch, branch.incarnation):
            raise ConnectionError("the attributed branch changed at draft send")
        self.send(incarnation, claim)

    def observe(self, incarnation, claim):
        return self.observed.get((incarnation.key, claim.effect))


@pytest.fixture
def scope(boundary):
    seed(boundary, TARGET)
    host = Host()

    def service(identity, authorize=lambda *_: True, retirement=None):
        authority = ManagedAuthority(identity.installation, lambda *_: True)
        return ProvisioningService(authority, host, authorize, retirement=retirement)

    return host, service(boundary.sender), lambda: service(boundary.cold())


def test_independent_lost_acknowledgements_recover_with_no_redispatch(scope):
    host, provision, cold = scope
    host.lost = {"branch", "draft"}
    request = ProvisionRequest(DEFAULT, CUSTODY)
    first = provision.provision(request)
    assert first.status == "pending"
    assert [stage for stage, _ in host.transmissions] == ["branch"]
    assert cold().managed.read(DEFAULT.key).draft is None

    second = cold().provision(request)
    assert second.status == "pending"
    assert [stage for stage, _ in host.transmissions] == ["branch", "draft"]
    assert cold().managed.read(DEFAULT.key).branch.state == "settled"

    verified = cold().provision(request)
    assert verified.status == "verified", verified.reason
    assert verified.pull_request == "pr-235"
    assert verified.branch.effect == "branch" and verified.draft.effect == "draft"
    assert cold().provision(request) == verified
    assert [stage for stage, _ in host.transmissions] == ["branch", "draft"]


@pytest.mark.parametrize("drafts", [(), ("pr-1", "pr-2")])
def test_draft_set_must_have_exactly_one_owned_draft(scope, drafts):
    host, provision, cold = scope
    host.draft_ids = drafts
    request = ProvisionRequest(DEFAULT, CUSTODY)
    result = provision.provision(request)
    assert result.status == "pending"
    assert result.pull_request is None
    assert cold().managed.read(DEFAULT.key).draft.state == "sent"
    assert [stage for stage, _ in host.transmissions] == ["branch", "draft"]
    assert cold().provision(request).status == "pending"
    assert len(host.transmissions) == 2


def test_missing_parent_or_undeclared_target_never_defaults(scope):
    host, provision, _ = scope
    parent_target = TARGET.model_copy(update={"ref": "refs/heads/other"})
    mismatch = DEFAULT.model_copy(update={"target": parent_target})
    parent_claim = DEFAULT.model_copy(update={"target_incarnation": "absent-parent"})
    assert provision.provision(ProvisionRequest(mismatch, CUSTODY)).status == "refused"
    assert (
        provision.provision(ProvisionRequest(parent_claim, CUSTODY)).status == "pending"
    )
    assert not host.transmissions


def test_ahead_route_must_be_authorized_in_the_initial_request(scope):
    host, provision, _ = scope
    host.mode = "ahead-only"
    proposal = DEFAULT.model_copy(update={"source_head": "b" * 40})
    assert provision.provision(ProvisionRequest(proposal, CUSTODY)).status == "refused"
    assert provision.managed.read(DEFAULT.key) is None
    assert not host.transmissions


@pytest.mark.parametrize("alter", ["parent", "merge", "tree", None])
def test_bootstrap_publishes_only_a_qualified_same_tree_sole_parent(
    scope, monkeypatch, alter
):
    host, provision, cold = scope
    host.mode = "ahead-only"
    bootstrap = "b" * 40
    repo = provision.managed.repo
    parents = {
        "parent": ("c" * 40,),
        "merge": (TIP, "c" * 40),
    }.get(alter, (TIP,))
    read_parents = repo.commit_header_parents
    read_tree = repo.commit_tree_oid
    monkeypatch.setattr(
        repo,
        "commit_header_parents",
        lambda oid: parents if oid == bootstrap else read_parents(oid),
    )
    monkeypatch.setattr(
        repo,
        "commit_tree_oid",
        lambda oid: (
            ("1" * 40 if oid == TIP or alter != "tree" else "2" * 40)
            if oid in (TIP, bootstrap)
            else read_tree(oid)
        ),
    )
    proposal = DEFAULT.model_copy(update={"source_head": bootstrap})
    request = ProvisionRequest(proposal, CUSTODY, bootstrap=bootstrap)
    original = host.send

    def send(incarnation, claim):
        current = cold().managed._view()
        paths = cold().managed.repo.scoped_tree_path_names(
            current.snapshot.tree,
            PATH.removesuffix("events.jsonl") + "evidence/provisioning",
        )
        (intent_path,) = (path for path in paths if "/intent-" in path)
        intent = loads(
            cold().managed.repo.read_blobs(current.snapshot.tree, (intent_path,))[
                intent_path
            ]
        )
        assert intent["bootstrap"] == {
            "commit": bootstrap,
            "parent": TIP,
            "unchanged_tree": "1" * 40,
            "principal": CUSTODY.principal,
            "purpose": "provisioning",
        }
        original(incarnation, claim)

    host.send = send
    result = provision.provision(request)
    if alter is not None:
        assert result.status == "refused"
        assert not host.transmissions
    else:
        assert result.status == "verified", result.reason
        assert result.bootstrap.commit == bootstrap
        assert len(result.evidence) == 3
        assert all("ci" not in evidence for evidence in result.evidence)


def seed_parent_delivery(boundary, *, substitute=False):
    from aitm_core.decomposition import prepare_decomposition, prepare_plan_entry
    from aitm_core.events import core_reducers, fold
    from aitm_core.graduation import GraduatedRecord, graduation_path
    from aitm_core.providers.backlog import GraduationIntent, IssueRef
    from aitm_core.services import backend, preflight_policy
    from tests.integration.test_c29 import epic_fixture
    from tests.unit.test_c72 import ENTRIES

    installation = boundary.sender.installation
    repo = installation.repository
    policy = preflight_policy(installation).policy.source.digest
    files, _, _ = epic_fixture(
        policy,
        entries=ENTRIES,
        aggregation={"integration_owner": "first", "upstream": TARGET.model_dump()},
    )
    child_target = TARGET if substitute else SOURCE
    for number, target in ((17, TARGET), (18, child_target)):
        path = story_event_path(number)
        record = loads(files[path])
        record["data"]["delivery_target"] = target.model_dump()
        files[path] = dumps(record).encode() + b"\n"
    repo.shared = repo.create_commit(repo.shared, files, "numbered aggregate")
    repo.observe_shared()
    state = fold(files[story_event_path(16)].splitlines(keepends=True), core_reducers())
    plan = state.domains["lifecycle"].accepted_documents["plan"]
    frozen = prepare_decomposition(
        backend(repo, installation.store),
        repo.shared,
        16,
        plan.canonical_digest,
        policy,
    )
    issues = {}
    for issue, key, target in ((17, "first", TARGET), (18, "second", child_target)):
        entry = prepare_plan_entry(frozen, key)
        record = GraduatedRecord(
            intent=GraduationIntent(
                operation_id=f"issued-{issue}",
                issuer=installation.issuer,
                shared=False,
                source=entry,
                parent=16,
                delivery_target=target,
            ),
            issue=IssueRef(issuer=installation.issuer, number=issue),
            operation=f"issued-{issue}",
            workflow_digest=policy,
        )
        issues[graduation_path(entry)] = record.model_dump_json().encode()
    repo.shared = repo.create_commit(repo.shared, issues, "issued children")
    repo.observe_shared()


def managed_parent_and_child(boundary):
    from aitm_core.managed.retirement_fence import RetirementAuthority
    from tests.unit.test_c84 import owned_branch

    seed_parent_delivery(boundary)
    parent_resource = DEFAULT.model_copy(
        update={"key": DEFAULT.key.model_copy(update={"story": 17})}
    )
    child = DEFAULT.model_copy(
        update={
            "key": DEFAULT.key.model_copy(update={"story": 18}),
            "identity": "child-resource",
            "operation": "child-pickup",
            "source": SOURCE.model_copy(update={"ref": "refs/heads/child"}),
            "target": SOURCE,
            "target_incarnation": parent_resource.identity,
        }
    )
    host = Host()

    def service_for(identity):
        managed = ManagedAuthority(identity.installation, lambda *_: True)
        retirement = RetirementAuthority(managed, lambda *_: True, owned_branch)
        return ProvisioningService(
            managed, host, lambda *_: True, retirement=retirement
        )

    parent = ProvisionRequest(parent_resource, CUSTODY)
    candidate = ProvisionRequest(child, CUSTODY, parent_key=parent_resource.key)
    return host, service_for, parent, candidate


def test_managed_child_waits_for_parent_draft_then_uses_ordered_admission(boundary):
    host, service_for, parent, candidate = managed_parent_and_child(boundary)
    service = service_for(boundary.sender)
    managed = service.managed
    parent_resource, child = parent.incarnation, candidate.incarnation

    host.lost = {"draft"}
    assert service.provision(parent).status == "pending"
    assert service.provision(candidate).status == "pending"
    assert not managed.read(parent_resource.key).retirement.admissions
    assert service.provision(parent).status == "verified"
    result = service.provision(candidate)
    assert result.status == "verified", result.reason
    parent_slot = managed.read(parent_resource.key)
    (admission,) = parent_slot.retirement.admissions
    proof_reads = {read.path: read.digest for read in result.reads}
    parent_successor = parent_slot.model_copy(
        update={"revision": parent_slot.revision + 1}
    ).path
    assert proof_reads[parent_slot.path] is not None
    assert parent_successor in proof_reads and proof_reads[parent_successor] is None
    assert admission.dependent.operation == child.operation
    assert (admission.parent.source, admission.parent.incarnation) == (
        SOURCE,
        DEFAULT.identity,
    )
    # The newer local custody must reconcile the existing parent admission.
    managed.rebind(child.key, CUSTODY, SESSION)
    held = service.provision(
        ProvisionRequest(child, SESSION, parent_key=parent_resource.key)
    )
    assert held.status == "pending"
    assert managed.read(parent_resource.key).retirement.admissions == (admission,)
    assert len(host.transmissions) == 4


def test_declared_default_target_does_not_bypass_branch_backed_parent(boundary):
    seed_parent_delivery(boundary, substitute=True)
    child = DEFAULT.model_copy(
        update={"key": DEFAULT.key.model_copy(update={"story": 18})}
    )
    host = Host()
    managed = ManagedAuthority(boundary.sender.installation, lambda *_: True)
    result = ProvisioningService(managed, host, lambda *_: True).provision(
        ProvisionRequest(child, CUSTODY)
    )
    assert result.status == "pending" and "integration resource" in result.reason
    assert managed.read(child.key) is None
    assert not host.transmissions


def test_drift_after_branch_send_holds_draft_but_retains_branch_evidence(scope):
    host, provision, cold = scope
    path = ".aitm/ideas/2026-12/provisioning-input.md"
    req = ProvisionRequest(
        DEFAULT, CUSTODY, preconditions=(ReadExpectation(path=path, digest=None),)
    )
    repo = provision.managed.repo
    original = host.send

    def send(incarnation, claim):
        original(incarnation, claim)
        before = repo.observe_shared()[1]
        repo.shared = repo.create_commit(before, {path: b"changed"}, "Drifted input")
        repo.observe_shared()

    host.send = send
    result = provision.provision(req)
    assert result.status == "pending" and result.branch is not None
    latest = cold().managed.read(DEFAULT.key)
    assert latest.branch.state == "settled" and latest.draft.state == "prepared"
    assert len(host.transmissions) == 1


def test_fresh_evidence_labels_preserve_exact_published_receipts(scope):
    host, service, cold = scope
    request = ProvisionRequest(DEFAULT, CUSTODY)
    first = service.provision(request)
    assert first.status == "verified"
    host.qualification_evidence = "fresh-qualification"
    host.observed = {
        key: record.model_copy(update={"evidence": "fresh-observation"})
        for key, record in host.observed.items()
    }
    assert cold().provision(request) == first
    assert len(host.transmissions) == 2


def test_rebind_before_any_send_reuses_current_qualified_intent(scope, monkeypatch):
    host, service, cold = scope
    monkeypatch.setattr(service.managed, "dispatch", lambda *args, **kwargs: None)
    initial = ProvisionRequest(DEFAULT, CUSTODY)
    assert service.provision(initial).status == "pending"
    assert not host.transmissions
    current = cold()
    current.managed.rebind(DEFAULT.key, CUSTODY, SESSION)
    host.qualification_evidence = "current-session-qualification"
    result = current.provision(ProvisionRequest(DEFAULT, SESSION))
    assert result.status == "verified", result.reason
    assert len(host.transmissions) == 2


def test_semantically_equivalent_modified_receipt_bytes_still_hold(scope):
    host, service, cold = scope
    request = ProvisionRequest(DEFAULT, CUSTODY)
    verified = service.provision(request)
    assert verified.status == "verified"
    repo = service.managed.repo
    before = repo.observe_shared()[1]
    repo.shared = repo.create_commit(
        before,
        {verified.draft.path: verified.draft.content + b"\n"},
        "changed proof bytes",
    )
    repo.observe_shared()
    result = cold().provision(request)
    assert result.status == "pending" and result.pull_request is None
    assert len(host.transmissions) == 2


def test_c97_adapter_consumes_retained_backfilled_scope_only(boundary, monkeypatch):
    from aitm_core.machine.preparation import (
        BINDING_PREPARATION,
        PreparationAction,
        PreparationIntent,
        PreparationScope,
    )
    from aitm_core.managed.provision import preparation_adapter
    from aitm_core.models.attempts import SourceSnapshot
    from aitm_core.models.events import EventActor
    from aitm_core.models.lifecycle import WorkflowObservation
    from aitm_core.models.operations import (
        AuthorityOrigin,
        OperationOwner,
        WriteAuthorization,
    )
    from aitm_core.services import ServicePorts, backend, mutate
    from tests.unit.test_c82 import request as backfill_request
    from tests.unit.test_c82 import run

    repo = seed(boundary)
    installation = boundary.sender.installation
    assert (
        run(installation, backfill_request(), observed=observation()).local.value
        == "completed"
    )
    managed = ManagedAuthority(installation, lambda *_: True)
    host = Host()
    service = ProvisioningService(managed, host, lambda *_: True)
    view = managed._view()
    history = repo.read_blobs(view.snapshot.tree, (PATH,))[PATH]
    tree = "a" * 40
    real_tree = repo.commit_tree_oid
    monkeypatch.setattr(
        repo, "commit_tree_oid", lambda oid: tree if oid == TIP else real_tree(oid)
    )
    owner = OperationOwner(
        actor=EventActor(kind="tool", session="current"), binding="lease", generation=1
    )
    intent = PreparationIntent(
        scope=PreparationScope(
            store=view.snapshot.store,
            story=STORY,
            owner=owner,
            policy=view.policy,
            workflow=WorkflowObservation.model_validate(
                loads(history.splitlines()[0])["data"]["initial_state"]
            ),
            destination="dev",
            operation="core.attempt.begin-or-resume",
            source=SourceSnapshot(commit=TIP, tree=tree),
            target=TARGET,
            branch=SOURCE.ref,
            attempt="candidate-attempt",
            plan_generation=1,
            mode="enforce",
        ),
        actions=(PreparationAction(identifier=BINDING_PREPARATION.id, version=1),),
        reads=(ReadExpectation(path=PATH, digest=sha256(history).hexdigest()),),
    )
    adapter = preparation_adapter(
        service, lambda _scope: ProvisionRequest(DEFAULT, CUSTODY)
    )
    assert adapter(intent) is None
    assert not host.transmissions

    operation = intent.operation()
    ports = ServicePorts(
        write_authorization=lambda who, change: WriteAuthorization(
            allowed=who == owner and change == operation.change,
            origin=AuthorityOrigin.REGISTERED,
        )
    )
    published = mutate(installation, operation, view.snapshot, ports=ports).command
    assert published.publication.value == "verified"
    proof = adapter(intent)
    assert proof.intent_digest == intent.digest
    assert len(proof.evidence) == 3
    pins = {read.path: read.digest for read in proof.reads}
    own = managed.read(DEFAULT.key)
    successor = own.model_copy(update={"revision": own.revision + 1}).path
    assert pins[own.path] is not None
    assert successor in pins and pins[successor] is None
    artifacts = repo.read_blobs(repo.tip().tree, proof.evidence)
    for path, content in artifacts.items():
        assert pins[path] == sha256(content).hexdigest()
    assert repo.read_blobs(repo.tip().tree, (PATH,))[PATH] == history
    store = backend(repo, installation.store)
    assert proof.is_current(store, managed._view().snapshot)
    managed.rebind(DEFAULT.key, CUSTODY, SESSION)
    changed = managed._view().snapshot
    assert intent.is_retained(store, changed)
    assert not proof.is_current(store, changed)
    assert len(host.transmissions) == 2


def test_preconditions_are_in_the_exact_dispatch_transaction(scope, monkeypatch):
    host, service, cold = scope
    path = ".aitm/ideas/2026-12/qualified-owner.md"
    request = ProvisionRequest(
        DEFAULT, CUSTODY, preconditions=(ReadExpectation(path=path, digest=None),)
    )
    original = service.managed.dispatch
    repo = service.managed.repo

    def race(*args, **kwargs):
        before = repo.observe_shared()[1]
        repo.shared = repo.create_commit(
            before, {path: b"superseded"}, "change precondition"
        )
        repo.observe_shared()
        return original(*args, **kwargs)

    monkeypatch.setattr(service.managed, "dispatch", race)
    result = service.provision(request)
    assert result.status == "pending"
    assert not host.transmissions
    assert cold().managed.read(DEFAULT.key).branch.state == "prepared"


def test_absent_literal_ref_never_substitutes_for_confirmed_target(scope):
    host, service, _ = scope
    host.observe_target = lambda resource: observation(resource.target, commit=None)
    result = service.provision(ProvisionRequest(DEFAULT, CUSTODY))
    assert result.status == "pending"
    assert service.managed.read(DEFAULT.key) is None
    assert not host.transmissions


def test_same_ref_and_head_lookalike_at_draft_send_cannot_create_a_draft(scope):
    host, service, cold = scope
    original = host.send_draft

    def race(incarnation, claim, branch):
        key = (incarnation.key, "branch")
        host.observed[key] = host.observed[key].model_copy(
            update={"dispatch": "unrelated-same-ref-and-head"}
        )
        original(incarnation, claim, branch)

    host.send_draft = race
    request = ProvisionRequest(DEFAULT, CUSTODY)
    result = service.provision(request)
    assert result.status == "pending" and result.branch is not None
    assert len(host.transmissions) == 1
    assert cold().managed.read(DEFAULT.key).draft.state == "sent"
    assert cold().provision(request).status == "pending"
    assert len(host.transmissions) == 1


def test_competing_child_proposals_leave_only_winner_admitted_and_sent(
    boundary, monkeypatch
):
    host, service_for, parent, candidate = managed_parent_and_child(boundary)
    loser = service_for(boundary.sender)
    winner = service_for(boundary.observer)
    assert winner.provision(parent).status == "verified"
    child = candidate.incarnation
    losing = replace(
        candidate,
        incarnation=child.model_copy(
            update={"identity": "losing-incarnation", "operation": "losing-pickup"}
        ),
    )
    sends = []
    send = host.send

    def record_send(incarnation, claim):
        sends.append((incarnation.identity, claim.effect))
        return send(incarnation, claim)

    host.send = record_send
    original = loser.managed.reserve
    won = []

    def compete(incarnation, custody):
        # The second clone wins after the first has validated its scope.
        won.append(winner.provision(candidate))
        return original(incarnation, custody)

    monkeypatch.setattr(loser.managed, "reserve", compete)
    result = loser.provision(losing)
    assert result.status == "pending"
    (winning_result,) = won
    assert winning_result.status == "verified", winning_result.reason
    parent_record = winner.managed.read(parent.incarnation.key)
    assert winner.managed.read(child.key).incarnation == child
    assert [
        admission.dependent.operation
        for admission in parent_record.retirement.admissions
    ] == [child.operation]
    assert sends == [(child.identity, "branch"), (child.identity, "draft")]


def test_rebind_between_child_reservation_and_parent_admission_fences_stale_scope(
    boundary, monkeypatch
):
    host, service_for, parent, child = managed_parent_and_child(boundary)
    service = service_for(boundary.sender)
    other = service_for(boundary.observer)
    assert service.provision(parent).status == "verified"
    sends_before = len(host.transmissions)
    original_admit = service.retirement.admit

    def change_custody(*args, **kwargs):
        assert (
            other.managed.read(child.incarnation.key).incarnation == child.incarnation
        )
        other.managed.rebind(child.incarnation.key, CUSTODY, SESSION)
        return original_admit(*args, **kwargs)

    monkeypatch.setattr(service.retirement, "admit", change_custody)
    result = service.provision(child)
    assert result.status == "pending"
    assert other.managed.read(child.incarnation.key).custody == SESSION
    assert not other.managed.read(parent.incarnation.key).retirement.admissions
    assert len(host.transmissions) == sends_before


def test_unverified_child_reservation_publication_leaves_no_parent_admission(
    boundary, monkeypatch
):
    from aitm_core.managed.incarnations import _slot_root
    from aitm_core.store.publication import Publisher

    host, service_for, parent, child = managed_parent_and_child(boundary)
    service = service_for(boundary.sender)
    observer = service_for(boundary.observer)
    assert service.provision(parent).status == "verified"
    before = service.managed.read(parent.incarnation.key)
    slot = f"{_slot_root(child.incarnation.key)}/revision-1.json"
    push = Publisher._push

    def fail_at_reservation(publisher, candidate, expected):
        repo = publisher.repository
        tree = repo.read_tree(candidate).tree
        if repo is service.managed.repo and repo.read_blobs(tree, (slot,))[slot]:
            raise OSError("lost shared planning transport before reservation publish")
        return push(publisher, candidate, expected)

    monkeypatch.setattr(Publisher, "_push", fail_at_reservation)
    result = service.provision(child)
    assert result.status == "pending" and result.operation_id
    assert observer.managed.read(child.incarnation.key) is None
    assert observer.managed.read(parent.incarnation.key) == before
    assert len(host.transmissions) == 2


def test_policy_change_after_published_send_marker_leaves_no_host_send(
    scope, monkeypatch
):
    host, service, _ = scope
    managed = service.managed
    repo = managed.repo
    previous = managed._view().policy
    original = managed._advance
    published = []

    def drift(view, prior, **changes):
        result = original(view, prior, **changes)
        if changes.get("dispatch_effect") == "branch":
            assert result[1]
            published.append(result[0].branch)
            settings_path = ".aitm.toml"
            old = repo.read_blobs(repo.code.tree, (settings_path,))[settings_path]
            new = old.replace(b'mode = "enforce"', b'mode = "advisory"')
            assert new != old
            repo.code = repo.create_commit(
                repo.code, {settings_path: new}, "Changed policy"
            )
        return result

    monkeypatch.setattr(managed, "_advance", drift)
    result = service.provision(ProvisionRequest(DEFAULT, CUSTODY))
    assert managed._view().policy != previous
    assert len(published) == 1
    assert managed.read(DEFAULT.key).branch == published[0]
    assert managed.read(DEFAULT.key).draft is None
    assert result.status == "pending"
    assert not host.transmissions

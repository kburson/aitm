"""An integration owner's Plan action provisions resources without starting work."""

from hashlib import sha256
from json import dumps, loads

import pytest

from aitm_core.decomposition import prepare_decomposition, prepare_plan_entry
from aitm_core.events import core_reducers, fold
from aitm_core.graduation import GraduatedRecord, graduation_path
from aitm_core.managed.incarnations import ManagedAuthority
from aitm_core.managed.provision import ProvisioningService, ProvisionRequest
from aitm_core.managed.retirement_fence import RetirementAuthority
from aitm_core.models.operations import story_event_path
from aitm_core.providers.backlog import GraduationIntent, IssueRef
from aitm_core.services import backend, preflight_policy
from tests.integration.test_c28 import PROFILE
from tests.integration.test_c29 import append, epic_fixture
from tests.support.c07 import WORKFLOW
from tests.support.pickup import no_processes as no_processes
from tests.unit.test_c20_workflow import boundary as boundary
from tests.unit.test_c72 import ENTRIES
from tests.unit.test_c81 import CUSTODY, SESSION
from tests.unit.test_c82 import SOURCE, TARGET, TIP, graduation, observation
from tests.unit.test_c83 import DEFAULT, Host
from tests.unit.test_c84 import owned_branch

PARENT, CHILD, OWNER, OTHER = 16, 17, 18, 235
OWNER_PATH = story_event_path(OWNER)
CHILD_PATH = story_event_path(CHILD)
PARENT_PATH = story_event_path(PARENT)
FLOW = PROFILE.replace(
    b'label = "Prepare work"',
    b'label = "Prepare work"\naction = ["core.dev.prepare-integration-resource"]',
)
PARENT_RESOURCE = DEFAULT.model_copy(
    update={"key": DEFAULT.key.model_copy(update={"story": OWNER})}
)
CHILD_RESOURCE = DEFAULT.model_copy(
    update={
        "key": DEFAULT.key.model_copy(update={"story": CHILD}),
        "source": SOURCE.model_copy(update={"ref": "refs/heads/component"}),
        "target": SOURCE,
        "identity": "component-incarnation",
        "operation": "component-pickup",
        "target_incarnation": PARENT_RESOURCE.identity,
    }
)
NEXT_HEAD = "f" * 40


def aggregate_files(
    policy,
    *,
    owner_state="plan",
    external_blocker=False,
    component_target=SOURCE,
    workflow=FLOW,
):
    files, _, _ = epic_fixture(
        policy,
        entries=ENTRIES,
        aggregation={"integration_owner": "second", "upstream": TARGET.model_dump()},
    )
    blockers = [CHILD, OTHER] if external_blocker else [CHILD]
    for path, target, outward, inward in (
        (OWNER_PATH, TARGET, [], blockers),
        (CHILD_PATH, component_target, [OWNER], []),
    ):
        event = loads(files[path])
        event["data"]["delivery_target"] = target.model_dump()
        event["data"]["initial_state"].update(
            state_id=owner_state if path == OWNER_PATH else "plan",
            revision=sha256(workflow).hexdigest(),
        )
        relation = {"parent": PARENT, "children": [], "blocking": [], "blocked_by": []}
        files[path] = append(
            dumps(event).encode() + b"\n",
            "core.link.changed",
            {
                "before": relation,
                "after": relation | {"blocking": outward, "blocked_by": inward},
            },
        )
    if external_blocker:
        files[story_event_path(OTHER)] = graduation(TARGET)
    return files


def issued_files(installation, files, snapshot, policy):
    parent = fold(files[PARENT_PATH].splitlines(keepends=True), core_reducers())
    plan = parent.domains["lifecycle"].accepted_documents["plan"]
    frozen = prepare_decomposition(
        backend(installation.repository, installation.store),
        snapshot,
        PARENT,
        plan.canonical_digest,
        policy,
    )
    issued = {}
    for number, key in ((CHILD, "first"), (OWNER, "second")):
        source = prepare_plan_entry(frozen, key)
        target = TARGET if number == OWNER else SOURCE
        record = GraduatedRecord(
            intent=GraduationIntent(
                operation_id=f"issued-{number}",
                issuer=installation.issuer,
                shared=False,
                source=source,
                parent=PARENT,
                delivery_target=target,
            ),
            issue=IssueRef(issuer=installation.issuer, number=number),
            operation=f"issued-{number}",
            workflow_digest=sha256(FLOW).hexdigest(),
        )
        issued[graduation_path(source)] = record.model_dump_json().encode()
    return plan.canonical_digest, issued


def service(installation, host):
    managed = ManagedAuthority(installation, lambda *_: True)
    retirement = RetirementAuthority(managed, lambda *_: True, owned_branch)
    return ProvisioningService(managed, host, lambda *_: True, retirement=retirement)


def prepare(provisioning, plan, resource=PARENT_RESOURCE, *, custody=CUSTODY):
    from aitm_core.managed.integration_resource import (
        IntegrationResourceRequest,
        prepare_integration_resource,
    )

    return prepare_integration_resource(
        IntegrationResourceRequest(
            provisioning, ProvisionRequest(resource, custody), PARENT, plan
        )
    )


@pytest.fixture
def scope(boundary):
    def setup(*, workflow=FLOW, **options):
        installation = boundary.sender.installation
        repo = installation.repository
        repo.code = repo.create_commit(
            repo.code, {WORKFLOW: workflow}, "Configured Plan action"
        )
        policy = preflight_policy(installation).policy.source.digest
        files = aggregate_files(policy, workflow=workflow, **options)
        repo.shared = repo.create_commit(repo.shared, files, "Accepted aggregate plan")
        repo.observe_shared()
        plan, issued = issued_files(installation, files, repo.shared, policy)
        repo.shared = repo.create_commit(
            repo.shared, issued, "Published issued entries"
        )
        repo.observe_shared()
        host = Host()
        return (
            plan,
            files,
            host,
            service(installation, host),
            lambda: service(boundary.cold().installation, host),
        )

    return setup


def test_plan_owner_restarts_and_unlocks_current_head_for_exact_child(scope):
    plan, files, host, provision, cold = scope()
    host.lost = {"draft"}
    assert prepare(provision, plan).status == "pending"
    proposed_child = CHILD_RESOURCE.model_copy(
        update={"target_base": NEXT_HEAD, "source_head": NEXT_HEAD}
    )
    child_request = ProvisionRequest(
        proposed_child, CUSTODY, parent_key=PARENT_RESOURCE.key
    )
    assert cold().provision(child_request).status == "pending"
    assert cold().managed.read(CHILD_RESOURCE.key) is None

    ready = prepare(cold(), plan)
    assert ready.status == "verified", ready.reason
    assert ready.pull_request == "pr-18"
    assert prepare(cold(), plan) == ready
    assert [effect for effect, _ in host.transmissions] == ["branch", "draft"]

    def observe_target(incarnation):
        current = NEXT_HEAD if incarnation.target == SOURCE else TIP
        return observation(incarnation.target, commit=current)

    host.observe_target = observe_target
    child = cold().provision(child_request)
    assert child.status == "verified", child.reason
    parent = cold().managed.read(PARENT_RESOURCE.key)
    (hold,) = parent.retirement.admissions
    assert (
        hold.parent.head == NEXT_HEAD
        and hold.parent.incarnation == PARENT_RESOURCE.identity
    )
    assert parent.incarnation == PARENT_RESOURCE
    repo = provision.managed.repo
    histories = repo.read_blobs(repo.shared.tree, (OWNER_PATH, CHILD_PATH))
    assert all(histories[path] == files[path] for path in histories)
    state = fold(histories[OWNER_PATH].splitlines(keepends=True), core_reducers())
    assert state.domains["lifecycle"].workflow_state.state_id == "plan"
    assert "attempts" not in state.domains


@pytest.mark.parametrize(
    "defect",
    [
        "wrong-owner",
        "upstream",
        "unrelated",
        "unclassified",
        "wrong-state",
        "wrong-plan",
        "missing-parent",
        "foreign-resource",
        "wrong-custody",
        "session",
    ],
)
def test_resource_gate_rejects_unqualified_plan_routes(scope, defect):
    options = {}
    if defect == "unrelated":
        options["external_blocker"] = True
    if defect == "unclassified":
        options["component_target"] = TARGET
    if defect == "wrong-state":
        options["owner_state"] = "dev"
    plan, _, host, provision, _ = scope(**options)
    resource = PARENT_RESOURCE
    if defect == "wrong-owner":
        resource = CHILD_RESOURCE
    if defect == "upstream":
        resource = resource.model_copy(
            update={"target": SOURCE.model_copy(update={"ref": "refs/heads/other"})}
        )
    if defect == "wrong-plan":
        plan = "0" * 64
    if defect == "missing-parent":
        repo = provision.managed.repo
        repo.shared = repo.create_commit(
            repo.shared, {PARENT_PATH: None}, "Unavailable parent history"
        )
    if defect == "foreign-resource":
        provision.managed.reserve(
            PARENT_RESOURCE.model_copy(update={"identity": "another-reservation"}),
            CUSTODY,
        )
    custody = SESSION if defect == "session" else CUSTODY
    if defect == "wrong-custody":
        provision.managed.reserve(PARENT_RESOURCE, CUSTODY)
        custody = CUSTODY.model_copy(update={"principal": "foreign-service"})
    result = prepare(provision, plan, resource, custody=custody)
    expected = (
        "pending"
        if defect in {"unrelated", "unclassified", "missing-parent"}
        else "refused"
    )
    assert result.status == expected, result.reason
    assert not host.transmissions
    retained = provision.managed.read(resource.key)
    if defect == "foreign-resource":
        assert retained.incarnation.identity == "another-reservation"
        assert retained.branch is None and retained.draft is None
    elif defect == "wrong-custody":
        assert retained.custody == CUSTODY
        assert retained.branch is None and retained.draft is None
    else:
        assert retained is None


@pytest.mark.parametrize("drift", ["story", "workflow"])
def test_plan_drift_after_branch_send_prevents_draft(scope, drift):
    plan, files, host, provision, _ = scope()
    repo = provision.managed.repo
    send = host.send

    def advance(incarnation, claim):
        send(incarnation, claim)
        if claim.effect != "branch":
            return
        if drift == "workflow":
            repo.code = repo.create_commit(
                repo.code,
                {WORKFLOW: FLOW.replace(b"Prepare work", b"Changed Plan")},
                "Change committed workflow after branch",
            )
        else:
            prior = {
                "parent": PARENT,
                "children": [],
                "blocking": [],
                "blocked_by": [CHILD],
            }
            raw = append(
                files[OWNER_PATH],
                "core.link.changed",
                {"before": prior, "after": prior | {"blocked_by": [CHILD, OTHER]}},
            )
            repo.shared = repo.create_commit(
                repo.shared, {OWNER_PATH: raw}, "Change provisioning prerequisites"
            )

    host.send = advance
    result = prepare(provision, plan)
    assert result.status == "pending", result.reason
    assert [effect for effect, _ in host.transmissions] == ["branch"]


def test_committed_workflow_is_checked_again_in_the_branch_dispatch(scope, monkeypatch):
    plan, _, host, provision, _ = scope()
    managed = provision.managed
    repo = managed.repo
    dispatch = managed.dispatch

    def drift(*args, **kwargs):
        repo.code = repo.create_commit(
            repo.code,
            {WORKFLOW: FLOW.replace(b"Prepare work", b"Changed Plan")},
            "Change committed workflow immediately before dispatch",
        )
        return dispatch(*args, **kwargs)

    monkeypatch.setattr(managed, "dispatch", drift)
    result = prepare(provision, plan)
    assert result.status == "pending" and "workflow changed" in result.reason
    assert not host.transmissions
    assert managed.read(PARENT_RESOURCE.key).branch.state == "prepared"


@pytest.mark.parametrize(
    ("guards", "expected"),
    [
        (b"[]", "refused"),
        (b'["core.unknown.slot"]', "refused"),
        (b'["core.plan.pickup-basis-current", "core.unknown.slot"]', "pending"),
    ],
)
def test_resource_route_reports_invalid_and_unresolved_profiles(
    scope, guards, expected
):
    workflow = FLOW.replace(b'["core.plan.pickup-basis-current"]', guards)
    plan, _, host, provision, _ = scope(workflow=workflow)
    assert prepare(provision, plan).status == expected
    assert not host.transmissions


@pytest.mark.parametrize("effect", ["branch", "draft"])
def test_workflow_drift_during_send_publication_recovers_only_after_fenced_absence(
    scope, monkeypatch, effect
):
    from aitm_core.managed.claims import EffectProof
    from aitm_core.managed.incarnations import IncarnationRecord, _slot_root
    from aitm_core.store.publication import Publisher

    plan, files, host, provision, cold = scope()
    repo = provision.managed.repo
    push = Publisher._push
    drifted = False

    def publish(self, tip, expected):
        nonlocal drifted
        result = push(self, tip, expected)
        prefix = f"{_slot_root(PARENT_RESOURCE.key)}/revision-"
        records = [
            IncarnationRecord.model_validate_json(raw)
            for path, raw in repo.trees[repo.read_tree(tip).tree].items()
            if path.startswith(prefix)
        ]
        if records:
            claim = getattr(max(records, key=lambda row: row.revision), effect)
            if not drifted and claim is not None and claim.state == "sent":
                drifted = True
                repo.code = repo.create_commit(
                    repo.code,
                    {WORKFLOW: FLOW.replace(b"Prepare work", b"Changed Plan")},
                    "Change committed workflow during dispatch publication",
                )
        return result

    with monkeypatch.context() as publication:
        publication.setattr(Publisher, "_push", publish)
        result = prepare(provision, plan)
    assert result.status == "pending" and "scope drift" in result.reason
    preceding = [] if effect == "branch" else ["branch"]
    assert [stage for stage, _ in host.transmissions] == preceding
    held = getattr(provision.managed.read(PARENT_RESOURCE.key), effect)
    assert held.state == "sent" and held.dispatch
    assert prepare(cold(), plan).status == "refused"
    assert [stage for stage, _ in host.transmissions] == preceding

    # Restore the accepted workflow bytes and requalify the current authoring
    # stream. This keeps the real workflow observation valid while the pinned
    # planning prerequisite digest differs from the held dispatch.
    repo.code = repo.create_commit(
        repo.code, {WORKFLOW: FLOW}, "Restore accepted workflow"
    )
    refreshed_owner = append(
        files[OWNER_PATH],
        "core.estimate.set",
        {
            "phase": "refine",
            "agent_hours": 2,
            "size": "S",
            "priority": "P1",
            "source": "fixture",
        },
    )
    repo.shared = repo.create_commit(
        repo.shared, {OWNER_PATH: refreshed_owner}, "Publish checked Plan inputs"
    )

    unknown = prepare(cold(), plan)
    assert unknown.status == "pending" and "ambiguous" in unknown.reason
    assert getattr(cold().managed.read(PARENT_RESOURCE.key), effect) == held
    assert [stage for stage, _ in host.transmissions] == preceding

    observed = host.observe
    proof = EffectProof(
        claim=held.identity,
        dispatch=held.dispatch,
        kind="fenced-absence",
        evidence="fixture:provider-confirmed-no-effect-and-old-token-fenced",
    )

    def observe(resource, claim):
        if resource == PARENT_RESOURCE and claim == held:
            return proof
        return observed(resource, claim)

    host.observe = observe
    recovered = prepare(cold(), plan)
    assert (
        recovered.status == "pending"
        and "resume under the same claim" in recovered.reason
    )
    ready = getattr(cold().managed.read(PARENT_RESOURCE.key), effect)
    assert (ready.identity, ready.state, ready.dispatch, ready.proof) == (
        held.identity,
        "prepared",
        None,
        proof,
    )
    assert [stage for stage, _ in host.transmissions] == preceding

    verified = prepare(cold(), plan)
    assert verified.status == "verified", verified.reason
    resumed = getattr(cold().managed.read(PARENT_RESOURCE.key), effect)
    assert resumed.identity == held.identity and resumed.dispatch != held.dispatch
    assert [stage for stage, _ in host.transmissions] == ["branch", "draft"]
    assert (effect, resumed.dispatch) in host.transmissions
    assert (effect, held.dispatch) not in host.transmissions
    assert prepare(cold(), plan) == verified
    assert [stage for stage, _ in host.transmissions] == ["branch", "draft"]
    assert (
        repo.read_blobs(repo.shared.tree, (OWNER_PATH,))[OWNER_PATH] == refreshed_owner
    )


@pytest.mark.parametrize("ownership", ["current", "foreign", "missing"])
def test_ordinary_preparation_reuses_original_receipts_at_an_advanced_owner_head(
    scope, monkeypatch, ownership
):
    from aitm_core.machine.preparation import (
        BINDING_PREPARATION,
        PreparationAction,
        PreparationIntent,
        PreparationScope,
    )
    from aitm_core.managed.provision import preparation_adapter
    from aitm_core.models.attempts import SourceSnapshot
    from aitm_core.models.events import EventActor
    from aitm_core.models.operations import (
        AuthorityOrigin,
        OperationOwner,
        ReadExpectation,
        WriteAuthorization,
    )
    from aitm_core.services import ServicePorts, mutate

    plan, files, host, provision, cold = scope()
    original = prepare(provision, plan)
    assert original.status == "verified", original.reason
    service = cold()
    repo = service.managed.repo
    child = files[CHILD_PATH]
    initial = loads(child.splitlines()[0])["data"]["initial_state"]
    delivered = append(
        child,
        "core.state.changed",
        {
            "from": initial,
            "to": initial | {"state_id": "closed", "terminal": True},
            "edge": {
                "id": "fixture-delivery",
                "workflow_id": initial["workflow_id"],
                "revision": initial["revision"],
                "source": initial["state_id"],
                "target": "closed",
                "kind": "terminal",
            },
            "mode": "enforce",
            "disposition": "delivered",
        },
    )
    repo.shared = repo.create_commit(
        repo.shared, {CHILD_PATH: delivered}, "Component delivered"
    )
    view = service.managed._view()
    raw = files[OWNER_PATH]
    state = fold(raw.splitlines(keepends=True), core_reducers())
    author = OperationOwner(
        actor=EventActor(kind="tool", session="integration-owner"),
        binding="lease",
        generation=1,
    )
    source_tree = "d" * 40
    read_tree = repo.commit_tree_oid
    monkeypatch.setattr(
        repo,
        "commit_tree_oid",
        lambda oid: source_tree if oid == NEXT_HEAD else read_tree(oid),
    )

    def observe_branch(parent, proof):
        assert parent.source == SOURCE and parent.head == NEXT_HEAD
        if ownership == "missing":
            return None
        result = owned_branch(parent, proof)
        return (
            result
            if ownership == "current"
            else result.model_copy(update={"status": "foreign"})
        )

    service.retirement.observe_branch = observe_branch
    intent = PreparationIntent(
        scope=PreparationScope(
            store=view.snapshot.store,
            story=OWNER,
            owner=author,
            policy=view.policy,
            workflow=state.domains["lifecycle"].workflow_state,
            destination="dev",
            operation="core.attempt.begin-or-resume",
            source=SourceSnapshot(commit=NEXT_HEAD, tree=source_tree),
            target=TARGET,
            branch=SOURCE.ref,
            attempt="proposed-owner-attempt",
            plan_generation=1,
            mode="enforce",
        ),
        actions=(PreparationAction(identifier=BINDING_PREPARATION.id, version=1),),
        reads=(ReadExpectation(path=OWNER_PATH, digest=sha256(raw).hexdigest()),),
    )
    operation = intent.operation()
    ports = ServicePorts(
        write_authorization=lambda owner, change: WriteAuthorization(
            allowed=owner == author and change == operation.change,
            origin=AuthorityOrigin.REGISTERED,
        )
    )
    stored = mutate(service.managed.installation, operation, view.snapshot, ports=ports)
    assert stored.command.publication.value == "verified"
    before = repo.shared
    adapter = preparation_adapter(
        service, lambda _: ProvisionRequest(PARENT_RESOURCE, CUSTODY)
    )
    receipt = adapter(intent)
    if ownership == "current":
        assert receipt is not None and receipt.evidence == original.evidence
        reads = {read.path: read.digest for read in receipt.reads}
        current = service.managed.read(PARENT_RESOURCE.key)
        successor = current.model_copy(update={"revision": current.revision + 1}).path
        assert reads[current.path] is not None
        assert successor in reads and reads[successor] is None
        assert all(reads[path] is not None for path in original.evidence)
    else:
        assert receipt is None
    assert repo.shared == before
    assert [effect for effect, _ in host.transmissions] == ["branch", "draft"]
    assert (
        "attempts"
        not in fold(
            repo.read_blobs(repo.shared.tree, (OWNER_PATH,))[OWNER_PATH].splitlines(
                keepends=True
            ),
            core_reducers(),
        ).domains
    )

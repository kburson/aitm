"""Installed managed recovery and pickup reach the owning shared Core services."""

from dataclasses import replace
from hashlib import sha256
from json import dumps, loads

from typer.testing import CliRunner

from aitm_core.cli.app import build_cli
from aitm_core.cli.managed_lifecycle import dispatch_managed
from aitm_core.events import core_reducers, fold
from aitm_core.graduation import GraduatedRecord
from aitm_core.machine.guards import GuardDecision, ImplementationBinding
from aitm_core.machine.obligations import HOSTED_DELIVERY
from aitm_core.managed.integration_resource import IntegrationResourceRequest
from aitm_core.managed.lifecycle_runtime import (
    ManagedLifecycleAccess,
    PickupInvocation,
    ProvisionInvocation,
)
from aitm_core.managed.provision import (
    ProvisionReadback,
    ProvisionRequest,
    preparation_adapter,
    read_provision_readback,
)
from aitm_core.models.attempts import SourceSnapshot
from aitm_core.models.binding import Binding, StoryRef
from aitm_core.models.operations import ReadExpectation
from aitm_core.services import ServicePorts, preflight_policy
from aitm_core.store.objects import Repository
from aitm_core.store.workspace import Workspace
from tests.integration.test_c08 import CODE_REMOTE, commit_file, git
from tests.integration.test_c08 import topology as topology
from tests.integration.test_c96 import publish
from tests.support.c07 import DEFAULT, PLANNING, WORKFLOW
from tests.unit.test_c81 import CUSTODY
from tests.unit.test_c83 import Host
from tests.unit.test_c96 import (
    CHILD,
    CHILD_PATH,
    CHILD_RESOURCE,
    FLOW,
    OWNER,
    OWNER_PATH,
    PARENT,
    PARENT_RESOURCE,
    aggregate_files,
    issued_files,
    service,
)
from tests.unit.test_managed_lifecycle_cli import FixtureRuntime


class PersistedHost(Host):
    """Disposable broker responses reload outside the CLI runtime that issued them."""

    def __init__(self, path, *, lose_branch=False):
        super().__init__()
        self.path = path
        if not path.exists():
            self.lost = {"branch"} if lose_branch else set()
            return
        state = loads(path.read_text())
        self.transmissions = [tuple(send) for send in state["sends"]]
        self.lost = set(state["lost"])
        for value in state["observed"]:
            receipt = ProvisionReadback.model_validate_json(value)
            self.observed[receipt.incarnation.key, receipt.effect] = receipt

    def send(self, incarnation, claim):
        try:
            super().send(incarnation, claim)
        finally:
            self.path.write_text(
                dumps(
                    {
                        "sends": self.transmissions,
                        "lost": sorted(self.lost),
                        "observed": [
                            record.model_dump_json()
                            for record in self.observed.values()
                        ],
                    }
                )
            )


def phase_state(installation, path):
    prepared = preflight_policy(installation)
    assert prepared.policy is not None, prepared
    repo = installation.repository
    frontier = repo.read_tree(prepared.views.planning.observed_commit)
    raw = repo.read_blobs(frontier.tree, (path,))[path]
    return frontier, fold(raw.splitlines(keepends=True), core_reducers())


def test_installed_dispatch_recovers_a_bound_plan_resource_before_pickup(
    topology, tmp_path
):
    flow = FLOW.replace(
        b'operation = "core.attempt.begin-or-resume"',
        b'operation = "core.attempt.begin-or-resume"\nprepare = ["core.dev.prepare-binding"]',
    )
    code = commit_file(topology.local, WORKFLOW, flow)
    git(topology.local, "push", "-q", CODE_REMOTE, f"{DEFAULT}:{DEFAULT}")
    initial = topology.policy.installation
    policy = preflight_policy(initial).policy.source.digest
    files = aggregate_files(policy, workflow=flow)
    publish(topology, files)
    frontier, _ = phase_state(initial, OWNER_PATH)
    plan, issuance = issued_files(initial, files, frontier, policy)
    publish(
        topology,
        {
            path: GraduatedRecord.model_validate_json(raw)
            .model_copy(update={"workflow_digest": sha256(flow).hexdigest()})
            .model_dump_json()
            .encode()
            for path, raw in issuance.items()
        },
    )

    broker_state = tmp_path / "persisted-broker.json"
    parent = PARENT_RESOURCE.model_copy(
        update={"source_head": code, "target_base": code}
    )
    component = CHILD_RESOURCE.model_copy(
        update={"source_head": code, "target_base": code}
    )
    session = "qualified-writer"

    def cold_installation():
        return replace(initial, repository=Repository(topology.local, PLANNING))

    def resource_runtime(installation, operation, *, lose_branch=False):
        service_for_command = service(
            installation, PersistedHost(broker_state, lose_branch=lose_branch)
        )
        access = ManagedLifecycleAccess(
            installation, OWNER, session, operation, operation_id=parent.operation
        )
        request = IntegrationResourceRequest(
            service_for_command, ProvisionRequest(parent, CUSTODY), PARENT, plan
        )
        return FixtureRuntime(
            {operation: ProvisionInvocation(access, service_for_command, request)}
        )

    def cli(runtime, *argv):
        response = CliRunner().invoke(
            build_cli(ports=ServicePorts(managed_lifecycle=runtime)),
            ["managed", *argv, "--json"],
        )
        return response.exit_code, loads(response.output)

    status, created = cli(
        resource_runtime(cold_installation(), "core.managed.create", lose_branch=True),
        "create",
        str(OWNER),
        "--session",
        session,
        "--operation-id",
        parent.operation,
    )
    assert status == 5, created
    assert created["detail"]["status"] == "pending"
    after_lost = service(cold_installation(), PersistedHost(broker_state)).managed.read(
        parent.key
    )
    assert after_lost.branch.state == "sent" and after_lost.draft is None
    assert PersistedHost(broker_state).transmissions == [
        ("branch", after_lost.branch.dispatch)
    ]
    _, parent_state = phase_state(cold_installation(), OWNER_PATH)
    assert parent_state.domains["lifecycle"].workflow_state.state_id == "plan"
    assert "attempts" not in parent_state.domains

    status, recovered = cli(
        resource_runtime(cold_installation(), "core.managed.reconcile"),
        "reconcile",
        str(OWNER),
        "--session",
        session,
        "--operation-id",
        parent.operation,
    )
    assert status == 0, recovered
    assert recovered["detail"]["pull_request"] == f"pr-{OWNER}"
    assert [kind for kind, _ in PersistedHost(broker_state).transmissions] == [
        "branch",
        "draft",
    ]

    cold_for_dispatch = cold_installation()
    equivalent = dispatch_managed(
        "core.managed.reconcile",
        {"story": OWNER, "session": session, "operation_id": parent.operation},
        runtime=resource_runtime(cold_for_dispatch, "core.managed.reconcile"),
    )
    assert equivalent.model_dump(mode="json") == recovered

    # The owning worktree supplies the existing exact implementation lease
    # required by C97. This does not enter Develop or start an attempt.
    git(
        topology.local,
        "switch",
        "-q",
        "-c",
        component.source.ref.removeprefix("refs/heads/"),
        code,
    )
    installed = cold_installation()
    repo = installed.repository
    workspace = Workspace(installed)
    expected, component_state = phase_state(installed, CHILD_PATH)
    worktree, git_directory = repo.worktree_coordinates()
    source = SourceSnapshot(commit=code, tree=repo.commit_tree_oid(code))
    binding = Binding(
        identity="prepared-component-binding",
        generation=1,
        anchor=installed.store,
        scope=StoryRef(story=CHILD),
        purpose="implementation",
        session=session,
        worktree=worktree,
        git_directory=git_directory,
        planning=SourceSnapshot(commit=expected.revision, tree=expected.tree),
        paths=(),
        attempt="component-attempt",
        branch=component.source.ref,
        source=source,
    )
    workspace.persist(binding)
    assert component_state.domains["lifecycle"].workflow_state.state_id == "plan"
    assert "attempts" not in component_state.domains

    provision = service(installed, PersistedHost(broker_state))

    def scope_preparation(intent):
        assert (
            intent.scope.story == CHILD
            and intent.scope.owner.binding == binding.identity
        )
        assert intent.scope.target == component.target and intent.scope.source == source
        assert (
            repo.read_blobs(repo.tip().tree, (intent.path,))[intent.path]
            == intent.content
        )
        return ProvisionRequest(component, CUSTODY, parent_key=parent.key)

    observed = []

    def lease_readback(call, current):
        assert current == binding
        record = provision.managed.read(component.key)
        draft = read_provision_readback(
            record,
            "draft",
            lambda path: repo.read_blobs(call.snapshot.tree, (path,))[path],
        )
        assert draft.drafts == (f"pr-{CHILD}",)
        observed.append(draft.dispatch)
        return ImplementationBinding(
            call.snapshot,
            CHILD,
            current.identity,
            current.generation,
            current.branch,
            current.source,
            call.story.delivery_target,
            current.attempt,
        )

    def pickup_basis(call):
        assert call.identifier == HOSTED_DELIVERY.pickup_guard
        assert (
            call.story.story_id == CHILD
            and call.story.graduation.source_id == f"{PARENT}:first"
        )
        raw = repo.read_blobs(call.snapshot.tree, (CHILD_PATH,))[CHILD_PATH]
        return GuardDecision(
            "pass",
            "fixture-current-approved-component",
            plan_generation=1,
            reads=(ReadExpectation(path=CHILD_PATH, digest=sha256(raw).hexdigest()),),
        )

    ports = ServicePorts(
        transition_preparation=preparation_adapter(provision, scope_preparation),
        implementation_binding=lease_readback,
        kind_requirements=pickup_basis,
    )
    access = ManagedLifecycleAccess(
        installed,
        CHILD,
        session,
        "core.managed.pickup",
        binding=binding.identity,
        generation=binding.generation,
    )
    status, picked_up = cli(
        FixtureRuntime({"core.managed.pickup": PickupInvocation(access, ports)}),
        "pickup",
        str(CHILD),
        "--binding",
        binding.identity,
        "--generation",
        "1",
        "--session",
        session,
    )
    assert status == 0, picked_up
    assert observed
    _, opened = phase_state(cold_installation(), CHILD_PATH)
    assert opened.domains["lifecycle"].workflow_state.state_id == "dev"
    assert opened.domains["attempts"].current_attempt == binding.attempt
    assert [kind for kind, _ in PersistedHost(broker_state).transmissions] == [
        "branch",
        "draft",
        "branch",
        "draft",
    ]

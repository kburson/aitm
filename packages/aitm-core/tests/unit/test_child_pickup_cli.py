"""Real preparation and guarded child entry over fake ref transport."""

from hashlib import sha256

import pytest

from aitm_core.cli import lifecycle, plan
from aitm_core.machine.guards import GuardDecision, ImplementationBinding
from aitm_core.machine.preparation import PreparationReceipt
from aitm_core.models.attempts import SourceSnapshot
from aitm_core.models.binding import BoundPath
from aitm_core.models.config import DeliveryTarget
from aitm_core.services import ServicePorts, preflight_policy
from aitm_core.store.workspace import Workspace
from tests.integration.test_c28 import PROFILE
from tests.support.c07 import WORKFLOW
from tests.support.lifecycle_workflows import lifecycle_workspace as lifecycle_workspace
from tests.support.lifecycle_workflows import seed_planning
from tests.support.workspace_publication import (
    workspace_publication as workspace_publication,
)
from tests.unit.test_child_pickup import (
    CD,
    CP,
    DESIGN,
    PL,
    PLAN,
    PP,
    fixture,
    histories,
    life,
    reserve,
)

ARGS = ("501", "--binding", "holder", "--generation", "3", "--session", "writer")


def setup(f, monkeypatch, workflow=None, name="project", fault=""):
    repo = f.repo
    i = f.installation
    if workflow is None:
        workflow = PROFILE.replace(
            b'operation = "core.attempt.begin-or-resume"',
            b'operation = "core.attempt.begin-or-resume"\nprepare = ["core.dev.prepare-binding"]',
        )
    repo.code = repo.create_commit(repo.code, {WORKFLOW: workflow}, "Workflow")
    policy = preflight_policy(i).policy
    source = SourceSnapshot(commit=repo.code.revision, tree=repo.code.tree)
    target = DeliveryTarget(repository=i.code_repository, ref="refs/heads/trunk")
    files = histories(
        fault,
        source,
        policy=policy.source.digest,
        workflow=policy.workflow.digest,
        name=name,
        issuer=i.issuer,
        target=target,
    )
    path = repo.root / PL
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(files[PL])
    reserve(
        files, source, str(repo.root), i.store.store_uuid, policy.source.digest, (PL,)
    )
    seed_planning(repo, files)
    lease = fixture()[2].model_copy(
        update=dict(
            anchor=i.store,
            paths=(
                BoundPath(
                    path=PL,
                    digest=sha256(files[PL]).hexdigest(),
                    revision=repo.tip().revision,
                ),
            ),
            source=source,
            worktree=str(repo.root),
            git_directory=str(repo.root),
            planning=SourceSnapshot(commit=repo.tip().revision, tree=repo.tip().tree),
        )
    )
    repo.outbound[lease.branch] = source.commit
    monkeypatch.setattr(repo, "commit_tree_oid", lambda rev: repo.read_tree(rev).tree)
    Workspace(i).persist(lease)
    monkeypatch.setattr(plan, "Repository", lambda *_: repo)
    monkeypatch.setattr(
        plan, "_active_installation", lambda *_: (i, repo.code.revision)
    )
    answer = plan.handle(
        ("jit",),
        (
            "--story",
            *ARGS,
            "--attempt",
            "a",
            "--attempt-generation",
            "3",
            "--baseline",
            source.commit,
            "--coverage",
            "src",
        ),
    )
    assert answer.local == "completed", answer
    return lease, target


@pytest.mark.parametrize("fault", ["", "parent", "scope", "withdraw", "custom-hold"])
def test_cli_child(lifecycle_worktree, monkeypatch, fault):
    f = lifecycle_worktree({})
    lease, target = setup(f, monkeypatch, fault=fault)
    prepared = []
    checks = []

    def prepare(intent):
        prepared.append(intent)
        assert {PP, CP, DESIGN, PLAN, PL, CD} < {r.path for r in intent.reads}
        return PreparationReceipt(intent.digest, ("existing",))

    def observe(call, binding):
        assert prepared and binding == Workspace(f.installation).lookup(lease.scope)
        checks.append(call)
        if fault == "withdraw" and len(checks) > 1:
            return None
        return ImplementationBinding(
            call.snapshot,
            501,
            lease.identity,
            3,
            lease.branch,
            lease.source,
            target,
            "a",
        )

    result = lifecycle.handle(
        ("promote",),
        (*ARGS, "--target", "dev"),
        ports=ServicePorts(
            kind_requirements=(
                lambda call: GuardDecision("blocked", "coordinator-hold")
            )
            if fault == "custom-hold"
            else None,
            transition_preparation=prepare,
            implementation_binding=observe,
        ),
        installed=f.installation,
        managed_pickup=True,
    )
    assert (result.local == "completed") == (not fault), result
    assert len(prepared) == (0 if fault in ("parent", "scope", "custom-hold") else 1)
    assert life(
        f.repo.read_blobs(f.repo.tip().tree, (CP,))[CP]
    ).workflow_state.state_id == ("plan" if fault else "dev")

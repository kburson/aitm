"""Cold external graduation recovery on independent worker views."""

from dataclasses import replace

import pytest

from aitm_core.cli import stories
from aitm_core.models.config import BacklogIssuer
from aitm_core.providers.backlog import IssueRef
from aitm_core.providers.identity import IdentityAuthority
from tests.support import planning_repository
from tests.support.c20 import Issuer
from tests.unit import test_c21_workflow as workflow
from tests.unit.test_c21_workflow import boundary as boundary


@pytest.fixture
def graduated(tmp_path, monkeypatch, boundary, request):
    namespace = getattr(request, "param", "42")
    issuer = BacklogIssuer(
        backlog="github",
        backlog_repository="example/trial",
        numbering_namespace=namespace,
    )
    settings = planning_repository.settings_at
    monkeypatch.setattr(
        planning_repository,
        "settings_at",
        lambda root: (
            settings(root)
            .replace("fixture-issues", "example/trial")
            .replace('backlog = "local"', 'backlog = "github"')
            .replace("fixture-ids", namespace)
        ),
    )
    install = workflow.installation
    monkeypatch.setattr(
        workflow, "installation", lambda *args: replace(install(*args), issuer=issuer)
    )
    repo, allocate, seeds = workflow.shared_fixture(
        tmp_path, boundary, "parent", "child"
    )
    origins = {}
    for number, entity in enumerate(seeds, 1):
        allocator = allocate(repo)
        intent = workflow.intent(allocator, entity, entity.identity).model_copy(
            update={"kind": "epic"} if number == 1 else {"parent": 1}
        )
        provider = Issuer(issuer)
        provider.issue = IssueRef(issuer=issuer, number=number)
        auth = IdentityAuthority(allocator.service.installation, provider)
        result = stories._external(
            allocator.service, auth, auth.reserve_identity(intent)
        )
        assert result.issue == number and result.pending == (
            "project-backlog:" + entity.identity,
        )
        assert len(provider.sent) == 1
        origins[entity.identity] = repo.shared.revision
    workers = []

    def resume(operation, **ports):
        worker = repo.join_worker(tmp_path / f"worker-{len(workers)}")
        workers.append(worker)
        boundary.register(worker)
        provider = Issuer(issuer)
        service = replace(allocate(worker).service, **ports)
        answer = stories.resume_external(service, provider, operation)
        assert not provider.sent and not provider.observed
        return answer

    resume.repo = repo
    return resume, origins


@pytest.mark.parametrize("operation", ["parent", "child"])
def test_missing_projection_never_clears_after_restart(graduated, operation):
    resume, origins = graduated
    assert origins["parent"] != origins["child"]
    assert resume(operation).pending == ("project-backlog:" + operation,)


class Observer:
    """Operator observations are independent of the simulated issuer."""

    def __init__(self, fault=None):
        self.fault = fault
        self.grants = []
        self.reads = 0

    def resolve(self, binding):
        from aitm_core.providers.projection_recovery import Grant

        self.grants.append(binding)
        if self.fault == "disabled":
            return None
        return Grant(
            binding=binding,
            actor=55,
            repository=42,
            issue_node="I1",
            project="P1",
            item="T1",
            field="Status-field",
            option="Backlog-id",
            expires=1 if self.fault == "expired" else 4000000000,
        )

    def active(self, grant):
        return self.fault != "inactive" and not (self.fault == "revoked" and self.reads)

    def receipt(self, grant):
        from aitm_core.providers.projection_recovery import Acknowledgement

        if self.fault in ("unsent", "partial", "lost", "unrelated"):
            return None
        if self.fault == "local":
            return {"operation": "local"}
        if self.fault == "wrong":
            grant = grant.model_copy(
                update={
                    "binding": grant.binding.model_copy(update={"operation": "foreign"})
                }
            )
        if self.fault == "actor":
            grant = grant.model_copy(update={"actor": True})
        if self.fault == "item":
            grant = grant.model_copy(update={"item": "other"})
        return Acknowledgement(
            grant=grant, revision="revision-A", request_digest="a" * 64
        )

    def authenticate(self, receipt):
        return self.fault != "forged"

    def observe(self, grant):
        from aitm_core.providers.projection_recovery import Observation

        self.reads += 1
        if self.fault == "unavailable":
            raise TimeoutError
        if self.fault == "missing":
            return None
        if self.fault == "drift":
            grant = grant.model_copy(update={"option": "Done-id"})
        if self.fault == "foreign":
            grant = grant.model_copy(update={"project": "P2"})
        return Observation(
            grant=grant,
            revision="revision-B" if self.fault == "same-value" else "revision-A",
            complete=self.fault != "incomplete",
        )


@pytest.mark.parametrize("operation", ["parent", "child"])
def test_acknowledged_operation_uses_original_publication_on_each_read(
    graduated, operation
):
    resume, origins = graduated
    port = Observer()
    for _ in range(2):
        assert not resume(operation, projection_reader=port).pending
        binding = port.grants[-1]
        assert binding.publication == origins[operation]
        assert binding.operation == operation and binding.transaction != operation
        assert binding.state == "backlog"
    assert port.reads == 2


@pytest.mark.parametrize(
    "fault",
    [
        "disabled",
        "expired",
        "inactive",
        "revoked",
        "unsent",
        "partial",
        "lost",
        "unrelated",
        "local",
        "wrong",
        "actor",
        "item",
        "forged",
        "unavailable",
        "missing",
        "drift",
        "foreign",
        "same-value",
        "incomplete",
    ],
)
def test_uncertain_or_unbound_proof_preserves_action(graduated, fault):
    resume, _ = graduated
    assert resume("parent", projection_reader=Observer(fault)).pending == (
        "project-backlog:parent",
    )


def test_workflow_only_change_invalidates_receipt(graduated):
    from tests.support.c07 import WORKFLOW

    resume, _ = graduated
    repo = resume.repo
    original = repo.read_blobs(repo.code.tree, (WORKFLOW,))[WORKFLOW]
    repo.code = repo._commit(
        repo.code, {WORKFLOW: original + b"\n# superseded\n"}, "New workflow"
    )
    reader = Observer()
    assert resume("parent", projection_reader=reader).pending == (
        "project-backlog:parent",
    )
    assert not reader.reads


def test_tip_advanced_during_observation(graduated):
    resume, _ = graduated
    repo = resume.repo

    class Racing(Observer):
        def observe(self, grant):
            result = super().observe(grant)
            repo.shared = repo._commit(
                repo.shared, {"another": b"update"}, "Other worker"
            )
            return result

    assert resume("child", projection_reader=Racing()).pending == (
        "project-backlog:child",
    )


def test_removed_transaction_is_a_conflict(graduated):
    from aitm_core.graduation import GraduationConflict
    from aitm_core.store.git_backend import _record_path

    resume, _ = graduated
    reader = Observer()
    resume("child", projection_reader=reader)
    repo = resume.repo
    repo.shared = repo._commit(
        repo.shared,
        {_record_path(reader.grants[0].transaction): None},
        "Missing operation",
    )
    with pytest.raises(GraduationConflict, match="publication"):
        resume("child", projection_reader=reader)


@pytest.mark.parametrize(
    "graduated",
    ["github:example/trial", "github:other/trial", "043", "43"],
    indirect=True,
)
@pytest.mark.parametrize("operation", ["parent", "child"])
def test_stored_named_issuer_only(graduated, operation):
    resume, _ = graduated
    reader = Observer()
    answer = resume(operation, projection_reader=reader)
    matches = reader.grants[0].namespace == "github:example/trial"
    assert answer.pending == (() if matches else ("project-backlog:" + operation,))
    assert reader.reads == int(matches)
    assert resume(operation, projection_reader=Observer("forged")).pending == (
        "project-backlog:" + operation,
    )

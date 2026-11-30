"""Prove execution retains independent baseline and candidate authority."""

from contextlib import nullcontext
from dataclasses import replace
from hashlib import sha256
from types import SimpleNamespace

import pytest

from aitm_core.events import core_reducers, fold
from aitm_core.execution import admission as admission_module
from aitm_core.execution import executor as executor_module
from aitm_core.execution.admission import AdmissionService, ExecutionRequest, _View
from aitm_core.execution.executor import (
    Executor,
    ProcessOutcome,
    cancel,
    dispatch,
    observe_result,
)
from aitm_core.models.attempts import ExecutionCandidate
from aitm_core.models.binding import Binding, StoryRef
from aitm_core.models.common import CommandResult, LocalOutcome, PublicationOutcome
from aitm_core.models.operations import (
    AuthorityOrigin,
    PreflightOutcome,
    PreflightResult,
    story_event_path,
)
from aitm_core.reducers.attempts import AttemptIntegrityError
from aitm_core.relationships import StoryGraph
from aitm_core.services import ServicePorts
from aitm_core.store.backend import OperationResult, Snapshot, _apply_events
from aitm_core.store.workspace import Workspace
from tests.support.c07 import PLANNING, installation
from tests.unit.test_c55 import SOURCE, execution, records, replay, start_clock


def test_execution_retains_a_distinct_candidate_through_every_phase():
    candidate = {
        "source": {"commit": "e" * 40, "tree": "f" * 40},
        "capture_manifest": "d" * 64,
    }
    prepared = execution("prepared", candidate=candidate)
    admitted = execution("admitted", candidate=candidate, proof="verified")
    started = execution("started", candidate=candidate)
    attempt = replay(start_clock(), [prepared], [admitted], [started])
    phases = attempt.executions["exec-1"]
    assert [phase.source.model_dump() for phase in phases] == [SOURCE] * 3
    assert [phase.candidate.model_dump() for phase in phases] == [candidate] * 3

    for replacement in (
        None,
        {**candidate, "capture_manifest": "c" * 64},
        {**candidate, "source": SOURCE},
    ):
        with pytest.raises(AttemptIntegrityError, match="retained authority"):
            replay(
                start_clock(),
                [prepared],
                [admitted],
                [execution("started", candidate=replacement)],
            )

    legacy = replay(start_clock(), [execution("prepared")])
    assert legacy.executions["exec-1"][0].candidate is None
    assert "candidate" not in legacy.executions["exec-1"][0].model_dump()
    with pytest.raises(AttemptIntegrityError, match="retained authority"):
        replay(start_clock(), [execution("prepared")], [admitted])


def test_admission_address_binds_the_exact_workspace_holder():
    request = ExecutionRequest(
        story=16,
        attempt="attempt-1",
        generation=1,
        binding="binding-1",
        session="worker-1",
        request_id="verify",
        action_key="managed-verification",
        executor="fixture",
        candidate=ExecutionCandidate(source=SOURCE),
    )
    assert (
        request.model_copy(update={"binding": "binding-2"}).execution_id
        != request.execution_id
    )
    assert (
        request.model_copy(update={"session": "worker-2"}).execution_id
        != request.execution_id
    )


class ExecutionStore:
    """Supply Git authority and retain the production operation's exact event bytes."""

    ref = PLANNING

    def __init__(self):
        self.snapshot = Snapshot("fixture-store", "3" * 40, "4" * 40)
        self.log = b"".join(row.raw_record + b"\n" for row in records(start_clock()))
        self.commits = {}

    def _git(self, *args):
        if args == ("rev-parse", "--path-format=absolute", "--git-common-dir"):
            return b"/fixture/git\n"
        assert args == ("check-ref-format", "refs/heads/trunk")
        return b""

    def _oid(self, oid):
        assert oid == self.snapshot.revision

    def tip(self):
        return self.snapshot

    def read_tree(self, revision):
        assert revision == SOURCE["commit"]
        return Snapshot(self.snapshot.store, revision, SOURCE["tree"])

    def view(self, service, request, *, historical=False):
        assert service.installation.repository is self
        state = fold(self.log.splitlines(keepends=True), core_reducers())
        path = story_event_path(request.story)
        domain = state.domains["attempts"]
        attempt = domain.attempts[
            request.attempt if historical else domain.current_attempt
        ]
        graph = StoryGraph({}, {request.story: state}, {path: self.log})
        return _View(self.snapshot, "5" * 64, graph, attempt)

    def mutate(self, anchor, operation, expected, *, ports, categories):
        assert anchor.repository is self and expected == self.snapshot
        assert ports.write_authorization(operation.owner, operation.change).allowed
        (append,) = operation.change.events
        (read,) = operation.change.read_set
        assert read.path == append.path and read.digest == sha256(self.log).hexdigest()
        self.log = _apply_events(operation, append, self.log, "")
        self.snapshot = replace(
            self.snapshot, revision=f"{int(self.snapshot.revision, 16) + 1:040x}"
        )
        if operation.intent.kind == "core.execution.admit":
            self.commits[expected.revision] = self.snapshot.revision
        command = CommandResult(
            operation_id=operation.operation_id,
            local=LocalOutcome.COMPLETED,
            publication=PublicationOutcome.NOT_APPLICABLE,
        )
        return OperationResult(command, self.snapshot)

    def admission_commit(self, repo, snapshot, graph, story, fact):
        assert repo is self and snapshot == self.snapshot
        assert graph.logs[story_event_path(story)] == self.log
        return self.commits[fact.expected_prior_version]


@pytest.fixture
def execution_boundary(monkeypatch):
    store = ExecutionStore()
    anchor = installation(store, store.tip().revision)
    request = ExecutionRequest(
        story=7,
        attempt="a1",
        generation=1,
        binding="binding-1",
        session="writer",
        request_id="verify",
        action_key="managed-verification",
        executor="fixture",
        candidate=ExecutionCandidate(source=SOURCE),
    )
    scope = StoryRef(story=request.story)
    branch = "refs/heads/verification"
    binding = Binding(
        identity=request.binding,
        generation=request.generation,
        anchor=anchor.store,
        scope=scope,
        purpose="implementation",
        session=request.session,
        worktree="/fixture/worktree",
        git_directory="/fixture/git",
        planning={"commit": store.tip().revision, "tree": store.tip().tree},
        paths=(),
        attempt=request.attempt,
        branch=branch,
        source=SOURCE,
    )

    def require(workspace, story, identity, generation, session):
        assert workspace.installation is anchor
        assert (story, identity, generation, session) == (
            scope,
            binding.identity,
            binding.generation,
            binding.session,
        )
        return binding

    def branch_tip(repo, ref):
        assert repo is store and ref == branch
        return SOURCE["commit"]

    def ancestry(repo, base, head):
        assert repo is store and base == head == SOURCE["commit"]
        return True

    def lock_ref(repo, ref, kind):
        assert repo is store and ref.name == PLANNING
        return nullcontext(SimpleNamespace(before=store.tip()))

    def passed(context):
        assert context.attempts[0].binding == request.binding
        return PreflightResult(
            outcome=PreflightOutcome.PASSED, origin=AuthorityOrigin.FIXTURE
        )

    monkeypatch.setattr(Workspace, "require", require)
    monkeypatch.setattr(Workspace, "lock", lambda workspace: nullcontext())
    monkeypatch.setattr(
        AdmissionService,
        "_view",
        lambda service, *a, **kw: store.view(service, *a, **kw),
    )
    monkeypatch.setattr(admission_module, "_direct_ref", branch_tip)
    monkeypatch.setattr(admission_module, "_is_ancestor", ancestry)
    monkeypatch.setattr(admission_module, "mutate", store.mutate)
    monkeypatch.setattr(admission_module, "admission_commit", store.admission_commit)
    monkeypatch.setattr(executor_module, "ref_gate", lock_ref)
    return AdmissionService(anchor, ServicePorts(attempt_preflight=passed)), request


@pytest.fixture
def launcher():
    launched = []

    def launch(request):
        launched.append(request)
        return lambda: ProcessOutcome("passed", "verified-output")

    return Executor("fixture", launch), launched


def test_spent_admission_refuses_a_second_launch(execution_boundary, launcher):
    service, request = execution_boundary
    executor, launched = launcher
    issued = service.admit(request).admission
    assert issued is not None

    first = dispatch(service, issued, executor)
    assert first.effective and first.observed.outcome == "passed"
    duplicate = dispatch(service, issued, executor)
    assert duplicate.command.local == LocalOutcome.REFUSED and not duplicate.effective
    assert duplicate.observed == first.observed
    assert launched == [request]


def test_cancel_before_launch_revokes_the_admission(execution_boundary, launcher):
    service, request = execution_boundary
    executor, launched = launcher
    issued = service.admit(request).admission
    assert issued is not None

    cancelled = cancel(service, issued)
    assert cancelled.state == "prevented"
    assert cancelled.command.local == LocalOutcome.COMPLETED
    skipped = dispatch(service, issued, executor)
    assert skipped.command.local == LocalOutcome.REFUSED and not skipped.effective
    assert skipped.observed.phase == "cancel-requested"
    assert launched == []


def test_lost_result_can_be_retained_without_another_launch(
    execution_boundary, launcher
):
    service, request = execution_boundary
    executor, launched = launcher
    issued = service.admit(request).admission
    assert issued is not None

    def launch(selected):
        launched.append(selected)

        def wait():
            raise OSError("Result channel closed after launch")

        return wait

    uncertain = dispatch(service, issued, Executor(request.executor, launch))
    assert uncertain.observed.phase == "uncertain" and not uncertain.effective
    blocked = dispatch(service, issued, executor)
    assert blocked.command.local == LocalOutcome.REFUSED and not blocked.effective
    assert blocked.observed == uncertain.observed

    recovered = observe_result(service, issued, ProcessOutcome("passed", "late-output"))
    assert recovered.observed.phase == "finished" and not recovered.effective
    assert recovered.observed.proof == "late-output"
    assert launched == [request]


def test_capture_must_be_available_at_admission_and_launch(
    execution_boundary, launcher
):
    service, request = execution_boundary
    executor, launched = launcher
    request = request.model_copy(
        update={
            "candidate": ExecutionCandidate(source=SOURCE, capture_manifest="b" * 64)
        }
    )
    refusing = service.admit(request)
    assert refusing.command.local == LocalOutcome.REFUSED and refusing.admission is None

    manifest = "b" * 64
    qualified = replace(
        service,
        verify_capture=lambda selected: selected.candidate.capture_manifest == manifest,
    )
    issued = qualified.admit(request).admission
    assert issued is not None

    manifest = "c" * 64
    stale = dispatch(qualified, issued, executor)
    assert stale.command.local == LocalOutcome.REFUSED and not stale.effective
    assert launched == []

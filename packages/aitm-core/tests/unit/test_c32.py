"""Prove execution retains independent baseline and candidate authority."""

from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager, nullcontext
from dataclasses import replace
from datetime import datetime
from hashlib import sha256
from threading import Event
from types import SimpleNamespace

import pytest

from aitm_core.activity import retained_activity
from aitm_core.events import core_reducers, fold
from aitm_core.execution import admission as admission_module
from aitm_core.execution import executor as executor_module
from aitm_core.execution.admission import AdmissionService, ExecutionRequest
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
from aitm_core.rules import trips
from aitm_core.services import ServicePorts
from aitm_core.store.backend import (
    OperationResult,
    Snapshot,
    _apply_events,
)
from aitm_core.store.continuity import ContinuityStatus
from aitm_core.store.fetch import Freshness
from aitm_core.store.objects import Repository
from aitm_core.store.workspace import Workspace
from tests.integration.test_c32 import overrun_activity
from tests.support.c07 import PLANNING, installation
from tests.support.memory_refs import MemoryRefs
from tests.unit.test_c31 import make_graph
from tests.unit.test_c55 import SOURCE, execution, replay, start_clock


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

    validate_ref_name = Repository.validate_ref_name
    common_directory = Repository.common_directory
    hooks_directory = Repository.hooks_directory

    ref = PLANNING

    branch = "refs/heads/verification"
    source = {"commit": "b" * 40, "tree": "c" * 40}

    def __init__(self, git_directory):
        self.snapshot = Snapshot("fixture-store", "3" * 40, "4" * 40)
        self.profile, graph = make_graph()
        self.log = graph.logs[story_event_path(16)]
        self.commits = {}
        self.code_trees = {self.source["commit"]: self.source["tree"]}
        self.git_directory = git_directory
        self.refs = MemoryRefs(
            {self.branch: self.source["commit"], self.ref: self.snapshot.revision}
        )
        self.shared = False
        self.freshness = Freshness.LOCAL_ONLY
        self.observed_planning = None
        self.online = True
        self.on_admit = None
        self.losing = None
        self.worker_tip = None

    def _git(self, *args):
        if args == ("rev-parse", "--path-format=absolute", "--git-common-dir"):
            return str(self.git_directory).encode() + b"\n"
        assert args == ("check-ref-format", "refs/heads/trunk")
        return b""

    def _run(self, command, *args):
        if command == "symbolic-ref":
            assert args == ("-q", self.branch)
            return SimpleNamespace(returncode=1)
        if command == "rev-parse":
            assert args == ("--verify", "--quiet", self.branch)
            return SimpleNamespace(
                returncode=0, stdout=self.refs.refs[self.branch].encode() + b"\n"
            )
        assert (command, *args) == (
            "merge-base",
            "--is-ancestor",
            self.source["commit"],
            self.refs.refs[self.branch],
        )
        return SimpleNamespace(returncode=0)

    def _oid(self, oid):
        assert len(oid) == 40
        int(oid, 16)
        return oid

    def tip(self):
        return self.snapshot

    def read_tree(self, revision):
        return Snapshot(self.snapshot.store, revision, self.code_trees[revision])

    def graph(self, repo, snapshot):
        assert repo is self and snapshot == self.snapshot
        state = fold(self.log.splitlines(keepends=True), core_reducers())
        story = state.story_id
        return StoryGraph(
            {story: state.domains["lifecycle"]},
            {story: state},
            {story_event_path(story): self.log},
        )

    def preflight(self, anchor, *, ports):
        assert anchor.repository is self
        if anchor.bootstrap_source == "stale-worker" and self.online:
            self.worker_tip = self.snapshot
        shared = (
            SimpleNamespace(
                valid_tip=self.snapshot.revision if self.online else None,
                status=ContinuityStatus.VERIFIED
                if self.online
                else ContinuityStatus.STALE,
            )
            if self.shared
            else None
        )
        return SimpleNamespace(
            outcome=LocalOutcome.COMPLETED,
            policy=SimpleNamespace(source=SimpleNamespace(digest="5" * 64)),
            views=SimpleNamespace(
                planning=SimpleNamespace(
                    observed_commit=self.observed_planning or self.snapshot.revision
                ),
                shared=shared,
                code_freshness=self.freshness,
            ),
        )

    def publish(self, expected, raw):
        revision = f"{self.refs.updates + 100:040x}"
        candidate = replace(
            expected, revision=revision, tree=sha256(raw).hexdigest()[:40]
        )
        assert self.refs.compare_and_swap(
            self.ref, candidate.revision, expected.revision
        )
        self.log, self.snapshot = raw, candidate

    def mutate(self, anchor, operation, expected, *, ports, categories):
        assert anchor.repository is self and expected == self.snapshot
        assert ports.write_authorization(operation.owner, operation.change).allowed
        (append,) = operation.change.events
        (read,) = operation.change.read_set
        assert read.path == append.path and read.digest == sha256(self.log).hexdigest()
        raw = _apply_events(operation, append, self.log, "")
        if (
            operation.intent.kind == "core.execution.admit"
            and self.on_admit is not None
        ):
            stop = self.on_admit
            self.on_admit = None
            self.losing = replace(
                expected, revision="9" * 40, tree=sha256(raw).hexdigest()[:40]
            )
            self.worker_tip = self.losing
            stop()
            assert not self.refs.compare_and_swap(
                self.ref, self.losing.revision, expected.revision
            )
            return OperationResult(
                CommandResult(
                    operation_id=operation.operation_id,
                    local=LocalOutcome.COMPLETED,
                    publication=PublicationOutcome.PENDING,
                ),
                self.losing,
            )
        self.publish(expected, raw)
        if operation.intent.kind == "core.execution.admit":
            self.commits[expected.revision] = self.snapshot.revision
        command = CommandResult(
            operation_id=operation.operation_id,
            local=LocalOutcome.COMPLETED,
            publication=PublicationOutcome.VERIFIED
            if self.shared
            else PublicationOutcome.NOT_APPLICABLE,
        )
        return OperationResult(command, self.snapshot)

    def admission_commit(self, repo, snapshot, graph, story, fact):
        assert repo is self and snapshot == self.snapshot
        assert graph.logs[story_event_path(story)] == self.log
        return self.commits[fact.expected_prior_version]


@pytest.fixture
def execution_boundary(monkeypatch, tmp_path):
    store = ExecutionStore(tmp_path)
    anchor = installation(store, store.tip().revision)
    request = ExecutionRequest(
        story=16,
        attempt="fixture-attempt",
        generation=1,
        binding="fixture-binding",
        session="writer",
        request_id="verify",
        action_key="managed-verification",
        executor="fixture",
        candidate=ExecutionCandidate(source=store.source),
    )
    scope = StoryRef(story=request.story)

    def require(workspace, story, identity, generation, session):
        assert workspace.installation.repository is store
        assert (story, identity, generation, session) == (
            scope,
            request.binding,
            request.generation,
            request.session,
        )
        return Binding(
            identity=identity,
            generation=generation,
            anchor=workspace.installation.store,
            scope=scope,
            purpose="implementation",
            session=session,
            worktree=str(tmp_path),
            git_directory=str(tmp_path),
            planning={"commit": store.tip().revision, "tree": store.tip().tree},
            paths=(),
            attempt=request.attempt,
            branch=store.branch,
            source=store.source,
        )

    def lock_ref(repo, ref, kind):
        assert repo is store and ref.name == PLANNING
        return nullcontext(SimpleNamespace(before=store.tip()))

    def passed(context):
        attempt = context.attempts[0]
        graph = store.graph(store, store.tip())
        facts = trips.facts(graph.states[request.story], "core.activity.recorded")
        activity = tuple(retained_activity(fact) for fact in facts)
        if not activity:
            return PreflightResult(
                outcome=PreflightOutcome.PASSED, origin=AuthorityOrigin.FIXTURE
            )
        at = datetime.fromisoformat(facts[-1].recorded_at)
        finding = trips.preflight_attempt(context, graph, activity, at, "enforce")
        stop = trips.record_trip(
            context, finding, graph, store.profile, "enforce", at, repository=store
        )
        assert stop is not None and attempt.binding == request.binding
        (append,) = stop.change.events
        store.publish(store.tip(), _apply_events(stop, append, store.log, ""))
        return finding.preflight

    monkeypatch.setattr(Workspace, "require", require)
    monkeypatch.setattr(admission_module, "preflight_policy", store.preflight)
    monkeypatch.setattr(admission_module, "read_graph", store.graph)
    monkeypatch.setattr(admission_module, "mutate", store.mutate)
    monkeypatch.setattr(admission_module, "admission_commit", store.admission_commit)
    monkeypatch.setattr(trips, "admission_commit", store.admission_commit)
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
            "candidate": ExecutionCandidate(
                source=request.candidate.source, capture_manifest="b" * 64
            )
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


def shared_service(service):
    anchor = service.installation
    store = anchor.repository
    store.shared = True
    store.freshness = Freshness.FRESH
    return replace(
        service,
        installation=replace(
            anchor, store=anchor.store.model_copy(update={"planning_remote": "fixture"})
        ),
    )


def test_exact_admission_is_replayed_by_an_independent_service(execution_boundary):
    service, request = execution_boundary
    service = shared_service(service)
    store = service.installation.repository
    verified = store.preflight(service.installation, ports=service.ports)
    assert verified.outcome == LocalOutcome.COMPLETED
    assert verified.views.planning.observed_commit == store.tip().revision
    assert verified.views.shared.valid_tip == store.tip().revision
    result = service.admit(request)
    assert result.command.publication == PublicationOutcome.VERIFIED
    assert result.admission is not None and result.admission.request == request
    tip = store.tip()
    history = service._view(request).attempt.executions[request.execution_id]
    assert [row.phase for row in history] == ["prepared", "admitted"]
    assert all(
        row.source == request.candidate.source and row.candidate == request.candidate
        for row in history
    )
    worker = AdmissionService(service.installation, service.ports)
    assert worker.admit(request).admission == result.admission
    assert store.tip() == tip


@pytest.mark.parametrize("failure", ["changed-branch", "stale-planning", "offline"])
def test_admission_fails_without_mutating_unqualified_authority(
    execution_boundary, failure
):
    service, request = execution_boundary
    service = shared_service(service)
    store = service.installation.repository
    original = store.tip()
    if failure == "changed-branch":
        store.refs.refs[store.branch] = "1" * 40
    elif failure == "stale-planning":
        store.observed_planning = "1" * 40
    else:
        store.online = False
    result = service.admit(request)
    assert result.admission is None and store.tip() == original
    expected = (
        LocalOutcome.REFUSED
        if failure == "changed-branch"
        else LocalOutcome.UNAVAILABLE
    )
    assert result.command.local == expected


def test_cancel_during_launch_waits_for_workspace_authority(
    execution_boundary, monkeypatch
):
    service, request = execution_boundary
    issued = service.admit(request).admission
    assert issued is not None
    entered, attempting, acquired, done = (Event() for _ in range(4))
    lock = Workspace.lock

    @contextmanager
    def track(workspace):
        cancelling = entered.is_set() and not attempting.is_set()
        if cancelling:
            attempting.set()
        with lock(workspace):
            if cancelling:
                acquired.set()
            yield

    def launch(_):
        entered.set()
        assert attempting.wait(2) and not acquired.wait(0.05)

        def wait():
            assert done.wait(2)
            return ProcessOutcome("passed", "late-result")

        return wait

    def revoke():
        try:
            return cancel(service, issued)
        finally:
            done.set()

    monkeypatch.setattr(Workspace, "lock", track)
    with ThreadPoolExecutor(max_workers=2) as pool:
        observing = pool.submit(
            dispatch, service, issued, Executor(request.executor, launch)
        )
        assert entered.wait(2)
        assert pool.submit(revoke).result(timeout=3).state == "pending"
        result = observing.result(timeout=3)
    assert acquired.is_set()
    assert result.observed.outcome == "passed" and not result.effective


@pytest.mark.parametrize("outcome", ["passed", "failed"])
def test_time_limit_trips_on_retained_late_result(
    execution_boundary, launcher, outcome
):
    service, request = execution_boundary
    store = service.installation.repository
    issued = service.admit(request)
    assert issued.command.publication == PublicationOutcome.NOT_APPLICABLE
    assert issued.admission is not None
    open_request = request.model_copy(update={"request_id": "outstanding"})
    outstanding = service.admit(open_request).admission
    assert outstanding is not None

    def launch(selected):
        def wait():
            if outcome == "failed":
                store.refs.refs[store.branch] = "1" * 40
            return ProcessOutcome(
                outcome, "fixture-overrun", overrun_activity(selected)
            )

        return wait

    overrun = dispatch(service, issued.admission, Executor(request.executor, launch))
    assert overrun.observed.outcome == outcome and not overrun.effective
    graph = store.graph(store, store.tip())
    state = graph.states[request.story]
    attempt = state.domains["attempts"].attempts[request.attempt]
    assert attempt.closed and attempt.clock_mode == "terminal-closed"
    assert attempt.executions[outstanding.execution_id][-1].phase == "cancel-requested"
    (trip,) = trips.facts(state, "core.trip.recorded")
    assert trip.cause == "time-limit"
    (activity,) = trips.facts(state, "core.activity.recorded")
    assert (
        activity.provenance.binding,
        activity.provenance.generation,
        activity.provenance.source_id,
    ) == (
        request.binding,
        request.generation,
        "c32-engaged",
    )
    executor, launched = launcher
    assert (
        service.admit(request.model_copy(update={"request_id": "after-stop"})).admission
        is None
    )
    assert not dispatch(service, outstanding, executor).effective
    assert launched == []


def test_stale_admission_has_no_receipt_after_stop_wins(
    execution_boundary, launcher, monkeypatch
):
    # Independent workers have distinct local workspace locks. The shared authority is the
    # memory ref, which the competing worker advances inside this deterministic schedule.
    monkeypatch.setattr(Workspace, "lock", lambda workspace: nullcontext())
    service, request = execution_boundary
    service = shared_service(service)
    store = service.installation.repository
    issued = service.admit(request).admission
    assert issued is not None
    outstanding = service.admit(
        request.model_copy(update={"request_id": "outstanding"})
    ).admission
    assert outstanding is not None
    earlier = store.tip()
    worker = replace(
        service,
        installation=replace(service.installation, bootstrap_source="stale-worker"),
    )
    assert worker.admit(outstanding.request).admission == outstanding
    executor, launched = launcher
    stop_results = []

    def stop():
        def launch(selected):
            return lambda: ProcessOutcome("passed", "late", overrun_activity(selected))

        stop_results.append(
            dispatch(service, issued, Executor(request.executor, launch))
        )

    store.on_admit = stop
    losing = request.model_copy(update={"request_id": "stale-push"})
    refused = worker.admit(losing)
    assert (
        refused.admission is None
        and refused.command.publication == PublicationOutcome.PENDING
    )
    (stopped,) = stop_results
    assert stopped.observed.outcome == "passed" and not stopped.effective
    winner = store.tip()
    assert store.losing not in (None, earlier, winner)
    assert (
        losing.execution_id
        not in service._view(request, historical=True).attempt.executions
    )
    # Simulate the stale worker's retained local snapshot independently of the shared winner.
    stale_local = store.worker_tip
    assert stale_local == store.losing
    store.online = False
    offline = dispatch(worker, outstanding, executor)
    assert offline.command.local == LocalOutcome.UNAVAILABLE and not offline.effective
    assert store.worker_tip == stale_local and store.tip() == winner
    store.online = True
    assert not dispatch(worker, outstanding, executor).effective
    assert store.worker_tip == winner
    assert worker._view(request, historical=True).snapshot.tree == winner.tree
    assert store.tip() == winner and launched == []

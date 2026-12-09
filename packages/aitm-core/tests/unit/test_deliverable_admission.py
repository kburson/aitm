"""Check production admission and dispatch with exact authority doubles."""

from dataclasses import dataclass, replace
from json import dumps, loads

import pytest

from aitm_core.events import core_reducers, fold
from aitm_core.execution import admission as admission_module
from aitm_core.execution.executor import dispatch
from aitm_core.models.attempts import BindingPurpose
from aitm_core.models.common import LocalOutcome
from aitm_core.models.operations import ReadExpectation
from aitm_core.models.verification import (
    MANAGED_EXECUTOR,
    DeliverableCapturePin,
    DeliverableVerificationSubject,
)
from aitm_core.relationships import EventContext
from aitm_core.reviews.topology import Participant
from aitm_core.store.workspace import Workspace
from aitm_core.verification.spend import check_request_id
from tests.integration.test_c22 import OWNER, STAMP, with_attempt
from tests.unit.test_c32 import execution_boundary as execution_boundary
from tests.unit.test_c32 import launcher as launcher

MANIFEST = "a" * 64
ACTION = "core.deliverable.validate"


@dataclass
class CaptureWitness:
    """Doubles live capture requalification while preserving the exact request."""

    live_digest: str = MANIFEST

    def verifies(self, admitted):
        assert admitted.action_key == ACTION
        return admitted.candidate.capture_manifest == self.live_digest


@dataclass
class StoryAuthority:
    kind: str = "spike"
    current_check: bool = True


def retain_comparable_holder(service, request, repo):
    from aitm_core.models.evidence import DeliverableSession, SessionStarted

    initial = loads(repo.log.splitlines()[0])
    initial["data"]["kind"] = "spike"
    raw = dumps(initial).encode() + b"\n"
    context = EventContext("fixture-holder", OWNER, STAMP, "5" * 64)
    session = SessionStarted(
        session=request.session,
        generation=request.generation,
        attempt=request.attempt,
        purpose=BindingPurpose.DELIVERABLE,
        binding=request.binding,
        worktree=str(repo.git_directory),
        branch=None,
        head=request.candidate.source.commit,
        allowed_paths=(),
        deliverable=DeliverableSession(
            authority_store=service.installation.store.store_uuid,
            authority_ref=repo.ref,
            source=request.candidate.source,
            participant=Participant("declared", request.session, "fixture-author"),
        ),
    )
    holder = context.encode(
        request.story,
        "core.session.started",
        fold(raw.splitlines(keepends=True), core_reducers()),
        session,
        "start",
        include_null_data=True,
    )
    repo.log = with_attempt(raw + holder + b"\n", request.story)


@pytest.fixture
def deliverable_boundary(execution_boundary, monkeypatch):
    service, original = execution_boundary
    repo = service.installation.repository
    subject = DeliverableVerificationSubject(
        story=original.story,
        attempt=original.attempt,
        generation=original.generation,
        binding=original.binding,
        source=original.candidate.source,
        pin=DeliverableCapturePin(
            deliverable_id="fixture",
            path=".aitm/stories/000/16/attachments/report.txt",
            raw_digest="b" * 64,
            plan_digest="c" * 64,
        ),
        check_id="verify-report",
        command="uv run python check.py",
    )
    slot = subject.slot(service.installation.store.store_uuid, repo.ref, "5" * 64)
    request = original.model_copy(
        update={
            "action_key": ACTION,
            "executor": MANAGED_EXECUTOR,
            "request_id": check_request_id(slot, 1),
            "deliverable_subject": subject,
            "candidate": original.candidate.model_copy(
                update={"capture_manifest": MANIFEST}
            ),
        }
    )
    retain_comparable_holder(service, request, repo)
    story_authority = StoryAuthority()
    receive_graph = admission_module.read_graph
    receive_binding = Workspace.require

    def read_graph(installation_repo, snapshot):
        graph = receive_graph(installation_repo, snapshot)
        old = graph.stories[request.story]
        spike = old.model_copy(update={"kind": story_authority.kind})
        graph.stories[request.story] = spike
        state = graph.states[request.story]
        graph.states[request.story] = replace(
            state, domains={**state.domains, "lifecycle": spike}
        )
        return graph

    def require(workspace, scope, identity, generation, session):
        assert workspace.installation.repository is repo
        lease = receive_binding(workspace, scope, identity, generation, session)
        return lease.model_copy(
            update={"purpose": BindingPurpose.DELIVERABLE, "branch": None}
        )

    def observe(anchor, source, *, checked):
        assert anchor == service.installation
        assert checked.views.planning.observed_commit == repo.tip().revision
        assert source == subject.source
        return source

    def pin(installation_repo, snapshot, state, candidate, policy):
        assert installation_repo is repo and snapshot == repo.tip()
        assert state.story_id == subject.story and policy == "5" * 64
        assert candidate.pin == subject.pin
        if not story_authority.current_check:
            raise ValueError("The current accepted check changed.")
        return (
            ReadExpectation(
                path=".aitm/stories/000/16/plan/current.md", digest="c" * 64
            ),
            ReadExpectation(path=subject.pin.path, digest=subject.pin.raw_digest),
        )

    monkeypatch.setattr(admission_module, "observe_deliverable_source", observe)
    monkeypatch.setattr(admission_module, "pin_deliverable_subject", pin)
    monkeypatch.setattr(admission_module, "read_graph", read_graph)
    monkeypatch.setattr(Workspace, "require", require)
    witness = CaptureWitness()
    return (
        replace(service, verify_capture=witness.verifies),
        request,
        witness,
        story_authority,
    )


def test_current_branchless_spike_spends_admission_once(deliverable_boundary, launcher):
    service, request, _witness, _story = deliverable_boundary
    executor, launches = launcher
    executor = replace(executor, identity=request.executor)
    decision = service.admit(request)
    assert decision.admission is not None, decision.command.evidence
    run = dispatch(service, decision.admission, executor)
    assert run.effective
    assert run.observed.phase == "finished" and run.observed.outcome == "passed"
    repeat = dispatch(service, decision.admission, executor)
    assert repeat.command.local == LocalOutcome.REFUSED
    assert launches == [request]


def test_replacing_captured_bytes_after_admission_prevents_launch(
    deliverable_boundary, launcher
):
    service, request, witness, _story = deliverable_boundary
    executor, launches = launcher
    executor = replace(executor, identity=request.executor)
    decision = service.admit(request)
    assert decision.admission is not None, decision.command.evidence
    witness.live_digest = "b" * 64
    run = dispatch(service, decision.admission, executor)
    assert run.command.local == LocalOutcome.REFUSED
    assert not run.effective
    assert launches == []


def test_branchless_action_requires_spike_kind(deliverable_boundary):
    service, request, _witness, story = deliverable_boundary
    story.kind = "story"
    decision = service.admit(request)
    assert decision.command.local == LocalOutcome.REFUSED
    assert decision.admission is None


def test_unsettled_slot_cannot_admit_duplicate_or_retry(deliverable_boundary):
    service, request, _witness, _story = deliverable_boundary
    assert service.admit(request).admission is not None
    assert service.admit(request).command.local == LocalOutcome.REFUSED
    retry = request.model_copy(update={"request_id": request.request_id[:-1] + "2"})
    assert (
        service.admit(retry, allow_deliverable_retry=True).command.local
        == LocalOutcome.REFUSED
    )


def test_observed_pass_requires_explicit_retry_and_fences_old_marker(
    deliverable_boundary, launcher
):
    service, request, _witness, _story = deliverable_boundary
    executor, launches = launcher
    executor = replace(executor, identity=request.executor)
    issued = service.admit(request).admission
    observed = dispatch(service, issued, executor)
    assert observed.effective and observed.observed.outcome == "passed"

    retry = request.model_copy(update={"request_id": request.request_id[:-1] + "2"})
    assert service.admit(retry).command.local == LocalOutcome.REFUSED
    second = service.admit(retry, allow_deliverable_retry=True)
    assert second.admission is not None, second.command.evidence
    with pytest.raises(admission_module.BindingConflict, match="latest spend"):
        service._record_effective(issued, observed.observed, lambda: True)
    assert launches == [request]


def test_accepted_check_drift_after_admission_prevents_launch(
    deliverable_boundary, launcher
):
    service, request, _witness, story = deliverable_boundary
    executor, launches = launcher
    executor = replace(executor, identity=request.executor)
    decision = service.admit(request)
    assert decision.admission is not None
    story.current_check = False
    result = dispatch(service, decision.admission, executor)
    assert result.command.local == LocalOutcome.REFUSED
    assert launches == []


def test_different_declared_check_has_an_independent_slot(deliverable_boundary):
    service, request, _witness, _story = deliverable_boundary
    first = service.admit(request)
    assert first.admission is not None
    subject = request.deliverable_subject.model_copy(
        update={"check_id": "second-check", "command": "uv run python second.py"}
    )
    store = service.installation.store
    slot = subject.slot(store.store_uuid, store.planning_ref, "5" * 64)
    second = service.admit(
        request.model_copy(
            update={
                "request_id": check_request_id(slot, 1),
                "deliverable_subject": subject,
            }
        )
    )
    assert second.admission is not None
    assert second.admission.execution_id != first.admission.execution_id


def test_retained_failed_check_can_explicitly_spend_next_ordinal(deliverable_boundary):
    from aitm_core.execution.executor import Executor, ProcessOutcome

    service, request, _witness, _story = deliverable_boundary
    first = service.admit(request).admission
    assert first is not None
    failed = dispatch(
        service,
        first,
        Executor(
            request.executor, lambda _: lambda: ProcessOutcome("failed", "exit-7")
        ),
    )
    assert failed.observed.outcome == "failed" and not failed.effective
    retry = request.model_copy(update={"request_id": request.request_id[:-1] + "2"})
    assert service.admit(retry).command.local == LocalOutcome.REFUSED
    admitted = service.admit(retry, allow_deliverable_retry=True)
    assert admitted.admission is not None
    assert admitted.admission.execution_id != first.execution_id


def test_zero_exit_persists_without_effect_when_final_gate_refuses(
    deliverable_boundary, launcher
):
    from aitm_core.models.operations import (
        AuthorityOrigin,
        PreflightOutcome,
        PreflightResult,
    )

    service, request, _witness, _story = deliverable_boundary
    original = service.ports.attempt_preflight

    def withhold(context):
        if context.operation.intent.kind == "core.execution.effectiveness":
            return PreflightResult(
                outcome=PreflightOutcome.BLOCKED, origin=AuthorityOrigin.FIXTURE
            )
        return original(context)

    service = replace(service, ports=replace(service.ports, attempt_preflight=withhold))
    executor, _launches = launcher
    issued = service.admit(request).admission
    assert issued is not None
    run = dispatch(service, issued, replace(executor, identity=request.executor))
    assert not run.effective
    assert (run.observed.phase, run.observed.outcome) == ("finished", "passed")
    repository = service.installation.repository
    refolded = fold(repository.log.splitlines(keepends=True), core_reducers())
    active = refolded.domains["attempts"].attempts[request.attempt]
    assert active.executions[request.execution_id][-1] == run.observed
    assert "core.deliverable.check-effective" not in refolded.domains["evidence"].facts


def test_effective_write_rechecks_live_capture_inside_write_authority(
    deliverable_boundary, monkeypatch
):
    from aitm_core.execution.executor import Executor, ProcessOutcome
    from aitm_core.models.common import CommandResult
    from aitm_core.store.backend import OperationResult
    from aitm_core.verification.spend import EFFECTIVE_EVENT

    service, request, witness, _story = deliverable_boundary
    admission = service.admit(request).admission
    assert admission is not None

    def launch(_request):
        return lambda: ProcessOutcome("passed", "verification-receipt:" + "1" * 64)

    effective = dispatch(service, admission, Executor(request.executor, launch))
    assert effective.effective
    repo = service.installation.repository
    snapshot = repo.tip()

    def fence(anchor, operation, expected, *, ports, categories):
        assert (
            anchor == service.installation
            and expected == snapshot
            and categories is None
        )
        assert operation.intent.kind == EFFECTIVE_EVENT
        witness.live_digest = "b" * 64
        result = ports.write_authorization(operation.owner, operation.change)
        assert not result.allowed and "capture" in result.reason
        return OperationResult(
            CommandResult(
                operation_id=operation.operation_id, local=LocalOutcome.REFUSED
            ),
            expected,
        )

    monkeypatch.setattr(admission_module, "mutate", fence)
    withheld = service._record_effective(admission, effective.observed, lambda: True)
    assert withheld.local == LocalOutcome.REFUSED
    assert repo.tip() == snapshot
    folded = fold(repo.log.splitlines(keepends=True), core_reducers())
    assert EFFECTIVE_EVENT not in folded.domains["evidence"].facts

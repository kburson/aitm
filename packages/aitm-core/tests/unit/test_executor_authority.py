"""Exercise execution claim and result reconciliation with in-memory ports."""

from contextlib import contextmanager, nullcontext
from types import SimpleNamespace

import pytest

from aitm_core.execution import executor
from aitm_core.models.common import CommandResult, LocalOutcome
from aitm_core.models.operations import PreflightOutcome


class Event:
    def __init__(self, phase, **extra):
        self.phase = phase
        self.__dict__.update(extra)

    def model_copy(self, *, update):
        return Event(**(vars(self) | update))


class AdmissionFixture:
    def __init__(self, phase="admitted"):
        self.request = SimpleNamespace(
            story=16,
            binding="holder",
            generation=1,
            session="active-session",
            executor="selected",
        )
        self.admission = SimpleNamespace(
            request=self.request, admission_commit="admitted"
        )
        self.history = [Event(phase)]
        self.observed = []
        self.outcomes = []
        self.take_lock = False
        self.retained = self.admission
        self.view = SimpleNamespace(snapshot=object(), attempt=object())
        self.workspace = SimpleNamespace(lock=self.lock, require=self.require)
        self.installation = SimpleNamespace(
            repository=SimpleNamespace(
                ref="refs/heads/planning",
                tip=lambda: self.view.snapshot,
            )
        )

    @contextmanager
    def lock(self):
        assert not self.take_lock
        self.take_lock = True
        try:
            yield
        finally:
            self.take_lock = False

    def require(self, scope, binding, generation, session):
        assert (scope.story, binding, generation, session) == (
            self.request.story,
            self.request.binding,
            self.request.generation,
            self.request.session,
        )

    def _view(self, request, *, historical):
        assert request is self.request
        return self.view

    def _history(self, view, request):
        assert view is self.view and request is self.request
        return self.history

    def _receipt(self, view, request, fact):
        assert view is self.view and fact is self.history[0] and request is self.request
        return self.retained

    def _check_candidate(self, request, attempt):
        assert request is self.request and attempt is self.view.attempt

    def _build(self, view, request, action, fact, **_):
        assert view is self.view and request is self.request
        return action, fact

    def _commit(self, view, built):
        assert self.take_lock and view is self.view
        action, fact = built
        self.observed.append((action, fact))
        outcome = self.outcomes.pop(0) if self.outcomes else LocalOutcome.COMPLETED
        if outcome == LocalOutcome.COMPLETED:
            self.history.append(fact)
        return SimpleNamespace(
            command=self._result(self.request, outcome, "fixture commit")
        )

    def _published(self, command):
        return command.local == LocalOutcome.COMPLETED

    def _result(self, request, outcome, reason):
        assert request is self.request
        return CommandResult(
            operation_id="execution", local=outcome, evidence=(reason,)
        )


@pytest.fixture
def admission_service(monkeypatch):
    from aitm_core.services import ServicePorts

    service = AdmissionFixture()
    service.ports = ServicePorts()
    monkeypatch.setattr(
        executor,
        "ref_gate",
        lambda *_: nullcontext(SimpleNamespace(before=service.view.snapshot)),
    )
    monkeypatch.setattr(
        executor,
        "_preflight",
        lambda *_: SimpleNamespace(outcome=PreflightOutcome.PASSED),
    )
    return service


@pytest.mark.parametrize(
    ("case", "state", "outcome"),
    [
        ("after finish", "finished", LocalOutcome.COMPLETED),
        ("already requested", "pending", LocalOutcome.COMPLETED),
        ("unretained", "unavailable", LocalOutcome.REFUSED),
        ("corrupt", "unavailable", LocalOutcome.INTEGRITY_ERROR),
    ],
)
def test_cancel_returns_the_retained_state_and_preserves_error_class(
    admission_service, case, state, outcome
):
    service = admission_service
    if case == "unretained":
        service.retained = None
    elif case == "corrupt":

        def read(*_, **__):
            raise ValueError("invalid admission evidence")

        service._view = read
    else:
        service.history.extend(
            (
                Event("started"),
                Event(
                    "finished" if case == "after finish" else "cancel-requested",
                ),
            )
        )
    result = executor.cancel(service, service.admission)
    assert result.state == state and result.command.local == outcome
    assert service.observed == []


@pytest.mark.parametrize(
    ("case", "local", "result_phase"),
    [
        ("different executor", LocalOutcome.REFUSED, None),
        ("claim pending", LocalOutcome.UNAVAILABLE, None),
        ("gate moved", LocalOutcome.REFUSED, None),
        ("launch raised", LocalOutcome.COMPLETED, "uncertain"),
        ("invalid report", LocalOutcome.COMPLETED, "uncertain"),
        ("pending result", LocalOutcome.CONFLICT, None),
        ("recovered conflict", LocalOutcome.COMPLETED, "finished"),
        ("candidate replaced", LocalOutcome.COMPLETED, "finished"),
        ("readback missing", LocalOutcome.COMPLETED, "finished"),
        ("result load failed", LocalOutcome.UNAVAILABLE, None),
    ],
)
def test_dispatch_launch_and_results_preserve_single_use_and_exact_effectiveness(
    admission_service, case, local, result_phase, monkeypatch
):
    service = admission_service
    if case == "claim pending":
        service.outcomes = [LocalOutcome.UNAVAILABLE]
    elif case == "pending result":
        service.outcomes = [
            LocalOutcome.COMPLETED,
            LocalOutcome.CONFLICT,
            LocalOutcome.CONFLICT,
        ]
    elif case == "recovered conflict":
        service.outcomes = [LocalOutcome.COMPLETED, LocalOutcome.CONFLICT]
    elif case == "gate moved":
        monkeypatch.setattr(
            executor,
            "ref_gate",
            lambda *_: nullcontext(SimpleNamespace(before=object())),
        )

    def read(request, *, historical):
        if case == "result load failed" and historical:
            raise OSError("result load failed")
        if case == "readback missing" and service.observed and not historical:
            if service.observed[-1][0] == "core.execution.observe":
                service.history[-1] = Event("finished", outcome="other")
        return AdmissionFixture._view(service, request, historical=historical)

    def qualify(request, attempt):
        if case == "candidate replaced" and service.history[-1].phase == "finished":
            raise ValueError("candidate provenance changed")
        AdmissionFixture._check_candidate(service, request, attempt)

    service._view = read
    service._check_candidate = qualify
    started = []

    def launch(request):
        assert service.take_lock and request is service.request
        started.append(request)
        if case == "launch raised":
            raise RuntimeError("launch acknowledgement lost")

        def await_process():
            assert not service.take_lock
            if case == "invalid report":
                return object()
            return executor.ProcessOutcome("passed", "transport-proof")

        return await_process

    identity = "other" if case == "different executor" else "selected"
    result = executor.dispatch(
        service, service.admission, executor.Executor(identity, launch)
    )
    assert result.command.local == local
    assert (
        result.observed.phase if result.observed is not None else None
    ) == result_phase
    assert result.effective is (case == "recovered conflict")
    no_launch = {"different executor", "claim pending", "gate moved"}
    assert started == ([] if case in no_launch else [service.request])
    if case in {"pending result", "recovered conflict"}:
        assert [action for action, _ in service.observed] == [
            "core.execution.start",
            "core.execution.observe",
            "core.execution.observe",
        ]


@pytest.mark.parametrize("case", ["invalid proof", "unlaunched", "stale holder"])
def test_observe_result_never_launches_or_qualifies_missing_current_authority(
    admission_service, case
):
    service = admission_service

    def stale(*_):
        raise executor.BindingConflict("stale holder")

    if case == "stale holder":
        service.workspace.require = stale
    proof = " " if case == "invalid proof" else "transport-proof"
    result = executor.observe_result(
        service, service.admission, executor.ProcessOutcome("passed", proof)
    )
    assert result.command.local == LocalOutcome.REFUSED and not result.effective
    assert service.observed == []

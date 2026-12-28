import pytest
from aitm_core.providers.housekeeping import Hold
from test_configured import terminal

from aitm_github.signoff_batch import SignoffBatch


def test_restart_after_second_field_and_completed_retry(tmp_path):
    s, project, port = terminal()
    sent = []
    pending = tmp_path / "pending.json"

    def write(*args):
        project.exchange(project.d.primary, *args)
        sent.append(args[1])
        if len(sent) == 2:
            raise TimeoutError

    targets = {"actual": 0.25, "actual-coverage": "Verified", "disposition": "del"}

    def attempt():
        b = SignoffBatch(port.host.board, s, "d", "z", pending, write)
        b.apply(targets)
        return b

    with pytest.raises(TimeoutError):
        attempt()
    assert len(sent) == 2 and pending.exists()
    recovered = attempt()
    assert len(sent) == 3
    assert recovered.audit["actual"]["before"] is None
    assert recovered.audit["actual-coverage"]["after"] == "Verified"
    recovered.finish()
    assert project.closed and len(sent) == 5
    attempt().finish()
    assert len(sent) == 5


def test_ignored_field_prevents_closure(tmp_path):
    s, project, port = terminal()
    batch = SignoffBatch(
        port.host.board, s, "d", "z", tmp_path / "pending.json", lambda *args: None
    )
    with pytest.raises(Hold):
        batch.apply({"actual": 1.0})
    assert not project.closed


def test_only_verified_terminal_values_complete_projection(tmp_path):
    from dataclasses import replace

    from aitm_core.housekeeping.audit import audit
    from aitm_core.services import ServicePorts

    s, project, port = terminal()
    sent = []

    def send(*args):
        sent.append(args)
        if len(sent) == 1:
            project.exchange(project.d.primary, *args)

    batch = SignoffBatch(port.host.board, s, "d", "z", tmp_path / "pending.json", send)
    port.host.native.drift_decisions = lambda scope: ()
    host = replace(port, host=replace(port.host, batch=batch))
    batch.apply({})
    project.ready = True
    with pytest.raises(Hold):
        host.finish(s, host.operation)
    assert project.closed and batch.status == "d"
    batch.send = lambda *args: project.exchange(project.d.primary, *args)
    assert host.finish(s, host.operation)
    assert audit(s, ServicePorts(housekeeping=host)).ok
    project.ready = False
    assert host.finish(s, host.operation)
    batch.published()
    assert not batch.pending.exists()

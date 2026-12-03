"""Check process identity and denied cleanup without launching a process."""

from contextlib import ExitStack
from io import BytesIO
from types import SimpleNamespace

import pytest

from aitm_core.verification import process as adapter


def running_process(monkeypatch, events):
    def signal(group, _signal):
        events.append(("signal", group))
        raise PermissionError("group cleanup was denied")

    monkeypatch.setattr(adapter.os, "killpg", signal)
    resources = ExitStack()
    resources.callback(events.append, "closed")
    process = SimpleNamespace(
        pid=42,
        returncode=0,
        kill=lambda: events.append("kill"),
        wait=lambda *, timeout: events.append("wait"),
    )
    return adapter._RunningProcess(process, resources, BytesIO(), BytesIO(), 30, 8)


def test_missing_waitable_leader_prevents_group_signal(monkeypatch):
    events = []
    running = running_process(monkeypatch, events)

    def missing(pid):
        assert pid == 42
        raise ChildProcessError("already reaped")

    monkeypatch.setattr(adapter, "_exited", missing)
    with pytest.raises(ChildProcessError, match="already reaped"):
        running.discard()
    running.discard()
    assert events == ["wait", "closed"]


def test_darwin_permission_error_with_live_group_prevents_success(monkeypatch):
    events = []
    running = running_process(monkeypatch, events)
    monkeypatch.setattr(running, "_capture", lambda: None)
    monkeypatch.setattr(adapter, "_exited", lambda _pid: True)
    monkeypatch.setattr(adapter, "sys", SimpleNamespace(platform="darwin"))
    monkeypatch.setattr(adapter, "_darwin_group_empty", lambda _pid: False)

    with pytest.raises(PermissionError, match="group cleanup was denied"):
        running.finish()
    running.discard()
    assert events == [("signal", 42), "kill", "wait", "closed"]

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
    with pytest.raises(adapter.ProcessCleanupUnconfirmed, match="already reaped"):
        running.discard()
    with pytest.raises(adapter.ProcessCleanupUnconfirmed, match="already reaped"):
        running.discard()
    assert events == ["closed"]


def test_darwin_permission_error_with_live_group_prevents_success(monkeypatch):
    events = []
    running = running_process(monkeypatch, events)
    monkeypatch.setattr(running, "_capture", lambda: None)
    monkeypatch.setattr(adapter, "_exited", lambda _pid: True)
    monkeypatch.setattr(adapter, "sys", SimpleNamespace(platform="darwin"))
    monkeypatch.setattr(adapter, "_darwin_group_empty", lambda _pid: False)

    with pytest.raises(
        adapter.ProcessCleanupUnconfirmed, match="group cleanup was denied"
    ):
        running.finish()
    with pytest.raises(
        adapter.ProcessCleanupUnconfirmed, match="group cleanup was denied"
    ):
        running.discard()
    assert events == [("signal", 42), "closed"]


def test_cleanup_observes_quiescence_before_reaping_leader(monkeypatch):
    events = []
    running = running_process(monkeypatch, events)
    monkeypatch.setattr(adapter, "_exited", lambda _pid: True)
    monkeypatch.setattr(adapter.os, "killpg", lambda *_: events.append("signal"))
    monkeypatch.setattr(adapter, "sleep", lambda _: None)
    observations = iter([False, False, True])

    def observe(*_):
        empty = next(observations)
        events.append(("quiescent", empty))
        return empty

    monkeypatch.setattr(adapter, "_group_empty", observe)
    running.discard()
    running.discard()
    assert events == [
        "signal",
        ("quiescent", False),
        ("quiescent", False),
        ("quiescent", True),
        "wait",
        "closed",
    ]


def test_cleanup_deadline_preserves_unconfirmed_outcome_without_reaping(monkeypatch):
    events = []
    running = running_process(monkeypatch, events)
    monkeypatch.setattr(adapter, "_exited", lambda _pid: True)
    monkeypatch.setattr(adapter.os, "killpg", lambda *_: events.append("signal"))
    clock = iter((0, 5))
    monkeypatch.setattr(adapter, "monotonic", lambda: next(clock))
    monkeypatch.setattr(adapter, "_group_empty", lambda *_: False)

    for _ in range(2):
        with pytest.raises(adapter.ProcessCleanupUnconfirmed, match="did not stop"):
            running.discard()
    assert events == ["signal", "closed"]

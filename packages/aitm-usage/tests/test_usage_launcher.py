"""Exact host invocation contract for the installed Usage launcher."""

import subprocess
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from aitm_usage import usage_launcher


def test_probe_uses_the_owned_executable_and_isolated_mode(monkeypatch):
    calls = Mock(return_value=subprocess.CompletedProcess([], 0, "fixture\n", ""))
    monkeypatch.setattr(usage_launcher.subprocess, "run", calls)
    launcher = usage_launcher.NativeUsageLauncher()
    interpreter = Path("/fixture/python")
    console = Path("/fixture/aitm-usage")
    assert (
        launcher.probe_python(interpreter, ("-c", "fixture"), 120).stdout == "fixture\n"
    )
    assert launcher.probe_console(console, 10).stdout == "fixture\n"
    first, second = calls.call_args_list
    assert first.args == ([str(interpreter), "-I", "-S", "-B", "-c", "fixture"],)
    assert second.args == ([str(console), "--version"],)
    for call, seconds in ((first, 120), (second, 10)):
        assert call.kwargs == {
            "env": {"LC_ALL": "C", "PATH": "/usr/bin:/bin"},
            "capture_output": True,
            "text": True,
            "timeout": seconds,
        }


def test_owner_inherits_only_the_selected_lease_and_detaches(monkeypatch):
    started = Mock()
    monkeypatch.setattr(usage_launcher.subprocess, "Popen", started)
    launcher = usage_launcher.NativeUsageLauncher()
    assert (
        launcher.start_owner(Path("/fixture/private"), "fixture.label", 41)
        is started.return_value
    )
    (argv,), kwargs = started.call_args
    assert argv[1:3] == ["-I", "-c"]
    assert argv[-3:] == ["/fixture/private", "fixture.label", "41"]
    assert kwargs == {
        "env": {"LC_ALL": "C", "PATH": "/usr/bin:/bin"},
        "stdin": subprocess.DEVNULL,
        "stdout": subprocess.DEVNULL,
        "stderr": subprocess.DEVNULL,
        "start_new_session": True,
        "pass_fds": (41,),
    }


def test_child_stop_waits_and_escalates_only_when_needed():
    child = Mock()
    child.poll.return_value = None
    child.wait.side_effect = [subprocess.TimeoutExpired("fixture", 4), 0]
    usage_launcher.NativeUsageLauncher().stop_child(child, 4)
    assert [call[0] for call in child.method_calls] == [
        "poll",
        "terminate",
        "wait",
        "kill",
        "wait",
    ]


def test_unsupported_owner_host_refuses_before_process_start(monkeypatch):
    monkeypatch.setattr(usage_launcher, "os", SimpleNamespace(name="nt"))
    popen = Mock()
    monkeypatch.setattr(usage_launcher.subprocess, "Popen", popen)
    with pytest.raises(OSError, match="requires POSIX descriptor inheritance"):
        usage_launcher.NativeUsageLauncher().start_owner(
            Path("/fixture/private"), "fixture.label", 41
        )
    popen.assert_not_called()

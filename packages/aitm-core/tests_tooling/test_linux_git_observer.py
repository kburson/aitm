import subprocess
from pathlib import Path

import pytest
from tools.ci.linux_git_observer import (
    GitBinary,
    GitProcessObserver,
    ObservationUnavailable,
    Phase,
    PhaseLedger,
    observe_starts,
    read_processes,
)

GIT = GitBinary(Path("/usr/bin/git"), "git version 2.test", "a" * 64)
NODE = "b" * 64


def traces(directory, **logs):
    for pid, lines in logs.items():
        (directory / f"process.{pid.removeprefix('p')}").write_text(
            lines.strip() + "\n"
        )
    return read_processes(directory)


def test_git_only_counts_successful_selected_images_and_binds_late_children(tmp_path):
    processes = traces(
        tmp_path,
        p10="""
10.000000 execve("/usr/bin/python3", ["git"], 0x0) = 0
10.000002 execve("/usr/bin/git", ["/usr/bin/git"], 0x0) = -1 ENOENT (No such file or directory)
11.000001 vfork( <unfinished ...>
11.000009 <... vfork resumed>) = 11
12.000002 +++ exited with 0 +++
""",
        p11="""
11.000002 execve("/usr/bin/env", ["env"], 0x0) = 0
12.000010 execve("/usr/bin/git", ["private argument"], 0x0) = 0
12.000011 clone(child_stack=NULL, flags=SIGCHLD) = 2 /* 12 in strace's PID NS */
12.000020 +++ exited with 4 +++
""",
        p12="""
12.000012 execve("/usr/bin/git", ["git"], 0x0) = 0
12.000013 +++ killed by SIGPIPE +++
""",
    )
    ledger = PhaseLedger(
        10,
        (Phase(11_000_000, "call", NODE), Phase(12_000_000, "drain")),
        0,
    )
    result = observe_starts(processes, ledger, (GIT,))
    assert result.exec_failures == 1
    assert [
        (event.phase, event.node, event.git_descendant, event.exit)
        for event in result.starts
    ] == [
        ("call", NODE, False, "exit:4"),
        ("call", NODE, True, "signal:SIGPIPE"),
    ]
    assert "private argument" not in repr(result)


def test_worker_thread_has_no_stale_test_phase_for_later_child(tmp_path):
    processes = traces(
        tmp_path,
        p10="""
10.000000 execve("/usr/bin/python3", ["python3"], 0x0) = 0
10.000001 clone(child_stack=0x0, flags=CLONE_VM|CLONE_THREAD) = 11
12.000020 +++ exited with 0 +++
""",
        p11="""
11.000002 clone(child_stack=NULL, flags=SIGCHLD) = 12
12.000010 +++ exited with 0 +++
""",
        p12="""
11.000003 execve("/usr/bin/git", ["git"], 0x0) = 0
11.000010 +++ exited with 0 +++
""",
    )
    ledger = PhaseLedger(10, (Phase(11_000_000, "teardown", NODE),), 0)
    assert observe_starts(processes, ledger, (GIT,)).starts[0].phase == "teardown"


@pytest.mark.parametrize(
    "log",
    [
        '10.000000 execve("/usr/bin/git", ["git"], 0x0) = 0',
        "10.000000 clone(child_stack=NULL, flags=SIGCHLD) = 11",
        '10.000000 execveat(3, "", ["git"], 0x0, AT_EMPTY_PATH) = 0',
        '10.000000 execve("/tmp/git", ["git"], 0x0) = 0',
        '10.000000 execve("/usr/bin/git", ["git"], 0x0 <unfinished ...>',
        '10.000000 execve("/usr/bin/git"..., ["git"], 0x0) = 0',
        '10.000000 execve("git", ["git"], 0x0) = 0',
    ],
)
def test_incomplete_or_ambiguous_trace_refuses(tmp_path, log):
    with pytest.raises(ObservationUnavailable):
        (tmp_path / "process.10").write_text(log + "\n")
        processes = read_processes(tmp_path)
        observe_starts(processes, PhaseLedger(10, (), 0), (GIT,))


def test_exec_on_an_unattributed_process_refuses(tmp_path):
    processes = traces(
        tmp_path,
        p10="""
10.000000 execve("/usr/bin/python3", ["python3"], 0x0) = 0
12.000020 +++ exited with 0 +++
""",
        p11="""
11.000003 execve("/usr/bin/git", ["git"], 0x0) = 0
11.000010 +++ exited with 0 +++
""",
    )
    with pytest.raises(ObservationUnavailable, match="unattributed"):
        observe_starts(processes, PhaseLedger(10, (), 0), (GIT,))


def test_observer_deadline_refuses_to_qualify_an_undrained_tree(tmp_path, monkeypatch):
    def times_out(argv, **kwargs):
        assert "--kill-on-exit" in argv
        assert kwargs["timeout"] == 3
        raise subprocess.TimeoutExpired(argv, 3)

    monkeypatch.setattr(subprocess, "run", times_out)
    observer = GitProcessObserver(
        tmp_path, Path("/usr/bin/true"), Path("/usr/bin/true")
    )
    with pytest.raises(ObservationUnavailable, match="did not drain within 3 seconds"):
        observer.trace(["test_never_exits.py"], GIT, [], False, 3)

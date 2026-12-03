import os
import subprocess
from hashlib import sha256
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


def test_selected_hardlink_and_independently_pinned_helper_count_as_git(tmp_path):
    binary_path = tmp_path / "git"
    binary_path.write_bytes(b"fixture selected image")
    binary_path.chmod(0o700)
    alias = tmp_path / "git-receive-pack"
    alias.hardlink_to(binary_path)
    separate = tmp_path / "git-upload-pack"
    separate.write_bytes(b"fixture distinct image")
    separate.chmod(0o700)
    selected_digest = sha256(binary_path.read_bytes()).hexdigest()
    separate_digest = sha256(separate.read_bytes()).hexdigest()
    binary = GitBinary(binary_path, "git version 2.fixture", selected_digest)
    observer = GitProcessObserver(tmp_path, binary_path, Path("/usr/bin/true"))
    helpers = observer.helper_images(binary, (alias,), ((separate, separate_digest),))

    processes = traces(
        tmp_path,
        p10="""
10.000000 execve("/usr/bin/python3", ["python3"], 0x0) = 0
10.000005 vfork() = 11
11.000000 +++ exited with 0 +++
""",
        p11=f"""
10.000006 execve("{alias}", ["fixture"], 0x0) = 0
10.000007 vfork() = 12
10.000010 +++ exited with 0 +++
""",
        p12=f"""
10.000008 execve("{separate}", ["fixture"], 0x0) = 0
10.000009 +++ exited with 0 +++
""",
    )
    ledger = PhaseLedger(10, (Phase(10_000_001, "setup", NODE),), 0)
    assert [
        (start.executable, start.binary, start.phase, start.git_descendant)
        for start in observe_starts(
            processes, ledger, (binary,), helpers=helpers
        ).starts
    ] == [
        (str(alias), selected_digest, "setup", False),
        (str(separate), separate_digest, "setup", True),
    ]
    with pytest.raises(ObservationUnavailable, match="unclassified"):
        observe_starts(processes, ledger, (binary,))
    with pytest.raises(ObservationUnavailable, match="conflict"):
        observe_starts(processes, ledger, (binary,), (separate,), helpers=helpers)
    with pytest.raises(ObservationUnavailable, match="identities"):
        observer.helper_images(binary, (separate,), ())
    with pytest.raises(ObservationUnavailable, match="digest"):
        observer.helper_images(binary, (), ((separate, selected_digest),))
    separate.write_bytes(binary_path.read_bytes())
    with pytest.raises(ObservationUnavailable, match="identities"):
        observer.helper_images(binary, (separate,), ())
    (copy,) = observer.helper_images(binary, (), ((separate, selected_digest),))
    assert copy.inode != helpers[0].inode
    assert copy.sha256 == helpers[0].sha256


def test_trace_uses_only_selected_runtime_and_explicit_checkout_import_roots(
    tmp_path, monkeypatch
):
    (tmp_path / "tools/ci").mkdir(parents=True)
    monkeypatch.setenv("PYTHONPATH", "/untrusted/site")
    monkeypatch.setenv("PATH", "/untrusted/bin")

    def times_out(argv, **kwargs):
        environment = kwargs["env"]
        assert environment["PYTHONPATH"].split(os.pathsep) == [
            str(tmp_path),
            str(tmp_path / "tools/ci"),
        ]
        assert environment["PATH"].split(os.pathsep)[0] == str(GIT.path.parent)
        assert "/untrusted" not in repr(environment)
        raise subprocess.TimeoutExpired(argv, 1)

    monkeypatch.setattr(subprocess, "run", times_out)
    observer = GitProcessObserver(
        tmp_path, Path("/usr/bin/true"), Path("/usr/bin/true")
    )
    with pytest.raises(ObservationUnavailable, match="did not drain"):
        observer.trace([], GIT, (), False, 1, import_roots=(".", "tools/ci"))
    with pytest.raises(ObservationUnavailable, match="checkout import"):
        observer.trace([], GIT, (), False, 1, import_roots=("../",))

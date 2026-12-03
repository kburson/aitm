import json
import os
import subprocess
import sys
from hashlib import sha256
from pathlib import Path
from types import SimpleNamespace

import pytest
from tools.ci import linux_git_observer
from tools.ci.linux_git_observer import (
    GitBinary,
    GitProcessObserver,
    Observation,
    ObservationUnavailable,
    Phase,
    PhaseLedger,
    observe_starts,
    read_processes,
)

GIT = GitBinary(Path("/usr/bin/git"), "git version 2.test", "a" * 64, 1, 1)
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
    primary_info = binary_path.stat()
    binary = GitBinary(
        binary_path,
        "git version 2.fixture",
        selected_digest,
        primary_info.st_dev,
        primary_info.st_ino,
    )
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


@pytest.mark.parametrize(
    "mutation",
    ("selected-rebind", "selected-alias-rebind", "helper-rebind", "helper-bytes"),
)
def test_changed_image_during_drain_cannot_yield_observed_receipt(
    tmp_path, monkeypatch, mutation
):
    def executable(path, data):
        path.write_bytes(data)
        path.chmod(0o700)
        return path

    primary = executable(tmp_path / "git", b"selected Git")
    alias = tmp_path / "selected-git"
    alias.symlink_to(primary)
    helper = executable(tmp_path / "git-upload-pack", b"pinned helper")
    pin = sha256(helper.read_bytes()).hexdigest()
    replacement = tmp_path / "replacement"
    drained = False

    def trace(self, *_args, **_kwargs):
        nonlocal drained
        drained = True
        if mutation == "selected-rebind":
            executable(replacement, primary.read_bytes()).replace(primary)
        elif mutation == "selected-alias-rebind":
            executable(replacement, primary.read_bytes())
            alias.unlink()
            alias.symlink_to(replacement)
        elif mutation == "helper-rebind":
            executable(replacement, helper.read_bytes()).replace(helper)
        else:
            helper.write_bytes(b"changed helper")
        return Observation((), 0, 1)

    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(
        linux_git_observer, "sys", SimpleNamespace(platform="linux", stderr=sys.stderr)
    )
    monkeypatch.setattr(linux_git_observer.os, "geteuid", lambda: 1001)
    monkeypatch.setattr(
        GitProcessObserver, "git_fact", lambda *_: "git version 2.fixture"
    )
    monkeypatch.setattr(
        GitProcessObserver, "identity", lambda _, commit: {"commit": commit}
    )
    monkeypatch.setattr(GitProcessObserver, "trace", trace)
    receipt = tmp_path / "receipt.json"
    assert (
        linux_git_observer.main(
            [
                "--git",
                str(alias),
                "--strace",
                "/usr/bin/true",
                "--source",
                "a" * 40,
                "--pin-git-helper",
                str(helper),
                pin,
                "--witness",
                "changed-image-fixture",
                "--output",
                str(receipt),
                "--",
                "test_fixture.py",
            ]
        )
        == 2
    )
    assert drained
    document = json.loads(receipt.read_bytes())
    assert document["status"] == "unqualified"
    assert "starts" not in document


@pytest.mark.parametrize(
    "mutation",
    [
        "valid",
        "wrong-cwd",
        "changed-cwd",
        "fd-cwd",
        "namespace",
        "rename-path",
        "shared-fs",
        "shared-fds",
        "wrong-relative",
        "execveat",
        "wrong-script",
        "late-script",
        "wrong-phase",
        "missing-shell",
    ],
)
def test_r02_scope_resolves_only_exact_relative_hook(tmp_path, mutation):
    checkout = tmp_path / "test_hook_chain0" / "checkout"
    hook = checkout / "custom hooks" / "pre-push"
    hook.parent.mkdir(parents=True)
    expected = b'#!/bin/sh\n# AITM Core managed hook v1\nexec /usr/bin/python3 -m aitm_core.setup.hooks pre-push "$0" "$@"\n'
    hook.write_bytes(b"wrong script" if mutation == "wrong-script" else expected)
    hook.chmod(0o700)
    logs = tmp_path / "trace"
    logs.mkdir()
    offset = -1 if mutation == "late-script" else 1
    before = (hook.stat().st_ctime_ns // 1_000_000_000) + offset
    cwd = tmp_path if mutation == "wrong-cwd" else checkout
    child = []
    if mutation == "changed-cwd":
        child.append(f'{before}.000007 chdir("{tmp_path}") = 0')
    if mutation == "fd-cwd":
        child.append(f"{before}.000007 fchdir(5) = 0")
    if mutation == "namespace":
        child.append(f"{before}.000007 unshare(CLONE_NEWNS) = 0")
    if mutation == "rename-path":
        child.append(f'{before}.000007 rename("{checkout}", "{checkout}.moved") = 0')
    relative = (
        "./custom hooks/pre-push"
        if mutation == "wrong-relative"
        else "custom hooks/pre-push"
    )
    executable = f'execve("{relative}", ["hook"], 0x0)'
    if mutation == "execveat":
        executable = f'execveat(5, "{relative}", ["hook"], 0x0, 0)'
    child += [
        f"{before}.000008 {executable} = 0",
        f'{before}.000009 execve("/usr/bin/python3", ["python3"], 0x0) = 0',
        f"{before}.000010 +++ exited with 17 +++",
    ]
    flags = {"shared-fs": "CLONE_FS|SIGCHLD", "shared-fds": "CLONE_FILES|SIGCHLD"}
    parent = [
        f'{before}.000004 chdir("{cwd}") = 0',
        f'{before}.000005 execve("/usr/bin/git", ["git"], 0x0) = 0',
        f"{before}.000006 clone(child_stack=NULL, flags={flags.get(mutation, 'SIGCHLD')}) = 12",
        f"{before}.000011 +++ exited with 1 +++",
    ]
    controller = [
        f'{before}.000001 execve("/usr/bin/python3", ["python3"], 0x0) = 0',
        f"{before}.000003 vfork() = 11",
        f"{before}.000012 +++ exited with 0 +++",
    ]
    for pid, lines in enumerate((controller, parent, child), 10):
        (logs / f"process.{pid}").write_text("\n".join(lines) + "\n")
    node = (
        NODE
        if mutation == "wrong-phase"
        else sha256(linux_git_observer._R02_NODE.encode()).hexdigest()
    )
    ledger = PhaseLedger(10, (Phase(before * 1_000_000 + 2, "call", node),), 0)
    allowed = (Path("/usr/bin/python3"),)
    if mutation != "missing-shell":
        allowed += (Path("/bin/sh"),)

    def observe():
        return observe_starts(
            read_processes(logs, r02_fixture=True),
            ledger,
            (GIT,),
            allowed,
            r02_hook=hook,
            r02_python=Path("/usr/bin/python3"),
        )

    if mutation == "valid":
        result = observe()
        assert len(result.starts) == 1
        assert result.starts[0].phase == "call"
        with pytest.raises(ObservationUnavailable):
            read_processes(logs)
    else:
        with pytest.raises(ObservationUnavailable):
            observe()

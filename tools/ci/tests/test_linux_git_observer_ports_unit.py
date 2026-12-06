"""Prove Linux observer behavior with in-memory trace and runtime ports."""

import json
import os
import stat
from contextlib import nullcontext
from io import BytesIO
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from tools.ci import linux_git_observer as linux

CHECKOUT = Path("/checkout")
GIT = Path("/runtime/git")
TRACER = Path("/runtime/strace")
HELPER = Path("/runtime/git-upload-pack")
COMMIT = "a" * 40
TREE = "b" * 40
DIGEST = "d" * 64
BINARY = linux.GitBinary(GIT, "git version 2.45", DIGEST, 1, 2)
LEDGER = linux.PhaseLedger(
    10, (linux.Phase(1, "collection"), linux.Phase(20, "drain")), 0
)
EXIT = "10.000200 +++ exited with 0 +++"
OBSERVATION = linux.Observation((), 0, 1)


@pytest.mark.parametrize(
    ("lines", "message"),
    [
        (["not a timestamp"], "invalid trace record"),
        ([EXIT, "10.000250 fork() = -1"], "invalid trace record"),
        (["10.000203 fork() = -1", EXIT], "nonmonotonic trace"),
        (
            ["10.000101 fork( <unfinished ...>", "10.000102 fork( <unfinished ...>"],
            "nested unfinished",
        ),
        (["10.000101 <... fork resumed>) = 42"], "unpaired resumed"),
        (
            ["10.000101 fork( <unfinished ...>", "10.000102 <... vfork resumed>) = 42"],
            "unexpected resumed",
        ),
        (
            ["10.000101 fork( <unfinished ...>", "10.000102 fork() = 41"],
            "no continuation",
        ),
        (["10.000101 read(0) = 0"], "unsupported process syscall"),
        (
            ['10.000101 execve("/bad\\x01", [], []) = 0'],
            "unsupported execution path encoding",
        ),
        (
            ["10.000101 fork() = 41 /* unrecognized namespace */"],
            "unknown process namespace",
        ),
    ],
)
def test_strace_parser_refuses_incomplete_or_ambiguous_process_records(lines, message):
    with pytest.raises(linux.ObservationUnavailable, match=message):
        linux._process("\n".join(lines))


def test_strace_parser_pairs_resumptions_and_uses_translated_process_ids():
    records = [
        "10.000100 --- SIGCHLD {si_signo=SIGCHLD} ---",
        "10.000101 fork( <unfinished ...>",
        "10.000110 <... fork resumed>) = 41 /* 48 in strace's PID NS */",
        "10.000120 vfork() = -1 EAGAIN",
        '10.000125 chdir("/checkout") = -1 ENOENT',
        '10.000140 unlinkat(4, "expired", 0) = 0',
        EXIT,
    ]
    assert linux._process("\n".join(records), r02_fixture=True) == linux.Process(
        (), (linux.Fork(10_000_101, 48, False),), 0, "exit:0"
    )


@pytest.mark.parametrize(
    "mode",
    ["invalid-name", "oversized", "truncated", "invalid-encoding", "missing", "valid"],
)
def test_trace_files_require_complete_regular_bounded_data(monkeypatch, mode):
    name = "process.bad" if mode == "invalid-name" else "process.42"
    file = Mock(name="trace")
    file.name = name
    file.is_file.return_value = True
    file.is_symlink.return_value = False
    file.stat.return_value = SimpleNamespace(
        st_size=1024 if mode == "oversized" else 20
    )
    file.read_text.return_value = EXIT if mode == "truncated" else EXIT + "\n"
    if mode == "invalid-encoding":
        file.read_text.side_effect = UnicodeDecodeError(
            "ascii", b"\xff", 0, 1, "invalid"
        )
    directory = Mock()
    directory.glob.return_value = [] if mode == "missing" else [file]
    monkeypatch.setattr(linux, "_MAX_TRACE_BYTES", 64)
    expected = {
        "invalid-name": "invalid trace file",
        "oversized": "trace exceeds",
        "truncated": "truncated process trace",
        "invalid-encoding": "invalid trace encoding",
        "missing": "missing process trace",
    }.get(mode)
    if expected:
        with pytest.raises(linux.ObservationUnavailable, match=expected):
            linux.TraceFiles.processes(directory)
    else:
        assert linux.TraceFiles.processes(directory) == {
            42: linux.Process((), (), 0, "exit:0")
        }
    directory.glob.assert_called_once_with("process.*")


@pytest.mark.parametrize("mode", ["malformed", "invalid", "valid"])
def test_phase_ledger_requires_ordered_typed_marks(monkeypatch, mode):
    data = {
        "pid": True if mode == "invalid" else 10,
        "exit_code": 0,
        "marks": [{"micros": 1, "name": "collection"}, {"micros": 20, "name": "drain"}],
    }
    read = Mock(return_value=b"{" if mode == "malformed" else json.dumps(data).encode())
    monkeypatch.setattr(Path, "read_bytes", read)
    path = Path("/phases.json")
    if mode == "valid":
        assert linux.TraceFiles.ledger(path) == LEDGER
    else:
        with pytest.raises(
            linux.ObservationUnavailable,
            match="invalid phase ledger|missing or malformed",
        ):
            linux.TraceFiles.ledger(path)
    read.assert_called_once_with()


@pytest.mark.parametrize(
    ("mode", "refusal"),
    [
        ("duplicate-descendant", "ambiguous or missing process descendant"),
        ("phase-overlap", "overlaps phase boundary"),
        ("exit-mismatch", "pytest and trace exit disagree"),
        ("helper-conflict", "executable identities conflict"),
        ("relative-image", "unresolved exec path"),
        ("invalid-ancestry", "invalid process ancestry"),
    ],
)
def test_observation_refuses_unproven_process_trees(monkeypatch, mode, refusal):
    monkeypatch.setattr(Path, "resolve", lambda self: self)
    leaf = linux.Process((linux.Exec(12, GIT),), (), 0, "exit:0")
    root = linux.Process((), (linux.Fork(10, 11, False),), 0, "exit:0")
    ledger, helpers = LEDGER, ()
    if mode == "duplicate-descendant":
        root = linux.Process((), root.forks * 2, 0, "exit:0")
    elif mode == "phase-overlap":
        ledger = linux.PhaseLedger(10, (linux.Phase(10, "collection"),), 0)
    elif mode == "exit-mismatch":
        root = linux.Process((), root.forks, 0, "exit:3")
    elif mode == "helper-conflict":
        helpers = (linux.GitHelper(HELPER, GIT, "2" * 64, 1, 3, "digest-pin"),)
    elif mode == "relative-image":
        leaf = linux.Process((linux.Exec(12, Path("git")),), (), 0, "exit:0")
    else:
        root = linux.Process((), (linux.Fork(13, 11, False),), 0, "exit:0")
    with pytest.raises(linux.ObservationUnavailable, match=refusal):
        linux.observe_starts(
            {10: root, 11: leaf}, ledger, (BINARY,), (), helpers=helpers
        )


@pytest.fixture
def runtime(monkeypatch):
    filesystem = Mock(spec=os)
    filesystem.access.return_value = True
    filesystem.X_OK = os.X_OK
    filesystem.pathsep = ":"
    filesystem.defpath = "/usr/bin:/bin"
    filesystem.devnull = "/dev/null"
    filesystem.environ = {"HOME": "/test", "GH_TOKEN": "fake"}
    monkeypatch.setattr(linux, "os", filesystem)
    monkeypatch.setattr(Path, "resolve", lambda self, *, strict: self)
    monkeypatch.setattr(Path, "is_file", lambda self: True)
    return linux.GitProcessObserver(CHECKOUT, GIT, TRACER)


def test_runtime_rejects_nonexecutable_binary(runtime):
    linux.os.access.return_value = False
    with pytest.raises(
        linux.ObservationUnavailable, match="selected runtime is not executable"
    ):
        linux.GitProcessObserver(CHECKOUT, GIT, TRACER)


@pytest.mark.parametrize(
    "mode", ["valid", "invalid-version", "nonexecutable", "changed-path"]
)
def test_git_binary_pins_the_opened_executable_and_selected_version(
    runtime, monkeypatch, mode
):
    class ImageStream(BytesIO):
        def fileno(self):
            return 3

    body = b"runtime"
    filesystem = linux.os
    for flag in ("O_RDONLY", "O_NONBLOCK", "O_NOFOLLOW"):
        setattr(filesystem, flag, getattr(os, flag))
    filesystem.open.return_value = 3
    stream = ImageStream(body)
    filesystem.fdopen.return_value = stream
    filesystem.fstat.return_value = SimpleNamespace(
        st_mode=stat.S_IFREG | (0o700 if mode != "nonexecutable" else 0o600),
        st_dev=1,
        st_ino=2,
    )
    version = b"rubbish\n" if mode == "invalid-version" else b"git version 2.45\n"
    launch = Mock(return_value=SimpleNamespace(stdout=version))
    monkeypatch.setattr(linux.subprocess, "run", launch)
    if mode == "changed-path":
        monkeypatch.setattr(
            Path, "resolve", lambda self, *, strict: TRACER if self == GIT else self
        )
    refusal = {
        "invalid-version": "invalid Git version",
        "nonexecutable": "not a regular executable",
        "changed-path": "selected Git path changed",
    }.get(mode)

    if refusal:
        with pytest.raises(linux.ObservationUnavailable, match=refusal):
            runtime.binary()
    else:
        from hashlib import sha256

        assert runtime.binary() == linux.GitBinary(
            GIT, "git version 2.45", sha256(body).hexdigest(), 1, 2
        )

    if mode in {"valid", "invalid-version"}:
        launch.assert_called_once_with(
            (str(GIT), "--version"),
            cwd=CHECKOUT,
            env={
                "PATH": "/usr/bin:/bin",
                "GIT_CONFIG_GLOBAL": "/dev/null",
                "GIT_CONFIG_NOSYSTEM": "1",
            },
            capture_output=True,
            check=True,
            timeout=10,
        )
    else:
        launch.assert_not_called()
    if mode == "changed-path":
        filesystem.open.assert_not_called()
        stream.close()
    else:
        assert stream.closed


@pytest.mark.parametrize("directory", ["/runtime/exec", "relative"])
def test_transport_helpers_are_bound_to_absolute_selected_directory(runtime, directory):
    runtime.git_fact = Mock(return_value=directory)
    if directory == "relative":
        with pytest.raises(linux.ObservationUnavailable, match="helper directory"):
            runtime.file_transport_helpers()
    else:
        assert runtime.file_transport_helpers() == tuple(
            Path(directory) / name
            for name in ("git", "git-upload-pack", "git-receive-pack")
        )
    runtime.git_fact.assert_called_once_with("--exec-path")


@pytest.mark.parametrize(
    "mode",
    ["duplicate", "relative", "pin", "alias-mismatch", "digest-mismatch", "valid"],
)
def test_helper_images_require_unambiguous_selected_identity(runtime, mode):
    alias = HELPER
    aliases = (alias,) if mode in {"duplicate", "alias-mismatch", "valid"} else ()
    pins = {
        "duplicate": ((alias, DIGEST),),
        "relative": ((Path("git-helper"), DIGEST),),
        "pin": ((alias, "wrong"),),
        "digest-mismatch": ((alias, "1" * 64),),
    }.get(mode, ())
    info = SimpleNamespace(st_dev=1, st_ino=3 if mode == "alias-mismatch" else 2)
    runtime._executable_stamp = Mock(return_value=(info, DIGEST))
    refusal = {
        "duplicate": "declarations conflict",
        "relative": "invalid absolute Git helper path",
        "pin": "invalid Git helper digest pin",
        "alias-mismatch": "identities differ",
        "digest-mismatch": "digest disagrees",
    }.get(mode)

    if refusal:
        with pytest.raises(linux.ObservationUnavailable, match=refusal):
            runtime.helper_images(BINARY, aliases, pins)
    else:
        assert runtime.helper_images(BINARY, aliases, pins) == (
            linux.GitHelper(alias, alias, DIGEST, 1, 2, "selected-image"),
        )
    if mode in {"duplicate", "relative", "pin"}:
        runtime._executable_stamp.assert_not_called()


@pytest.mark.parametrize("fmt", ["sha1", "not-supported"])
def test_candidate_identity_accepts_only_known_git_object_formats(runtime, fmt):
    runtime.git_fact = Mock(side_effect=[f"{COMMIT}\n{TREE}", fmt, ""])
    if fmt == "sha1":
        assert runtime.identity(COMMIT) == {
            "commit": COMMIT,
            "tree": TREE,
            "object_format": fmt,
        }
        assert runtime.git_fact.call_args.args == (
            "status",
            "--porcelain",
            "--untracked-files=no",
        )
    else:
        with pytest.raises(linux.ObservationUnavailable, match="exact clean candidate"):
            runtime.identity(COMMIT)
        assert runtime.git_fact.call_count == 2


def test_import_root_must_resolve_to_the_declared_checkout_path(runtime, monkeypatch):
    monkeypatch.setattr(
        Path,
        "resolve",
        lambda self, *, strict: Path("/redirected") if self.name == "ci" else self,
    )
    with pytest.raises(
        linux.ObservationUnavailable, match="invalid checkout import root"
    ):
        runtime._trace_environment(BINARY, ("tools/ci",))


@pytest.mark.parametrize(
    "mode",
    ["native", "trace-error", "ledger-error", "r02", "r02-image-moved", "wrong-r02"],
)
def test_trace_result_is_bound_to_clean_drain_and_selected_interpreters(
    runtime, monkeypatch, mode
):
    scratch = Path("/scratch")
    r02 = mode.startswith("r02") or mode == "wrong-r02"
    args = list(linux._R02_ARGS) if r02 else ["test_limited.py"]
    if mode == "wrong-r02":
        args = ["test_different.py"]
    result = SimpleNamespace(returncode=1 if mode == "trace-error" else 0, stderr=b"")
    run = Mock(return_value=result)
    monkeypatch.setattr(linux.subprocess, "run", run)
    monkeypatch.setattr(
        linux, "TemporaryDirectory", lambda **_opts: nullcontext(str(scratch))
    )
    ledger = (
        linux.PhaseLedger(10, LEDGER.marks, 1) if mode == "ledger-error" else LEDGER
    )
    monkeypatch.setattr(linux.TraceFiles, "ledger", Mock(return_value=ledger))
    observe = Mock(return_value=OBSERVATION)
    monkeypatch.setattr(linux, "observe_starts", observe)
    monkeypatch.setattr(linux, "read_processes", Mock(return_value={}))
    if r02:
        image = (SimpleNamespace(st_dev=1, st_ino=2), DIGEST)
        changed = (SimpleNamespace(st_dev=1, st_ino=3), DIGEST)
        runtime._executable_stamp = Mock(
            side_effect=[
                image,
                image,
                image,
                changed if mode == "r02-image-moved" else image,
            ]
        )
    refusal = {
        "wrong-r02": "requires the exact R02 witness",
        "trace-error": "traced command failed",
        "ledger-error": "exit disagree",
        "r02-image-moved": "interpreter changed",
    }.get(mode)
    if refusal:
        with pytest.raises(linux.ObservationUnavailable, match=refusal):
            runtime.trace(args, BINARY, (), mode == "native", 5, r02_fixture=r02)
        observe.assert_not_called()
    else:
        assert (
            runtime.trace(args, BINARY, (), mode == "native", 5, r02_fixture=r02)
            == OBSERVATION
        )
        assert observe.call_args.args[1:3] == (LEDGER, (BINARY,))
        assert (observe.call_args.kwargs["r02_hook"] is not None) == r02
    if mode == "wrong-r02":
        run.assert_not_called()
    else:
        environment = run.call_args.kwargs["env"]
        assert environment[linux.PHASE_LEDGER] == str(scratch / "phases.json")
        assert (linux.NATIVE in environment) == (mode == "native")
        assert "GH_TOKEN" not in environment
        command = run.call_args.args[0]
        assert "--kill-on-exit" in command
        if r02:
            assert "--basetemp" in command


def start(phase, *, descendant=False):
    return linux.Start(11, DIGEST, phase, None, descendant, "exit:0", str(GIT))


@pytest.mark.parametrize("mode", ["valid", "wrong-count", "unexpected"])
def test_calibration_requires_fixed_phase_counts_and_one_failed_exec(mode):
    phases = ["collection", "setup", "call", "call", "teardown"]
    starts = [
        start(phase, descendant=mode == "unexpected" and index == 2)
        for index, phase in enumerate(phases)
    ]
    observation = linux.Observation(tuple(starts), 2 if mode == "wrong-count" else 1, 6)
    if mode == "valid":
        linux._require_calibration(observation)
    else:
        with pytest.raises(
            linux.ObservationUnavailable, match="calibration event|counts differ"
        ):
            linux._require_calibration(observation)


@pytest.mark.parametrize(
    ("overrides", "pytest_args", "message"),
    [
        (["--source", "HEAD"], ["test_x.py"], "source must be an exact"),
        (["--witness", "bad name"], ["test_x.py"], "witness must be"),
        (["--max-git-starts", "-1"], ["test_x.py"], "limit must be nonnegative"),
        (["--timeout", "0"], ["test_x.py"], "timeout must be positive"),
        (["--require-native"], ["test_x.py"], "select calibration"),
        (["--r02-relative-hook"], ["test_x.py"], "requires the exact R02 witness"),
        (["--git", "git"], ["test_x.py"], "runtime paths must be absolute"),
    ],
)
def test_cli_refuses_unclear_observation_scope_before_making_a_runtime(
    monkeypatch, capsys, overrides, pytest_args, message
):
    factory = Mock()
    monkeypatch.setattr(linux, "GitProcessObserver", factory)
    arguments = [
        "--git",
        str(GIT),
        "--source",
        COMMIT,
        "--witness",
        "witness",
        "--output",
        "/receipt",
    ]
    with pytest.raises(SystemExit, match="2"):
        linux.main([*arguments, *overrides, "--", *pytest_args])
    assert message in capsys.readouterr().err
    factory.assert_not_called()


@pytest.mark.parametrize(
    "mode",
    [
        "calibrated",
        "observed",
        "r02-observed",
        "over-budget",
        "wrong-host",
        "runtime-failure",
    ],
)
def test_cli_writes_scoped_receipt_and_reports_observer_failures(
    monkeypatch, capsys, mode
):
    native = mode == "calibrated"
    factory = Mock()
    runtime = factory.return_value
    runtime.git_path = GIT
    runtime.identity.return_value = {"commit": COMMIT, "tree": TREE}
    runtime.binary.return_value = BINARY
    runtime.helper_images.return_value = ()
    runtime.trace.return_value = linux.Observation(
        tuple(map(start, ["collection", "setup", "call", "call", "teardown"])), 1, 6
    )
    if mode == "runtime-failure":
        runtime.trace.side_effect = OSError("device unavailable")
    monkeypatch.setattr(linux, "GitProcessObserver", factory)
    monkeypatch.setattr(
        linux,
        "platform",
        SimpleNamespace(
            system=lambda: "Linux", release=lambda: "test", machine=lambda: "x86_64"
        ),
    )
    monkeypatch.setattr(
        linux.os, "geteuid", lambda: 0 if mode == "wrong-host" else 1001
    )
    monkeypatch.setattr(linux.sys, "platform", "linux")
    args = [
        "--git",
        str(GIT),
        "--source",
        COMMIT,
        "--witness",
        "ci",
        "--output",
        "/receipt",
    ]
    if native:
        args += ["--calibrate", "--require-native"]
    elif mode == "r02-observed":
        args += ["--r02-relative-hook", "--", *linux._R02_ARGS]
    elif mode == "over-budget":
        args += ["--max-git-starts", "1", "--", "test_limited.py"]
    else:
        args += ["--", "test_limited.py"]

    expected = {
        "calibrated": "calibrated",
        "observed": "observed",
        "r02-observed": "observed",
    }.get(mode, "unqualified")
    assert linux.main(args) == (2 if expected == "unqualified" else 0)
    destination, report = factory.write.call_args.args
    assert destination == Path("/receipt")
    assert report["status"] == expected
    output = capsys.readouterr()
    if native:
        assert report["native_containment"] == "passed"
        assert runtime.trace.call_args.args[0] == [
            "-q",
            "tools/ci/tests/fixtures/git_observer_calibration.py",
        ]
    elif mode == "r02-observed":
        assert report["relative_hook"] == "exact-r02-fixture"
    elif mode == "over-budget":
        assert "Git starts exceed the witness limit" in output.err
    elif mode == "wrong-host":
        factory.assert_not_called()
        assert "unprivileged Linux" in output.err
    elif mode == "runtime-failure":
        assert report["reason"] == "observer runtime unavailable (OSError)"

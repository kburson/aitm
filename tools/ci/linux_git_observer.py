"""Observe a serial Linux pytest command and emit sanitized Git start evidence."""

import argparse
import json
import os
import platform
import re
import stat
import subprocess
import sys
from dataclasses import asdict, dataclass
from hashlib import file_digest, sha256
from pathlib import Path
from shlex import quote
from tempfile import TemporaryDirectory

RECEIPT_SCHEMA = "aitm.linux-git-processes/v1"
PHASE_LEDGER = "AITM_GIT_OBSERVER_PHASE_LEDGER"
SELECTED_GIT = "AITM_GIT_OBSERVER_CALIBRATION_BINARY"
NATIVE = "AITM_GIT_OBSERVER_NATIVE"
_MAX_TRACE_BYTES = 32 << 20
_TRACE_TIMEOUT = 120
_SYSCALLS = "execve,execveat,clone,clone3,fork,vfork"
_R02_NODE = "packages/aitm-core/tests/integration/test_c12.py::test_hook_chain"
_R02_ARGS = ("-q", "--rootdir", ".", _R02_NODE)
_R02_HOOK = Path("custom hooks/pre-push")
_R02_UNSUPPORTED = (
    "fchdir",
    "chroot",
    "pivot_root",
    "setns",
    "unshare",
    "rename",
    "renameat",
    "renameat2",
    "rmdir",
    "mount",
    "umount2",
    "move_mount",
)
_R02_SYSCALLS = ("chdir", "unlinkat", *_R02_UNSUPPORTED)
_GIT_NAMES = {"git", "git.exe"}
_FILE_TRANSPORT_HELPERS = ("git", "git-upload-pack", "git-receive-pack")
_IMPORT_ROOTS = (".", "tools/ci")
_STAMP = re.compile(r"^(\d+)\.(\d{6}) (.+)$")
_CALL = re.compile(
    rf"^(execve(?:at)?|clone3?|v?fork|{'|'.join(_R02_SYSCALLS)})"
    r"\(.*\)\s+=\s+(-?\d+)(?:\s|$)"
)
_CLONE_FLAGS = re.compile(r"\bflags=([A-Z0-9_|]+)(?=[},)])")
_SHARED_PATHS = re.compile(r"\b(?:CLONE_FS|CLONE_FILES|CLONE_PARENT|CLONE_NEW[A-Z]+)\b")
_TRACER_PID = re.compile(r"^/\* ([1-9][0-9]*) in strace's PID NS \*/$")
_PATH = re.compile(r'^execve\(("(?:[^"\\]|\\.)*"),')
_CWD = re.compile(r'^chdir\(("(?:[^"\\]|\\.)*")\)')
_EXIT = re.compile(r"\+\+\+ (?:exited with (\d+)|killed by (SIG[A-Z0-9]+)) \+\+\+")
_PHASES = {"collection", "between-tests", "setup", "call", "teardown", "drain"}


class ObservationUnavailable(ValueError):
    """The trace cannot substantiate a complete receipt."""


@dataclass(frozen=True)
class GitBinary:
    path: Path
    version: str
    sha256: str
    device: int
    inode: int


@dataclass(frozen=True)
class GitHelper:
    path: Path
    resolved: Path
    sha256: str
    device: int
    inode: int
    approval: str


@dataclass(frozen=True)
class Phase:
    micros: int
    name: str
    node: str | None = None


@dataclass(frozen=True)
class PhaseLedger:
    pid: int
    marks: tuple[Phase, ...]
    exit_code: int


@dataclass(frozen=True)
class Exec:
    micros: int
    path: Path


@dataclass(frozen=True)
class Fork:
    micros: int
    pid: int
    thread: bool


@dataclass(frozen=True)
class Process:
    execs: tuple[Exec, ...]
    forks: tuple[Fork, ...]
    exec_failures: int
    exit: str
    directories: tuple[Exec, ...] = ()


@dataclass(frozen=True)
class Start:
    pid: int
    binary: str
    phase: str
    node: str | None
    git_descendant: bool
    exit: str
    executable: str


@dataclass(frozen=True)
class Observation:
    starts: tuple[Start, ...]
    exec_failures: int
    processes: int


def _trace_path(match, *, r02_fixture=False) -> Path:
    if not match:
        raise ObservationUnavailable("unsupported or truncated execution path")
    try:
        value = json.loads(match[1])
    except ValueError:
        raise ObservationUnavailable("unsupported execution path encoding") from None
    path = Path(value)
    if r02_fixture and value == str(_R02_HOOK):
        return path
    if not path.is_absolute() or "\0" in value or ".." in path.parts:
        raise ObservationUnavailable("unresolved exec path")
    return path


def _process(data: str, *, r02_fixture=False) -> Process:
    execs, forks, directories = [], [], []
    failures = 0
    terminal = None
    last = 0
    unfinished = None
    for line in data.splitlines():
        stamp = _STAMP.fullmatch(line)
        if not stamp or terminal:
            raise ObservationUnavailable("invalid trace record")
        seconds, fraction, event = stamp.groups()
        micros = int(seconds) * 1_000_000 + int(fraction)
        if micros < last:
            raise ObservationUnavailable("nonmonotonic trace")
        last = micros
        terminal_event = _EXIT.fullmatch(event)
        if terminal_event:
            code, signal = terminal_event.groups()
            terminal = f"signal:{signal}" if signal else f"exit:{code}"
            continue
        if event.startswith("--- SIG") and event.endswith(" ---"):
            continue
        if event.endswith("<unfinished ...>"):
            if unfinished is not None:
                raise ObservationUnavailable("nested unfinished syscall")
            call = event.removesuffix("<unfinished ...>").rstrip()
            unfinished = (micros, call)
            continue
        if event.startswith("<... "):
            call_name, separator, tail = event[5:].partition(" resumed>")
            if not separator or not unfinished:
                raise ObservationUnavailable("unpaired resumed syscall")
            micros, prefix = unfinished
            if not prefix.startswith(f"{call_name}("):
                raise ObservationUnavailable("unexpected resumed syscall")
            event = prefix + tail
            unfinished = None
        elif unfinished is not None:
            raise ObservationUnavailable("unfinished syscall has no continuation")
        match = _CALL.match(event)
        if not match:
            raise ObservationUnavailable("unsupported process syscall record")
        name, result = match.groups()
        result = int(result)
        if name.startswith("exec"):
            if result == 0:
                execs.append(
                    Exec(
                        micros, _trace_path(_PATH.match(event), r02_fixture=r02_fixture)
                    )
                )
            else:
                failures += 1
        elif name in _R02_SYSCALLS:
            if not r02_fixture:
                raise ObservationUnavailable("unexpected directory syscall")
            if result == 0:
                if name == "chdir":
                    directories.append(Exec(micros, _trace_path(_CWD.match(event))))
                elif name != "unlinkat" or not re.search(r", 0\)\s+=\s+0$", event):
                    raise ObservationUnavailable("unproven hook directory state")
        elif result > 0:
            if r02_fixture and name in {"clone", "clone3"}:
                flags = _CLONE_FLAGS.search(event)
                if flags is None or _SHARED_PATHS.search(flags[1]):
                    raise ObservationUnavailable("ambiguous hook process ownership")
            suffix = event[match.end() :].strip()
            if suffix:
                translated = _TRACER_PID.fullmatch(suffix)
                if not translated:
                    raise ObservationUnavailable("unknown process namespace identity")
                result = int(translated[1])
            forks.append(Fork(micros, result, "CLONE_THREAD" in event))
    if terminal is None or unfinished:
        raise ObservationUnavailable("trace ended before process drain")
    return Process(tuple(execs), tuple(forks), failures, terminal, tuple(directories))


class TraceFiles:
    """Read an observer workspace without exposing raw evidence to the receipt."""

    @staticmethod
    def processes(directory: Path, *, r02_fixture=False) -> dict[int, Process]:
        processes = {}
        total_bytes = 0
        for trace_file in sorted(directory.glob("process.*")):
            match = re.fullmatch(r"process\.([1-9][0-9]*)", trace_file.name)
            if not match or not trace_file.is_file() or trace_file.is_symlink():
                raise ObservationUnavailable("invalid trace file")
            total_bytes += trace_file.stat().st_size
            if total_bytes > _MAX_TRACE_BYTES:
                raise ObservationUnavailable("process trace exceeds limit")
            try:
                raw = trace_file.read_text(encoding="ascii")
                if not raw.endswith("\n"):
                    raise ObservationUnavailable("truncated process trace")
                processes[int(match[1])] = _process(raw, r02_fixture=r02_fixture)
            except UnicodeError:
                raise ObservationUnavailable("invalid trace encoding") from None
        if not processes:
            raise ObservationUnavailable("missing process trace")
        return processes

    @staticmethod
    def verify_r02_image(hook: Path, expected: bytes, micros: int) -> None:
        """Bind the unchanged fixture script to the successful exec event."""
        descriptor = os.open(hook, os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW)
        with os.fdopen(descriptor, "rb") as stream:
            info = os.fstat(stream.fileno())
            if (
                not stat.S_ISREG(info.st_mode)
                or not info.st_mode & 0o111
                or info.st_nlink != 1
                or info.st_size != len(expected)
                or info.st_ctime_ns >= micros * 1000
                or stream.read(len(expected) + 1) != expected
            ):
                raise ObservationUnavailable("unproven relative hook executable")
            observed = hook.lstat()
            if (
                hook.resolve(strict=True) != hook
                or not os.path.samestat(info, observed)
                or info.st_ctime_ns != observed.st_ctime_ns
            ):
                raise ObservationUnavailable("relative hook executable changed")

    @staticmethod
    def ledger(path: Path) -> PhaseLedger:
        try:
            data = json.loads(path.read_bytes())
            marks = tuple(Phase(**record) for record in data["marks"])
            valid = (
                type(data["pid"]) is int
                and data["pid"] > 0
                and type(data["exit_code"]) is int
                and 0 <= data["exit_code"] <= 5
                and marks
                and marks[0].name == "collection"
                and marks[-1].name == "drain"
                and all(
                    record.name in _PHASES and type(record.micros) is int
                    for record in marks
                )
                and all(
                    left.micros <= right.micros for left, right in zip(marks, marks[1:])
                )
                and all(
                    re.fullmatch(r"[0-9a-f]{64}", record.node or "")
                    if record.name in {"setup", "call", "teardown"}
                    else record.node is None
                    for record in marks
                )
            )
        except (OSError, ValueError, KeyError, TypeError):
            raise ObservationUnavailable("missing or malformed phase ledger") from None
        if not valid:
            raise ObservationUnavailable("invalid phase ledger")
        return PhaseLedger(data["pid"], marks, data["exit_code"])


def read_processes(directory: Path, *, r02_fixture=False) -> dict[int, Process]:
    return TraceFiles.processes(directory, r02_fixture=r02_fixture)


def _parents(processes, controller):
    parents = {}
    for pid, process in processes.items():
        for child in process.forks:
            if child.pid in parents or child.pid not in processes:
                raise ObservationUnavailable("ambiguous or missing process descendant")
            parents[child.pid] = pid, child
    if controller not in processes or set(processes) - parents.keys() != {controller}:
        raise ObservationUnavailable("unattributed process")
    return parents


def _phase_for(ledger, origin):
    phase = Phase(0, "collection")
    for mark in ledger.marks:
        if mark.micros == origin:
            raise ObservationUnavailable("Git launch overlaps phase boundary")
        if mark.micros > origin:
            break
        phase = mark
    return phase


def _git_image_name(path: Path) -> bool:
    return path.name in _GIT_NAMES or path.name.startswith("git-")


def _prove_r02_hook(processes, parents, ledger, binary, hook, python):
    events = [
        (pid, entry)
        for pid, process in processes.items()
        for entry in process.execs
        if not entry.path.is_absolute()
    ]
    if len(events) != 1:
        raise ObservationUnavailable("missing or ambiguous relative hook execution")
    pid, entry = events[0]
    child = processes[pid]
    parent_pid, fork = parents.get(pid, (None, None))
    if (
        entry.path != _R02_HOOK
        or fork is None
        or fork.thread
        or fork.micros >= entry.micros
        or len(child.execs) != 2
        or child.execs[0] != entry
        or child.execs[1].path != python
        or child.execs[1].micros <= entry.micros
        or any(change.micros <= entry.micros for change in child.directories)
    ):
        raise ObservationUnavailable("unproven relative hook process")
    if parent_pid not in parents or parents[parent_pid][0] != ledger.pid:
        raise ObservationUnavailable("unproven relative hook ancestry")
    _, launch_fork = parents[parent_pid]
    phase = _phase_for(ledger, launch_fork.micros)
    if phase.name != "call" or phase.node != sha256(_R02_NODE.encode()).hexdigest():
        raise ObservationUnavailable("unproven relative hook test phase")
    parent = processes[parent_pid]
    launches = [launch for launch in parent.execs if launch.micros <= fork.micros]
    locations = [
        change for change in parent.directories if change.micros <= fork.micros
    ]
    if (
        not launches
        or not locations
        or launches[-1].path.resolve() != binary.path.resolve()
        or locations[-1].path != hook.parent.parent
        or not launch_fork.micros
        < locations[-1].micros
        < launches[-1].micros
        < fork.micros
        or hook.resolve(strict=True) != hook
    ):
        raise ObservationUnavailable("unproven relative hook directory")
    expected = (
        "#!/bin/sh\n# AITM Core managed hook v1\n"
        f'exec {quote(str(python))} -m aitm_core.setup.hooks pre-push "$0" "$@"\n'
    ).encode()
    TraceFiles.verify_r02_image(hook, expected, entry.micros)


def observe_starts(
    processes: dict[int, Process],
    ledger: PhaseLedger,
    binaries: tuple[GitBinary, ...],
    non_git: tuple[Path, ...] = (Path("/usr/bin/python3"), Path("/usr/bin/env")),
    *,
    helpers: tuple[GitHelper, ...] = (),
    r02_hook: Path | None = None,
    r02_python: Path | None = None,
) -> Observation:
    parents = _parents(processes, ledger.pid)
    if processes[ledger.pid].exit != f"exit:{ledger.exit_code}":
        raise ObservationUnavailable("pytest and trace exit disagree")
    selected = {binary.path.resolve(): binary.sha256 for binary in binaries}
    for helper in helpers:
        digest = selected.setdefault(helper.resolved, helper.sha256)
        if digest != helper.sha256 or helper.path.resolve() != helper.resolved:
            raise ObservationUnavailable("Git executable identities conflict")
    allowed = {path.resolve() for path in non_git}
    if allowed & selected.keys():
        raise ObservationUnavailable("Git and non-Git executable identities conflict")
    if r02_hook is not None:
        python = r02_python or Path(sys.executable)
        if (
            len(binaries) != 1
            or not {Path("/bin/sh").resolve(), python.resolve()} <= allowed
        ):
            raise ObservationUnavailable(
                "relative hook needs pinned Git, shell and Python"
            )
        _prove_r02_hook(processes, parents, ledger, binaries[0], r02_hook, python)
    images = {}
    for process in processes.values():
        for entry in process.execs:
            if not entry.path.is_absolute():
                if r02_hook is None:
                    raise ObservationUnavailable("unresolved exec path")
                images[entry.path] = None
                continue
            path = entry.path.resolve()
            if path not in selected and (
                path not in allowed
                or _git_image_name(entry.path)
                or _git_image_name(path)
            ):
                raise ObservationUnavailable("unclassified executable image")
            images[entry.path] = selected.get(path)

    def ancestry(pid, at):
        seen = {pid}
        edges = []
        while pid != ledger.pid:
            pid, child = parents[pid]
            if pid in seen or child.micros > at:
                raise ObservationUnavailable("invalid process ancestry")
            seen.add(pid)
            edges.append((pid, child))
            at = child.micros
        return edges

    starts = []
    for pid, process in processes.items():
        edges = ancestry(pid, process.execs[0].micros if process.execs else sys.maxsize)
        for index, entry in enumerate(process.execs):
            binary = images[entry.path]
            if binary is None:
                continue
            owner = next((edge for _, edge in reversed(edges) if not edge.thread), None)
            phase = _phase_for(ledger, owner.micros if owner else entry.micros)
            git_descendant = False
            for parent, child in edges:
                active = [
                    e for e in processes[parent].execs if e.micros <= child.micros
                ]
                if active and images[active[-1].path] is not None:
                    git_descendant = True
            status = process.exit if index + 1 == len(process.execs) else "replaced"
            starts.append(
                (
                    entry.micros,
                    Start(
                        pid,
                        binary,
                        phase.name,
                        phase.node,
                        git_descendant,
                        status,
                        str(entry.path),
                    ),
                )
            )
    return Observation(
        tuple(
            start
            for _, start in sorted(starts, key=lambda pair: (pair[0], pair[1].pid))
        ),
        sum(process.exec_failures for process in processes.values()),
        len(processes),
    )


class GitProcessObserver:
    """Trusted Linux trace boundary for an explicitly scoped serial command."""

    def __init__(self, checkout: Path, git: Path, tracer: Path):
        self.checkout = checkout.resolve(strict=True)
        self.git_path = git
        self.git = git.resolve(strict=True)
        self.tracer = tracer.resolve(strict=True)
        if not all(
            path.is_file() and os.access(path, os.X_OK)
            for path in (self.git, self.tracer)
        ):
            raise ObservationUnavailable("selected runtime is not executable")

    def git_fact(self, *args: str) -> str:
        env = {
            "PATH": os.defpath,
            "GIT_CONFIG_GLOBAL": os.devnull,
            "GIT_CONFIG_NOSYSTEM": "1",
        }
        result = subprocess.run(
            (str(self.git), *args),
            cwd=self.checkout,
            env=env,
            capture_output=True,
            check=True,
            timeout=10,
        )
        return result.stdout.decode("ascii").strip()

    @staticmethod
    def _executable_stamp(path: Path) -> tuple[os.stat_result, str]:
        descriptor = os.open(path, os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW)
        with os.fdopen(descriptor, "rb") as stream:
            info = os.fstat(stream.fileno())
            if not stat.S_ISREG(info.st_mode) or not info.st_mode & 0o111:
                raise ObservationUnavailable("Git image is not a regular executable")
            return info, file_digest(stream, "sha256").hexdigest()

    def binary(self) -> GitBinary:
        if self.git_path.resolve(strict=True) != self.git:
            raise ObservationUnavailable("selected Git path changed during measurement")
        info, digest = self._executable_stamp(self.git)
        version = self.git_fact("--version")
        if not re.fullmatch(r"git version [0-9]+\.[A-Za-z0-9.() _-]+", version):
            raise ObservationUnavailable("invalid Git version")
        return GitBinary(self.git, version, digest, info.st_dev, info.st_ino)

    def file_transport_helpers(self) -> tuple[Path, ...]:
        directory = Path(self.git_fact("--exec-path"))
        if not directory.is_absolute() or ".." in directory.parts:
            raise ObservationUnavailable("invalid selected Git helper directory")
        return tuple(directory / helper for helper in _FILE_TRANSPORT_HELPERS)

    def helper_images(
        self,
        binary: GitBinary,
        aliases: tuple[Path, ...],
        pins: tuple[tuple[Path, str], ...],
    ) -> tuple[GitHelper, ...]:
        selected_identity = (binary.device, binary.inode)
        declarations = tuple((path, None) for path in aliases) + pins
        if len({path for path, _ in declarations}) != len(declarations):
            raise ObservationUnavailable("Git helper declarations conflict")
        helpers = []
        for path, pin in declarations:
            if (
                not path.is_absolute()
                or ".." in path.parts
                or not _git_image_name(path)
            ):
                raise ObservationUnavailable("invalid absolute Git helper path")
            if pin is not None and re.fullmatch(r"[0-9a-f]{64}", pin) is None:
                raise ObservationUnavailable("invalid Git helper digest pin")
            resolved = path.resolve(strict=True)
            info, digest = self._executable_stamp(resolved)
            if pin is None and (
                (info.st_dev, info.st_ino) != selected_identity
                or digest != binary.sha256
            ):
                raise ObservationUnavailable(
                    "Git helper and selected image identities differ"
                )
            if pin is not None and digest != pin:
                raise ObservationUnavailable("Git helper digest disagrees with its pin")
            helpers.append(
                GitHelper(
                    path,
                    resolved,
                    digest,
                    info.st_dev,
                    info.st_ino,
                    "selected-image" if pin is None else "digest-pin",
                )
            )
        return tuple(helpers)

    def identity(self, expected):
        commit, tree = self.git_fact("rev-parse", "HEAD", "HEAD^{tree}").splitlines()
        fmt = self.git_fact("rev-parse", "--show-object-format")
        width = {"sha1": 40, "sha256": 64}.get(fmt)
        if (
            commit != expected
            or width is None
            or not all(
                re.fullmatch(r"[0-9a-f]+", value) and len(value) == width
                for value in (commit, tree)
            )
            or self.git_fact("status", "--porcelain", "--untracked-files=no")
        ):
            raise ObservationUnavailable(
                "checkout does not contain the exact clean candidate"
            )
        return dict(commit=commit, tree=tree, object_format=fmt)

    def _trace_environment(self, binary, import_roots):
        if any(name not in _IMPORT_ROOTS for name in import_roots):
            raise ObservationUnavailable("invalid checkout import root")
        roots = []
        for name in import_roots:
            root = self.checkout / name
            if (
                root.resolve(strict=True) != root
                or not root.is_dir()
                or os.pathsep in str(root)
            ):
                raise ObservationUnavailable("invalid checkout import root")
            roots.append(str(root))
        environment = {
            key: value
            for key, value in os.environ.items()
            if key
            in {
                "HOME",
                "LANG",
                "LC_ALL",
                "TMPDIR",
                "TZ",
                "VIRTUAL_ENV",
                "XDG_CACHE_HOME",
            }
        }
        environment["PATH"] = f"{binary.path.parent}{os.pathsep}{os.defpath}"
        if roots:
            environment["PYTHONPATH"] = os.pathsep.join(roots)
        return environment

    def _r02_interpreters(self):
        images = []
        for path in (Path("/bin/sh"), Path(sys.executable)):
            resolved = path.resolve(strict=True)
            info, digest = self._executable_stamp(resolved)
            images.append((resolved, info.st_dev, info.st_ino, digest))
        return tuple(images)

    def trace(
        self,
        pytest_args,
        binary,
        allowed,
        native,
        timeout,
        *,
        helpers=(),
        import_roots=(),
        r02_fixture=False,
    ) -> Observation:
        if r02_fixture and (native or tuple(pytest_args) != _R02_ARGS):
            raise ObservationUnavailable(
                "relative hook scope requires the exact R02 witness"
            )
        environment = self._trace_environment(binary, import_roots)
        interpreters = self._r02_interpreters() if r02_fixture else ()
        with TemporaryDirectory(prefix="aitm-git-observer-") as directory:
            scratch = Path(directory).resolve(strict=True)
            fixture = scratch / "pytest"
            syscalls = _SYSCALLS
            if r02_fixture:
                environment["PYTHONDONTWRITEBYTECODE"] = "1"
                pytest_args = (*pytest_args, "--basetemp", str(fixture))
                syscalls = ",".join((_SYSCALLS, *_R02_SYSCALLS))
            ledger_path = scratch / "phases.json"
            environment[PHASE_LEDGER] = str(ledger_path)
            environment[SELECTED_GIT] = str(binary.path)
            if native:
                environment[NATIVE] = "1"
            try:
                result = subprocess.run(
                    (
                        str(self.tracer),
                        "--kill-on-exit",
                        "--decode-pids=pidns",
                        "-ff",
                        "-ttt",
                        "-q",
                        "-s",
                        "4096",
                        "-e",
                        f"trace={syscalls}",
                        "-o",
                        str(scratch / "process"),
                        "--",
                        sys.executable,
                        "-m",
                        "pytest",
                        "-p",
                        "no:cacheprovider",
                        "-p",
                        "tools.ci.linux_git_phases",
                        *pytest_args,
                    ),
                    cwd=self.checkout,
                    env=environment,
                    stderr=subprocess.PIPE,
                    check=False,
                    timeout=timeout,
                )
            except subprocess.TimeoutExpired:
                # Killing the tracer also kills its tracees, including new sessions.
                raise ObservationUnavailable(
                    f"process tree did not drain within {timeout} seconds"
                ) from None
            if result.returncode or b"strace:" in result.stderr:
                raise ObservationUnavailable(
                    f"traced command failed with exit {result.returncode}"
                )
            ledger = TraceFiles.ledger(ledger_path)
            if ledger.exit_code != result.returncode:
                raise ObservationUnavailable("pytest and observer exit disagree")
            if r02_fixture and self._r02_interpreters() != interpreters:
                raise ObservationUnavailable(
                    "relative hook interpreter changed during trace"
                )
            return observe_starts(
                read_processes(scratch, r02_fixture=r02_fixture),
                ledger,
                (binary,),
                (Path(sys.executable), *allowed),
                helpers=helpers,
                r02_hook=fixture / "test_hook_chain0" / "checkout" / _R02_HOOK
                if r02_fixture
                else None,
            )

    @staticmethod
    def write(destination, receipt):
        destination.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")


def _require_calibration(observation):
    expected = {"collection": 1, "setup": 1, "call": 2, "teardown": 1}
    observed = {name: 0 for name in expected}
    for event in observation.starts:
        if (
            event.phase not in observed
            or event.exit != "exit:0"
            or event.git_descendant
        ):
            raise ObservationUnavailable("unexpected calibration event")
        observed[event.phase] += 1
    if observed != expected or observation.exec_failures != 1:
        raise ObservationUnavailable("calibration start or failed-exec counts differ")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--git", type=Path, required=True)
    parser.add_argument("--strace", type=Path, default=Path("/usr/bin/strace"))
    parser.add_argument("--source", required=True)
    parser.add_argument("--witness", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--timeout", type=int, default=_TRACE_TIMEOUT)
    parser.add_argument("--non-git", type=Path, action="append", default=[])
    parser.add_argument("--git-helper", type=Path, action="append", default=[])
    parser.add_argument(
        "--pin-git-helper",
        nargs=2,
        metavar=("PATH", "SHA256"),
        action="append",
        default=[],
    )
    parser.add_argument("--file-transport-helpers", action="store_true")
    parser.add_argument("--max-git-starts", type=int)
    parser.add_argument(
        "--import-root", choices=_IMPORT_ROOTS, action="append", default=[]
    )
    parser.add_argument("--calibrate", action="store_true")
    parser.add_argument("--require-native", action="store_true")
    parser.add_argument("--r02-relative-hook", action="store_true")
    parser.add_argument("pytest_args", nargs=argparse.REMAINDER)
    args = parser.parse_args(argv)
    if not re.fullmatch(r"(?:[0-9a-f]{40}|[0-9a-f]{64})", args.source):
        parser.error("source must be an exact commit ID")
    if not re.fullmatch(r"[A-Za-z0-9._-]{1,80}", args.witness):
        parser.error("witness must be a stable identifier")
    if args.max_git_starts is not None and (args.calibrate or args.max_git_starts < 0):
        parser.error("the witness limit must be nonnegative and applies only to tests")
    if args.timeout <= 0:
        parser.error("timeout must be positive")
    pytest_args = (
        args.pytest_args[1:] if args.pytest_args[:1] == ["--"] else args.pytest_args
    )
    if args.calibrate == bool(pytest_args) or (
        args.require_native and not args.calibrate
    ):
        parser.error("select calibration or a serial pytest command")
    if args.r02_relative_hook and (args.calibrate or tuple(pytest_args) != _R02_ARGS):
        parser.error("relative hook scope requires the exact R02 witness")
    if not all(path.is_absolute() for path in (args.git, args.strace, *args.non_git)):
        parser.error("runtime paths must be absolute")
    receipt = {
        "schema": RECEIPT_SCHEMA,
        "status": "unqualified",
        "candidate": args.source,
        "witness": args.witness,
        "host": {
            "system": platform.system(),
            "release": platform.release(),
            "machine": platform.machine(),
        },
    }
    try:
        if sys.platform != "linux" or os.geteuid() == 0:
            raise ObservationUnavailable(
                "Git observation requires an unprivileged Linux process"
            )
        observer = GitProcessObserver(Path.cwd(), args.git, args.strace)
        identity = observer.identity(args.source)
        binary = observer.binary()
        pins = tuple((Path(path), digest) for path, digest in args.pin_git_helper)
        transport = (
            observer.file_transport_helpers() if args.file_transport_helpers else ()
        )
        pinned_paths = {path for path, _ in pins}
        pins += tuple(
            (path, binary.sha256) for path in transport if path not in pinned_paths
        )
        aliases = tuple(args.git_helper)
        receipt.update(
            source=identity,
            git=dict(
                path=str(binary.path),
                declared_path=str(observer.git_path),
                version=binary.version,
                sha256=binary.sha256,
                device=binary.device,
                inode=binary.inode,
            ),
            import_roots=args.import_root,
            native_containment="required" if args.require_native else "not-requested",
        )
        helpers = observer.helper_images(binary, aliases, pins)
        receipt["git_helpers"] = [
            {
                **asdict(helper),
                "path": str(helper.path),
                "resolved": str(helper.resolved),
            }
            for helper in helpers
        ]
        allowed = args.non_git
        if args.calibrate:
            pytest_args = ["-q", "tools/ci/tests/fixtures/git_observer_calibration.py"]
            allowed = [*allowed, Path("/usr/bin/env"), Path("/usr/bin/bwrap")]
        observation = observer.trace(
            pytest_args,
            binary,
            allowed,
            args.require_native,
            args.timeout,
            helpers=helpers,
            import_roots=args.import_root,
            r02_fixture=args.r02_relative_hook,
        )
        if args.r02_relative_hook:
            receipt["relative_hook"] = "exact-r02-fixture"
        if args.calibrate:
            _require_calibration(observation)
        if (
            observer.identity(args.source) != identity
            or observer.binary() != binary
            or (
                args.file_transport_helpers
                and observer.file_transport_helpers() != transport
            )
            or observer.helper_images(binary, aliases, pins) != helpers
        ):
            raise ObservationUnavailable(
                "source or executable changed during measurement"
            )
        receipt.update(asdict(observation))
        if (
            args.max_git_starts is not None
            and len(observation.starts) > args.max_git_starts
        ):
            raise ObservationUnavailable("Git starts exceed the witness limit")
        receipt["status"] = "calibrated" if args.calibrate else "observed"
        if args.require_native:
            receipt["native_containment"] = "passed"
    except ObservationUnavailable as error:
        receipt["reason"] = str(error)
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        receipt["reason"] = f"observer runtime unavailable ({type(error).__name__})"
    GitProcessObserver.write(args.output, receipt)
    if receipt["status"] == "unqualified":
        print(receipt["reason"], file=sys.stderr)
        return 2
    print(f"{args.witness}: {len(receipt['starts'])} Git starts")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

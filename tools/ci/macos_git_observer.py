"""Attribute pinned Git exec images to the owned macOS pytest process tree."""

import argparse
import ctypes
import json
import os
import platform
import signal
import subprocess
import sys
from codecs import getincrementaldecoder
from collections.abc import Iterable, Mapping
from dataclasses import asdict, dataclass
from hashlib import file_digest
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic, sleep

from tools.ci.linux_git_observer import (
    PHASE_LEDGER,
    SELECTED_GIT,
    GitProcessObserver,
    ObservationUnavailable,
    Phase,
    PhaseLedger,
    TraceFiles,
    _phase_for,
)
from tools.ci.linux_git_phases import PHASE_CLOCK


@dataclass(frozen=True)
class ImageIdentity:
    device: int
    inode: int


@dataclass(frozen=True)
class ProcessIdentity:
    pid: int
    version: int


@dataclass
class OwnedProcess:
    phase: Phase | None
    git_ancestor: bool = False
    started_git: bool = False
    exited: bool = False


@dataclass(frozen=True)
class GitStart:
    executable: str
    phase: str
    node: str | None
    git_descendant: bool
    after_root_exit: bool


class _TreeNotDrained(ObservationUnavailable):
    """An owned process is still present at the last complete record."""


def _identity(process) -> ProcessIdentity:
    return _audit_identity(process["audit_token"])


def _audit_identity(audit) -> ProcessIdentity:
    pid, version = audit["pid"], audit["pidversion"]
    if type(pid) is not int or pid <= 0 or type(version) is not int:
        raise ObservationUnavailable("invalid process identity")
    return ProcessIdentity(pid, version)


def _owned_parent(process, processes, retired, owned_pids) -> bool:
    parent = process.get("parent_audit_token")
    if parent and (parent["pid"], parent["pidversion"]) != (0, 0):
        identity = _audit_identity(parent)
        if identity in processes or identity in retired:
            return True
    return process.get("original_ppid") in owned_pids


def _image(process) -> tuple[Path, ImageIdentity]:
    executable = process["executable"]
    path = Path(executable["path"])
    if (
        executable["path_truncated"] is not False
        or not path.is_absolute()
        or ".." in path.parts
        or "\0" in str(path)
    ):
        raise ObservationUnavailable("incomplete executable identity")
    fields = executable["stat"]
    device, inode = fields["st_dev"], fields["st_ino"]
    if type(device) is not int or type(inode) is not int or inode <= 0:
        raise ObservationUnavailable("invalid executable identity")
    return path, ImageIdentity(device, inode)


def observe_starts(
    events: Iterable[dict],
    controller: int,
    ledger: PhaseLedger,
    git_images: Mapping[Path, ImageIdentity],
    other_images: Mapping[Path, ImageIdentity],
    *,
    root_images: set[Path],
    timebase: tuple[int, int] = (1, 1),
) -> tuple[GitStart, ...]:
    """Require contiguous events, pinned images and a fully drained owned tree."""
    processes: dict[ProcessIdentity, OwnedProcess] = {}
    retired: set[ProcessIdentity] = set()
    owned_pids: set[int] = set()
    root = None
    root_exec = False
    starts = []
    previous = None
    numerator, denominator = timebase
    if numerator <= 0 or denominator <= 0 or git_images.keys() & other_images.keys():
        raise ObservationUnavailable("invalid observer clock or image pins")
    images = {**git_images, **other_images}
    try:
        for row in events:
            sequence = row["global_seq_num"]
            if type(sequence) is not int or (
                previous is not None and sequence != previous + 1
            ):
                raise ObservationUnavailable("Endpoint Security sequence gap")
            previous = sequence
            source = _identity(row["process"])
            ((kind, event),) = row["event"].items()
            if kind == "fork" and source.pid == controller:
                child = _identity(event["child"])
                if child.pid == ledger.pid:
                    if root is not None:
                        raise ObservationUnavailable("ambiguous root process identity")
                    root = child
                    processes[root] = OwnedProcess(phase=None)
                    owned_pids.add(child.pid)
                continue
            process = processes.get(source)
            if process is None:
                if source in retired:
                    raise ObservationUnavailable("event for a retired process identity")
                actor = row["process"]
                target = event["target"] if kind == "exec" else actor
                if (
                    source.pid in owned_pids
                    or _owned_parent(actor, processes, retired, owned_pids)
                    or _owned_parent(target, processes, retired, owned_pids)
                ):
                    raise ObservationUnavailable("untracked owned process event")
                continue
            if process.exited:
                raise ObservationUnavailable("event for an exited process identity")
            if kind == "fork":
                child = _identity(event["child"])
                if child in processes or child in retired:
                    raise ObservationUnavailable(
                        "duplicate descendant process identity"
                    )
                phase = process.phase
                if phase is None:
                    tick = row["mach_time"]
                    if type(tick) is not int or tick < 0:
                        raise ObservationUnavailable("invalid Endpoint Security clock")
                    phase = _phase_for(ledger, tick * numerator // denominator // 1000)
                processes[child] = OwnedProcess(
                    phase=phase,
                    git_ancestor=process.git_ancestor or process.started_git,
                )
                owned_pids.add(child.pid)
            elif kind == "exec":
                target = event["target"]
                target_identity = _identity(target)
                if target_identity != source:
                    if (
                        target_identity.pid != source.pid
                        or target_identity in processes
                        or target_identity in retired
                    ):
                        raise ObservationUnavailable("invalid exec identity transition")
                    # Darwin can assign a new audit version when the same PID execs.
                    retired.add(source)
                    del processes[source]
                    processes[target_identity] = process
                    if source == root:
                        root = target_identity
                path, identity = _image(target)
                if images.get(path) != identity:
                    raise ObservationUnavailable(
                        f"executable identity lacks an exact pin: {path.name}"
                    )
                if target_identity == root and not root_exec:
                    if path not in root_images:
                        raise ObservationUnavailable(
                            "unexpected pytest root exec image"
                        )
                    root_exec = True
                if path in git_images:
                    if process.phase is None:
                        raise ObservationUnavailable(
                            "Git exec has no owning pytest phase"
                        )
                    starts.append(
                        GitStart(
                            str(path),
                            process.phase.name,
                            process.phase.node,
                            process.git_ancestor,
                            processes[root].exited,
                        )
                    )
                    process.started_git = True
            elif kind == "exit":
                process.exited = True
            else:
                raise ObservationUnavailable("unexpected owned process event")
    except (KeyError, TypeError, ValueError) as error:
        if isinstance(error, ObservationUnavailable):
            raise
        raise ObservationUnavailable("malformed Endpoint Security event") from error
    if root is None or not all(process.exited for process in processes.values()):
        raise _TreeNotDrained("owned process tree did not drain")
    if not root_exec:
        raise ObservationUnavailable("pytest root exec was not observed")
    return tuple(starts)


_MAX_TRACE_BYTES = 128 << 20
_READINESS_TIMEOUT = 8
_DRAIN_TIMEOUT = 8
_IMPORT_ROOTS = (".", "tools/ci")


class _MachTimebase(ctypes.Structure):
    _fields_ = (("numer", ctypes.c_uint32), ("denom", ctypes.c_uint32))


def _mach_timebase() -> tuple[int, int]:
    info = _MachTimebase()
    runtime = ctypes.CDLL("/usr/lib/libSystem.B.dylib")
    if runtime.mach_timebase_info(ctypes.byref(info)):
        raise ObservationUnavailable("mach clock timebase is unavailable")
    return info.numer, info.denom


def _read_events(path: Path) -> list[dict]:
    with path.open("rb") as stream:
        raw = stream.read(_MAX_TRACE_BYTES + 1)
    if len(raw) > _MAX_TRACE_BYTES:
        raise ObservationUnavailable("Endpoint Security capture exceeded its limit")
    text = getincrementaldecoder("utf-8")().decode(raw, final=False)
    decoder = json.JSONDecoder()
    events = []
    offset = 0
    while offset < len(text):
        while offset < len(text) and text[offset].isspace():
            offset += 1
        if offset == len(text):
            break
        try:
            row, offset = decoder.raw_decode(text, offset)
        except json.JSONDecodeError:
            # A live observer may still be writing the final record.
            break
        if not isinstance(row, dict):
            raise ObservationUnavailable("invalid Endpoint Security record")
        events.append(row)
    return events


def _run_marker() -> int:
    marker = subprocess.Popen(("/usr/bin/true",), env={})
    if marker.wait(timeout=3):
        raise ObservationUnavailable("observer marker failed")
    return marker.pid


def _marker_sequence(events, pid):
    for index, row in enumerate(events):
        target = row.get("event", {}).get("exec", {}).get("target")
        if (
            target is not None
            and _identity(target).pid == pid
            and _image(target)[0] == Path("/usr/bin/true")
        ):
            return index
    return None


def _await_marker(observer, capture, pid, timeout):
    end = monotonic() + timeout
    while observer.poll() is None and monotonic() < end:
        records = _read_events(capture)
        index = _marker_sequence(records, pid)
        if index is not None:
            return records, index
        sleep(0.05)
    raise ObservationUnavailable("Endpoint Security did not observe its marker")


def _pins(paths: Iterable[Path]) -> dict[Path, tuple[ImageIdentity, str]]:
    pins = {}
    for path in paths:
        if not path.is_absolute() or ".." in path.parts or path in pins:
            raise ObservationUnavailable("invalid executable pin path")
        with path.open("rb") as stream:
            if not os.access(path, os.X_OK):
                raise ObservationUnavailable("selected image is not executable")
            info = os.fstat(stream.fileno())
            pins[path] = (
                ImageIdentity(info.st_dev, info.st_ino),
                file_digest(stream, "sha256").hexdigest(),
            )
    return pins


def _run_pytest(command, *, cwd, env, timeout):
    process = subprocess.Popen(command, cwd=cwd, env=env, start_new_session=True)
    try:
        if process.wait(timeout=timeout):
            raise ObservationUnavailable("observed pytest command failed")
    finally:
        if process.poll() is None:
            os.killpg(process.pid, signal.SIGKILL)
            process.wait(timeout=5)
    return process.pid


def _trace(args, checkout):
    with TemporaryDirectory(prefix="aitm-macos-git-observer-") as directory:
        scratch = Path(directory)
        capture = scratch / "capture.json"
        ledger_path = scratch / "phases.json"
        environment = {
            key: os.environ[key]
            for key in ("HOME", "LANG", "LC_ALL", "TMPDIR", "TZ", "VIRTUAL_ENV")
            if key in os.environ
        }
        environment.update(
            {
                "PATH": str(args.git_image[0].parent)
                + ":/usr/bin:/bin:/usr/sbin:/sbin",
                "PYTHONDONTWRITEBYTECODE": "1",
                "GIT_CONFIG_GLOBAL": os.devnull,
                "GIT_CONFIG_NOSYSTEM": "1",
                PHASE_LEDGER: str(ledger_path),
                PHASE_CLOCK: "monotonic",
                SELECTED_GIT: str(args.git_image[0]),
            }
        )
        if args.import_root:
            roots = [
                (checkout / root).resolve(strict=True) for root in args.import_root
            ]
            if any(not path.is_relative_to(checkout) for path in roots):
                raise ObservationUnavailable("observer import root left the checkout")
            environment["PYTHONPATH"] = os.pathsep.join(map(str, roots))
        python = Path(sys.executable)
        known_python = {python, python.resolve(strict=True)}
        git_pins = _pins(args.git_image)
        other_pins = _pins((*sorted(known_python), *args.non_git_image))
        observer_path = Path("/usr/bin/eslogger")
        observer_pin = _pins((observer_path,))
        with capture.open("wb") as stream:
            observer = subprocess.Popen(
                (
                    "sudo",
                    "-n",
                    str(observer_path),
                    "--select",
                    "/",
                    "exec",
                    "fork",
                    "exit",
                ),
                stdout=stream,
                stderr=subprocess.DEVNULL,
                start_new_session=True,
            )
            try:
                ready_by = monotonic() + _READINESS_TIMEOUT
                while True:
                    try:
                        _, first = _await_marker(observer, capture, _run_marker(), 0.4)
                        break
                    except ObservationUnavailable:
                        if observer.poll() is not None or monotonic() >= ready_by:
                            raise
                pid = _run_pytest(
                    (
                        str(python),
                        "-m",
                        "pytest",
                        "-p",
                        "no:cacheprovider",
                        "-p",
                        "tools.ci.linux_git_phases",
                        *args.pytest_args,
                    ),
                    cwd=checkout,
                    env=environment,
                    timeout=args.timeout,
                )
                ledger = TraceFiles.ledger(ledger_path)
                if ledger.pid != pid or ledger.exit_code != 0:
                    raise ObservationUnavailable(
                        "pytest phase ledger does not match its process"
                    )
                timebase = _mach_timebase()
                git_images = {
                    path: identity for path, (identity, _) in git_pins.items()
                }
                other_images = {
                    path: identity for path, (identity, _) in other_pins.items()
                }
                drain_by = monotonic() + _DRAIN_TIMEOUT
                while True:
                    records, last = _await_marker(
                        observer, capture, _run_marker(), _DRAIN_TIMEOUT
                    )
                    try:
                        starts = observe_starts(
                            records[first : last + 1],
                            os.getpid(),
                            ledger,
                            git_images,
                            other_images,
                            root_images=known_python,
                            timebase=timebase,
                        )
                        break
                    except _TreeNotDrained:
                        if monotonic() >= drain_by:
                            raise
                        sleep(0.1)
            finally:
                if observer.poll() is None:
                    os.killpg(observer.pid, signal.SIGTERM)
                    try:
                        observer.wait(timeout=5)
                    except subprocess.TimeoutExpired:
                        os.killpg(observer.pid, signal.SIGKILL)
                        observer.wait(timeout=5)
        if (
            _pins(git_pins) != git_pins
            or _pins(other_pins) != other_pins
            or _pins(observer_pin) != observer_pin
        ):
            raise ObservationUnavailable("selected image changed during observation")
        return starts, git_pins, observer_pin[observer_path][1]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", required=True)
    parser.add_argument("--witness", required=True)
    parser.add_argument("--git-image", type=Path, action="append", required=True)
    parser.add_argument("--non-git-image", type=Path, action="append", default=[])
    parser.add_argument(
        "--import-root", choices=_IMPORT_ROOTS, action="append", default=[]
    )
    parser.add_argument("--max-git-starts", type=int, required=True)
    parser.add_argument("--timeout", type=int, default=60)
    parser.add_argument("pytest_args", nargs=argparse.REMAINDER)
    args = parser.parse_args(argv)
    args.pytest_args = (
        args.pytest_args[1:] if args.pytest_args[:1] == ["--"] else args.pytest_args
    )
    if (
        sys.platform != "darwin"
        or os.geteuid() == 0
        or os.environ.get("RUNNER_ENVIRONMENT") != "github-hosted"
        or not args.pytest_args
        or args.git_image[0].name != "git"
        or any(
            path.name != "git" and not path.name.startswith("git-")
            for path in args.git_image
        )
        or any(
            path.name == "git" or path.name.startswith("git-")
            for path in args.non_git_image
        )
        or not 0 <= args.max_git_starts <= 100
        or args.timeout <= 0
    ):
        parser.error(
            "select an unprivileged hosted Darwin serial pytest witness and valid bounds"
        )
    try:
        checkout = Path.cwd()
        source_observer = GitProcessObserver(
            checkout, args.git_image[0], Path("/usr/bin/true")
        )
        identity = source_observer.identity(args.source)
        starts, pins, observer_digest = _trace(args, checkout)
        versions = {
            path: GitProcessObserver(checkout, path, Path("/usr/bin/true")).git_fact(
                "--version"
            )
            for path in pins
            if path.name == "git"
        }
        if source_observer.identity(args.source) != identity:
            raise ObservationUnavailable("observed candidate changed")
    except (
        ObservationUnavailable,
        OSError,
        TypeError,
        ValueError,
        subprocess.SubprocessError,
    ) as error:
        print(f"macOS Git observation unavailable: {error}", file=sys.stderr)
        return 2
    print(
        json.dumps(
            {
                "source": identity,
                "host": {"macos": platform.mac_ver()[0], "machine": platform.machine()},
                "observer": {"path": "/usr/bin/eslogger", "sha256": observer_digest},
                "witness": args.witness,
                "status": "observed"
                if len(starts) <= args.max_git_starts
                else "over-budget",
                "git": [
                    {"path": str(path), "version": versions.get(path), "sha256": digest}
                    for path, (_, digest) in pins.items()
                ],
                "starts": [asdict(start) for start in starts],
            },
            sort_keys=True,
        )
    )
    return 0 if len(starts) <= args.max_git_starts else 2


if __name__ == "__main__":
    raise SystemExit(main())

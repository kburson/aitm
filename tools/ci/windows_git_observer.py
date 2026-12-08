"""Calibrate Windows Git process accounting and observe the installed NTFS proof."""

import argparse
import json
import ntpath
import os
import platform
import re
import subprocess
import sys
from collections import Counter
from dataclasses import asdict
from hashlib import file_digest
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree.ElementTree import ParseError

from tools.ci.linux_git_observer import PHASE_LEDGER, ObservationUnavailable, TraceFiles
from tools.ci.native_validation import pytest_result
from tools.ci.windows_debug_process import DebugTree, Exit, Image, Spawn

SCHEMA = "aitm.windows-git-processes/v1"
CALIBRATION_GIT = "AITM_WINDOWS_GIT_CALIBRATION_BINARY"
CALIBRATION_NEGATIVE = "AITM_WINDOWS_GIT_CALIBRATION_NEGATIVE"
_ENV_KEYS = {
    "comspec",
    "home",
    "lang",
    "path",
    "systemdrive",
    "systemroot",
    "temp",
    "tmp",
    "userprofile",
    "virtual_env",
    "windir",
}


def _key(image):
    return ntpath.normcase(ntpath.normpath(image.path)), image.sha256


def _phase_at(ledger, micros):
    selected = ledger.marks[0]
    for mark in ledger.marks:
        if mark.micros == micros:
            raise ObservationUnavailable("Windows Git start overlaps a phase boundary")
        if mark.micros > micros:
            break
        selected = mark
    return selected


def normalize(events, root, ledger, git_images, other_images):
    git = {_key(image) for image in git_images}
    known = git | {_key(image) for image in other_images}
    spawned, exits = {}, {}
    for event in events:
        if isinstance(event, Spawn):
            parent = spawned.get(event.parent)
            if event.pid in spawned or (
                event.pid != root
                and (
                    parent is None
                    or event.micros < parent.micros
                    or event.parent in exits
                )
            ):
                raise ObservationUnavailable("unattributed Windows process creation")
            if _key(event.image) not in known:
                name = ntpath.basename(event.image.path)
                if not re.fullmatch(r"[A-Za-z0-9_.-]{1,80}", name):
                    name = "unrecognized"
                raise ObservationUnavailable(
                    f"unclassified Windows executable image ({name}, {event.image.sha256[:12]})"
                )
            spawned[event.pid] = event
        elif isinstance(event, Exit):
            if (
                event.pid not in spawned
                or event.pid in exits
                or event.micros < spawned[event.pid].micros
            ):
                raise ObservationUnavailable("ambiguous Windows process exit")
            exits[event.pid] = event
        else:
            raise ObservationUnavailable("unknown Windows lifetime record")
    if root not in spawned or spawned.keys() != exits.keys():
        raise ObservationUnavailable("Windows process tree is incomplete")
    if ledger.pid not in exits or exits[ledger.pid].code != ledger.exit_code:
        raise ObservationUnavailable("Windows pytest and process exits disagree")

    starts = []
    for event in sorted(spawned.values(), key=lambda value: (value.micros, value.pid)):
        if _key(event.image) not in git:
            continue
        current = event
        git_descendant = False
        while current.parent != ledger.pid:
            if current.pid == root or current.parent not in spawned:
                raise ObservationUnavailable(
                    "Windows Git execution outside pytest tree"
                )
            current = spawned[current.parent]
            git_descendant |= _key(current.image) in git
        phase = _phase_at(ledger, current.micros)
        starts.append(
            {
                "pid": event.pid,
                "image": event.image.path,
                "sha256": event.image.sha256,
                "phase": phase.name,
                "node": phase.node,
                "git_descendant": git_descendant,
                "late": event.micros > exits[ledger.pid].micros,
                "exit": exits[event.pid].code,
            }
        )
    return {"starts": starts, "processes": len(spawned)}


class WindowsRuntimes:
    def __init__(self, requested, helpers, root):
        if sys.platform != "win32":
            raise ObservationUnavailable("Windows Git observation requires Windows")
        selected = requested or self.installed_git(root)
        if not selected or not selected.is_absolute():
            raise ObservationUnavailable(
                "an absolute Windows Git executable is required"
            )
        self.root = root
        self.git = self.engine(selected)
        if self.git.is_relative_to(root):
            raise ObservationUnavailable(
                "Windows Git image must be outside the checkout"
            )
        self.environment = {
            key.upper(): value
            for key, value in os.environ.items()
            if key.casefold() in _ENV_KEYS
        }
        system = Path(self.environment["SYSTEMROOT"])
        self.environment["PATH"] = os.pathsep.join(
            map(str, (self.git.parent, system / "System32", system))
        )
        self.git_images = tuple(self.image(path) for path in (self.git, *helpers))
        self.other_images = tuple(
            self.image(path)
            for path in (
                Path(sys.executable),
                Path(sys._base_executable),
                Path(sys.executable).with_name("aitm-effort.exe"),
                Path(os.environ["COMSPEC"]),
            )
        )

    @staticmethod
    def engine(selected):
        selected = selected.resolve(strict=True)
        prefix = selected.parent.parent
        layouts = ("ucrt64", "mingw64")
        if (
            selected.parent.name.casefold() in {"cmd", "bin"}
            and prefix.name.casefold() not in layouts
        ):
            # Pin the actual Git engine for the optional observed lane.
            for layout in layouts:
                engine = prefix / layout / "bin" / "git.exe"
                if engine.is_file():
                    return engine.resolve(strict=True)
        return selected

    @staticmethod
    def installed_git(root):
        for directory in map(Path, os.get_exec_path()):
            if not directory.is_absolute():
                continue
            candidate = directory / "git.exe"
            if candidate.is_file() and not candidate.resolve().is_relative_to(root):
                return candidate
        return None

    @staticmethod
    def image(path):
        if not path.is_absolute():
            raise ObservationUnavailable("runtime image path must be absolute")
        selected = path.resolve(strict=True)
        with selected.open("rb") as stream:
            digest = file_digest(stream, "sha256").hexdigest()
        return Image(str(selected), digest)

    def fact(self, *args):
        result = subprocess.run(
            (str(self.git), *args),
            cwd=self.root,
            env={
                **self.environment,
                "GIT_CONFIG_NOSYSTEM": "1",
                "GIT_CONFIG_GLOBAL": os.devnull,
            },
            capture_output=True,
            check=True,
            timeout=10,
        )
        return result.stdout.decode("ascii").strip()

    def identity(self, candidate):
        commit, tree = self.fact("rev-parse", "HEAD", "HEAD^{tree}").splitlines()
        fmt = self.fact("rev-parse", "--show-object-format")
        width = {"sha1": 40, "sha256": 64}.get(fmt)
        version = self.fact("--version")
        if commit != candidate:
            raise ObservationUnavailable(
                "Windows checkout does not match the candidate"
            )
        if not width or not all(
            re.fullmatch(r"[0-9a-f]+", oid) and len(oid) == width
            for oid in (commit, tree)
        ):
            raise ObservationUnavailable("unsupported Windows checkout object format")
        if not re.fullmatch(r"git version [0-9]+\.[A-Za-z0-9.() _-]+", version):
            raise ObservationUnavailable("invalid selected Windows Git version")
        # Match Windows checkout conversion explicitly since fact() ignores
        # system Git configuration. Git still checks each tracked worktree path.
        if self.fact(
            "-c", "core.autocrlf=true", "status", "--porcelain", "--untracked-files=no"
        ):
            raise ObservationUnavailable(
                "tracked Windows checkout differs from the candidate"
            )
        return {
            "commit": commit,
            "tree": tree,
            "object_format": fmt,
            "git_version": version,
        }

    def observe(self, target, directory, *, calibration, test_results=None):
        ledger_path = directory / "phases.json"
        negative_path = directory / "rejected.json"
        junit = directory / "ntfs.xml"
        junit_args = () if calibration else (f"--junitxml={junit}",)
        environment = {
            **self.environment,
            "PYTHONPATH": str(self.root),
            PHASE_LEDGER: str(ledger_path),
            CALIBRATION_GIT: str(self.git),
            CALIBRATION_NEGATIVE: str(negative_path),
        }
        root, events = DebugTree().run(
            (
                sys.executable,
                "-m",
                "pytest",
                "-p",
                "no:cacheprovider",
                "-p",
                "tools.ci.linux_git_phases",
                "-q",
                "-s",
                *junit_args,
                str(target),
            ),
            cwd=self.root / "packages/aitm-usage",
            environment=environment,
            timeout=90,
        )
        ledger = TraceFiles.ledger(ledger_path)
        outcome = normalize(events, root, ledger, self.git_images, self.other_images)
        if test_results is not None and ledger.exit_code in {0, 1} and junit.is_file():
            tests = self.test_result(junit)
            if tests and (tests["state"] == "failure") == (ledger.exit_code == 1):
                test_results["ntfs_tests"] = tests
        if ledger.exit_code != 0:
            raise ObservationUnavailable("observed Windows pytest command failed")
        if calibration:
            counts = Counter(start["phase"] for start in outcome["starts"])
            negative = self.rejected(negative_path)
            shell = _key(self.other_images[-1])
            non_git = sum(
                isinstance(event, Spawn) and _key(event.image) == shell
                for event in events
            )
            if (
                counts != {"collection": 1, "setup": 1, "call": 2, "teardown": 1}
                or sum(start["late"] for start in outcome["starts"]) != 1
                or any(
                    start["exit"] or start["git_descendant"]
                    for start in outcome["starts"]
                )
                or negative != 2
                or non_git != 1
            ):
                raise ObservationUnavailable("Windows calibration witnesses disagree")
            outcome["rejected_probe"] = {"winerror": negative, "image_created": False}
            outcome["non_git_probe"] = {"observed": True}
        elif not outcome["starts"]:
            raise ObservationUnavailable(
                "no Git starts observed in the installed NTFS witness"
            )
        return outcome

    @staticmethod
    def test_result(path):
        with path.open("rb") as report:
            data = report.read(2**22 + 1)
        try:
            return pytest_result(data) if len(data) <= 2**22 else None
        except (KeyError, ParseError, ValueError):
            return None

    @staticmethod
    def rejected(path):
        return json.loads(path.read_bytes())["winerror"]

    @staticmethod
    def receipt(path, document):
        path.write_text(json.dumps(document, indent=2) + "\n", encoding="utf-8")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--git", type=Path)
    parser.add_argument("--git-helper", type=Path, action="append", default=[])
    parser.add_argument("--source", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    root = Path(__file__).resolve().parents[2]
    report = {
        "schema": SCHEMA,
        "status": "unqualified",
        "host": {
            "system": platform.system(),
            "release": platform.release(),
            "machine": platform.machine(),
        },
    }
    try:
        client = WindowsRuntimes(args.git, args.git_helper, root)
        identity = client.identity(args.source)
        report["source"] = identity
        report["git"] = [asdict(image) for image in client.git_images]
        with TemporaryDirectory(prefix="aitm-windows-observer-") as scratch:
            directory = Path(scratch)
            report["calibration"] = client.observe(
                root / "tools/ci/tests/fixtures/windows_git_calibration.py",
                directory,
                calibration=True,
            )
            report["ntfs"] = client.observe(
                root / "packages/aitm-usage/windows-tests/test_effort_ntfs.py",
                directory,
                calibration=False,
                test_results=report,
            )
        if identity != client.identity(args.source) or any(
            image != client.image(Path(image.path)) for image in client.git_images
        ):
            raise ObservationUnavailable("Windows source or executable changed")
        report["status"] = "calibrated"
    except ObservationUnavailable as error:
        if "ntfs_tests" in report:
            try:
                stable = identity == client.identity(args.source) and all(
                    image == client.image(Path(image.path))
                    for image in client.git_images
                )
            except (
                ObservationUnavailable,
                OSError,
                ValueError,
                KeyError,
                TypeError,
                subprocess.SubprocessError,
            ):
                stable = False
            if not stable:
                del report["ntfs_tests"]
        report["reason"] = str(error)
    except (
        OSError,
        ValueError,
        KeyError,
        TypeError,
        subprocess.SubprocessError,
    ) as error:
        report.pop("ntfs_tests", None)
        report["reason"] = f"observer runtime unavailable ({type(error).__name__})"
    WindowsRuntimes.receipt(args.output, report)
    print(
        report.get("reason")
        or "Windows Git calibration and installed NTFS observation passed"
    )
    return 0 if report["status"] == "calibrated" else 2


if __name__ == "__main__":
    raise SystemExit(main())

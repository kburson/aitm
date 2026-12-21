"""Two fixed checks on reviewed local inputs. No credential or delivery authority."""

import json
import os
import shlex
import tomllib
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from time import time_ns
from xml.etree import ElementTree
from zipfile import BadZipFile

from aitm_core.cli.read_repository import ReadRepository
from aitm_core.store.objects import GitCommandError, GitRuntimeProfile
from aitm_core.verification.process import NativeVerificationProcess, ProcessLaunch

from .inputs import Selection, Unavailable, _local, _verify_build, digest
from .journal import Disposition, Execution, Hold, Journal, Receipt
from .resolve import Snapshot

_UNIT = "uv run --locked --all-packages python -m pytest packages/aitm-core/tests/unit"
_EMPTY = sha256(b"").hexdigest()
_TIMEOUT = 600


@dataclass(frozen=True)
class Tools:
    uv: Path
    environment: Path


@dataclass(frozen=True)
class Process:
    selection: Selection
    tools: Tools | None
    expected: str


def _check(ok, reason):
    if not ok:
        raise Hold(reason)


def _hash(*parts):
    return sha256(json.dumps(parts, sort_keys=True).encode()).hexdigest()


def _launch(root, tools, home):
    env = dict(
        HOME=str(home),
        TMPDIR=str(home),
        XDG_CONFIG_HOME=str(home),
        PATH="/usr/bin:/bin",
        GIT_CONFIG_GLOBAL=os.devnull,
        GIT_CONFIG_NOSYSTEM="1",
        GIT_TERMINAL_PROMPT="0",
        GIT_ALLOW_PROTOCOL="",
        UV_NO_CONFIG="1",
        UV_OFFLINE="1",
        UV_NO_ENV_FILE="1",
        UV_PYTHON_DOWNLOADS="never",
        UV_CACHE_DIR=str(home / "cache"),
        UV_PROJECT_ENVIRONMENT=str(tools.environment),
        UV_PYTHON=str((tools.environment / "bin/python").resolve(strict=True)),
        PYTHONDONTWRITEBYTECODE="1",
        PYTHONNOUSERSITE="1",
        PYTEST_ADDOPTS=shlex.join(
            ["-o", f"cache_dir={home / 'pytest'}", f"--junitxml={home / 'results.xml'}"]
        ),
    )
    return ProcessLaunch((str(tools.uv), *_UNIT.split()[1:]), root, env)


def _inventory(tools):
    def stop(error):
        raise error

    rows = []
    for path in (tools.uv, tools.environment):
        _check(
            path.is_absolute() and path.resolve(strict=True) == path,
            "ambiguous tool path",
        )
    for directory, dirs, files in os.walk(tools.environment, onerror=stop):
        for name in dirs:
            _check(not (Path(directory) / name).is_symlink(), "linked directory")
        for name in files:
            path = Path(directory) / name
            relative = path.relative_to(tools.environment)
            if path.is_symlink():
                _check(
                    relative.parent == Path("bin")
                    and name.startswith("python")
                    and path.is_file(),
                    "unexpected environment link",
                )
            _check(path.is_file(), "unexpected environment entry")
            rows.append((str(relative), str(path.resolve(strict=True)), digest(path)))
    return digest(tools.uv), _hash(sorted(rows))


def specification(
    snapshot: Snapshot, check: str, selection: Selection, tools: Tools | None
) -> str:
    """Compute a proposed expectation for separate operator review, never approval."""
    s = selection
    b = s.build
    _check(
        (
            s.repository_id,
            s.project,
            s.trunk,
            s.candidate,
            s.tree,
            (b.manifest_digest, b.python_digest, b.launcher_digest),
        )
        == (
            snapshot.repository_id,
            snapshot.project,
            snapshot.trunk,
            snapshot.candidate,
            snapshot.tree,
            snapshot.build,
        ),
        "selection mismatch",
    )
    pins = ("local-check/v1", check, snapshot.fingerprint, str(s.root))
    if check == "identity":
        return _hash(*pins, "exact installed identity")
    if check != "core-unit" or tools is None:
        raise Hold("unsupported check or missing tools")
    launch = _launch(s.root, tools, Path("<private-home>"))
    return _hash(
        *pins,
        launch.argv,
        launch.environment,
        _inventory(tools),
        _TIMEOUT,
        "exit zero and passing pytest cases",
    )


def _preflight(snapshot, check, process):
    s = process.selection
    _check(
        process.expected
        and process.expected == specification(snapshot, check, s, process.tools),
        "unreviewed specification",
    )
    _check(
        s.root.is_absolute() and s.root.resolve(strict=True) == s.root,
        "ambiguous candidate",
    )
    profile = GitRuntimeProfile(
        environment={
            "GIT_OPTIONAL_LOCKS": "0",
            "GIT_NO_LAZY_FETCH": "1",
            "GIT_ALLOW_PROTOCOL": "",
        }
    )
    repo = ReadRepository(s.root, "refs/heads/planning", profile=profile)
    _local(s, repo)
    _verify_build(s.build, repo)
    _check(
        not repo._git("status", "--porcelain=v1", "--ignored", "--untracked-files=all"),
        "unexpected checkout contents",
    )
    policy = (s.root / "aitm.user.toml").read_bytes()
    _check(
        sha256(policy).hexdigest() == snapshot.policy
        and tomllib.loads(policy.decode())["test"]["command"] == _UNIT,
        "unapproved test policy",
    )


def _passes(raw):
    suite = ElementTree.fromstring(raw)
    _check(
        suite.tag == "testsuites" and len(suite) == 1 and suite[0].tag == "testsuite",
        "missing pytest suite",
    )
    tests = suite[0].findall("testcase")
    _check(
        len(tests) == int(suite[0].attrib["tests"])
        and all(int(suite[0].attrib[k]) == 0 for k in ("errors", "failures")),
        "inconsistent pytest result",
    )
    count = 0
    for test in tests:
        _check(
            test.get("name")
            and test.find("failure") is None
            and test.find("error") is None,
            "invalid pytest case",
        )
        count += int(test.find("skipped") is None)
    _check(
        count > 0 and count + int(suite[0].attrib["skipped"]) == len(tests),
        "no confirmed passes",
    )
    return count


def _execute(snapshot, process, check):
    start = time_ns()
    if check == "identity":
        observed = specification(snapshot, check, process.selection, None)
        _check(observed == process.expected, "identity mismatch")
        return Execution(
            planning=snapshot.planning,
            specification=process.expected,
            invocation=observed,
            started=start,
            ended=time_ns(),
            status=0,
            failure=None,
            stdout=_EMPTY,
            stderr=_EMPTY,
            report=None,
            passes=0,
        )
    with TemporaryDirectory(prefix="aitm-check-", dir="/tmp") as directory:
        home = Path(directory).resolve(strict=True)
        launch = _launch(process.selection.root, process.tools, home)
        out, err = home / "stdout", home / "stderr"
        child = NativeVerificationProcess(timeout=_TIMEOUT).start(launch, out, err)
        result = child.finish()
        end = time_ns()
        _check(
            child.argv == launch.argv
            and launch == _launch(process.selection.root, process.tools, home),
            "different command",
        )
        report = None
        passes = 0
        if result.returncode == 0 and result.failure is None:
            raw = (home / "results.xml").read_bytes()
            passes = _passes(raw)
            report = sha256(raw).hexdigest()
        return Execution(
            planning=snapshot.planning,
            specification=process.expected,
            invocation=_hash(child.argv, str(launch.cwd), launch.environment),
            started=start,
            ended=end,
            status=result.returncode,
            failure=result.failure,
            stdout=digest(out),
            stderr=digest(err),
            report=report,
            passes=passes,
        )


def _receipt(cycle, check, spec, challenge, execution):
    _check(execution.specification == spec, "expectation mismatch")
    _check(0 < execution.started <= execution.ended, "invalid timing")
    passed = execution.status == 0 and execution.failure is None
    if check == "identity":
        _check(passed and execution.invocation == spec, "identity mismatch")
    elif check != "core-unit" or (
        passed and (execution.passes <= 0 or not execution.report)
    ):
        raise Hold("missing execution evidence")
    evidence = _hash(cycle, check, spec, challenge, execution.model_dump())
    return Receipt(
        challenge=challenge, passed=passed, evidence=evidence, execution=execution
    )


def validate(receipt: Receipt, cycle: str, check: str, expected: str) -> None:
    """Check consistency after the journal has matched the durable challenge."""
    e = receipt.execution
    _check(
        expected
        and e
        and receipt == _receipt(cycle, check, expected, receipt.challenge, e),
        "changed or missing execution",
    )


def run_check(
    snapshot: Snapshot, cycle: str, check: str, journal: Journal, process: Process
) -> Disposition:
    """Reserve first. Leave interrupted, changed or unsubstantiated attempts pending."""
    try:
        _preflight(snapshot, check, process)
        spec = process.expected
        claim = journal.reserve(snapshot, cycle, check, spec)
        if isinstance(claim, Disposition):
            validate(claim.receipt, cycle, check, spec)
            return claim
        _check(
            (claim.spec, claim.snapshot) == (spec, snapshot.fingerprint),
            "claim mismatch",
        )
        execution = _execute(snapshot, process, check)
        _preflight(snapshot, check, process)
        return journal.finish(
            claim, _receipt(cycle, check, spec, claim.challenge, execution)
        )
    except Hold:
        raise
    except (
        OSError,
        GitCommandError,
        Unavailable,
        BadZipFile,
        KeyError,
        TypeError,
        ValueError,
        ElementTree.ParseError,
    ):
        raise Hold("unavailable or inconsistent local evidence") from None

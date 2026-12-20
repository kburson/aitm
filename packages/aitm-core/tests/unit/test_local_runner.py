"""No child, reader, operator paths or network. Real disposable journal."""

from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock
from uuid import uuid4

import pytest

from aitm_core.local_checks import runner as r
from aitm_core.local_checks.inputs import Build, Selection, digest
from aitm_core.local_checks.journal import Hold, Journal
from aitm_core.local_checks.resolve import Issue, Snapshot
from aitm_core.verification.process import ProcessResult

GOOD = b'<testsuites><testsuite tests="1" failures="0" errors="0" skipped="0"><testcase name="test_pass"/></testsuite></testsuites>'
BAD = GOOD.replace(b'failures="0"', b'failures="1"').replace(
    b"/>", b"><failure/></testcase>"
)


@pytest.fixture
def case(tmp_path, monkeypatch):
    base = tmp_path.resolve()
    work = base / "candidate"
    env = base / "env"
    for d in (work, env, env / "bin", base / "data", base / "pin"):
        d.mkdir(mode=0o700)
    uv = base / "uv"
    uv.write_bytes(b"uv")
    (env / "bin/python").write_bytes(b"python")
    policy = work / "aitm.user.toml"
    policy.write_text(
        '[test]\ncommand = "uv run --locked --all-packages python -m pytest packages/aitm-core/tests/unit"\n'
    )
    project = str(uuid4())
    sel = Selection(
        work,
        Build(base / "manifest", "manifest", "py", "launcher"),
        project,
        42,
        "base",
        "planning",
        "head",
        "tree",
    )

    def issue(n):
        return Issue(n, n + 10, "url", "title", "open", "body", "criteria")

    snap = Snapshot(
        project,
        42,
        issue(2),
        issue(1),
        issue(3),
        5,
        (),
        (),
        digest(policy),
        "base",
        "head",
        "tree",
        ("manifest", "py", "launcher"),
        "planning",
        (),
    )
    repo = Mock()
    repo._git.return_value = b""
    monkeypatch.setattr(r, "ReadRepository", lambda *a, **kw: repo)
    monkeypatch.setattr(r, "_local", Mock())
    monkeypatch.setattr(r, "_verify_build", Mock())
    j = Journal(base / "data", base / "pin", project)
    j.create()
    tools = r.Tools(uv, env)
    c = SimpleNamespace(
        s=snap,
        sel=sel,
        tools=tools,
        j=j,
        cycle=str(uuid4()),
        report=GOOD,
        code=0,
        failure=None,
        argv=None,
        calls=[],
        after=lambda: None,
        repo=repo,
    )

    def start(launch, out, err):
        c.calls.append(launch)
        out.write_bytes(b"1 passed in 0.1s")
        err.write_bytes(b"")
        if c.report is not None:
            (Path(launch.environment["HOME"]) / "results.xml").write_bytes(c.report)
        c.after()
        return SimpleNamespace(
            argv=c.argv or launch.argv, finish=lambda: ProcessResult(c.code, c.failure)
        )

    monkeypatch.setattr(
        r.NativeVerificationProcess, "start", lambda self, *args: start(*args)
    )
    c.expected = {
        k: r.specification(snap, k, sel, tools) for k in ("identity", "core-unit")
    }

    def run(check="core-unit"):
        return r.run_check(
            c.s, c.cycle, check, c.j, r.Process(c.sel, c.tools, c.expected.get(check))
        )

    c.run = run
    return c


def test_identity_without_child(case):
    c = case
    assert c.run("identity").receipt.passed
    assert c.run("identity").replay and not c.calls
    c.s = replace(c.s, policy="changed")
    with pytest.raises(Hold):
        c.run("identity")


def test_pass_restart_new_cycle_and_no_reader_secrets(case, monkeypatch):
    c = case
    for name in (
        "GH_TOKEN",
        "GITHUB_TOKEN",
        "SSH_AUTH_SOCK",
        "HOME",
        "GIT_ASKPASS",
        "PYTHONPATH",
        "UV_INDEX",
        "PYTEST_ADDOPTS",
    ):
        monkeypatch.setenv(name, "reader-secret")
    result = c.run()
    assert result.receipt.passed and not result.replay
    (launch,) = c.calls
    assert launch.argv == (
        str(c.tools.uv),
        "run",
        "--locked",
        "--all-packages",
        "python",
        "-m",
        "pytest",
        "packages/aitm-core/tests/unit",
    )
    assert launch.cwd == c.sel.root
    env = launch.environment
    assert env["UV_OFFLINE"] == "1" and env["UV_PROJECT_ENVIRONMENT"] == str(
        c.tools.environment
    )
    assert not Path(env["HOME"]).exists()
    assert not {
        "GH_TOKEN",
        "GITHUB_TOKEN",
        "SSH_AUTH_SOCK",
        "GIT_ASKPASS",
        "PYTHONPATH",
        "UV_INDEX",
    }.intersection(env)
    assert "reader-secret" not in str(env)
    c.j = replace(c.j)
    assert c.run() == replace(result, replay=True)
    assert len(c.calls) == 1
    c.cycle = str(uuid4())
    assert c.run().receipt.challenge != result.receipt.challenge
    assert len(c.calls) == 2


@pytest.mark.parametrize(
    "argv", [("/usr/bin/true",), ("/bin/echo", "1 passed in 0.1s")]
)
def test_mimic_with_exact_output_and_report(case, argv):
    case.argv = argv
    with pytest.raises(Hold):
        case.run()
    with pytest.raises(Hold):
        case.run()
    assert len(case.calls) == 1


@pytest.mark.parametrize(
    "report", [None, b"", b"<testsuites/>", GOOD.replace(b'1"', b'0"'), BAD]
)
def test_missing_or_contradictory_success(case, report):
    case.report = report
    with pytest.raises(Hold):
        case.run()
    with pytest.raises(Hold):
        case.run()
    assert len(case.calls) == 1


@pytest.mark.parametrize("failure", [None, "timeout", "output-limit"])
def test_failure_survives_replay(case, failure):
    case.code = 1
    case.report = BAD if failure is None else None
    case.failure = failure
    result = case.run()
    assert not result.receipt.passed
    assert case.run() == replace(result, replay=True)
    assert len(case.calls) == 1


@pytest.mark.parametrize(
    "change",
    ["uv", "python", "dirty", "candidate", "snapshot", "command", "missing", "check"],
)
def test_refuse_before_reserve(case, change):
    c = case
    if change == "uv":
        c.tools.uv.write_bytes(b"other")
    if change == "python":
        (c.tools.environment / "bin/python").write_bytes(b"other")
    if change == "dirty":
        c.repo._git.return_value = b"!! conftest.py"
    if change == "candidate":
        c.sel = replace(c.sel, tree="other")
    if change == "snapshot":
        c.s = replace(c.s, fields=(("rank", 100),))
    if change == "command":
        (c.sel.root / "aitm.user.toml").write_text('[test]\ncommand = "true"')
    if change == "missing":
        c.expected.clear()
    with pytest.raises(Hold):
        c.run("shell" if change == "check" else "core-unit")
    assert not c.calls
    with pytest.raises(Hold, match="missing claim"):
        c.j.verify(c.s, c.cycle, "core-unit", "d" * 64)


def test_post_exit_drift(case):
    case.after = lambda: case.tools.uv.write_bytes(b"changed")
    with pytest.raises(Hold):
        case.run()
    case.tools.uv.write_bytes(b"uv")
    with pytest.raises(Hold):
        case.run()
    assert len(case.calls) == 1


@pytest.mark.parametrize(
    "field",
    [
        "challenge",
        "passed",
        "evidence",
        "execution",
        "status",
        "stdout",
        "timing",
        "cycle",
    ],
)
def test_receipt_substitution(case, field):
    c = case
    original = c.run().receipt
    changed = {
        "challenge": "f" * 64,
        "passed": False,
        "evidence": "0" * 64,
        "execution": None,
    }
    receipt = original
    if field in changed:
        receipt = original.model_copy(update={field: changed[field]})
    elif field == "cycle":
        c.cycle = str(uuid4())
    else:
        k, v = {
            "status": ("status", 1),
            "stdout": ("stdout", "e" * 64),
            "timing": ("ended", 0),
        }[field]
        receipt = original.model_copy(
            update={"execution": original.execution.model_copy(update={k: v})}
        )
    with pytest.raises(Hold):
        r.validate(receipt, c.cycle, "core-unit", c.expected["core-unit"])

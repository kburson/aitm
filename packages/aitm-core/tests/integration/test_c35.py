"""Qualify captured verification with seeded Git authority and a real uv child."""

import os
import sys
from hashlib import sha256
from json import loads
from pathlib import Path
from shutil import which
from subprocess import run as run_process
from types import SimpleNamespace

import pytest
from typer.testing import CliRunner

from aitm_core import services
from aitm_core.cli import doctor as doctor_cli
from aitm_core.cli import test as test_cli
from aitm_core.cli import test_prepare
from aitm_core.cli.app import build_cli
from aitm_core.config import CONFIG_PATH, resolve_policy
from aitm_core.events import core_reducers, fold
from aitm_core.execution import admission
from aitm_core.models.common import LocalOutcome, RefObservation, RefreshResult
from aitm_core.models.operations import story_event_path
from aitm_core.setup import doctor, init
from aitm_core.store.workspace import Workspace
from aitm_core.verification import receipts, run
from aitm_core.verification.lanes import UnavailableLane
from tests.integration.test_c34 import wheel_origin as wheel_origin
from tests.support.c07 import WORKFLOW, WORKFLOW_BYTES, settings_at
from tests.unit.test_c32 import execution_boundary as execution_boundary

VERIFY = b"""\
import os
import stat
from pathlib import Path

import fixture_dep

assert fixture_dep.VALUE == 41
assert not (Path.cwd().stat().st_mode & stat.S_IWUSR)
assert not (Path(__file__).stat().st_mode & stat.S_IWUSR)
assert os.environ["PYTHONDONTWRITEBYTECODE"] == "1"
scratch = Path(os.environ["TMPDIR"])
assert not scratch.is_relative_to(Path.cwd())
(scratch / "test-output").write_text("writable")
print("captured dependency", fixture_dep.VALUE)
"""


@pytest.fixture(autouse=True)
def captured_processes(tmp_path):
    selected = which("uv")
    assert selected is not None
    uv = str(Path(selected).resolve(strict=True))
    lock = (
        uv,
        "--no-config",
        "lock",
        "--no-index",
        "--no-python-downloads",
        "--cache-dir",
        str(tmp_path / "lock-cache"),
        "--python",
        sys.executable,
    )
    sync = (
        uv,
        "--no-config",
        "sync",
        "--locked",
        "--no-build",
        "--no-install-workspace",
        "--no-editable",
        "--no-python-downloads",
        "--link-mode",
        "copy",
        "--python",
        str(Path(sys.executable).resolve()),
    )
    verify = (
        uv,
        "--no-config",
        "run",
        "--no-sync",
        "--offline",
        "--no-python-downloads",
        "--",
        "python",
        "verify.py",
    )
    exports = []
    active = True

    def guard(event, args):
        if not active:
            return
        if event == "subprocess.Popen":
            executable, argv, cwd, env = args
            assert executable == uv, f"Unexpected C35 subprocess: {argv}"
            argv = tuple(argv)
            if argv == lock:
                assert Path(cwd) == tmp_path / "worktree"
            elif argv == sync or argv == verify:
                export = Path(cwd)
                assert export.name == "source" and export.parent.name.startswith(
                    "aitm-capture-"
                )
                assert env is not None and env["HOME"] == env["TMPDIR"]
                assert not Path(env["TMPDIR"]).is_relative_to(export)
                if argv == verify:
                    assert env["PYTHONDONTWRITEBYTECODE"] == "1"
                    assert Path(env["UV_PROJECT_ENVIRONMENT"]).is_dir()
                    exports.append(export.parent)
            else:
                assert argv == (uv, "--version") and cwd is None, argv
        elif event in {
            "os.exec",
            "os.fork",
            "os.forkpty",
            "os.posix_spawn",
            "os.system",
        }:
            raise AssertionError(f"Unexpected C35 process event: {event}")

    sys.addaudithook(guard)
    try:
        yield lock, verify, exports
    finally:
        active = False


@pytest.fixture
def captured_authority(execution_boundary, tmp_path, monkeypatch):
    service, request = execution_boundary
    anchor = service.installation
    repo = anchor.repository
    root = tmp_path / "worktree"
    root.mkdir()
    repo.root = root
    default = anchor.store.code_default_ref
    source_base = request.candidate.source.commit
    blobs = {}
    store_git = repo._git
    require_binding = Workspace.require
    planning = repo.tip()

    def install_tree(ref, commit, files):
        tree = sha256(
            b"".join(
                name.encode() + b"\0" + sha256(raw).digest()
                for name, raw in sorted(files.items())
            )
        ).hexdigest()[:40]
        assert commit not in repo.code_trees
        repo.code_trees[commit] = tree
        blobs[tree] = dict(files)
        repo.refs.refs[ref] = commit
        return {"commit": commit, "tree": tree}

    def read_blobs(tree, paths):
        files = (
            {story_event_path(request.story): repo.log}
            if tree == repo.tip().tree
            else blobs[tree]
        )
        return {path: files[path] for path in paths}

    def tree_entry(path, raw):
        return (
            b"100644 blob "
            + sha256(raw).hexdigest()[:40].encode()
            + b"\t"
            + path.encode()
            + b"\0"
        )

    def git(*args):
        if args == ("worktree", "list", "--porcelain", "-z"):
            return (
                b"worktree "
                + os.fsencode(root)
                + b"\0branch "
                + repo.branch.encode()
                + b"\0\0"
            )
        if args == ("ls-files", "-v", "-z"):
            tree = repo.code_trees[repo.refs.refs[repo.branch]]
            return b"".join(b"H " + path.encode() + b"\0" for path in blobs[tree])
        if args[:3] == ("ls-tree", "-r", "-z"):
            _, _, _, tree = args
            assert tree == repo.code_trees[repo.refs.refs[repo.branch]]
            return b"".join(tree_entry(path, raw) for path, raw in blobs[tree].items())
        if args[:3] == ("--literal-pathspecs", "ls-tree", "-z"):
            _, _, _, tree, separator, path = args
            assert (
                tree == repo.code_trees[repo.refs.refs[default]] and separator == "--"
            )
            assert path in {CONFIG_PATH, WORKFLOW}
            return tree_entry(path, blobs[tree][path])
        if args == ("show-ref", "--verify", "--hash", default):
            return repo.refs.refs[default].encode() + b"\n"
        if args == ("cat-file", "-t", repo.refs.refs[default]):
            return b"commit\n"
        if args == ("check-ref-format", repo.ref):
            return b""
        if args == ("rev-parse", "--path-format=absolute", "--git-path", "hooks"):
            return os.fsencode(tmp_path / "hooks") + b"\n"
        return store_git(*args)

    def git_status(command, *args):
        match (command, *args):
            case ("symbolic-ref", "-q", "HEAD"):
                return SimpleNamespace(
                    returncode=0, stdout=repo.branch.encode() + b"\n"
                )
            case ("symbolic-ref", "-q", ref):
                assert ref in {default, repo.branch}
                return SimpleNamespace(returncode=1)
            case ("rev-parse", "--verify", "--quiet", ref):
                assert ref in {default, repo.branch}
                return SimpleNamespace(
                    returncode=0, stdout=repo.refs.refs[ref].encode() + b"\n"
                )
            case ("merge-base", "--is-ancestor", old, new):
                assert (old, new) in {
                    (source_base, repo.refs.refs[repo.branch]),
                    (repo.refs.refs[default], repo.refs.refs[default]),
                }
            case (
                "--no-optional-locks",
                "diff",
                "--quiet",
                "--no-ext-diff",
                "--ignore-submodules=none",
                commit,
                "--",
            ):
                assert commit == repo.refs.refs[repo.branch]
            case _:
                raise AssertionError((command, *args))
        return SimpleNamespace(returncode=0)

    def repository(path, ref):
        assert path == root
        assert ref in {
            repo.ref,
            "refs/heads/aitm-test-probe",
            "refs/heads/aitm-prepare-probe",
            "refs/heads/aitm-doctor-probe",
        }
        return repo

    def require(workspace, *coordinates):
        return require_binding(workspace, *coordinates).model_copy(
            update={
                "worktree": str(root),
                "planning": {"commit": planning.revision, "tree": planning.tree},
            }
        )

    def preflight(installation, *, ports=None, cached=False):
        assert installation == anchor
        result = repo.preflight(installation, ports=ports)
        result.evidence = ()
        result.policy = resolve_policy(
            installation,
            RefreshResult(
                local=RefObservation(
                    ref=default, observed_commit=repo.refs.refs[default]
                )
            ),
        )
        return result

    def history(store, revision, *, repository):
        assert (
            store == anchor.store
            and repository is repo
            and revision == repo.tip().revision
        )
        return SimpleNamespace(outcome=LocalOutcome.COMPLETED, reason=None)

    monkeypatch.setattr(repo, "_git", git)
    monkeypatch.setattr(repo, "_run", git_status)
    monkeypatch.setattr(repo, "read_blobs", read_blobs, raising=False)
    monkeypatch.setattr(Workspace, "require", require)
    for module in (doctor_cli, init, test_cli, test_prepare):
        monkeypatch.setattr(module, "Repository", repository)
    for module in (admission, doctor, run, test_prepare):
        monkeypatch.setattr(module, "preflight_policy", preflight)
    monkeypatch.setattr(doctor, "validate_history", history)
    monkeypatch.setattr(
        services,
        "bound_attempt_check",
        lambda context, _: service.ports.attempt_preflight(context),
    )
    monkeypatch.chdir(root)

    settings = settings_at(anchor.store.root_commit).replace(
        "uv run pytest", "uv run python verify.py"
    )
    allow = settings.replace('prepare_network = "deny"', 'prepare_network = "allow"')

    def policy(commit, content):
        install_tree(
            default,
            commit,
            {
                CONFIG_PATH: content.encode(),
                WORKFLOW: WORKFLOW_BYTES,
                ".gitignore": b"/.aitm/\n",
            },
        )
        return preflight(anchor, cached=True).policy

    committed = policy("1" * 40, allow)
    init._record_installation(anchor, committed.revision)
    assert init._active_installation(repo) == (anchor, committed.revision)
    assert (
        committed.config.test.prepare_network == "allow" and not committed.writes_fenced
    )
    return root, repo, request, install_tree, settings, policy


def test_captured_run(
    captured_authority, captured_processes, wheel_origin, monkeypatch
):
    root, repo, request, install_tree, settings, policy = captured_authority
    lock, verify, exports = captured_processes
    server, wheel_url, hits = wheel_origin
    project = root / "pyproject.toml"
    project.write_text(f"""[project]
name = "capture-fixture"
version = "1.0.0"
requires-python = ">=3.13"
dependencies = ["fixture-dep @ {wheel_url}"]
""")
    locked = run_process(lock, cwd=root, capture_output=True, text=True, check=False)
    assert locked.returncode == 0, locked.stderr
    files = {
        "pyproject.toml": project.read_bytes(),
        "uv.lock": (root / "uv.lock").read_bytes(),
    }
    succeeded_source = install_tree(
        repo.branch, "d" * 40, {**files, "verify.py": VERIFY}
    )
    arguments = (
        str(request.story),
        "--binding",
        request.binding,
        "--generation",
        str(request.generation),
        "--session",
        request.session,
    )
    app = build_cli()

    def cli(exit_code, *args):
        result = CliRunner().invoke(app, ["--json", *args])
        assert result.exit_code == exit_code, (result.output, result.exception)
        return loads(result.output)

    lock_hits = len(hits)
    prepared = cli(0, "test", "prepare", *arguments)
    assert prepared["local"] == "completed", prepared["evidence"]
    assert len(hits) > lock_hits
    hit_count = len(hits)

    result = cli(0, "test", *arguments)
    assert result["local"] == "completed", result
    receipt_path = Path(loads(result["evidence"][0])["receipt"])
    receipt = loads(receipt_path.read_bytes())
    assert receipt["result"] == "passed"
    assert (
        receipt["selected_assurance"]
        == receipt["proven_assurance"]
        == "captured-export"
    )
    assert receipt["source"] == succeeded_source
    assert receipt["command"] == list(verify)
    output = receipt_path.with_name("stdout.log").read_bytes()
    assert output == b"captured dependency 41\n"
    assert receipt["stdout_sha256"] == sha256(output).hexdigest()
    assert (
        receipt["stderr_sha256"]
        == sha256(receipt_path.with_name("stderr.log").read_bytes()).hexdigest()
    )
    assert receipt["stdout_sha256"] != receipt["stderr_sha256"]
    assert len(hits) == hit_count
    (exported,) = exports
    assert not exported.exists()

    path = story_event_path(request.story)
    raw = repo.read_blobs(repo.tip().tree, (path,))[path]
    attempts = fold(raw.splitlines(keepends=True), core_reducers()).domains["attempts"]
    attempt = attempts.attempts[request.attempt]
    (completed,) = (events[-1] for events in attempt.executions.values())
    reader = receipts.read_retained_capture
    digest = receipt["policy_digest"]
    retained = reader(repo, completed, story=request.story, policy=digest)
    assert retained is not None
    assert sha256(retained).hexdigest() == receipt["capture_manifest"]
    assert loads(retained)["source"] == receipt["source"]
    assert reader(repo, completed, story=request.story + 1, policy=digest) is None
    manifest = receipt_path.with_name("manifest.json")
    manifest.write_bytes(retained + b" ")
    assert reader(repo, completed, story=request.story, policy=digest) is None
    manifest.unlink()
    assert reader(repo, completed, story=request.story, policy=digest) is None

    diagnosis = cli(0, "doctor")
    assert "lane-probe" not in diagnosis["pending"]
    assert any("captured-export" in line for line in diagnosis["evidence"])

    refused_source = install_tree(
        repo.branch, "e" * 40, {**files, "verify.py": VERIFY + b"raise SystemExit(7)\n"}
    )
    prepared = cli(0, "test", "prepare", *arguments)
    assert prepared["local"] == "completed", prepared["evidence"]
    hit_count = len(hits)
    server.shutdown()
    failed = cli(1, "test", *arguments)
    assert failed["local"] == "refused", failed
    failed_receipt = loads(Path(loads(failed["evidence"][0])["receipt"]).read_bytes())
    assert failed_receipt["result"] == "failed"
    assert failed_receipt["exit_code"] == 7
    assert failed_receipt["source"] == refused_source
    assert len(hits) == hit_count
    assert failed_receipt["capture_manifest"] != receipt["capture_manifest"]
    assert len(exports) == 2 and not any(export.exists() for export in exports)

    revision = repo.tip()
    policy(
        "2" * 40,
        settings.replace('assurance = "captured-export"', 'assurance = "contained"'),
    )

    def unavailable(assurance):
        assert assurance == "contained"
        return UnavailableLane("c35 fixture")

    monkeypatch.setattr(run, "select_lane", unavailable)
    pending = cli(5, "test", *arguments)
    assert pending["local"] == "unavailable", pending
    assert "lane-probe" in pending["pending"]
    assert repo.tip() == revision
    assert len(exports) == 2
    lines = repo.read_blobs(revision.tree, (path,))[path]
    starts = [
        event
        for event in map(loads, lines.splitlines())
        if event["type"] == "core.execution.recorded"
        and event["data"]["phase"] == "started"
    ]
    assert len(starts) == 2

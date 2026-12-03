"""Exercise captured verification workflow with faked runtimes."""

import stat
import subprocess
from contextlib import contextmanager
from hashlib import sha256
from json import loads
from pathlib import Path
from shutil import rmtree
from types import SimpleNamespace

import pytest
from typer.testing import CliRunner

from aitm_core.cli import test_prepare
from aitm_core.cli.app import build_cli
from aitm_core.events import core_reducers, fold
from aitm_core.execution import executor
from aitm_core.models.operations import story_event_path
from aitm_core.verification import receipts, run
from aitm_core.verification.lanes import UnavailableLane
from aitm_core.verification.process import ProcessResult
from aitm_core.verification.provision import EnvironmentResult
from tests.support.c35 import captured_authority as captured_authority
from tests.unit.test_c32 import execution_boundary as execution_boundary

VERIFY = b"print('captured dependency', 41)\n"


@pytest.fixture
def failed_process():
    return ProcessResult(7)


@pytest.fixture
def captured_processes(monkeypatch, tmp_path, failed_process):
    uv = str(tmp_path / "uv")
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
    process_events = []
    prepared_sources = set()
    prepared = SimpleNamespace(
        directory=tmp_path / "runtime",
        receipt=SimpleNamespace(
            identity=SimpleNamespace(
                digest="a" * 64, tools=SimpleNamespace(installer=uv)
            ),
            inventory_digest="b" * 64,
        ),
    )

    def prepare(_installation, _binding, _policy, capture, *, offline):
        assert not offline
        prepared_sources.add(capture.candidate)
        return EnvironmentResult("ready", prepared)

    def use_prepared(_installation, _binding, _policy, capture, *, offline):
        assert offline
        assert capture.candidate in prepared_sources
        return EnvironmentResult("ready", prepared)

    def validate(_installation, _binding, _policy, capture, environment):
        assert capture.candidate in prepared_sources and environment is prepared
        return EnvironmentResult("ready", prepared)

    class Process:
        def start(self, launch, stdout, stderr):
            assert launch.argv == verify
            export = launch.cwd
            assert export.name == "source" and export.parent.name.startswith(
                "aitm-capture-"
            )
            assert not (export.stat().st_mode & stat.S_IWUSR)
            script = export / "verify.py"
            assert not (script.stat().st_mode & stat.S_IWUSR)
            assert launch.environment["HOME"] == launch.environment["TMPDIR"]
            assert not Path(launch.environment["TMPDIR"]).is_relative_to(export)
            assert launch.environment["PYTHONDONTWRITEBYTECODE"] == "1"
            assert launch.environment["UV_PROJECT_ENVIRONMENT"] == str(
                prepared.directory
            )
            exports.append(export.parent)
            process_events.append("start")

            def finish():
                process_events.append("finish")
                stdout.write_bytes(b"captured dependency 41\n")
                stderr.write_bytes(b"")
                return (
                    ProcessResult(0)
                    if script.read_bytes() == VERIFY
                    else failed_process
                )

            class Running:
                def __call__(self):
                    return finish()

                def finish(self):
                    return finish()

                def discard(self):
                    assert export.exists()
                    assert Path(launch.environment["TMPDIR"]).exists()
                    process_events.append("discard")

            return Running()

    def deny_process(*args, **kwargs):
        pytest.fail("captured workflow reached the installed process runtime")

    monkeypatch.setattr(subprocess, "Popen", deny_process)
    monkeypatch.setattr(test_prepare, "provision", prepare)
    monkeypatch.setattr(run, "provision", use_prepared)
    monkeypatch.setattr(run, "validate_environment", validate)
    monkeypatch.setattr(run, "NativeVerificationProcess", Process)
    return verify, exports, process_events


@pytest.mark.parametrize(
    "failed_process",
    [ProcessResult(7), ProcessResult(0, "output-limit")],
    ids=["nonzero-exit", "output-limit-with-zero-exit"],
)
def test_captured_run(
    captured_authority, captured_processes, failed_process, monkeypatch
):
    _root, repo, request, install_tree, settings, policy = captured_authority
    verify, exports, _ = captured_processes
    files = {
        "pyproject.toml": b'[project]\nname = "fixture"\n',
        "uv.lock": b"version = 1\n",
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

    prepared = cli(0, "test", "prepare", *arguments)
    assert prepared["local"] == "completed", prepared["evidence"]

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
    failed = cli(1, "test", *arguments)
    assert failed["local"] == "refused", failed
    failed_receipt = loads(Path(loads(failed["evidence"][0])["receipt"]).read_bytes())
    expected = "diagnostic" if failed_process.failure else "failed"
    assert failed_receipt["result"] == expected
    assert failed_receipt["exit_code"] == failed_process.returncode
    assert failed_receipt["source"] == refused_source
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


@pytest.mark.parametrize("cleanup_denied", [False, True], ids=["confirmed", "denied"])
def test_postlaunch_gate_failure_preserves_or_releases_files_by_process_custody(
    captured_authority, captured_processes, monkeypatch, cleanup_denied
):
    _, repo, request, install_tree, _, _ = captured_authority
    _, exports, process_events = captured_processes
    install_tree(
        repo.branch,
        "d" * 40,
        {
            "pyproject.toml": b'[project]\nname = "fixture"\n',
            "uv.lock": b"version = 1\n",
            "verify.py": VERIFY,
        },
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
    cli = CliRunner()
    prepared = cli.invoke(app, ["--json", "test", "prepare", *arguments])
    assert loads(prepared.stdout)["local"] == "completed"

    original_gate = executor.ref_gate
    scratch = []

    if cleanup_denied:
        process = run.NativeVerificationProcess

        class DeniedCleanup(process):
            def start(self, launch, stdout, stderr):
                running = super().start(launch, stdout, stderr)
                scratch.append(Path(launch.environment["TMPDIR"]))

                def deny():
                    assert scratch[0].exists() and exports[0].exists()
                    process_events.append("discard-denied")
                    raise OSError("test group still live")

                return SimpleNamespace(finish=running.finish, discard=deny)

        monkeypatch.setattr(run, "NativeVerificationProcess", DeniedCleanup)

    @contextmanager
    def fail_after_launch(*args, **kwargs):
        with original_gate(*args, **kwargs) as gate:
            yield gate
        assert process_events == ["start"]
        raise OSError("verification ref postcheck failed")

    monkeypatch.setattr(executor, "ref_gate", fail_after_launch)
    observed = cli.invoke(app, ["--json", "test", *arguments])
    output = loads(observed.stdout)
    assert output["local"] == "unavailable"
    (exported,) = exports
    if cleanup_denied:
        try:
            assert process_events == ["start", "discard-denied"]
            assert exported.is_dir() and scratch[0].is_dir()
            (diagnostic,) = output["evidence"]
            assert "test group still live" in diagnostic
            assert str(exported) in diagnostic and str(scratch[0]) in diagnostic
        finally:
            if exported.is_dir():
                run._discard(exported)
            if scratch[0].is_dir():
                rmtree(scratch[0])
    else:
        assert output["evidence"] == ["verification ref postcheck failed"]
        assert process_events == ["start", "discard"]
        assert not exported.exists()
    path = story_event_path(request.story)
    raw = repo.read_blobs(repo.tip().tree, (path,))[path]
    attempts = fold(raw.splitlines(keepends=True), core_reducers()).domains["attempts"]
    (history,) = attempts.attempts[request.attempt].executions.values()
    assert history[-1].phase == "started"

import asyncio
import json
import os
import sys
from dataclasses import replace
from datetime import UTC, datetime
from io import BytesIO
from pathlib import Path
from unittest.mock import AsyncMock, Mock
from uuid import UUID

import pytest

from aitm_usage.effort import (
    Enrollment,
    NativeTurn,
    Outcome,
    Role,
    UsageReceipt,
)
from aitm_usage.effort import capture as effort_capture
from aitm_usage.types import Availability, SourceRef, TokenCounts


def source_ref(digit):
    return SourceRef(f"hmac-sha256:{'0' * 64}:{digit * 64}")


ENROLLMENT = Enrollment(UUID(int=1), UUID(int=2), UUID(int=3), Role.WORKER)
TURN = NativeTurn(
    "fixture", "1", "headless", source_ref("1"), source_ref("2"), source_ref("3")
)


class FixtureAdapter:
    def observe(self, event):
        line = event.stdout.splitlines()[0] if event.stdout else b""
        return self.decode(event.enrollment, line)

    def recover(self, exact_ref):
        return self.decode(exact_ref.enrollment, exact_ref.evidence)

    def decode(self, enrollment, evidence):
        if not evidence:
            return effort_capture.Observation(gap=effort_capture.CaptureGap.MISSING)
        data = json.loads(evidence)
        outcome = Outcome(data["terminal"])
        receipt = UsageReceipt(
            project_id=enrollment.project_id,
            attempt_id=enrollment.attempt_id,
            turn=TURN,
            source_sha256="4" * 64,
            observed_at=datetime(2026, 11, 24, tzinfo=UTC),
            revision=1,
            coverage=Availability.PARTIAL,
            outcome=outcome,
            tokens=TokenCounts(total_tokens=data["tokens"]),
        )
        return effort_capture.Observation(outcome, receipt)


def launch(tmp_path, script, *, limits):
    return asyncio.run(
        effort_capture.NativeProcessCapture().run(
            effort_capture.HarnessCommand((sys.executable, "-c", script), cwd=tmp_path),
            limits,
        )
    )


def captured_process(
    stdout=b"",
    returncode=0,
    *,
    state=effort_capture.ProcessState.EXITED,
    stderr=b"",
    truncated_streams=frozenset(),
):
    class FixtureProcess:
        async def run(self, command, limits):
            return effort_capture.CapturedStreams(
                effort_capture.ProcessStatus(
                    state, returncode, effort_capture.DescendantState.UNKNOWN
                ),
                stdout,
                stderr,
                truncated_streams,
            )

    return asyncio.run(
        effort_capture.capture(
            FixtureAdapter(),
            enrollment=ENROLLMENT,
            command=effort_capture.HarnessCommand((sys.executable,), Path("/fixture")),
            process=FixtureProcess(),
        )
    )


@pytest.mark.parametrize(
    ("terminal", "returncode", "tokens"),
    [("interrupted", 0, 8), ("failed", 9, 12)],
)
def test_terminal_outcome_and_usage_survive_process_exit(terminal, returncode, tokens):
    line = json.dumps({"terminal": terminal, "tokens": tokens})
    result = captured_process(line.encode() + b"\n", returncode)

    assert result.process.state is effort_capture.ProcessState.EXITED
    assert result.process.returncode == returncode
    assert result.observation.outcome is Outcome(terminal)
    assert result.observation.receipt.tokens.total_tokens == tokens
    assert line not in repr(result)


def test_stream_limit_preserves_prior_terminal_receipt():
    result = captured_process(
        b'{"terminal":"failed","tokens":12}\n',
        state=effort_capture.ProcessState.OUTPUT_LIMIT,
        stderr=b"x" * 64,
        truncated_streams=frozenset({2}),
    )

    assert result.process.state is effort_capture.ProcessState.OUTPUT_LIMIT
    assert result.observation.outcome is Outcome.FAILED
    assert result.observation.receipt.tokens.total_tokens == 12


def test_timeout_is_independent_of_unobserved_terminal_outcome():
    result = captured_process(
        returncode=-9, state=effort_capture.ProcessState.TIMED_OUT
    )

    assert result.observation.outcome is Outcome.UNKNOWN
    assert result.observation.gap is effort_capture.CaptureGap.MISSING


def test_configured_launch_inherits_only_selected_environment(monkeypatch):
    monkeypatch.setenv("AITM_FIXTURE_SIGN_IN", "fixture-profile")
    monkeypatch.setenv("AITM_FIXTURE_UNRELATED", "fixture-secret")
    options = {}
    transport = Mock()
    transport.get_returncode.return_value = 0

    async def read_process(loop, build_protocol, executable, **kwargs):
        assert executable == sys.executable
        options.update(kwargs)
        pipes = build_protocol()
        pipes.connection_made(transport)
        pipes.connection_lost(None)
        return transport, pipes

    monkeypatch.setattr(asyncio.BaseEventLoop, "subprocess_exec", read_process)
    result = asyncio.run(
        effort_capture.NativeProcessCapture().run(
            effort_capture.HarnessCommand(
                (sys.executable,), Path("/fixture"), frozenset({"AITM_FIXTURE_SIGN_IN"})
            ),
            effort_capture.CaptureLimits(),
        )
    )
    transport.close.assert_called_once_with()
    assert options["cwd"] == Path("/fixture")
    assert options["env"]["AITM_FIXTURE_SIGN_IN"] == "fixture-profile"
    assert options["env"].get("HOME") == os.environ.get("HOME")
    assert "AITM_FIXTURE_UNRELATED" not in options["env"]
    assert result.process.returncode == 0


def test_exact_recovery_replays_live_observation():
    line = b'{"terminal":"completed","tokens":23}'
    live = captured_process(line + b"\n").observation

    recovered = effort_capture.recover(
        FixtureAdapter(),
        enrollment=ENROLLMENT,
        expected_turn=replace(TURN, surface="retained"),
        evidence=BytesIO(line),
    )

    assert recovered.receipt == live.receipt
    assert recovered.receipt.observation_id == live.receipt.observation_id


@pytest.mark.parametrize("field", ["account", "session", "turn"])
def test_recovery_rejects_evidence_for_another_native_turn(field):
    result = effort_capture.recover(
        FixtureAdapter(),
        enrollment=ENROLLMENT,
        expected_turn=replace(TURN, **{field: source_ref("5")}),
        evidence=BytesIO(b'{"terminal":"completed","tokens":23}'),
    )

    assert result.gap is effort_capture.CaptureGap.WRONG_TURN
    assert result.receipt is None
    assert result.outcome is Outcome.UNKNOWN


def test_recovery_reads_only_up_to_evidence_limit():
    evidence = BytesIO(b"z" * 30)
    result = effort_capture.recover(
        FixtureAdapter(),
        enrollment=ENROLLMENT,
        expected_turn=TURN,
        evidence=evidence,
        max_bytes=8,
    )

    assert evidence.tell() == 9
    assert result.gap is effort_capture.CaptureGap.EVIDENCE_LIMIT


def assert_output_limit(tmp_path, descriptor, stream, other):
    marker = tmp_path / "descendant-finished"
    descendant = (
        "import time; from pathlib import Path; "
        f"time.sleep(2); Path({str(marker)!r}).touch()"
    )
    result = launch(
        tmp_path,
        "import subprocess, sys; "
        f"subprocess.Popen([sys.executable, '-c', {descendant!r}], "
        f"{stream}=subprocess.DEVNULL); "
        f"sys.{other}.buffer.write(b'independent\\n'); sys.{other}.flush(); "
        f"sys.{stream}.buffer.write(b'x' * 16384); sys.{stream}.flush()",
        limits=effort_capture.CaptureLimits(
            timeout_seconds=4, stdout_bytes=64, stderr_bytes=64
        ),
    )

    assert result.process.state is effort_capture.ProcessState.OUTPUT_LIMIT
    assert not marker.exists()
    assert result.process.descendants is effort_capture.DescendantState.UNKNOWN
    assert getattr(result, stream) == b"x" * 64
    assert getattr(result, other) == b"independent\n"
    assert result.truncated_streams == frozenset({descriptor})

    async def wait_for_fixture_descendant():
        async with asyncio.timeout(3):
            while not marker.exists():
                await asyncio.sleep(0.01)

    asyncio.run(wait_for_fixture_descendant())


def test_output_limit_returns_before_inherited_pipe_closes(tmp_path):
    assert_output_limit(tmp_path, 1, "stdout", "stderr")


def test_stderr_limit_returns_before_inherited_pipe_closes(tmp_path):
    assert_output_limit(tmp_path, 2, "stderr", "stdout")


def test_caller_cancellation_reaps_direct_child_before_return(tmp_path, monkeypatch):
    pid = tmp_path / "child-ready"
    reaped = []
    original = effort_capture._BoundedPipes.connection_lost

    def observe_reap(self, exc):
        reaped.append(self.transport.get_returncode())
        original(self, exc)

    monkeypatch.setattr(effort_capture._BoundedPipes, "connection_lost", observe_reap)

    async def exercise():
        task = asyncio.create_task(
            effort_capture.NativeProcessCapture().run(
                effort_capture.HarnessCommand(
                    (
                        sys.executable,
                        "-c",
                        f"from pathlib import Path; import time; Path({str(pid)!r}).touch(); time.sleep(10)",
                    ),
                    cwd=tmp_path,
                ),
                effort_capture.CaptureLimits(),
            )
        )
        async with asyncio.timeout(3):
            while not pid.exists():
                await asyncio.sleep(0.01)
        task.cancel()
        with pytest.raises(asyncio.CancelledError):
            await task
        assert len(reaped) == 1 and reaped[0] is not None

    asyncio.run(exercise())


def test_recovery_rejects_trailing_evidence_across_short_reads():
    class ShortReader(BytesIO):
        def read(self, size):
            return super().read(min(size, 36))

    payload = b'{"terminal":"completed","tokens":23}' + b"x" * 500
    with ShortReader(payload) as evidence:
        result = effort_capture.recover(
            FixtureAdapter(),
            enrollment=ENROLLMENT,
            expected_turn=TURN,
            evidence=evidence,
            max_bytes=64,
        )
        assert evidence.tell() == 65
        assert result.gap is effort_capture.CaptureGap.EVIDENCE_LIMIT


def test_recovery_rejects_wrong_harness_version():
    result = effort_capture.recover(
        FixtureAdapter(),
        enrollment=ENROLLMENT,
        expected_turn=replace(TURN, version="999"),
        evidence=BytesIO(b'{"terminal":"completed","tokens":23}'),
    )
    assert result.gap is effort_capture.CaptureGap.UNEXPECTED_HARNESS
    assert result.receipt is None


def test_native_capture_times_out_and_reaps_direct_child(tmp_path):
    result = asyncio.run(
        effort_capture.NativeProcessCapture().run(
            effort_capture.HarnessCommand(
                (sys.executable, "-c", "import time; time.sleep(10)"), tmp_path
            ),
            effort_capture.CaptureLimits(timeout_seconds=0.05),
        )
    )

    assert result.process.state is effort_capture.ProcessState.TIMED_OUT
    assert result.process.returncode is not None
    assert result.process.descendants is effort_capture.DescendantState.UNKNOWN
    assert result.stdout == result.stderr == b""


@pytest.mark.parametrize(
    "options,message",
    [
        ({"stdout_bytes": 0}, "positive byte limit"),
        ({"timeout_seconds": float("inf")}, "positive finite timeout"),
    ],
)
def test_capture_rejects_limits_that_cannot_bound_work(options, message):
    with pytest.raises(ValueError, match=message):
        effort_capture.CaptureLimits(**options)


@pytest.mark.parametrize(
    "argv,cwd,message",
    [
        (("runner",), Path("/fixture"), "absolute path"),
        (("/runner",), Path("fixture"), "absolute harness working directory"),
    ],
)
def test_capture_refuses_unbound_command_paths(argv, cwd, message):
    with pytest.raises(ValueError, match=message):
        effort_capture.HarnessCommand(argv, cwd)


@pytest.mark.parametrize(
    "mutation,expected",
    [
        ("attempt", effort_capture.CaptureGap.WRONG_ATTEMPT),
        ("outcome", effort_capture.CaptureGap.MALFORMED),
    ],
)
def test_capture_discards_provider_evidence_for_the_wrong_assignment(
    mutation, expected
):
    mismatch = FixtureAdapter().decode(
        ENROLLMENT, b'{"terminal":"completed","tokens":3}'
    )
    if mutation == "attempt":
        mismatch = replace(
            mismatch, receipt=replace(mismatch.receipt, attempt_id=UUID(int=8))
        )
    else:
        mismatch = replace(mismatch, outcome=Outcome.FAILED)
    adapter = Mock()
    adapter.recover.return_value = mismatch
    result = effort_capture.recover(
        adapter, enrollment=ENROLLMENT, expected_turn=TURN, evidence=BytesIO(b"fixture")
    )
    assert result.receipt is None
    assert result.gap is expected


@pytest.mark.parametrize("read_effect", [None, b"", OSError("owned stream closed")])
def test_capture_skips_adapter_when_bound_evidence_is_missing(read_effect):
    stream = Mock()
    if isinstance(read_effect, OSError):
        stream.read.side_effect = read_effect
    else:
        stream.read.return_value = read_effect
    adapter = Mock()
    result = effort_capture.recover(
        adapter, enrollment=ENROLLMENT, expected_turn=TURN, evidence=stream
    )
    assert result.gap is effort_capture.CaptureGap.MISSING
    adapter.recover.assert_not_called()


def test_explicit_launcher_failure_never_reports_an_observed_turn():
    result = captured_process(
        b'{"terminal":"completed","tokens":12}\n',
        state=effort_capture.ProcessState.LAUNCH_FAILED,
    )
    assert result.process.state is effort_capture.ProcessState.LAUNCH_FAILED
    assert result.observation.receipt is None
    assert result.observation.gap is effort_capture.CaptureGap.MISSING


def test_native_runner_maps_process_launch_refusal(monkeypatch):
    async def refused(*args, **kwargs):
        raise FileNotFoundError("selected command")

    monkeypatch.setattr(asyncio.BaseEventLoop, "subprocess_exec", refused)
    result = asyncio.run(
        effort_capture.NativeProcessCapture().run(
            effort_capture.HarnessCommand(("/fixture/command",), Path("/fixture")),
            effort_capture.CaptureLimits(),
        )
    )
    assert result == effort_capture.CapturedStreams(
        effort_capture.ProcessStatus(
            effort_capture.ProcessState.LAUNCH_FAILED,
            None,
            effort_capture.DescendantState.NOT_STARTED,
        )
    )


@pytest.mark.parametrize(
    "status_body,state,returncode,wanted",
    [
        (
            b'{"loggedIn":true,"apiProvider":"firstParty","authMethod":"claude.ai","subscriptionType":"pro","email":"private-canary"}',
            "exited",
            0,
            True,
        ),
        (
            b'{"loggedIn":false,"apiProvider":"firstParty","authMethod":"claude.ai","subscriptionType":"pro"}',
            "exited",
            0,
            False,
        ),
        (
            b'{"loggedIn":true,"apiProvider":"bedrock","authMethod":"claude.ai","subscriptionType":"pro"}',
            "exited",
            0,
            False,
        ),
        (
            b'{"loggedIn":true,"apiProvider":"firstParty","authMethod":"claude.ai","subscriptionType":"team"}',
            "exited",
            0,
            False,
        ),
        (b"not-json", "exited", 0, False),
        (b" " * (16 << 10) + b"{}", "exited", 0, False),
        (b"{}", "timed-out", None, False),
        (b"{}", "exited", 1, False),
    ],
    ids=(
        "first-party",
        "logged-out",
        "cloud",
        "managed-account",
        "invalid-json",
        "oversize",
        "timeout",
        "nonzero",
    ),
)
def test_claude_review_preflight_only_passes_allowlisted_evidence(
    monkeypatch, status_body, state, returncode, wanted
):
    from aitm_usage.effort import claude_review

    command = claude_review.claude_review_command(
        Path("/trusted/claude"), Path("/fixture"), UUID(int=5), "review"
    )
    monkeypatch.setattr(
        claude_review, "_controlled_settings", AsyncMock(return_value=True)
    )
    seen = []

    class Process:
        async def run(self, current, limits):
            if not seen:
                assert current.argv == (
                    command.argv[0],
                    "--setting-sources",
                    "",
                    "auth",
                    "status",
                    "--json",
                )
                assert current.cwd == command.cwd
                assert current.inherit_env == command.inherit_env == frozenset({"USER"})
                status = effort_capture.ProcessStatus(
                    effort_capture.ProcessState(state),
                    returncode,
                    effort_capture.DescendantState.UNKNOWN,
                )
                seen.append(current)
                return effort_capture.CapturedStreams(status, status_body)
            assert current == command
            seen.append(current)
            return effort_capture.CapturedStreams(
                effort_capture.ProcessStatus(
                    effort_capture.ProcessState.EXITED,
                    0,
                    effort_capture.DescendantState.UNKNOWN,
                ),
                b'{"terminal":"completed","tokens":2}',
            )

    class Adapter(FixtureAdapter):
        def observe(self, event):
            assert event.first_party_claude_session == (
                str(UUID(int=5)) if wanted else None
            )
            assert b"private-canary" not in event.stdout
            return super().observe(event)

    result = asyncio.run(
        effort_capture.capture(
            Adapter(),
            enrollment=replace(ENROLLMENT, role=Role.REVIEWER),
            command=command,
            process=Process(),
        )
    )
    assert result.observation.receipt.tokens.total_tokens == 2
    assert len(seen) == 2


@pytest.mark.parametrize(
    "override", ["endpoint", "settings", "unknown-settings", "other-role"]
)
def test_claude_review_prefers_unpriced_capture_for_uncontrolled_launch(
    monkeypatch, override
):
    from aitm_usage.effort import claude_review

    command = claude_review.claude_review_command(
        Path("/trusted/claude"), Path("/fixture"), UUID(int=5), "review"
    )
    monkeypatch.setattr(
        claude_review,
        "_controlled_settings",
        AsyncMock(return_value=override != "unknown-settings"),
    )
    enrollment = replace(ENROLLMENT, role=Role.REVIEWER)
    if override == "endpoint":
        command = replace(command, inherit_env=frozenset({"ANTHROPIC_BASE_URL"}))
    if override == "settings":
        command = replace(
            command,
            argv=(*command.argv[:-2], "--settings", '{"env":{}}', *command.argv[-2:]),
        )
    if override == "other-role":
        enrollment = ENROLLMENT

    class Process:
        async def run(self, current, limits):
            assert current == command
            return effort_capture.CapturedStreams(
                effort_capture.ProcessStatus(
                    effort_capture.ProcessState.EXITED,
                    0,
                    effort_capture.DescendantState.UNKNOWN,
                ),
                b'{"terminal":"completed","tokens":2}',
            )

    class Adapter(FixtureAdapter):
        def observe(self, event):
            assert event.first_party_claude_session is None
            return super().observe(event)

    assert (
        asyncio.run(
            effort_capture.capture(
                Adapter(),
                enrollment=enrollment,
                command=command,
                process=Process(),
            )
        ).observation.receipt.tokens.total_tokens
        == 2
    )


@pytest.mark.parametrize(
    ("platform_name", "managed", "probe", "expected"),
    [
        ("linux", False, b"", False),
        ("darwin", True, b"", False),
        ("darwin", False, b"Enrolled via DEP: No\nMDM enrollment: Yes\n", False),
        ("darwin", False, b"Enrolled via DEP: No\nMDM enrollment: No\n", True),
    ],
    ids=("unsupported-os", "managed-file", "mdm-enrolled", "unmanaged"),
)
def test_claude_review_excludes_unknown_or_managed_macos_settings(
    monkeypatch, platform_name, managed, probe, expected
):
    from aitm_usage.effort import claude_review

    monkeypatch.setattr(claude_review.sys, "platform", platform_name)
    monkeypatch.setattr(claude_review, "_absent", lambda _: not managed)
    captured = effort_capture.CapturedStreams(
        effort_capture.ProcessStatus(
            effort_capture.ProcessState.EXITED,
            0,
            effort_capture.DescendantState.UNKNOWN,
        ),
        probe,
    )
    run = AsyncMock(return_value=captured)
    monkeypatch.setattr(claude_review.NativeProcessCapture, "run", run)
    assert asyncio.run(claude_review._controlled_settings(Path("/fixture"))) is expected
    assert run.called is (platform_name == "darwin" and not managed)

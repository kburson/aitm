"""Validate Darwin process accounting using injected Endpoint Security data and ports."""

import hashlib
import json
import os
import subprocess
import sys
from contextlib import nullcontext
from io import BytesIO
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, call

import pytest
from test_macos_git_observer import (
    CONTROLLER,
    GIT,
    GIT_IMAGES,
    LEDGER,
    OTHER_IMAGES,
    PYTHON,
    ROOT,
    WORKER,
    event,
    fixture,
    observe,
    process,
)

from tools.ci import macos_git_observer as macos

CHECKOUT = Path("/checkout")
GIT_PATH = Path("/runtime/git")
OBSERVER = Path("/usr/bin/eslogger")
PIN = macos.ImageIdentity(1, 2), "a" * 64
START = macos.GitStart(str(GIT_PATH), "call", "node", False, False)


@pytest.mark.parametrize(
    ("scenario", "message"),
    [
        ("invalid-audit", "invalid process identity"),
        ("truncated-image", "incomplete executable identity"),
        ("invalid-inode", "invalid executable identity"),
        ("duplicate-root", "ambiguous root process"),
        ("exited-root", "event for an exited"),
        ("duplicate-child", "duplicate descendant"),
        ("invalid-clock", "invalid Endpoint Security clock"),
        ("changed-pid", "invalid exec identity"),
        ("misplaced-root-image", "unexpected pytest root exec"),
        ("git-root", "Git exec has no owning pytest phase"),
        ("unexpected-event", "unexpected owned process event"),
        ("missing-field", "malformed Endpoint Security event"),
    ],
)
def test_endpoint_events_refuse_inconsistent_identity_and_ownership(scenario, message):
    events = fixture()
    if scenario == "invalid-audit":
        events[0]["process"]["audit_token"]["pid"] = False
    elif scenario == "truncated-image":
        events[1]["event"]["exec"]["target"]["executable"]["path_truncated"] = True
    elif scenario == "invalid-inode":
        events[1]["event"]["exec"]["target"]["executable"]["stat"]["st_ino"] = 0
    elif scenario == "duplicate-root":
        events[1] = event(71, 1, process(CONTROLLER), "fork", {"child": process(ROOT)})
    elif scenario == "exited-root":
        events[4] = event(
            74, 22, process(ROOT, version=2), "fork", {"child": process(40)}
        )
    elif scenario == "duplicate-child":
        events[2]["event"]["fork"]["child"] = process(ROOT, version=2)
    elif scenario == "invalid-clock":
        events[2]["mach_time"] = -1
    elif scenario == "changed-pid":
        events[1]["event"]["exec"]["target"] = process(WORKER, version=2)
    elif scenario in {"misplaced-root-image", "git-root"}:
        events[1]["event"]["exec"]["target"] = process(ROOT, GIT, 10, version=2)
    elif scenario == "unexpected-event":
        events[2]["event"] = {"unrecognized": {}}
    else:
        del events[1]["event"]

    with pytest.raises(macos.ObservationUnavailable, match=message):
        if scenario == "git-root":
            macos.observe_starts(
                events, CONTROLLER, LEDGER, GIT_IMAGES, OTHER_IMAGES, root_images={GIT}
            )
        else:
            observe(events)


def test_endpoint_events_keep_the_originating_phase_for_grandchildren():
    rows = fixture()
    rows[4:4] = [
        event(74, 16, process(WORKER), "fork", {"child": process(40)}),
        event(75, 18, process(40), "exit", {"stat": 0}),
    ]
    for row in rows[6:]:
        row["global_seq_num"] += 2
    assert observe(rows) == observe(fixture())


def test_controller_may_fork_an_unrelated_process():
    rows = fixture()
    unrelated = event(69, 0, process(CONTROLLER), "fork", {"child": process(41)})
    assert observe([unrelated, *rows]) == observe(rows)


def test_mach_clock_rejects_non_positive_calibration():
    with pytest.raises(macos.ObservationUnavailable, match="observer clock"):
        macos.observe_starts(
            fixture(),
            CONTROLLER,
            LEDGER,
            GIT_IMAGES,
            OTHER_IMAGES,
            root_images={PYTHON},
            timebase=(1, 0),
        )


@pytest.mark.parametrize("status", [0, 5])
def test_mach_clock_reads_native_numerator_and_denominator(monkeypatch, status):
    def fill(pointer):
        pointer._obj.numer = 3
        pointer._obj.denom = 2
        return status

    runtime = Mock(mach_timebase_info=fill)
    library = Mock(return_value=runtime)
    monkeypatch.setattr(macos.ctypes, "CDLL", library)

    if status:
        with pytest.raises(
            macos.ObservationUnavailable, match="timebase is unavailable"
        ):
            macos._mach_timebase()
    else:
        assert macos._mach_timebase() == (3, 2)
    library.assert_called_once_with("/usr/lib/libSystem.B.dylib")


@pytest.mark.parametrize(
    ("payload", "expected", "message"),
    [
        (
            b'{"sequence": 1}\n  {"sequence": 2}\t',
            [{"sequence": 1}, {"sequence": 2}],
            None,
        ),
        (b'{"sequence": 1}  {"sequence":', [{"sequence": 1}], None),
        (b'{"sequence": 1}', [{"sequence": 1}], None),
        (b"[]", None, "invalid Endpoint Security record"),
        (b" " * 41, None, "capture exceeded"),
    ],
)
def test_observer_stream_parsing_is_bounded_and_ignores_only_incomplete_suffix(
    monkeypatch, payload, expected, message
):
    stream = BytesIO(payload)
    open_capture = Mock(return_value=stream)
    monkeypatch.setattr(Path, "open", open_capture)
    monkeypatch.setattr(macos, "_MAX_TRACE_BYTES", 40)

    if message:
        with pytest.raises(macos.ObservationUnavailable, match=message):
            macos._read_events(Path("/capture"))
    else:
        assert macos._read_events(Path("/capture")) == expected
    open_capture.assert_called_once_with("rb")
    assert stream.closed


@pytest.mark.parametrize("exit_status", [0, 5])
def test_native_marker_uses_exact_binary_and_bounded_wait(monkeypatch, exit_status):
    child = Mock(pid=5)
    child.wait.return_value = exit_status
    start = Mock(return_value=child)
    monkeypatch.setattr(macos.subprocess, "Popen", start)
    if exit_status:
        with pytest.raises(macos.ObservationUnavailable, match="marker failed"):
            macos._run_marker()
    else:
        assert macos._run_marker() == 5
    start.assert_called_once_with(("/usr/bin/true",), env={})
    child.wait.assert_called_once_with(timeout=3)


@pytest.mark.parametrize("arrived", [False, True])
def test_marker_wait_requires_the_exact_binary_and_process(monkeypatch, arrived):
    seen = [
        {"event": {"fork": {}}},
        {"event": {"exec": {"target": process(22, Path("/usr/bin/false"))}}},
        {"event": {"exec": {"target": process(23, Path("/usr/bin/true"))}}},
    ]
    marker = {"event": {"exec": {"target": process(22, Path("/usr/bin/true"))}}}
    child = Mock()
    child.poll.side_effect = [None, None, 0]
    reader = Mock(side_effect=[seen, [*seen, marker] if arrived else seen])
    sleep = Mock()
    monkeypatch.setattr(macos, "monotonic", lambda: 0)
    monkeypatch.setattr(macos, "_read_events", reader)
    monkeypatch.setattr(macos, "sleep", sleep)
    capture = Path("/capture")

    if arrived:
        assert macos._await_marker(child, capture, 22, 1) == ([*seen, marker], 3)
        sleep.assert_called_once_with(0.05)
    else:
        with pytest.raises(
            macos.ObservationUnavailable, match="did not observe its marker"
        ):
            macos._await_marker(child, capture, 22, 1)
    assert reader.call_args_list == [call(capture), call(capture)]


@pytest.mark.parametrize("mode", ["valid", "duplicate", "relative", "not-executable"])
def test_pin_uses_opened_image_metadata_and_real_digest(monkeypatch, mode):
    body = b"executable bytes"

    class ImageStream(BytesIO):
        def fileno(self):
            return 7

    opened = Mock(side_effect=lambda mode: ImageStream(body))
    filesystem = SimpleNamespace(
        X_OK=os.X_OK,
        access=Mock(return_value=mode != "not-executable"),
        fstat=Mock(return_value=SimpleNamespace(st_dev=1, st_ino=2)),
    )
    monkeypatch.setattr(Path, "open", opened)
    monkeypatch.setattr(macos, "os", filesystem)
    paths = {
        "valid": [GIT_PATH],
        "duplicate": [GIT_PATH, GIT_PATH],
        "relative": [Path("git")],
        "not-executable": [GIT_PATH],
    }[mode]
    if mode == "valid":
        assert macos._pins(paths) == {
            GIT_PATH: (PIN[0], hashlib.sha256(body).hexdigest())
        }
        macos.os.fstat.assert_called_once_with(7)
    else:
        with pytest.raises(
            macos.ObservationUnavailable,
            match="invalid executable pin path|not executable",
        ):
            macos._pins(paths)
    if mode == "relative":
        opened.assert_not_called()


@pytest.mark.parametrize("failure", [None, "failed", "timeout"])
def test_pytest_process_uses_own_session_and_cleans_up_timeout(monkeypatch, failure):
    process = Mock(pid=42)
    process.wait.side_effect = [
        subprocess.TimeoutExpired(["pytest"], 2)
        if failure == "timeout"
        else int(failure == "failed"),
        0,
    ]
    process.poll.return_value = None if failure == "timeout" else 0
    launch = Mock(return_value=process)
    cleanup = Mock()
    monkeypatch.setattr(macos.subprocess, "Popen", launch)
    monkeypatch.setattr(macos.os, "killpg", cleanup)
    cmd, env = ("pytest",), {"PATH": "/test"}
    if failure:
        with pytest.raises((macos.ObservationUnavailable, subprocess.TimeoutExpired)):
            macos._run_pytest(cmd, cwd=CHECKOUT, env=env, timeout=2)
    else:
        assert macos._run_pytest(cmd, cwd=CHECKOUT, env=env, timeout=2) == 42
    launch.assert_called_once_with(cmd, cwd=CHECKOUT, env=env, start_new_session=True)
    if failure == "timeout":
        cleanup.assert_called_once_with(42, macos.signal.SIGKILL)
        assert process.wait.call_args_list == [call(timeout=2), call(timeout=5)]
    else:
        cleanup.assert_not_called()


@pytest.fixture
def trace_ports(monkeypatch):
    observer = Mock(pid=14)
    observer.poll.return_value = None
    launch = Mock(return_value=observer)
    await_marker = Mock(return_value=([{"seq": 1}, {"seq": 2}, {"seq": 3}], 2))
    capture_marker = Mock(return_value=15)
    runner = Mock(return_value=ROOT)
    endpoints = Mock(return_value=(START,))
    pins = Mock(side_effect=lambda paths: {path: PIN for path in paths})
    cleanup = Mock()
    monkeypatch.setattr(
        macos, "TemporaryDirectory", lambda **_opts: nullcontext("/scratch")
    )
    monkeypatch.setattr(macos, "_await_marker", await_marker)
    monkeypatch.setattr(macos, "_run_marker", capture_marker)
    monkeypatch.setattr(macos, "_run_pytest", runner)
    monkeypatch.setattr(macos, "observe_starts", endpoints)
    monkeypatch.setattr(macos, "_mach_timebase", lambda: (1, 1))
    monkeypatch.setattr(macos, "_pins", pins)
    monkeypatch.setattr(macos, "monotonic", lambda: 0)
    monkeypatch.setattr(macos, "sleep", Mock())
    monkeypatch.setattr(
        macos,
        "os",
        SimpleNamespace(
            environ={"HOME": "/test-home", "GH_TOKEN": "fake"},
            getpid=lambda: CONTROLLER,
            killpg=cleanup,
            devnull=os.devnull,
            pathsep=":",
        ),
    )
    monkeypatch.setattr(macos, "sys", SimpleNamespace(executable=str(PYTHON)))
    monkeypatch.setattr(macos.TraceFiles, "ledger", Mock(return_value=LEDGER))
    monkeypatch.setattr(macos.subprocess, "Popen", launch)
    monkeypatch.setattr(Path, "resolve", lambda self, *, strict: self)
    monkeypatch.setattr(Path, "open", lambda self, mode: nullcontext(BytesIO()))
    return SimpleNamespace(
        observer=observer,
        launch=launch,
        marker=await_marker,
        runner=runner,
        endpoints=endpoints,
        pins=pins,
        cleanup=cleanup,
    )


@pytest.mark.parametrize(
    "mode",
    [
        "success",
        "no-import-root",
        "escaped-import",
        "readiness-retry",
        "readiness-failure",
        "wrong-ledger",
        "drain-retry",
        "drain-failure",
        "pin-changed",
        "already-exited",
        "force-kill",
    ],
)
def test_trace_requires_ready_observer_stable_images_and_fully_drained_tree(
    monkeypatch, trace_ports, mode
):
    args = SimpleNamespace(
        git_image=[GIT_PATH],
        non_git_image=[],
        import_root=[] if mode == "no-import-root" else ["tools/ci"],
        pytest_args=["test_observed.py"],
        timeout=5,
    )
    records = [{"seq": 1}, {"seq": 2}, {"seq": 3}]
    trace_ports.marker.side_effect = [(records, 1), (records, 2)]
    if mode == "escaped-import":
        monkeypatch.setattr(
            Path,
            "resolve",
            lambda self, *, strict: Path("/elsewhere") if self.name == "ci" else self,
        )
    elif mode == "readiness-retry":
        trace_ports.marker.side_effect = [
            macos.ObservationUnavailable("not yet"),
            (records, 1),
            (records, 2),
        ]
    elif mode == "readiness-failure":
        trace_ports.marker.side_effect = macos.ObservationUnavailable(
            "failed readiness"
        )
        trace_ports.observer.poll.return_value = 1
    elif mode == "wrong-ledger":
        macos.TraceFiles.ledger.return_value = SimpleNamespace(
            pid=ROOT + 1, exit_code=0
        )
    elif mode == "drain-retry":
        trace_ports.marker.side_effect = [(records, 1), (records, 2), (records, 2)]
        trace_ports.endpoints.side_effect = [macos._TreeNotDrained("not yet"), (START,)]
    elif mode == "drain-failure":
        trace_ports.endpoints.side_effect = macos._TreeNotDrained("drain timed out")
        monkeypatch.setattr(macos, "monotonic", Mock(side_effect=[0, 0, 10]))
    elif mode == "pin-changed":
        trace_ports.pins.side_effect = [
            {GIT_PATH: PIN},
            {PYTHON: PIN},
            {OBSERVER: PIN},
            {GIT_PATH: (PIN[0], "b" * 64)},
        ]
    elif mode == "already-exited":
        trace_ports.observer.poll.return_value = 0
    elif mode == "force-kill":
        trace_ports.observer.wait.side_effect = [
            subprocess.TimeoutExpired("eslogger", 5),
            0,
        ]

    expected_error = {
        "escaped-import": "import root left",
        "readiness-failure": "failed readiness",
        "wrong-ledger": "phase ledger",
        "drain-failure": "drain timed out",
        "pin-changed": "selected image changed",
    }.get(mode)
    if expected_error:
        with pytest.raises(macos.ObservationUnavailable, match=expected_error):
            macos._trace(args, CHECKOUT)
    else:
        assert macos._trace(args, CHECKOUT) == ((START,), {GIT_PATH: PIN}, PIN[1])
        assert trace_ports.endpoints.call_args.args[:3] == (
            records[1:],
            CONTROLLER,
            LEDGER,
        )
        env = trace_ports.runner.call_args.kwargs["env"]
        assert env["PATH"].startswith("/runtime:")
        assert "GH_TOKEN" not in env
        if mode == "no-import-root":
            assert "PYTHONPATH" not in env
        else:
            assert env["PYTHONPATH"] == str(CHECKOUT / "tools/ci")

    if mode in {"escaped-import", "already-exited", "readiness-failure"}:
        trace_ports.cleanup.assert_not_called()
    elif mode == "force-kill":
        assert trace_ports.cleanup.call_args_list == [
            call(14, macos.signal.SIGTERM),
            call(14, macos.signal.SIGKILL),
        ]
    else:
        trace_ports.cleanup.assert_called_once_with(14, macos.signal.SIGTERM)


@pytest.mark.parametrize("mode", ["observed", "over-budget", "changed", "wrong-host"])
def test_cli_checks_candidate_before_publishing_observation(monkeypatch, capsys, mode):
    candidate = {"commit": "a" * 40, "tree": "b" * 40}
    client = Mock()
    client.identity.side_effect = [
        candidate,
        {"commit": "moved"} if mode == "changed" else candidate,
    ]
    client.git_fact.return_value = "git version 2.45"
    setup = Mock(return_value=client)
    trace = Mock(return_value=((START,), {GIT_PATH: PIN}, PIN[1]))
    monkeypatch.setattr(macos, "GitProcessObserver", setup)
    monkeypatch.setattr(macos, "_trace", trace)
    monkeypatch.setattr(
        macos,
        "sys",
        SimpleNamespace(
            stderr=sys.stderr, platform="linux" if mode == "wrong-host" else "darwin"
        ),
    )
    monkeypatch.setattr(
        macos,
        "os",
        SimpleNamespace(
            geteuid=lambda: 1000, environ={"RUNNER_ENVIRONMENT": "github-hosted"}
        ),
    )
    monkeypatch.setattr(
        macos,
        "platform",
        SimpleNamespace(mac_ver=lambda: ("15.1",), machine=lambda: "arm64"),
    )
    budget = "0" if mode == "over-budget" else "1"
    args = [
        "--source",
        candidate["commit"],
        "--witness",
        "receipt",
        "--git-image",
        str(GIT_PATH),
        "--max-git-starts",
        budget,
        "--",
        "test_observed.py",
    ]
    if mode == "wrong-host":
        with pytest.raises(SystemExit, match="2"):
            macos.main(args)
        trace.assert_not_called()
    else:
        assert macos.main(args) == (0 if mode == "observed" else 2)
        output = capsys.readouterr()
        if mode == "changed":
            assert output.out == ""
            assert "observed candidate changed" in output.err
        else:
            report = json.loads(output.out)
            assert report["source"] == candidate
            assert report["git"][0]["sha256"] == PIN[1]
            assert report["status"] == mode

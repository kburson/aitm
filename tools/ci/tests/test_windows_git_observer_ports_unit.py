"""Verify Windows observer qualification with fake processes and report ports."""

import hashlib
import json
import os
from contextlib import nullcontext
from io import BytesIO
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from tools.ci import windows_git_observer as observer
from tools.ci.linux_git_observer import Phase, PhaseLedger

CHECKOUT = Path("/checkout")
GIT = Path("/runtime/git.exe")
COMMIT = "a" * 40
TREE = "b" * 40
GIT_IMAGE = observer.Image(str(GIT), "c" * 64)
SHELL = observer.Image("/runtime/cmd.exe", "d" * 64)
IDENTITY = {"commit": COMMIT, "tree": TREE, "object_format": "sha1"}


@pytest.fixture
def runtimes(monkeypatch):
    monkeypatch.setattr(
        observer,
        "sys",
        SimpleNamespace(
            platform="win32",
            executable="/venv/python.exe",
            _base_executable="/runtime/python.exe",
        ),
    )
    monkeypatch.setattr(
        observer,
        "os",
        SimpleNamespace(
            environ={
                "SystemRoot": "/system",
                "COMSPEC": SHELL.path,
                "GH_TOKEN": "fake",
                "HOME": "/test",
            },
            pathsep=";",
            devnull=os.devnull,
        ),
    )
    monkeypatch.setattr(observer.WindowsRuntimes, "engine", Mock(return_value=GIT))
    image = Mock(side_effect=lambda path: observer.Image(str(path), "e" * 64))
    monkeypatch.setattr(observer.WindowsRuntimes, "image", image)
    return observer.WindowsRuntimes(GIT, (), CHECKOUT)


def test_runtime_environment_is_bounded_and_pins_each_selected_image(runtimes):
    assert runtimes.environment == {
        "SYSTEMROOT": "/system",
        "COMSPEC": SHELL.path,
        "HOME": "/test",
        "PATH": "/runtime;/system/System32;/system",
    }
    assert [image.path for image in runtimes.git_images] == [str(GIT)]
    assert [image.path for image in runtimes.other_images] == [
        "/venv/python.exe",
        "/runtime/python.exe",
        "/venv/aitm-effort.exe",
        SHELL.path,
    ]


@pytest.mark.parametrize(
    "condition", ["wrong-platform", "relative-git", "checkout-image"]
)
def test_runtime_refuses_unsupported_platform_and_checkout_local_windows_git(
    runtimes, monkeypatch, condition
):
    candidate = GIT
    if condition == "wrong-platform":
        monkeypatch.setattr(observer.sys, "platform", "linux")
    elif condition == "relative-git":
        candidate = Path("git.exe")
    else:
        observer.WindowsRuntimes.engine.return_value = CHECKOUT / "git.exe"

    with pytest.raises(
        observer.ObservationUnavailable,
        match="requires Windows|absolute Windows Git|outside the checkout",
    ):
        observer.WindowsRuntimes(candidate, (), CHECKOUT)


@pytest.mark.parametrize("installed", [False, True])
def test_windows_git_search_skips_relative_and_checkout_locations(
    monkeypatch, installed
):
    candidate = Path("/runtime/git.exe")
    monkeypatch.setattr(
        observer,
        "os",
        SimpleNamespace(
            get_exec_path=lambda: [".", str(CHECKOUT), "/missing", "/runtime"]
        ),
    )
    paths = {CHECKOUT / "git.exe", candidate} if installed else {CHECKOUT / "git.exe"}
    monkeypatch.setattr(Path, "is_file", lambda self: self in paths)
    monkeypatch.setattr(Path, "resolve", lambda self: self)
    assert observer.WindowsRuntimes.installed_git(CHECKOUT) == (
        candidate if installed else None
    )


def test_image_pin_hashes_selected_bytes_and_rejects_relative_runtime(monkeypatch):
    body = b"runtime image"
    stream = BytesIO(body)
    monkeypatch.setattr(Path, "resolve", lambda self, *, strict: self)
    opened = Mock(return_value=stream)
    monkeypatch.setattr(Path, "open", opened)
    assert observer.WindowsRuntimes.image(GIT) == observer.Image(
        str(GIT), hashlib.sha256(body).hexdigest()
    )
    opened.assert_called_once_with("rb")
    assert stream.closed
    with pytest.raises(
        observer.ObservationUnavailable, match="runtime image path must be absolute"
    ):
        observer.WindowsRuntimes.image(Path("python.exe"))


def test_wrapper_falls_back_to_the_selected_image_if_no_engine_is_installed(
    monkeypatch,
):
    wrapper = Path("/runtime/cmd/git.exe")
    monkeypatch.setattr(Path, "resolve", lambda self, *, strict: self)
    monkeypatch.setattr(Path, "is_file", Mock(return_value=False))
    assert observer.WindowsRuntimes.engine(wrapper) == wrapper


@pytest.mark.parametrize(
    ("commit", "tree", "fmt", "version", "dirty", "reason"),
    [
        ("2" * 40, TREE, "sha1", "git version 2.45.windows", "", "does not match"),
        (COMMIT, TREE, "experimental", "git version 2.45.windows", "", "unsupported"),
        (COMMIT, "bad", "sha1", "git version 2.45.windows", "", "unsupported"),
        (COMMIT, TREE, "sha1", "malformed", "", "invalid selected Windows Git version"),
        (
            COMMIT,
            TREE,
            "sha1",
            "git version 2.45.windows",
            " M pending",
            "differs from the candidate",
        ),
        (COMMIT, TREE, "sha1", "git version 2.45.windows", "", None),
    ],
)
def test_source_identity_checks_exact_pins_in_offline_git_environment(
    runtimes, monkeypatch, commit, tree, fmt, version, dirty, reason
):
    run = Mock(
        side_effect=[
            SimpleNamespace(stdout=(value + "\n").encode())
            for value in (f"{commit}\n{tree}", fmt, version, dirty)
        ]
    )
    monkeypatch.setattr(observer.subprocess, "run", run)
    if reason is None:
        assert runtimes.identity(COMMIT) == IDENTITY | {"git_version": version}
    else:
        with pytest.raises(observer.ObservationUnavailable, match=reason):
            runtimes.identity(COMMIT)

    assert run.call_args_list[0].args[0] == (
        str(GIT),
        "rev-parse",
        "HEAD",
        "HEAD^{tree}",
    )
    assert all(
        record.kwargs["env"]["GIT_CONFIG_NOSYSTEM"] == "1"
        for record in run.call_args_list
    )
    if reason is None or dirty:
        assert "core.autocrlf=true" in run.call_args.args[0]


def phases():
    return [
        {"phase": name, "late": index == 4, "exit": 0, "git_descendant": False}
        for index, name in enumerate(
            ["collection", "setup", "call", "call", "teardown"]
        )
    ]


@pytest.mark.parametrize(
    "mode",
    [
        "calibrated",
        "wrong-witness",
        "ntfs-pass",
        "ntfs-empty",
        "ntfs-failure",
        "ntfs-report-mismatch",
        "ntfs-no-junit",
    ],
)
def test_windows_observation_calibrates_and_retains_only_matching_ntfs_results(
    runtimes, monkeypatch, mode
):
    calibration = mode in {"calibrated", "wrong-witness"}
    events = [observer.Spawn(10, 8, 1, runtimes.other_images[-1])]
    debug = Mock()
    debug.run.return_value = (10, events)
    monkeypatch.setattr(observer, "DebugTree", Mock(return_value=debug))
    starts = [] if mode == "ntfs-empty" else phases()
    normalize = Mock(return_value={"starts": starts})
    monkeypatch.setattr(observer, "normalize", normalize)
    exit_code = int(mode in {"ntfs-failure", "ntfs-report-mismatch"})
    ledger = SimpleNamespace(exit_code=exit_code)
    monkeypatch.setattr(observer.TraceFiles, "ledger", Mock(return_value=ledger))
    monkeypatch.setattr(Path, "is_file", Mock(return_value=mode != "ntfs-no-junit"))
    test_result = Mock(
        return_value={
            "state": "failure" if mode == "ntfs-failure" else "success",
            "tests": ["fs::test_ntfs"],
        }
    )
    runtimes.test_result = test_result
    runtimes.rejected = Mock(return_value=5 if mode == "wrong-witness" else 2)
    report = None if calibration else {}
    directory = Path("/scratch")

    def operation():
        return runtimes.observe(
            Path("/target"), directory, calibration=calibration, test_results=report
        )

    reason = {
        "wrong-witness": "calibration witnesses disagree",
        "ntfs-empty": "no Git starts observed",
        "ntfs-failure": "pytest command failed",
        "ntfs-report-mismatch": "pytest command failed",
    }.get(mode)
    if reason:
        with pytest.raises(observer.ObservationUnavailable, match=reason):
            operation()
    elif calibration:
        result = operation()
        assert result["rejected_probe"] == {"winerror": 2, "image_created": False}
        assert result["non_git_probe"] == {"observed": True}
    else:
        assert operation() == {"starts": starts}

    normalize.assert_called_once_with(
        events, 10, ledger, runtimes.git_images, runtimes.other_images
    )
    command = debug.run.call_args.args[0]
    assert debug.run.call_args.kwargs["cwd"] == CHECKOUT / "packages/aitm-usage"
    assert (f"--junitxml={directory / 'ntfs.xml'}" in command) is (not calibration)
    if mode in {"ntfs-pass", "ntfs-empty", "ntfs-failure"}:
        assert report["ntfs_tests"] == test_result.return_value
    elif report is not None:
        assert "ntfs_tests" not in report


@pytest.mark.parametrize(
    "body", [b"<broken>", b"<testsuite/>", b"<testsuite/>" * (2**19)]
)
def test_inconclusive_or_oversized_junit_does_not_create_a_test_result(
    body, monkeypatch
):
    stream = BytesIO(body)
    monkeypatch.setattr(Path, "open", Mock(return_value=stream))
    assert observer.WindowsRuntimes.test_result(Path("/ntfs.xml")) is None
    assert stream.closed


def test_output_helpers_read_rejection_and_publish_json(monkeypatch):
    path = Path("/receipt.json")
    monkeypatch.setattr(Path, "read_bytes", Mock(return_value=b'{"winerror": 2}'))
    write = Mock()
    monkeypatch.setattr(Path, "write_text", write)
    assert observer.WindowsRuntimes.rejected(path) == 2
    observer.WindowsRuntimes.receipt(path, {"status": "calibrated"})
    assert json.loads(write.call_args.args[0]) == {"status": "calibrated"}
    assert write.call_args.kwargs == {"encoding": "utf-8"}


@pytest.mark.parametrize(
    "outcome",
    [
        "qualified",
        "source-changed",
        "stable-failure",
        "unstable-failure",
        "cannot-recheck",
        "unexpected-error",
        "early-refusal",
    ],
)
def test_main_rechecks_source_and_images_before_reporting_ntfs_evidence(
    monkeypatch, outcome
):
    runtime = Mock(git_images=(GIT_IMAGE,))
    runtime.identity.return_value = IDENTITY
    runtime.image.return_value = GIT_IMAGE
    factory = Mock(return_value=runtime)
    monkeypatch.setattr(observer, "WindowsRuntimes", factory)
    monkeypatch.setattr(
        observer, "TemporaryDirectory", lambda **_opts: nullcontext("/scratch")
    )

    def observe(_target, _directory, *, calibration, test_results=None):
        if calibration:
            if outcome == "early-refusal":
                raise observer.ObservationUnavailable("no calibration")
            return {"starts": []}
        test_results["ntfs_tests"] = {"state": "failure", "tests": ["fs::test_witness"]}
        if outcome == "unexpected-error":
            raise OSError("device unavailable")
        if outcome == "source-changed":
            runtime.identity.return_value = {"commit": "moved"}
        elif outcome == "unstable-failure":
            runtime.image.return_value = SHELL
        elif outcome == "cannot-recheck":
            runtime.identity.side_effect = OSError("checkout unavailable")
        if outcome in {"stable-failure", "unstable-failure", "cannot-recheck"}:
            raise observer.ObservationUnavailable("NTFS failed")
        return {"starts": []}

    runtime.observe.side_effect = observe
    result = observer.main(
        ["--git", str(GIT), "--source", COMMIT, "--output", "/receipt"]
    )

    assert result == (0 if outcome == "qualified" else 2)
    selected_output, report = factory.receipt.call_args.args
    assert selected_output == Path("/receipt")
    assert report["status"] == (
        "calibrated" if outcome == "qualified" else "unqualified"
    )
    assert ("ntfs_tests" in report) == (outcome in {"qualified", "stable-failure"})
    if outcome == "source-changed":
        assert report["reason"] == "Windows source or executable changed"
    elif outcome == "unexpected-error":
        assert report["reason"] == "observer runtime unavailable (OSError)"


@pytest.mark.parametrize(
    ("events", "reason"),
    [
        (
            [observer.Spawn(1, 0, 2, observer.Image("/unsafe name.exe", "2" * 64))],
            "unrecognized",
        ),
        ([object()], "unknown Windows lifetime record"),
        (
            [observer.Spawn(1, 0, 2, GIT_IMAGE), observer.Exit(1, 5, 0)],
            "outside pytest tree",
        ),
    ],
)
def test_normalization_fails_closed_for_untrusted_record_or_ancestry(events, reason):
    ledger = PhaseLedger(1, (Phase(1, "collection"),), 0)
    with pytest.raises(observer.ObservationUnavailable, match=reason):
        observer.normalize(events, 1, ledger, (GIT_IMAGE,), (SHELL,))

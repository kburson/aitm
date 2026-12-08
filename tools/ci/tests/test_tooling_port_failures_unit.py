"""Exercise tooling decisions without launching processes or accessing live storage."""

import io
import os
import runpy
import subprocess
from contextlib import nullcontext
from pathlib import Path
from types import SimpleNamespace

import planning_relay
import pytest
from github_rest_qualification import AdvisorySnapshot, rehearse_advisory
from github_transport import GitHubTransportError
from tia.runtime_filesystem import RuntimeFilesystem

from tools.ci import file_check_filesystem, pytest_launcher
from tools.ci.file_check_filesystem import FileCheckFilesystem
from tools.ci.pytest_launcher import PytestOptions, PytestRuntime


def test_unpinned_pytest_executable_is_refused_before_launch():
    with pytest.raises(ValueError, match="absolute Python executable"):
        PytestRuntime(Path("/checkout"), executable="python")


def test_frozen_pytest_cannot_fall_back_to_ambient_configuration():
    runtime = PytestRuntime(Path("/checkout"), executable="/environment/python")
    with pytest.raises(ValueError, match="explicit configuration"):
        runtime.run_snapshot(
            ("tests/test_example.py",),
            Path("/run/receipt.json"),
            fixtures=Path("/run/fixtures"),
            environment={},
            collect=False,
        )


def test_pytest_launch_binds_coverage_selection_and_receipt(monkeypatch):
    calls = []

    def run(argv, **kwargs):
        calls.append((argv, kwargs))
        return subprocess.CompletedProcess(argv, 4, "bad selection", "")

    monkeypatch.setattr(pytest_launcher, "subprocess", SimpleNamespace(run=run))
    runtime = PytestRuntime(
        Path("/checkout"),
        config="/checkout/config.ini",
        cwd=Path("/checkout"),
        clear_addopts=True,
        executable="/environment/python",
    )
    result = runtime.run(
        ("tests/test_example.py",),
        Path("/run/receipt.json"),
        environment={
            "PYTEST_ADDOPTS": "--unintended",
            "PYTEST_DISABLE_PLUGIN_AUTOLOAD": "1",
        },
        options=PytestOptions(
            coverage=True,
            workers=3,
            fixtures=Path("/run/fixtures"),
            junit=Path("/run/junit.xml"),
            junit_prefix="exact",
            durations=8,
            selection_file=Path("/run/selected"),
            expression="recover",
            verbose=True,
            traceback="short",
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            check=False,
            timeout=12,
        ),
    )
    assert result.returncode == 4 and result.stdout == "bad selection"
    [(argv, invocation)] = calls
    assert argv == [
        "/environment/python",
        "-m",
        "coverage",
        "run",
        "-m",
        "pytest",
        "-p",
        "tools.ci.pytest_evidence",
        "-p",
        "no:cacheprovider",
        "--rootdir",
        "/checkout",
        "-c",
        "/checkout/config.ini",
        "-v",
        "--tb=short",
        "-p",
        "xdist.plugin",
        "-n",
        "3",
        "--dist",
        "worksteal",
        "--basetemp",
        "/run/fixtures",
        "--junitxml=/run/junit.xml",
        "--junit-prefix=exact",
        "--durations=8",
        "-k",
        "recover",
        "@/run/selected",
        "tests/test_example.py",
    ]
    assert invocation == {
        "cwd": Path("/checkout"),
        "env": {
            "PYTEST_DISABLE_PLUGIN_AUTOLOAD": "1",
            "AITM_CI_PYTEST_EVIDENCE": "/run/receipt.json",
        },
        "stdout": subprocess.PIPE,
        "stderr": subprocess.PIPE,
        "text": True,
        "check": False,
        "timeout": 12,
    }


@pytest.mark.parametrize(
    ("cache", "expected"),
    [
        ("/project/checkout/.uv", "/runtime/uv-cache"),
        ("/project/source/.uv", "/runtime/uv-cache"),
        ("/project/checkout-sibling/.uv", "/project/checkout-sibling/.uv"),
    ],
)
def test_tia_uv_cache_cannot_live_in_frozen_or_original_source(
    monkeypatch, cache, expected
):
    monkeypatch.setattr(Path, "resolve", lambda candidate: candidate)
    result = RuntimeFilesystem(None).uv_cache_directory(
        Path(cache),
        Path("/runtime"),
        Path("/project/source"),
        Path("/project/checkout"),
    )
    assert result == Path(expected)


@pytest.mark.parametrize("profile", ["", "..", "outer/inner"])
def test_tia_rejects_an_unconfined_profile_before_opening_scratch(profile):
    with pytest.raises(OSError, match="invalid pytest profile directory"):
        RuntimeFilesystem(None).start_invocation(
            Path("/runtime"), profile, collect=True, private_temp=True
        )


def test_runtime_recovery_treats_an_unreadable_receipt_as_missing():
    class DriftedSnapshots:
        def checked_tree(self, root):
            assert root == Path("/runtime")
            raise OSError("directory vanished")

    receipt = RuntimeFilesystem(DriftedSnapshots()).observer_bytes(
        Path("/runtime"), Path("/runtime/observer.json")
    )
    assert receipt is None


@pytest.mark.parametrize(
    ("nonce", "body"),
    [
        ("not-a-nonce", "initial"),
        ("a" * 32, "<!-- AITM REST rehearsal " + "a" * 32 + " -->"),
    ],
)
def test_rest_advisory_refuses_invalid_or_reused_rehearsal_marker(nonce, body):
    verdict = rehearse_advisory(None, AdvisorySnapshot(body, "1", "preserve"), nonce)
    assert verdict == {"mode": "fixture", "status": "refused", "cleanup": "not-needed"}


def test_rest_advisory_refuses_mutation_when_custody_read_fails():
    class UnavailableAdvisory:
        def read(self):
            raise GitHubTransportError("timeout", "private detail")

        def replace_body(self, expected, body):
            pytest.fail("advisory write attempted without verified custody")

    result = rehearse_advisory(
        UnavailableAdvisory(), AdvisorySnapshot("initial", "1", "preserve"), "a" * 32
    )
    assert result == {"mode": "fixture", "status": "refused", "cleanup": "not-needed"}


def test_planning_relay_refuses_missing_cli_before_transport(monkeypatch, capsys):
    monkeypatch.setattr(planning_relay, "shutil", SimpleNamespace(which=lambda _: None))
    environment = dict(planning_relay._PUSH_CONTEXT, GH_TOKEN="sensitive fixture token")
    assert (
        planning_relay.main(
            environment, runner=lambda *a, **k: pytest.fail("unexpected transport")
        )
        == 2
    )
    assert (
        capsys.readouterr().err
        == "Planning relay unavailable: GitHub CLI is unavailable.\n"
    )


def test_planning_relay_reports_invalid_transport_without_details(monkeypatch, capsys):
    monkeypatch.setattr(
        planning_relay, "shutil", SimpleNamespace(which=lambda _: "/bin/gh")
    )

    def refuse(*args, **kwargs):
        raise ValueError("private fixture error")

    monkeypatch.setattr(planning_relay, "GhTransport", refuse)
    assert (
        planning_relay.main(dict(planning_relay._PUSH_CONTEXT, GH_TOKEN="secret")) == 2
    )
    assert (
        capsys.readouterr().err
        == "Planning relay unavailable: invalid transport configuration.\n"
    )


def test_planning_relay_cli_propagates_a_refusal_exit_code(monkeypatch, capsys):
    monkeypatch.delenv("GH_TOKEN", raising=False)
    with pytest.raises(SystemExit) as error:
        runpy.run_module("planning_relay", run_name="__main__")
    assert error.value.code == 2
    assert "invalid hosted push context or token" in capsys.readouterr().err


def test_file_check_refuses_bytes_that_disagree_with_captured_size(monkeypatch):
    filesystem = FileCheckFilesystem()
    monkeypatch.setattr(filesystem, "_directory", lambda root, path: nullcontext(7))
    metadata = SimpleNamespace(
        st_size=2, st_ino=11, st_dev=2, st_mode=0o100600, st_mtime_ns=1, st_ctime_ns=1
    )
    fs_calls = []
    monkeypatch.setattr(filesystem, "_regular_info", lambda fd, name: metadata)

    def open_at(name, flags, *, dir_fd):
        fs_calls.append((name, dir_fd))
        return 8

    monkeypatch.setattr(
        file_check_filesystem,
        "os",
        SimpleNamespace(
            O_RDONLY=os.O_RDONLY,
            O_NOFOLLOW=os.O_NOFOLLOW,
            O_NONBLOCK=os.O_NONBLOCK,
            open=open_at,
            fdopen=lambda fd, mode: io.BytesIO(b"abc"),
            fstat=lambda fd: metadata,
            path=os.path,
        ),
    )
    with pytest.raises(OSError, match="tracked file changed during read"):
        filesystem.read_regular(Path("/checkout"), Path("file.md"))
    assert fs_calls == [("file.md", 7)]


def test_file_check_refuses_rebound_inode_with_unchanged_size():
    before = SimpleNamespace(st_ino=1, st_dev=2)
    after = SimpleNamespace(st_ino=3, st_dev=2)
    with pytest.raises(OSError, match="tracked file changed during read"):
        FileCheckFilesystem._check_observation(before, after)


def test_file_check_requires_exact_tracked_spelling_before_stat(monkeypatch):
    def unexpected_stat(*args, **kwargs):
        pytest.fail("tracked file lookup opened a case-folding alias")

    monkeypatch.setattr(
        file_check_filesystem,
        "os",
        SimpleNamespace(listdir=lambda fd: ["Guide.md"], stat=unexpected_stat),
    )
    with pytest.raises(OSError, match="expected a regular tracked file"):
        FileCheckFilesystem()._regular_info(4, "guide.md")


def test_rest_advisory_requires_an_exact_restored_body():
    original = AdvisorySnapshot("initial", "before", "preserve")

    class AdvisoryThatTruncatesRestoration:
        value = original

        def read(self):
            return self.value

        def replace_body(self, expected, body):
            assert self.value == expected
            if expected == original:
                self.value = AdvisorySnapshot(body, "changed", original.preserved)
            else:
                self.value = AdvisorySnapshot(body[:-1], "restored", original.preserved)
            return self.value

    advisory = AdvisoryThatTruncatesRestoration()
    assert rehearse_advisory(advisory, original, "a" * 32) == {
        "mode": "fixture",
        "status": "refused",
        "cleanup": "unverified",
    }
    assert advisory.value.body == "initia"

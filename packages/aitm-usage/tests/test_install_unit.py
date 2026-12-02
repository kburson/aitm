"""Unit coverage of wheel approval and planning an owned install."""

import hashlib
import plistlib
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock
from uuid import UUID
from zipfile import ZipFile

import pytest

from aitm_usage import install
from aitm_usage.ledger import Ledger, LedgerIdentity

_PROJECT = UUID(int=940)
_LABEL = f"org.aitm.usage.{_PROJECT}"
_MODULES = {
    "aitm_usage/__init__.py": b"# test package\n",
    "aitm_usage/cli.py": b"def main():\n    return 0\n",
}


def _write_wheel(directory, *, omit_entry_point=False, requires_dist=False):
    wheel = directory / "aitm_usage-7.8.9-py3-none-any.whl"
    metadata = (
        "Metadata-Version: 2.1\nName: aitm-usage\nVersion: 7.8.9\n"
        "Requires-Python: >=3.13\n"
    )
    if requires_dist:
        metadata += "Requires-Dist: example\n"
    dist = "aitm_usage-7.8.9.dist-info"
    files = {
        **_MODULES,
        f"{dist}/METADATA": metadata,
        f"{dist}/WHEEL": "Wheel-Version: 1.0\nRoot-Is-Purelib: true\nTag: py3-none-any\n",
    }
    if not omit_entry_point:
        files[f"{dist}/entry_points.txt"] = (
            "[console_scripts]\naitm-usage = aitm_usage.cli:main\n"
        )
    record = f"{dist}/RECORD"
    with ZipFile(wheel, "w") as archive:
        for name, content in files.items():
            archive.writestr(name, content)
        archive.writestr(record, "".join(f"{name},,\n" for name in (*files, record)))
    return wheel


def _filesystem_state(*directories):
    for directory in directories:
        assert directory.is_dir(), f"installer state directory disappeared: {directory}"
    return {
        path: None if path.is_dir() else path.read_bytes()
        for directory in directories
        for path in directory.rglob("*")
    }


@pytest.fixture
def planning_inputs(tmp_path, monkeypatch):
    root = tmp_path.resolve()
    project, services = root / "project", root / "services"
    project.mkdir(mode=0o700)
    services.mkdir(mode=0o700)
    key = b"i" * 32
    ledger = Ledger(
        project, LedgerIdentity(_PROJECT, hashlib.sha256(key).hexdigest()), key
    )
    supervisor = SimpleNamespace(plist_directory=services, job=lambda _label: None)
    wheel = _write_wheel(root)
    python = root / "python"
    python.write_bytes(b"test interpreter marker")
    python.chmod(0o700)

    def unexpected_lifecycle(_agent):
        pytest.fail("dry run entered the apply lifecycle")

    probe = [
        str(python),
        "-I",
        "-S",
        "-B",
        "-c",
        "import platform,sys\n"
        "assert sys.version_info >= (3,13) and sys.prefix == sys.base_prefix\n"
        "assert sys.flags.no_site and sys.flags.isolated\n"
        "print(platform.python_version())",
    ]

    def run_probe(argv, *, env, capture_output, text, timeout):
        assert argv == probe
        assert env == {"LC_ALL": "C", "PATH": "/usr/bin:/bin"}
        assert capture_output and text and timeout == 120
        assert run.call_count == 1, "dry run started an extra interpreter process"
        return SimpleNamespace(returncode=0, stdout="3.13.9\n")

    run = Mock(side_effect=run_probe)
    monkeypatch.setattr(install, "load_registration", lambda _ledger: None)
    monkeypatch.setattr(install, "_lifecycle", unexpected_lifecycle)
    monkeypatch.setattr(install, "subprocess", SimpleNamespace(run=run))
    return ledger, supervisor, wheel, python


def test_approved_wheel_preserves_exact_contents(tmp_path):
    path = _write_wheel(tmp_path.resolve())
    data = path.read_bytes()
    approved = hashlib.sha256(data).hexdigest()

    wheel = install._wheel(path, approved)

    assert wheel.version == "7.8.9"
    assert wheel.digest == approved
    assert wheel.data == data
    assert {
        key: value for key, value in wheel.files.items() if key.parts[0] == "aitm_usage"
    } == {Path(name): content for name, content in _MODULES.items()}


@pytest.mark.parametrize(
    ("omit_entry_point", "requires_dist", "message"),
    [
        pytest.param(
            True, False, "Incomplete pure-wheel contents", id="missing-entry-point"
        ),
        pytest.param(False, True, "Unsupported wheel metadata", id="dependency"),
    ],
)
def test_wheel_refuses_invalid_metadata(
    tmp_path, omit_entry_point, requires_dist, message
):
    path = _write_wheel(
        tmp_path.resolve(),
        omit_entry_point=omit_entry_point,
        requires_dist=requires_dist,
    )
    approved = hashlib.sha256(path.read_bytes()).hexdigest()

    with pytest.raises(install.InstallError, match=f"^{message}$"):
        install._wheel(path, approved)


def test_bad_digest_refuses_before_interpreter(planning_inputs, monkeypatch):
    ledger, supervisor, wheel, python = planning_inputs
    before = _filesystem_state(ledger.root, supervisor.plist_directory)

    def unexpected_probe(*args, **kwargs):
        pytest.fail("digest rejection invoked the interpreter")

    monkeypatch.setattr(install.subprocess, "run", unexpected_probe)
    approved = hashlib.sha256(b"different fixture").hexdigest()
    with pytest.raises(
        install.InstallError,
        match="^Wheel digest does not match the approved artifact$",
    ):
        install.install_wheel(
            ledger,
            wheel,
            python,
            supervisor,
            action="install",
            expected_sha256=approved,
            dry_run=True,
        )

    assert _filesystem_state(ledger.root, supervisor.plist_directory) == before


def test_dry_run_install_reports_exact_plan_without_writes(planning_inputs):
    ledger, supervisor, wheel, python = planning_inputs
    approved = hashlib.sha256(wheel.read_bytes()).hexdigest()
    before = _filesystem_state(ledger.root, supervisor.plist_directory)

    receipt = install.install_wheel(
        ledger,
        wheel,
        python,
        supervisor,
        action="install",
        expected_sha256=approved,
        dry_run=True,
    )

    assert (receipt.status, receipt.project_id, receipt.label) == (
        "planned",
        str(_PROJECT),
        _LABEL,
    )
    assert (receipt.version, receipt.wheel_sha256, receipt.interpreter_version) == (
        "7.8.9",
        approved,
        "3.13.9",
    )
    assert (receipt.producer_mode, receipt.producer_pid, receipt.producer_started) == (
        None,
        None,
        None,
    )
    assert receipt.heartbeat is None
    install.subprocess.run.assert_called_once()
    assert _filesystem_state(ledger.root, supervisor.plist_directory) == before


@pytest.mark.parametrize(
    ("action", "has_registration", "message"),
    [
        pytest.param(
            "upgrade",
            False,
            "Install an owned service before upgrading it",
            id="upgrade-without-service",
        ),
        pytest.param(
            "install",
            True,
            "Use upgrade to replace a different installed wheel",
            id="install-over-other-wheel",
        ),
    ],
)
def test_dry_run_refuses_incompatible_registration(
    planning_inputs, action, has_registration, message
):
    ledger, supervisor, wheel, python = planning_inputs
    if has_registration:
        executable = (
            ledger.root
            / "versions"
            / ("7.8.8-" + "a" * 64)
            / ("venv-" + "b" * 32)
            / "bin"
            / "aitm-usage"
        )
        plist = supervisor.plist_directory / f"{_LABEL}.plist"
        plist.write_bytes(
            plistlib.dumps(
                {
                    "Label": _LABEL,
                    "ProgramArguments": [
                        str(executable),
                        "--project",
                        str(ledger.root),
                        "service",
                        "run",
                    ],
                    "RunAtLoad": True,
                    "KeepAlive": True,
                }
            )
        )
        plist.chmod(0o600)
    before = _filesystem_state(ledger.root, supervisor.plist_directory)

    with pytest.raises(install.InstallError, match=f"^{message}$"):
        install.install_wheel(
            ledger, wheel, python, supervisor, action=action, dry_run=True
        )

    assert _filesystem_state(ledger.root, supervisor.plist_directory) == before

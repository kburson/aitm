"""Unit tests for the installer's registration and process evidence."""

import os
import plistlib
from collections import deque
from contextlib import contextmanager
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from io import BytesIO
from pathlib import Path
from types import SimpleNamespace
from uuid import UUID

import pytest

from aitm_usage import install
from aitm_usage.ledger import Ledger, LedgerError, LedgerIdentity
from aitm_usage.supervisor import InstallError, ManagedProcess, ServiceJob

_PROJECT_ID = UUID("5d0835e5-b075-44a4-afc8-013fc88d5d1e")
_LABEL = "org.aitm.usage.5d0835e5-b075-44a4-afc8-013fc88d5d1e"
_ROOT = Path("/isolated/owned/project")
_SERVICES = Path("/isolated/owned/services")
_PLIST = _SERVICES / f"{_LABEL}.plist"
_VERSION_DIRECTORY = _ROOT / "versions" / ("7.8.9-" + "a" * 64)
_ENVIRONMENT = _VERSION_DIRECTORY / ("venv-" + "b" * 32)
_EXECUTABLE = _ENVIRONMENT / "bin" / "aitm-usage"
_INTERPRETER = _ENVIRONMENT / "bin" / "python"
_ARGUMENTS = (str(_EXECUTABLE), "--project", str(_ROOT), "service", "run")
_PAYLOAD = {
    "Label": _LABEL,
    "ProgramArguments": list(_ARGUMENTS),
    "RunAtLoad": True,
    "KeepAlive": True,
}
_REGISTRATION = plistlib.dumps(_PAYLOAD)
_PREVIOUS_EXECUTABLE = (
    _ROOT
    / "versions"
    / ("7.8.8-" + "c" * 64)
    / ("venv-" + "d" * 32)
    / "bin"
    / "aitm-usage"
)
_PREVIOUS_REGISTRATION = plistlib.dumps(
    {
        "Label": _LABEL,
        "ProgramArguments": [
            str(_PREVIOUS_EXECUTABLE),
            "--project",
            str(_ROOT),
            "service",
            "run",
        ],
        "RunAtLoad": True,
        "KeepAlive": True,
    }
)
_RUNTIME = install._Runtime(
    _EXECUTABLE, "7.8.9", "a" * 64, "3.13.9", _INTERPRETER, True
)
_JOB = ServiceJob(_LABEL, _PLIST, _EXECUTABLE, _ARGUMENTS, 31)
_BOOT = datetime(2030, 1, 1, 12, tzinfo=UTC)
_PROCESS = ManagedProcess(31, _BOOT, _INTERPRETER)
_HEARTBEAT = "2030-01-01T12:00:00.100000+00:00"


class _RegistrationFiles:
    """Expose only the owned registration, its staging file, and an unrelated file."""

    parent_fd = 11
    stage_fd = 12
    stage = ".usage-plist-" + "e" * 32
    other = "unrelated.plist"

    def __init__(self):
        self.exists = True
        self.files = {_PLIST.name: _REGISTRATION, self.other: b"unrelated bytes"}
        self.operations = []
        self.synced_stage_bytes = []
        self.reject_replace = False
        self.stage_mode = 0o100600

    def validate(self, path, *, directory, allow_missing):
        assert (path, directory, allow_missing) == (_PLIST, False, True)

    def path_exists(self, path):
        assert path == _SERVICES
        return self.exists

    def create_directory(self, path):
        assert path == _SERVICES and not self.exists
        self.exists = True
        self.operations.append("mkdir")

    @contextmanager
    def open_parent(self, path):
        assert path == _PLIST and self.exists
        yield self.parent_fd

    def read(self, path, *, private, limit):
        assert (path, private, limit) == (_PLIST, True, 65536)
        return self.files.get(path.name)

    def open(self, name, flags, mode, *, dir_fd):
        assert (name, flags, mode, dir_fd) == (
            self.stage,
            os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
            0o600,
            self.parent_fd,
        )
        assert name not in self.files
        self.files[name] = b""
        self.operations.append("stage")
        return self.stage_fd

    @contextmanager
    def fdopen(self, fd, mode):
        assert (fd, mode) == (self.stage_fd, "wb")
        with BytesIO() as stream:

            def flush():
                self.files[self.stage] = stream.getvalue()

            stream.flush = flush
            try:
                yield stream
            finally:
                self.files[self.stage] = stream.getvalue()
                self.operations.append("close-stage")

    def fstat(self, fd):
        assert fd == self.stage_fd
        return SimpleNamespace(st_mode=self.stage_mode, st_uid=os.geteuid(), st_nlink=1)

    def fsync(self, fd):
        assert fd in (self.stage_fd, self.parent_fd)
        if fd == self.stage_fd:
            self.synced_stage_bytes.append(self.files[self.stage])
        self.operations.append("sync-stage" if fd == self.stage_fd else "sync-parent")

    def replace(self, src, dst, *, src_dir_fd, dst_dir_fd):
        assert (src, dst, src_dir_fd, dst_dir_fd) == (
            self.stage,
            _PLIST.name,
            self.parent_fd,
            self.parent_fd,
        )
        self.operations.append("replace")
        if self.reject_replace:
            raise OSError("staged registration could not be published")
        self.files[dst] = self.files.pop(src)

    def unlink(self, name, *, dir_fd):
        assert dir_fd == self.parent_fd and name in (self.stage, _PLIST.name)
        self.operations.append("remove-stage" if name == self.stage else "remove-plist")
        if name not in self.files:
            raise FileNotFoundError(name)
        del self.files[name]


@pytest.fixture(autouse=True)
def forbid_external_io(monkeypatch):
    def unexpected(*args, **kwargs):
        pytest.fail(f"unexpected installer IO: {args!r}, {kwargs!r}")

    for name in (
        "_open_parent",
        "_path_exists",
        "_read_owned",
        "_read_runtime",
        "_read_status",
        "_validated_path",
        "status_report",
    ):
        monkeypatch.setattr(install, name, unexpected)
    monkeypatch.setattr(install, "subprocess", SimpleNamespace(run=unexpected))
    monkeypatch.setattr(
        install, "time", SimpleNamespace(monotonic=unexpected, sleep=unexpected)
    )


@pytest.fixture
def registration_files(monkeypatch):
    files = _RegistrationFiles()

    def check_acl(fd):
        assert fd == files.stage_fd
        files.operations.append("check-stage-acl")

    def stage_token(size):
        assert size == 16
        return "e" * 32

    monkeypatch.setattr(install, "_validated_path", files.validate)
    monkeypatch.setattr(install, "_path_exists", files.path_exists)
    monkeypatch.setattr(install, "_ensure_private_directory", files.create_directory)
    monkeypatch.setattr(install, "_open_parent", files.open_parent)
    monkeypatch.setattr(install, "_read_owned", files.read)
    monkeypatch.setattr(install, "_check_acl", check_acl)
    monkeypatch.setattr(install, "token_hex", stage_token)
    monkeypatch.setattr(
        install,
        "os",
        SimpleNamespace(
            O_WRONLY=os.O_WRONLY,
            O_CREAT=os.O_CREAT,
            O_EXCL=os.O_EXCL,
            O_NOFOLLOW=os.O_NOFOLLOW,
            open=files.open,
            fdopen=files.fdopen,
            fstat=files.fstat,
            fsync=files.fsync,
            replace=files.replace,
            unlink=files.unlink,
        ),
    )
    return files


class _Supervisor:
    """Script only the permitted service calls and reject any extra mutation."""

    plist_directory = _SERVICES
    activation_timeout = 0.4

    def __init__(self):
        self.jobs = deque()
        self.processes = deque()
        self.disabled = deque()
        self.commands = deque()

    def job(self, label):
        assert label == _LABEL
        assert self.jobs, "unexpected job lookup"
        return self.jobs.popleft()

    def process(self, pid):
        assert pid == 31
        assert self.processes, "unexpected process lookup"
        return self.processes.popleft()

    def is_disabled(self, label):
        assert label == _LABEL
        assert self.disabled, "unexpected disabled state lookup"
        return self.disabled.popleft()

    def command(self, operation, *arguments):
        assert self.commands, f"unexpected supervisor operation: {operation}"
        expected, result = self.commands.popleft()
        assert (operation, *arguments) == expected
        if result is not None:
            raise result

    def disable(self, label):
        self.command("disable", label)

    def enable(self, label):
        self.command("enable", label)

    def bootout(self, label):
        self.command("bootout", label)

    def bootstrap(self, path, interpreter):
        self.command("bootstrap", path, interpreter)


@pytest.fixture
def agent():
    ledger = Ledger(_ROOT, LedgerIdentity(_PROJECT_ID, "f" * 64), b"k" * 32)
    supervisor = _Supervisor()
    yield install._Agent(ledger, supervisor)
    assert not supervisor.jobs
    assert not supervisor.processes
    assert not supervisor.disabled
    assert not supervisor.commands


@pytest.fixture
def clock(monkeypatch):
    class VirtualClock:
        elapsed = 0
        now = _BOOT + timedelta(seconds=1)

        def __init__(self):
            self.sleeps = []

        def monotonic(self):
            return self.elapsed

        def sleep(self, delay):
            assert delay in (0.1, 0.2)
            self.sleeps.append(delay)
            # Quantize the test clock to tenths so deadlines are exact.
            self.elapsed = round(self.elapsed + delay, 1)
            assert self.elapsed <= 10

    virtual = VirtualClock()

    class FrozenDateTime(datetime):
        @classmethod
        def now(cls, zone):
            assert zone is UTC
            return virtual.now + timedelta(seconds=virtual.elapsed)

    monkeypatch.setattr(install, "time", virtual)
    monkeypatch.setattr(install, "datetime", FrozenDateTime)
    return virtual


@pytest.fixture
def evidence(agent, monkeypatch):
    observations = SimpleNamespace(reports=deque(), runtimes=deque(), previous=deque())

    def status_report(root, ledger):
        assert (root, ledger) == (_ROOT, agent.ledger)
        assert observations.reports, "unexpected status report"
        return observations.reports.popleft()

    def read_runtime(ledger, directory):
        assert (ledger, directory) == (agent.ledger, _VERSION_DIRECTORY)
        assert observations.runtimes, "unexpected runtime verification"
        return observations.runtimes.popleft()

    def read_status(root):
        assert root == _ROOT
        assert observations.previous, "unexpected previous heartbeat lookup"
        return observations.previous.popleft()

    monkeypatch.setattr(install, "status_report", status_report)
    monkeypatch.setattr(install, "_read_runtime", read_runtime)
    monkeypatch.setattr(install, "_read_status", read_status)
    yield observations
    assert not observations.reports
    assert not observations.runtimes
    assert not observations.previous


@pytest.fixture
def status():
    return {
        "read_gap": False,
        "registration_gap": False,
        "status_sequence": 7,
        "collector_version": "7.8.9",
        "collector_interpreter_version": "3.13.9",
        "producer_mode": "service",
        "producer_pid": 31,
        "heartbeat": _HEARTBEAT,
    }


def test_read_preserves_canonical_registration_bytes(agent, registration_files):
    assert agent.read() == _REGISTRATION
    assert agent.program(_REGISTRATION) == _EXECUTABLE
    assert registration_files.files[_PLIST.name] == _REGISTRATION


@pytest.mark.parametrize("directory_exists", [True, False], ids=["file", "directory"])
def test_read_absent_registration_is_empty(agent, registration_files, directory_exists):
    registration_files.exists = directory_exists
    registration_files.files.clear()

    assert agent.read() == b""
    assert registration_files.files == {}
    assert not registration_files.operations


@pytest.mark.parametrize(
    "data",
    [
        pytest.param(b"unrecognized format", id="not-plist"),
        pytest.param(b"<plist><dict></plist>", id="malformed-xml"),
        pytest.param(plistlib.dumps({}), id="missing-arguments"),
        pytest.param(plistlib.dumps({"ProgramArguments": [False]}), id="wrong-type"),
        pytest.param(plistlib.dumps({"ProgramArguments": []}), id="missing-program"),
        pytest.param(
            plistlib.dumps({**_PAYLOAD, "Label": "org.someone.else"}),
            id="wrong-owner",
        ),
        pytest.param(
            plistlib.dumps(_PAYLOAD, fmt=plistlib.FMT_BINARY), id="noncanonical"
        ),
    ],
)
def test_read_refuses_invalid_registration_without_changing_it(
    agent, registration_files, data
):
    registration_files.files[_PLIST.name] = data

    with pytest.raises(InstallError, match="^Invalid owned service registration$"):
        agent.read()

    assert registration_files.files[_PLIST.name] == data
    assert not registration_files.operations


@pytest.mark.parametrize(
    ("program", "message"),
    [
        ("relative/bin/aitm-usage", "Expected an absolute canonical runtime path"),
        (
            "/other/project/bin/aitm-usage",
            "Executable is outside the owned version environment",
        ),
    ],
)
def test_read_refuses_program_without_owned_runtime(
    agent, registration_files, program, message
):
    data = plistlib.dumps({**_PAYLOAD, "ProgramArguments": [program, *_ARGUMENTS[1:]]})
    registration_files.files[_PLIST.name] = data

    with pytest.raises(InstallError, match=f"^{message}$"):
        agent.read()

    assert registration_files.files[_PLIST.name] == data
    assert not registration_files.operations


def test_write_bootstraps_private_directory_and_publishes_exact_bytes(
    agent, registration_files
):
    registration_files.exists = False
    registration_files.files.clear()

    agent.write(_REGISTRATION, b"")

    assert registration_files.files == {_PLIST.name: _REGISTRATION}
    assert registration_files.synced_stage_bytes == [_REGISTRATION]
    assert registration_files.operations == [
        "mkdir",
        "stage",
        "check-stage-acl",
        "sync-stage",
        "close-stage",
        "replace",
        "remove-stage",
        "sync-parent",
    ]


def test_write_refuses_nonprivate_stage_and_preserves_registration(
    agent, registration_files
):
    registration_files.stage_mode = 0o100644
    registration_files.files[_PLIST.name] = _PREVIOUS_REGISTRATION

    with pytest.raises(LedgerError, match="Unsafe private ledger path"):
        agent.write(_REGISTRATION, _PREVIOUS_REGISTRATION)

    assert registration_files.files == {
        _PLIST.name: _PREVIOUS_REGISTRATION,
        registration_files.other: b"unrelated bytes",
    }
    assert registration_files.operations[-1] == "remove-stage"
    assert "replace" not in registration_files.operations
    assert not registration_files.synced_stage_bytes


@pytest.mark.parametrize("reject_replace", [False, True], ids=["commit", "rollback"])
def test_write_preserves_registration_custody_across_replacement(
    agent, registration_files, reject_replace
):
    registration_files.files[_PLIST.name] = _PREVIOUS_REGISTRATION
    registration_files.reject_replace = reject_replace

    if reject_replace:
        with pytest.raises(OSError, match="staged registration could not be published"):
            agent.write(_REGISTRATION, _PREVIOUS_REGISTRATION)
        assert registration_files.files[_PLIST.name] == _PREVIOUS_REGISTRATION
        assert registration_files.operations[-1] == "remove-stage"
    else:
        agent.write(_REGISTRATION, _PREVIOUS_REGISTRATION)
        assert registration_files.files[_PLIST.name] == _REGISTRATION
        assert registration_files.operations[-1] == "sync-parent"

    assert registration_files.stage not in registration_files.files
    assert registration_files.files[registration_files.other] == b"unrelated bytes"


@pytest.mark.parametrize(
    "new_registration", [_PREVIOUS_REGISTRATION, b""], ids=["swap", "remove"]
)
def test_write_refuses_changed_registration_before_staging_or_unlink(
    agent, registration_files, new_registration
):
    with pytest.raises(
        InstallError, match="^Service registration changed during the operation$"
    ):
        agent.write(new_registration, _PREVIOUS_REGISTRATION)

    assert registration_files.files[_PLIST.name] == _REGISTRATION
    assert not registration_files.operations


@pytest.mark.parametrize("present", [True, False], ids=["owned", "absent"])
def test_write_removal_leaves_unrelated_file_only(agent, registration_files, present):
    if not present:
        del registration_files.files[_PLIST.name]

    agent.write(b"", _REGISTRATION if present else b"")

    assert registration_files.files == {registration_files.other: b"unrelated bytes"}
    assert registration_files.operations == (
        ["remove-plist", "sync-parent"] if present else ["sync-parent"]
    )


def test_inspect_matches_one_of_multiple_authorized_registrations(agent):
    agent.supervisor.jobs.append(_JOB)

    assert agent.inspect(b"", _PREVIOUS_REGISTRATION, _REGISTRATION) == _JOB


@pytest.mark.parametrize(
    "job",
    [
        pytest.param(replace(_JOB, label="org.other"), id="label"),
        pytest.param(replace(_JOB, plist=Path("/elsewhere/service.plist")), id="plist"),
        pytest.param(replace(_JOB, program=_PREVIOUS_EXECUTABLE), id="program"),
        pytest.param(
            replace(_JOB, arguments=(*_ARGUMENTS[:-1], "report")), id="arguments"
        ),
    ],
)
def test_stop_leaves_mismatched_job_untouched(agent, clock, job):
    agent.supervisor.jobs.append(job)

    with pytest.raises(
        InstallError, match="^Running service does not match its owned registration$"
    ):
        agent.stop(_REGISTRATION)

    assert clock.sleeps == []


def test_stop_disables_then_waits_for_the_owned_job_to_leave(agent, clock):
    supervisor = agent.supervisor
    supervisor.jobs.extend((_JOB, _JOB, _JOB, _JOB, None, None))
    supervisor.disabled.extend((False, True))
    supervisor.commands.append((("disable", _LABEL), None))
    supervisor.commands.append((("bootout", _LABEL), None))

    agent.stop(_REGISTRATION)

    assert clock.sleeps == [0.1, 0.1]


def test_stop_refuses_job_that_changes_ownership_when_respawn_is_disabled(
    agent, clock, monkeypatch
):
    supervisor = agent.supervisor
    replacement = replace(_JOB, arguments=(*_ARGUMENTS[:-1], "report"))
    state = SimpleNamespace(job=_JOB, disabled=False, bootout_requests=[])
    supervisor.disabled.append(False)

    def disable(label):
        assert label == _LABEL
        state.disabled = True
        state.job = replacement

    def bootout(label):
        state.bootout_requests.append(label)

    monkeypatch.setattr(supervisor, "job", lambda label: state.job)
    monkeypatch.setattr(supervisor, "disable", disable)
    monkeypatch.setattr(supervisor, "bootout", bootout)

    with pytest.raises(
        InstallError, match="Running service does not match its owned registration"
    ):
        agent.stop(_REGISTRATION)

    assert state.disabled and state.job is replacement
    assert not state.bootout_requests
    assert clock.sleeps == []


def test_stop_accepts_bootout_error_when_the_owned_job_is_gone(agent, clock):
    supervisor = agent.supervisor
    supervisor.jobs.extend((_JOB, _JOB, None, None, None))
    supervisor.disabled.extend((True, True))
    supervisor.commands.append(
        (("bootout", _LABEL), InstallError("job exited during stop"))
    )

    agent.stop(_REGISTRATION)

    assert clock.sleeps == []


def test_stop_propagates_bootout_error_when_the_job_remains(agent, clock):
    supervisor = agent.supervisor
    supervisor.jobs.extend((_JOB, _JOB, _JOB))
    supervisor.disabled.append(True)
    error = InstallError("supervisor rejected stop", status="stop-refused")
    supervisor.commands.append((("bootout", _LABEL), error))

    with pytest.raises(InstallError) as refused:
        agent.stop(_REGISTRATION)

    assert refused.value is error
    assert clock.sleeps == []


def test_stop_refuses_owned_job_that_survives_the_deadline(agent, clock):
    supervisor = agent.supervisor
    supervisor.jobs.extend((_JOB, _JOB, *([_JOB] * 101)))
    supervisor.disabled.append(True)
    supervisor.commands.append((("bootout", _LABEL), None))

    with pytest.raises(InstallError, match="^Service did not stop$"):
        agent.stop(_REGISTRATION)

    assert clock.elapsed == 10
    assert clock.sleeps == [0.1] * 100


@pytest.mark.parametrize(
    ("job", "disabled"),
    [
        pytest.param(_JOB, None, id="job-returned"),
        pytest.param(None, False, id="re-enabled"),
    ],
)
def test_stop_refuses_to_certify_stopped_after_a_final_state_change(
    agent, clock, job, disabled
):
    supervisor = agent.supervisor
    supervisor.jobs.extend((None, None, None, job))
    supervisor.disabled.append(True)
    if disabled is not None:
        supervisor.disabled.append(disabled)

    with pytest.raises(InstallError, match="^Service is not confirmed stopped$"):
        agent.stop(_REGISTRATION)

    assert clock.sleeps == []


@pytest.mark.parametrize(
    ("runtime", "job"),
    [
        pytest.param(
            replace(_RUNTIME, witness_capable=False), _JOB, id="legacy-runtime"
        ),
        pytest.param(_RUNTIME, None, id="absent-job"),
        pytest.param(_RUNTIME, replace(_JOB, pid=None), id="pending-job"),
    ],
)
def test_healthy_requires_a_job_with_witness_support_and_pid(
    agent, evidence, runtime, job
):
    agent.supervisor.jobs.append(job)

    assert agent.healthy(runtime, _REGISTRATION, _BOOT) is None


@pytest.mark.parametrize(
    "process",
    [
        pytest.param(None, id="absent"),
        pytest.param(replace(_PROCESS, pid=30), id="wrong-pid"),
        pytest.param(replace(_PROCESS, executable=_EXECUTABLE), id="wrong-interpreter"),
    ],
)
def test_healthy_refuses_missing_or_mismatched_process(agent, evidence, process):
    agent.supervisor.jobs.append(_JOB)
    agent.supervisor.processes.append(process)

    assert agent.healthy(_RUNTIME, _REGISTRATION, _BOOT) is None


@pytest.mark.parametrize(
    ("field", "value"),
    [
        pytest.param("read_gap", True, id="read-gap"),
        pytest.param("registration_gap", True, id="registration-gap"),
        pytest.param("status_sequence", None, id="no-sequence"),
        pytest.param("collector_version", "7.8.8", id="collector-version"),
        pytest.param("collector_interpreter_version", "3.13.8", id="python-version"),
        pytest.param("producer_mode", "one-shot", id="one-shot"),
        pytest.param("producer_pid", 31.0, id="non-integer-pid"),
        pytest.param("producer_pid", 30, id="other-pid"),
        pytest.param("heartbeat", None, id="no-heartbeat"),
        pytest.param("heartbeat", "2030-01-01T12:00:00+00:00", id="at-process-start"),
        pytest.param("heartbeat", "2030-01-01T12:00:02+00:00", id="future-heartbeat"),
    ],
)
def test_healthy_refuses_status_that_cannot_certify_the_process(
    agent, evidence, clock, status, field, value
):
    agent.supervisor.jobs.append(_JOB)
    agent.supervisor.processes.append(_PROCESS)
    evidence.reports.append({**status, field: value})

    assert agent.healthy(_RUNTIME, _REGISTRATION, _BOOT - timedelta(seconds=1)) is None


@pytest.mark.parametrize("changed", ["registration", "runtime"])
def test_healthy_refuses_changes_after_the_heartbeat(
    agent, evidence, clock, status, registration_files, changed
):
    agent.supervisor.jobs.append(_JOB)
    agent.supervisor.processes.append(_PROCESS)
    evidence.reports.append(status)
    if changed == "registration":
        registration_files.files[_PLIST.name] = _PREVIOUS_REGISTRATION
    else:
        evidence.runtimes.append(replace(_RUNTIME, interpreter_version="3.13.8"))

    with pytest.raises(
        InstallError,
        match="^Launch registration or runtime changed during health verification$",
    ):
        agent.healthy(_RUNTIME, _REGISTRATION, _BOOT)

    assert not registration_files.operations


@pytest.mark.parametrize("changed", ["job", "process"])
def test_healthy_refuses_an_unstable_final_identity(
    agent, evidence, clock, status, registration_files, changed
):
    agent.supervisor.jobs.extend((_JOB, None if changed == "job" else _JOB))
    agent.supervisor.processes.append(_PROCESS)
    if changed == "process":
        agent.supervisor.processes.append(
            replace(_PROCESS, started=_BOOT + timedelta(seconds=1))
        )
    evidence.reports.append(status)
    evidence.runtimes.append(_RUNTIME)

    assert agent.healthy(_RUNTIME, _REGISTRATION, _BOOT) is None


def test_healthy_returns_exact_heartbeat_and_compatible_process(
    agent, evidence, clock, status, registration_files
):
    agent.supervisor.jobs.extend((_JOB, _JOB))
    agent.supervisor.processes.extend((_PROCESS, _PROCESS))
    evidence.reports.append(status)
    evidence.runtimes.append(_RUNTIME)

    health = agent.healthy(_RUNTIME, _REGISTRATION, _BOOT)

    assert health is not None
    assert (health.heartbeat, health.process) == (_HEARTBEAT, _PROCESS)
    assert registration_files.files[_PLIST.name] == _REGISTRATION
    assert not registration_files.operations


@pytest.mark.parametrize(
    ("refusal", "message"),
    [
        ("legacy", "Runtime cannot provide service process evidence"),
        ("changed-plist", "Unexpected service state before start"),
        ("loaded-job", "Unexpected service state before start"),
        ("changed-runtime", "Installed runtime changed before start"),
        ("wrong-executable", "Plist executable disagrees with the installed runtime"),
    ],
)
def test_start_refuses_before_requesting_activation(
    agent, evidence, clock, registration_files, refusal, message
):
    runtime = _RUNTIME
    if refusal == "legacy":
        runtime = replace(_RUNTIME, witness_capable=False)
    elif refusal == "changed-plist":
        registration_files.files[_PLIST.name] = _PREVIOUS_REGISTRATION
    elif refusal == "loaded-job":
        agent.supervisor.jobs.append(_JOB)
    elif refusal == "changed-runtime":
        agent.supervisor.jobs.append(None)
        evidence.runtimes.append(replace(_RUNTIME, interpreter_version="3.13.8"))
    else:
        agent.supervisor.jobs.append(None)
        evidence.runtimes.append(replace(_RUNTIME, executable=_PREVIOUS_EXECUTABLE))
    registration_before = registration_files.files.copy()

    with pytest.raises(InstallError, match=f"^{message}$"):
        agent.start(runtime, _REGISTRATION)

    assert clock.sleeps == []
    assert registration_files.files == registration_before
    assert not registration_files.operations


def test_start_enables_and_waits_for_heartbeat_newer_than_prior_status(
    agent, evidence, clock, status, registration_files
):
    supervisor = agent.supervisor
    supervisor.jobs.extend((None, None, _JOB, _JOB, _JOB))
    supervisor.processes.extend((_PROCESS, _PROCESS, _PROCESS))
    supervisor.disabled.append(True)
    supervisor.commands.extend(
        ((("enable", _LABEL), None), (("bootstrap", _PLIST, _INTERPRETER), None))
    )
    evidence.previous.append(
        SimpleNamespace(heartbeat=datetime(2030, 1, 1, 12, 0, 1, 100000, tzinfo=UTC))
    )
    evidence.runtimes.extend((_RUNTIME, _RUNTIME))
    evidence.reports.extend(
        (
            {**status, "heartbeat": "2030-01-01T12:00:01.050000+00:00"},
            {**status, "heartbeat": "2030-01-01T12:00:01.300000+00:00"},
        )
    )

    health = agent.start(_RUNTIME, _REGISTRATION)

    assert (health.heartbeat, health.process) == (
        "2030-01-01T12:00:01.300000+00:00",
        _PROCESS,
    )
    assert clock.sleeps == [0.2, 0.2]
    assert registration_files.files[_PLIST.name] == _REGISTRATION
    assert not registration_files.operations


def test_start_times_out_without_a_compatible_heartbeat(
    agent, evidence, clock, registration_files
):
    supervisor = agent.supervisor
    supervisor.jobs.extend((None, None, None, None))
    supervisor.disabled.append(False)
    supervisor.commands.append((("bootstrap", _PLIST, _INTERPRETER), None))
    evidence.previous.append(None)
    evidence.runtimes.append(_RUNTIME)

    with pytest.raises(
        InstallError, match="^Service did not provide a fresh compatible heartbeat$"
    ):
        agent.start(_RUNTIME, _REGISTRATION)

    assert clock.elapsed == 0.4
    assert clock.sleeps == [0.2, 0.2]
    assert registration_files.files[_PLIST.name] == _REGISTRATION

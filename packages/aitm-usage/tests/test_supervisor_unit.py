"""Verify service supervisor lifecycle with in-memory private files and leases."""

from contextlib import nullcontext
from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from aitm_usage import supervisor
from aitm_usage.supervisor import InstallError, ServiceSupervisor, _Launch

SERVICE = "org.aitm.usage.fixture"
STARTED = datetime(2026, 12, 6, tzinfo=UTC)
RECORD = _Launch(
    "a" * 32,
    ("/fixture/aitm-usage", "serve", "--project", "fixture", "--quiet"),
    "/fixture/python",
    "/fixture/status",
    42,
    STARTED,
)


@pytest.fixture
def service(monkeypatch):
    files = {}
    pin = SimpleNamespace(path=Path("/fixture/services"), fd=12, check=Mock())

    def read(directory, name):
        assert directory is pin
        return files.get(name)

    def write(directory, name, data, *, replace_pending=False):
        assert directory is pin
        if not replace_pending and name in files:
            return False
        files[name] = data
        return True

    def unlink(fd, name):
        assert fd == pin.fd
        if name not in files:
            raise FileNotFoundError(name)
        del files[name]

    pin.filesystem = SimpleNamespace(
        unlink_entry_at=Mock(side_effect=unlink), sync=Mock()
    )
    lease = Mock(side_effect=lambda *_, **__: nullcontext(SimpleNamespace(fd=81)))
    launcher = Mock()
    monkeypatch.setattr(supervisor, "_pin_directory", lambda *_, **__: nullcontext(pin))
    monkeypatch.setattr(
        supervisor, "_guard_path", lambda *_: pin.path.with_name("writer")
    )
    monkeypatch.setattr(
        supervisor,
        "_path_exists",
        lambda path: path.parent == pin.path or path == pin.path,
    )
    monkeypatch.setattr(supervisor, "_lease", lease)
    monkeypatch.setattr(supervisor, "_read_private", read)
    monkeypatch.setattr(supervisor, "_publish", write)
    monkeypatch.setattr(supervisor, "sys", SimpleNamespace(platform="linux"))
    ledger = SimpleNamespace(
        root=Path("/fixture/project"), identity=SimpleNamespace(project_id="fixture")
    )
    controller = ServiceSupervisor(ledger, launcher=launcher)
    return SimpleNamespace(
        controller=controller,
        files=files,
        pin=pin,
        lease=lease,
        launcher=launcher,
        registration=pin.path / f"{SERVICE}.plist",
        pid_name=f"{SERVICE}.pid.json",
        disabled=f"{SERVICE}.disabled",
        stop=f"{SERVICE}.stop",
    )


@pytest.mark.parametrize(
    "record",
    [
        replace(RECORD, incarnation="wrong"),
        replace(RECORD, arguments=("/fixture/aitm-usage",)),
        replace(RECORD, arguments=("relative", *RECORD.arguments[1:])),
        replace(RECORD, interpreter="relative"),
        replace(RECORD, started=None),
        replace(RECORD, pid=1),
    ],
)
def test_pid_record_rejects_invalid_identity_and_preserves_evidence(service, record):
    record.publish(service.pin, SERVICE)
    persisted = service.files[service.pid_name]
    with pytest.raises(InstallError, match="Invalid private service PID record"):
        _Launch.read(service.pin, SERVICE)
    assert service.files[service.pid_name] == persisted


def test_pid_record_rejects_noncanonical_and_duplicate_publication(service):
    RECORD.publish(service.pin, SERVICE)
    with pytest.raises(InstallError, match="already exists"):
        RECORD.publish(service.pin, SERVICE)
    service.files[service.pid_name] += b"\n"
    with pytest.raises(InstallError, match="Invalid private service PID record"):
        _Launch.read(service.pin, SERVICE)


@pytest.mark.parametrize("home", ["/fixture/user", "relative", KeyError(), OSError()])
def test_legacy_launchagent_path_depends_on_effective_account(
    service, monkeypatch, home
):
    monkeypatch.setattr(supervisor, "sys", SimpleNamespace(platform="darwin"))
    monkeypatch.setattr(supervisor, "os", SimpleNamespace(geteuid=lambda: 501))
    account = Mock(return_value=SimpleNamespace(pw_dir=home))
    monkeypatch.setattr(supervisor, "pwd", SimpleNamespace(getpwuid=account))
    if isinstance(home, Exception):
        account.side_effect = home
    if home == "/fixture/user":
        assert service.controller._legacy_registration() == (
            Path(home) / "Library" / "LaunchAgents" / f"{SERVICE}.plist"
        )
    else:
        with pytest.raises(InstallError, match="locate the legacy"):
            service.controller._legacy_registration()
    account.assert_called_once_with(501)


def test_mismatched_service_label_cannot_resolve_private_files(service):
    with pytest.raises(InstallError, match="label does not match"):
        service.controller.job("other-project")
    service.lease.assert_not_called()


def test_idle_supervisor_requires_no_stop_marker_or_disabled_cleanup(
    service, monkeypatch
):
    monkeypatch.setattr(supervisor, "_path_exists", lambda _: False)
    assert service.controller.job(SERVICE) is None
    assert not service.controller.is_disabled(SERVICE)
    service.controller.bootout(SERVICE)
    service.controller.enable(SERVICE)
    assert service.files == {}
    service.pin.filesystem.sync.assert_not_called()


@pytest.mark.parametrize(
    ("condition", "message"),
    [
        ("wrong-path", "Unexpected service registration path"),
        ("missing", "registration is absent or disabled"),
        ("disabled", "registration is absent or disabled"),
        ("stale-record", "PID record is stale"),
        ("spawn-error", "fixture launcher failure"),
    ],
)
def test_bootstrap_failure_does_not_leave_a_new_process_reservation(
    service, condition, message
):
    registration = service.registration
    if condition != "missing":
        service.files[registration.name] = supervisor.plistlib.dumps(
            {"ProgramArguments": RECORD.arguments}
        )
    if condition == "wrong-path":
        registration = registration.with_name("unrelated.plist")
    elif condition == "disabled":
        service.files[service.disabled] = b"disabled"
    elif condition == "stale-record":
        RECORD.publish(service.pin, SERVICE)
    elif condition == "spawn-error":
        service.launcher.start_owner.side_effect = OSError(message)

    before = service.files.copy()
    error = OSError if condition == "spawn-error" else InstallError
    with pytest.raises(error, match=message):
        service.controller.bootstrap(registration, Path(RECORD.interpreter))
    assert service.files == before
    if condition == "spawn-error":
        service.launcher.start_owner.assert_called_once_with(
            service.pin.path, SERVICE, 81
        )
    else:
        service.launcher.start_owner.assert_not_called()


@pytest.mark.parametrize("failure", ["invalid", "unstable", "absent"])
def test_active_owner_read_fails_after_bounded_retries(service, monkeypatch, failure):
    service.lease.side_effect = supervisor.WriterActive
    sleep = Mock()
    monkeypatch.setattr(supervisor, "time", SimpleNamespace(sleep=sleep))
    if failure == "invalid":
        service.files[service.pid_name] = b"invalid"
        expected = "Invalid private service PID record"
    elif failure == "unstable":
        monkeypatch.setattr(
            supervisor, "_read_private", Mock(side_effect=OSError("file unstable"))
        )
        expected = "file unstable"
    else:
        expected = "Service owner has no PID record"
    error = OSError if failure == "unstable" else InstallError
    with pytest.raises(error, match=expected):
        service.controller.job(SERVICE)
    assert sleep.call_count == (0 if failure == "invalid" else 3)


@pytest.mark.parametrize(
    ("exclusion", "message"),
    [(False, "vanished before reaping"), (True, "did not confirm shutdown")],
)
def test_stop_reports_unconfirmed_reaping_and_keeps_exact_stop_intent(
    service, monkeypatch, exclusion, message
):
    RECORD.publish(service.pin, SERVICE)
    monkeypatch.setattr(service.controller, "_record", Mock(return_value=RECORD))
    if exclusion:
        service.lease.side_effect = supervisor.WriterActive
    clock = Mock(side_effect=[0.0, supervisor._STOP_WAIT])
    monkeypatch.setattr(supervisor, "time", SimpleNamespace(monotonic=clock))
    with pytest.raises(InstallError, match=message):
        service.controller.bootout(SERVICE)
    assert service.files[service.stop] == RECORD.incarnation.encode()
    assert _Launch.read(service.pin, SERVICE) == RECORD


@pytest.mark.parametrize(
    "condition",
    ["no-reservation", "changed-registration", "disabled", "retired", "reaped"],
)
def test_owner_observes_lifetime_custody_before_starting_or_retiring_child(
    service, monkeypatch, condition
):
    reservation = replace(RECORD, pid=None, started=None, endpoint=None)
    if condition != "no-reservation":
        reservation.publish(service.pin, SERVICE)
    if condition != "changed-registration":
        service.files[service.registration.name] = supervisor.plistlib.dumps(
            {"ProgramArguments": RECORD.arguments}
        )
    if condition == "disabled":
        service.files[service.disabled] = b"disabled"

    filesystem = SimpleNamespace(lock_lease=Mock())
    monkeypatch.setattr(supervisor, "_filesystem", filesystem)
    monkeypatch.setattr(supervisor, "_validated_path", Mock(return_value="observed"))
    monkeypatch.setattr(supervisor, "_PinnedPath", Mock(return_value=service.pin))
    monkeypatch.setattr(supervisor, "os", SimpleNamespace(set_inheritable=Mock()))
    signals = Mock()
    monkeypatch.setattr(
        supervisor, "signal", SimpleNamespace(signal=signals, SIGINT=2, SIGTERM=15)
    )
    monkeypatch.setattr(
        supervisor, "TemporaryDirectory", lambda **_: nullcontext("/fixture/scratch")
    )
    child = SimpleNamespace(pid=42, poll=Mock(side_effect=[None, 1]))
    service.launcher.start_child.return_value = child

    def serve(server, response, timeout):
        assert timeout == supervisor._INTERVAL
        if condition == "retired":
            service.files.pop(service.pid_name)
        if condition != "reaped":
            shutdown = signals.call_args_list[0].args[1]
            shutdown(None, None)
        if condition == "disabled":
            assert response() is None
        if condition == "reaped":
            assert response()

    def sleep(seconds):
        assert condition == "reaped" and seconds == 0.4
        service.files[service.stop] = RECORD.incarnation.encode()

    status = SimpleNamespace(
        status_listener=Mock(return_value=nullcontext(object())), serve_status=serve
    )
    monkeypatch.setattr(supervisor, "_STATUS", status)
    monkeypatch.setattr(supervisor, "time", SimpleNamespace(sleep=sleep))

    if condition in ["no-reservation", "changed-registration", "retired"]:
        with pytest.raises(InstallError):
            supervisor._own_child(
                str(service.pin.path), SERVICE, 81, launcher=service.launcher
            )
    else:
        supervisor._own_child(
            str(service.pin.path), SERVICE, 81, launcher=service.launcher
        )
        assert service.pid_name not in service.files
        assert service.stop not in service.files
    filesystem.lock_lease.assert_called_once_with(81)
    if condition in ("retired", "reaped"):
        service.launcher.start_child.assert_called_once_with(RECORD.arguments)
        if condition == "retired":
            service.launcher.stop_child.assert_called_once_with(child, 4)
        else:
            service.launcher.stop_child.assert_not_called()
    else:
        service.launcher.start_child.assert_not_called()

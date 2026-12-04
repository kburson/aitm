"""Installer transaction decisions with recorded registration and journal bytes."""

import plistlib
from contextlib import contextmanager, nullcontext
from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, call, create_autospec
from uuid import UUID

import pytest

from aitm_usage import install
from aitm_usage.backup import BackupError
from aitm_usage.ledger import Ledger, LedgerIdentity, WriterActive

_PROJECT = UUID(int=637)
_LABEL = f"org.aitm.usage.{_PROJECT}"
_ROOT = Path("/fixture/project")
_SERVICES = Path("/fixture/services")
_BACKUP = UUID(int=16)
_MANIFEST = "d" * 64
_INTERPRETER = Path("/fixture/python")
_SOURCE = Path("/fixture/recovery-bundle")
_JOURNAL_NAME = f"{_PROJECT}.service-recovery.plist"
_LEDGER = Ledger(_ROOT, LedgerIdentity(_PROJECT, "e" * 64), b"fixture")
_START = datetime(2026, 11, 20, tzinfo=UTC)
_HEALTH = install._Health(
    _START.isoformat(), install.ManagedProcess(848, _START, _INTERPRETER)
)


def _version(version, digest, environment):
    executable = (
        _ROOT
        / "versions"
        / f"{version}-{digest}"
        / f"venv-{environment}"
        / "bin"
        / "aitm-usage"
    )
    runtime = install._Runtime(
        executable, version, digest, "3.13.9", _INTERPRETER, True
    )
    plist = plistlib.dumps(
        {
            "Label": _LABEL,
            "ProgramArguments": [
                str(executable),
                "--project",
                str(_ROOT),
                "service",
                "run",
            ],
            "RunAtLoad": True,
            "KeepAlive": True,
        }
    )
    return runtime, plist


_PRIOR, _PRIOR_PLIST = _version("7.8.8", "a" * 64, "1" * 32)
_NEW, _NEW_PLIST = _version("7.8.9", "b" * 64, "2" * 32)
_, _OTHER_PLIST = _version("7.9.0", "c" * 64, "3" * 32)


def _journal(*, fmt=plistlib.FMT_BINARY, **overrides):
    fields = {
        "prior": _PRIOR_PLIST,
        "candidate": _NEW_PLIST,
        "was_loaded": True,
        "was_disabled": True,
        "backup_id": str(_BACKUP),
        "backup_manifest": _MANIFEST,
    }
    return plistlib.dumps(fields | overrides, fmt=fmt)


@pytest.fixture(autouse=True)
def forbid_host_lifecycle_io(monkeypatch):
    def unexpected(*args, **kwargs):
        pytest.fail("lifecycle test reached an unstubbed host boundary")

    for name in ("_pin_directory", "_lease", "project_guard"):
        monkeypatch.setattr(install, name, unexpected)
    monkeypatch.setattr(install, "subprocess", SimpleNamespace(run=unexpected))


@pytest.fixture
def transaction(monkeypatch):
    state = SimpleNamespace(
        plist=_NEW_PLIST, journal=None, disabled=False, writer_held=False
    )
    effects = []
    directory = SimpleNamespace(fd=78, check=Mock())
    guard = SimpleNamespace(check=Mock())
    supervisor = SimpleNamespace(
        plist_directory=_SERVICES,
        is_disabled=Mock(side_effect=lambda _: state.disabled),
    )

    def set_disabled(label, disabled):
        assert label == _LABEL
        effects.append(("disabled", disabled))
        state.disabled = disabled

    supervisor.disable = Mock(side_effect=lambda label: set_disabled(label, True))
    supervisor.enable = Mock(side_effect=lambda label: set_disabled(label, False))
    agent = install._Agent(_LEDGER, supervisor)

    def write(owner, data, expected):
        assert owner == agent and state.plist == expected
        assert state.writer_held, "registration mutation must hold the writer fence"
        effects.append(("replace", data, expected))
        state.plist = data

    def stop(owner, *_owned):
        assert owner == agent
        state.disabled = True
        effects.append(("stop", state.plist))

    def start(owner, runtime, plist):
        assert owner == agent and state.plist == plist
        state.disabled = False
        effects.append(("start", runtime, plist))
        return _HEALTH

    def publish(actual_dir, name, data, *, replace_pending=False):
        assert actual_dir is directory and name == _JOURNAL_NAME
        if state.journal is not None and not replace_pending:
            return False
        effects.append(("publish", plistlib.loads(data)))
        state.journal = data
        return True

    def clear(parent, name):
        assert name == _JOURNAL_NAME and parent == directory.fd
        effects.append(("clear",))
        state.journal = None

    def sync_clear(parent):
        assert parent == directory.fd and state.journal is None
        assert effects[-1] == ("clear",)

    def read_journal(actual_dir, name):
        assert actual_dir is directory and name == _JOURNAL_NAME
        return state.journal

    def read_backup(ledger, destination):
        assert ledger is _LEDGER
        assert state.writer_held, "backup must hold the writer fence"
        effects.append(("backup", destination))
        return backup_receipt

    backup_receipt = install.BackupReceipt(
        _PROJECT, "e" * 64, _LEDGER.identity.schema_version, 4, _MANIFEST
    )
    inspect = create_autospec(install._Agent.inspect, return_value=None)
    healthy = create_autospec(install._Agent.healthy, return_value=None)
    require_stopped = create_autospec(install._Agent.require_stopped)
    start_service = create_autospec(install._Agent.start, side_effect=start)
    stop_service = create_autospec(install._Agent.stop, side_effect=stop)
    write_service = create_autospec(install._Agent.write, side_effect=write)
    runtimes = {_PRIOR.executable: _PRIOR, _NEW.executable: _NEW}
    lookup = Mock(side_effect=lambda _, path: runtimes[path])
    verify = Mock(return_value=backup_receipt)
    lifecycle = Mock(side_effect=lambda _: nullcontext((directory, guard)))

    @contextmanager
    def writer_fence(owner, operation_guard, *, disabled=True):
        assert owner == agent and operation_guard is guard and not state.writer_held
        state.writer_held = True
        try:
            yield
        finally:
            state.writer_held = False

    fence = Mock(side_effect=writer_fence)
    for name, substitute in {
        "read": lambda _: state.plist,
        "write": write_service,
        "inspect": inspect,
        "healthy": healthy,
        "require_stopped": require_stopped,
        "start": start_service,
        "stop": stop_service,
    }.items():
        monkeypatch.setattr(install._Agent, name, substitute)
    for name, substitute in {
        "_read_private": read_journal,
        "_runtime_for": lookup,
        "_lifecycle": lifecycle,
        "_stopped_writer": fence,
        "verify_backup": verify,
        "_publish": publish,
        "_filesystem": SimpleNamespace(unlink_entry_at=clear, sync=sync_clear),
        "uuid4": lambda: _BACKUP,
        "_ensure_private_directory": Mock(),
        "backup": read_backup,
        "load_registration": Mock(return_value=None),
    }.items():
        monkeypatch.setattr(install, name, substitute)

    return SimpleNamespace(
        agent=agent,
        state=state,
        directory=directory,
        guard=guard,
        effects=effects,
        verify=verify,
        start=start_service,
        stop=stop_service,
        lifecycle=lifecycle,
        fence=fence,
        inspect=inspect,
        healthy=healthy,
        lookup=lookup,
        runtimes=runtimes,
        require_stopped=require_stopped,
        backup_receipt=backup_receipt,
        recover=lambda: install._recover(agent, directory, guard),
        activate=lambda runtime, action: install._activate(
            agent, runtime, action, directory, guard
        ),
    )


@pytest.mark.parametrize(
    "changes",
    [
        pytest.param({"prior": "not bytes"}, id="prior-type"),
        pytest.param({"candidate": "not bytes"}, id="candidate-type"),
        pytest.param({"candidate": b""}, id="empty-candidate"),
        pytest.param({"was_loaded": 1}, id="loaded-type"),
        pytest.param({"was_disabled": 0}, id="disabled-type"),
        pytest.param({"backup_id": 77}, id="backup-id-type"),
        pytest.param({"backup_manifest": 77}, id="manifest-type"),
        pytest.param({"backup_id": "0" * 32}, id="noncanonical-id"),
        pytest.param({"backup_manifest": "Z" * 64}, id="manifest-digest"),
        pytest.param({"prior": b""}, id="loaded-without-prior"),
        pytest.param({"backup_id": ""}, id="manifest-without-id"),
        pytest.param({"fmt": plistlib.FMT_XML}, id="noncanonical-encoding"),
    ],
)
def test_recovery_refuses_invalid_journal_without_touching_registration(
    transaction, changes
):
    case = transaction
    raw = _journal(**changes)
    case.state.journal = raw

    with pytest.raises(install.InstallError) as error:
        case.recover()

    assert error.value.status == "recovery-required"
    assert (case.state.plist, case.state.journal) == (_NEW_PLIST, raw)
    assert case.effects == []
    case.verify.assert_not_called()


def test_recovery_preserves_journal_for_unrecorded_registration(transaction):
    case = transaction
    raw = _journal()
    case.state.plist = _OTHER_PLIST
    case.state.journal = raw

    with pytest.raises(install.InstallError) as error:
        case.recover()

    assert error.value.status == "recovery-required"
    assert (case.state.plist, case.state.journal) == (_OTHER_PLIST, raw)
    assert case.effects == []
    case.lookup.assert_not_called()


def test_recovery_refuses_changed_backup_receipt(transaction):
    case = transaction
    raw = _journal()
    case.state.journal = raw
    case.verify.return_value = replace(case.backup_receipt, manifest_sha256="f" * 64)

    with pytest.raises(install.InstallError) as error:
        case.recover()

    assert error.value.status == "recovery-required"
    assert (case.state.plist, case.state.journal) == (_NEW_PLIST, raw)
    assert case.effects == []
    case.verify.assert_called_once_with(
        _ROOT / "service-backups" / str(_BACKUP), _LEDGER
    )


@pytest.mark.parametrize("prior_disabled", [True, False], ids=["disabled", "enabled"])
def test_recovery_reinstates_exact_loaded_registration(transaction, prior_disabled):
    case = transaction
    case.state.disabled = not prior_disabled
    case.state.journal = _journal(was_disabled=prior_disabled)

    case.recover()

    assert (case.state.plist, case.state.journal, case.state.disabled) == (
        _PRIOR_PLIST,
        None,
        prior_disabled,
    )
    case.stop.assert_called_once_with(case.agent, _PRIOR_PLIST, _NEW_PLIST)
    assert case.effects == [
        ("stop", _NEW_PLIST),
        ("replace", _PRIOR_PLIST, _NEW_PLIST),
        ("start", _PRIOR, _PRIOR_PLIST),
        *([("disabled", True)] if prior_disabled else []),
        ("clear",),
    ]


def test_recovery_keeps_restored_registration_and_journal_when_restart_fails(
    transaction,
):
    case = transaction
    raw = _journal()
    case.state.journal = raw
    case.start.side_effect = install.InstallError("service failed to restart")

    with pytest.raises(install.InstallError) as error:
        case.recover()

    assert error.value.status == "recovery-required"
    assert (case.state.plist, case.state.journal) == (_PRIOR_PLIST, raw)
    assert case.effects == [("stop", _NEW_PLIST), ("replace", _PRIOR_PLIST, _NEW_PLIST)]
    case.start.assert_called_once_with(case.agent, _PRIOR, _PRIOR_PLIST)


@pytest.mark.parametrize(
    "already_prior",
    [True, False],
    ids=["registration-already-prior", "candidate-registered"],
)
def test_recovery_requires_explicit_action_for_prior_without_witness(
    transaction, already_prior
):
    case = transaction
    raw = _journal()
    case.state.journal = raw
    case.state.plist = _PRIOR_PLIST if already_prior else _NEW_PLIST
    case.runtimes[_PRIOR.executable] = replace(_PRIOR, witness_capable=False)

    with pytest.raises(install.InstallError) as error:
        case.recover()

    assert error.value.status == "recovery-required"
    assert (case.state.plist, case.state.journal) == (_PRIOR_PLIST, raw)
    assert case.effects == (
        []
        if already_prior
        else [("stop", _NEW_PLIST), ("replace", _PRIOR_PLIST, _NEW_PLIST)]
    )
    case.start.assert_not_called()


@pytest.mark.parametrize(
    "already_prior", [True, False], ids=["already-absent", "candidate-present"]
)
def test_recovery_from_first_install_needs_no_prior_runtime(transaction, already_prior):
    case = transaction
    case.state.plist = b"" if already_prior else _NEW_PLIST
    case.state.journal = _journal(
        prior=b"",
        was_loaded=False,
        was_disabled=False,
        backup_id="",
        backup_manifest="",
    )

    case.recover()

    assert (case.state.plist, case.state.journal, case.state.disabled) == (
        b"",
        None,
        False,
    )
    previous = b"" if already_prior else _NEW_PLIST
    removal = [] if already_prior else [("replace", b"", _NEW_PLIST)]
    assert case.effects == [
        ("stop", previous),
        *removal,
        ("disabled", False),
        ("clear",),
    ]
    case.lookup.assert_not_called()
    case.start.assert_not_called()
    case.verify.assert_not_called()


@pytest.mark.parametrize(
    ("case", "action", "message"),
    [
        pytest.param(
            "no-witness",
            "install",
            "Candidate runtime cannot provide",
            id="candidate-no-witness",
        ),
        pytest.param(
            "different", "install", "Use upgrade", id="install-over-another-version"
        ),
        pytest.param(
            "absent",
            "upgrade",
            "Install an owned service",
            id="upgrade-without-registration",
        ),
        pytest.param(
            "old-no-witness",
            "upgrade",
            "Installed runtime cannot provide",
            id="prior-no-witness",
        ),
        pytest.param(
            "pending",
            "install",
            "recovery record already exists",
            id="journal-already-owned",
        ),
    ],
)
def test_activation_refuses_before_mutating_service(transaction, case, action, message):
    tx = transaction
    tx.state.plist = b"" if case in {"absent", "pending"} else _PRIOR_PLIST
    if case == "pending":
        tx.state.journal = _journal()
    if case == "old-no-witness":
        tx.runtimes[_PRIOR.executable] = replace(_PRIOR, witness_capable=False)
    runtime = replace(_NEW, witness_capable=False) if case == "no-witness" else _NEW
    before = tx.state.plist, tx.state.journal

    with pytest.raises(install.InstallError, match=message):
        tx.activate(runtime, action)

    assert (tx.state.plist, tx.state.journal) == before
    assert not tx.effects
    tx.start.assert_not_called()


def test_activation_returns_existing_healthy_process_without_transaction(transaction):
    case = transaction
    case.inspect.return_value = object()
    case.healthy.return_value = _HEALTH

    receipt = case.activate(_NEW, "start")

    assert (receipt.status, receipt.version, receipt.producer_pid) == (
        "already-active",
        "7.8.9",
        848,
    )
    assert receipt.heartbeat == _START.isoformat()
    assert not case.effects
    assert (case.state.plist, case.state.journal) == (_NEW_PLIST, None)


@pytest.mark.parametrize(
    ("action", "previous", "loaded", "status"),
    [
        pytest.param("install", b"", False, "installed", id="install--installed"),
        pytest.param(
            "upgrade", _PRIOR_PLIST, True, "upgraded", id="upgrade-previous1-upgraded"
        ),
        pytest.param(
            "start", _NEW_PLIST, True, "started", id="start-previous2-started"
        ),
        pytest.param(
            "upgrade", _PRIOR_PLIST, False, "upgraded", id="upgrade-stopped-prior"
        ),
    ],
)
def test_activation_publishes_recovery_evidence_before_replacing_registration(
    transaction, action, previous, loaded, status
):
    case = transaction
    case.state.plist = previous
    if loaded:
        case.inspect.return_value = object()

    receipt = case.activate(_NEW, action)

    case.inspect.assert_called_once_with(case.agent, previous)
    case.stop.assert_called_once_with(case.agent, previous)
    assert receipt.status == status
    assert receipt.version == "7.8.9" and receipt.producer_pid == 848
    assert (case.state.plist, case.state.journal) == (_NEW_PLIST, None)
    first = {
        "prior": previous,
        "candidate": _NEW_PLIST,
        "was_loaded": loaded,
        "was_disabled": False,
        "backup_id": str(_BACKUP) if action == "upgrade" else "",
        "backup_manifest": "",
    }
    upgrade_effects = (
        [
            ("backup", _ROOT / "service-backups" / str(_BACKUP)),
            ("publish", first | {"backup_manifest": _MANIFEST}),
        ]
        if action == "upgrade"
        else []
    )
    assert case.effects == [
        ("publish", first),
        ("stop", previous),
        *upgrade_effects,
        ("replace", _NEW_PLIST, previous),
        ("start", _NEW, _NEW_PLIST),
        ("clear",),
    ]
    assert receipt.backup_id == (str(_BACKUP) if action == "upgrade" else None)
    assert receipt.backup == (case.backup_receipt if action == "upgrade" else None)


def test_applied_install_requires_current_project_registration(
    transaction, monkeypatch
):
    case = transaction
    project = SimpleNamespace(state_root=_ROOT, project_id=_PROJECT)
    monkeypatch.setattr(Ledger, "open", Mock(return_value=_LEDGER))

    with pytest.raises(
        install.InstallError, match="current accepted project registration"
    ):
        install.install_agent(project, _NEW.executable, case.agent.supervisor)
    case.lifecycle.assert_not_called()

    case.state.plist = b""
    install.load_registration.return_value = project
    receipt = install.install_agent(project, _NEW.executable, case.agent.supervisor)

    assert receipt.status == "installed"
    case.lookup.assert_called_once_with(case.agent, _NEW.executable)
    assert (case.state.plist, case.state.journal) == (_NEW_PLIST, None)


def test_install_wheel_rejects_unknown_action_before_reading_artifact(
    transaction, monkeypatch
):
    case = transaction
    read = Mock(side_effect=AssertionError("unsupported action read a wheel"))
    monkeypatch.setattr(install, "_wheel", read)

    with pytest.raises(
        install.InstallError, match="Unknown service installation action"
    ):
        install.install_wheel(
            _LEDGER,
            Path("/fixture/artifact.whl"),
            _INTERPRETER,
            case.agent.supervisor,
            action="other",
        )

    read.assert_not_called()
    case.lifecycle.assert_not_called()


def test_start_dry_run_preserves_registration_and_reports_runtime(
    transaction, monkeypatch
):
    case = transaction
    path_exists = Mock(return_value=False)
    monkeypatch.setattr(install, "_guard_path", lambda *_: Path("/fixture/locks/guard"))
    monkeypatch.setattr(install, "_path_exists", path_exists)

    result = install.start_agent(_LEDGER, case.agent.supervisor, dry_run=True)

    assert (result.status, result.version, result.wheel_sha256) == (
        "planned",
        "7.8.9",
        "b" * 64,
    )
    path_exists.assert_called_once_with(Path("/fixture/locks") / _JOURNAL_NAME)
    assert (case.state.plist, case.state.journal, case.effects) == (
        _NEW_PLIST,
        None,
        [],
    )
    case.lifecycle.assert_not_called()


@pytest.mark.parametrize(
    "pending", [True, False], ids=["journal-exists", "registration-missing"]
)
def test_start_dry_run_refuses_unready_state(transaction, monkeypatch, pending):
    case = transaction
    case.state.plist = b""
    monkeypatch.setattr(install, "_guard_path", lambda *_: Path("/fixture/locks/guard"))
    monkeypatch.setattr(install, "_path_exists", lambda _: pending)

    message = "Resolve the interrupted" if pending else "Install an owned service"
    with pytest.raises(install.InstallError, match=message):
        install.start_agent(_LEDGER, case.agent.supervisor, dry_run=True)

    case.lookup.assert_not_called()
    case.lifecycle.assert_not_called()
    assert not case.effects


def test_applied_start_uses_exact_registered_runtime(transaction):
    case = transaction

    result = install.start_agent(_LEDGER, case.agent.supervisor)

    assert (result.status, result.version, result.producer_pid) == (
        "started",
        "7.8.9",
        848,
    )
    assert ("start", _NEW, _NEW_PLIST) in case.effects
    assert (case.state.plist, case.state.journal) == (_NEW_PLIST, None)


@pytest.mark.parametrize(
    ("have_plist", "uninstall", "dry_run", "status"),
    [
        (True, False, False, "stopped"),
        (True, True, False, "uninstalled"),
        (False, True, False, "uninstalled"),
        (True, True, True, "planned"),
    ],
)
def test_stop_and_uninstall_respect_owned_registration(
    transaction, have_plist, uninstall, dry_run, status
):
    case = transaction
    original = _NEW_PLIST if have_plist else b""
    case.state.plist = original

    result = install.stop_agent(
        _LEDGER, case.agent.supervisor, uninstall=uninstall, dry_run=dry_run
    )

    assert result.status == status
    should_remove = have_plist and uninstall and not dry_run
    assert case.state.plist == (b"" if should_remove else original)
    case.inspect.assert_called_once_with(case.agent, original)
    if have_plist and not dry_run:
        case.stop.assert_called_once_with(case.agent, original)
    else:
        case.stop.assert_not_called()
    expected = [("stop", original)] if have_plist and not dry_run else []
    if should_remove:
        expected.append(("replace", b"", original))
    assert case.effects == expected
    if dry_run:
        case.lifecycle.assert_not_called()
        case.fence.assert_not_called()
    else:
        case.fence.assert_called_once_with(case.agent, case.guard, disabled=have_plist)


def test_failed_upgrade_recovers_prior_registration_before_reporting_rollback(
    transaction,
):
    case = transaction
    case.state.plist = _PRIOR_PLIST
    case.inspect.return_value = object()

    def start(owner, runtime, plist):
        assert owner == case.agent
        if runtime == _NEW:
            assert case.state.plist == _NEW_PLIST
            assert plistlib.loads(case.state.journal)["backup_manifest"] == _MANIFEST
            raise install.InstallError("candidate would not certify readiness")
        assert (runtime, plist, case.state.plist) == (
            _PRIOR,
            _PRIOR_PLIST,
            _PRIOR_PLIST,
        )
        case.state.disabled = False
        return _HEALTH

    case.start.side_effect = start
    with pytest.raises(install.InstallError) as error:
        case.activate(_NEW, "upgrade")

    assert error.value.status == "activation-rolled-back"
    assert case.start.call_args_list == [
        call(case.agent, _NEW, _NEW_PLIST),
        call(case.agent, _PRIOR, _PRIOR_PLIST),
    ]
    assert (case.state.plist, case.state.journal) == (_PRIOR_PLIST, None)
    assert case.effects[-2:] == [("replace", _PRIOR_PLIST, _NEW_PLIST), ("clear",)]


@pytest.mark.parametrize("operation", ["activate", "recover"])
@pytest.mark.parametrize(
    "lost_at", ["before-stop", "before-clear", "journal-directory"]
)
def test_lifecycle_preserves_recovery_journal_when_custody_is_lost(
    transaction, operation, lost_at
):
    case = transaction
    loss = install.LedgerError("service custody lost")
    if lost_at == "before-stop":
        # Loss persists across activation's attempt to recover.
        case.guard.check.side_effect = loss
    elif lost_at == "before-clear":

        def check_lease():
            if any(effect[0] == "start" for effect in case.effects):
                raise loss

        case.guard.check.side_effect = check_lease
    else:
        case.directory.check.side_effect = loss

    if operation == "recover":
        original = _journal()
        case.state.journal = original
        with pytest.raises(install.InstallError) as error:
            case.recover()
        assert error.value.status == "recovery-required"
        assert case.state.journal == original
        before, after, runtime = _NEW_PLIST, _PRIOR_PLIST, _PRIOR
    else:
        case.state.plist = _PRIOR_PLIST
        before, after, runtime = _PRIOR_PLIST, _NEW_PLIST, _NEW
        if lost_at == "before-stop":
            with pytest.raises(install.InstallError) as error:
                case.activate(_NEW, "upgrade")
            assert error.value.status == "recovery-required"
        else:
            with pytest.raises(install.LedgerError, match="service custody lost"):
                case.activate(_NEW, "upgrade")
        retained = plistlib.loads(case.state.journal)
        assert retained["prior"] == _PRIOR_PLIST and retained["candidate"] == _NEW_PLIST

    assert ("clear",) not in case.effects
    if lost_at == "before-stop":
        assert case.state.plist == before
        case.stop.assert_not_called()
        case.start.assert_not_called()
    else:
        assert case.state.plist == after
        case.start.assert_called_once_with(case.agent, runtime, after)


def test_matching_wheel_can_be_planned_over_its_own_registration(
    transaction, monkeypatch
):
    case = transaction
    wheel_path = Path("/fixture/approved.whl")
    wheel = install._Wheel("7.8.9", "b" * 64, b"fixture wheel", {})
    read = Mock(return_value=wheel)
    monkeypatch.setattr(install, "_wheel", read)
    monkeypatch.setattr(install, "_interpreter", Mock(return_value="3.13.9"))

    result = install.install_wheel(
        _LEDGER,
        wheel_path,
        _INTERPRETER,
        case.agent.supervisor,
        action="install",
        expected_sha256="b" * 64,
        dry_run=True,
    )

    assert (result.status, result.version, result.wheel_sha256) == (
        "planned",
        "7.8.9",
        "b" * 64,
    )
    read.assert_called_once_with(wheel_path, "b" * 64)
    case.lifecycle.assert_not_called()
    assert not case.effects


@pytest.mark.parametrize("state", ["clean", "pending", "replacement"])
def test_restore_uses_stopped_registration_fence(transaction, monkeypatch, state):
    case = transaction
    receipt = install.RestoreReceipt(
        _PROJECT, "e" * 64, _LEDGER.identity.schema_version, 8, _MANIFEST
    )

    def restore(source, ledger, still_stopped):
        assert source == _SOURCE and ledger is _LEDGER
        if state == "replacement":
            case.state.plist = _OTHER_PLIST
        still_stopped()
        return receipt

    recover_store = Mock(side_effect=restore)
    monkeypatch.setattr(install, "_restore_stopped", recover_store)
    if state == "pending":
        case.state.journal = _journal()
        with pytest.raises(install.InstallError, match="Resolve the interrupted"):
            install.restore_for_agent(_LEDGER, _SOURCE, case.agent.supervisor)
        recover_store.assert_not_called()
        case.require_stopped.assert_not_called()
    elif state == "replacement":
        with pytest.raises(install.InstallError, match="registration changed"):
            install.restore_for_agent(_LEDGER, _SOURCE, case.agent.supervisor)
        assert case.state.plist == _OTHER_PLIST
        case.require_stopped.assert_called_once_with(case.agent, disabled=True)
    else:
        assert (
            install.restore_for_agent(_LEDGER, _SOURCE, case.agent.supervisor)
            is receipt
        )
        assert (
            case.require_stopped.call_args_list == [call(case.agent, disabled=True)] * 2
        )
    assert not case.effects


@pytest.fixture
def prune_inputs(transaction, monkeypatch):
    case = transaction
    directory = _ROOT / "versions" / ("7.8.8-" + "a" * 64)
    wheel_path = _ROOT / "wheels" / ("a" * 64) / "aitm_usage-7.8.8-py3-none-any.whl"
    pins = {
        path: SimpleNamespace(check=Mock(), fd=81 + index, filesystem=None)
        for index, path in enumerate((directory, _SOURCE, directory.parent))
    }
    pin = Mock(side_effect=lambda path, **_: nullcontext(pins[path]))
    outside = Mock()
    remove = Mock()
    wheel = Mock(return_value=install._Wheel("7.8.8", "a" * 64, b"prior wheel", {}))
    monkeypatch.setattr(install, "_pin_directory", pin)
    monkeypatch.setattr(install, "_require_outside", outside)
    monkeypatch.setattr(install, "_wheel", wheel)
    filesystem = Mock()
    filesystem.attach_mock(remove, "remove_tree_at")
    monkeypatch.setattr(install, "_filesystem", filesystem)
    return SimpleNamespace(
        transaction=case,
        directory=directory,
        wheel_path=wheel_path,
        pin=pin,
        pins=pins,
        outside=outside,
        remove=remove,
        filesystem=filesystem,
        wheel=wheel,
    )


@pytest.mark.parametrize("state", ["invalid-version", "pending", "active"])
def test_prune_refuses_unsafe_target_before_pinning_or_deleting(prune_inputs, state):
    case = prune_inputs
    tx = case.transaction
    if state == "pending":
        tx.state.journal = _journal()
    if state == "active":
        tx.state.plist = _PRIOR_PLIST
    before = tx.state.plist, tx.state.journal
    messages = {
        "invalid-version": "Expected an exact version",
        "pending": "Resolve the interrupted",
        "active": "Cannot prune the currently registered",
    }

    with pytest.raises(install.InstallError, match=messages[state]):
        install.prune_version(
            _LEDGER,
            "maybe" if state == "invalid-version" else "7.8.8",
            "a" * 64,
            _SOURCE,
            tx.agent.supervisor,
        )

    case.pin.assert_not_called()
    case.remove.assert_not_called()
    tx.verify.assert_not_called()
    assert (tx.state.plist, tx.state.journal) == before


@pytest.mark.parametrize("dry_run", [True, False], ids=["preview", "apply"])
def test_prune_verifies_recovery_and_only_removes_the_selected_version(
    prune_inputs, dry_run
):
    case = prune_inputs
    tx = case.transaction
    if dry_run:
        tx.state.plist = b""

    result = install.prune_version(
        _LEDGER, "7.8.8", "a" * 64, _SOURCE, tx.agent.supervisor, dry_run=dry_run
    )

    assert (result.status, result.version, result.wheel_sha256) == (
        "planned" if dry_run else "pruned",
        "7.8.8",
        "a" * 64,
    )
    assert result.backup is tx.backup_receipt
    tx.verify.assert_called_once_with(_SOURCE, _LEDGER)
    case.wheel.assert_called_once_with(case.wheel_path, "a" * 64, private=True)
    case.outside.assert_any_call(case.pins[case.directory], _SOURCE)
    case.outside.assert_any_call(case.pins[case.directory], case.wheel_path, file=True)
    if dry_run:
        case.remove.assert_not_called()
        case.filesystem.sync.assert_not_called()
    else:
        parent = case.pins[case.directory.parent]
        assert case.filesystem.mock_calls == [
            call.remove_tree_at(
                parent.fd, case.directory.name, case.pins[case.directory].fd
            ),
            call.sync(parent.fd),
        ]


@pytest.mark.parametrize("lost", ["operation-lease", "backup-pin", "running-job"])
def test_prune_refuses_when_current_custody_cannot_be_verified(prune_inputs, lost):
    case = prune_inputs
    tx = case.transaction
    loss = install.LedgerError("prune custody lost")

    def refuse_after_verification():
        tx.verify.assert_called_once_with(_SOURCE, _LEDGER)
        assert case.wheel.call_count == 1
        raise loss

    if lost == "operation-lease":
        tx.guard.check.side_effect = refuse_after_verification
    elif lost == "backup-pin":
        case.pins[_SOURCE].check.side_effect = refuse_after_verification
    else:
        tx.inspect.side_effect = loss

    with pytest.raises(install.LedgerError, match="prune custody lost"):
        install.prune_version(_LEDGER, "7.8.8", "a" * 64, _SOURCE, tx.agent.supervisor)

    if lost == "running-job":
        tx.inspect.assert_called_once_with(tx.agent, _NEW_PLIST)
        case.pin.assert_not_called()
    case.remove.assert_not_called()
    case.filesystem.sync.assert_not_called()
    assert (tx.state.plist, tx.state.journal) == (_NEW_PLIST, None)


@pytest.mark.parametrize("changed", ["backup", "wheel"])
def test_prune_refuses_when_recovery_material_moves_inside_selected_version(
    prune_inputs, changed
):
    case = prune_inputs
    tx = case.transaction
    vulnerable_path = _SOURCE if changed == "backup" else case.wheel_path
    relocated = set()

    def read_retained_wheel(*args, **kwargs):
        selected = case.pins[case.directory]
        assert case.outside.call_args_list == [
            call(selected, _SOURCE),
            call(selected, case.wheel_path, file=True),
        ]
        relocated.add(vulnerable_path)
        return retained

    def require_outside(selected, path, *, file=False):
        assert selected is case.pins[case.directory]
        assert file == (path == case.wheel_path)
        if path in relocated:
            raise BackupError("Recovery material overlaps a replaceable directory")

    retained = case.wheel.return_value
    case.wheel.side_effect = read_retained_wheel
    case.outside.side_effect = require_outside

    with pytest.raises(BackupError, match="Recovery material overlaps"):
        install.prune_version(_LEDGER, "7.8.8", "a" * 64, _SOURCE, tx.agent.supervisor)

    tx.verify.assert_called_once_with(_SOURCE, _LEDGER)
    case.remove.assert_not_called()
    case.filesystem.sync.assert_not_called()
    assert (tx.state.plist, tx.state.journal) == (_NEW_PLIST, None)


def test_lifecycle_holds_the_service_lock_inside_parent_pin(monkeypatch):
    agent = install._Agent(_LEDGER, SimpleNamespace())
    lock = Path("/fixture/locks/ledger.lock")
    log = []

    @contextmanager
    def hold(name):
        log.append(("enter", name))
        yield name
        log.append(("exit", name))

    monkeypatch.setattr(install, "_guard_path", Mock(return_value=lock))
    pin = Mock(side_effect=lambda _: hold("parent"))
    lease = Mock(side_effect=lambda *args, **kwargs: hold("service lease"))
    monkeypatch.setattr(install, "_pin_directory", pin)
    monkeypatch.setattr(install, "_lease", lease)

    with install._lifecycle(agent) as (directory, guard):
        assert (directory, guard) == ("parent", "service lease")
        log.append(("body",))

    install._guard_path.assert_called_once_with(_ROOT, _PROJECT)
    pin.assert_called_once_with(lock.parent)
    lease.assert_called_once_with(
        Path("/fixture/locks/ledger.service.lock"), create=True
    )
    assert log == [
        ("enter", "parent"),
        ("enter", "service lease"),
        ("body",),
        ("exit", "service lease"),
        ("exit", "parent"),
    ]


@pytest.fixture
def writer_boundary(monkeypatch):
    guard, lease, project, operation = (SimpleNamespace(check=Mock()) for _ in range(4))
    requires_stopped = create_autospec(install._Agent.require_stopped)
    acquire = Mock(return_value=nullcontext(guard))
    local = Mock(return_value=nullcontext(lease))
    pin = Mock(return_value=nullcontext(project))
    ledger_open = Mock(return_value=_LEDGER)
    clock = SimpleNamespace(monotonic=Mock(return_value=8), sleep=Mock())
    for name, substitute in {
        "project_guard": acquire,
        "_lease": local,
        "_pin_directory": pin,
        "time": clock,
    }.items():
        monkeypatch.setattr(install, name, substitute)
    monkeypatch.setattr(install._Agent, "require_stopped", requires_stopped)
    monkeypatch.setattr(Ledger, "open", ledger_open)
    return SimpleNamespace(
        owner=install._Agent(_LEDGER, SimpleNamespace()),
        operation=operation,
        pins=(guard, lease, project, operation),
        requires_stopped=requires_stopped,
        acquire=acquire,
        local=local,
        pin=pin,
        ledger_open=ledger_open,
        clock=clock,
    )


def test_writer_retries_busy_guard_and_rechecks_custody_around_body(writer_boundary):
    case = writer_boundary
    case.acquire.side_effect = [WriterActive("busy"), nullcontext(case.pins[0])]

    with install._stopped_writer(case.owner, case.operation, disabled=False):
        assert all(pin.check.call_count == 1 for pin in case.pins)

    case.clock.sleep.assert_called_once_with(0.1)
    assert (
        case.requires_stopped.call_args_list == [call(case.owner, disabled=False)] * 3
    )
    case.local.assert_called_once_with(_LEDGER.lock_path)
    case.pin.assert_called_once_with(_ROOT)
    case.ledger_open.assert_called_once_with(_ROOT, _PROJECT)
    assert all(pin.check.call_count == 2 for pin in case.pins)


@pytest.mark.parametrize("expire", [False, True], ids=["retries", "deadline"])
def test_writer_releases_project_guard_when_local_lease_is_busy(
    writer_boundary, expire
):
    case = writer_boundary
    held = []
    busy = WriterActive("local lease held")

    @contextmanager
    def acquire_guard(*args):
        assert not held, "previous project guard must be released before retry"
        held.append(case.pins[0])
        try:
            yield case.pins[0]
        finally:
            held.pop()

    def acquire_local(path):
        assert path == _LEDGER.lock_path and held == [case.pins[0]]
        if case.local.call_count == 1:
            raise busy
        return nullcontext(case.pins[1])

    def sleep(delay):
        assert delay == 0.1 and not held

    case.acquire.side_effect = acquire_guard
    case.local.side_effect = acquire_local
    case.clock.sleep.side_effect = sleep
    if expire:
        case.clock.monotonic.side_effect = [0, 10]
        with (
            pytest.raises(WriterActive) as refusal,
            install._stopped_writer(case.owner, case.operation),
        ):
            pytest.fail("expired writer wait entered the body")
        assert refusal.value is busy
        case.clock.sleep.assert_not_called()
        case.pin.assert_not_called()
    else:
        with install._stopped_writer(case.owner, case.operation):
            assert held == [case.pins[0]]
        case.clock.sleep.assert_called_once_with(0.1)
        assert case.local.call_count == 2
    assert not held


def test_writer_refuses_changed_identity_before_body(writer_boundary):
    case = writer_boundary
    case.ledger_open.return_value = replace(
        _LEDGER, identity=LedgerIdentity(_PROJECT, "f" * 64)
    )

    with (
        pytest.raises(install.InstallError, match="Project identity changed"),
        install._stopped_writer(case.owner, case.operation),
    ):
        pytest.fail("changed project identity reached the writer body")

    assert all(pin.check.call_count == 1 for pin in case.pins)


def test_runtime_lookup_refuses_different_executable_for_same_owned_version(
    monkeypatch,
):
    agent = install._Agent(_LEDGER, SimpleNamespace())
    other_environment = (
        _NEW.executable.parents[2] / ("venv-" + "9" * 32) / "bin" / "aitm-usage"
    )
    read = Mock(return_value=replace(_NEW, executable=other_environment))
    monkeypatch.setattr(install, "_read_runtime", read)

    with pytest.raises(install.InstallError, match="Plist executable disagrees"):
        install._runtime_for(agent, _NEW.executable)

    read.assert_called_once_with(_LEDGER, _NEW.executable.parents[2])

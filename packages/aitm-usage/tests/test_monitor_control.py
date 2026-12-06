import errno
import json
import os
import stat
import sys
from concurrent.futures import ThreadPoolExecutor
from contextlib import nullcontext
from dataclasses import replace
from io import BytesIO
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock
from uuid import UUID

import pytest
from monitor_inbox_cases import MonitorInboxFiles

from aitm_usage import cli, ledger, monitor_control, monitor_registry
from aitm_usage.monitor_registry import (
    CaptureChange,
    ControlCommand,
    ControlReceipt,
    ControlStatus,
    RegisteredProject,
    Registry,
    RegistryView,
    _PhysicalDirectory,
    _ServiceEvidence,
)

PROJECT = UUID("1a65f88f-3825-4a7b-9689-c7fbd9eaf36d")
SOURCE = UUID("bc6bb0a1-f29d-4ca6-9cf1-65b4b645d318")
REQUEST = UUID("c586044a-d0b0-4200-a226-c129344af29f")


def _run(monkeypatch, *args):
    monkeypatch.setattr(sys, "argv", ["aitm-usage", "monitor", *args, "--json"])
    return cli.main()


def _capture(action):
    return ("capture", action, "--project", str(PROJECT), "--source", str(SOURCE))


def _status(monkeypatch):
    return _run(monkeypatch, "command", "status", "--id", str(REQUEST))


def test_monitor_cli_queues_capture_exactly_once_and_status_reads_it(
    inbox_policy, monkeypatch, capsys
):
    args = (*_capture("enable"), "--request-id", str(REQUEST))
    assert _run(monkeypatch, *args) == 0
    queued = {"command_id": str(REQUEST), "status": "queued"}
    assert json.loads(capsys.readouterr().out) == queued
    assert _run(monkeypatch, *args) == 0
    assert json.loads(capsys.readouterr().out) == queued
    assert _status(monkeypatch) == 0
    assert json.loads(capsys.readouterr().out) == queued
    assert len(inbox_policy.inbox_files) == 1
    assert _run(monkeypatch, *_capture("disable"), "--request-id", str(REQUEST)) == 1
    assert json.loads(capsys.readouterr().out) == {
        "command_id": str(REQUEST),
        "status": "command-conflict",
    }


@pytest.fixture
def monitor(tmp_path, monkeypatch):
    root = tmp_path / "monitor"
    monkeypatch.setattr(monitor_registry, "default_monitor_root", lambda: root)
    return monitor_control.ControlInbox(root)


@pytest.fixture
def inbox_policy(monkeypatch):
    state = MonitorInboxFiles(monkeypatch, PROJECT)
    monkeypatch.setattr(monitor_registry, "default_monitor_root", lambda: state.root)
    return state


def test_command_status_missing_root_is_unavailable_and_does_not_create_it(
    monkeypatch, capsys
):
    root = Path("/fixture/missing-monitor")
    exists = Mock(return_value=False)
    validate = Mock(return_value=())
    pin = Mock(side_effect=AssertionError("status opened a missing monitor"))
    create = Mock(side_effect=AssertionError("status created a missing monitor"))
    monkeypatch.setattr(monitor_registry, "default_monitor_root", lambda: root)
    monkeypatch.setattr(monitor_control, "_path_exists", exists)
    monkeypatch.setattr(monitor_control, "_validated_path", validate)
    monkeypatch.setattr(monitor_control, "_pin_directory", pin)
    monkeypatch.setattr(monitor_control, "_ensure_private_directory", create)
    assert _status(monkeypatch) == 1
    assert json.loads(capsys.readouterr().out) == {
        "command_id": str(REQUEST),
        "status": "unavailable",
    }
    exists.assert_called_once_with(root)
    validate.assert_called_once_with(root, directory=True, allow_missing=True)
    pin.assert_not_called()
    create.assert_not_called()


def test_exact_enqueues_from_concurrent_producers_converge(inbox_policy):
    monitor = inbox_policy.inbox
    command = ControlCommand(REQUEST, CaptureChange(PROJECT, SOURCE, True))
    receipt = monitor.enqueue(command)
    publication = dict(inbox_policy.inbox_files)
    assert [monitor.enqueue(command) for _ in range(7)] == [receipt] * 7
    assert receipt.status.value == "queued"
    assert len(publication) == 1 and inbox_policy.inbox_files == publication
    with monitor.publication() as locked:
        assert list(monitor.iter_pending(locked)) == [command]


def test_owner_document_enforces_read_limit_through_selected_filesystem(monkeypatch):
    path = Path("/fixture/private-config.json")
    maximum = monitor_control.MAX_COMMAND_BYTES
    stream = Mock(wraps=BytesIO(b" " * (maximum + 1)))
    filesystem = Mock()
    filesystem.open_read_path.return_value = 7
    filesystem.reader.return_value = nullcontext(stream)
    validate = Mock(return_value=((1, 2),))
    pin = Mock()
    pinned = Mock(return_value=pin)
    monkeypatch.setattr(monitor_control, "_filesystem", filesystem)
    monkeypatch.setattr(monitor_control, "_validated_path", validate)
    monkeypatch.setattr(monitor_control, "_PinnedPath", pinned)
    with pytest.raises(
        ValueError, match="Monitor configuration exceeds its size limit"
    ):
        monitor_control._owner_document(path)

    validate.assert_called_once_with(path, directory=False, filesystem=filesystem)
    filesystem.open_read_path.assert_called_once_with(path)
    filesystem.reader.assert_called_once_with(7)
    pinned.assert_called_once_with(path, 7, False, validate.return_value, filesystem)
    stream.read.assert_called_once_with(maximum + 1)
    assert pin.check.call_count == 2


@pytest.mark.parametrize(
    "unsafe", ["mode", "symlink", "hardlink", "duplicate", "extra"]
)
def test_project_cli_rejects_unsafe_or_untyped_owner_config(
    unsafe, request, monkeypatch, capsys
):
    check_shape = unsafe in {"duplicate", "extra"}
    unsafe_metadata = unsafe in {"mode", "hardlink"}
    observed = check_shape or unsafe_metadata
    tmp_path = Path("/fixture") if observed else request.getfixturevalue("tmp_path")
    config = tmp_path / "private-config.json"
    private_state = str(tmp_path / "secret-state")
    document = {
        "project_id": str(PROJECT),
        "state_dir": private_state,
        "display_name": "owner",
    }
    raw = json.dumps(document)
    if unsafe == "duplicate":
        raw = raw[:-1] + ', "display_name": "another"}'
    if unsafe == "extra":
        raw = json.dumps({**document, "unexpected": "private"})
    if observed:
        monitor = Mock()
        pin = Mock()
        filesystem = Mock(wraps=ledger._filesystem)
        filesystem.open_read_path.return_value = 7
        filesystem.reader.side_effect = lambda _: BytesIO(raw.encode())
        monkeypatch.setattr(monitor_control, "_filesystem", filesystem)
        if unsafe_metadata:
            uid = 501
            paths = dict.fromkeys(config.parents, stat.S_IFDIR | 0o700)
            paths[config] = stat.S_IFREG | (0o644 if unsafe == "mode" else 0o600)
            link_count = 2 if unsafe == "hardlink" else 1

            class ObservedConfig(type(Path())):
                def lstat(self):
                    mode = paths[self]
                    links = link_count if self == config else 1
                    return os.stat_result((mode, 1, 1, links, uid, 0, 0, 0, 0, 0))

            def observed_path(path):
                return ObservedConfig(ledger._project_path(path))

            monkeypatch.setattr(monitor_control, "_project_path", observed_path)
            filesystem.effective_uid.return_value = uid
            filesystem.check_acl.return_value = None
        else:
            monkeypatch.setattr(monitor_control, "_project_path", lambda path: path)
            monkeypatch.setattr(
                monitor_control, "_validated_path", lambda path, **_: ()
            )
        monkeypatch.setattr(monitor_control, "_PinnedPath", lambda *args: pin)
        monkeypatch.setattr(monitor_control, "ControlInbox", monitor)
        monkeypatch.setattr(cli, "version", lambda _: "1.2.3")
    else:
        monitor = request.getfixturevalue("monitor")
        config.write_text(raw)
        config.chmod(0o600)
        target = config
        config = tmp_path / "alias.json"
        config.symlink_to(target)

    assert _run(monkeypatch, "project", "register", "--config", str(config)) == 1
    output = capsys.readouterr()
    assert json.loads(output.out)["status"] == "invalid-config"
    assert str(config) not in output.out + output.err
    assert private_state not in output.out + output.err
    if check_shape:
        filesystem.open_read_path.assert_called_once_with(config)
        assert pin.check.call_count == 2
        monitor.assert_not_called()
    elif unsafe_metadata:
        filesystem.open_read_path.assert_not_called()
        monitor.assert_not_called()
    else:
        assert not monitor.root.exists()
        hardlink = tmp_path / "hardlink.json"
        hardlink.hardlink_to(target)
        assert _run(monkeypatch, "project", "register", "--config", str(hardlink)) == 1
        physical = capsys.readouterr()
        assert json.loads(physical.out)["status"] == "invalid-config"
        assert str(hardlink) not in physical.out + physical.err
        assert not monitor.root.exists()
        assert target.read_text() == raw


@pytest.mark.parametrize(
    "args",
    [("capture", "disable"), ("project", "anchor", "add")],
)
def test_legacy_global_state_and_monitor_project_flags_cannot_mix(
    args, monkeypatch, capsys
):
    root = Path("/fixture")
    inbox = Mock(side_effect=AssertionError("invalid CLI reached the monitor inbox"))
    monkeypatch.setattr(monitor_control, "ControlInbox", inbox)
    inputs = (
        ("--source", str(SOURCE))
        if args[0] == "capture"
        else ("--config", str(root / "config.json"))
    )
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "aitm-usage",
            "--project",
            str(root / "legacy"),
            "monitor",
            *args,
            "--project",
            str(PROJECT),
            *inputs,
        ],
    )
    with pytest.raises(SystemExit) as rejected:
        cli.main()
    assert rejected.value.code == 2
    assert "cannot combine" in capsys.readouterr().err
    inbox.assert_not_called()


def test_pending_commands_keep_enqueue_order_when_request_ids_sort_backwards(
    inbox_policy,
):
    monitor = inbox_policy.inbox
    enable = ControlCommand(
        UUID("ffffffff-ffff-4fff-8fff-ffffffffffff"),
        CaptureChange(PROJECT, SOURCE, True),
    )
    disable = ControlCommand(
        UUID("00000000-0000-4000-8000-000000000001"),
        CaptureChange(PROJECT, SOURCE, False),
    )
    monitor.enqueue(enable)
    monitor.enqueue(disable)

    with monitor.publication() as locked:
        assert list(monitor.iter_pending(locked)) == [enable, disable]


@pytest.fixture
def registration_policy(monkeypatch):
    root = Path("/fixture/monitor")
    project = Path("/fixture/private-project-state")
    config = Path("/fixture/private-owner-declaration.json")
    evidence = _ServiceEvidence(b"r" * 32)
    identity = _PhysicalDirectory(str(project), (1, 50))
    initial = RegistryView(
        projects=(
            RegisteredProject(PROJECT, identity, "Private project", None, (), None),
        ),
        source_key_id=evidence.key_id,
    )
    writer = Registry(root, Mock())
    monkeypatch.setattr(writer, "source_evidence", lambda: evidence)
    state = MonitorInboxFiles(monkeypatch, PROJECT, writer=writer, initial_view=initial)
    writer._save(replace(initial, projects=()))
    state.ensure(project / ledger.STORE_NAME)
    monkeypatch.setattr(monitor_registry, "default_monitor_root", lambda: root)
    monkeypatch.setattr(cli, "version", lambda _: "1.2.3")
    owner = {
        "project_id": str(PROJECT),
        "state_dir": str(project),
        "display_name": "Private project",
    }
    monkeypatch.setattr(monitor_control, "_owner_document", {config: owner}.__getitem__)

    def directory(path, *, private):
        assert private
        if path != str(project):
            raise FileNotFoundError(path)
        return identity

    monkeypatch.setattr(monitor_registry, "_directory", directory)
    return state, config, owner


def test_normal_cli_reports_durable_application_and_retries_after_cleanup(
    registration_policy, monkeypatch, capsys
):
    state, config, _ = registration_policy
    writer, monitor = state.writer, state.inbox
    args = (
        "project",
        "register",
        "--config",
        str(config),
        "--request-id",
        str(REQUEST),
    )
    assert _run(monkeypatch, *args) == 0
    assert json.loads(capsys.readouterr().out)["status"] == "queued"
    writer.apply_pending(monitor, writer.lease, None)
    assert _status(monkeypatch) == 0

    applied = {"command_id": str(REQUEST), "status": "applied"}
    assert json.loads(capsys.readouterr().out) == applied
    assert not state.inbox_files
    assert _run(monkeypatch, *args) == 0
    assert json.loads(capsys.readouterr().out) == applied
    assert not state.inbox_files
    assert _run(monkeypatch, *_capture("disable"), "--request-id", str(REQUEST)) == 1
    assert json.loads(capsys.readouterr().out)["status"] == "command-conflict"


def test_status_rereads_durable_receipt_when_queue_is_retired_mid_lookup(
    inbox_policy, monkeypatch, capsys
):
    command = ControlCommand(REQUEST, CaptureChange(PROJECT, SOURCE, True))
    inbox_policy.inbox.enqueue(command)
    receipt = ControlReceipt(REQUEST, ControlStatus.APPLIED, command.payload_digest)
    command_status = Mock(return_value=None)
    monkeypatch.setattr(Registry, "command_status", command_status)

    def read_after_retirement(directory, name):
        assert directory.path == inbox_policy.root / "inbox"
        del inbox_policy.inbox_files[name]
        command_status.return_value = receipt
        # Model the reader's open descriptor surviving an unlink between
        # open() and stat() on the queued name.
        raise FileNotFoundError

    monkeypatch.setattr(monitor_control, "_read_private", read_after_retirement)
    assert _status(monkeypatch) == 0
    assert json.loads(capsys.readouterr().out) == {
        "command_id": str(REQUEST),
        "status": "applied",
    }
    assert command_status.call_count == 2


def test_capture_without_request_id_returns_a_stable_retry_key(
    inbox_policy, monkeypatch, capsys
):
    monkeypatch.setattr(monitor_control, "uuid4", lambda: REQUEST)
    assert _run(monkeypatch, *_capture("disable")) == 0
    original = json.loads(capsys.readouterr().out)
    chosen = UUID(original["command_id"])
    assert chosen == REQUEST and chosen.version == 4
    assert _run(monkeypatch, *_capture("disable"), "--request-id", str(chosen)) == 0
    assert json.loads(capsys.readouterr().out) == original
    assert len(inbox_policy.inbox_files) == 1


def test_source_and_anchor_cli_queue_typed_owner_declarations(
    inbox_policy, monkeypatch, capsys
):
    from aitm_usage.monitor_registry import AnchorRequest, SourceApprovalRequest

    monitor = inbox_policy.inbox
    source_root = "/fixture/private-source-root"
    anchor_path = "/fixture/private-anchor"
    approval, anchor = Path("/fixture/source.json"), Path("/fixture/anchor.json")
    documents = {
        approval: {
            "source_id": str(SOURCE),
            "provider": "codex",
            "surface": "codex-desktop-macos",
            "platform": "darwin",
            "architecture": "arm64",
            "client_version": "1.2.3",
            "format_version": 1,
            "root": source_root,
        },
        anchor: {"anchor": anchor_path},
    }
    monkeypatch.setattr(monitor_control, "_owner_document", documents.__getitem__)
    ids = iter((REQUEST, SOURCE))
    monkeypatch.setattr(monitor_control, "uuid4", lambda: next(ids))
    assert _run(monkeypatch, "source", "approve", "--config", str(approval)) == 0
    approval_output = capsys.readouterr().out
    assert (
        _run(
            monkeypatch,
            "project",
            "anchor",
            "add",
            "--project",
            str(PROJECT),
            "--config",
            str(anchor),
        )
        == 0
    )
    anchor_output = capsys.readouterr().out

    with monitor.publication() as locked:
        commands = list(monitor.iter_pending(locked))
    assert commands == [
        ControlCommand(
            UUID(json.loads(approval_output)["command_id"]),
            SourceApprovalRequest(
                SOURCE,
                "codex",
                "codex-desktop-macos",
                "darwin",
                "arm64",
                "1.2.3",
                1,
                source_root,
            ),
        ),
        ControlCommand(
            UUID(json.loads(anchor_output)["command_id"]),
            AnchorRequest(PROJECT, anchor_path),
        ),
    ]
    assert source_root not in approval_output
    assert anchor_path not in anchor_output


def test_enqueues_and_reads_while_coordinator_is_held(monitor):
    command = ControlCommand(REQUEST, CaptureChange(PROJECT, SOURCE, True))
    registry = Registry(monitor.root)
    with ThreadPoolExecutor(max_workers=4) as worker, registry.writer():
        submissions = [worker.submit(monitor.enqueue, command) for _ in range(8)]
        queued = submissions[0].result(timeout=3)
        assert queued.status.value == "queued"
        assert [future.result(timeout=3) for future in submissions] == [queued] * 8
        assert worker.submit(monitor.status, REQUEST).result(timeout=3) == queued
        with monitor.publication() as locked:
            assert list(monitor.iter_pending(locked)) == [command]


def test_duplicate_order_prevents_drain(inbox_policy):
    from aitm_usage.ledger import LedgerError

    monitor = inbox_policy.inbox
    enable = ControlCommand(REQUEST, CaptureChange(PROJECT, SOURCE, True))
    disable = ControlCommand(SOURCE, CaptureChange(PROJECT, SOURCE, False))
    monitor.enqueue(enable)
    monitor.enqueue(disable)
    entry = f"{SOURCE}.json"
    pending = json.loads(inbox_policy.inbox_files[entry])
    pending["order"] = 1
    inbox_policy.inbox_files[entry] = json.dumps(
        pending, sort_keys=True, separators=(",", ":")
    ).encode()

    with monitor.publication() as locked:
        with pytest.raises(LedgerError, match="Duplicate monitor publication order"):
            next(monitor.iter_pending(locked))
    assert len(inbox_policy.inbox_files) == 2


def test_retirement_refuses_changed_publication_bytes(inbox_policy):
    from aitm_usage.ledger import ConflictError

    monitor = inbox_policy.inbox
    command = ControlCommand(REQUEST, CaptureChange(PROJECT, SOURCE, True))
    monitor.enqueue(command)
    entry = f"{REQUEST}.json"
    with monitor.publication() as locked:
        (pending,) = monitor.iter_pending(locked)
        replacement = json.loads(inbox_policy.inbox_files[entry])
        replacement["order"] = 2
        changed = json.dumps(
            replacement, sort_keys=True, separators=(",", ":")
        ).encode()
        inbox_policy.inbox_files[entry] = changed
        with pytest.raises(ConflictError):
            monitor.discard(locked, pending)
    assert inbox_policy.inbox_files[entry] == changed


def test_status_fails_closed_when_queued_file_is_substituted(inbox_policy, monkeypatch):
    from aitm_usage import host_fs, scopes
    from aitm_usage.ledger import LedgerError

    monitor = inbox_policy.inbox
    command = ControlCommand(REQUEST, CaptureChange(PROJECT, SOURCE, True))
    queued = monitor.enqueue(command)
    name = f"{REQUEST}.json"
    original = inbox_policy.inbox_files[name]
    directory = monitor.root / monitor_control.INBOX_NAME
    descriptor = inbox_policy.identity(str(directory)).identity[-1]
    info = os.stat_result((stat.S_IFREG | 0o600, 2, 1, 1, os.geteuid(), 0, 0, 0, 0, 0))
    open_file = Mock(return_value=7)
    open_stream = Mock(return_value=BytesIO(original))
    read_name = Mock(return_value=info)
    monkeypatch.setattr(scopes, "_check_acl", Mock())
    monkeypatch.setattr(
        host_fs,
        "os",
        SimpleNamespace(
            **(
                vars(os)
                | dict(
                    open=open_file,
                    fdopen=open_stream,
                    fstat=Mock(return_value=info),
                    stat=read_name,
                )
            )
        ),
    )
    monkeypatch.setattr(monitor_control, "_read_private", scopes._read_private)
    flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK
    assert monitor.status(REQUEST) == queued
    open_file.assert_called_once_with(name, flags, dir_fd=descriptor)
    read_name.assert_called_once_with(name, dir_fd=descriptor, follow_symlinks=False)

    open_file.reset_mock()
    open_file.side_effect = OSError(errno.ELOOP, "observed substituted link")
    with pytest.raises(LedgerError, match="Private monitor publication is unavailable"):
        monitor.status(REQUEST)
    open_file.assert_called_once_with(name, flags, dir_fd=descriptor)
    open_stream.assert_called_once_with(7, "rb")
    assert inbox_policy.inbox_files == {name: original}


def test_rejected_command_status_contains_no_owner_paths(
    registration_policy, monkeypatch, capsys
):
    state, config, owner = registration_policy
    owner["state_dir"] = "/fixture/missing-private-project-state"
    args = (
        "project",
        "register",
        "--config",
        str(config),
        "--request-id",
        str(REQUEST),
    )
    assert _run(monkeypatch, *args) == 0
    assert json.loads(capsys.readouterr().out)["status"] == "queued"
    writer = state.writer
    writer.apply_pending(state.inbox, writer.lease, None)

    assert _status(monkeypatch) == 0
    output = capsys.readouterr()
    assert json.loads(output.out) == {
        "command_id": str(REQUEST),
        "status": "rejected",
    }
    assert str(config) not in output.out + output.err
    assert owner["state_dir"] not in output.out + output.err


def test_restart_retires_exact_queue_entry_after_durable_commit(
    registration_policy, monkeypatch, capsys
):
    state, config, _ = registration_policy
    monitor = state.inbox
    registry = Registry(monitor.root)

    def open_lease(path, *, create):
        assert path == monitor.root / monitor_registry._COORDINATOR_FILE and create
        return nullcontext(Mock())

    monkeypatch.setattr(monitor_registry, "_ensure_private_directory", state.ensure)
    monkeypatch.setattr(monitor_registry, "_lease", open_lease)
    args = (
        "project",
        "register",
        "--config",
        str(config),
        "--request-id",
        str(REQUEST),
    )
    assert _run(monkeypatch, *args) == 0
    capsys.readouterr()

    def interrupted_retirement(*args):
        raise RuntimeError("simulated exit after registry commit")

    with monkeypatch.context() as failed_process:
        failed_process.setattr(monitor, "discard", interrupted_retirement)
        with registry.writer() as writer:
            with pytest.raises(RuntimeError, match="simulated exit"):
                writer.apply_pending(monitor, writer.lease, None)

    name = f"{REQUEST}.json"
    queued = state.inbox_files[name]
    assert _status(monkeypatch) == 0
    assert json.loads(capsys.readouterr().out)["status"] == "applied"
    assert _run(monkeypatch, *args) == 0
    assert json.loads(capsys.readouterr().out)["status"] == "applied"
    assert state.inbox_files[name] == queued

    recovered = Registry(monitor.root)
    recorded = recovered.view()
    assert [project.project_id for project in recorded.projects] == [PROJECT]
    assert [receipt.command_id for receipt in recorded.receipts] == [REQUEST]
    with recovered.writer() as writer:
        assert writer.apply_pending(monitor, writer.lease, None) == ()
    assert recovered.view() == recorded
    assert not state.inbox_files


def test_exact_retry_resyncs_a_publication_after_directory_sync_fails(
    inbox_policy, monkeypatch
):
    state = inbox_policy
    monitor = state.inbox
    command = ControlCommand(REQUEST, CaptureChange(PROJECT, SOURCE, True))
    name = f"{REQUEST}.json"
    queue_syncs = 0

    def interrupted_once(fd):
        nonlocal queue_syncs
        assert state.descriptors[fd] == monitor.root / monitor_control.INBOX_NAME
        assert name in state.inbox_files
        queue_syncs += 1
        if queue_syncs == 1:
            raise OSError("simulated directory sync failure")

    def publish_then_sync(directory, name, data, **options):
        published = state.publish(directory, name, data, **options)
        if published:
            state.filesystem.sync(directory.fd)
        return published

    monkeypatch.setattr(monitor_control, "_publish", publish_then_sync)
    monkeypatch.setattr(state.filesystem, "sync", interrupted_once)
    with pytest.raises(ledger.LedgerError):
        monitor.enqueue(command)
    queued = state.inbox_files[name]
    assert monitor.enqueue(command).status.value == "queued"
    assert state.inbox_files == {name: queued}
    assert queue_syncs == 2


@pytest.mark.parametrize(
    "shape", ["undecodable", "noncanonical", "wrong-identity", "disappeared"]
)
def test_monitor_queue_holds_corrupt_or_disappearing_publication(
    inbox_policy, monkeypatch, shape
):
    monitor = inbox_policy.inbox
    command = ControlCommand(REQUEST, CaptureChange(PROJECT, SOURCE, True))
    monitor.enqueue(command)
    name = f"{REQUEST}.json"
    if shape == "undecodable":
        inbox_policy.inbox_files[name] = b"invalid"
    elif shape == "noncanonical":
        inbox_policy.inbox_files[name] += b"\n"
    elif shape == "wrong-identity":
        inbox_policy.inbox_files[f"{SOURCE}.json"] = inbox_policy.inbox_files.pop(name)
    else:
        monkeypatch.setattr(monitor_control, "_read_private", lambda *_: None)
    snapshot = inbox_policy.inbox_files.copy()
    with monitor.publication() as locked:
        with pytest.raises(ledger.LedgerError, match="publication"):
            list(monitor.iter_pending(locked))
    assert inbox_policy.inbox_files == snapshot


def test_monitor_queue_ignores_staging_names_and_refuses_other_inbox_pin(inbox_policy):
    monitor = inbox_policy.inbox
    with monitor.publication():
        inbox_policy.inbox_files.update(
            {".publishing-scratch.json": b"pending", "notes": b"other"}
        )
    command = ControlCommand(REQUEST, CaptureChange(PROJECT, SOURCE, True))
    monitor.enqueue(command)
    with monitor.publication() as locked:
        assert list(monitor.iter_pending(locked)) == [command]
        unrelated = SimpleNamespace(path=monitor.root / "other", check=Mock())
        with pytest.raises(ledger.LedgerError, match="inbox does not match"):
            list(monitor.iter_pending(monitor_control._LockedInbox(unrelated)))
        unrelated.check.assert_not_called()


@pytest.mark.parametrize("publication", ["duplicates", "missing", "oversize"])
def test_monitor_queue_requires_verified_bytes_when_publication_collides(
    inbox_policy, monkeypatch, publication
):
    monitor = inbox_policy.inbox
    command = ControlCommand(REQUEST, CaptureChange(PROJECT, SOURCE, True))
    if publication == "oversize":
        raw = monitor_control._command_bytes(command)
        monkeypatch.setattr(monitor_control, "MAX_COMMAND_BYTES", len(raw))
        with pytest.raises(ValueError, match="publication exceeds"):
            monitor.enqueue(command)
        assert inbox_policy.inbox_files == {}
        monkeypatch.setattr(monitor_control, "MAX_COMMAND_BYTES", len(raw) - 1)
        with pytest.raises(ValueError, match="command exceeds"):
            monitor.enqueue(command)
        return

    def collision(directory, name, raw, **options):
        if publication == "duplicates":
            assert inbox_policy.publish(directory, name, raw, **options)
        return False

    monkeypatch.setattr(monitor_control, "_publish", collision)
    if publication == "duplicates":
        queued = monitor.enqueue(command)
        assert queued.status is ControlStatus.QUEUED
        assert monitor.status(REQUEST) == queued
    else:
        with pytest.raises(ledger.ConflictError, match="publication changed"):
            monitor.enqueue(command)
        assert inbox_policy.inbox_files == {}


def test_monitor_queue_unsafe_inputs_are_refused_before_effects(
    inbox_policy, monkeypatch
):
    monitor = inbox_policy.inbox
    with pytest.raises(ValueError, match="command UUID"):
        monitor.status(str(REQUEST))
    with pytest.raises(ValueError, match="control command"):
        monitor.enqueue(object())
    with pytest.raises(ledger.LedgerError, match="proposal retirement"):
        monitor.discard(object(), object())
    command = ControlCommand(REQUEST, CaptureChange(PROJECT, SOURCE, True))
    monkeypatch.setattr(monitor_control, "_decode", Mock(return_value=None))
    with pytest.raises(ValueError, match="Invalid monitor command"):
        monitor.enqueue(command)
    assert monitor.root / monitor_control.INBOX_NAME not in inbox_policy.files


def test_scope_reader_refuses_unbound_inbox_or_unknown_grant(inbox_policy, monkeypatch):
    monitor = inbox_policy.inbox
    wrong = SimpleNamespace(root=monitor.root / "other", lease=Mock())
    with pytest.raises(ledger.LedgerError, match="matching monitor inbox"):
        monitor_control.ScopeInboxReader(wrong, monitor)
    reader = monitor_control.ScopeInboxReader(
        SimpleNamespace(root=monitor.root, lease=Mock()), monitor
    )
    monkeypatch.setattr(monitor_control, "stored_grant", Mock(return_value=None))
    with pytest.raises(ledger.LedgerError, match="producer grant is unavailable"):
        reader.withdraw(REQUEST)
    with pytest.raises(ledger.LedgerError, match="reader proof is unavailable"):
        reader.advertise(object())


@pytest.mark.parametrize(
    ("error", "status"),
    [
        (ValueError("fixture private bytes"), "invalid-config"),
        (ledger.LedgerError("fixture private path"), "state-invalid"),
    ],
)
def test_cli_sanitizes_enqueue_errors(monkeypatch, capsys, error, status):
    enqueue = Mock(side_effect=error)
    inbox = SimpleNamespace(enqueue=enqueue)
    monkeypatch.setattr(monitor_control, "ControlInbox", Mock(return_value=inbox))
    monkeypatch.setattr(
        monitor_registry, "default_monitor_root", lambda: Path("/fixture")
    )
    assert _run(monkeypatch, *_capture("enable"), "--request-id", str(REQUEST)) == 1
    assert json.loads(capsys.readouterr().out) == {
        "command_id": str(REQUEST),
        "status": status,
    }
    (command,) = enqueue.call_args.args
    assert command.command_id == REQUEST


def test_cli_reports_pending_reasons_but_sanitizes_status_and_park_errors(
    monkeypatch, capsys
):
    reason = "fixture-pending"
    receipt = SimpleNamespace(status=ControlStatus.QUEUED, reason=reason)
    status = Mock(side_effect=[receipt, ledger.LedgerError("private evidence")])
    monkeypatch.setattr(
        monitor_control, "ControlInbox", lambda _: SimpleNamespace(status=status)
    )
    monkeypatch.setattr(
        monitor_registry, "default_monitor_root", lambda: Path("/fixture")
    )
    assert _status(monkeypatch) == 0
    assert json.loads(capsys.readouterr().out) == {
        "command_id": str(REQUEST),
        "status": "queued",
        "reason": reason,
    }
    assert _status(monkeypatch) == 1
    assert json.loads(capsys.readouterr().out) == {
        "command_id": str(REQUEST),
        "status": "state-invalid",
    }
    args = SimpleNamespace(session_ref="invalid-private-reference", json=False)
    assert monitor_control._park_session(args) == 1
    assert capsys.readouterr().out.strip() == "unavailable"


def test_monitor_owner_config_requires_an_object(monkeypatch):
    filesystem = Mock()
    filesystem.open_read_path.return_value = 7
    filesystem.reader.return_value = nullcontext(BytesIO(b"[]"))
    monkeypatch.setattr(monitor_control, "_filesystem", filesystem)
    monkeypatch.setattr(
        monitor_control, "_validated_path", Mock(return_value=((1, 2),))
    )
    monkeypatch.setattr(monitor_control, "_PinnedPath", Mock())
    with pytest.raises(ValueError, match="private configuration object"):
        monitor_control._owner_document(Path("/fixture/private.json"))

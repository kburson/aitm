import hashlib
import json
import os
import plistlib
import sqlite3
import stat
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor, TimeoutError
from contextlib import closing, contextmanager, nullcontext
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from io import BytesIO
from pathlib import Path
from threading import Event
from types import SimpleNamespace
from unittest.mock import Mock, call
from uuid import UUID
from zipfile import ZipFile

import pytest
from test_ledger import _memory_ledger

import aitm_usage
from aitm_usage import cli, host_fs, install, scopes, service
from aitm_usage import ledger as ledger_module
from aitm_usage.export import export_as_of
from aitm_usage.ledger import KEY_NAME, Ledger, LedgerError, LedgerIdentity
from aitm_usage.pricing import load_rate_card
from aitm_usage.types import (
    CommandAcknowledgment,
    CommandReceipt,
    Diagnostic,
    DiagnosticCode,
    InboxCommand,
    ItemKey,
    ItemKind,
    ItemParent,
    LedgerBatch,
    LedgerView,
    MarkerDisposition,
    Provider,
    Revision,
    SourceAnchorCommand,
    _decode,
    _encode,
)

PROJECT = UUID(int=940)
CUTOFF = "2026-11-09T16:00:00+00:00"


def _lifecycle_cli(root, monkeypatch, capsys):
    def command(*args, expected=0):
        monkeypatch.setattr(
            sys,
            "argv",
            ["aitm-usage", "--project", str(root), *map(str, args), "--json"],
        )
        result = cli.main()
        captured = capsys.readouterr()
        assert result == expected, captured.err
        return json.loads(captured.out)

    return command


@pytest.fixture
def project(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(
        host_fs.private_filesystem,
        "account_control_root",
        lambda _: tmp_path / "control",
    )
    root = tmp_path / "project state"
    sources, checkout = tmp_path / "sources", tmp_path / "checkout"
    sources.mkdir()
    checkout.mkdir()
    config = tmp_path / "config.json"
    config.write_text(
        json.dumps(
            dict(
                project_id=str(PROJECT),
                source_roots=[str(sources)],
                checkout_anchors=[str(checkout)],
                cutoff=CUTOFF,
            )
        )
    )
    registration = service.register_project(root, config)
    ledger = Ledger.open(root, PROJECT)

    class StoppedLaunchControl:
        def __init__(self, _ledger):
            pass

        plist_directory = tmp_path / "LaunchAgents"

        def job(self, label):
            return None

    monkeypatch.setattr(install, "ServiceSupervisor", StoppedLaunchControl)

    return registration, ledger, _lifecycle_cli(root, monkeypatch, capsys)


def _parent(number):
    command_id = UUID(int=number)
    return InboxCommand(
        command_id,
        PROJECT,
        ItemParent(
            command_id,
            PROJECT,
            ItemKey(ItemKind.ISSUE, number),
            ItemKey(ItemKind.ISSUE, 83),
        ),
    )


def _add_anchor(registration, ledger, directory, number, *, drain=True):
    anchor = directory / f"anchor-{number}"
    anchor.mkdir()
    request = directory / f"request-{number}.json"
    request.write_text(
        json.dumps(
            dict(
                command_id=str(UUID(int=number)),
                project_id=str(PROJECT),
                checkout=str(anchor),
            )
        )
    )
    command = service.stage_source_anchor(ledger, request)
    assert scopes.enqueue_command(ledger.root, command) is None
    if drain:
        service.collect_once(registration, ledger)
    return command


def _bundle_bytes(path):
    return {
        entry.relative_to(path): entry.read_bytes()
        for entry in path.rglob("*")
        if entry.is_file()
    }


def test_native_backup_bundle_bytes_and_symlink_refusal(project, tmp_path, monkeypatch):
    from aitm_usage import backup as recovery
    from aitm_usage.backup import BackupError, backup, verify_backup
    from aitm_usage.ledger import DATABASE_NAME, STORE_NAME

    registration, ledger, _ = project
    command = _add_anchor(registration, ledger, tmp_path, 980)
    bundle = tmp_path / "backup"
    native = host_fs.private_filesystem
    directories = {}
    reads = []

    def open_directory(path):
        fd = native.open_directory(path)
        directories[fd] = path
        return fd

    def open_read_at(directory, name):
        reads.append((directories[directory], name))
        return native.open_read_at(directory, name)

    filesystem = Mock(
        wraps=native,
        account_control_root=Mock(return_value=tmp_path / "control"),
        open_directory=open_directory,
        open_read_at=open_read_at,
    )
    with monkeypatch.context() as selected:
        selected.setattr(recovery, "_filesystem", object())
        selected.setattr(ledger_module, "_filesystem", object())
        selected.setattr(scopes, "_filesystem", object())
        receipt = backup(ledger, bundle, filesystem=filesystem)

    staged_reads = {
        name
        for path, name in reads
        if path.name == "snapshot" or path.parent.name == "snapshot"
    }
    assert {
        service.REGISTRATION_NAME,
        f"{command.command_id}.json",
        f"{command.command_id}.2.attested",
    } <= staged_reads
    assert filesystem.account_control_root.called
    manifest = bundle / "manifest.json"
    manifest_bytes = manifest.read_bytes()
    stored = json.loads(manifest_bytes)["files"]
    assert receipt.manifest_sha256 == hashlib.sha256(manifest_bytes).hexdigest()
    for name in (DATABASE_NAME, KEY_NAME):
        relative = f"{STORE_NAME}/{name}"
        path = bundle / relative
        assert stat.S_IMODE(path.stat().st_mode) == 0o600
        assert stored[relative] == hashlib.sha256(path.read_bytes()).hexdigest()
    assert verify_backup(bundle, ledger) == receipt

    occupied = tmp_path / "competing-backup"

    def occupy_before_publish(source_fd, source, target_fd, target):
        if source == "snapshot":
            assert target == occupied.name
            occupied.mkdir(mode=0o700)
            (occupied / "winner").write_bytes(b"competing publisher")
        return native.publish_noreplace(source_fd, source, target_fd, target)

    filesystem = Mock(wraps=native, publish_noreplace=occupy_before_publish)
    with pytest.raises(BackupError, match="^Unable to publish private backup$"):
        backup(ledger, occupied, filesystem=filesystem)
    assert set(occupied.iterdir()) == {occupied / "winner"}
    assert (occupied / "winner").read_bytes() == b"competing publisher"
    assert not list(tmp_path.glob(".usage-backup-*"))

    unrelated = tmp_path / "unrelated-data"
    unrelated.mkdir(mode=0o700)
    (unrelated / "keep").write_bytes(b"unrelated bytes")
    alias = tmp_path / "unrelated-link"
    alias.symlink_to(unrelated, target_is_directory=True)
    parent = native.open_directory(tmp_path)
    staging = native.open_directory(bundle)
    try:
        for entry in (unrelated, alias):
            identity = entry.lstat()
            with pytest.raises(
                host_fs.HostFilesystemError, match="staging directory changed"
            ):
                native._retire_staging_directory(parent, entry.name, staging)
            assert os.path.samestat(identity, entry.lstat())
            assert (unrelated / "keep").read_bytes() == b"unrelated bytes"
    finally:
        native.close(staging)
        native.close(parent)
    assert not list(tmp_path.glob(".retiring-*"))

    scratch = tmp_path / "retired-work"
    scratch.mkdir(mode=0o700)
    (scratch / "owned").mkdir(mode=0o700)
    (scratch / "owned" / "discard").write_bytes(b"owned scratch bytes")
    cleaned = native._clear_staging_contents
    incoming = tmp_path / "incoming"
    incoming.mkdir(mode=0o700)
    (incoming / "keep").write_bytes(b"replacement bytes")
    incoming_identity = incoming.stat()
    staging = native.open_directory(scratch)
    parent = native.open_directory(tmp_path)

    def change_quarantine_entry(descriptor):
        if descriptor == staging:
            (quarantine,) = tmp_path.glob(".retiring-*")
            quarantined = quarantine / "entry"
            quarantined.rename(quarantine / "original")
            incoming.rename(quarantined)
        cleaned(descriptor)

    try:
        with monkeypatch.context() as selected:
            selected.setattr(native, "_clear_staging_contents", change_quarantine_entry)
            with pytest.raises(
                host_fs.HostFilesystemError, match="staging directory changed"
            ):
                native._retire_staging_directory(parent, scratch.name, staging)
    finally:
        native.close(parent)
        native.close(staging)

    (quarantine,) = tmp_path.glob(".retiring-*")
    assert not list((quarantine / "original").iterdir())
    assert os.path.samestat(incoming_identity, (quarantine / "entry").stat())
    assert (quarantine / "entry" / "keep").read_bytes() == b"replacement bytes"

    original = tmp_path / "original-manifest"
    manifest.rename(original)
    manifest.symlink_to(original)
    with pytest.raises(BackupError, match="^Invalid private recovery backup$"):
        verify_backup(bundle, ledger)
    assert manifest.is_symlink()
    assert original.read_bytes() == manifest_bytes


def test_backup_verification_keeps_selected_descriptor_ownership(
    project, tmp_path, monkeypatch
):
    from aitm_usage import backup as recovery

    registration, ledger, _ = project
    _add_anchor(registration, ledger, tmp_path, 979)
    bundle = tmp_path / "backup"
    receipt = recovery.backup(ledger, bundle)

    native = host_fs.private_filesystem
    filesystem = Mock(spec=host_fs.PrivateFilesystem, wraps=native)
    tokens = iter(range(-1, -200, -1))
    handles = {}

    def issue(fd):
        token = next(tokens)
        handles[token] = fd
        return token

    def owned(token):
        assert token in handles, (
            f"descriptor was not opened by the selected adapter: {token}"
        )
        return handles[token]

    def close(token):
        native.close(owned(token))
        del handles[token]

    @contextmanager
    def stream(token, opener):
        try:
            with opener(owned(token)) as file:
                yield file
        finally:
            del handles[token]

    filesystem.open_directory.side_effect = lambda path: issue(
        native.open_directory(path)
    )
    filesystem.close.side_effect = close
    filesystem.open_read_at.side_effect = lambda token, name: issue(
        native.open_read_at(owned(token), name)
    )
    filesystem.create_file.side_effect = lambda path: issue(native.create_file(path))
    filesystem.reader.side_effect = lambda token: stream(token, native.reader)
    filesystem.writer.side_effect = lambda token: stream(token, native.writer)
    filesystem.check_acl.side_effect = lambda target, *, ancestor: native.check_acl(
        owned(target) if isinstance(target, int) else target, ancestor=ancestor
    )
    for name in ("descriptor_info", "entry_info", "list_entries", "sync"):
        operation = getattr(native, name)
        getattr(filesystem, name).side_effect = (
            lambda token, *args, operation=operation: operation(owned(token), *args)
        )

    monkeypatch.setattr(recovery, "_filesystem", filesystem)
    assert recovery.verify_backup(bundle, ledger) == receipt

    opened = {item.args[0] for item in filesystem.open_directory.call_args_list}
    assert opened == {
        bundle,
        bundle / recovery.STORE_NAME,
        bundle / service.ANCHORS_NAME,
    }
    read_names = {item.args[1] for item in filesystem.open_read_at.call_args_list}
    assert read_names == {
        "manifest.json",
        service.REGISTRATION_NAME,
        recovery.DATABASE_NAME,
        KEY_NAME,
        f"{UUID(int=979)}.json",
        f"{UUID(int=979)}.2.attested",
    }
    assert handles == {}


def test_fixed_snapshot_restores_exact_authority_key_and_export(
    project, tmp_path, monkeypatch
):
    from aitm_usage.backup import BackupError, backup, restore
    from aitm_usage.ledger import DATABASE_NAME, STORE_NAME
    from aitm_usage.qualification import _verify_exports

    registration, ledger, command = project
    _add_anchor(registration, ledger, tmp_path, 941)
    sources = registration.source_roots[0]
    fixture = Path(__file__).parent / "fixtures/codex/usage.jsonl"
    (sources / "source.jsonl").write_bytes(
        fixture.read_bytes().replace(
            b"CHECKOUT", os.fsencode(registration.checkout_anchors[0])
        )
        + b'{"unexpected":"private-source-canary-94"}\n'
    )
    service.collect_once(registration, ledger)
    expected_view = ledger.as_of()
    assert expected_view.checkpoints
    key = ledger.key_path.read_bytes()
    pseudonym = ledger.pseudonymize("proof", "restore-pseudonym-canary-94")
    destination = tmp_path / "backup"
    with ledger.writer():
        saved = backup(ledger, destination)
    assert saved.sequence == expected_view.sequence
    assert str(registration.source_roots[0]) not in json.dumps(saved.as_dict())
    files = _bundle_bytes(destination)
    assert [p.name for p in files if p.suffix == ".attested"] == [
        f"{UUID(int=941)}.2.attested"
    ]
    for path, data in files.items():
        if path.name != KEY_NAME:
            assert key not in data
            for canary in (
                b"private-source-canary-94",
                b"restore-pseudonym-canary-94",
                b"account-secret",
                b"resp_secret",
                b"branch-secret",
                b"credits-secret",
                b"00000000-0000-0000-0000-000000000101",
            ):
                assert canary not in data

    before = tmp_path / "before"
    after = tmp_path / "after"
    expected_export = export_as_of(expected_view, load_rate_card(), before)
    with ledger.writer() as writer:
        writer.apply(
            LedgerBatch(
                (
                    Revision(
                        ledger.pseudonymize("proof", "after-backup"),
                        1,
                        Diagnostic(
                            DiagnosticCode.MALFORMED_USAGE,
                            datetime.fromisoformat(CUTOFF),
                            Provider.CODEX,
                        ),
                    ),
                )
            )
        )
    assert ledger.as_of().sequence > expected_view.sequence
    state_inode = ledger.database_path.parent.stat().st_ino
    restored = restore(destination, ledger.root, ledger.identity)
    assert restored.sequence == expected_view.sequence
    assert ledger.database_path.parent.stat().st_ino != state_inode
    assert ledger.key_path.read_bytes() == key
    assert ledger.database_path.with_name("usage.sqlite3-wal").stat().st_size == 0
    assert ledger.pseudonymize("proof", "restore-pseudonym-canary-94") == pseudonym
    assert ledger.as_of() == expected_view
    assert set(service.load_registration(ledger).checkout_anchors) == {
        registration.checkout_anchors[0],
        tmp_path / "anchor-941",
    }
    assert export_as_of(ledger.as_of(), load_rate_card(), after) == expected_export
    assert _bundle_bytes(before) == _bundle_bytes(after)
    _verify_exports(
        ledger.as_of(),
        load_rate_card(),
        expected_export.sha256,
        expected_export.row_count,
        (str(before), str(after)),
    )
    assert (
        command("backup", "--output", tmp_path / "cli-backup")["sequence"]
        == saved.sequence
    )
    before_refusal = _bundle_bytes(ledger.root)
    with closing(sqlite3.connect(destination / STORE_NAME / DATABASE_NAME)) as database:
        database.execute("PRAGMA user_version=94")
    with pytest.raises(BackupError, match="Invalid private restore bundle or target"):
        restore(destination, ledger.root, ledger.identity)
    assert _bundle_bytes(ledger.root) == before_refusal
    _assert_native_pending_ack_replays_after_restore(
        registration, ledger, tmp_path, monkeypatch
    )
    _assert_native_pinned_backup_excludes_later_authority(
        registration, ledger, tmp_path, monkeypatch
    )


def _assert_native_pinned_backup_excludes_later_authority(
    registration, ledger, tmp_path, monkeypatch
):
    from aitm_usage import backup as recovery

    late = _add_anchor(registration, ledger, tmp_path, 943, drain=False)
    original = recovery._copy_snapshot

    def copy_after_commit(reader, destination):
        service.collect_once(registration, ledger)
        assert ledger.command_receipt(late) is not None
        original(reader, destination)

    before = ledger.as_of().sequence
    target = tmp_path / "pinned-backup"
    with monkeypatch.context() as observed:
        observed.setattr(recovery, "_copy_snapshot", copy_after_commit)
        receipt = recovery.backup(ledger, target)
    assert before == receipt.sequence < ledger.as_of().sequence
    assert not any(str(late.command_id) in str(path) for path in _bundle_bytes(target))


def _anchor_receipt_values(state, command_id):
    ledger = state.ledger
    payload = SourceAnchorCommand(
        command_id,
        PROJECT,
        state.registration.record.configuration_ref,
        service.checkout_anchor_reference(
            ledger, Path(f"/fixture/anchor-{command_id}")
        ),
    )
    command = InboxCommand(command_id, PROJECT, payload)
    effect = service._anchor_revision(ledger, payload)
    receipt = CommandReceipt(
        command, ledger.validate_command(command), MarkerDisposition.ACCEPTED
    )
    key = ledger.pseudonymize("inbox-command", str(command_id))
    return effect, Revision(key, 1, receipt)


def test_backup_copies_only_authority_in_its_pinned_snapshot(
    restore_policy, monkeypatch
):
    from aitm_usage import backup as recovery

    state = restore_policy
    first, first_receipt = _anchor_receipt_values(state, UUID(int=941))
    late, late_receipt = _anchor_receipt_values(state, UUID(int=942))
    revisions = (state.registration, first, first_receipt, late, late_receipt)
    sequences = {
        entry.key.value: (index // 2) + 2 for index, entry in enumerate(revisions[1:])
    }
    committed = {entry.key.value: entry for entry in revisions[1:]}
    observations = []

    def lookup(sql, parameters):
        assert "JOIN commits" in sql
        key, revision, payload, cutoff = parameters
        assert committed[key] == _decode(payload, Revision)
        assert committed[key].revision == revision
        observations.append((key, cutoff))
        sequence = sequences[key]
        return SimpleNamespace(
            fetchone=lambda: (sequence,) if sequence <= cutoff else None
        )

    rows = SimpleNamespace(execute=lookup)
    monkeypatch.setattr(Ledger, "reader", lambda _: nullcontext(rows))
    pinned = LedgerView(PROJECT, 2, revisions[:3], ())
    assert set(recovery._authority_names(state.ledger, pinned)) == {
        recovery.REGISTRATION_NAME,
        f"{service.ANCHORS_NAME}/{UUID(int=941)}.json",
        f"{service.ANCHORS_NAME}/{UUID(int=941)}.2.attested",
    }
    assert observations == [(first_receipt.key.value, 2), (first.key.value, 2)]
    assert set(
        recovery._authority_names(state.ledger, LedgerView(PROJECT, 3, revisions, ()))
    ) == {
        recovery.REGISTRATION_NAME,
        f"{service.ANCHORS_NAME}/{UUID(int=941)}.json",
        f"{service.ANCHORS_NAME}/{UUID(int=941)}.2.attested",
        f"{service.ANCHORS_NAME}/{UUID(int=942)}.json",
        f"{service.ANCHORS_NAME}/{UUID(int=942)}.3.attested",
    }


@pytest.fixture
def restore_policy(lifecycle_policy, recovery_paths, monkeypatch):
    from aitm_usage import backup as recovery
    from aitm_usage.ledger import STORE_NAME

    ledger, supervisor = lifecycle_policy
    observe, _ = recovery_paths
    source = Path("/fixture/backup")
    staging = ledger.root / "staged"
    for path, inodes in (
        (ledger.root, (1, 2)),
        (ledger.root / STORE_NAME, (1, 2, 3)),
        (source, (1, 4)),
        (staging, (1, 2, 5)),
        (staging / STORE_NAME, (1, 2, 5, 6)),
    ):
        observe(path, *inodes)

    candidate = replace(ledger, root=staging)
    saved = recovery.BackupReceipt(
        PROJECT, ledger.identity.key_id, ledger.identity.schema_version, 1, "a" * 64
    )
    inbox, acknowledgments, anchors = (
        SimpleNamespace(fd=fd, check=Mock()) for fd in (10, 11, 12)
    )
    registration, configuration = _installation_registration(ledger)
    authority = {recovery.REGISTRATION_NAME: configuration}
    files = {
        ledger.root: dict(authority),
        inbox.fd: {},
        acknowledgments.fd: {},
        anchors.fd: {},
    }
    acknowledgments.filesystem = SimpleNamespace(
        list_entries=lambda fd: tuple(files[fd])
    )

    def child(parent, name, *, create):
        if name == scopes.INBOX_NAME:
            assert parent.path == ledger.root and create
            return nullcontext(inbox)
        if name == recovery.ANCHORS_NAME:
            assert parent.path == ledger.root and not create
            return nullcontext(anchors if files[anchors.fd] else None)
        assert parent is inbox and name == scopes.ACKS_NAME and not create
        return nullcontext(acknowledgments)

    def store_files(directory):
        assert directory in (ledger.root, staging)
        return directory

    def open_ledger(path, project_id):
        assert path == ledger.root and project_id == PROJECT
        return ledger

    def verify_bundle(bundle, directory, expected):
        assert (bundle, directory, expected) == (source, staging, ledger.identity)
        return (
            candidate,
            state.view,
            authority,
            replace(saved, sequence=state.view.sequence),
        )

    def read_private(pin, name):
        location = getattr(pin, "fd", None)
        if location is None:
            location = pin.path
        return files[location][name]

    swap = Mock(side_effect=AssertionError("invalid restore reached swap"))
    monkeypatch.setattr(install, "ServiceSupervisor", Mock(return_value=supervisor))
    monkeypatch.setattr(Ledger, "open", staticmethod(open_ledger))
    monkeypatch.setattr(recovery, "project_guard", lambda *_: nullcontext(Mock()))
    monkeypatch.setattr(recovery, "_lease", lambda _: nullcontext(Mock()))
    monkeypatch.setattr(recovery, "_restore_staging", lambda _: nullcontext(staging))
    monkeypatch.setattr(recovery, "_verify_bundle", verify_bundle)
    monkeypatch.setattr(recovery, "_state_files", store_files)
    monkeypatch.setattr(recovery, "_private_child", child)
    monkeypatch.setattr(recovery, "_publication", lambda _: nullcontext())
    monkeypatch.setattr(recovery, "_swap_store", swap)
    monkeypatch.setattr(
        scopes, "_filesystem", SimpleNamespace(list_entries=lambda fd: tuple(files[fd]))
    )
    for module in (recovery, scopes):
        monkeypatch.setattr(module, "_read_private", read_private)

    state = SimpleNamespace(
        ledger=ledger,
        candidate=candidate,
        source=source,
        inbox=inbox,
        files=files,
        acknowledgments=files[acknowledgments.fd],
        anchors=files[anchors.fd],
        authority=authority,
        registration=registration,
        view=LedgerView(PROJECT, 1, (registration,), ()),
        swap=swap,
    )
    return state


def _installation_registration(ledger):
    config = service._Config(
        PROJECT,
        ("/fixture/source",),
        ("/fixture/checkout",),
        datetime.fromisoformat(CUTOFF),
        (),
        (),
        (),
    )
    registration = service._registration_revision(ledger, config)
    return registration, _encode(config, service._Config).encode()


def test_restore_refuses_ahead_ack_and_preserves_files(restore_policy):
    from aitm_usage import backup as recovery

    state = restore_policy
    ledger = state.ledger
    command = _parent(943)
    receipt = CommandReceipt(
        command, ledger.validate_command(command), MarkerDisposition.ACCEPTED
    )
    state.acknowledgments[f"{command.command_id}.json"] = _encode(
        receipt.acknowledgment, CommandAcknowledgment
    ).encode()
    before = {fd: dict(contents) for fd, contents in state.files.items()}
    with pytest.raises(recovery.BackupError, match="no exact backup receipt"):
        recovery.restore(state.source, ledger.root, ledger.identity)
    assert state.files == before
    state.swap.assert_not_called()


@pytest.fixture
def install_policy_ledger():
    return _memory_ledger(ledger_module, PROJECT, b"i" * 32)


@pytest.fixture
def lifecycle_policy(install_policy_ledger, monkeypatch):
    guard = Mock()
    supervisor = SimpleNamespace(
        plist_directory=Path("/fixture/services"), job=Mock(return_value=None)
    )
    monkeypatch.setattr(
        install, "_lifecycle", lambda agent: nullcontext((object(), guard))
    )
    monkeypatch.setattr(install, "_read_private", Mock(return_value=None))
    monkeypatch.setattr(install._Agent, "read", lambda agent: b"")
    return install_policy_ledger, supervisor


def test_public_restore_refuses_a_loaded_job_before_store_swap(
    lifecycle_policy, monkeypatch
):
    from aitm_usage.backup import BackupError, restore

    ledger, control = lifecycle_policy
    source = Path("/fixture/backup")
    control.job.return_value = object()
    open_ledger = Mock(return_value=ledger)
    swap = Mock(side_effect=AssertionError("running service reached restore"))
    monkeypatch.setattr(Ledger, "open", open_ledger)
    monkeypatch.setattr(install, "ServiceSupervisor", Mock(return_value=control))
    monkeypatch.setattr(install, "_restore_stopped", swap)
    with pytest.raises(BackupError, match="not a stopped compatible project"):
        restore(source, ledger.root, ledger.identity)
    open_ledger.assert_called_once_with(ledger.root, PROJECT)
    control.job.assert_called_once_with(f"org.aitm.usage.{PROJECT}")
    swap.assert_not_called()


def _assert_native_pending_ack_replays_after_restore(
    registration, ledger, tmp_path, monkeypatch
):
    from aitm_usage.backup import backup, restore
    from aitm_usage.types import MarkerDisposition

    command = _add_anchor(registration, ledger, tmp_path, 942, drain=False)
    anchor, hidden = tmp_path / "anchor-942", tmp_path / "held"
    anchor.rename(hidden)
    service.collect_once(registration, ledger)
    assert ledger.command_receipt(command).disposition is MarkerDisposition.PENDING
    hidden.rename(anchor)

    def interrupt(*args):
        raise OSError("injected after anchor commit")

    with monkeypatch.context() as patch:
        patch.setattr(scopes, "_acknowledge", interrupt)
        with pytest.raises(OSError, match="after anchor commit"):
            service.collect_once(registration, ledger)
    final = ledger.command_receipt(command)
    assert final.disposition is MarkerDisposition.ACCEPTED
    inbox = ledger.root / scopes.INBOX_NAME
    before = _bundle_bytes(inbox)
    bundle = tmp_path / "pending-ack-backup"
    saved = backup(ledger, bundle)
    assert restore(bundle, ledger.root, ledger.identity).sequence == saved.sequence
    assert _bundle_bytes(inbox) == before
    service.collect_once(registration, ledger)
    assert not (inbox / f"{command.command_id}.json").exists()
    assert ledger.command_receipt(command) == final
    assert ledger.as_of().sequence == saved.sequence


def test_restore_replays_exact_pending_ack_after_final_anchor_commit(
    restore_policy, monkeypatch
):
    from aitm_usage import backup as recovery
    from aitm_usage.backup import BackupError, restore

    state = restore_policy
    ledger = state.ledger
    effect, revision = _anchor_receipt_values(state, UUID(int=942))
    final = revision.record
    command = final.command
    pending = replace(final, disposition=MarkerDisposition.PENDING)
    state.view = LedgerView(
        PROJECT,
        3,
        (
            state.registration,
            replace(revision, record=pending),
            effect,
            replace(revision, revision=2),
        ),
        (),
    )
    name = f"{command.command_id}.json"
    state.files[state.inbox.fd][name] = scopes._publication_bytes(command, None)
    state.acknowledgments[name] = _encode(
        pending.acknowledgment, CommandAcknowledgment
    ).encode()
    monkeypatch.setattr(Ledger, "as_of", lambda _: state.view)
    monkeypatch.setattr(service, "_pin_directory", recovery._pin_directory)

    def configuration(pin, name):
        assert pin.path == state.candidate.root and name == recovery.REGISTRATION_NAME
        return state.authority[name]

    monkeypatch.setattr(service, "_read_private", configuration)
    observed_live = pending

    def read_receipt(handle, requested):
        assert requested == command
        return final if handle is state.candidate else observed_live

    monkeypatch.setattr(Ledger, "command_receipt", read_receipt)
    original = {fd: dict(files) for fd, files in state.files.items()}
    with pytest.raises(BackupError, match="conflicts with restored history"):
        restore(state.source, ledger.root, ledger.identity)
    state.swap.assert_not_called()
    assert state.files == original

    observed_live = final
    state.swap.side_effect = None
    assert restore(state.source, ledger.root, ledger.identity).sequence == 3
    state.swap.assert_called_once()
    assert state.files == original


def test_restore_refuses_mismatched_private_proof_or_identity(
    restore_policy, monkeypatch
):
    from aitm_usage.backup import BackupError, restore

    state = restore_policy
    ledger = state.ledger
    open_ledger = Ledger.open

    def inspect_identity(path, project):
        if project == UUID(int=941):
            assert path == ledger.root
            return ledger
        return open_ledger(path, project)

    monkeypatch.setattr(Ledger, "open", staticmethod(inspect_identity))
    for expected in (
        LedgerIdentity(UUID(int=941), ledger.identity.key_id),
        LedgerIdentity(PROJECT, "sha256:" + "1" * 64),
    ):
        with pytest.raises(BackupError, match="target identity mismatch"):
            restore(state.source, ledger.root, expected)

    command_id = UUID(int=941)
    anchor = "/fixture/anchor-941"
    proposal = service._AnchorProposal(command_id, PROJECT, anchor)
    payload = SourceAnchorCommand(
        command_id,
        PROJECT,
        state.registration.record.configuration_ref,
        service.checkout_anchor_reference(ledger, Path(anchor)),
    )
    command = InboxCommand(command_id, PROJECT, payload)
    effect = service._anchor_revision(ledger, payload)
    receipt = CommandReceipt(
        command, ledger.validate_command(command), MarkerDisposition.ACCEPTED
    )
    receipt_key = ledger.pseudonymize("inbox-command", str(command_id))
    state.view = LedgerView(
        PROJECT, 2, (state.registration, effect, Revision(receipt_key, 1, receipt)), ()
    )
    proof, expected_bytes = service._anchor_attestation(ledger, command, effect, 2)
    proposal_name = f"{command_id}.json"
    proposal_bytes = _encode(proposal, service._AnchorProposal).encode()
    state.authority[f"{service.ANCHORS_NAME}/{proposal_name}"] = proposal_bytes
    state.authority[f"{service.ANCHORS_NAME}/{proof}"] = expected_bytes
    state.anchors.update({proposal_name: proposal_bytes, proof: b"mismatched"})
    before = {fd: dict(contents) for fd, contents in state.files.items()}
    with pytest.raises(BackupError, match="authority"):
        restore(state.source, ledger.root, ledger.identity)
    assert state.files == before
    state.swap.assert_not_called()


def test_restore_fences_publication_until_atomic_swap(project, tmp_path, monkeypatch):
    from aitm_usage import backup as recovery

    registration, ledger, _ = project
    target = tmp_path / "backup"
    recovery.backup(ledger, target)
    original = recovery._swap_store
    staged, proceed, publisher_entered = Event(), Event(), Event()
    inbox_path = ledger.root / "inbox"
    original_publication = scopes._publication

    def swap(project_pin, staged_pin, original_identities):
        live_directory = project_pin.path / recovery.STORE_NAME
        staged_directory = staged_pin.path / recovery.STORE_NAME
        live_before = live_directory.stat()
        staged_before = staged_directory.stat()
        synced = []

        def fsync(fd):
            assert os.path.samestat(staged_before, live_directory.stat())
            assert os.path.samestat(live_before, staged_directory.stat())
            os.fsync(fd)
            synced.append(fd)

        staged.set()
        assert proceed.wait(5)
        with monkeypatch.context() as observed:
            observed.setattr(recovery._filesystem, "sync", fsync)
            original(project_pin, staged_pin, original_identities)
        assert synced == [staged_pin.fd, project_pin.fd]

    def publication(inbox):
        assert inbox.path == inbox_path
        publisher_entered.set()
        return original_publication(inbox)

    monkeypatch.setattr(recovery, "_swap_store", swap)
    monkeypatch.setattr(scopes, "_publication", publication)
    with ThreadPoolExecutor(max_workers=2) as workers:
        restoring = workers.submit(
            recovery.restore, target, ledger.root, ledger.identity
        )
        try:
            assert staged.wait(5)
            publish = workers.submit(scopes.enqueue_command, ledger.root, _parent(944))
            assert publisher_entered.wait(5)
            with pytest.raises(TimeoutError):
                publish.result(timeout=0.2)
        finally:
            proceed.set()
        assert restoring.result(timeout=5).sequence == 1
        assert publish.result(timeout=5) is None
    service.collect_once(registration, ledger)
    assert ledger.command_receipt(_parent(944)).disposition == "accepted"
    _assert_native_restore_refuses_replaced_stage(ledger, tmp_path, monkeypatch)


def test_restore_refuses_incompatible_store_and_interrupted_staging(
    restore_policy, monkeypatch
):
    from aitm_usage import backup as recovery

    state = restore_policy
    ledger = state.ledger
    before = {path: files.copy() for path, files in state.files.items()}
    interrupted = Mock(side_effect=OSError("injected staging failure"))
    with monkeypatch.context() as patch:
        patch.setattr(recovery, "_swap_store", interrupted)
        with pytest.raises(
            recovery.BackupError, match="Invalid private restore bundle or target"
        ):
            recovery.restore(state.source, ledger.root, ledger.identity)
    interrupted.assert_called_once()
    assert state.files == before

    connection = Mock()
    connection.execute.return_value.fetchone.return_value = (94,)
    observed_database = Mock(return_value=nullcontext(connection))

    def verify_candidate(source, staged, expected):
        assert source == state.source and expected == ledger.identity
        recovery._candidate(staged, expected)

    monkeypatch.setattr(recovery, "_verify_bundle", verify_candidate)
    create_lock = Mock(return_value=nullcontext())
    check_path = Mock()
    monkeypatch.setattr(recovery, "_create_file", create_lock)
    monkeypatch.setattr(recovery, "_check_path", check_path)
    monkeypatch.setattr(recovery, "_connection", observed_database)
    with pytest.raises(
        recovery.BackupError, match="Invalid private restore bundle or target"
    ):
        recovery.restore(state.source, ledger.root, ledger.identity)
    staged = ledger.root / "staged"
    create_lock.assert_called_once_with(staged / recovery.LOCK_NAME)
    database = staged / recovery._DATABASE
    check_path.assert_called_once_with(database)
    observed_database.assert_called_once_with(database, write=True)
    connection.execute.assert_called_once_with("PRAGMA user_version")
    assert state.files == before
    state.swap.assert_not_called()


def _assert_native_restore_refuses_replaced_stage(ledger, tmp_path, monkeypatch):
    from aitm_usage import backup as recovery

    target = tmp_path / "replaced-candidate-backup"
    recovery.backup(ledger, target)
    before = ledger.database_path.parent.stat().st_ino
    view = ledger.as_of()
    original = recovery._validate_queue

    def replace_stage(project, inbox, live, candidate, view):
        original(project, inbox, live, candidate, view)
        directory = candidate.database_path.parent
        directory.rename(directory.with_name("displaced"))
        directory.mkdir(mode=0o700)

    with monkeypatch.context() as fault:
        fault.setattr(recovery, "_validate_queue", replace_stage)
        with pytest.raises(recovery.BackupError):
            recovery.restore(target, ledger.root, ledger.identity)
    assert ledger.database_path.parent.stat().st_ino == before
    assert ledger.as_of() == view


def test_restore_refuses_replaced_candidate_store(restore_policy, monkeypatch):
    from aitm_usage import backup as recovery

    state = restore_policy
    ledger = state.ledger
    pinned = recovery._pin_directory
    with pinned(state.candidate.database_path.parent) as stage:
        original = recovery._validate_queue

        def replace_stage(*args):
            original(*args)
            stage.check.side_effect = OSError("staged store identity changed")

        monkeypatch.setattr(recovery, "_validate_queue", replace_stage)
        before = {fd: dict(files) for fd, files in state.files.items()}
        with pytest.raises(recovery.BackupError, match="Invalid private restore"):
            recovery.restore(state.source, ledger.root, ledger.identity)
    stage.check.assert_called_once()
    state.swap.assert_not_called()
    assert state.files == before


def test_backup_and_restore_reject_inherited_acl(project, tmp_path, grant_extra_acl):
    from aitm_usage.backup import BackupError, backup, restore

    _, ledger, _ = project
    blocked = tmp_path / "inheriting"
    blocked.mkdir(mode=0o700)
    grant_extra_acl(blocked, "system.posix_acl_default")
    target = blocked / "refused"
    with pytest.raises(
        BackupError, match="Invalid private backup source or destination"
    ):
        backup(ledger, target, filesystem=ledger_module._filesystem)
    assert not target.exists()

    bundle = tmp_path / "backup"
    backup(ledger, bundle)
    bundle.rename(blocked / "backup")
    with pytest.raises(BackupError, match="Invalid private restore bundle or target"):
        restore(blocked / "backup", ledger.root, ledger.identity)


def _wheel(parent, suffix, *, incompatible=False, version="0.1.0"):
    directory = parent / suffix
    directory.mkdir()
    distribution = f"aitm_usage-{version}.dist-info"
    filename = directory / f"aitm_usage-{version}-py3-none-any.whl"
    package = Path(aitm_usage.__file__).parent
    with ZipFile(filename, "w") as wheel:
        names = []
        for source in sorted(package.rglob("*")):
            if source.suffix not in {".py", ".json"}:
                continue
            name = f"aitm_usage/{source.relative_to(package)}"
            data = source.read_bytes()
            if name == "aitm_usage/cli.py":
                marker = b"def main() -> int:\n"
                assert marker in data
                data = data.replace(
                    marker,
                    marker
                    + (
                        "    from . import ledger as fixture_ledger\n"
                        f"    fixture_ledger._control_root = lambda: Path({str(parent / 'control')!r})\n"
                        "    monitor_registry._control_root = fixture_ledger._control_root\n"
                    ).encode(),
                )
            if incompatible and name == "aitm_usage/ledger.py":
                data = data.replace(b"SCHEMA_VERSION = 1", b"SCHEMA_VERSION = 94")
            wheel.writestr(name, data)
            names.append(name)
        metadata = {
            "METADATA": f"Metadata-Version: 2.1\nName: aitm-usage\nVersion: {version}\nRequires-Python: >=3.13\n",
            "WHEEL": "Wheel-Version: 1.0\nRoot-Is-Purelib: true\nTag: py3-none-any\n",
            "entry_points.txt": "[console_scripts]\naitm-usage = aitm_usage.cli:main\n\n",
        }
        for name, contents in metadata.items():
            wheel.writestr(f"{distribution}/{name}", contents)
            names.append(f"{distribution}/{name}")
        wheel.comment = suffix.encode("ascii")
        wheel.writestr(
            f"{distribution}/RECORD",
            "".join(f"{name},,\n" for name in names + [f"{distribution}/RECORD"]),
        )
    with filename.open("rb") as stream:
        return filename, hashlib.file_digest(stream, "sha256").hexdigest()


class _Interrupted(BaseException):
    pass


class _FakeLaunchControl:
    activation_timeout = 0

    def __init__(self, directory, ledger):
        self.plist_directory = directory
        directory.mkdir()
        self.ledger = ledger
        self.loaded = None
        self.disabled = False
        self.bootstraps = []
        self.child = None
        self.next_pid = 40_000
        self.startup = "fresh"
        self.fail_digest = "never-match"
        self.defer_removal = False
        self.removal_requested = False

    def close(self):
        self.child = self.loaded = None

    def job(self, label):
        job = self.loaded
        if self.removal_requested:
            self.close()
            self.removal_requested = False
        return job

    def process(self, pid):
        if self.child is None or self.child.pid != pid:
            return None
        return install.ManagedProcess(pid, self.started, self.interpreter)

    def is_disabled(self, label):
        return self.disabled

    def disable(self, label):
        self.disabled = True

    def enable(self, label):
        self.disabled = False

    def bootout(self, label):
        assert self.disabled
        if self.defer_removal:
            self.removal_requested = True
        else:
            self.close()

    def bootstrap(self, path, interpreter):
        from aitm_usage.ledger import WriterActive

        assert not self.disabled
        assert self.loaded is None
        value = plistlib.loads(path.read_bytes())
        program, *args = value["ProgramArguments"]
        label = f"org.aitm.usage.{PROJECT}"
        assert value["Label"] == label
        assert value["RunAtLoad"] is value["KeepAlive"] is True
        assert args == ["--project", str(self.ledger.root), "service", "run"]
        assert Path(program).is_absolute() and os.access(program, os.X_OK)
        self.bootstraps.append(program)
        if self.fail_digest in program and self.startup == "interrupt":
            raise _Interrupted
        with pytest.raises(WriterActive):
            install.stop_agent(self.ledger, self)
        mode = (
            self.startup
            if self.fail_digest in program or self.startup == "no-heartbeat"
            else "fresh"
        )
        self.interpreter = interpreter
        self.started = datetime.now(UTC)
        self.next_pid += 1
        self.child = SimpleNamespace(pid=self.next_pid)
        self.loaded = install.ServiceJob(
            label, path, Path(program), tuple(value["ProgramArguments"]), self.child.pid
        )
        if mode != "fresh":
            return
        # Replay one collector poll in process and publish its facts under the
        # fake owner's distinct PID and installed runtime version.
        registration = service.load_registration(self.ledger)
        with self.ledger.writer() as writer:
            service._Collector(
                writer, load_rate_card(), service._ProducerMode.SERVICE
            ).poll(registration)
        observed = service._read_status(self.ledger.root)
        _, version, _ = install._runtime_layout(self.ledger, Path(program))
        assert observed is not None
        witness = replace(
            observed, collector_version=version, producer_pid=self.child.pid
        )
        with ledger_module._pin_directory(self.ledger.root) as directory:
            assert scopes._publish(
                directory,
                service.STATUS_NAME,
                _encode(witness, service._Status).encode(),
                replace_pending=True,
            )


class _FixtureInstallLauncher:
    """Replay installed-runtime probe facts while keeping private layout real."""

    @staticmethod
    def probe_python(python, args, timeout):
        from aitm_usage.usage_launcher import ProbeResult

        assert args[0] == "-c" and timeout == 120
        if args[1] == install._CREATE_VENV:
            environment, config = Path(args[2]), args[3]
            (environment / "bin").mkdir()
            (
                environment
                / "include"
                / f"python{sys.version_info.major}.{sys.version_info.minor}"
            ).mkdir(parents=True)
            install._site(environment, sys.version.split()[0]).mkdir(parents=True)
            (environment / "bin" / "python").symlink_to(python)
            (environment / "pyvenv.cfg").write_text(config)
            return ProbeResult(0, "")
        if args[1] == install._PROBE:
            site = Path(args[2])
            (metadata,) = site.glob("*.dist-info/METADATA")
            version = next(
                line.split(": ", 1)[1]
                for line in metadata.read_text().splitlines()
                if line.startswith("Version: ")
            )
            schema = [
                [
                    ledger_module.APPLICATION_ID,
                    version_number,
                    hashlib.sha256(
                        json.dumps(
                            ledger_module._supported_schema(version_number),
                            separators=(",", ":"),
                        ).encode()
                    ).hexdigest(),
                ]
                for version_number in (1, 2, 3)
            ]
            if (
                b"SCHEMA_VERSION = 94"
                in (site / "aitm_usage" / "ledger.py").read_bytes()
            ):
                schema = []
            return ProbeResult(
                0,
                json.dumps(
                    dict(
                        version=version,
                        interpreter_version=sys.version.split()[0],
                        interpreter=str(python),
                        packages=["aitm-usage"],
                        entry_points=[
                            ["console_scripts", "aitm-usage", "aitm_usage.cli:main"]
                        ],
                        witness_capable=True,
                        schema=schema,
                    )
                ),
            )
        assert args[1].startswith("import platform,sys") and len(args) == 2
        return ProbeResult(0, sys.version.split()[0] + "\n")

    @staticmethod
    def probe_console(executable, timeout):
        from aitm_usage.usage_launcher import ProbeResult

        assert timeout == 10 and executable.name == "aitm-usage"
        version = executable.parents[2].name.rsplit("-", 1)[0]
        return ProbeResult(0, f"aitm-usage {version}\n")


@pytest.fixture
def launch_control(project, tmp_path, monkeypatch):
    control = _FakeLaunchControl(tmp_path / "LaunchAgents", project[1])
    monkeypatch.setattr(cli, "ServiceSupervisor", lambda _ledger: control)
    monkeypatch.setattr(install, "USAGE_LAUNCHER", _FixtureInstallLauncher())
    yield control
    control.close()


def test_owned_launchagent_and_recoverable_upgrade(project, tmp_path, launch_control):
    from test_activation_receipt import (
        _assert_running_qualification,
        _collector_for_lifecycle,
        _recovery_evidence,
        _unbound_claude_source,
    )
    from test_export import _observation
    from test_service import _fixtures

    from aitm_usage import qualification
    from aitm_usage.backup import BackupReceipt, backup

    registration, ledger, command = project
    _fixtures(registration.source_roots[0], registration.checkout_anchors[0])
    _unbound_claude_source(registration, tmp_path / "other-checkout")
    first, first_digest = _wheel(tmp_path, "first")
    second, second_digest = _wheel(tmp_path, "second", version="0.1.1")
    incompatible, incompatible_digest = _wheel(
        tmp_path, "incompatible", incompatible=True
    )
    interpreter = Path(sys._base_executable).resolve(strict=True)
    control = launch_control
    control.fail_digest = second_digest
    launch = control.plist_directory

    def activate(action, wheel, digest, *, expected=0, flags=()):
        return command(
            "service",
            action,
            "--wheel",
            wheel,
            "--interpreter",
            interpreter,
            "--wheel-sha256",
            digest,
            *flags,
            expected=expected,
        )

    def lifecycle(result):
        result = result.copy()
        if result["backup"] is not None:
            record = result["backup"]
            result["backup"] = BackupReceipt(
                **{**record, "project_id": UUID(record["project_id"])}
            )
        return install.InstallReceipt(**result)

    assert (
        activate("install", first, first_digest, flags=("--dry-run",))["status"]
        == "planned"
    )
    assert not list(launch.iterdir())
    assert (
        activate("install", first, "0" * 64, expected=1)["status"] == "install-failed"
    )
    assert not list(launch.iterdir())
    usage, _ = _observation(ledger, "first")
    ledger.apply(LedgerBatch((usage,)))
    installed = activate("install", first, first_digest)
    assert installed["wheel_sha256"] == first_digest
    assert installed["poll_interval_seconds"] == 15
    assert len(control.bootstraps) == 1
    process = control.process(control.loaded.pid)
    assert process.pid == control.child.pid
    assert process.executable == interpreter
    assert process.started < datetime.fromisoformat(installed["heartbeat"])
    assert installed["producer_mode"] == "service"
    assert installed["producer_pid"] == process.pid
    assert installed["producer_started"] == process.started.isoformat()
    initial = lifecycle(installed)
    _assert_running_qualification(registration, ledger, initial, control, tmp_path)
    assert (
        command(
            "service",
            "prune",
            "--version",
            "0.1.0",
            "--wheel-sha256",
            first_digest,
            "--backup",
            tmp_path / "missing",
            expected=1,
        )["status"]
        == "prune-failed"
    )
    path = next(launch.iterdir())
    exact_plist = path.read_bytes()
    previous = control.loaded
    repeated = activate("install", first, first_digest)
    assert repeated["status"] == "already-active"
    assert repeated["producer_pid"] == installed["producer_pid"]
    assert repeated["producer_started"] == installed["producer_started"]
    assert len(control.bootstraps) == 1
    injected_plist = plistlib.loads(exact_plist)
    injected_plist["EnvironmentVariables"] = {"PYTHONPATH": str(tmp_path)}
    path.write_bytes(plistlib.dumps(injected_plist))
    assert (
        activate("install", first, first_digest, expected=1)["status"]
        == "install-failed"
    )
    assert control.loaded == previous
    path.write_bytes(exact_plist)
    rejected = activate("upgrade", incompatible, incompatible_digest, expected=1)
    assert rejected["status"] == "upgrade-failed"
    assert path.read_bytes() == exact_plist and control.loaded == previous
    assert len(control.bootstraps) == 1

    rates = load_rate_card()
    bundle = tmp_path / "rehearsal-backup"
    saved = backup(ledger, bundle)
    backed_up_at = datetime.now(UTC)

    def snapshot(stage):
        target = tmp_path / stage
        return str(target), export_as_of(ledger.as_of(saved.sequence), rates, target)

    before, exported = snapshot("rehearsal-before")
    stopped = install.stop_agent(ledger, control)
    recovered = install.restore_for_agent(ledger, bundle, control)
    restored_at = datetime.now(UTC)
    assert usage in ledger.as_of(saved.sequence).current
    after_restore, _ = snapshot("rehearsal-restored")
    resumed = lifecycle(activate("install", first, first_digest))
    previous = control.loaded

    control.startup = "stale"
    failed = activate("upgrade", second, second_digest, expected=1)
    assert failed["status"] == "activation-rolled-back"
    assert path.read_bytes() == exact_plist
    assert replace(control.loaded, pid=None) == replace(previous, pid=None)
    assert control.loaded.pid != previous.pid
    assert len(control.bootstraps) == 4
    assert first_digest in control.bootstraps[0]
    assert second_digest in control.bootstraps[-2]
    assert all(Path(item).exists() for item in control.bootstraps)

    control.startup = "no-heartbeat"
    blocked = activate("upgrade", second, second_digest, expected=1)
    assert blocked["status"] == "recovery-required"
    assert path.read_bytes() == exact_plist
    assert replace(control.loaded, pid=None) == replace(previous, pid=None)
    assert list((tmp_path / "control").glob("*.service-recovery.plist"))
    pending_bundle = tmp_path / "pending-backup"
    pending = command("backup", "--output", pending_bundle)
    assert (
        command(
            "service",
            "prune",
            "--version",
            "0.1.1",
            "--wheel-sha256",
            second_digest,
            "--backup",
            pending_bundle,
            expected=1,
        )["status"]
        == "prune-failed"
    )
    assert Path(control.bootstraps[-2]).exists()
    assert (
        hashlib.sha256((pending_bundle / "manifest.json").read_bytes()).hexdigest()
        == pending["manifest_sha256"]
    )

    control.startup = "interrupt"
    with pytest.raises(_Interrupted):
        activate("upgrade", second, second_digest)
    assert path.read_bytes() != exact_plist
    assert control.loaded is None

    control.startup = "fresh"
    success = activate("upgrade", second, second_digest)
    assert success["wheel_sha256"] == second_digest
    assert control.bootstraps[-2] == str(previous.program)
    assert control.bootstraps[-1] != str(previous.program)
    assert success["backup"]["sequence"] == ledger.as_of().sequence
    assert (
        ledger.root / "service-backups" / success["backup_id"] / "manifest.json"
    ).is_file()
    after_upgrade, _ = snapshot("rehearsal-upgraded")
    prune_bundle = tmp_path / "prune-backup"
    retained = command("backup", "--output", prune_bundle)
    pruned = command(
        "service",
        "prune",
        "--version",
        "0.1.0",
        "--wheel-sha256",
        first_digest,
        "--backup",
        prune_bundle,
    )
    assert pruned["status"] == "pruned"
    assert pruned["backup"]["manifest_sha256"] == retained["manifest_sha256"]
    assert not previous.program.exists()
    assert (ledger.root / "wheels" / first_digest / first.name).is_file()

    rollback = lifecycle(activate("upgrade", first, first_digest))
    after_rollback, _ = snapshot("rehearsal-rolled-back")
    proof = qualification._RecoveryProof(
        str(ledger.root),
        str(bundle),
        initial,
        stopped,
        qualification._BackupProof("backed-up", **saved.as_dict()),
        qualification._BackupProof("restored", **recovered.as_dict()),
        resumed,
        lifecycle(success),
        rollback,
        before,
        after_restore,
        after_upgrade,
        after_rollback,
    )
    qualification._verify_recovery(
        _recovery_evidence(proof, exported, backed_up_at, restored_at),
        proof,
        _collector_for_lifecycle(initial),
        rates,
    )
    original_key = ledger.key_path.read_bytes()
    assert (
        command("restore", "--backup", prune_bundle, expected=1)["status"]
        == "restore-failed"
    )
    control.defer_removal = True
    assert command("service", "stop")["status"] == "stopped"
    assert control.disabled and control.loaded is None and path.exists()
    restored = command("restore", "--backup", prune_bundle)
    assert restored["status"] == "restored"
    assert restored["manifest_sha256"] == retained["manifest_sha256"]
    assert (
        hashlib.sha256((prune_bundle / "manifest.json").read_bytes()).hexdigest()
        == retained["manifest_sha256"]
    )
    assert command("service", "uninstall")["status"] == "uninstalled"
    assert not path.exists()
    assert ledger.key_path.read_bytes() == original_key
    assert ledger.as_of().sequence == success["backup"]["sequence"]


@pytest.fixture
def activation_policy(install_policy_ledger, runtime_receipt, monkeypatch, capsys):
    case = runtime_receipt
    ledger = replace(install_policy_ledger, root=case.ledger.root)
    runtime = case.runtime
    case.set_console(install._launcher(case.python, case.site))
    registration, configuration = _installation_registration(ledger)
    view = LedgerView(PROJECT, 1, (registration,), ())
    files = {service.REGISTRATION_NAME: configuration}
    service_files = {}
    recovery_records = {}
    pin = Mock(fd=73)
    control = SimpleNamespace(
        plist_directory=Path("/fixture/services"),
        activation_timeout=0,
        loaded=None,
        disabled=False,
        bootstraps=[],
        after_bootstrap=lambda: None,
    )
    after = datetime(2026, 11, 20, tzinfo=UTC)
    clock = Mock(wraps=datetime)
    clock.now.return_value = after
    process = install.ManagedProcess(5301, after, runtime.interpreter)
    status = service._Status(
        PROJECT,
        registration.record.configuration_ref,
        after + timedelta(seconds=1),
        runtime.version,
        runtime.interpreter_version,
        service.CollectionReport(view.sequence, 0, 0, 0, 0, 0, False),
        (),
        service._ProducerMode.SERVICE,
        process.pid,
    )
    control.status = status
    owned = install._Agent(ledger, control)

    def bootstrap(path, interpreter):
        assert (path, interpreter) == (owned.plist, runtime.interpreter)
        assert not control.disabled and control.loaded is None
        executable = owned.program(service_files[path])
        arguments = tuple(owned.payload(executable)["ProgramArguments"])
        control.loaded = install.ServiceJob(
            owned.label, path, executable, arguments, process.pid
        )
        files[service.STATUS_NAME] = _encode(control.status, service._Status).encode()
        clock.now.return_value = after + timedelta(seconds=2)
        control.bootstraps.append(path)
        control.after_bootstrap()

    def bootout(label):
        assert label == owned.label and control.disabled
        control.loaded = None

    control.job = lambda label: control.loaded if label == owned.label else None
    control.process = lambda pid: process if pid == process.pid else None
    control.is_disabled = lambda _: control.disabled
    control.disable = lambda _: setattr(control, "disabled", True)
    control.enable = lambda _: setattr(control, "disabled", False)
    control.bootstrap = bootstrap
    control.bootout = bootout

    def write_plist(agent, data, expected):
        assert agent.read() == expected
        if data:
            agent.program(data)
            service_files[agent.plist] = data
        else:
            del service_files[agent.plist]

    def publish_record(directory, name, data):
        assert directory is pin and name not in recovery_records
        recovery_records[name] = data
        return True

    def remove_record(parent, name):
        assert parent == pin.fd
        del recovery_records[name]

    read_owned = install._read_owned
    read_private = install._read_private
    pin_directory = install._pin_directory
    monkeypatch.setattr(install, "datetime", clock)
    monkeypatch.setattr(install, "_validated_path", Mock())
    monkeypatch.setattr(
        install, "_path_exists", lambda path: path == owned.plist.parent
    )
    monkeypatch.setattr(
        install,
        "_read_owned",
        lambda path, **kwargs: (
            service_files.get(path)
            if path == owned.plist
            else read_owned(path, **kwargs)
        ),
    )
    monkeypatch.setattr(
        install,
        "_read_private",
        lambda directory, name: (
            recovery_records.get(name)
            if directory is pin
            else read_private(directory, name)
        ),
    )
    monkeypatch.setattr(
        install,
        "_pin_directory",
        lambda path: nullcontext(pin) if path == ledger.root else pin_directory(path),
    )
    monkeypatch.setattr(install, "_lifecycle", lambda _: nullcontext((pin, pin)))
    monkeypatch.setattr(install, "project_guard", lambda *_: nullcontext(pin))
    monkeypatch.setattr(install, "_lease", lambda *_: nullcontext(pin))
    monkeypatch.setattr(install, "_publish", publish_record)
    filesystem = Mock(wraps=install._filesystem)
    filesystem.unlink_entry_at.side_effect = remove_record
    filesystem.sync.side_effect = lambda _: None
    monkeypatch.setattr(install, "_filesystem", filesystem)
    monkeypatch.setattr(install._Agent, "write", write_plist)
    monkeypatch.setattr(
        install,
        "_prepare",
        lambda actual, wheel, interpreter: install._read_runtime(
            actual, case.directory, interpreter=interpreter
        ),
    )
    monkeypatch.setattr(service, "_pin_directory", lambda _: nullcontext(pin))
    monkeypatch.setattr(service, "_read_private", lambda _, name: files.get(name))
    monkeypatch.setattr(service, "version", lambda _: runtime.version)
    monkeypatch.setattr(Ledger, "open", lambda *_: ledger)
    monkeypatch.setattr(Ledger, "as_of", lambda _: view)
    monkeypatch.setattr(cli, "open_project", lambda _: ledger)
    monkeypatch.setattr(cli, "ServiceSupervisor", lambda _: control)

    def invoke(action):
        return _lifecycle_cli(ledger.root, monkeypatch, capsys)(
            "service",
            action,
            "--wheel",
            Path("/fixture/candidate.whl"),
            "--wheel-sha256",
            case.wheel.digest,
            "--interpreter",
            runtime.interpreter,
            expected=1,
        )

    return SimpleNamespace(
        runtime_files=case,
        ledger=ledger,
        control=control,
        process=process,
        owned=owned,
        project_files=files,
        service_files=service_files,
        records=recovery_records,
        invoke=invoke,
        command=_lifecycle_cli(ledger.root, monkeypatch, capsys),
    )


def test_one_shot_from_other_pid_cannot_certify_install(activation_policy):
    case = activation_policy
    process = case.process
    control = case.control
    control.status = replace(
        control.status,
        producer_mode=service._ProducerMode.ONE_SHOT,
        producer_pid=process.pid + 1,
    )
    result = case.invoke("install")
    assert result["status"] == "activation-rolled-back"
    observed = service.status_report(case.ledger.root, case.ledger)
    assert observed["producer_mode"] == "one-shot"
    assert observed["producer_pid"] == control.status.producer_pid != process.pid
    assert observed["status_sequence"] == case.ledger.as_of().sequence
    assert control.loaded is None and not control.disabled
    assert not case.service_files and not case.records


def test_unapproved_runtime_hook_never_executes(request, monkeypatch):
    probe = install._probe_runtime
    case = request.getfixturevalue("runtime_receipt")
    case.set_console(install._launcher(case.python, case.site))
    environment = case.executable.parents[1]
    minor = install._minor(case.python_version)
    entries = {
        environment: ["bin", "include", "lib", "pyvenv.cfg"],
        environment / "bin": ["aitm-usage", "python"],
        environment / "include": [f"python{minor}"],
        environment / "include" / f"python{minor}": [],
        environment / "lib": [case.site.parent.name],
        case.site.parent: [case.site.name],
        case.site: ["sitecustomize.py"],
    }
    list_directory = Mock(side_effect=entries.__getitem__)
    invoke = Mock(side_effect=AssertionError("Unapproved runtime was probed"))
    monkeypatch.setattr(install, "_probe_runtime", probe)
    monkeypatch.setattr(install, "_open_parent", lambda path: nullcontext(path.parent))
    monkeypatch.setattr(
        install, "_filesystem", SimpleNamespace(list_entries=list_directory)
    )
    monkeypatch.setattr(install, "_run_python", invoke)

    with pytest.raises(
        install.InstallError, match="Unexpected installed runtime entry"
    ):
        install._read_runtime(case.ledger, case.directory)

    list_directory.assert_any_call(case.site)
    invoke.assert_not_called()


def test_runtime_replaced_after_bootstrap_cannot_certify_readiness(
    activation_policy, monkeypatch
):
    case = activation_policy
    runtime = case.runtime_files
    tampered = b"#!/bin/sh\nexit 1\n"
    read_owned = install._read_owned
    launcher_reads = []

    def read_runtime_file(path, **options):
        data = read_owned(path, **options)
        if path == runtime.executable:
            launcher_reads.append(data)
        return data

    monkeypatch.setattr(install, "_read_owned", read_runtime_file)
    case.control.after_bootstrap = lambda: runtime.set_console(
        tampered, update_receipt=False
    )
    result = case.invoke("install")
    assert result["status"] == "activation-rolled-back"
    assert launcher_reads[-1] == tampered
    assert launcher_reads[0] == install._launcher(runtime.python, runtime.site)
    assert case.control.bootstraps == [case.owned.plist]
    assert case.control.loaded is None
    assert not case.service_files and not case.records


def test_installed_console_ignores_environment_and_working_directory_hooks(
    project, tmp_path, launch_control
):
    _, ledger, command = project
    wheel, digest = _wheel(tmp_path, "isolated-launch")
    interpreter = Path(sys._base_executable).resolve(strict=True)
    runtime = install._prepare(ledger, install._wheel(wheel, digest), interpreter)
    untrusted = tmp_path / "untrusted"
    untrusted.mkdir()
    marker = tmp_path / "startup-hook-ran"
    hook = f"open({str(marker)!r}, 'w').close()\n"
    (untrusted / "sitecustomize.py").write_text(hook)
    (untrusted / "aitm_usage").mkdir()
    (untrusted / "aitm_usage" / "__init__.py").write_text(hook)
    shell_hook = untrusted / "shell-init"
    shell_hook.write_text(f"touch '{marker}'\n")
    result = subprocess.run(
        [runtime.executable, "--version"],
        env={
            **os.environ,
            "PYTHONPATH": str(untrusted),
            "PYTHONHOME": str(untrusted),
            "PYTHONUSERBASE": str(untrusted),
            "BASH_ENV": str(shell_hook),
            "ENV": str(shell_hook),
        },
        cwd=untrusted,
        capture_output=True,
        timeout=10,
    )
    assert result.returncode == 0, result.stderr
    assert result.stdout == b"aitm-usage 0.1.0\n"
    assert not marker.exists()

    (
        install._site(runtime.executable.parents[1], runtime.interpreter_version)
        / "sitecustomize.py"
    ).write_text(hook)
    refused = command(
        "service",
        "install",
        "--wheel",
        wheel,
        "--wheel-sha256",
        digest,
        "--interpreter",
        interpreter,
        expected=1,
    )
    assert refused["status"] == "install-failed"
    assert not marker.exists()
    assert not launch_control.bootstraps


def test_upgrade_refuses_witness_incapable_running_prior(
    activation_policy, monkeypatch
):
    case = activation_policy
    ledger, control, agent = case.ledger, case.control, case.owned
    candidate = case.runtime_files.runtime
    prior_digest = "b" * 64
    prior_directory = (
        ledger.root / install._VERSIONS / f"{candidate.version}-{prior_digest}"
    )
    prior = replace(
        candidate,
        executable=prior_directory
        / candidate.executable.relative_to(case.runtime_files.directory),
        wheel_sha256=prior_digest,
        witness_capable=False,
    )
    read_runtime = install._read_runtime

    def observe_runtime(actual, directory, **options):
        if directory == prior_directory:
            assert actual is ledger
            return prior
        return read_runtime(actual, directory, **options)

    monkeypatch.setattr(install, "_read_runtime", observe_runtime)
    plist = plistlib.dumps(agent.payload(prior.executable))
    case.service_files[agent.plist] = plist
    args = tuple(plistlib.loads(plist)["ProgramArguments"])
    job = install.ServiceJob(
        agent.label, agent.plist, prior.executable, args, case.process.pid
    )
    control.loaded = job
    observed = control.status
    heartbeat = service._LegacyStatus(
        observed.project_id,
        observed.configuration_ref,
        observed.heartbeat,
        prior.version,
        prior.interpreter_version,
        observed.report,
        (),
    )
    case.project_files[service.STATUS_NAME] = _encode(
        heartbeat, service._LegacyStatus
    ).encode()
    status = service.status_report(ledger.root, ledger)
    assert status["heartbeat"] is not None
    assert status["producer_mode"] is status["producer_pid"] is None
    result = case.invoke("upgrade")
    assert result["status"] == "witness-unavailable"
    assert control.loaded == job and not control.disabled
    assert agent.read() == plist
    assert not control.bootstraps and not case.records

    # Simulate an older interrupted upgrade whose record predates the refusal.
    control.loaded = None
    pending_plist = plistlib.dumps(agent.payload(candidate.executable))
    case.service_files[agent.plist] = pending_plist
    pending = install._Operation(plist, pending_plist, True, False, "", "")
    record = install._record_name(agent)
    case.records[record] = pending.encode()
    assert case.command("service", "stop", expected=1)["status"] == "recovery-required"
    assert agent.read() == plist
    assert case.records[record] == pending.encode()
    assert control.disabled and not control.bootstraps


def test_same_pid_with_different_start_cannot_certify_health(
    runtime_receipt, monkeypatch
):
    from aitm_usage.supervisor import ManagedProcess, ServiceJob

    case = runtime_receipt
    runtime = case.runtime
    case.ledger.identity.project_id = PROJECT
    case.set_console(install._launcher(case.python, case.site))
    control = SimpleNamespace(
        plist_directory=Path("/fixture/services"), job=Mock(), process=Mock()
    )
    agent = install._Agent(case.ledger, control)
    registration = agent.payload(runtime.executable)
    plist = plistlib.dumps(registration)
    pid = 5301
    control.job.return_value = ServiceJob(
        agent.label,
        agent.plist,
        runtime.executable,
        tuple(registration["ProgramArguments"]),
        pid,
    )
    started = datetime(2026, 11, 20, tzinfo=UTC)
    heartbeat = started + timedelta(seconds=1)
    clock = Mock(wraps=datetime)
    clock.now.return_value = heartbeat
    monkeypatch.setattr(install, "datetime", clock)
    monkeypatch.setattr(install._Agent, "read", lambda agent: plist)
    monkeypatch.setattr(
        install,
        "status_report",
        Mock(
            return_value={
                "read_gap": False,
                "registration_gap": False,
                "status_sequence": 1,
                "collector_version": runtime.version,
                "collector_interpreter_version": runtime.interpreter_version,
                "producer_mode": "service",
                "producer_pid": pid,
                "heartbeat": heartbeat.isoformat(),
            }
        ),
    )
    process = ManagedProcess(pid, started, runtime.interpreter)
    control.process.return_value = process
    assert agent.healthy(runtime, plist, started).process == process
    changed = replace(process, started=process.started + timedelta(microseconds=1))
    control.process.reset_mock()
    control.process.side_effect = (process, changed)
    assert agent.healthy(runtime, plist, started) is None
    assert control.process.call_count == 2


def test_backup_refuses_output_inside_replaceable_store(
    install_policy_ledger, monkeypatch
):
    from aitm_usage import backup as recovery

    ledger = install_policy_ledger
    store = ledger.database_path.parent
    directory = store / "nested-backup"
    identities = ((1, 1), (1, 2), (1, 3))
    pin = Mock(return_value=nullcontext(Mock(path=store, identities=identities)))
    ancestry = Mock(return_value=identities)
    stage = Mock(side_effect=AssertionError("contained output reached backup staging"))
    monkeypatch.setattr(recovery, "_pin_directory", pin)
    monkeypatch.setattr(recovery, "_validated_path", ancestry)
    filesystem = Mock(wraps=host_fs.private_filesystem, staging_directory_at=stage)
    with pytest.raises(recovery.BackupError, match="overlaps"):
        recovery.backup(ledger, directory, filesystem=filesystem)
    pin.assert_called_once_with(store, filesystem=filesystem)
    ancestry.assert_called_once_with(
        directory, directory=True, allow_missing=True, filesystem=filesystem
    )
    stage.assert_not_called()


def test_backup_refuses_store_through_physical_path_alias(
    install_policy_ledger, monkeypatch
):
    from aitm_usage import backup as recovery

    ledger = install_policy_ledger
    store = ledger.database_path.parent
    alias = ledger.root.parent / "alias"
    destination = alias / "nested-backup"
    inodes = {
        ancestor: inode for inode, ancestor in enumerate(reversed(store.parents), 1)
    }
    inodes[store] = inodes[alias] = len(inodes) + 1

    def lstat(path):
        if path not in inodes:
            raise FileNotFoundError(path)
        return os.stat_result(
            (stat.S_IFDIR | 0o700, inodes[path], 1, 1, os.geteuid(), 0, 0, 0, 0, 0)
        )

    monkeypatch.setattr(Path, "lstat", lstat)
    monkeypatch.setattr(ledger_module, "_check_acl", Mock())
    pin = SimpleNamespace(
        path=store,
        identities=ledger_module._validated_path(store, directory=True),
        check=Mock(),
    )
    stage = Mock(side_effect=AssertionError("aliased store reached backup staging"))
    monkeypatch.setattr(recovery, "_pin_directory", Mock(return_value=nullcontext(pin)))
    filesystem = Mock(wraps=host_fs.private_filesystem, staging_directory_at=stage)
    with pytest.raises(recovery.BackupError, match="overlaps"):
        recovery.backup(ledger, destination, filesystem=filesystem)
    assert not destination.exists()
    stage.assert_not_called()


@pytest.fixture
def recovery_paths(monkeypatch):
    from aitm_usage import backup as recovery

    pins = {}

    def observe(path, *inodes):
        pins[path] = SimpleNamespace(
            path=path, identities=tuple((1, inode) for inode in inodes), check=Mock()
        )

    def pin(path):
        return nullcontext(pins[path])

    ancestry = Mock(side_effect=lambda path, **kwargs: pins[path].identities)
    monkeypatch.setattr(recovery, "_pin_directory", pin)
    monkeypatch.setattr(install, "_pin_directory", pin)
    monkeypatch.setattr(recovery, "_validated_path", ancestry)
    return observe, ancestry


def test_restore_preserves_backup_inside_replaceable_store(
    lifecycle_policy, recovery_paths, monkeypatch
):
    from aitm_usage import backup as recovery

    ledger, control = lifecycle_policy
    observe, ancestry = recovery_paths
    store = ledger.database_path.parent
    inside = store / "nested-backup"
    staged = ledger.root / ".restore-staging"
    observe(ledger.root, 1, 2, 3)
    observe(store, 1, 2, 3, 4)
    observe(inside, 1, 2, 3, 4, 5)
    observe(staged, 1, 2, 3, 6)
    verify = Mock(side_effect=AssertionError("nested backup reached restore staging"))
    swap = Mock(side_effect=AssertionError("nested backup reached the store swap"))
    monkeypatch.setattr(Ledger, "open", Mock(return_value=ledger))
    monkeypatch.setattr(install, "ServiceSupervisor", Mock(return_value=control))
    monkeypatch.setattr(recovery, "project_guard", lambda *_: nullcontext(object()))
    monkeypatch.setattr(recovery, "_lease", lambda *_: nullcontext(object()))
    monkeypatch.setattr(recovery, "_restore_staging", lambda _: nullcontext(staged))
    monkeypatch.setattr(recovery, "_verify_bundle", verify)
    monkeypatch.setattr(recovery, "_swap_store", swap)

    with pytest.raises(recovery.BackupError, match="overlaps"):
        recovery.restore(inside, ledger.root, ledger.identity)

    ancestry.assert_called_once_with(inside, directory=True, allow_missing=False)
    verify.assert_not_called()
    swap.assert_not_called()


def test_prune_preserves_nested_recovery_material(
    lifecycle_policy, recovery_paths, monkeypatch, capsys
):
    ledger, control = lifecycle_policy
    observe, ancestry = recovery_paths
    digest = "a" * 64
    version_dir = ledger.root / install._VERSIONS / f"0.1.0-{digest}"
    bundle = version_dir / "backup"
    external = ledger.root / "external-backup"
    observe(version_dir, 1, 2, 3, 4, 5)
    observe(bundle, 1, 2, 3, 4, 5, 6)
    observe(external, 1, 2, 3, 7)
    verify = Mock(
        side_effect=AssertionError("nested recovery material reached verification")
    )
    remove = Mock(
        side_effect=AssertionError("prune would delete nested recovery material")
    )
    read_wheel = Mock(side_effect=AssertionError("prune opened a retained wheel"))
    monkeypatch.setattr(cli, "open_project", Mock(return_value=ledger))
    monkeypatch.setattr(cli, "ServiceSupervisor", Mock(return_value=control))
    monkeypatch.setattr(cli, "version", lambda _: "0.1.0")
    monkeypatch.setattr(install, "verify_backup", verify)
    monkeypatch.setattr(install, "_wheel", read_wheel)
    monkeypatch.setattr(install, "_filesystem", SimpleNamespace(remove_tree_at=remove))
    command = _lifecycle_cli(ledger.root, monkeypatch, capsys)
    arguments = ("service", "prune", "--version", "0.1.0", "--wheel-sha256", digest)

    assert (
        command(*arguments, "--backup", bundle, expected=1)["status"] == "prune-failed"
    )
    ancestry.assert_called_once_with(bundle, directory=True, allow_missing=False)
    ancestry.reset_mock()

    retained = install._wheel_path(ledger, "0.1.0", digest)
    inside = version_dir / retained.name
    observe(inside, 1, 2, 3, 4, 5, 8)
    monkeypatch.setattr(install, "_wheel_path", lambda *args: inside)
    assert (
        command(*arguments, "--backup", external, expected=1)["status"]
        == "prune-failed"
    )
    assert ancestry.call_count == 2
    ancestry.assert_called_with(inside, directory=False, allow_missing=False)
    verify.assert_not_called()
    read_wheel.assert_not_called()
    remove.assert_not_called()


def _assert_scope_thread_admission(ledger, monkeypatch, capsys, *, matches):
    from aitm_usage.types import BoundaryKind, ScopeMarker, WorkPhase, encode_marker

    thread = str(UUID(int=1201))
    marker_id = UUID(int=1204)
    marker = ScopeMarker(
        marker_id,
        Provider.CODEX,
        scopes.session_reference(ledger, Provider.CODEX, thread),
        1,
        BoundaryKind.REQUEST,
        ledger.pseudonymize("fixture", "native-boundary"),
        datetime.fromisoformat(CUTOFF) + timedelta(seconds=1),
        ItemKey(ItemKind.ISSUE, 194),
        WorkPhase.PLANNING,
        ledger.pseudonymize("fixture", "participant"),
        PROJECT,
        receipt_ref=ledger.pseudonymize("scope-receipt", str(marker_id)),
    )
    path = Path("/fixture/marker.json")
    payload = encode_marker(marker)

    def read_marker(path_to_open, mode):
        assert (path_to_open, mode) == (path, "rb")
        return BytesIO(payload)

    open_ledger = Mock(return_value=ledger)
    enqueue = Mock(return_value=None)
    monkeypatch.setattr(Path, "open", read_marker)
    monkeypatch.setattr(Ledger, "open", open_ledger)
    monkeypatch.setattr(cli, "enqueue_command", enqueue)
    monkeypatch.setattr(cli, "version", lambda _: "0.1.0")
    monkeypatch.setenv("CODEX_THREAD_ID", thread if matches else str(UUID(int=1202)))
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "aitm-usage",
            "--project",
            str(ledger.root),
            "scope",
            "mark",
            "--marker",
            str(path),
            "--json",
        ],
    )

    result = cli.main()
    output = capsys.readouterr()
    open_ledger.assert_called_once_with(ledger.root, PROJECT)
    if matches:
        assert result == 0
        assert json.loads(output.out) == {
            "command_id": str(marker_id),
            "status": "queued",
        }
        assert output.err == ""
        enqueue.assert_called_once_with(
            ledger.root, InboxCommand(marker_id, PROJECT, marker), claude_session=None
        )
    else:
        assert result == 1
        assert output.out == ""
        assert output.err == "aitm-usage: invalid private inbox command or project\n"
        enqueue.assert_not_called()


@pytest.mark.parametrize("case", ["matching", "wrong", "unset", "empty", "hostile"])
def test_scope_launcher_forwards_only_exact_optional_thread_candidate(
    request, monkeypatch, capsys, case
):
    if case in {"matching", "wrong"}:
        ledger = request.getfixturevalue("install_policy_ledger")
        _assert_scope_thread_admission(
            ledger, monkeypatch, capsys, matches=case == "matching"
        )
        return

    tmp_path = request.getfixturevalue("tmp_path")
    side_effect = tmp_path / "unexpected-shell-execution"
    hostile = (
        f'- spaces "quoted" and \'single\' $(touch "{side_effect}") '
        f'`touch "{side_effect}"`\nsecond line'
    )
    candidate = {
        "unset": None,
        "empty": "",
        "hostile": hostile,
    }[case]
    site = tmp_path / "fixture site"
    package = site / "aitm_usage"
    package.mkdir(parents=True)
    (package / "__init__.py").write_text("")
    (package / "cli.py").write_text(
        "import json, os\n"
        "def main():\n"
        "    print(json.dumps([\n"
        "        'CODEX_THREAD_ID' in os.environ,\n"
        "        os.environ.get('CODEX_THREAD_ID'),\n"
        "        os.environ.get('UNRELATED_TEST_VARIABLE'),\n"
        "    ]))\n"
        "    return 0\n"
    )
    executable = tmp_path / "fixture launcher"
    executable.write_bytes(install._launcher(Path(sys._base_executable), site))
    executable.chmod(0o700)
    environment = {"UNRELATED_TEST_VARIABLE": "must be cleared"}
    if candidate is not None:
        environment["CODEX_THREAD_ID"] = candidate
    observed = subprocess.run(
        [executable], env=environment, capture_output=True, text=True, timeout=10
    )
    assert observed.returncode == 0, observed.stderr
    assert json.loads(observed.stdout) == [candidate is not None, candidate, None]
    assert not side_effect.exists()


def test_legacy_scope_launcher_matches_golden_bytes_and_digest():
    python = Path("/pinned/python 3")
    site = Path("/pinned/site packages")
    original = (
        b"#!/bin/sh\n"
        b"exec /usr/bin/env -i LC_ALL=C PATH=/usr/bin:/bin '/pinned/python 3' "
        b"-I -S -B -c '\n"
        b"import sys\n"
        b"sys.path.insert(0, sys.argv.pop(1))\n"
        b"from aitm_usage.cli import main\n"
        b"raise SystemExit(main())\n"
        b"' '/pinned/site packages' \"$@\"\n"
    )
    assert install._launcher(python, site, legacy=True) == original
    assert hashlib.sha256(original).hexdigest() == (
        "272cbc70638f983a30eceae7be3cb7a2e1bf9768ce3dcb94d0dea5c37e75045c"
    )


@pytest.fixture
def runtime_receipt(monkeypatch):
    ledger = SimpleNamespace(
        root=Path("/ledger"), identity=SimpleNamespace(schema_version=4)
    )
    version, digest, python_version = "0.1.0", "a" * 64, "3.13.9"
    interpreter = Path("/pinned/python3")
    directory = ledger.root / install._VERSIONS / f"{version}-{digest}"
    environment = directory / ("venv-" + "b" * 32)
    executable = environment / "bin" / "aitm-usage"
    site = install._site(environment, python_version)
    python = executable.with_name("python")
    wheel = install._Wheel(version, digest, b"retained wheel", {})
    runtime = install._Runtime(
        executable, version, digest, python_version, interpreter, True
    )
    receipt = {
        "format": install._RUNTIME_FORMAT,
        "environment": environment.name,
        "interpreter": str(interpreter),
        "interpreter_sha256": hashlib.sha256(b"interpreter").hexdigest(),
    }
    files = {interpreter: b"interpreter"}
    pinned = object()

    def read_receipt(parent, name):
        assert (parent, name) == (pinned, install._RUNTIME)
        return json.dumps(receipt, sort_keys=True).encode()

    pin = Mock(return_value=nullcontext(pinned))
    inspect_interpreter = Mock(return_value=python_version)
    probe = Mock(return_value=runtime)
    read_wheel = Mock(return_value=wheel)
    monkeypatch.setattr(install, "_pin_directory", pin)
    monkeypatch.setattr(install, "_read_private", read_receipt)
    monkeypatch.setattr(install, "_read_owned", lambda path, **_options: files[path])
    monkeypatch.setattr(install, "_wheel", read_wheel)
    monkeypatch.setattr(install, "_interpreter", inspect_interpreter)
    monkeypatch.setattr(install, "_probe_runtime", probe)

    def set_console(data, *, update_receipt=True):
        files[executable] = data
        if update_receipt:
            receipt["console_sha256"] = hashlib.sha256(data).hexdigest()

    return SimpleNamespace(
        ledger=ledger,
        directory=directory,
        executable=executable,
        interpreter=interpreter,
        python=python,
        python_version=python_version,
        site=site,
        wheel=wheel,
        runtime=runtime,
        receipt=receipt,
        set_console=set_console,
        pin=pin,
        read_wheel=read_wheel,
        inspect_interpreter=inspect_interpreter,
        probe=probe,
    )


@pytest.mark.parametrize("legacy", [False, True])
def test_launcher_verification_selects_exact_receipt_variant(runtime_receipt, legacy):
    case = runtime_receipt
    launcher = install._launcher(case.python, case.site, legacy=legacy)
    case.set_console(launcher)
    assert install._read_runtime(case.ledger, case.directory) == case.runtime
    case.pin.assert_called_once_with(case.directory)
    case.read_wheel.assert_called_once_with(
        case.ledger.root
        / install._WHEELS
        / case.wheel.digest
        / "aitm_usage-0.1.0-py3-none-any.whl",
        case.wheel.digest,
        private=True,
    )
    case.probe.assert_called_once_with(
        case.executable,
        case.interpreter,
        case.python_version,
        case.wheel,
        launcher,
        schema_version=case.ledger.identity.schema_version,
    )

    case.probe.reset_mock()
    case.set_console(
        install._launcher(case.python, case.site, legacy=not legacy),
        update_receipt=False,
    )
    with pytest.raises(install.InstallError, match="Verified runtime files changed"):
        install._read_runtime(case.ledger, case.directory)

    case.set_console(b"#!/bin/sh\nexit 99\n")
    with pytest.raises(install.InstallError, match="unknown launcher"):
        install._read_runtime(case.ledger, case.directory)
    case.probe.assert_not_called()


def test_installer_read_uses_selected_filesystem_and_rechecks_identity(monkeypatch):
    path = Path("/virtual/installer/package.whl")
    parent = 7
    descriptor = 11
    parents = {
        ancestor: SimpleNamespace(
            st_mode=stat.S_IFDIR | 0o755, st_uid=0, st_dev=2, st_ino=index
        )
        for index, ancestor in enumerate(reversed(path.parents), start=1)
    }
    metadata = SimpleNamespace(
        st_mode=stat.S_IFREG | 0o600,
        st_uid=19,
        st_nlink=1,
        st_dev=2,
        st_ino=4,
        st_mtime_ns=100,
        st_ctime_ns=200,
    )

    def path_info(candidate):
        if candidate not in parents:
            raise FileNotFoundError(candidate)
        return parents[candidate]

    def opened_info(fd):
        return {parent: parents[path.parent], descriptor: metadata}[fd]

    def refuse_file_acl(target, *, ancestor=False):
        if target == descriptor:
            raise host_fs.HostFilesystemError("Unsafe installer fixture ACL")

    filesystem = SimpleNamespace(
        effective_uid=Mock(return_value=19),
        path_info=Mock(side_effect=path_info),
        open_directory=Mock(return_value=parent),
        descriptor_info=Mock(side_effect=opened_info),
        open_read_at=Mock(return_value=descriptor),
        reader=Mock(side_effect=lambda _fd: BytesIO(b"wheel bytes")),
        entry_info=Mock(return_value=metadata),
        check_acl=Mock(),
        close=Mock(),
    )
    monkeypatch.setattr(install, "_filesystem", filesystem)

    assert install._read_owned(path, private=True, limit=11) == b"wheel bytes"
    filesystem.open_directory.assert_called_once_with(path.parent)
    filesystem.open_read_at.assert_called_once_with(parent, path.name)
    filesystem.reader.assert_called_once_with(descriptor)
    filesystem.entry_info.assert_called_once_with(parent, path.name)
    filesystem.close.assert_called_once_with(parent)
    for ancestor in parents:
        filesystem.path_info.assert_any_call(ancestor)
        filesystem.check_acl.assert_any_call(ancestor, ancestor=True)
    filesystem.check_acl.assert_any_call(descriptor, ancestor=False)

    filesystem.effective_uid.return_value = 20
    with pytest.raises(LedgerError, match="Unsafe private ledger path"):
        install._read_owned(path, private=True, limit=11)
    filesystem.effective_uid.return_value = 19

    filesystem.check_acl.side_effect = refuse_file_acl
    with pytest.raises(LedgerError, match="Unsafe installer fixture ACL"):
        install._read_owned(path, private=True, limit=11)
    filesystem.check_acl.side_effect = None

    filesystem.entry_info.return_value = SimpleNamespace(
        **{**vars(metadata), "st_ino": 5}
    )
    with pytest.raises(install.InstallError, match="Runtime input changed"):
        install._read_owned(path, private=True, limit=11)

    filesystem.open_read_at.side_effect = FileNotFoundError
    assert install._read_owned(path, private=True, limit=11) is None
    assert filesystem.close.call_count == 5

    parents[path.parent].st_mode = stat.S_IFDIR | 0o700
    parents[path.parent].st_uid = 19
    with install._pin_directory(path.parent, filesystem=filesystem) as pin:
        assert pin.fd == parent
        filesystem.check_acl.assert_any_call(parent, ancestor=False)
        filesystem.path_info.assert_any_call(path.parent)
    assert filesystem.close.call_count == 6


def test_installed_runtime_checks_interpreter_digest_before_any_execution(
    runtime_receipt,
):
    case = runtime_receipt
    case.set_console(install._launcher(case.python, case.site))
    case.receipt["interpreter_sha256"] = "0" * 64

    with pytest.raises(install.InstallError, match="Verified runtime files changed"):
        install._read_runtime(case.ledger, case.directory)

    case.inspect_interpreter.assert_not_called()
    case.probe.assert_not_called()


def test_installed_runtime_detects_changed_launcher_on_disk(runtime_receipt):
    case = runtime_receipt
    case.set_console(install._launcher(case.python, case.site))
    assert install._read_runtime(case.ledger, case.directory) == case.runtime

    case.inspect_interpreter.reset_mock()
    case.probe.reset_mock()
    case.set_console(b"#!/bin/sh\nexit 99\n", update_receipt=False)
    with pytest.raises(install.InstallError, match="Verified runtime files changed"):
        install._read_runtime(case.ledger, case.directory)
    case.inspect_interpreter.assert_not_called()
    case.probe.assert_not_called()


def test_installed_scope_launcher_upgrade_preserves_old_receipt_and_queues(
    project, tmp_path, monkeypatch, launch_control, capsys
):
    from aitm_usage import monitor_registry
    from aitm_usage.monitor_control import ControlInbox, ScopeInboxReader
    from aitm_usage.monitor_scope import Scope
    from aitm_usage.scope_admission import MarkRequest
    from aitm_usage.types import BoundaryKind, ScopeMarker, WorkPhase, encode_marker

    _, ledger, command = project
    interpreter = Path(sys._base_executable).resolve(strict=True)
    first, first_digest = _wheel(tmp_path, "old-launcher")
    second, second_digest = _wheel(tmp_path, "new-launcher")
    assert first_digest != second_digest and first.name == second.name
    generator = install._launcher

    def activate(action, wheel, digest, *, expected=0):
        return command(
            "service",
            action,
            "--wheel",
            wheel,
            "--wheel-sha256",
            digest,
            "--interpreter",
            interpreter,
            expected=expected,
        )

    with monkeypatch.context() as old:
        old.setattr(
            install,
            "_launcher",
            lambda python, site, **kwargs: generator(python, site, legacy=True),
        )
        assert activate("install", first, first_digest)["status"] == "installed"
    previous = launch_control.loaded.program
    previous_directory = previous.parents[2]
    old_receipt = previous_directory / install._RUNTIME
    old_receipt_bytes = old_receipt.read_bytes()
    old_launcher_bytes = previous.read_bytes()
    assert activate("install", first, first_digest)["status"] == "already-active"
    assert old_receipt.read_bytes() == old_receipt_bytes
    assert previous.read_bytes() == old_launcher_bytes

    launch_control.startup = "stale"
    launch_control.fail_digest = second_digest
    failed = activate("upgrade", second, second_digest, expected=1)
    assert failed["status"] == "activation-rolled-back"
    assert launch_control.loaded.program == previous
    assert install._read_runtime(ledger, previous_directory).executable == previous
    assert old_receipt.read_bytes() == old_receipt_bytes

    launch_control.startup = "fresh"
    upgraded = activate("upgrade", second, second_digest)
    assert upgraded["status"] == "upgraded"
    executable = launch_control.loaded.program
    assert executable != previous
    assert command("service", "stop")["status"] == "stopped"
    assert launch_control.loaded is None

    legacy_id, thread_id = UUID(int=1201), UUID(int=1202)
    item = ItemKey(ItemKind.ISSUE, 194)
    marker = ScopeMarker(
        legacy_id,
        Provider.CODEX,
        scopes.session_reference(ledger, Provider.CODEX, str(thread_id)),
        1,
        BoundaryKind.REQUEST,
        ledger.pseudonymize("fixture", "native-boundary"),
        datetime.fromisoformat(CUTOFF) + timedelta(seconds=1),
        item,
        WorkPhase.PLANNING,
        ledger.pseudonymize("fixture", "participant"),
        PROJECT,
        receipt_ref=ledger.pseudonymize("scope-receipt", str(legacy_id)),
    )
    legacy_file = tmp_path / "legacy marker.json"
    legacy_file.write_bytes(encode_marker(marker))
    legacy_file.chmod(0o600)
    legacy_args = [
        "--project",
        str(ledger.root),
        "scope",
        "mark",
        "--marker",
        str(legacy_file),
        "--json",
    ]

    def invoke(program, args, thread=None):
        # The launcher byte and environment tests prove which candidate appears
        # at the CLI boundary. Drive admission here with that observed input.
        with monkeypatch.context() as invocation:
            if program == previous or thread is None:
                invocation.delenv("CODEX_THREAD_ID", raising=False)
            else:
                invocation.setenv("CODEX_THREAD_ID", thread)
            invocation.setattr(sys, "argv", [str(program), *args])
            result = cli.main()
            captured = capsys.readouterr()
        return SimpleNamespace(
            returncode=result,
            stdout=captured.out.encode(),
            stderr=captured.err.encode(),
        )

    assert invoke(previous, legacy_args, str(thread_id)).returncode == 1
    for candidate in (None, "", str(UUID(int=1203))):
        denied = invoke(executable, legacy_args, candidate)
        assert denied.returncode == 1
        assert not (ledger.root / "inbox" / f"{legacy_id}.json").exists()
    accepted = invoke(executable, legacy_args, str(thread_id))
    assert accepted.returncode == 0, accepted.stderr
    assert (
        accepted.stdout
        == f'{{"command_id": "{legacy_id}", "status": "queued"}}\n'.encode()
    )
    assert (ledger.root / "inbox" / f"{legacy_id}.json").exists()

    monkeypatch.setattr(monitor_registry, "_control_root", ledger_module._control_root)
    monitor_root = tmp_path / "control" / "monitor"
    inbox = ControlInbox(monitor_root)
    command_id, grant_id = UUID(int=1204), UUID(int=1205)
    request = tmp_path / "monitor scope request.json"
    request.write_text(
        json.dumps(
            {
                "command_id": str(command_id),
                "grant_id": str(grant_id),
                "scope": {"project_id": str(PROJECT)},
            }
        )
    )
    request.chmod(0o600)
    with monitor_registry.Registry(monitor_root).writer() as writer:
        writer.register_project(
            monitor_registry.ProjectRegistrationRequest(
                PROJECT, str(ledger.root), "Fixture"
            )
        )
        writer.source_evidence()
        reader = ScopeInboxReader(writer, inbox)
        reader.register(grant_id, PROJECT, ("mark",))
        proposal = MarkRequest(command_id, grant_id, Scope(PROJECT))
        reader.advertise(reader.probe(proposal))
        queued = invoke(
            executable,
            ["monitor", "scope", "mark", "--request", str(request), "--json"],
        )
        assert queued.returncode == 0, queued.stderr
        assert (
            queued.stdout
            == f'{{"command_id": "{command_id}", "status": "queued"}}\n'.encode()
        )
        with inbox.publication() as locked:
            (envelope,) = reader.iter_verified(locked)
        assert envelope.body.request == proposal
        assert writer.command_status(command_id) is None
        assert not (monitor_root / "scope-v1.json").exists()


def test_portable_supervisor_reaps_owned_service_across_controllers(
    project, tmp_path, monkeypatch
):
    from aitm_usage.supervisor import ServiceSupervisor
    from aitm_usage.usage_launcher import NativeUsageLauncher

    class ObservedLauncher(NativeUsageLauncher):
        owner = None

        def start_owner(self, directory, label, lease):
            self.owner = super().start_owner(directory, label, lease)
            return self.owner

    _, ledger, _ = project
    wheel, digest = _wheel(tmp_path, "supervised")
    launcher = ObservedLauncher()
    monkeypatch.setattr(
        ServiceSupervisor,
        "_legacy_registration",
        lambda _: tmp_path / "disposable-legacy.plist",
    )
    supervisor = ServiceSupervisor(ledger, launcher=launcher)
    interpreter = Path(sys._base_executable).resolve(strict=True)
    label = supervisor.label
    pid_record = supervisor.plist_directory / f"{label}.pid.json"
    registration = supervisor.plist_directory / f"{label}.plist"

    try:
        receipt = install.install_wheel(
            ledger,
            wheel,
            interpreter,
            supervisor,
            action="install",
            expected_sha256=digest,
        )
        assert receipt.status == "installed"
        observer = ServiceSupervisor(ledger)
        job = observer.job(label)
        assert job.pid == receipt.producer_pid
        assert observer.process(job.pid).executable == interpreter
        assert stat.S_IMODE(registration.stat().st_mode) == 0o600
        assert stat.S_IMODE(pid_record.stat().st_mode) == 0o600
        assert stat.S_IMODE((ledger.root / service.STATUS_NAME).stat().st_mode) == 0o600
    finally:
        try:
            stopped = install.stop_agent(
                ledger, ServiceSupervisor(ledger), uninstall=True
            )
            assert stopped.status == "uninstalled"
        finally:
            if launcher.owner is not None:
                try:
                    assert launcher.owner.wait(timeout=5) == 0
                finally:
                    launcher.stop_child(launcher.owner, 2)

    assert not registration.exists() and not pid_record.exists()
    assert observer.job(label) is None
    with pytest.raises(ProcessLookupError):
        os.kill(job.pid, 0)


@pytest.mark.parametrize("transient", ["missing", "replaced"])
def test_portable_supervisor_retries_transient_owned_pid_record(monkeypatch, transient):
    from aitm_usage import supervisor

    label = "org.aitm.usage.fixture"
    controller = supervisor.ServiceSupervisor.__new__(supervisor.ServiceSupervisor)
    controller.label = label
    controller.plist_directory = Path("/fixture/services")
    monkeypatch.setattr(controller, "_legacy_registration", lambda: None)
    monkeypatch.setattr(supervisor, "_path_exists", lambda _: True)
    monkeypatch.setattr(supervisor, "_pin_directory", lambda _: nullcontext(object()))
    monkeypatch.setattr(
        supervisor, "_lease", Mock(side_effect=supervisor.WriterActive())
    )
    record = supervisor._Launch(
        "a" * 32,
        ("/fixture/aitm-usage", "service", "run", "--project", "/fixture"),
        "/fixture/python",
        pid=41,
        started=datetime.now(UTC),
    )
    first = (
        None
        if transient == "missing"
        else supervisor.LedgerError("PID record replaced")
    )
    read = Mock(side_effect=(first, record))
    sleep = Mock()
    monkeypatch.setattr(supervisor._Launch, "read", read)
    monkeypatch.setattr(supervisor.time, "sleep", sleep)

    assert controller.job(label).pid == 41
    assert read.call_count == 2
    sleep.assert_called_once_with(supervisor._INTERVAL)


def test_portable_supervisor_refuses_stale_pid_without_addressing_a_process(
    monkeypatch,
):
    from aitm_usage import supervisor

    fake_launcher = Mock()
    ledger = SimpleNamespace(
        root=Path("/fixture"), identity=SimpleNamespace(project_id=PROJECT)
    )
    monkeypatch.setattr(
        supervisor, "_guard_path", lambda *_: Path("/fixture/writer.lock")
    )
    controller = supervisor.ServiceSupervisor(ledger, launcher=fake_launcher)
    monkeypatch.setattr(controller, "_legacy_registration", lambda: None)
    monkeypatch.setattr(supervisor, "_path_exists", lambda _: True)
    monkeypatch.setattr(supervisor, "_pin_directory", lambda _: nullcontext(object()))
    monkeypatch.setattr(supervisor, "_lease", lambda _lease: nullcontext())
    stale = supervisor._Launch(
        "a" * 32,
        ("/fixture/aitm-usage", "service", "run", "--project", "/fixture"),
        "/fixture/python",
        pid=41,
        started=datetime.now(UTC),
    )
    monkeypatch.setattr(supervisor._Launch, "read", Mock(return_value=stale))
    publish_stop = Mock()
    monkeypatch.setattr(supervisor, "_publish", publish_stop)
    with pytest.raises(supervisor.InstallError, match="PID record is stale"):
        controller.bootout(controller.label)
    publish_stop.assert_not_called()
    assert not fake_launcher.mock_calls


def test_portable_supervisor_holds_existing_legacy_registration(
    install_policy_ledger, monkeypatch
):
    from aitm_usage import supervisor as managed_service

    ledger = install_policy_ledger
    legacy = Path("/fixture/legacy.plist")
    monkeypatch.setattr(
        managed_service, "_guard_path", lambda *_: Path("/fixture/writer.lock")
    )
    supervisor = managed_service.ServiceSupervisor(ledger)
    monkeypatch.setattr(supervisor, "_legacy_registration", lambda: legacy)
    path_exists = Mock(return_value=True)
    monkeypatch.setattr(managed_service, "_path_exists", path_exists)
    monkeypatch.setattr(install._Agent, "read", lambda agent: b"")
    lifecycle = Mock(side_effect=AssertionError("dry run mutated service state"))
    monkeypatch.setattr(install, "_lifecycle", lifecycle)
    with pytest.raises(install.InstallError, match="legacy LaunchAgent"):
        install.stop_agent(ledger, supervisor, dry_run=True)
    path_exists.assert_called_once_with(legacy)
    lifecycle.assert_not_called()


def test_portable_supervisor_refuses_stop_without_writer_exclusion(
    lifecycle_policy, monkeypatch
):
    from aitm_usage.ledger import WriterActive

    ledger, supervisor = lifecycle_policy
    guard = Mock(side_effect=WriterActive("project writer is active"))
    lease = Mock(side_effect=AssertionError("busy writer reached local lease"))
    sleep = Mock(side_effect=AssertionError("zero timeout entered another retry"))
    monkeypatch.setattr(install, "project_guard", guard)
    monkeypatch.setattr(install, "_lease", lease)
    monkeypatch.setattr(
        install, "time", SimpleNamespace(monotonic=lambda: 0, sleep=sleep)
    )
    monkeypatch.setattr(install, "_STOP_TIMEOUT", 0)
    with pytest.raises(WriterActive, match="project writer is active"):
        install.stop_agent(ledger, supervisor)
    guard.assert_called_once_with(ledger.root, PROJECT)
    lease.assert_not_called()
    sleep.assert_not_called()


def test_portable_supervisor_owner_refuses_a_reaped_child(monkeypatch):
    from aitm_usage import supervisor

    directory = Path("/fixture/service-owner")
    endpoint = directory / "owner"
    record = supervisor._Launch(
        "a" * 32,
        ("/fixture/aitm-usage", "--project", str(directory), "service", "run"),
        "/fixture/python",
        str(endpoint),
        5302,
        datetime(2026, 11, 20, tzinfo=UTC),
    )
    payload = _encode(record, supervisor._Launch).encode()
    child = SimpleNamespace(poll=Mock(side_effect=(None, 0)))

    def matches(address, expected):
        assert address == endpoint
        assert expected == payload
        return supervisor._status_response(child, record) == expected

    transport = Mock()
    transport.status_matches.side_effect = matches
    monkeypatch.setattr(supervisor, "_STATUS", transport)

    assert supervisor._confirms_live_child(record)
    assert not supervisor._confirms_live_child(record)
    assert transport.status_matches.call_count == 2
    assert child.poll.call_count == 2


def test_portable_owner_ignores_previous_stop_token_and_reaps_on_exact_token(
    monkeypatch,
):
    from aitm_usage import supervisor

    root, label, lease_fd = Path("/fixture/services"), "org.aitm.usage.fixture", 12
    custody = Mock()
    pinned = SimpleNamespace(
        fd=13, check=custody.check_directory, filesystem=custody.directory_filesystem
    )
    lease = SimpleNamespace(check=custody.check_lease)
    owner_filesystem = custody.owner_filesystem
    arguments = (
        "/fixture/aitm-usage",
        "--project",
        "/fixture/project",
        "service",
        "run",
    )
    record = supervisor._Launch("a" * 32, arguments, "/fixture/python")
    registration = plistlib.dumps({"ProgramArguments": arguments})
    stop_tokens = iter((b"prior-incarnation", record.incarnation.encode()))

    def read_private(_directory, name):
        if name.endswith(".plist"):
            return registration
        if name.endswith(".stop"):
            return next(stop_tokens)
        assert name.endswith(".disabled")
        return None

    status = Mock()
    status.status_listener.return_value = nullcontext(object())
    launcher = Mock()
    launcher.start_child.return_value = SimpleNamespace(
        pid=42, poll=Mock(return_value=None)
    )

    def unlink(_fd, name):
        if name == f"{label}.stop":
            raise FileNotFoundError(name)

    pinned.filesystem.unlink_entry_at.side_effect = unlink
    monkeypatch.setattr(supervisor, "_filesystem", owner_filesystem)
    validate = Mock()
    monkeypatch.setattr(supervisor, "_validated_path", validate)
    pin_lease = Mock(return_value=lease)
    monkeypatch.setattr(supervisor, "_PinnedPath", pin_lease)
    pin_directory = Mock(return_value=nullcontext(pinned))
    monkeypatch.setattr(supervisor, "_pin_directory", pin_directory)
    monkeypatch.setattr(supervisor, "_read_private", read_private)
    monkeypatch.setattr(
        supervisor, "os", SimpleNamespace(set_inheritable=custody.set_inheritable)
    )
    monkeypatch.setattr(
        supervisor, "signal", SimpleNamespace(signal=Mock(), SIGINT=2, SIGTERM=15)
    )
    monkeypatch.setattr(
        supervisor, "TemporaryDirectory", lambda **_: nullcontext("/fixture/scratch")
    )
    monkeypatch.setattr(supervisor._Launch, "read", Mock(return_value=record))
    publish = Mock()
    monkeypatch.setattr(supervisor._Launch, "publish", publish)
    monkeypatch.setattr(supervisor, "_STATUS", status)

    supervisor._own_child(str(root), label, lease_fd, launcher=launcher)

    launcher.start_child.assert_called_once_with(arguments)
    launcher.stop_child.assert_called_once_with(launcher.start_child.return_value, 4)
    status.serve_status.assert_called_once()
    publish.assert_called_once_with(pinned, label, replace_pending=True)
    assert custody.mock_calls[:3] == [
        call.check_lease(),
        call.owner_filesystem.lock_lease(lease_fd),
        call.set_inheritable(lease_fd, False),
    ]
    lease_path = root / f"{label}.owner.lock"
    validate.assert_called_once_with(
        lease_path, directory=False, filesystem=owner_filesystem
    )
    pin_lease.assert_called_once_with(
        lease_path, lease_fd, False, validate.return_value, owner_filesystem
    )
    pin_directory.assert_called_once_with(root, filesystem=owner_filesystem)
    assert custody.mock_calls[-5:] == [
        call.check_directory(),
        call.directory_filesystem.unlink_entry_at(pinned.fd, f"{label}.stop"),
        call.check_directory(),
        call.directory_filesystem.unlink_entry_at(pinned.fd, f"{label}.pid.json"),
        call.directory_filesystem.sync(pinned.fd),
    ]

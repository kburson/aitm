"""Unit contracts for private backup file handling and publication."""

import errno
import hashlib
import hmac
import json
import os
import sqlite3
import stat
from contextlib import contextmanager, nullcontext
from dataclasses import dataclass, field
from io import BytesIO
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, call
from uuid import UUID

import pytest

from aitm_usage import backup as recovery
from aitm_usage import ledger as storage
from aitm_usage import sqlite_storage
from aitm_usage.host_fs import PrivateFilesystem
from aitm_usage.ledger import Ledger, LedgerError, LedgerIdentity
from aitm_usage.types import LedgerView

_PROJECT = UUID(int=638)
_KEY = bytes(range(32))
_SEQUENCE = 7
_SCHEMA = 1
_IDENTITY = LedgerIdentity(
    _PROJECT, "sha256:" + hashlib.sha256(_KEY).hexdigest(), _SCHEMA
)
_REGISTRATION = b'{"registration":"private fixture"}\n'
_ANCHOR_ID = UUID(int=37)
_PROPOSAL = f"{recovery.ANCHORS_NAME}/{_ANCHOR_ID}.json"
_ATTESTATION = f"{recovery.ANCHORS_NAME}/{_ANCHOR_ID}.3.attested"
_ANCHOR_BYTES = (
    (_PROPOSAL, b"private proposal"),
    (_ATTESTATION, b"commit attestation"),
)
_SNAPSHOT = b"snapshot at sequence seven"
_COMPETITOR = b"other publisher's bytes"
_FILE_BYTES = b"x" * (1024 * 1024) + b"last chunk"


def _write_private(path, contents):
    path.write_bytes(contents)
    path.chmod(0o600)


def _assert_closed(fd):
    with pytest.raises(OSError) as error:
        os.fstat(fd)
    assert error.value.errno == errno.EBADF


@pytest.fixture
def private_root(tmp_path, monkeypatch):
    root = tmp_path.resolve()
    root.chmod(0o700)
    outer = {parent: (-1, index) for index, parent in enumerate(reversed(root.parents))}

    def ancestry(path, *, directory, allow_missing=False, filesystem=None):
        assert path.is_relative_to(root), f"unexpected path outside test root: {path}"
        assert ".." not in path.parts
        identities = []
        for item in (*reversed(path.parents), path):
            if item in outer:
                identities.append(outer[item])
                continue
            try:
                info = item.lstat()
            except FileNotFoundError:
                if allow_missing:
                    break
                raise LedgerError("Pinned private test path disappeared") from None
            storage._private(info, directory=item != path or directory)
            identities.append((info.st_dev, info.st_ino))
        return tuple(identities)

    def acl(target, *, ancestor=False):
        if isinstance(target, int):
            os.fstat(target)
        else:
            assert target.is_relative_to(root), f"unexpected ACL path: {target}"

    monkeypatch.setattr(storage, "_validated_path", ancestry)
    monkeypatch.setattr(recovery, "_validated_path", ancestry)
    filesystem = Mock(wraps=storage._filesystem)
    filesystem.check_acl = acl
    monkeypatch.setattr(storage, "_filesystem", filesystem)
    return root


@pytest.mark.parametrize(
    "path",
    [Path("relative"), Path("/project/../alias"), Path("/")],
    ids=["relative", "parent-component", "root"],
)
def test_backup_rejects_noncanonical_destination_before_opening_store(
    private_root, monkeypatch, path
):
    def unexpected_pin(path):
        pytest.fail(f"invalid destination reached store pin: {path}")

    monkeypatch.setattr(recovery, "_pin_directory", unexpected_pin)
    live = Ledger(private_root / "live", _IDENTITY, _KEY)
    with pytest.raises(recovery.BackupError, match="absolute canonical backup path"):
        recovery.backup(live, path)
    assert list(private_root.iterdir()) == []


@pytest.mark.parametrize(
    "case", ["stable", "public", "replaced-inode", "changed-metadata"]
)
def test_copy_file_checks_descriptor_and_final_name(monkeypatch, case):
    destination = Path("/fixture/copy")
    filesystem = Mock(spec=PrivateFilesystem)
    pin = SimpleNamespace(fd=20, check=Mock(), filesystem=filesystem)
    events = []
    source = BytesIO(_FILE_BYTES)
    info = {
        "st_dev": 5,
        "st_ino": 7,
        "st_mode": 0o100644 if case == "public" else 0o100600,
        "st_uid": 101,
        "st_nlink": 1,
        "st_size": len(_FILE_BYTES),
        "st_mtime_ns": 100,
        "st_ctime_ns": 200,
    }

    class Destination(BytesIO):
        def flush(self):
            events.append(("flush", self.getvalue()))

        def close(self):
            if not self.closed:
                events.append("destination closed")
            super().close()

    output = Destination()
    filesystem.open_read_at.return_value = 21
    filesystem.create_file.return_value = 22
    filesystem.effective_uid.return_value = 101
    filesystem.reader.return_value = source
    filesystem.writer.return_value = output
    filesystem.descriptor_info.side_effect = {
        21: SimpleNamespace(**info),
        22: SimpleNamespace(st_mode=0o100600, st_uid=101, st_nlink=1),
    }.__getitem__
    filesystem.sync.side_effect = lambda fd: events.append(("sync", fd))

    def entry_info(fd, name):
        assert (fd, name) == (20, "key")
        events.append("entry checked")
        current = dict(info)
        if case == "replaced-inode":
            current["st_ino"] += 1
        if case == "changed-metadata":
            current["st_mtime_ns"] += 1
        return SimpleNamespace(**current)

    filesystem.entry_info.side_effect = entry_info
    unselected = Mock(spec=PrivateFilesystem)
    monkeypatch.setattr(recovery, "_filesystem", unselected)

    if case == "stable":
        assert recovery._copy_file(pin, "key", destination) == (
            hashlib.sha256(_FILE_BYTES).hexdigest()
        )
    elif case == "public":
        with pytest.raises(LedgerError, match="Unsafe private"):
            recovery._copy_file(pin, "key", destination)
    else:
        with pytest.raises(recovery.BackupError, match="changed during copy"):
            recovery._copy_file(pin, "key", destination)

    filesystem.open_read_at.assert_called_once_with(20, "key")
    assert source.closed
    assert unselected.mock_calls == []
    assert pin.check.call_count == (2 if case == "stable" else 1)
    if case == "public":
        filesystem.create_file.assert_not_called()
        filesystem.check_acl.assert_not_called()
        assert events == []
    else:
        filesystem.create_file.assert_called_once_with(destination)
        assert filesystem.check_acl.call_args_list == [
            call(21, ancestor=False),
            call(22, ancestor=False),
        ]
        assert events == [
            ("flush", _FILE_BYTES),
            ("sync", 22),
            "destination closed",
            "entry checked",
        ]


@pytest.mark.parametrize("kind", ["regular", "symlink"])
def test_create_file_never_replaces_existing_private_bytes(private_root, kind):
    original = private_root / "original"
    _write_private(original, _COMPETITOR)
    target = original
    if kind == "symlink":
        target = private_root / "link"
        target.symlink_to(original)
    with pytest.raises(FileExistsError):
        with recovery._create_file(target):
            pytest.fail("existing entry was opened for output")
    assert original.read_bytes() == _COMPETITOR
    if kind == "symlink":
        assert target.is_symlink()


@pytest.mark.parametrize("case", ["existing", "missing-parent", "parent-replaced"])
def test_publication_parent_closes_wrong_descriptor_and_preserves_destination(
    private_root, monkeypatch, case
):
    store = private_root / "live-store"
    store.mkdir(mode=0o700)
    parent = private_root / "parent"
    replacement = private_root / "replacement"
    replacement.mkdir(mode=0o700)
    marker = replacement / "marker"
    _write_private(marker, _COMPETITOR)
    destination = parent / "export"
    if case != "missing-parent":
        parent.mkdir(mode=0o700)
    if case == "existing":
        destination.mkdir(mode=0o700)
        _write_private(destination / "marker", _COMPETITOR)
    opened = []

    native = PrivateFilesystem()

    def open_parent(path):
        assert path == parent
        original = parent.with_name("original-parent")
        parent.rename(original)
        replacement.rename(parent)
        fd = native.open_directory(path)
        opened.append(fd)
        return fd

    monkeypatch.setattr(
        recovery, "_filesystem", Mock(wraps=native, open_directory=open_parent)
    )
    reason = "parent changed" if case == "parent-replaced" else "must be new"
    with recovery._pin_directory(store) as pin:
        with pytest.raises(recovery.BackupError, match=reason):
            with recovery._publication_parent(destination, pin):
                pytest.fail("unsafe parent yielded a descriptor")
    if case == "parent-replaced":
        (fd,) = opened
        _assert_closed(fd)
        marker = parent / "marker"
    else:
        assert not opened
    assert marker.read_bytes() == _COMPETITOR
    if case == "existing":
        assert (destination / "marker").read_bytes() == _COMPETITOR
    else:
        assert not destination.exists()


def test_publication_parent_refuses_destination_inside_live_store(
    private_root, monkeypatch
):
    store = private_root / "live-store"
    store.mkdir(mode=0o700)
    destination = store / "export"

    def open_parent(*args, **kwargs):
        pytest.fail("overlapping destination reached parent open")

    monkeypatch.setattr(
        recovery,
        "_filesystem",
        Mock(wraps=PrivateFilesystem(), open_directory=open_parent),
    )
    with recovery._pin_directory(store) as pin:
        with pytest.raises(
            recovery.BackupError, match="overlaps a replaceable directory"
        ):
            with recovery._publication_parent(destination, pin):
                pytest.fail("overlapping destination yielded a descriptor")

    assert not destination.exists()


@dataclass
class _SnapshotConnection:
    path: Path
    closed: bool = False

    def close(self):
        self.closed = True


class _Reader:
    def execute(self, sql):
        assert sql == "SELECT COALESCE(MAX(sequence), 0) FROM commits"
        return SimpleNamespace(fetchone=lambda: (_SEQUENCE,))

    def backup(self, copy):
        assert not copy.closed
        assert stat.S_IMODE(copy.path.stat().st_mode) == 0o600
        assert copy.path.read_bytes() == b""
        copy.path.write_bytes(_SNAPSHOT)


@dataclass
class _Publication:
    live: Ledger
    destination: Path
    case: str
    connections: list[_SnapshotConnection] = field(default_factory=list)
    move_attempts: list[tuple[str, str]] = field(default_factory=list)
    observed_manifest: bytes | None = None
    manifest_conflict: bytes | None = None
    filesystem: Mock | None = None


def _fixture_manifest(*, with_anchor=False):
    files = {
        "registration.json": _REGISTRATION,
        "state/pseudonym.key": _PROJECT.bytes + _KEY,
        "state/usage.sqlite3": _SNAPSHOT,
    }
    if with_anchor:
        files.update(_ANCHOR_BYTES)
    body = {
        "format": "aitm-usage.backup/v1",
        "project_id": str(_PROJECT),
        "key_id": _IDENTITY.key_id,
        "schema_version": _SCHEMA,
        "sequence": _SEQUENCE,
        "files": {
            name: hashlib.sha256(data).hexdigest() for name, data in files.items()
        },
    }
    canonical = json.dumps(body, sort_keys=True, separators=(",", ":")) + "\n"
    digest = hmac.digest(
        _KEY,
        b"aitm-usage/source-ref/v1\0"
        + _PROJECT.bytes
        + b"collector-backup-manifest\0"
        + canonical.encode(),
        "sha256",
    )
    tag = hmac.digest(
        _KEY, b"aitm-usage/source-proof/v1\0" + _PROJECT.bytes + digest, "sha256"
    )
    body["proof"] = f"hmac-sha256:{digest.hex()}:{tag.hex()}"
    manifest = (json.dumps(body, sort_keys=True, separators=(",", ":")) + "\n").encode()
    return files, manifest


@pytest.fixture
def publication(private_root, monkeypatch, request):
    case = request.param
    live = Ledger(private_root / "live", _IDENTITY, _KEY)
    live.root.mkdir(mode=0o700)
    live_store = live.database_path.parent
    live_store.mkdir(mode=0o700)
    _write_private(live.database_path, b"unmodified live database")
    for suffix in ("-wal", "-shm"):
        _write_private(live_store / (recovery.DATABASE_NAME + suffix), b"live-sidecar")
    key = b"z" * 32 if case == "key-changed" else _KEY
    _write_private(live_store / recovery.KEY_NAME, _PROJECT.bytes + key)
    _write_private(live.root / recovery.REGISTRATION_NAME, _REGISTRATION)
    if case == "success-with-anchor":
        (live.root / recovery.ANCHORS_NAME).mkdir(mode=0o700)
        for name, data in _ANCHOR_BYTES:
            _write_private(live.root / name, data)
    destination = private_root / "export"
    result = _Publication(live, destination, case)
    expected_parent = destination.parent.stat()

    def check_stage(root):
        assert root.name == "snapshot"
        assert root.parent.parent == private_root
        assert root.parent.name.startswith(".usage-backup-")

    def connect(target, *, uri):
        location, separator, query = target.partition("?")
        assert uri and separator and query == "mode=rw"
        path = Path.from_uri(location)
        check_stage(path.parent.parent)
        assert path.name == recovery.DATABASE_NAME
        if case == "sqlite-error":
            raise sqlite3.OperationalError("snapshot connection is unavailable")
        connection = _SnapshotConnection(path)
        result.connections.append(connection)
        return connection

    def reader(ledger):
        assert ledger == live
        assert ledger._read_filesystem is result.filesystem
        return nullcontext(_Reader())

    def candidate(root, identity, *, staged):
        assert staged.filesystem is result.filesystem
        check_stage(root)
        assert identity == _IDENTITY
        database = root / recovery._DATABASE
        assert database.read_bytes() == _SNAPSHOT
        for suffix in ("-wal", "-shm"):
            _write_private(database.with_suffix(".sqlite3" + suffix), b"staged-sidecar")
        _write_private(root / recovery.LOCK_NAME, b"staged-lock")
        return Ledger(root, identity, _KEY)

    def as_of(ledger):
        check_stage(ledger.root)
        sequence = _SEQUENCE + (case == "cutoff-changed")
        return LedgerView(_PROJECT, sequence, (), ())

    def load_registration(ledger):
        check_stage(ledger.root)
        assert (ledger.root / "registration.json").read_bytes() == _REGISTRATION

    native = recovery._filesystem
    handles = {}
    directories = {}

    def issue(fd):
        token = object()
        handles[token] = fd
        return token

    def open_directory(path):
        token = issue(native.open_directory(path))
        directories[token] = path
        return token

    def close(token):
        native.close(handles.pop(token))
        directories.pop(token, None)

    @contextmanager
    def stream(token, opener):
        try:
            with opener(handles[token]) as file:
                yield file
        finally:
            del handles[token]

    def publish_entry(source_fd, source, target_fd, name):
        if source == "snapshot":
            return move_snapshot(handles[source_fd], source, handles[target_fd], name)
        assert source_fd is target_fd
        directory = directories[source_fd]
        if directory.name == recovery.ANCHORS_NAME:
            check_stage(directory.parent)
            assert case == "success-with-anchor"
            assert name in {Path(item).name for item, _ in _ANCHOR_BYTES}
        else:
            check_stage(directory)
            assert name in ("manifest.json", "registration.json")
        target = directory / name
        if name == "manifest.json":
            result.observed_manifest = (directory / source).read_bytes()
            if case == "manifest-exists":
                _write_private(target, _COMPETITOR)
        published = native.publish_noreplace(
            handles[source_fd], source, handles[target_fd], name
        )
        if not published:
            result.manifest_conflict = target.read_bytes()
            return False
        if name == "manifest.json":
            changed_paths = {
                "snapshot-changed": directory,
                "store-changed": directory / recovery.STORE_NAME,
            }
            if case in changed_paths:
                changed_paths[case].chmod(0o755)
        return True

    def move_snapshot(source_fd, source, parent, name):
        result.move_attempts.append((source, name))
        assert (source, name) == ("snapshot", destination.name)
        assert os.path.samestat(os.fstat(parent), expected_parent)
        (work,) = private_root.glob(".usage-backup-*")
        assert os.path.samestat(os.fstat(source_fd), work.stat())
        if case == "native-error":
            raise recovery.HostFilesystemError("no supported native operation")
        snapshot = work / source
        assert (snapshot / "manifest.json").read_bytes() == result.observed_manifest
        if case in ("competing-publication", "published-path-changed"):
            destination.mkdir(mode=0o700)
            _write_private(destination / "competitor", _COMPETITOR)
            return case == "published-path-changed"
        snapshot.rename(destination)
        return True

    def parent_fstat(fd):
        info = os.fstat(fd)
        if (
            case == "parent-changed"
            and result.observed_manifest is not None
            and os.path.samestat(info, expected_parent)
        ):
            return live.root.stat()
        return info

    if case == "success-with-anchor":
        # Anchor selection has its own tests. Keep authority copying and hashing real.
        def authority_names(ledger, view):
            check_stage(ledger.root)
            assert view.sequence == _SEQUENCE
            return (recovery.REGISTRATION_NAME, _PROPOSAL, _ATTESTATION)

        monkeypatch.setattr(recovery, "_authority_names", authority_names)

    if case == "staging-changed":
        check_pin = storage._PinnedPath.check

        def check(pin):
            if result.observed_manifest is not None and pin.path.name.startswith(
                ".usage-backup-"
            ):
                raise LedgerError("Staging pin changed")
            check_pin(pin)

        monkeypatch.setattr(storage._PinnedPath, "check", check)

    if case == "overlap-at-recheck":
        validated_path = recovery._validated_path

        def observe_ancestry(path, *, directory, allow_missing=False, filesystem=None):
            if path == destination and result.observed_manifest is not None:
                path = live_store / destination.name
            return validated_path(
                path,
                directory=directory,
                allow_missing=allow_missing,
                filesystem=filesystem,
            )

        monkeypatch.setattr(recovery, "_validated_path", observe_ancestry)

    monkeypatch.setattr(
        sqlite_storage, "sqlite3", SimpleNamespace(connect=connect, Error=sqlite3.Error)
    )
    monkeypatch.setattr(Ledger, "reader", reader)
    monkeypatch.setattr(Ledger, "as_of", as_of)
    monkeypatch.setattr(recovery, "_candidate", candidate)
    monkeypatch.setattr(recovery, "load_registration", load_registration)
    result.filesystem = Mock(
        wraps=native,
        open_directory=open_directory,
        open_read=lambda path: issue(native.open_read(path)),
        open_read_at=lambda fd, name: issue(native.open_read_at(handles[fd], name)),
        create_file_at=lambda fd, name: issue(native.create_file_at(handles[fd], name)),
        reader=lambda fd: stream(fd, native.reader),
        writer=lambda fd: stream(fd, native.writer),
        descriptor_info=lambda fd: parent_fstat(handles[fd]),
        check_acl=lambda path, *, ancestor=False: native.check_acl(
            handles.get(path, path), ancestor=ancestor
        ),
        enforce_file_mode=lambda fd: native.enforce_file_mode(handles[fd]),
        close=close,
        sync=lambda fd: native.sync(handles[fd]),
        entry_info=lambda fd, name: native.entry_info(handles[fd], name),
        make_directory_at=lambda fd, name: native.make_directory_at(handles[fd], name),
        unlink_entry_at=lambda fd, name: native.unlink_entry_at(handles[fd], name),
        staging_directory_at=lambda fd, *, prefix: native.staging_directory_at(
            handles[fd], prefix=prefix
        ),
        publish_noreplace=publish_entry,
    )
    monkeypatch.setattr(recovery, "_filesystem", result.filesystem)
    yield result
    assert not handles


@pytest.mark.parametrize(
    "publication", ["success", "success-with-anchor"], indirect=True
)
def test_backup_publishes_exact_snapshot_authority_manifest_and_receipt(
    publication, monkeypatch
):
    monkeypatch.setattr(recovery, "_filesystem", object())
    receipt = recovery.backup(
        publication.live, publication.destination, filesystem=publication.filesystem
    )

    files, manifest = _fixture_manifest(
        with_anchor=publication.case == "success-with-anchor"
    )
    expected = {**files, "manifest.json": manifest}
    assert {
        str(path.relative_to(publication.destination)): path.read_bytes()
        for path in publication.destination.rglob("*")
        if path.is_file()
    } == expected
    assert receipt.as_dict() == {
        "project_id": str(_PROJECT),
        "key_id": _IDENTITY.key_id,
        "schema_version": _SCHEMA,
        "sequence": _SEQUENCE,
        "manifest_sha256": hashlib.sha256(manifest).hexdigest(),
    }
    (connection,) = publication.connections
    assert connection.closed
    assert publication.observed_manifest == manifest
    assert publication.move_attempts == [("snapshot", "export")]
    assert publication.live.database_path.read_bytes() == b"unmodified live database"
    assert not list(publication.destination.parent.glob(".usage-backup-*"))


@pytest.mark.parametrize(
    ("publication", "message"),
    [
        ("key-changed", "pseudonym key changed"),
        ("cutoff-changed", "snapshot cutoff changed"),
        ("sqlite-error", "Invalid private backup source or destination"),
        ("manifest-exists", "manifest staging already exists"),
        ("staging-changed", "Invalid private backup source or destination"),
        ("snapshot-changed", "Invalid private backup source or destination"),
        ("store-changed", "Invalid private backup source or destination"),
        ("parent-changed", "destination parent changed"),
        ("overlap-at-recheck", "overlaps a replaceable directory"),
        ("native-error", "Unable to publish private backup"),
        ("competing-publication", "Unable to publish private backup"),
        ("published-path-changed", "Published backup path changed"),
    ],
    indirect=["publication"],
)
def test_backup_refusal_leaves_no_export_and_preserves_competing_bytes(
    publication, message
):
    with pytest.raises(recovery.BackupError, match=message):
        recovery.backup(publication.live, publication.destination)

    case = publication.case
    assert not list(publication.destination.parent.glob(".usage-backup-*"))
    assert publication.live.database_path.read_bytes() == b"unmodified live database"
    assert (publication.live.root / "registration.json").read_bytes() == _REGISTRATION
    if case in ("key-changed", "cutoff-changed", "sqlite-error"):
        assert publication.observed_manifest is None
    else:
        assert publication.observed_manifest == _fixture_manifest()[1]
    if case in ("key-changed", "sqlite-error"):
        assert publication.connections == []
    else:
        (connection,) = publication.connections
        assert connection.closed
    if case == "manifest-exists":
        assert publication.manifest_conflict == _COMPETITOR
    if case in ("competing-publication", "published-path-changed"):
        assert [path.name for path in publication.destination.iterdir()] == [
            "competitor"
        ]
        assert (publication.destination / "competitor").read_bytes() == _COMPETITOR
    else:
        assert not publication.destination.exists()
    if case in ("native-error", "competing-publication", "published-path-changed"):
        assert publication.move_attempts == [("snapshot", "export")]
    else:
        assert publication.move_attempts == []


@pytest.mark.parametrize("native_error", [False, True], ids=["succeeds", "refuses"])
def test_swap_store_syncs_both_parents_only_after_native_exchange(
    private_root, monkeypatch, native_error
):
    project = private_root / "project"
    staging = private_root / "staging"
    project.mkdir(mode=0o700)
    staging.mkdir(mode=0o700)
    contents = {project: b"current", staging: b"candidate"}
    syncs = []

    def exchange(from_fd, from_name, to_fd, to_name):
        assert (from_fd, from_name) == (staged.fd, "state")
        assert (to_fd, to_name) == (live.fd, "state")
        if native_error:
            raise recovery.HostFilesystemError("native exchange rejected")
        contents[project], contents[staging] = contents[staging], contents[project]

    def fsync(fd):
        assert contents == {project: b"candidate", staging: b"current"}
        syncs.append(fd)

    monkeypatch.setattr(
        recovery,
        "_filesystem",
        Mock(wraps=recovery._filesystem, exchange_entries=exchange, sync=fsync),
    )
    with (
        recovery._pin_directory(project) as live,
        recovery._pin_directory(staging) as staged,
    ):
        if native_error:
            with pytest.raises(recovery.BackupError, match="atomically replace"):
                recovery._swap_store(live, staged, ((1, 1), (1, 2)))
            assert contents == {project: b"current", staging: b"candidate"}
            assert syncs == []
        else:
            recovery._swap_store(live, staged, ((1, 1), (1, 2)))
            assert contents == {project: b"candidate", staging: b"current"}
            assert sorted(syncs) == sorted((staged.fd, live.fd))

"""Unit coverage for validating recovery candidates and their exact authority."""

import hashlib
import hmac
import json
import os
import sqlite3
from contextlib import contextmanager, nullcontext
from dataclasses import dataclass, field, replace
from io import BytesIO
from pathlib import Path
from types import SimpleNamespace
from uuid import UUID

import pytest

from aitm_usage import backup, service
from aitm_usage.ledger import Ledger, LedgerError, LedgerIdentity
from aitm_usage.types import (
    CommandDigest,
    CommandReceipt,
    InboxCommand,
    ItemKey,
    ItemKind,
    ItemParent,
    LedgerView,
    MarkerDisposition,
    Revision,
    SourceAnchor,
    SourceAnchorCommand,
    _decode,
)

PROJECT = UUID(int=638)
ANCHOR = UUID(int=639)
SECRET = bytes(range(32))
KEY_ID = "sha256:" + hashlib.sha256(SECRET).hexdigest()
IDENTITY = LedgerIdentity(PROJECT, KEY_ID, 3)
SEQUENCE = 17
ANCHOR_COMMIT = 11
SOURCE = Path("/fixture/bundle")
STAGING = Path("/fixture/staging")
PROJECT_ROOT = Path("/fixture/project")
MANIFEST = SOURCE / "manifest.json"
SOURCE_STORE = SOURCE / "state"
STAGED_STORE = STAGING / "state"
ANCHORS = Path("source-anchors")
PROPOSAL = ANCHORS / f"{ANCHOR}.json"
ATTESTATION = ANCHORS / f"{ANCHOR}.{ANCHOR_COMMIT}.attested"
REGISTRATION = Path("registration.json")
DATABASE = Path("state/usage.sqlite3")
KEY = Path("state/pseudonym.key")
HEAD = "SELECT COALESCE(MAX(sequence), 0) FROM commits"
INTEGRITY = "PRAGMA integrity_check"
FOREIGN_KEYS = "PRAGMA foreign_key_check"
CHECKPOINT = "PRAGMA wal_checkpoint(TRUNCATE)"


def canonical(data):
    return json.dumps(data, sort_keys=True, separators=(",", ":")).encode()


@dataclass(frozen=True)
class Rows:
    values: tuple[tuple, ...] = ()

    def fetchone(self):
        return next(iter(self.values), None)

    def fetchall(self):
        return list(self.values)


@dataclass
class CandidateStorage:
    results: dict[str, Rows] = field(
        default_factory=lambda: {
            HEAD: Rows(((SEQUENCE,),)),
            INTEGRITY: Rows((("ok",),)),
            FOREIGN_KEYS: Rows(),
            CHECKPOINT: Rows(((0, 0, 0),)),
        }
    )
    events: list[str | tuple[str, LedgerIdentity | int]] = field(default_factory=list)
    reopened: LedgerIdentity | None = None
    invalid_records: str | None = None

    def execute(self, sql):
        self.events.append(sql)
        return self.results[sql]

    def monitor(self, ledger, sequence):
        assert ledger.identity.schema_version in (2, 3)
        self.events.append(("monitor", sequence))
        if self.invalid_records == "monitor":
            raise LedgerError("Invalid monitor history")

    def delivery(self, ledger):
        assert ledger.identity.schema_version == 3
        self.events.append("delivery")
        if self.invalid_records == "delivery":
            raise LedgerError("Invalid delivery receipts")


@pytest.fixture
def candidate_storage(monkeypatch):
    state = CandidateStorage()

    @contextmanager
    def create(path):
        assert path == STAGING / "writer.lock"
        state.events.append("lock")
        yield BytesIO()

    def check(path):
        assert path == STAGING / DATABASE
        state.events.append("database")

    @contextmanager
    def connection(path, *, write):
        assert path == STAGING / DATABASE
        assert write is True
        try:
            yield state
        finally:
            state.events.append("closed")

    def validate(conn, identity):
        assert conn is state
        state.events.append(("validate", identity))

    def check_sidecars(root):
        assert root == STAGING
        state.events.append("sidecars")

    def sync(store):
        assert store == STAGED_STORE
        state.events.append("sync")

    def open_ledger(root, project_id):
        assert root == STAGING and project_id == PROJECT
        state.events.append("reopen")
        return Ledger(root, state.reopened or IDENTITY, SECRET)

    monkeypatch.setattr(backup, "_create_file", create)
    monkeypatch.setattr(backup, "_check_path", check)
    monkeypatch.setattr(backup, "_connection", connection)
    monkeypatch.setattr(backup, "_validate_identity", validate)
    monkeypatch.setattr(backup, "_state_files", check_sidecars)
    monkeypatch.setattr(backup, "_sync_directory", sync)
    monkeypatch.setattr(Ledger, "open", staticmethod(open_ledger))
    monkeypatch.setattr(
        Ledger,
        "monitor_as_of",
        lambda ledger, sequence: state.monitor(ledger, sequence),
    )
    monkeypatch.setattr(
        Ledger, "_validate_delivery_receipts", lambda ledger: state.delivery(ledger)
    )
    return state


@pytest.mark.parametrize(
    ("query", "rows", "message", "queries"),
    [
        (
            INTEGRITY,
            Rows((("ok",), ("row 5 missing from index",))),
            "Invalid backup database integrity",
            [HEAD, INTEGRITY],
        ),
        (
            FOREIGN_KEYS,
            Rows((("revisions", 5, "commits", 0),)),
            "Invalid backup database integrity",
            [HEAD, INTEGRITY, FOREIGN_KEYS],
        ),
        (
            CHECKPOINT,
            Rows(((1, 12, 3),)),
            "Unable to prepare clean restore sidecars",
            [HEAD, INTEGRITY, FOREIGN_KEYS, CHECKPOINT],
        ),
        (
            CHECKPOINT,
            Rows(((0, 12, 12),)),
            "Unable to prepare clean restore sidecars",
            [HEAD, INTEGRITY, FOREIGN_KEYS, CHECKPOINT],
        ),
    ],
    ids=["damaged-page", "foreign-key-violation", "busy-checkpoint", "not-truncated"],
)
def test_candidate_refuses_invalid_sqlite_results(
    candidate_storage, query, rows, message, queries
):
    candidate_storage.results[query] = rows

    with pytest.raises(backup.BackupError, match=message):
        backup._candidate(STAGING, IDENTITY)

    assert candidate_storage.events == [
        "lock",
        "database",
        ("validate", IDENTITY),
        *queries,
        "closed",
    ]


def test_candidate_refuses_identity_changed_after_checkpoint(candidate_storage):
    candidate_storage.reopened = replace(IDENTITY, key_id="sha256:" + "0" * 64)

    with pytest.raises(backup.BackupError, match="project or key identity mismatch"):
        backup._candidate(STAGING, IDENTITY)

    assert candidate_storage.events[-4:] == ["closed", "sidecars", "sync", "reopen"]


@pytest.mark.parametrize(
    ("schema", "logical_checks"),
    [(1, []), (2, [("monitor", SEQUENCE)]), (3, [("monitor", SEQUENCE), "delivery"])],
    ids=["legacy", "monitor", "delivery"],
)
def test_candidate_returns_only_after_schema_checks(
    candidate_storage, schema, logical_checks
):
    identity = replace(IDENTITY, schema_version=schema)
    candidate_storage.reopened = identity

    result = backup._candidate(STAGING, identity)

    assert result == Ledger(STAGING, identity, SECRET)
    assert candidate_storage.events == [
        "lock",
        "database",
        ("validate", identity),
        HEAD,
        INTEGRITY,
        FOREIGN_KEYS,
        CHECKPOINT,
        "closed",
        "sidecars",
        "sync",
        "reopen",
        *logical_checks,
    ]


@pytest.mark.parametrize("records", ["monitor", "delivery"])
def test_candidate_refuses_invalid_schema_specific_records(candidate_storage, records):
    candidate_storage.invalid_records = records

    with pytest.raises(LedgerError, match=f"Invalid {records}"):
        backup._candidate(STAGING, IDENTITY)

    expected = [("monitor", SEQUENCE)]
    if records == "delivery":
        expected.append("delivery")
    assert candidate_storage.events[-(len(expected) + 2) :] == [
        "sync",
        "reopen",
        *expected,
    ]


def manifest_bytes(files):
    body = {
        "format": "aitm-usage.backup/v3",
        "project_id": str(PROJECT),
        "key_id": KEY_ID,
        "schema_version": 3,
        "sequence": SEQUENCE,
        "files": {
            str(name): hashlib.sha256(value).hexdigest()
            for name, value in files.items()
        },
    }
    # Derive the recorded HMAC independently of backup and Ledger.pseudonymize.
    digest = hmac.digest(
        SECRET,
        b"aitm-usage/source-ref/v1\0"
        + PROJECT.bytes
        + b"collector-backup-manifest\0"
        + canonical(body)
        + b"\n",
        "sha256",
    )
    tag = hmac.digest(
        SECRET, b"aitm-usage/source-proof/v1\0" + PROJECT.bytes + digest, "sha256"
    )
    return (
        canonical({**body, "proof": f"hmac-sha256:{digest.hex()}:{tag.hex()}"}) + b"\n"
    )


@dataclass(frozen=True)
class Directory:
    path: Path
    fs: "BundleStorage"

    @property
    def fd(self):
        return self.fs.descriptors.index(self.path) + 10

    def check(self):
        if self.path not in self.fs.directories or (
            self.fs.published and self.path == self.fs.replaced_after_publish
        ):
            raise LedgerError(f"Fixture pinned directory changed: {self.path}")


@dataclass
class BundleStorage:
    view: LedgerView
    files: dict[Path, bytes]
    commits: dict[Revision, int]
    directories: set[Path]
    descriptors: list[Path] = field(default_factory=list)
    reads: list[Path] = field(default_factory=list)
    commit_reads: list[tuple[Revision, int]] = field(default_factory=list)
    published: list[Path] = field(default_factory=list)
    manifest_limits: list[int] = field(default_factory=list)
    replaced_after_publish: Path | None = None
    manifest_metadata: dict[str, int] = field(default_factory=dict)
    manifest_acl_refused: bool = False

    def pin(self, path):
        assert path in self.directories
        if path not in self.descriptors:
            self.descriptors.append(path)
        return nullcontext(Directory(path, self))

    def child(self, parent, name, *, create):
        assert parent.fs is self
        assert name in {"state", "source-anchors"}
        path = parent.path / name
        if create:
            assert path.parent == STAGING
            self.directories.add(path)
        if path not in self.directories:
            return nullcontext(None)
        return self.pin(path)

    def temporary(self, *, prefix, dir):
        assert (prefix, dir) == (".verify-backup-", PROJECT_ROOT)
        return nullcontext(str(STAGING))

    def create_store(self, staging):
        assert staging == STAGING and STAGED_STORE not in self.directories
        self.directories.add(STAGED_STORE)
        return STAGED_STORE

    def listdir(self, fd):
        path = self.descriptors[fd - 10]
        return [
            item.name
            for item in self.files.keys() | self.directories
            if item.parent == path
        ]

    def copy(self, directory, name, destination):
        assert directory.path == SOURCE_STORE and destination == STAGED_STORE / name
        assert name in {DATABASE.name, KEY.name}
        source = directory.path / name
        self.reads.append(source)
        self.files[destination] = self.files[source]
        return hashlib.sha256(self.files[destination]).hexdigest()

    def read(self, directory, name):
        assert "/" not in name
        path = directory.path / name
        self.reads.append(path)
        return self.files.get(path)

    def publish(self, directory, name, value):
        assert directory.fs is self
        assert directory.path in {STAGING, STAGING / ANCHORS}
        assert "/" not in name
        path = directory.path / name
        self.published.append(path)
        if path in self.files:
            return False
        self.files[path] = value
        return True

    def open_manifest(self, name, flags, *, dir_fd):
        assert name == MANIFEST.name and self.descriptors[dir_fd - 10] == SOURCE
        assert flags == os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK
        self.reads.append(MANIFEST)
        return 71

    def manifest_stream(self, fd, mode):
        assert (fd, mode) == (71, "rb")
        storage = self

        class ObservedStream(BytesIO):
            def read(self, size=-1):
                storage.manifest_limits.append(size)
                return super().read(size)

        return ObservedStream(self.files[MANIFEST])

    def manifest_stat(self, fd):
        assert fd == 71
        metadata = {"st_mode": 0o100600, "st_nlink": 1, "st_uid": os.geteuid()}
        return SimpleNamespace(**(metadata | self.manifest_metadata))

    def check_manifest_acl(self, fd):
        assert fd == 71
        if self.manifest_acl_refused:
            raise LedgerError("Fixture manifest ACL denied")

    def execute(self, sql, parameters):
        assert "JOIN commits" in sql and "r.sequence <= ?" in sql
        key, revision, payload, cutoff = parameters
        entry = _decode(payload, Revision)
        assert (entry.key.value, entry.revision) == (key, revision)
        self.commit_reads.append((entry, cutoff))
        sequence = self.commits.get(entry)
        return (
            Rows(((sequence,),))
            if sequence is not None and sequence <= cutoff
            else Rows()
        )


def receipt_revision(ledger, payload, disposition=MarkerDisposition.ACCEPTED):
    command = InboxCommand(payload.command_id, PROJECT, payload)
    ref = ledger.pseudonymize("inbox-command", str(payload.command_id))
    return Revision(
        ref, 1, CommandReceipt(command, ledger.validate_command(command), disposition)
    )


@dataclass(frozen=True)
class BundleMaterial:
    candidate: Ledger
    view: LedgerView
    files: tuple[tuple[Path, bytes], ...]


@pytest.fixture(scope="module")
def bundle_material():
    candidate = Ledger(STAGING, IDENTITY, SECRET)
    registration_data = canonical(
        {
            "project_id": str(PROJECT),
            "source_roots": ["/fixture/logs"],
            "checkout_anchors": [],
            "cutoff": "2026-12-02T00:00:00+00:00",
            "excluded_segments": [],
            "account_refs": [],
            "retention_limits": [],
        }
    )
    registration = service._registration_revision(
        candidate, _decode(registration_data.decode(), service._Config)
    )
    proposal_data = canonical(
        {
            "checkout": "/fixture/checkout",
            "command_id": str(ANCHOR),
            "project_id": str(PROJECT),
        }
    )
    payload = SourceAnchorCommand(
        ANCHOR,
        PROJECT,
        registration.record.configuration_ref,
        service.checkout_anchor_reference(candidate, Path("/fixture/checkout")),
    )
    effect = Revision(
        candidate.pseudonymize("collector-source-anchor", str(ANCHOR)),
        1,
        SourceAnchor(ANCHOR, PROJECT, payload.configuration_ref, payload.anchor_ref),
    )
    receipt = receipt_revision(candidate, payload)
    pending = receipt_revision(
        candidate, replace(payload, command_id=UUID(int=640)), MarkerDisposition.PENDING
    )
    unrelated = receipt_revision(
        candidate,
        ItemParent(
            UUID(int=641),
            PROJECT,
            ItemKey(ItemKind.ISSUE, 638),
            ItemKey(ItemKind.ISSUE, 1),
        ),
    )
    attestation_name, attestation_data = service._anchor_attestation(
        candidate, receipt.record.command, effect, ANCHOR_COMMIT
    )
    assert attestation_name == ATTESTATION.name
    files = {
        DATABASE: b"fixed database snapshot",
        KEY: PROJECT.bytes + SECRET,
        REGISTRATION: registration_data,
        PROPOSAL: proposal_data,
        ATTESTATION: attestation_data,
    }
    view = LedgerView(
        PROJECT, SEQUENCE, (registration, effect, receipt, pending, unrelated), ()
    )
    bundled_files = tuple((SOURCE / name, value) for name, value in files.items())
    return BundleMaterial(
        candidate, view, (*bundled_files, (MANIFEST, manifest_bytes(files)))
    )


@pytest.fixture
def bundle_storage(monkeypatch, bundle_material):
    candidate = bundle_material.candidate
    effect, receipt = bundle_material.view.revisions[1:3]
    fs = BundleStorage(
        bundle_material.view,
        dict(bundle_material.files),
        {receipt: ANCHOR_COMMIT, effect: ANCHOR_COMMIT},
        {PROJECT_ROOT, STAGING, SOURCE, SOURCE_STORE, SOURCE / ANCHORS},
    )

    def open_candidate(staging, identity):
        assert (staging, identity) == (STAGING, IDENTITY)
        assert fs.files[STAGING / DATABASE] and fs.files[STAGING / KEY]
        return candidate

    def as_of(ledger):
        assert ledger is candidate
        return fs.view

    def reader(ledger):
        assert ledger is candidate
        return nullcontext(fs)

    monkeypatch.setattr(Ledger, "as_of", as_of)
    monkeypatch.setattr(Ledger, "reader", reader)
    monkeypatch.setattr(backup, "TemporaryDirectory", fs.temporary)
    monkeypatch.setattr(backup, "_private_store", fs.create_store)
    monkeypatch.setattr(backup, "_candidate", open_candidate)
    monkeypatch.setattr(backup, "_copy_file", fs.copy)
    monkeypatch.setattr(backup, "_publish", fs.publish)
    monkeypatch.setattr(backup, "_check_acl", fs.check_manifest_acl)
    # Limit the OS double to directory listing and the manifest descriptor API.
    monkeypatch.setattr(
        backup,
        "os",
        SimpleNamespace(
            listdir=fs.listdir,
            open=fs.open_manifest,
            fdopen=fs.manifest_stream,
            fstat=fs.manifest_stat,
            O_RDONLY=os.O_RDONLY,
            O_NOFOLLOW=os.O_NOFOLLOW,
            O_NONBLOCK=os.O_NONBLOCK,
        ),
    )
    for module in (backup, service):
        monkeypatch.setattr(module, "_pin_directory", fs.pin)
        monkeypatch.setattr(module, "_private_child", fs.child)
        monkeypatch.setattr(module, "_read_private", fs.read)
    return fs


def verify_bundle(identity=IDENTITY):
    return backup.verify_backup(SOURCE, Ledger(PROJECT_ROOT, identity, SECRET))


@pytest.mark.parametrize(
    "with_anchor", [False, True], ids=["registration", "committed-anchor"]
)
def test_verified_bundle_returns_independent_receipt_and_stages_exact_authority(
    bundle_storage, with_anchor
):
    fs = bundle_storage
    if not with_anchor:
        fs.view = replace(
            fs.view, revisions=(fs.view.revisions[0], *fs.view.revisions[3:])
        )
        fs.directories.remove(SOURCE / ANCHORS)
        for name in (PROPOSAL, ATTESTATION):
            del fs.files[SOURCE / name]
        fs.files[MANIFEST] = manifest_bytes(
            {name: fs.files[SOURCE / name] for name in (DATABASE, KEY, REGISTRATION)}
        )
    authority = (
        (REGISTRATION, PROPOSAL, ATTESTATION) if with_anchor else (REGISTRATION,)
    )
    expected_sha = hashlib.sha256(fs.files[MANIFEST]).hexdigest()

    receipt = verify_bundle()

    assert receipt == backup.BackupReceipt(PROJECT, KEY_ID, 3, SEQUENCE, expected_sha)
    assert {path: fs.files[path] for path in fs.published} == {
        STAGING / name: fs.files[SOURCE / name] for name in authority
    }
    assert fs.manifest_limits == [len(fs.files[MANIFEST]) + 1]
    if with_anchor:
        receipt_entry, effect = fs.view.revisions[2], fs.view.revisions[1]
        assert set(fs.commit_reads) == {(receipt_entry, SEQUENCE), (effect, SEQUENCE)}
    else:
        assert fs.commit_reads == []


@pytest.mark.parametrize("schema", [True, 4], ids=["boolean", "unknown"])
def test_verification_refuses_unsupported_schema_before_opening_bundle(
    bundle_storage, schema
):
    with pytest.raises(backup.BackupError, match="Unsupported restore schema"):
        verify_bundle(replace(IDENTITY, schema_version=schema))

    assert bundle_storage.reads == bundle_storage.published == []
    assert STAGED_STORE not in bundle_storage.directories


@pytest.mark.parametrize(
    ("defect", "message", "copied"),
    [
        ("missing-store", "Unexpected backup store files", []),
        ("extra-store-file", "Unexpected backup store files", []),
        (
            "missing-anchor-directory",
            "Unexpected backup anchor authority",
            [DATABASE, KEY],
        ),
        ("missing-attestation", "Unexpected backup anchor authority", [DATABASE, KEY]),
        ("extra-anchor-file", "Unexpected backup anchor authority", [DATABASE, KEY]),
        ("extra-bundle-file", "Unexpected backup bundle files", [DATABASE, KEY]),
        ("missing-effect", "Backup anchor effect is unavailable", [DATABASE, KEY]),
        ("different-commits", "Backup anchor commit is unavailable", [DATABASE, KEY]),
    ],
)
def test_verification_rejects_structure_before_reading_authority(
    bundle_storage, defect, message, copied
):
    fs = bundle_storage
    match defect:
        case "missing-store":
            fs.directories.remove(SOURCE_STORE)
        case "extra-store-file":
            fs.files[SOURCE_STORE / "usage.sqlite3-wal"] = b"unverified WAL"
        case "missing-anchor-directory":
            fs.directories.remove(SOURCE / ANCHORS)
        case "missing-attestation":
            del fs.files[SOURCE / ATTESTATION]
        case "extra-anchor-file":
            fs.files[SOURCE / ANCHORS / "uncommitted.json"] = b"uncommitted proposal"
        case "extra-bundle-file":
            fs.files[SOURCE / "unexpected.json"] = b"unverified file"
        case "missing-effect":
            fs.view = replace(
                fs.view, revisions=(fs.view.revisions[0], *fs.view.revisions[2:])
            )
        case "different-commits":
            fs.commits[fs.view.revisions[1]] = ANCHOR_COMMIT + 1
        case _:
            raise AssertionError(defect)

    with pytest.raises(backup.BackupError, match=message):
        verify_bundle()

    assert fs.reads == [SOURCE / name for name in copied]
    assert all(
        STAGING / name not in fs.files for name in (REGISTRATION, PROPOSAL, ATTESTATION)
    )
    assert fs.published == []


@pytest.mark.parametrize("altered", [DATABASE, KEY, ATTESTATION, Path("manifest.json")])
def test_verification_rejects_changed_bytes_before_staging_authority(
    bundle_storage, altered
):
    fs = bundle_storage
    fs.files[SOURCE / altered] += b"trailing alteration"

    with pytest.raises(
        backup.BackupError, match="manifest does not match its verified bytes"
    ):
        verify_bundle()

    assert fs.reads[-1] == MANIFEST
    assert all(
        STAGING / name not in fs.files for name in (REGISTRATION, PROPOSAL, ATTESTATION)
    )
    assert fs.published == []


@pytest.mark.parametrize(
    ("invalid_authority", "message"),
    [
        (REGISTRATION, "Private registration is not accepted"),
        (ATTESTATION, "Accepted anchor lacks commit attestation"),
        (PROPOSAL, "Accepted anchor's private proposal is unavailable"),
    ],
    ids=["registration", "attestation", "proposal"],
)
def test_verified_bytes_must_still_match_accepted_ledger_authority(
    bundle_storage, invalid_authority, message
):
    fs = bundle_storage
    authority_file = SOURCE / invalid_authority
    if invalid_authority == ATTESTATION:
        fs.files[authority_file] = b"unauthorized proof"
    else:
        data = json.loads(fs.files[authority_file])
        if invalid_authority == REGISTRATION:
            data["source_roots"] = ["/fixture/different-logs"]
        else:
            data["checkout"] = "/fixture/different-checkout"
        fs.files[authority_file] = canonical(data)
    files = {
        name: fs.files[SOURCE / name]
        for name in (DATABASE, KEY, REGISTRATION, PROPOSAL, ATTESTATION)
    }
    fs.files[MANIFEST] = manifest_bytes(files)

    with pytest.raises(
        backup.BackupError, match="^Invalid private recovery backup$"
    ) as error:
        verify_bundle()

    assert isinstance(error.value.__context__, LedgerError)
    assert str(error.value.__context__) == message
    assert set(fs.published) == {
        STAGING / name for name in (REGISTRATION, ATTESTATION, PROPOSAL)
    }


@pytest.mark.parametrize(
    "missing_directory", [False, True], ids=["missing-file", "missing-directory"]
)
def test_authority_read_requires_each_expected_file(bundle_storage, missing_directory):
    fs = bundle_storage
    del fs.files[SOURCE / ATTESTATION]
    if missing_directory:
        fs.directories.remove(SOURCE / ANCHORS)

    names = tuple(map(str, (REGISTRATION, ATTESTATION, PROPOSAL)))
    with fs.pin(SOURCE) as project:
        with pytest.raises(
            backup.BackupError, match="Required private backup authority is missing"
        ):
            backup._authority(project, names)

    assert fs.reads == (
        [SOURCE / REGISTRATION]
        if missing_directory
        else [SOURCE / REGISTRATION, SOURCE / ATTESTATION]
    )
    assert fs.published == []


@pytest.mark.parametrize("existing", [REGISTRATION, ATTESTATION])
def test_conflicting_staged_authority_preserves_competing_contents(
    bundle_storage, existing
):
    fs = bundle_storage
    existing_path = STAGING / existing
    fs.files[existing_path] = b"competing bytes"

    with pytest.raises(backup.BackupError, match="staging already exists"):
        verify_bundle()

    assert fs.files[existing_path] == b"competing bytes"
    assert fs.published == (
        [STAGING / REGISTRATION]
        if existing == REGISTRATION
        else [STAGING / REGISTRATION, STAGING / ATTESTATION]
    )
    assert STAGING / PROPOSAL not in fs.files


@pytest.mark.parametrize("changed", ["digest", "key"])
def test_durable_receipt_requires_exact_command_digest_and_key(bundle_storage, changed):
    fs = bundle_storage
    entry = fs.view.revisions[-1]
    if changed == "digest":
        entry = replace(
            entry,
            record=replace(entry.record, digest=CommandDigest("sha256:" + "0" * 64)),
        )
    else:
        entry = replace(
            entry,
            key=Ledger(STAGING, IDENTITY, SECRET).pseudonymize(
                "inbox-command", "wrong"
            ),
        )
    fs.view = replace(fs.view, revisions=(*fs.view.revisions[:-1], entry))

    with pytest.raises(backup.BackupError, match="Invalid durable command receipt"):
        verify_bundle()


@pytest.mark.parametrize(
    "failure", [OSError, LedgerError, ValueError, sqlite3.OperationalError]
)
def test_verification_normalizes_unreadable_manifest(
    bundle_storage, monkeypatch, failure
):
    def unreadable(*args, **kwargs):
        raise failure("private filename and details")

    monkeypatch.setattr(backup.os, "open", unreadable)

    with pytest.raises(
        backup.BackupError, match="^Invalid private recovery backup$"
    ) as error:
        verify_bundle()

    assert error.value.__suppress_context__
    assert bundle_storage.published == []
    assert MANIFEST not in bundle_storage.reads
    assert bundle_storage.manifest_limits == []
    assert SOURCE / REGISTRATION in bundle_storage.reads


@pytest.mark.parametrize("fault", ["mode", "hardlink", "owner", "acl"])
def test_verification_refuses_nonprivate_manifest_before_reading(bundle_storage, fault):
    fs = bundle_storage
    if fault == "mode":
        fs.manifest_metadata["st_mode"] = 0o100644
    elif fault == "hardlink":
        fs.manifest_metadata["st_nlink"] = 2
    elif fault == "owner":
        fs.manifest_metadata["st_uid"] = os.geteuid() + 1
    else:
        fs.manifest_acl_refused = True

    with pytest.raises(backup.BackupError, match="^Invalid private recovery backup$"):
        verify_bundle()

    assert MANIFEST in fs.reads
    assert fs.manifest_limits == []
    assert fs.published == []


@pytest.mark.parametrize("changed", [SOURCE, STAGING], ids=["source", "staging"])
def test_verification_rechecks_both_pins_after_validating_authority(
    bundle_storage, changed
):
    fs = bundle_storage
    fs.replaced_after_publish = changed

    with pytest.raises(
        backup.BackupError, match="^Invalid private recovery backup$"
    ) as error:
        verify_bundle()

    assert (
        str(error.value.__context__) == f"Fixture pinned directory changed: {changed}"
    )
    assert set(fs.published) == {
        STAGING / name for name in (REGISTRATION, ATTESTATION, PROPOSAL)
    }

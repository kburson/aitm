"""Run scanner policy on in-memory transcript bytes and explicit custody."""

import errno
import json
import stat
from contextlib import contextmanager, nullcontext
from dataclasses import dataclass
from hashlib import sha256
from importlib import import_module
from io import BytesIO
from itertools import count
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock
from uuid import UUID

import pytest

from aitm_usage.ledger import Ledger, LedgerIdentity
from aitm_usage.monitor_registry import _ServiceEvidence
from aitm_usage.sources.transcript_directory import TranscriptDirectoryEntry
from aitm_usage.types import (
    Eligibility,
    LedgerBatch,
    LedgerView,
    Registration,
    SourceCheckpoint,
)

scanner = import_module("aitm_usage.sources.scan")
_NATIVE_FILE_READS = {
    name: getattr(scanner, name)
    for name in (
        "_open_snapshot",
        "_probe",
        "_reprobe",
        "_transcripts",
        "_verify_snapshot",
        "_within_source_roots",
    )
}


class _SnapshotBytes(BytesIO):
    def __init__(self, contents, descriptor):
        super().__init__(contents)
        self._descriptor = descriptor

    def fileno(self):
        return self._descriptor


class NativeTranscriptFiles:
    """Expose in-memory snapshots to native discovery and prefix verification."""

    root = Path("/fixture/transcripts")
    checkout = Path("/fixture/checkout")

    def __init__(self, monkeypatch):
        self.evidence = _ServiceEvidence(b"native-transcript-policy")
        self.contents = {}
        self.identities = {}
        self._inodes = count(1)
        self.descriptors = {}
        self._checkout_lookup = scanner._checkout_anchor
        self.checkout_paths = {self.checkout}
        monkeypatch.setattr(
            scanner,
            "os",
            SimpleNamespace(**(vars(scanner.os) | {"pread": self._pread})),
        )
        monkeypatch.setattr(scanner, "_directory", self._directory)
        monkeypatch.setattr(scanner, "_transcripts", self._transcripts)
        monkeypatch.setattr(scanner, "_open_snapshot", self._open_snapshot)
        monkeypatch.setattr(scanner, "_probe", self._snapshot)
        monkeypatch.setattr(scanner, "_reprobe", self._snapshot)
        monkeypatch.setattr(scanner, "_within_source_roots", self._within_root)
        monkeypatch.setattr(scanner, "_checkout_anchor", self._checkout_anchor)
        monkeypatch.setattr(scanner, "_verify_snapshot", self._verify_snapshot)

    @property
    def source(self):
        return self.evidence, self.root, self.checkout

    def write(self, path, rows, *, append=False):
        data = b"".join(json.dumps(row).encode() + b"\n" for row in rows)
        if append:
            data = self.contents[path] + data
        self.contents[path] = data
        return len(data)

    def _identity(self, path):
        if path not in self.identities:
            self.identities[path] = (1, next(self._inodes))
        return self.identities[path]

    def _identity_chain(self, path):
        return tuple(self._identity(entry) for entry in (*reversed(path.parents), path))

    def _directory(self, path):
        chain = self._identity_chain(path)
        return nullcontext((chain[-1], chain, ()))

    def _transcripts(self, descriptor, root):
        assert descriptor == self._identity(root)
        return sorted(path for path in self.contents if path.parent == root)

    def _snapshot(self, path):
        identity = self._identity_chain(path)
        data = self.contents[path]
        version = int.from_bytes(sha256(data).digest()[:8])
        return SimpleNamespace(
            identity=identity,
            stat=SimpleNamespace(st_size=len(data), st_mtime_ns=version),
            same_path=lambda other: other.identity == identity,
        )

    @contextmanager
    def _open_snapshot(self, path, *, identity_prefix):
        snapshot = self._snapshot(path)
        if snapshot.identity[: len(identity_prefix)] != identity_prefix:
            raise scanner._ChangedSource
        contents = self.contents[path]
        descriptor = max(self.descriptors, default=0) + 1
        self.descriptors[descriptor] = contents
        try:
            with _SnapshotBytes(contents, descriptor) as stream:
                yield stream, snapshot
        finally:
            del self.descriptors[descriptor]

    def _pread(self, descriptor, count, offset):
        return self.descriptors[descriptor][offset : offset + count]

    def _within_root(self, source):
        return (
            source._path in self.contents
            and source._path.parent in source._registration.source_roots
        )

    def _checkout_anchor(self, path, source):
        if path is None:
            return self._checkout_lookup(path, source)
        if (
            path in self.checkout_paths
            and path in source._registration.checkout_anchors
        ):
            return scanner.checkout_anchor_reference(
                source._ledger, path
            ), self._identity(path)
        return None

    def _verify_snapshot(self, stream, path, snapshot, offset, digest):
        assert snapshot.same_path(self._snapshot(path))
        assert sha256(self.contents[path][:offset]).hexdigest() == digest


class NativeDirectoryMetadata:
    """Supply descriptor-relative directory metadata to the real inventory walk."""

    def __init__(self, files, *paths):
        self.files = files
        self.versions = dict.fromkeys(paths, 1)
        self.descriptors = {files._identity(path): path for path in paths}
        self.symlinks = {}
        self._open_files = {}

    def mkdir(self, path):
        self.descriptors[self.files._identity(path)] = path

    def info(self, path):
        device, inode = self.files._identity(path)
        data = self.files.contents.get(path)
        version = 10_000_000_000 + self.versions.get(path, 0)
        if path in self.symlinks:
            mode = stat.S_IFLNK
        else:
            mode = stat.S_IFDIR if data is None else stat.S_IFREG
        return SimpleNamespace(
            st_dev=device,
            st_ino=inode,
            st_mode=mode | 0o700,
            st_nlink=1,
            st_size=len(data) if data is not None else 0,
            st_mtime_ns=version,
            st_ctime_ns=version,
        )

    def chain(self, path):
        parents = (*reversed(path.parents), path)
        return tuple((*self.files._identity(entry), 0) for entry in parents)

    def times(self, path):
        return tuple(self.info(parent).st_ctime_ns for parent in reversed(path.parents))

    def directory(self, path):
        times = (*self.times(path), self.info(path).st_ctime_ns)
        return nullcontext((self.files._identity(path), self.chain(path), times))

    def snapshot(self, path):
        return scanner._Snapshot(self.chain(path), self.times(path), self.info(path))

    def scandir(self, fd):
        path = self.descriptors[fd]

        def has_type(child, check, *, follow_symlinks):
            assert not follow_symlinks
            return check(self.info(child).st_mode)

        entries = [
            SimpleNamespace(
                name=child.name,
                stat=lambda *, follow_symlinks, child=child: self.info(child),
                is_dir=lambda *, follow_symlinks, child=child: has_type(
                    child, stat.S_ISDIR, follow_symlinks=follow_symlinks
                ),
                is_file=lambda *, follow_symlinks, child=child: has_type(
                    child, stat.S_ISREG, follow_symlinks=follow_symlinks
                ),
            )
            for child in (
                *self.descriptors.values(),
                *self.files.contents,
                *self.symlinks,
            )
            if child.parent == path
        ]
        return nullcontext(TranscriptDirectoryEntry(entry) for entry in entries)

    def open_anchor(self, anchor):
        return self.files._identity(Path(anchor))

    def open_child(self, directory, name):
        path = self.descriptors[directory] / name
        assert path in self.descriptors.values()
        return self.files._identity(path)

    def open(self, name, flags, *, dir_fd):
        assert flags == scanner._FILE_FLAGS
        path = self.descriptors[dir_fd] / name
        if path in self.symlinks:
            raise OSError(errno.ELOOP, "Refused simulated symlink", path)
        descriptor = max(self.files.descriptors, default=0) + 1
        self.files.descriptors[descriptor] = self.files.contents[path]
        self._open_files[descriptor] = self.info(path)
        return descriptor

    @contextmanager
    def fdopen(self, descriptor, mode):
        assert mode == "rb"
        try:
            with _SnapshotBytes(
                self.files.descriptors[descriptor], descriptor
            ) as stream:
                yield stream
        finally:
            del self.files.descriptors[descriptor]
            del self._open_files[descriptor]

    def stat(self, name, *, dir_fd, follow_symlinks):
        assert not follow_symlinks
        path = self.descriptors[dir_fd] / name
        if (
            path not in self.descriptors.values()
            and path not in self.files.contents
            and path not in self.symlinks
        ):
            raise FileNotFoundError(path)
        return self.info(path)

    def close(self, fd):
        assert fd in self.descriptors

    def install(self, monkeypatch, *, native_file_reads=False):
        monkeypatch.setattr(self.files, "_snapshot", self.snapshot)
        monkeypatch.setattr(scanner, "_directory", self.directory)
        monkeypatch.setattr(scanner, "_probe", self.snapshot)
        monkeypatch.setattr(scanner, "_reprobe", self.snapshot)
        monkeypatch.setattr(
            scanner,
            "_directory_filesystem",
            SimpleNamespace(
                open_anchor=self.open_anchor,
                open_child=self.open_child,
                close=self.close,
                descriptor_info=self.fstat,
                entry_info=lambda fd, name: self.stat(
                    name, dir_fd=fd, follow_symlinks=False
                ),
                scan=self.scandir,
            ),
        )
        monkeypatch.setattr(scanner.os, "fstat", self.fstat)
        monkeypatch.setattr(scanner.os, "stat", self.stat)
        if native_file_reads:
            for name, operation in _NATIVE_FILE_READS.items():
                monkeypatch.setattr(scanner, name, operation)
            monkeypatch.setattr(scanner.os, "open", self.open)
            monkeypatch.setattr(scanner.os, "fdopen", self.fdopen)

    def fstat(self, fd):
        if fd in self._open_files:
            return self._open_files[fd]
        return self.info(self.descriptors[fd])


@pytest.fixture
def transcript_ledger(monkeypatch, ledger_path_metadata, observe_ledger_rows):
    def attach(project_id, cutoff):
        files = NativeTranscriptFiles(monkeypatch)
        root = ledger_path_metadata.base / "parent" / "project"
        rows = observe_ledger_rows(
            root, project_id, b"native-transcript-replay-key-123"
        )
        ledger = Ledger.open(root, project_id)
        registration = Registration(
            project_id, ledger.root, (files.root,), (files.checkout,), cutoff
        )
        return files, registration, ledger, rows

    return attach


class ScannerPolicy:
    checkout = Path("/fixture/checkout")
    root = Path("/fixture/transcripts")
    path = root / "source.jsonl"
    identity = ((1, 2), (1, 3))

    def __init__(self, monkeypatch, project_id, cutoff, *, evidence=None):
        self.monkeypatch = monkeypatch
        self.cutoff = cutoff
        self.evidence = (
            _ServiceEvidence(b"scanner-policy-test-fixture")
            if evidence is None
            else evidence
        )
        self.registration = Registration(
            project_id, Path("/fixture/project"), (self.root,), (self.checkout,), cutoff
        )

    def candidate(self, contents):
        origin = scanner._origin(BytesIO(contents), len(contents), self.evidence)
        assert origin is not None
        locator = scanner._locator_reference(self.evidence, self.path)
        stream_ref = (
            self.evidence.pseudonymize(
                f"{origin.provider.value}-stream", origin.session_ref.value
            )
            if origin.provider is not None and origin.session_ref is not None
            else locator
        )
        return scanner.CandidateSource(
            origin.provider,
            origin.session_ref,
            stream_ref,
            locator,
            scanner._incarnation_reference(self.evidence, self.identity[-1]),
            self.path,
            self.identity,
            self.registration,
            self.evidence,
            _native_surface=origin.native_surface,
        )

    def scan(self, contents, checkpoint=None, *, candidate=None):
        if candidate is None:
            candidate = self.candidate(contents)
        snapshot = SimpleNamespace(stat=SimpleNamespace(st_size=len(contents)))
        verify = Mock()

        def open_snapshot(path, *, identity_prefix):
            assert (path, identity_prefix) == (self.path, self.identity)
            return nullcontext((BytesIO(contents), snapshot))

        def checkout_anchor(path, source):
            assert source is candidate
            if path == self.checkout:
                return (scanner.checkout_anchor_reference(self.evidence, path), (1, 4))
            return None

        self.monkeypatch.setattr(
            scanner, "_within_source_roots", lambda source: source is candidate
        )
        self.monkeypatch.setattr(scanner, "_open_snapshot", open_snapshot)
        self.monkeypatch.setattr(scanner, "_checkout_anchor", checkout_anchor)
        self.monkeypatch.setattr(scanner, "_verify_snapshot", verify)
        batch = scanner.scan(candidate, checkpoint, self.cutoff)
        if batch.cursor is not None:
            verify.assert_called_once()
        return batch


@dataclass(frozen=True, slots=True)
class _ReplayEvidence(_ServiceEvidence):
    project_id: UUID
    history: list[LedgerView]
    root = Path("/fixture/project")

    @property
    def identity(self) -> LedgerIdentity:
        return LedgerIdentity(self.project_id, self.key_id)

    def as_of(self, sequence=None):
        return self.history[-1 if sequence is None else sequence]

    def apply(self, batch):
        prior = self.as_of()
        previous = prior.checkpoints[0] if prior.checkpoints else None
        assert batch.prior_checkpoint == previous
        assert batch.checkpoint is not None
        self.history.append(
            LedgerView(
                self.project_id,
                prior.sequence + 1,
                (*prior.revisions, *batch.revisions),
                (batch.checkpoint,),
            )
        )


class TranscriptReplay:
    """Use the same scanner and adapter policy with disk or in-memory inputs."""

    def __init__(self, request, monkeypatch, project_id, cutoff, *, durable):
        self._project_id = project_id
        self._cutoff = cutoff
        self._contents = b""
        self._policy = None
        if durable:
            (
                self.ledger,
                self._registration,
                self._path,
                self.checkout,
                self.outside,
            ) = request.getfixturevalue("project")
        else:
            self.ledger = _ReplayEvidence(
                b"native-replay-evidence",
                project_id,
                [LedgerView(project_id, 0, (), ())],
            )
            self._policy = ScannerPolicy(
                monkeypatch, project_id, cutoff, evidence=self.ledger
            )
            self.checkout = self._policy.checkout
            self.outside = Path("/fixture/outside")

    def write(self, rows, *, append=False):
        contents = b"".join((json.dumps(row) + "\n").encode() for row in rows)
        if self._policy is None:
            with self._path.open("ab" if append else "wb") as stream:
                stream.write(contents)
        else:
            self._contents = self._contents + contents if append else contents

    def candidate(self):
        if self._policy is None:
            (candidate,) = scanner.discover(self._registration)
            return candidate
        return self._policy.candidate(self._contents)

    def scan(self, candidate, prior=None):
        if self._policy is None:
            return scanner.scan(candidate, prior, self._cutoff)
        return self._policy.scan(self._contents, prior, candidate=candidate)

    def read(self, reader, candidate, state, prior=None):
        batch = self.scan(candidate, prior)
        return batch, reader(batch, state, Eligibility.ELIGIBLE)

    def commit(self, batch, result, *, revisions=None, prior=None):
        checkpoint = SourceCheckpoint(batch.cursor, result.provider_checkpoint)
        self.ledger.apply(
            LedgerBatch(
                revisions=result.revisions if revisions is None else revisions,
                checkpoint=checkpoint,
                prior_checkpoint=prior,
            )
        )
        return checkpoint

    def reopen(self):
        if self._policy is None:
            return Ledger.open(self.ledger.root, self._project_id)
        return self.ledger

import errno
import importlib
import json
import os
import shlex
from contextlib import contextmanager, nullcontext
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from hashlib import sha256
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, call
from uuid import UUID

import pytest
from scanner_policy_cases import (
    NativeDirectoryMetadata,
    NativeTranscriptFiles,
    ScannerPolicy,
    _ReplayEvidence,
)
from scope_inbox_policy_cases import attach_scope_inbox_ledger
from test_accounting import reference_rates as reference_rates
from test_ledger import _memory_ledger
from test_service import collector_policy as collector_policy

from aitm_usage import ledger as ledger_module
from aitm_usage.ledger import Ledger
from aitm_usage.scopes import (
    drain_inbox,
    enqueue_command,
    resolve_scope,
    session_reference,
)
from aitm_usage.service import collect_once, remember_claude_session
from aitm_usage.sources.claude import (
    claude_receipt_reference,
    claude_request_boundary_reference,
)
from aitm_usage.types import (
    Availability,
    BoundaryKind,
    ClientVersion,
    DiagnosticCode,
    Eligibility,
    InboxCommand,
    ItemKey,
    ItemKind,
    LedgerBatch,
    LedgerView,
    MarkerDisposition,
    Provider,
    Registration,
    ReviewRole,
    Revision,
    ScopeEnrollment,
    ScopeMarker,
    SourceBoundary,
    SourceCheckpoint,
    TokenCounts,
    UsageObservation,
    WorkPhase,
)

PROJECT = UUID(int=110)
SESSION = UUID(int=111)
CUTOFF = datetime(2026, 11, 9, 16, tzinfo=UTC)
BEFORE = CUTOFF - timedelta(seconds=1)
AFTER = CUTOFF + timedelta(seconds=1)


def _scanner():
    assert importlib.util.find_spec("aitm_usage.sources") is not None, (
        "U03 must provide the approved-root scanner"
    )
    return importlib.import_module("aitm_usage.sources.scan")


@pytest.fixture
def project(tmp_path, monkeypatch):
    tmp_path = tmp_path.resolve()
    monkeypatch.setattr("aitm_usage.ledger._control_root", lambda: tmp_path / "control")
    store = Ledger.initialize(tmp_path / "project", PROJECT)
    roots = tmp_path / "transcripts"
    checkout = tmp_path / "checkout-secret"
    roots.mkdir()
    checkout.mkdir()
    return Registration(PROJECT, store.root, (roots,), (checkout,), CUTOFF), store


@pytest.fixture
def native_scanner(monkeypatch):
    files = NativeTranscriptFiles(monkeypatch)
    registration = Registration(
        PROJECT, Path("/fixture/project"), (files.root,), (files.checkout,), CUTOFF
    )

    def open_evidence(path, project_id):
        assert (path, project_id) == (registration.state_root, registration.project_id)
        return files.evidence

    monkeypatch.setattr(Ledger, "open", staticmethod(open_evidence))
    return files, registration


@pytest.fixture
def scanner_replay_ledger(native_scanner, monkeypatch):
    """Run exact ledger and inbox operations over observed typed rows and bytes."""
    files, registration = native_scanner
    ledger = replace(
        _memory_ledger(ledger_module, PROJECT, b"l" * 32),
        _writer=object(),
        _write_paths=SimpleNamespace(check=Mock()),
    )
    files.evidence = ledger
    rows = attach_scope_inbox_ledger(monkeypatch, ledger).rows
    return files, registration, ledger, rows


def _row(kind, payload, time=AFTER):
    return (
        json.dumps(
            {"type": kind, "timestamp": time.isoformat(), "payload": payload}
        ).encode()
        + b"\n"
    )


def _header(cwd, *, session=SESSION, version="0.167.0-alpha.3.2", **extra):
    return _row(
        "session_meta",
        {
            "id": str(session),
            "cwd": str(cwd),
            "cli_version": version,
            "git": {"branch": "branch-secret"},
            **extra,
        },
        BEFORE,
    )


def _usage(tokens, time=AFTER):
    return _row(
        "event_msg",
        {
            "type": "token_count",
            "info": {"total_token_usage": {"output_tokens": tokens}},
        },
        time,
    )


def _turn(cwd):
    return _row("turn_context", {"cwd": str(cwd), "turn_id": str(UUID(int=112))})


def _fixture_debits(batch):
    """An adapter stand-in that can debit only commit-safe eligible frames."""
    return [
        (frame, frame.row["payload"]["info"]["total_token_usage"]["output_tokens"])
        for frame in batch.commit_frames
        if frame.eligibility is Eligibility.ELIGIBLE
        and frame.row["type"] == "event_msg"
        and frame.row["payload"]["type"] == "token_count"
    ]


def _checkpoint(batch):
    return SourceCheckpoint(batch.cursor, batch.provider_checkpoint)


def _codes(batch):
    return {record.code for record in batch.diagnostics}


def test_activation_cutoff_and_archive_continuity(scanner_replay_ledger):
    scanner = _scanner()
    files, registration, store, _ = scanner_replay_ledger
    live = registration.source_roots[0] / "live-secret.jsonl"
    archived = registration.source_roots[0] / "archived-secret.jsonl"
    header = _header(registration.checkout_anchors[0])
    complete = header + _usage(12, BEFORE) + _usage(15, CUTOFF)
    partial = _usage(19)
    files.contents[live] = complete + partial[:-1]

    (source,) = scanner.discover(registration)
    first = scanner.scan(source, None, CUTOFF)
    assert first.cursor.offset == len(complete)
    assert [frame.ordinal for frame in first.frames] == [0, 1, 2]
    assert [tokens for _, tokens in _fixture_debits(first)] == [15]
    assert first.frames[1].pre_cutoff
    assert (
        first.provider_checkpoint.client_version
        is ClientVersion.CODEX_0_167_0_ALPHA_3_2
    )
    assert first.provider_checkpoint.format_version == 1
    prior = _checkpoint(first)
    store.apply(LedgerBatch(checkpoint=prior))

    files.contents[archived] = complete + partial
    del files.contents[live]
    restored = Ledger.open(store.root, PROJECT).as_of().checkpoints[0]
    (archive_source,) = scanner.discover(registration)
    archive = scanner.scan(archive_source, restored, CUTOFF)
    assert archive.cursor.offset == len(complete + partial)
    assert archive.cursor.source_ref == first.cursor.source_ref
    assert archive.cursor.locator_ref != first.cursor.locator_ref
    assert archive.cursor.incarnation_ref != first.cursor.incarnation_ref
    assert archive.cursor.anchor_ref != archive.frames[0].anchor_ref
    assert [(frame.ordinal, tokens) for frame, tokens in _fixture_debits(archive)] == [
        (3, 19)
    ]
    advanced = _checkpoint(archive)
    store.apply(LedgerBatch(checkpoint=advanced, prior_checkpoint=restored))
    assert scanner.scan(archive_source, advanced, CUTOFF).frames == ()

    overlap = registration.source_roots[0] / "overlap-secret.jsonl"
    files.contents[overlap] = header + _usage(66, BEFORE) + _usage(99, CUTOFF) + partial
    bad = next(
        candidate
        for candidate in scanner.discover(registration)
        if candidate.locator_ref != archive.cursor.locator_ref
    )
    rejected = scanner.scan(bad, advanced, CUTOFF)
    assert _codes(rejected) == {DiagnosticCode.OVERLAP_UNVERIFIED}
    assert rejected.cursor is None
    assert rejected.frames == rejected.commit_frames == ()
    assert "overlap-secret" not in repr(rejected)


@pytest.mark.parametrize("swap_parent", [False, True])
def test_escape_after_discovery_cannot_read_unapproved_source(
    request, monkeypatch, swap_parent
):
    if not swap_parent:
        files, registration = request.getfixturevalue("native_scanner")
        _assert_observed_leaf_symlink_refuses_native_read(
            files, registration, monkeypatch
        )
        return

    project = request.getfixturevalue("project")
    scanner = _scanner()
    registration, _ = project
    source_dir = registration.source_roots[0] / "live"
    source_dir.mkdir()
    path = source_dir / "rollout-secret.jsonl"
    contents = _header(registration.checkout_anchors[0]) + _usage(17)
    path.write_bytes(contents)
    (candidate,) = scanner.discover(registration)

    outside = source_dir.parent.parent / "private-unapproved"
    outside.mkdir()
    (outside / path.name).write_bytes(contents)
    path.unlink()
    path.symlink_to(outside / path.name)
    _assert_escape_refused(scanner, registration, candidate)
    path.unlink()
    source_dir.rmdir()
    source_dir.symlink_to(outside, target_is_directory=True)

    _assert_escape_refused(scanner, registration, candidate)
    source_dir.unlink()
    (root,) = registration.source_roots
    root.rmdir()
    root.symlink_to(outside, target_is_directory=True)
    _assert_escape_refused(scanner, registration, candidate)


def _assert_observed_leaf_symlink_refuses_native_read(files, registration, monkeypatch):
    scanner = _scanner()
    (root,) = registration.source_roots
    directory = root / "live"
    path = directory / "rollout-secret.jsonl"
    outside = root.with_name("private-unapproved") / path.name
    contents = _header(files.checkout) + _usage(17)
    host = NativeDirectoryMetadata(files, root, directory)
    host.install(monkeypatch, native_file_reads=True)
    files.contents[path] = contents
    (candidate,) = scanner.discover(registration)
    files.contents[outside] = files.contents.pop(path)
    files.identities[outside] = files.identities.pop(path)
    host.symlinks[path] = outside
    open_child = Mock(wraps=host.open_child)
    open_payload = Mock(
        side_effect=AssertionError("opened substituted transcript payload")
    )
    monkeypatch.setattr(scanner._directory_filesystem, "open_child", open_child)
    monkeypatch.setattr(scanner._snapshot_filesystem, "open_file", open_payload)

    _assert_escape_refused(scanner, registration, candidate)
    open_child.assert_called_once_with(files._identity(root), directory.name)
    open_payload.assert_not_called()
    assert files.contents[outside] == contents


def _assert_escape_refused(scanner, registration, candidate):
    assert tuple(scanner.discover(registration)) == ()
    scan = scanner.scan(candidate, None, CUTOFF)
    assert scan.frames == ()
    assert scan.cursor is None
    assert _codes(scan) == {DiagnosticCode.SOURCE_REPLACED}
    assert "rollout-secret" not in repr(scan)


def test_transcript_directory_adapter_keeps_descriptor_and_native_spelling(monkeypatch):
    from aitm_usage.sources import transcript_directory as backend

    name = "Mixed Case\\line\n\udcff.jsonl"
    raw_entry = SimpleNamespace(
        name=name,
        stat=Mock(),
        is_dir=Mock(return_value=False),
        is_file=Mock(return_value=True),
    )
    native = SimpleNamespace(
        **(
            vars(os)
            | {
                "open": Mock(side_effect=(11, 12)),
                "scandir": Mock(return_value=nullcontext(iter((raw_entry,)))),
                "stat": Mock(),
            }
        )
    )
    monkeypatch.setattr(backend, "os", native)
    directory = backend.PosixTranscriptDirectory()
    assert directory.open_anchor("/") == 11
    assert directory.open_child(11, name) == 12
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    assert native.open.mock_calls == [call("/", flags), call(name, flags, dir_fd=11)]
    with directory.scan(11) as entries:
        (entry,) = entries
        assert entry.name == name and not entry.is_directory() and entry.is_file()
        assert entry.info() is raw_entry.stat.return_value
    raw_entry.is_dir.assert_called_once_with(follow_symlinks=False)
    raw_entry.is_file.assert_called_once_with(follow_symlinks=False)
    raw_entry.stat.assert_called_once_with(follow_symlinks=False)
    assert directory.entry_info(11, name) is native.stat.return_value
    native.stat.assert_called_once_with(name, dir_fd=11, follow_symlinks=False)
    with pytest.raises(OSError, match="directory entry name"):
        directory.open_child(11, "nested/entry")
    assert native.open.call_count == 2


def test_transcript_snapshot_keeps_physical_identity_and_exact_positional_bytes(
    tmp_path,
):
    scanner = _scanner()
    path = tmp_path.resolve() / "snapshot.jsonl"
    original = b"first\n\x00\xfflast\r\n"
    path.write_bytes(original)
    selected = scanner._probe(path)
    adapter = scanner._snapshot_filesystem
    with scanner._open_snapshot(path, identity_prefix=selected.identity) as (
        stream,
        witness,
    ):
        assert stream.readline() == b"first\n"
        position = stream.tell()
        assert adapter.read_at(stream, 4, position) == b"\x00\xffla"
        assert stream.tell() == position
        metadata = adapter.descriptor_info(stream)
        assert (metadata.st_dev, metadata.st_ino) == selected.identity[-1][:2]
        assert os.path.samestat(os.fstat(stream.fileno()), path.stat())
        prefix = sha256(original).hexdigest()
        assert scanner._hash_prefix(stream, len(original)) == prefix

        with path.open("ab") as writer:
            writer.write(b"later\n")
        scanner._verify_snapshot(stream, path, witness, len(original), prefix)
        assert adapter.read_at(stream, len(original), 0) == original

        retained = path.with_suffix(".retained")
        path.rename(retained)
        path.write_bytes(original)
        assert os.path.samestat(adapter.descriptor_info(stream), retained.stat())
        with pytest.raises(scanner._ChangedSource):
            scanner._verify_snapshot(stream, path, witness, len(original), prefix)
    assert stream.closed

    alias = path.with_suffix(".alias")
    alias.symlink_to(path)
    with scanner._directory(path.parent) as (directory, _, _):
        with pytest.raises(OSError) as error:
            adapter.open_file(directory, alias.name)
        assert error.value.errno == errno.ELOOP

    link = path.with_suffix(".hardlink")
    link.hardlink_to(path)
    with pytest.raises(scanner._ChangedSource):
        with scanner._open_snapshot(path, identity_prefix=()):
            pytest.fail("opened a multiply-linked transcript")


def test_snapshot_prefix_reader_bounds_each_request_and_rejects_short_read(monkeypatch):
    scanner = _scanner()
    data = b"abcdefghij"
    stream = object()
    calls = []

    def read_at(selected, length, offset):
        assert selected is stream
        calls.append((length, offset))
        return data[offset : offset + length]

    monkeypatch.setattr(scanner, "_READ_CHUNK", 4)
    monkeypatch.setattr(
        scanner, "_snapshot_filesystem", SimpleNamespace(read_at=read_at)
    )

    assert list(scanner._prefix_chunks(stream, 9, offset=1)) == [b"bcde", b"fghi"]
    assert calls == [(4, 1), (4, 5)]
    calls.clear()
    with pytest.raises(scanner._ChangedSource):
        list(scanner._prefix_chunks(stream, 12, offset=8))
    assert calls == [(4, 8), (2, 10)]


def test_root_symlink_is_never_implicitly_approved(request, monkeypatch):
    scanner = _scanner()
    open_directory = scanner._directory
    files, registration = request.getfixturevalue("native_scanner")
    (root,) = registration.source_roots
    outside = root.parent / "private-unapproved"
    files.contents[outside / "rollout.jsonl"] = _header(
        registration.checkout_anchors[0]
    ) + _usage(12)
    host = NativeDirectoryMetadata(files, *root.parents)
    host.install(monkeypatch)
    host.symlinks[root] = outside

    def open_observed(directory, name):
        path = host.descriptors[directory] / name
        if path in host.symlinks:
            raise OSError(errno.ELOOP, "Refused observed symlink", path)
        return files._identity(path)

    opened = Mock(wraps=open_observed)
    monkeypatch.setattr(scanner, "_directory", open_directory)
    monkeypatch.setattr(scanner._directory_filesystem, "open_child", opened)

    assert tuple(scanner.discover(registration)) == ()
    assert opened.call_args.args == (files._identity(root.parent), root.name)


def _observe_mutable_snapshot(monkeypatch, files, path, verify):
    scanner = _scanner()
    host = NativeDirectoryMetadata(files, path.parent)
    host.install(monkeypatch)
    monkeypatch.setattr(scanner, "_verify_snapshot", verify)

    def descriptor_info(stream):
        assert stream.fileno() in files.descriptors
        return host.info(path)

    monkeypatch.setattr(
        scanner._snapshot_filesystem, "descriptor_info", descriptor_info, raising=False
    )

    def write(data):
        files.contents[path] = data
        for fd in files.descriptors:
            files.descriptors[fd] = data
        host.versions[path] = host.versions.get(path, 0) + 1

    return write


@pytest.mark.parametrize(
    "mutation", ["rename", "delete", "overwrite", "rewrite-and-grow", "append"]
)
def test_scanner_revalidates_open_snapshot(request, monkeypatch, mutation):
    scanner = _scanner()
    if mutation != "rename":
        verify = scanner._verify_snapshot
        files, registration = request.getfixturevalue("native_scanner")
        path = registration.source_roots[0] / "replacement-secret.jsonl"
        if mutation == "delete":
            NativeDirectoryMetadata(files, path.parent).install(
                monkeypatch, native_file_reads=True
            )

            def write_bytes(data):
                files.contents[path] = data
        else:
            write_bytes = _observe_mutable_snapshot(monkeypatch, files, path, verify)
    else:
        registration, _ = request.getfixturevalue("project")
        path = registration.source_roots[0] / "replacement-secret.jsonl"
        write_bytes = path.write_bytes

    header = _header(registration.checkout_anchors[0])
    contents = header + _usage(11)
    write_bytes(contents)
    (candidate,) = scanner.discover(registration)

    decode = scanner._decode_row
    changed = False

    def change_after_read(raw):
        nonlocal changed
        row = decode(raw)
        if row and row["type"] == "event_msg" and not changed:
            changed = True
            if mutation == "rename":
                path.rename(path.with_suffix(".old"))
                path.write_bytes(contents)
            elif mutation == "delete":
                del files.contents[path]
            elif mutation == "overwrite":
                write_bytes(header + _usage(99))
            elif mutation == "rewrite-and-grow":
                write_bytes(header + _usage(99) + _usage(22))
            else:
                write_bytes(contents + _usage(22))
        return row

    monkeypatch.setattr(scanner, "_decode_row", change_after_read)
    batch = scanner.scan(candidate, None, CUTOFF)
    assert changed
    if mutation == "append":
        assert _codes(batch) == set()
        assert [tokens for _, tokens in _fixture_debits(batch)] == [11]
        assert batch.cursor.offset == len(contents)
        resumed = scanner.scan(candidate, _checkpoint(batch), CUTOFF)
        assert [tokens for _, tokens in _fixture_debits(resumed)] == [22]
    else:
        assert batch.frames == ()
        assert batch.cursor is None
        assert _codes(batch) == {DiagnosticCode.SOURCE_REPLACED}
        assert "replacement-secret" not in repr(batch)
    if mutation == "rename":
        # Unlinking the replacement while its descriptor is open reports a
        # zero link count. The original rename left the open inode linked.
        (replacement,) = scanner.discover(registration)
        unlinked = False

        def unlink_during_read(raw):
            nonlocal unlinked
            row = decode(raw)
            if row and row["type"] == "event_msg" and not unlinked:
                path.unlink()
                unlinked = True
            return row

        monkeypatch.setattr(scanner, "_decode_row", unlink_during_read)
        batch = scanner.scan(replacement, None, CUTOFF)
        assert unlinked and not path.exists()
        assert batch.frames == batch.commit_frames == ()
        assert batch.cursor is None
        assert _codes(batch) == {DiagnosticCode.SOURCE_REPLACED}

        # A reused path does not hide the original incarnation in an archive.
        monkeypatch.setattr(scanner, "_decode_row", decode)
        path.write_bytes(contents)
        (original,) = scanner.discover(registration)
        prior = scanner.scan(original, None, CUTOFF).cursor
        assert prior is not None
        original_identity = path.stat()
        archive = path.parent / "archive"
        archive.mkdir()
        moved = path.rename(archive / path.name)
        revised = _header(registration.checkout_anchors[0], session=UUID(int=991))
        path.write_bytes(revised + _usage(18))
        assert os.path.samestat(moved.stat(), original_identity)
        assert not os.path.samestat(path.stat(), original_identity)
        presence = scanner._capture_locator_presence(
            path.parent,
            original._ledger,
            original.locator_ref,
            original.incarnation_ref,
            prior=prior,
        )
        assert presence.at_locator and presence.same_incarnation
        assert not presence.locator_is_original
        (relocated,) = (
            item
            for item in scanner.discover(registration)
            if item.incarnation_ref == original.incarnation_ref
        )
        assert relocated._path == moved


@pytest.mark.parametrize(
    "header_changes",
    [
        {"format_version": 48},
        {"version": "unknown-version-secret"},
    ],
)
def test_unsupported_format_never_yields_boundary_proof(monkeypatch, header_changes):
    policy = ScannerPolicy(monkeypatch, PROJECT, CUTOFF)
    batch = policy.scan(_header(policy.checkout, **header_changes) + _usage(20))

    assert batch.frames == ()
    assert batch.cursor is None
    assert _codes(batch) == {DiagnosticCode.UNSUPPORTED_FORMAT}
    assert "unknown-version-secret" not in repr(batch)


def test_unsupported_file_never_yields_boundary_proof(native_scanner):
    scanner = _scanner()
    files, registration = native_scanner
    path = registration.source_roots[0] / "unsupported.jsonl"
    files.contents[path] = _header(
        registration.checkout_anchors[0], format_version=48
    ) + _usage(20)
    (candidate,) = scanner.discover(registration)

    batch = scanner.scan(candidate, None, CUTOFF)

    assert batch.frames == ()
    assert batch.cursor is None
    assert _codes(batch) == {DiagnosticCode.UNSUPPORTED_FORMAT}


def test_malformed_row_diagnostics_are_closed_and_checkpointable(scanner_replay_ledger):
    scanner = _scanner()
    files, registration, store, rows = scanner_replay_ledger
    path = registration.source_roots[0] / "malformed-path-secret.jsonl"
    (cwd,) = registration.checkout_anchors
    files.contents[path] = (
        _header(cwd)
        + b'{"type":"event_msg", "payload": "malformed-payload-secret"\n'
        + _turn(cwd)
        + _usage(19)
    )
    (candidate,) = scanner.discover(registration)
    batch = scanner.scan(candidate, None, CUTOFF)
    assert _codes(batch) == {DiagnosticCode.MALFORMED_USAGE}
    assert [frame.ordinal for frame in batch.frames] == [0, 2, 3]
    assert [tokens for _, tokens in _fixture_debits(batch)] == [19]
    revisions = tuple(
        Revision(store.pseudonymize("diagnostic", str(index)), 1, diagnostic)
        for index, diagnostic in enumerate(batch.diagnostics)
    )
    store.apply(LedgerBatch(revisions, _checkpoint(batch)))
    payloads = [
        value.encode() if isinstance(value, str) else value
        for sql, params in rows.writes
        if sql.startswith(("INSERT INTO revisions", "INSERT INTO checkpoints"))
        for value in params
        if isinstance(value, (str, bytes))
    ]
    assert payloads and store.as_of().checkpoints == (_checkpoint(batch),)
    for contents in payloads:
        assert b"malformed-payload-secret" not in contents
        assert b"malformed-path-secret" not in contents
        assert b"checkout-secret" not in contents
        assert b"branch-secret" not in contents
        assert str(SESSION).encode() not in contents


def test_coverage_projects_classifications_for_committable_frames(monkeypatch):
    scanner = _scanner()
    policy = ScannerPolicy(monkeypatch, PROJECT, CUTOFF)
    cwd = policy.checkout
    batch = policy.scan(
        _header(cwd)
        + _turn(cwd)
        + _usage(2)
        + _turn(cwd)
        + _usage(3)
        + _turn(cwd)
        + _usage(4)
    )
    kind = scanner.CoverageKind
    classified = scanner.FrameClassification
    missing = policy.evidence.pseudonymize("turn", "closed-without-usage")
    open_turn = policy.evidence.pseudonymize("turn", "still-open")
    seen = policy.evidence.pseudonymize("turn", "closed-with-usage")
    coverage = batch.coverage(
        (
            classified(1, kind.CLOSED_TURN, missing),
            classified(2, kind.UNFAMILIAR_USAGE),
            classified(3, kind.RECOGNIZED_USAGE, seen),
            classified(4, kind.CLOSED_TURN, seen),
            classified(5, kind.RECOGNIZED_USAGE, open_turn),
            classified(6, kind.IN_FLIGHT_CUTOFF, open_turn),
            classified(99, kind.UNFAMILIAR_USAGE),
        )
    )

    assert {(gap.code, gap.ordinal) for gap in coverage} == {
        (DiagnosticCode.COVERAGE_GAP, 1),
        (DiagnosticCode.UNKNOWN_USAGE, 2),
        (DiagnosticCode.COVERAGE_GAP, 6),
    }


def _marker_and_boundary(store, frame, *, marker_number=120, sequence=1):
    marker_id = UUID(int=marker_number)
    marker = ScopeMarker(
        marker_id,
        frame.provider,
        frame.session_ref,
        sequence,
        BoundaryKind.REQUEST,
        store.pseudonymize("request", f"enrolled-reviewer-first:{marker_id}"),
        BEFORE,
        ItemKey(ItemKind.ISSUE, 87),
        WorkPhase.SOURCE_REVIEW,
        store.pseudonymize("participant", "reviewer"),
        PROJECT,
        ReviewRole.REVIEWER,
        store.pseudonymize("scope-receipt", str(marker_id)),
    )
    boundary = SourceBoundary(
        frame.provider,
        frame.stream_ref,
        frame.session_ref,
        frame.ordinal,
        marker.boundary_kind,
        marker.boundary_ref,
        receipt_ref=marker.receipt_ref,
    )
    return marker, boundary


def test_scope_join_requires_unique_exact_frame_and_verified_checkout(monkeypatch):
    policy = ScannerPolicy(monkeypatch, PROJECT, CUTOFF)
    cwd = policy.checkout
    batch = policy.scan(_header(cwd) + _turn(cwd) + _usage(14))
    frame = batch.frames[1]
    _, boundary = _marker_and_boundary(policy.evidence, frame)
    evidence = batch.scope_evidence(boundary)

    assert evidence.boundary == boundary
    assert evidence.anchor_ref == frame.anchor_ref
    assert evidence.anchor_ref is not None
    other_ref = policy.evidence.pseudonymize("fixture", "other")
    for mismatch in (
        replace(boundary, provider=Provider.CLAUDE),
        replace(boundary, session_ref=other_ref),
        replace(boundary, stream_ref=other_ref),
        replace(boundary, ordinal=99),
    ):
        assert batch.scope_evidence(mismatch) is None
    assert (
        replace(batch, frames=(*batch.frames, frame)).scope_evidence(boundary) is None
    )


def test_verified_enrollment_holds_candidate_then_replays_first_eligible_after_restart(
    scanner_replay_ledger,
):
    scanner = _scanner()
    files, registration, store, _ = scanner_replay_ledger
    (root,) = registration.source_roots
    (checkout,) = registration.checkout_anchors
    review = root.parent / "review-private"
    unrelated = root.parent / "unrelated-private"
    path = root / "review-source.jsonl"
    before_candidate = _header(checkout) + _usage(5, BEFORE)
    files.contents[path] = (
        before_candidate
        + _turn(review)
        + _usage(7)
        + _usage(11)
        + _usage(14)
        + _turn(unrelated)
        + _usage(39)
    )

    (candidate,) = scanner.discover(registration)
    first = scanner.scan(candidate, None, CUTOFF)
    assert first.cursor.offset == len(before_candidate)
    assert [frame.ordinal for frame in first.commit_frames] == [0, 1]
    assert _fixture_debits(first) == []
    assert first.frames[4].boundary_only
    marker, boundary = _marker_and_boundary(store, first.frames[4])
    proof = first.scope_evidence(boundary)
    assert proof.boundary == boundary
    assert proof.anchor_ref is None
    with pytest.raises(ValueError, match="verified enrollment"):
        candidate.with_enrollment(ScopeEnrollment(marker, boundary))

    # Simulate a real adapter's sanitized prior counters, then restart.
    held = SourceCheckpoint(
        first.cursor,
        replace(
            first.provider_checkpoint, ordinal=1, baseline=TokenCounts(output_tokens=5)
        ),
    )
    store.apply(LedgerBatch(checkpoint=held))
    enqueue_command(store.root, InboxCommand(marker.marker_id, PROJECT, marker))
    with store.writer() as writer:
        drained = drain_inbox(writer, (proof,))
    assert drained.receipts[0].disposition is MarkerDisposition.ACCEPTED

    reopened = replace(store)
    view = reopened.as_of()
    assert view.checkpoints == (held,)
    accepted = next(
        r.record for r in view.current if isinstance(r.record, ScopeEnrollment)
    )
    (rediscovered,) = scanner.discover(registration)
    unproven = scanner.scan(rediscovered.with_enrollment(accepted), held, CUTOFF)
    assert unproven.cursor == held.cursor
    assert unproven.commit_frames == ()
    assert _codes(unproven) == {DiagnosticCode.BOUNDARY_UNVERIFIED}

    lookahead = scanner.scan(rediscovered, held, CUTOFF)
    frame = next(frame for frame in lookahead.frames if frame.ordinal == 4)
    _, fresh_boundary = _marker_and_boundary(reopened, frame)
    fresh_proof = lookahead.scope_evidence(fresh_boundary)
    wrong_proof = replace(
        fresh_proof, boundary=replace(fresh_boundary, receipt_ref=None)
    )
    with pytest.raises(ValueError, match="fresh evidence"):
        rediscovered.with_enrollment(accepted, batch=lookahead, evidence=wrong_proof)
    enrolled = rediscovered.with_enrollment(
        accepted, batch=lookahead, evidence=fresh_proof
    )
    original = files.contents[path]
    files.contents[path] = original.replace(_usage(11), _usage(81))
    stale = scanner.scan(enrolled, held, CUTOFF)
    assert stale.cursor == held.cursor
    assert stale.commit_frames == ()
    assert _codes(stale) == {DiagnosticCode.BOUNDARY_UNVERIFIED}
    files.contents[path] = before_candidate + _turn(review) + _usage(7)
    missing = scanner.scan(enrolled, held, CUTOFF)
    assert missing.cursor is None
    assert missing.commit_frames == ()
    assert _codes(missing) == {DiagnosticCode.BOUNDARY_UNVERIFIED}
    files.contents[path] = original
    second = scanner.scan(enrolled, held, CUTOFF)
    assert second.provider_checkpoint.baseline == TokenCounts(output_tokens=5)
    assert [frame.eligibility for frame in second.commit_frames[:2]] == [
        Eligibility.EXCLUDED,
        Eligibility.EXCLUDED,
    ]
    assert [(frame.ordinal, tokens) for frame, tokens in _fixture_debits(second)] == [
        (4, 11),
        (5, 14),
    ]
    assert second.cursor.offset == len(files.contents[path]) - len(
        _turn(unrelated) + _usage(39)
    )
    assert second.frames[-1].boundary_only

    # U08 explicitly designates a resolved unrelated segment before advancing it.
    excluded = enrolled.with_exclusion(second.frames[-1])
    final = scanner.scan(excluded, held, CUTOFF)
    assert final.cursor.offset == len(files.contents[path])
    assert final.commit_frames[-1].eligibility is Eligibility.EXCLUDED
    revisions = tuple(
        Revision(
            store.pseudonymize("fixture-observation", str(frame.ordinal)),
            1,
            UsageObservation(
                replace(boundary, ordinal=frame.ordinal),
                frame.observed_at,
                frame.client_version,
                frame.format_version,
                TokenCounts(output_tokens=tokens),
                Availability.COMPLETE,
            ),
        )
        for frame, tokens in _fixture_debits(final)
    )
    committed = SourceCheckpoint(
        final.cursor,
        replace(
            final.provider_checkpoint, ordinal=7, baseline=TokenCounts(output_tokens=39)
        ),
    )
    reopened.apply(LedgerBatch(revisions, committed, held))
    reopened = replace(store)
    final_view = reopened.as_of()
    assert final_view.checkpoints == (committed,)
    assert sorted(
        revision.record.tokens.output_tokens
        for revision in final_view.current
        if isinstance(revision.record, UsageObservation)
    ) == [11, 14]
    (last,) = scanner.discover(registration)
    replay = scanner.scan(last.with_enrollment(accepted), committed, CUTOFF)
    assert replay.commit_frames == ()
    assert replay.cursor == committed.cursor


def test_claude_uses_provider_qualified_session_and_real_checkout_metadata(
    native_scanner, monkeypatch
):
    scanner = _scanner()
    files, registration = native_scanner
    store = files.evidence
    path = registration.source_roots[0] / "claude-secret.jsonl"
    (cwd,) = registration.checkout_anchors
    directory = NativeDirectoryMetadata(files, cwd).info(cwd)
    native_resolve, native_is_dir, native_stat = Path.resolve, Path.is_dir, Path.stat
    monkeypatch.setattr(scanner, "_checkout_anchor", files._checkout_lookup)
    monkeypatch.setattr(
        Path,
        "resolve",
        lambda path, **kwargs: cwd if path == cwd else native_resolve(path, **kwargs),
    )
    monkeypatch.setattr(Path, "is_dir", lambda path: path == cwd or native_is_dir(path))
    monkeypatch.setattr(
        Path,
        "stat",
        lambda path, **kwargs: (
            directory if path == cwd else native_stat(path, **kwargs)
        ),
    )
    common = {
        "sessionId": str(SESSION),
        "cwd": str(cwd),
        "version": "2.1.318",
        "timestamp": AFTER.isoformat(),
    }
    files.write(
        path,
        [
            dict(common, type="user", message={"content": "prompt-secret"}),
            dict(
                common,
                type="assistant",
                requestId="req-secret",
                message={"id": "msg-secret", "usage": {"output_tokens": 6}},
            ),
        ],
    )
    (candidate,) = scanner.discover(registration)
    batch = scanner.scan(candidate, None, CUTOFF)
    expected = session_reference(store, Provider.CLAUDE, str(SESSION))
    assert candidate.session_ref == expected
    assert candidate.session_ref != session_reference(
        store, Provider.CODEX, str(SESSION)
    )
    assert [frame.eligibility for frame in batch.commit_frames] == [
        Eligibility.ELIGIBLE
    ] * 2
    assert batch.provider_checkpoint.client_version is ClientVersion.CLAUDE_2_1_318
    assert all(
        frame.anchor_ref == scanner.checkout_anchor_reference(store, cwd)
        for frame in batch.commit_frames
    )
    assert not any(
        secret in repr((candidate, batch))
        for secret in (
            "prompt-secret",
            "req-secret",
            "msg-secret",
            "claude-secret",
            str(SESSION),
            str(cwd),
        )
    )


def test_in_place_origin_change_cannot_hide_behind_append(request, monkeypatch):
    scanner = _scanner()
    verify = scanner._verify_snapshot
    files, registration = request.getfixturevalue("native_scanner")
    path = registration.source_roots[0] / "rollout.jsonl"
    write_bytes = _observe_mutable_snapshot(monkeypatch, files, path, verify)
    (cwd,) = registration.checkout_anchors
    write_bytes(_header(cwd) + _usage(12))
    (candidate,) = scanner.discover(registration)
    decode = scanner._decode_row
    changed = False

    def change_origin(raw):
        nonlocal changed
        row = decode(raw)
        if row and row["type"] == "session_meta" and not changed:
            changed = True
            write_bytes(_header(cwd, session=UUID(int=404)) + _usage(12) + _usage(15))
        return row

    monkeypatch.setattr(scanner, "_decode_row", change_origin)
    batch = scanner.scan(candidate, None, CUTOFF)
    assert changed
    assert batch.frames == ()
    assert batch.cursor is None
    assert _codes(batch) == {DiagnosticCode.SOURCE_REPLACED}


def test_zero_cursor_cannot_verify_copy_of_unknown_prefix(native_scanner):
    scanner = _scanner()
    files, registration = native_scanner
    (root,) = registration.source_roots
    (cwd,) = registration.checkout_anchors
    unanchored = root.parent / "unanchored"
    original = root / "original.jsonl"
    files.contents[original] = _header(unanchored) + _usage(10)
    (candidate,) = scanner.discover(registration)
    held = scanner.scan(candidate, None, CUTOFF)
    assert held.cursor.offset == 0
    assert held.commit_frames == ()

    copied = root / "different.jsonl"
    files.contents[copied] = _header(cwd) + _usage(21)
    other = next(item for item in scanner.discover(registration) if item != candidate)
    rejected = scanner.scan(other, _checkpoint(held), CUTOFF)
    assert rejected.cursor is None
    assert _codes(rejected) == {DiagnosticCode.OVERLAP_UNVERIFIED}


@pytest.mark.parametrize("invalid_cwd", ["symlink", "unicode"])
def test_checkout_anchor_requires_a_real_confined_directory(
    request, monkeypatch, invalid_cwd
):
    scanner = _scanner()
    if invalid_cwd == "symlink":
        registration, _ = request.getfixturevalue("project")
        (root,) = registration.source_roots
        (checkout,) = registration.checkout_anchors
        external = root.parent / "external"
        external.mkdir()
        cwd = checkout / "symlink"
        cwd.symlink_to(external, target_is_directory=True)
        path = root / "source.jsonl"
        path.write_bytes(_header(cwd) + _usage(11))
    else:
        files, registration = request.getfixturevalue("native_scanner")
        (root,) = registration.source_roots
        (checkout,) = registration.checkout_anchors
        cwd = checkout / "\ud800"
        path = root / "source.jsonl"
        with pytest.raises(UnicodeEncodeError):
            os.fsencode(cwd)
        resolve = Path.resolve
        is_dir = Path.is_dir
        monkeypatch.setattr(
            Path,
            "resolve",
            lambda value, **options: (
                value if value == checkout else resolve(value, **options)
            ),
        )
        monkeypatch.setattr(
            Path,
            "is_dir",
            lambda value, **options: (
                False if value == cwd else is_dir(value, **options)
            ),
        )
        monkeypatch.setattr(scanner, "_checkout_anchor", files._checkout_lookup)
        files.contents[path] = _header(cwd) + _usage(11)

    (candidate,) = scanner.discover(registration)
    batch = scanner.scan(candidate, None, CUTOFF)
    assert batch.cursor.offset == 0
    assert batch.commit_frames == ()
    assert batch.frames[1].anchor_ref is None


def test_checkout_anchor_is_rechecked_after_read(native_scanner, monkeypatch):
    scanner = _scanner()
    files, registration = native_scanner
    (root,) = registration.source_roots
    (checkout,) = registration.checkout_anchors
    path = root / "rollout.jsonl"
    files.contents[path] = _header(checkout) + _usage(27)
    (candidate,) = scanner.discover(registration)

    directories = {checkout: files._identity(checkout)}
    observed = Mock(side_effect=lambda cwd, anchor: directories.get(anchor))
    monkeypatch.setattr(scanner, "_confined_checkout_identity", observed)
    monkeypatch.setattr(scanner, "_checkout_anchor", files._checkout_lookup)
    decode = scanner._decode_row

    def move_checkout(raw):
        row = decode(raw)
        if row and row["type"] == "event_msg":
            del directories[checkout]
        return row

    monkeypatch.setattr(scanner, "_decode_row", move_checkout)
    batch = scanner.scan(candidate, None, CUTOFF)
    assert batch.frames == batch.commit_frames == ()
    assert batch.cursor is None
    assert _codes(batch) == {DiagnosticCode.BOUNDARY_UNVERIFIED}
    assert observed.call_count >= 2
    observed.assert_called_with(checkout, checkout)


def test_missing_turn_checkout_does_not_inherit_admission(native_scanner):
    scanner = _scanner()
    files, registration = native_scanner
    (root,) = registration.source_roots
    (checkout,) = registration.checkout_anchors
    path = root / "rollout.jsonl"
    header = _header(checkout)
    files.contents[path] = (
        header + _row("turn_context", {"turn_id": str(UUID(int=113))}) + _usage(27)
    )
    (candidate,) = scanner.discover(registration)
    batch = scanner.scan(candidate, None, CUTOFF)
    assert batch.cursor.offset == len(header)
    assert _fixture_debits(batch) == []
    assert batch.frames[-1].boundary_only
    assert batch.frames[-1].anchor_ref is None


def test_scan_rejects_candidate_from_another_approved_root_set(request, monkeypatch):
    scanner = _scanner()
    within_roots = scanner._within_source_roots
    files, registration = request.getfixturevalue("native_scanner")
    monkeypatch.setattr(scanner, "_within_source_roots", within_roots)
    outside = registration.source_roots[0].parent / "unapproved"
    path = outside / "rollout.jsonl"
    files.contents[path] = _header(registration.checkout_anchors[0]) + _usage(77)
    external_registration = replace(registration, source_roots=(outside,))
    (candidate,) = scanner.discover(external_registration)

    forbidden = Mock(side_effect=AssertionError("unapproved source was opened"))
    monkeypatch.setattr(scanner, "_open_snapshot", forbidden)
    stale_candidate = replace(candidate, _registration=registration)
    batch = scanner.scan(stale_candidate, None, CUTOFF)
    assert batch.frames == ()
    assert batch.cursor is None
    assert _codes(batch) == {DiagnosticCode.SOURCE_REPLACED}
    forbidden.assert_not_called()


def test_zero_cursor_detects_a_rewritten_origin_after_rediscovery(native_scanner):
    scanner = _scanner()
    files, registration = native_scanner
    (root,) = registration.source_roots
    (checkout,) = registration.checkout_anchors
    unanchored = root.parent / "unanchored"
    path = root / "rollout.jsonl"
    files.contents[path] = _header(unanchored) + _usage(7)
    (candidate,) = scanner.discover(registration)
    held = scanner.scan(candidate, None, CUTOFF)
    assert held.cursor.offset == 0
    prior = _checkpoint(held)

    # Retain the same inode and provider session, but replace the origin bytes.
    files.contents[path] = _header(checkout) + _usage(71)
    (updated,) = scanner.discover(registration)
    assert updated.incarnation_ref == candidate.incarnation_ref
    changed = scanner.scan(updated, prior, CUTOFF)
    assert changed.cursor is None
    assert changed.frames == ()
    assert _codes(changed) == {DiagnosticCode.SOURCE_REPLACED}


def test_exact_archive_duplicate_does_not_churn_checkpoint(scanner_replay_ledger):
    scanner = _scanner()
    files, registration, store, _ = scanner_replay_ledger
    (root,) = registration.source_roots
    live = root / "rollout.jsonl"
    contents = _header(registration.checkout_anchors[0]) + _usage(23)
    files.contents[live] = contents
    (candidate,) = scanner.discover(registration)
    first = _checkpoint(scanner.scan(candidate, None, CUTOFF))
    head = store.apply(LedgerBatch(checkpoint=first))

    archive = root / "archive.jsonl"
    files.contents[archive] = contents
    duplicate = next(
        item for item in scanner.discover(registration) if item != candidate
    )
    batch = scanner.scan(duplicate, first, CUTOFF)
    assert batch.frames == ()
    assert _codes(batch) == set()
    assert batch.cursor == first.cursor
    assert (
        store.apply(LedgerBatch(checkpoint=_checkpoint(batch), prior_checkpoint=first))
        == head
    )


def test_later_enrollment_keeps_earlier_pending_segment_replayable(
    scanner_replay_ledger,
):
    scanner = _scanner()
    files, registration, store, _ = scanner_replay_ledger
    (root,) = registration.source_roots
    (checkout,) = registration.checkout_anchors
    first_review = root.parent / "first-review"
    second_review = root.parent / "second-review"
    path = root / "review.jsonl"
    baseline = _header(checkout) + _usage(5, BEFORE)
    files.contents[path] = (
        baseline
        + _turn(first_review)
        + _usage(7)
        + _usage(11)
        + _turn(second_review)
        + _usage(15)
        + _usage(17)
    )

    (candidate,) = scanner.discover(registration)
    lookahead = scanner.scan(candidate, None, CUTOFF)
    held = SourceCheckpoint(
        lookahead.cursor,
        replace(
            lookahead.provider_checkpoint,
            ordinal=1,
            baseline=TokenCounts(output_tokens=5),
        ),
    )
    store.apply(LedgerBatch(checkpoint=held))
    first, first_boundary = _marker_and_boundary(store, lookahead.frames[4])
    second, second_boundary = _marker_and_boundary(
        store, lookahead.frames[7], marker_number=121, sequence=2
    )
    first_hint = lookahead.scope_evidence(replace(first_boundary, receipt_ref=None))
    second_proof = lookahead.scope_evidence(second_boundary)
    for marker in (first, second):
        enqueue_command(store.root, InboxCommand(marker.marker_id, PROJECT, marker))
    with store.writer() as writer:
        outcome = drain_inbox(writer, (first_hint, second_proof))
    assert [receipt.disposition for receipt in outcome.receipts] == [
        MarkerDisposition.PENDING,
        MarkerDisposition.ACCEPTED,
    ]

    (accepted_second,) = (
        revision.record
        for revision in store.as_of().current
        if isinstance(revision.record, ScopeEnrollment)
    )
    selected = candidate.with_enrollment(
        accepted_second, batch=lookahead, evidence=second_proof
    )
    still_held = scanner.scan(selected, held, CUTOFF)
    assert still_held.cursor == held.cursor
    assert still_held.commit_frames == ()
    assert still_held.provider_checkpoint == held.provider
    store.apply(LedgerBatch(checkpoint=_checkpoint(still_held), prior_checkpoint=held))

    reopened = Ledger.open(store.root, PROJECT)
    (durable,) = reopened.as_of().checkpoints
    assert durable == held
    (fresh,) = scanner.discover(registration)
    replay = scanner.scan(fresh, durable, CUTOFF)
    assert [frame.ordinal for frame in replay.frames] == [2, 3, 4, 5, 6, 7]
    first_proof = replay.scope_evidence(first_boundary)
    assert first_proof is not None
    with reopened.writer() as writer:
        drained = drain_inbox(writer, (first_proof,))
    assert drained.receipts[0].disposition is MarkerDisposition.ACCEPTED

    accepted = {
        revision.record.marker.marker_id: revision.record
        for revision in reopened.as_of().current
        if isinstance(revision.record, ScopeEnrollment)
    }
    selected = fresh.with_enrollment(
        accepted[first.marker_id], batch=replay, evidence=first_proof
    ).with_enrollment(
        accepted[second.marker_id],
        batch=replay,
        evidence=replay.scope_evidence(second_boundary),
    )
    resumed = scanner.scan(selected, durable, CUTOFF)
    assert [(frame.ordinal, tokens) for frame, tokens in _fixture_debits(resumed)] == [
        (4, 11),
        (7, 17),
    ]
    assert resumed.cursor.offset == len(files.contents[path])


def test_added_checkout_anchor_preserves_committed_outside_enrollment(
    scanner_replay_ledger,
):
    scanner = _scanner()
    files, registration, store, _ = scanner_replay_ledger
    (root,) = registration.source_roots
    (checkout,) = registration.checkout_anchors
    review = root.parent / "newly-registered"
    path = root / "review.jsonl"
    files.contents[path] = _header(checkout) + _turn(review) + _usage(7) + _usage(11)
    (candidate,) = scanner.discover(registration)
    lookahead = scanner.scan(candidate, None, CUTOFF)
    marker, boundary = _marker_and_boundary(store, lookahead.frames[-1])
    proof = lookahead.scope_evidence(boundary)
    assert proof.anchor_ref is None
    enqueue_command(store.root, InboxCommand(marker.marker_id, PROJECT, marker))
    with store.writer() as writer:
        outcome = drain_inbox(writer, (proof,))
    assert outcome.receipts[0].disposition is MarkerDisposition.ACCEPTED
    (accepted,) = (
        revision.record
        for revision in store.as_of().current
        if isinstance(revision.record, ScopeEnrollment)
    )

    files.checkout_paths.add(review)
    expanded = replace(registration, checkout_anchors=(checkout, review))
    (new_candidate,) = scanner.discover(expanded)
    stale_selector = new_candidate.with_enrollment(
        accepted, batch=lookahead, evidence=proof
    )
    uncommitted = scanner.scan(stale_selector, _checkpoint(lookahead), CUTOFF)
    assert _codes(uncommitted) == {DiagnosticCode.BOUNDARY_UNVERIFIED}
    assert uncommitted.commit_frames == ()

    selected = candidate.with_enrollment(accepted, batch=lookahead, evidence=proof)
    first = scanner.scan(selected, None, CUTOFF)
    assert [tokens for _, tokens in _fixture_debits(first)] == [11]
    store.apply(LedgerBatch(checkpoint=_checkpoint(first)))
    files.contents[path] += _usage(14)

    reopened = Ledger.open(store.root, PROJECT)
    (durable,) = reopened.as_of().checkpoints
    (new_candidate,) = scanner.discover(expanded)
    continued = scanner.scan(new_candidate.with_enrollment(accepted), durable, CUTOFF)
    assert _codes(continued) == set()
    assert [
        (frame.ordinal, tokens) for frame, tokens in _fixture_debits(continued)
    ] == [
        (4, 14),
    ]
    assert continued.commit_frames[0].anchor_ref == scanner.checkout_anchor_reference(
        reopened, review
    )
    assert continued.cursor.offset == len(files.contents[path])


def test_directory_moved_outside_root_and_restored_during_read_is_quarantined(
    project,
    monkeypatch,
):
    scanner = _scanner()
    registration, _ = project
    (root,) = registration.source_roots
    directory = root / "source-parent"
    directory.mkdir()
    path = directory / "rollout.jsonl"
    path.write_bytes(_header(registration.checkout_anchors[0]) + _usage(22))
    (candidate,) = scanner.discover(registration)
    outside = root.parent / "outside"
    original_inode = directory.stat().st_ino
    original_lines = scanner._lines
    read_rows = []

    def read_while_displaced(stream, size):
        directory.rename(outside)
        try:
            for entry in original_lines(stream, size):
                assert not path.exists()
                read_rows.append(entry[0])
                yield entry
        finally:
            outside.rename(directory)

    with monkeypatch.context() as controlled:
        controlled.setattr(scanner, "_lines", read_while_displaced)
        rejected = scanner.scan(candidate, None, CUTOFF)
    assert read_rows == [0, 1]
    assert directory.stat().st_ino == original_inode
    assert rejected.frames == rejected.commit_frames == ()
    assert rejected.cursor is None
    assert _codes(rejected) == {DiagnosticCode.SOURCE_REPLACED}

    retry = scanner.scan(candidate, None, CUTOFF)
    assert _codes(retry) == set()
    assert [tokens for _, tokens in _fixture_debits(retry)] == [22]


@pytest.mark.parametrize("initially_anchored", [False, True])
def test_fresh_checkout_proof_for_uncommitted_enrollment_after_restart(
    scanner_replay_ledger, monkeypatch, initially_anchored
):
    scanner = _scanner()
    files, registration, store, _ = scanner_replay_ledger
    (root,) = registration.source_roots
    (checkout,) = registration.checkout_anchors
    reviewer_area = root.parent / "review-area"
    review = reviewer_area / "review"
    if initially_anchored:
        registration = replace(registration, checkout_anchors=(checkout, reviewer_area))
        files.checkout_paths.update((reviewer_area, review))

        def confined_identity(cwd, anchor):
            if cwd in files.checkout_paths and anchor in files.checkout_paths:
                return files._identity(anchor)
            return None

        monkeypatch.setattr(scanner, "_confined_checkout_identity", confined_identity)
        monkeypatch.setattr(scanner, "_checkout_anchor", files._checkout_lookup)

    path = root / "review.jsonl"
    baseline = _header(checkout) + _usage(5, BEFORE)

    def write_bytes(contents):
        files.contents[path] = contents

    write_bytes(baseline)
    (candidate,) = scanner.discover(registration)
    held = _checkpoint(scanner.scan(candidate, None, CUTOFF))
    store.apply(LedgerBatch(checkpoint=held))
    original = baseline + _turn(review) + _usage(7) + _usage(11) + _usage(14)
    write_bytes(original)
    lookahead = scanner.scan(candidate, held, CUTOFF)
    marker, boundary = _marker_and_boundary(store, lookahead.frames[2])
    old_proof = lookahead.scope_evidence(boundary)
    expected_old_anchor = (
        scanner.checkout_anchor_reference(store, reviewer_area)
        if initially_anchored
        else None
    )
    assert old_proof.anchor_ref == expected_old_anchor
    command = InboxCommand(marker.marker_id, PROJECT, marker)
    enqueue_command(store.root, command)
    with store.writer() as writer:
        (receipt,) = drain_inbox(writer, (old_proof,)).receipts
    assert receipt.disposition is MarkerDisposition.ACCEPTED
    assert receipt.anchor_ref == expected_old_anchor

    reopened = Ledger.open(store.root, PROJECT)
    view = reopened.as_of()
    assert view.checkpoints == (held,)
    (accepted,) = (
        revision.record
        for revision in view.current
        if isinstance(revision.record, ScopeEnrollment)
    )
    files.checkout_paths.add(review)
    expanded = replace(
        registration, checkout_anchors=(*registration.checkout_anchors, review)
    )
    (updated,) = scanner.discover(expanded)
    fresh = scanner.scan(updated, held, CUTOFF)
    _, fresh_boundary = _marker_and_boundary(reopened, fresh.frames[2])
    assert fresh_boundary == accepted.boundary
    proof = fresh.scope_evidence(fresh_boundary)
    assert proof.anchor_ref == scanner.checkout_anchor_reference(reopened, review)

    if initially_anchored:
        with pytest.raises(ValueError, match="fresh evidence"):
            updated.with_enrollment(accepted, batch=fresh, evidence=proof)
        return

    no_proof = scanner.scan(updated.with_enrollment(accepted), held, CUTOFF)
    assert no_proof.cursor == held.cursor
    assert no_proof.commit_frames == ()
    assert _codes(no_proof) == {DiagnosticCode.BOUNDARY_UNVERIFIED}

    wrong_receipt = replace(proof, boundary=replace(fresh_boundary, receipt_ref=None))
    with pytest.raises(ValueError, match="fresh evidence"):
        updated.with_enrollment(accepted, batch=fresh, evidence=wrong_receipt)
    selected = updated.with_enrollment(accepted, batch=fresh, evidence=proof)
    write_bytes(original.replace(_usage(11), _usage(91)))
    stale = scanner.scan(selected, held, CUTOFF)
    assert stale.cursor == held.cursor
    assert stale.commit_frames == ()
    assert _codes(stale) == {DiagnosticCode.BOUNDARY_UNVERIFIED}

    write_bytes(original)
    admitted = scanner.scan(selected, held, CUTOFF)
    assert _codes(admitted) == set()
    assert [(frame.ordinal, tokens) for frame, tokens in _fixture_debits(admitted)] == [
        (4, 11),
        (5, 14),
    ]
    assert admitted.commit_frames[1].eligibility is Eligibility.EXCLUDED
    assert admitted.cursor.offset == len(original)
    reopened.apply(LedgerBatch(checkpoint=_checkpoint(admitted), prior_checkpoint=held))

    final = Ledger.open(store.root, PROJECT)
    assert final.command_receipt(command) == receipt
    assert accepted.anchor_ref is None
    assert accepted in [revision.record for revision in final.as_of().current]


def _claude_line(kind, *, session=SESSION, **fields):
    return (
        json.dumps(
            {"type": kind, "sessionId": str(session), **fields}, ensure_ascii=True
        ).encode()
        + b"\n"
    )


def _claude_timed(kind, cwd, *, time=AFTER, request=None):
    fields = {"cwd": str(cwd), "version": "2.1.318", "timestamp": time.isoformat()}
    if request is not None:
        fields.update(
            requestId=request,
            message={"id": f"message-{request}", "usage": {"output_tokens": 4}},
        )
    return _claude_line(kind, **fields)


def _claude_cost(**extra):
    model_usage = {
        "inputTokens": 3,
        "outputTokens": 4,
        "cacheReadInputTokens": 5,
        "cacheCreationInputTokens": 6,
        "cacheCreationEphemeral5mInputTokens": 2,
        "cacheCreationEphemeral1hInputTokens": 4,
        "thinkingTokens": 1,
        "webSearchRequests": 9,
        "costUSD": 123.45,
        "private": "model-private",
    }
    fields = {
        "startTime": 9_999_999_999_999,
        "totalCostUSD": 123.45,
        "modelUsage": {"claude-opus-5-5": model_usage},
        "private": "cost-private",
    }
    return _claude_line("cost-state", **(fields | extra))


def test_native_claude_bookkeeping_preserves_timed_segment_and_safe_sideband(
    native_scanner,
):
    scanner = _scanner()
    files, registration = native_scanner
    store = files.evidence
    (root,) = registration.source_roots
    (checkout,) = registration.checkout_anchors
    path = root / "native.jsonl"
    owner_id = UUID(int=12345)
    owner = _claude_line(
        "session-owner",
        accountUuid=str(owner_id),
        organizationUuid="organization-private",
        arbitrary="owner-private",
    )
    later = AFTER + timedelta(seconds=1)
    files.contents[path] = (
        owner
        + _claude_cost()
        + _claude_timed("user", checkout)
        + _claude_timed("assistant", checkout, request="first")
        + _claude_line(
            "api-request-blob",
            hash="blob-private",
            message={"value": "request-private"},
        )
        + _claude_line("atis-latch", atis="latch-private")
        + _claude_line(
            "last-prompt", lastPrompt="prompt-private", leafUuid="leaf-private"
        )
        + _claude_line("tools-used", tools=["tool-private"])
        + _claude_line("mode", mode="mode-private", cwd="/unrelated-private")
        + owner
        + _claude_timed("assistant", checkout, time=later, request="second")
        + _claude_cost()
    )

    (candidate,) = scanner.discover(registration)
    batch = scanner.scan(candidate, None, CUTOFF)
    assert _codes(batch) == set()
    assert [frame.ordinal for frame in batch.frames] == [2, 3, 10]
    assert batch.commit_frames == batch.frames
    assert [frame.row["requestId"] for frame in batch.frames[1:]] == ["first", "second"]
    assert len({frame.segment_ref for frame in batch.frames}) == 1
    assert [frame.eligibility for frame in batch.frames] == [Eligibility.ELIGIBLE] * 3
    assert batch.observed_through == later

    assert [frame.ordinal for frame in batch.sideband] == [0, 1, 9, 11]
    assert [frame.ordinal for frame in batch.commit_sideband] == [9, 11]
    assert [frame.timed_ordinal for frame in batch.sideband] == [None, None, 3, 10]
    assert [frame.segment_ref for frame in batch.sideband] == [
        None,
        None,
        batch.frames[0].segment_ref,
        batch.frames[0].segment_ref,
    ]
    owner_record, terminal = batch.commit_sideband
    assert owner_record.kind is scanner.SidebandKind.SESSION_OWNER
    assert owner_record.content == {
        "account_ref": store.pseudonymize("claude-account", str(owner_id)),
    }
    assert terminal.kind is scanner.SidebandKind.COST_STATE
    assert terminal.content == {
        "modelUsage": {
            "claude-opus-5-5": {
                "inputTokens": 3,
                "outputTokens": 4,
                "cacheReadInputTokens": 5,
                "cacheCreationInputTokens": 6,
                "cacheCreationEphemeral5mInputTokens": 2,
                "cacheCreationEphemeral1hInputTokens": 4,
            },
        },
    }
    assert terminal.provider is Provider.CLAUDE
    assert terminal.session_ref == candidate.session_ref
    assert terminal.stream_ref == candidate.stream_ref
    assert not hasattr(terminal, "observed_at")
    assert not hasattr(terminal, "eligibility")
    assert not hasattr(terminal, "pre_cutoff")
    _, invented = _marker_and_boundary(store, batch.frames[-1])
    assert batch.scope_evidence(replace(invented, ordinal=terminal.ordinal)) is None
    assert (
        batch.coverage(
            (
                scanner.FrameClassification(
                    terminal.ordinal, scanner.CoverageKind.UNFAMILIAR_USAGE
                ),
            )
        )
        == ()
    )
    assert batch.cursor.offset == len(files.contents[path])
    assert "-private" not in repr(batch)
    assert str(owner_id) not in repr(batch)


def test_native_claude_sideband_respects_enrollment_frontier_and_restart(
    scanner_replay_ledger,
):
    scanner = _scanner()
    files, registration, store, _ = scanner_replay_ledger
    (root,) = registration.source_roots
    (checkout,) = registration.checkout_anchors
    review = root.parent / "review"
    unrelated = root.parent / "unrelated"
    path = root / "native.jsonl"
    before = _claude_timed("user", checkout, time=BEFORE) + _claude_cost()
    complete = (
        before
        + _claude_timed("user", review)
        + _claude_timed("assistant", review, request="unrelated-before-enrollment")
        + _claude_cost()
        + _claude_timed("assistant", review, request="first-eligible")
        + _claude_timed("user", review)
    )
    torn_terminal = _claude_cost()
    files.contents[path] = complete + torn_terminal[:-1]
    (candidate,) = scanner.discover(registration)
    lookahead = scanner.scan(candidate, None, CUTOFF)
    assert lookahead.cursor.offset == len(before)
    assert [entry.ordinal for entry in lookahead.sideband] == [1, 4]
    assert lookahead.commit_sideband == ()
    assert lookahead.observed_through == BEFORE

    marker, boundary = _marker_and_boundary(store, lookahead.frames[-2])
    proof = lookahead.scope_evidence(boundary)
    assert proof.anchor_ref is None
    held = _checkpoint(lookahead)
    store.apply(LedgerBatch(checkpoint=held))
    enqueue_command(store.root, InboxCommand(marker.marker_id, PROJECT, marker))
    with store.writer() as writer:
        (receipt,) = drain_inbox(writer, (proof,)).receipts
    assert receipt.disposition is MarkerDisposition.ACCEPTED

    reopened = Ledger.open(store.root, PROJECT)
    assert reopened.as_of().checkpoints == (held,)
    (accepted,) = (
        revision.record
        for revision in reopened.as_of().current
        if isinstance(revision.record, ScopeEnrollment)
    )
    (rediscovered,) = scanner.discover(registration)
    fresh = scanner.scan(rediscovered, held, CUTOFF)
    _, fresh_boundary = _marker_and_boundary(reopened, fresh.frames[-2])
    selected = rediscovered.with_enrollment(
        accepted, batch=fresh, evidence=fresh.scope_evidence(fresh_boundary)
    )
    admitted = scanner.scan(selected, held, CUTOFF)
    assert admitted.cursor.offset == len(complete)
    assert [frame.ordinal for frame in admitted.commit_frames] == [2, 3, 5, 6]
    assert [frame.eligibility for frame in admitted.commit_frames] == [
        Eligibility.EXCLUDED,
        Eligibility.EXCLUDED,
        Eligibility.ELIGIBLE,
        Eligibility.ELIGIBLE,
    ]
    assert admitted.commit_frames[-2].row["requestId"] == "first-eligible"
    assert [entry.ordinal for entry in admitted.sideband] == [4]
    assert admitted.commit_sideband == ()
    committed = _checkpoint(admitted)
    measured = _claude_fixture_observation(reopened, admitted.commit_frames[-2])
    reopened.apply(LedgerBatch((measured,), committed, held))

    files.contents[path] += (
        torn_terminal[-1:] + _claude_timed("user", unrelated) + _claude_cost()
    )
    reopened = Ledger.open(store.root, PROJECT)
    (durable,) = reopened.as_of().checkpoints
    (rediscovered,) = scanner.discover(registration)
    selected = rediscovered.with_enrollment(accepted)
    after_restart = scanner.scan(selected, durable, CUTOFF)
    assert [entry.ordinal for entry in after_restart.sideband] == [7, 9]
    assert [entry.ordinal for entry in after_restart.commit_sideband] == [7]
    assert after_restart.commit_sideband[0].timed_ordinal == 6
    assert after_restart.commit_frames == ()
    assert after_restart.observed_through is None
    assert after_restart.cursor.offset == len(complete + torn_terminal)
    assert _codes(after_restart) == set()

    excluded = scanner.scan(
        selected.with_exclusion(after_restart.frames[0]), durable, CUTOFF
    )
    assert [entry.ordinal for entry in excluded.commit_sideband] == [7]
    assert excluded.cursor.offset == len(files.contents[path])


@pytest.mark.parametrize(
    ("bad_row", "gap"),
    [
        (
            _claude_line("unknown-sideband", arbitrary="private"),
            DiagnosticCode.MALFORMED_USAGE,
        ),
        (_claude_line("tools-used", tools="private"), DiagnosticCode.MALFORMED_USAGE),
        (
            _claude_line("tools-used", tools=[{"name": "private"}]),
            DiagnosticCode.MALFORMED_USAGE,
        ),
        (_claude_line("tools-used", tools=[""]), DiagnosticCode.MALFORMED_USAGE),
        (
            _claude_cost(modelUsage={"claude-opus-5-5": {"outputTokens": -1}}),
            DiagnosticCode.MALFORMED_USAGE,
        ),
        (_claude_cost(timestamp=AFTER.isoformat()), DiagnosticCode.MALFORMED_USAGE),
        (b'{"type":"mode","mode":"private"}\n', DiagnosticCode.IDENTITY_CONFLICT),
        (
            _claude_line("mode", session=UUID(int=444), mode="private"),
            DiagnosticCode.IDENTITY_CONFLICT,
        ),
    ],
)
def test_native_claude_untimed_drift_or_identity_is_a_gap(monkeypatch, bad_row, gap):
    policy = ScannerPolicy(monkeypatch, PROJECT, CUTOFF)
    checkout = policy.checkout
    batch = policy.scan(
        _claude_timed("user", checkout)
        + bad_row
        + _claude_cost()
        + _claude_timed("assistant", checkout, request="after-gap")
    )
    assert _codes(batch) == {gap}
    assert batch.commit_sideband == ()
    assert all(frame.ordinal != 1 for frame in batch.frames)
    if batch.cursor is not None:
        assert [entry.ordinal for entry in batch.sideband] == [2]
        assert batch.sideband[0].segment_ref is None
        assert batch.frames[0].segment_ref != batch.frames[-1].segment_ref
    assert "private" not in repr(batch)


def _claude_fixture_observation(store, frame):
    assert frame.eligibility is Eligibility.ELIGIBLE
    request = store.pseudonymize("fixture-request", frame.row["requestId"])
    message = store.pseudonymize("fixture-message", frame.row["message"]["id"])
    boundary = SourceBoundary(
        frame.provider,
        frame.stream_ref,
        frame.session_ref,
        frame.ordinal,
        BoundaryKind.REQUEST,
        request,
    )
    return Revision(
        store.pseudonymize("fixture-observation", request.value),
        1,
        UsageObservation(
            boundary,
            frame.observed_at,
            frame.client_version,
            frame.format_version,
            TokenCounts(output_tokens=4),
            Availability.PARTIAL,
            request,
            message,
        ),
    )


def test_native_claude_prior_excluded_segment_cannot_gain_terminal_admission(
    native_scanner,
):
    scanner = _scanner()
    files, registration = native_scanner
    store = _ReplayEvidence(
        b"scanner-terminal-policy", PROJECT, [LedgerView(PROJECT, 0, (), ())]
    )
    files.evidence = store
    (root,) = registration.source_roots
    (checkout,) = registration.checkout_anchors
    newly_registered = root.parent / "later-anchor"
    files.checkout_paths.add(newly_registered)
    path = root / "native.jsonl"
    files.contents[path] = (
        _claude_timed("user", checkout)
        + _claude_timed("assistant", checkout, request="prior-admitted")
        + _claude_timed("assistant", newly_registered, request="historically-excluded")
    )

    (candidate,) = scanner.discover(registration)
    lookahead = scanner.scan(candidate, None, CUTOFF)
    selected = candidate.with_exclusion(lookahead.frames[-1])
    initial = scanner.scan(selected, None, CUTOFF)
    assert initial.commit_frames[-1].eligibility is Eligibility.EXCLUDED
    earlier = _claude_fixture_observation(store, initial.commit_frames[-2])
    checkpoint = _checkpoint(initial)
    store.apply(LedgerBatch((earlier,), checkpoint))

    files.contents[path] += _claude_cost()
    durable = store.as_of()
    assert durable.checkpoints == (checkpoint,)
    assert durable.current == (earlier,)
    expanded = replace(registration, checkout_anchors=(checkout, newly_registered))
    (updated,) = scanner.discover(expanded)
    result = scanner.scan(updated, checkpoint, CUTOFF)
    assert result.frames == result.commit_frames == ()
    assert result.observed_through is None
    (terminal,) = result.sideband
    assert terminal.timed_ordinal == 2
    assert result.commit_sideband == ()
    assert result.cursor.offset == len(files.contents[path])


def _native_startup_rows(cwd):
    success, additional, user = (str(UUID(int=n)) for n in (201, 202, 203))
    queue = {
        "type": "queue-operation",
        "timestamp": AFTER.isoformat(),
        "sessionId": str(SESSION),
    }
    native = {
        "timestamp": AFTER.isoformat(),
        "sessionId": str(SESSION),
        "version": "2.1.318",
        "cwd": str(cwd),
        "entrypoint": "sdk-cli",
        "gitBranch": "private-branch",
        "userType": "external",
        "isSidechain": False,
    }
    hook = {
        "hookEvent": "SessionStart",
        "hookName": "fixture-hook",
        "toolUseID": "tool-fixture",
    }
    return [
        {**queue, "operation": "enqueue", "content": "private-queued-input"},
        {**queue, "operation": "dequeue"},
        {
            **native,
            "type": "attachment",
            "uuid": success,
            "parentUuid": None,
            "attachment": {
                **hook,
                "type": "hook_success",
                "command": "private-hook",
                "content": "private-context",
                "stdout": "",
                "stderr": "",
                "durationMs": 1,
                "exitCode": 0,
            },
        },
        {
            **native,
            "type": "attachment",
            "uuid": additional,
            "parentUuid": success,
            "rendered": [],
            "renderedRole": "user",
            "attachment": {**hook, "type": "hook_additional_context", "content": []},
        },
        {
            **native,
            "type": "user",
            "uuid": user,
            "parentUuid": additional,
            "message": {"role": "user", "content": "private-prompt"},
        },
    ]


def _startup_bytes(rows):
    return b"".join(
        row if isinstance(row, bytes) else json.dumps(row).encode() + b"\n"
        for row in rows
    )


def test_claude_startup_prefix_preserves_ordinals_and_archive_authentication(
    native_scanner,
):
    scanner = _scanner()
    files, registration = native_scanner
    (root,) = registration.source_roots
    (checkout,) = registration.checkout_anchors
    path = root / "startup.jsonl"
    rows = _native_startup_rows(checkout)
    rows.insert(0, _claude_line("session-owner", accountUuid=str(UUID(int=205))))
    rows.insert(3, _claude_line("atis-latch", atis="private-latch"))
    rows.append(
        {
            **rows[-2],
            "parentUuid": rows[-1]["uuid"],
            "uuid": str(UUID(int=206)),
        }
    )
    payload = _startup_bytes(rows)
    files.contents[path] = payload
    (candidate,) = scanner.discover(registration)
    batch = scanner.scan(candidate, None, CUTOFF)
    assert [frame.ordinal for frame in batch.frames] == [6, 7]
    assert batch.frames == batch.commit_frames
    assert all(frame.eligibility is Eligibility.ELIGIBLE for frame in batch.frames)
    assert [frame.row["type"] for frame in batch.frames] == ["user", "attachment"]
    assert batch.frames[-1].row["attachment"]["type"] == "hook_additional_context"
    assert batch.observed_through == AFTER
    assert _codes(batch) == set()
    prior = _checkpoint(batch)

    del files.contents[path]
    archive = root / "archived.jsonl"
    continuation = _claude_timed("assistant", checkout, request="continuation")
    files.contents[archive] = payload + continuation
    (archived,) = scanner.discover(registration)
    replay = scanner.scan(archived, prior, CUTOFF)
    assert [frame.ordinal for frame in replay.commit_frames] == [8]
    assert replay.cursor.source_ref == prior.cursor.source_ref
    assert replay.cursor.offset == len(payload + continuation)

    files.contents[archive] = (
        payload.replace(b"private-queued-input", b"changed-queued-input") + continuation
    )
    changed = scanner.scan(archived, prior, CUTOFF)
    assert changed.commit_frames == ()
    assert _codes(changed) == {DiagnosticCode.OVERLAP_UNVERIFIED}


@pytest.mark.parametrize(
    "change",
    [
        "unknown",
        "malformed",
        "untimed-drift",
        "foreign",
        "usage",
        "wrong-event",
        "sidechain",
        "wrong-route",
        "success-parent",
        "additional-parent",
        "success-top-key",
        "success-hook-key",
        "additional-top-key",
        "additional-hook-key",
        "duplicate",
        "reordered",
        "missing-enqueue",
        "missing-dequeue",
        "missing-context",
        "wrong-user-parent",
        "invalid-time",
        "invalid-hook-id",
        "repeated-id",
        "invalid-user",
        "wrong-version",
        "eof",
    ],
)
def test_claude_startup_prefix_requires_the_entire_proven_native_chain(
    monkeypatch, change
):
    policy = ScannerPolicy(monkeypatch, PROJECT, CUTOFF)
    rows = _native_startup_rows(policy.checkout)
    enqueue, dequeue, success, context, user = rows
    if change == "unknown":
        rows.insert(1, {**dequeue, "type": "unknown-startup"})
    elif change == "malformed":
        rows.insert(1, b'{"type": "broken"\n')
    elif change == "untimed-drift":
        rows.insert(1, _claude_line("tools-used", tools=[{"label": "private"}]))
    elif change == "foreign":
        enqueue["sessionId"] = str(UUID(int=404))
    elif change == "usage":
        enqueue["usage"] = {"output_tokens": 999}
    elif change == "wrong-event":
        context["attachment"]["hookEvent"] = "UserPromptSubmit"
    elif change == "sidechain":
        success["isSidechain"] = True
    elif change == "wrong-route":
        success["entrypoint"] = "unverified-route"
    elif change == "success-parent":
        success["parentUuid"] = str(UUID(int=404))
    elif change == "additional-parent":
        context["parentUuid"] = str(UUID(int=404))
    elif change == "success-top-key":
        success["extra"] = "private"
    elif change == "success-hook-key":
        success["attachment"]["extra"] = "private"
    elif change == "additional-top-key":
        context["extra"] = "private"
    elif change == "additional-hook-key":
        context["attachment"]["extra"] = "private"
    elif change == "duplicate":
        rows.insert(1, enqueue.copy())
    elif change == "reordered":
        rows[0:2] = [dequeue, enqueue]
    elif change == "missing-enqueue":
        rows.remove(enqueue)
    elif change == "missing-dequeue":
        rows.remove(dequeue)
    elif change == "missing-context":
        rows.remove(context)
    elif change == "wrong-user-parent":
        user["parentUuid"] = success["uuid"]
    elif change == "invalid-time":
        success["timestamp"] = "private"
    elif change == "invalid-hook-id":
        context["uuid"] = "private"
    elif change == "repeated-id":
        user["uuid"] = success["uuid"]
    elif change == "invalid-user":
        user["message"]["role"] = "assistant"
    elif change == "wrong-version":
        context["version"] = "1.0"
    else:
        assert change == "eof"
        rows.pop()

    batch = policy.scan(_startup_bytes(rows))
    assert batch.commit_frames == ()
    assert batch.observed_through is None
    if batch.cursor is not None:
        assert batch.cursor.offset == 0
        assert batch.frames and batch.frames[0].boundary_only
    if change == "foreign":
        assert _codes(batch) == {DiagnosticCode.IDENTITY_CONFLICT}
    if change == "eof":
        assert _codes(batch) == {DiagnosticCode.UNSUPPORTED_FORMAT}
    if change in {"malformed", "untimed-drift", "invalid-time"}:
        assert (
            DiagnosticCode.MALFORMED_USAGE in _codes(batch) or batch.cursor.offset == 0
        )


def _native_startup_tool_turn(checkout, state, command_id):
    call, result, attachment, target = (str(UUID(int=n)) for n in (207, 208, 209, 210))
    receipt = json.dumps({"command_id": str(command_id), "status": "queued"})
    argv = [
        "aitm-usage",
        "--project",
        str(state),
        "scope",
        "mark",
        "--marker",
        str(state / "fixture-marker.json"),
        "--session-id",
        str(SESSION),
        "--json",
    ]
    common = {
        "cwd": str(checkout),
        "version": "2.1.318",
        "isSidechain": False,
        "timestamp": AFTER.isoformat(),
        "sessionId": str(SESSION),
    }
    usage = {
        "input_tokens": 2,
        "output_tokens": 4,
        "cache_read_input_tokens": 0,
        "cache_creation_input_tokens": 0,
    }

    def assistant(ident, request, **fields):
        return {
            **common,
            "type": "assistant",
            "uuid": ident,
            "requestId": request,
            "message": {
                "type": "message",
                "id": f"message-{request}",
                "model": "claude-opus-5-5",
                "role": "assistant",
                "usage": usage,
                "stop_reason": "end_turn",
                "content": [],
                **fields,
            },
        }

    first = assistant(
        call,
        "bash-request",
        stop_reason="tool_use",
        content=[
            {
                "type": "tool_use",
                "id": "fixture-tool",
                "name": "Bash",
                "input": {"command": shlex.join(argv)},
            }
        ],
    )
    return [
        first,
        {
            **common,
            "type": "user",
            "uuid": result,
            "parentUuid": call,
            "sourceToolAssistantUUID": call,
            "message": {
                "role": "user",
                "content": [
                    {
                        "type": "tool_result",
                        "tool_use_id": "fixture-tool",
                        "content": receipt,
                    },
                ],
            },
            "toolUseResult": {"stdout": receipt, "stderr": "", "interrupted": False},
        },
        {
            **common,
            "type": "attachment",
            "uuid": attachment,
            "parentUuid": result,
            "attachment": {"type": "output_style", "style": "fixture"},
        },
        {**common, "type": "api-request", "id": "native-client-request"},
        {
            **assistant(target, "measured-request"),
            "parentUuid": attachment,
            "requestRef": "native-client-request",
        },
    ]


@pytest.mark.parametrize("marker_first", [True, False])
def test_claude_startup_prefix_enrolls_first_outside_request_through_service(
    request, monkeypatch, marker_first
):
    case = request.getfixturevalue("collector_policy")
    registration, store = _observed_startup_collector(case, monkeypatch)
    source_files = case.native.contents
    (root,) = registration.source_roots
    (checkout,) = registration.checkout_anchors
    outside = root.parent / "review-private"
    unrelated = root.parent / "unrelated-private"
    project_id = store.identity.project_id
    session = session_reference(store, Provider.CLAUDE, str(SESSION))
    command_id = UUID(int=211)
    marker = ScopeMarker(
        command_id,
        Provider.CLAUDE,
        session,
        1,
        BoundaryKind.REQUEST,
        claude_request_boundary_reference(store, session, command_id),
        BEFORE,
        ItemKey(ItemKind.ISSUE, 87),
        WorkPhase.SOURCE_REVIEW,
        store.pseudonymize("participant", "reviewer"),
        project_id,
        ReviewRole.REVIEWER,
        claude_receipt_reference(store, session, command_id),
    )
    remember_claude_session(store, session)
    command = InboxCommand(command_id, project_id, marker)
    path = root / "startup.jsonl"
    rows = _native_startup_rows(outside)
    # The hooks claim the project checkout, while the first real user is outside it.
    rows[2]["cwd"] = rows[3]["cwd"] = str(checkout)
    raw = _startup_bytes(
        rows + _native_startup_tool_turn(outside, store.root, command_id)
    ) + _claude_timed("assistant", unrelated, request="unrelated")
    source_files[path] = raw
    if not marker_first:
        report = collect_once(registration, store)
        assert report.held_sources == 1
        before = store.as_of()
        assert before.checkpoints[0].cursor.offset == len(_startup_bytes(rows[:4]))
        assert not any(
            isinstance(revision.record, UsageObservation) for revision in before.current
        )
        store = Ledger.open(store.root, project_id)
    enqueue_command(store.root, command)
    accepted = collect_once(registration, store)
    assert accepted.deferred_sources == 1
    assert store.command_receipt(command).disposition is MarkerDisposition.ACCEPTED
    assert not any(
        isinstance(revision.record, UsageObservation)
        for revision in store.as_of().current
    )

    reopened = Ledger.open(store.root, project_id)
    report = collect_once(registration, reopened)
    assert report.held_sources == 1
    view = reopened.as_of()
    (usage,) = (
        revision.record
        for revision in view.current
        if isinstance(revision.record, UsageObservation)
    )
    assert usage.boundary.ordinal == 9
    assert usage.boundary.receipt_ref == marker.receipt_ref
    assert usage.tokens.output_tokens == 4
    assert resolve_scope(usage, view).scope.marker == marker
    assert view.checkpoints[0].cursor.offset < len(source_files[path])
    again = collect_once(registration, Ledger.open(store.root, project_id))
    assert again.sequence == view.sequence


def _observed_startup_collector(case, monkeypatch):
    from aitm_usage import service

    store = case.ledger
    case.configure()
    attach_scope_inbox_ledger(monkeypatch, store)
    case.use_ledger_rows()
    monkeypatch.setattr(service, "drain_inbox", drain_inbox)
    pinned_sessions = object()
    session_files = {}
    child, read, publish = (
        service._private_child,
        service._read_private,
        service._publish,
    )

    def private_child(pin, name, *, create):
        if name == service.CLAUDE_SESSIONS_NAME:
            return nullcontext(pinned_sessions if create or session_files else None)
        return child(pin, name, create=create)

    def read_private(pin, name):
        return session_files.get(name) if pin is pinned_sessions else read(pin, name)

    def publish_private(pin, name, data, **options):
        if pin is pinned_sessions:
            assert not options and name not in session_files
            session_files[name] = data
            return True
        return publish(pin, name, data, **options)

    monkeypatch.setattr(service, "_private_child", private_child)
    monkeypatch.setattr(service, "_read_private", read_private)
    monkeypatch.setattr(service, "_publish", publish_private)
    return service.load_registration(store), store


def test_capture_position_counts_absolute_rows_and_pins_torn_prefix(
    native_scanner, monkeypatch
):
    scanner = _scanner()
    files, registration = native_scanner
    (root,) = registration.source_roots
    (checkout,) = registration.checkout_anchors
    path = root / "live.jsonl"
    complete = _header(checkout, originator="Codex Desktop", source="vscode") + _usage(
        11
    )
    files.contents[path] = complete
    (source,) = scanner.discover(registration)
    checkpoint = _checkpoint(scanner.scan(source, None, CUTOFF))
    assert checkpoint.cursor.offset == len(complete)

    monkeypatch.setattr(scanner, "_MAX_ROW_BYTES", 1024)
    complete += b"malformed\n" + b"x" * 1600 + b"\n"
    torn = b'{"unfinished":'
    files.contents[path] = complete + torn
    armed = scanner._capture_position(source, checkpoint.cursor)

    assert armed.cursor.offset == len(complete + torn)
    assert armed.next_ordinal == 5
    assert armed.partial_ordinal == 4
    assert armed.provider is Provider.CODEX
    assert armed.native_surface is scanner.NativeSurface.CODEX_DESKTOP_MACOS
    assert armed.client_version is ClientVersion.CODEX_0_167_0_ALPHA_3_2
    assert armed.format_version == 1

    files.contents[path] += b" true}\n" + _usage(17)
    assert (
        scanner._capture_position(source, checkpoint.cursor, fixed=armed.cursor)
        == armed
    )
    bounded = scanner.scan(source, checkpoint, CUTOFF, _capture_limit=armed.cursor)
    ordinary = scanner.scan(source, checkpoint, CUTOFF)
    assert bounded.cursor.offset == len(complete)
    assert bounded.frames == ()
    assert [frame.ordinal for frame in ordinary.frames] == [5]


def test_capture_position_authenticates_zero_origin_and_rejects_truncation(
    native_scanner,
):
    scanner = _scanner()
    files, registration = native_scanner
    (root,) = registration.source_roots
    path = root / "live.jsonl"
    unanchored = root.parent / "unanchored"
    files.contents[path] = _header(unanchored) + _usage(11)
    (source,) = scanner.discover(registration)
    held = scanner.scan(source, None, CUTOFF)
    assert held.cursor.offset == 0

    zero = scanner._capture_position(source, held.cursor, fixed=held.cursor)
    assert zero.cursor == held.cursor
    assert zero.next_ordinal == 0
    assert zero.partial_ordinal is None

    files.contents[path] = b""
    with pytest.raises(scanner._CaptureDiscontinuity):
        scanner._capture_position(source, held.cursor)
    with pytest.raises(ValueError):
        scanner._capture_position(source, None)


def test_capture_position_rejects_rewritten_saved_bytes(native_scanner):
    scanner = _scanner()
    files, registration = native_scanner
    (root,) = registration.source_roots
    (checkout,) = registration.checkout_anchors
    path = root / "live.jsonl"
    header = _header(checkout)
    files.contents[path] = header + _usage(11)
    (source,) = scanner.discover(registration)
    armed = scanner._capture_position(source, None)

    files.contents[path] = header + _usage(18) + _usage(23)
    with pytest.raises(scanner._CaptureDiscontinuity):
        scanner._capture_position(source, None, fixed=armed.cursor)
    assert (
        scanner.scan(source, None, CUTOFF, _capture_limit=armed.cursor).cursor is None
    )


def test_capture_locator_presence_finds_moved_inode_and_replacement_type(
    native_scanner, monkeypatch
):
    scanner = _scanner()
    files, registration = native_scanner
    evidence = files.evidence
    (root,) = registration.source_roots
    (checkout,) = registration.checkout_anchors
    path = root / "live.jsonl"
    archive = root / "private-archive"
    host = NativeDirectoryMetadata(files, root, archive)
    host.install(monkeypatch)
    files.contents[path] = _header(checkout)
    (source,) = scanner.discover(registration)
    original_size = len(files.contents[path])

    def presence():
        return scanner._capture_locator_presence(
            root, evidence, source.locator_ref, source.incarnation_ref
        )

    initial = presence()
    assert initial.at_locator and initial.same_incarnation
    assert initial.locator_size == original_size
    assert initial.locator_is_original
    archived = archive / "moved.data"
    files.contents[archived] = files.contents.pop(path)
    files.identities[archived] = files.identities.pop(path)
    moved = presence()
    assert not moved.at_locator and moved.same_incarnation
    assert moved.locator_size is None
    host.mkdir(path)
    replaced = presence()
    assert replaced.at_locator and replaced.same_incarnation
    assert replaced.locator_size is None
    del host.descriptors[files.identities.pop(path)]
    files.contents[path] = b"replacement"
    replaced_file = presence()
    assert replaced_file.at_locator and replaced_file.same_incarnation
    assert replaced_file.locator_size == len(b"replacement")
    assert not replaced_file.locator_is_original
    del files.contents[archived]
    assert presence().at_locator and not presence().same_incarnation
    del files.contents[path]
    absent = presence()
    assert not absent.at_locator and not absent.same_incarnation


def test_capture_locator_presence_rechecks_earlier_directory_after_rename(
    native_scanner, monkeypatch
):
    scanner = _scanner()
    files, registration = native_scanner
    (root,) = registration.source_roots
    (checkout,) = registration.checkout_anchors
    path = root / "live.jsonl"
    earlier = root / "first"
    later = root / "second"
    original = earlier / "nested"
    host = NativeDirectoryMetadata(files, root, earlier, original, later)
    host.install(monkeypatch)
    files.contents[path] = _header(checkout)
    (source,) = scanner.discover(registration)
    del files.contents[path]
    raced = False

    @contextmanager
    def move_earlier_after_walk(fd):
        nonlocal raced
        with host.scandir(fd) as entries:
            yield entries
        if host.descriptors[fd] == later:
            host.versions[earlier] += 1
            raced = True

    monkeypatch.setattr(scanner._directory_filesystem, "scan", move_earlier_after_walk)
    with pytest.raises(OSError):
        scanner._capture_locator_presence(
            root, files.evidence, source.locator_ref, source.incarnation_ref
        )
    assert raced


def test_capture_locator_presence_fails_closed_on_unreadable_directory(
    native_scanner, monkeypatch
):
    scanner = _scanner()
    files, registration = native_scanner
    (root,) = registration.source_roots
    unreadable = root / "unreadable"
    host = NativeDirectoryMetadata(files, root, unreadable)
    host.install(monkeypatch)
    path = root / "live.jsonl"
    files.contents[path] = _header(files.checkout)
    (source,) = scanner.discover(registration)
    del files.contents[path]

    def scandir(fd):
        if host.descriptors[fd] == unreadable:
            raise PermissionError("Observed unreadable native directory")
        return host.scandir(fd)

    monkeypatch.setattr(scanner._directory_filesystem, "scan", scandir)
    with pytest.raises(PermissionError, match="Observed unreadable native directory"):
        scanner._capture_locator_presence(
            root, files.evidence, source.locator_ref, source.incarnation_ref
        )

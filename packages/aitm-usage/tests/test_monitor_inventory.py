"""Admission inventory behavior on the existing native selected-read paths."""

import json
import os
import stat
import subprocess
import sys
from contextlib import contextmanager, nullcontext
from dataclasses import replace
from datetime import UTC, datetime
from hashlib import sha256
from importlib import import_module
from pathlib import Path
from shutil import copyfile, copytree
from time import time_ns
from types import SimpleNamespace
from unittest.mock import Mock
from uuid import UUID

import pytest
from grok_capture_policy_cases import grok_capture_policy as grok_capture_policy
from qualification_policy_cases import qualification_policy
from scanner_policy_cases import NativeDirectoryMetadata, NativeTranscriptFiles
from test_codex import CUTOFF
from test_grok import FIXTURES, GROK_BINARY, SESSION
from test_monitor_adapters import _desktop
from test_monitor_journal import (
    COPY,
    LIVE,
    A,
    NativeJournalFixture,
    _MemoryJournalTranscripts,
)

from aitm_usage import monitor_registry
from aitm_usage.ledger import LedgerError
from aitm_usage.monitor_journal import RoutingJournal
from aitm_usage.monitor_registry import (
    BoundaryUnavailable,
    CaptureChange,
    Registry,
    SourceApprovalRequest,
)
from aitm_usage.monitor_scope import ScopeState
from aitm_usage.sources import grok as grok_source
from aitm_usage.sources.adapter import ProviderAdapter
from aitm_usage.sources.grok import GrokAdapter, GrokOrigin
from aitm_usage.sources.scan import _InventoryUnavailable, _OriginCache
from aitm_usage.sources.transcript_directory import TranscriptDirectoryEntry

source_scan = import_module("aitm_usage.sources.scan")
_REVALIDATE_CATALOG = source_scan._revalidate_catalog

pytestmark = pytest.mark.usefixtures("legacy_monitor_qualification")


@pytest.fixture
def inventory_policy(monkeypatch):
    authority = qualification_policy(monkeypatch, LIVE, CUTOFF)
    writer = authority.writer
    writer.lease.identities = ((1, 90),)
    files = NativeTranscriptFiles(monkeypatch)
    root = authority.locator._source._registration
    assert files.root == root.path
    files.write(files.root / "active.jsonl", _desktop(files.checkout))
    parked = files.root / "parked.jsonl"
    parked_rows = _desktop(files.checkout)
    parked_rows[0]["payload"]["id"] = str(UUID(int=2026))
    files.write(parked, parked_rows)
    stamp = 10_000_000_000
    case = SimpleNamespace(
        writer=writer,
        foreign=authority.foreign,
        root=root,
        parked=parked,
        stamp=stamp,
        now=stamp + source_scan._INVENTORY_TIMESTAMP_GRANULARITY_NS + 1,
        opened=[],
    )
    normal_snapshot = files._snapshot

    def snapshot(path):
        value = normal_snapshot(path)
        value.directory_ctimes = (stamp,)
        value.stat.st_mtime_ns = stamp
        value.stat.st_ctime_ns = stamp
        value.stat.st_nlink = 1
        value.stat.st_mode = stat.S_IFREG | 0o600
        return value

    def catalog(path, identity):
        assert path == files.root and identity == authority.approved.directory.identity
        return {
            path: source_scan._DirectoryCatalog(
                (identity,),
                (identity, stamp, stamp),
                {name: snapshot(name) for name in files.contents},
            )
        }

    def open_snapshot(path, **kwargs):
        case.opened.append(path)
        return files._open_snapshot(path, **kwargs)

    monkeypatch.setattr(files, "_snapshot", snapshot)
    monkeypatch.setattr(source_scan, "_probe", snapshot)
    monkeypatch.setattr(source_scan, "_open_snapshot", open_snapshot)
    monkeypatch.setattr(source_scan, "_complete_catalog", catalog)
    monkeypatch.setattr(source_scan, "_revalidate_catalog", Mock())
    monkeypatch.setattr(source_scan, "time_ns", lambda: case.now)
    return case


@pytest.fixture
def inventory_transcripts(monkeypatch):
    native = _MemoryJournalTranscripts(monkeypatch)
    selected = native.locator(LIVE)
    files = native.files
    root = native.roots[LIVE].path
    parked = root / "parked.jsonl"
    rows = [
        json.loads(line) for line in files.contents[native.paths[COPY]].splitlines()
    ]
    rows[0]["payload"]["id"] = str(UUID(int=2026))
    files.write(parked, rows)
    stamp = 10_000_000_000
    normal_snapshot = files._snapshot

    def snapshot(path):
        value = normal_snapshot(path)
        value.directory_ctimes = (stamp,) * (len(value.identity) - 1)
        value.stat.st_mtime_ns = stamp
        value.stat.st_ctime_ns = stamp
        value.stat.st_nlink = 1
        value.stat.st_mode = stat.S_IFREG | 0o600
        return value

    def catalog(path, identity):
        assert (path, identity) == (root, files._identity(root))
        return {
            root: source_scan._DirectoryCatalog(
                files._identity_chain(root),
                (identity, stamp, stamp),
                {
                    item: snapshot(item)
                    for item in files.contents
                    if item.parent == root
                },
            )
        }

    walk_catalog = source_scan._complete_catalog
    monkeypatch.setattr(files, "_snapshot", snapshot)
    monkeypatch.setattr(source_scan, "_probe", snapshot)
    monkeypatch.setattr(source_scan, "_complete_catalog", catalog)
    monkeypatch.setattr(source_scan, "_revalidate_catalog", Mock())
    monkeypatch.setattr(
        source_scan,
        "time_ns",
        lambda: stamp + source_scan._INVENTORY_TIMESTAMP_GRANULARITY_NS + 1,
    )
    return native, selected, parked, walk_catalog


def test_current_catalog_matches_legacy_locator_fields_and_skips_parked_open(
    inventory_transcripts, monkeypatch
):
    native, selected, parked, _ = inventory_transcripts
    original = source_scan._open_snapshot
    opened = []

    @contextmanager
    def opens(path, **kwargs):
        opened.append(path)
        with original(path, **kwargs) as result:
            yield result

    monkeypatch.setattr(source_scan, "_open_snapshot", opens)
    catalog_calls = []
    catalog = source_scan._complete_catalog

    def enumerate_root(root, identity):
        catalog_calls.append(root)
        return catalog(root, identity)

    monkeypatch.setattr(source_scan, "_complete_catalog", enumerate_root)
    cache = _OriginCache()
    change = CaptureChange(A, LIVE, True)
    with native.registry.writer() as writer:
        legacy = tuple(ProviderAdapter().discover(native.roots[LIVE]))
        opened.clear()
        with writer._inventory_cycle(cache) as inventory:
            current = tuple(
                ProviderAdapter()._inventory_discover(native.roots[LIVE], inventory)
            )
            assert len(current) == len(legacy) == 2
            for observed, expected in zip(current, legacy, strict=True):
                assert observed.stream_ref == expected.stream_ref
                for field in (
                    "_registration",
                    "_path",
                    "_identity",
                    "_native_surface",
                    "_ledger",
                ):
                    assert getattr(observed._source, field) == getattr(
                        expected._source, field
                    )
            first = writer._native_delta(
                writer.view(), change, selected, None, inventory=inventory
            )
        assert opened.count(parked) == 1
        assert catalog_calls == [native.paths[LIVE].parent]
        opened.clear()
        with writer._inventory_cycle(cache) as inventory:
            replay = writer._native_delta(
                writer.view(), change, selected, None, inventory=inventory
            )
        assert replay == first
        assert native.paths[LIVE] in opened
        assert parked not in opened

        # A rewrite changes the file fingerprint even when its path stays the same.
        native.files.contents[parked] += b"\n"
        opened.clear()
        with writer._inventory_cycle(cache) as inventory:
            replay = writer._native_delta(
                writer.view(), change, selected, None, inventory=inventory
            )
        assert replay == first
        assert opened.count(parked) == 1


def _run_inventory_audit(kind, tmp_path):
    result = subprocess.run(
        [sys.executable, __file__, kind, str(tmp_path)],  # noqa: S603
        capture_output=True,
        check=False,
        text=True,
        timeout=15,
    )
    assert result.returncode == 0, result.stderr
    receipt = json.loads(result.stdout)
    assert receipt["pid"] != os.getpid()
    assert receipt["uid"] == os.geteuid()
    return receipt


def _descriptor_receipt(path, info):
    return [os.fspath(path), info.st_dev, info.st_ino]


def _record_snapshot_descriptors(patch):
    opened = []
    native_open = source_scan._open_snapshot

    @contextmanager
    def open_snapshot(path, **kwargs):
        with native_open(path, **kwargs) as (stream, snapshot):
            opened.append(_descriptor_receipt(path, os.fstat(stream.fileno())))
            yield stream, snapshot

    patch.setattr(source_scan, "_open_snapshot", open_snapshot)
    patch.setattr(grok_source, "_open_snapshot", open_snapshot)
    return opened


def test_native_inventory_audits_selected_descriptor_and_sqlite_cursor(tmp_path):
    traces = _run_inventory_audit("native", tmp_path)
    selected = tmp_path / f"transcripts-{LIVE.int}" / "desktop.jsonl"
    parked = selected.with_name("parked.jsonl")
    selected_receipt = _descriptor_receipt(selected, selected.stat())
    selected_opens = [
        row for row in traces["inventory-snapshots"] if row[0] == str(selected)
    ]
    assert selected_opens and all(row == selected_receipt for row in selected_opens)
    parked_receipt = traces["parked-before-links"]
    assert parked_receipt[0] == str(parked)
    assert parked_receipt[1:] != selected_receipt[1:]
    assert [row for row in traces["inventory-snapshots"] if row[0] == str(parked)] == [
        parked_receipt
    ]
    assert traces["linked-refusals"] == 2
    assert all(row[0] != str(parked) for row in traces["linked-snapshots"])
    assert traces["persisted-sequence"] > 0
    assert traces["persisted-cursor"] > 0


def _native_audit(tmp_path):
    from conftest import install_legacy_monitor_qualification

    with pytest.MonkeyPatch.context() as patch:
        install_legacy_monitor_qualification(patch, lambda: tmp_path)
        native = NativeJournalFixture(tmp_path, patch, independent_copy=True)
        selected = native.locator(LIVE)
        parked = native.paths[LIVE].with_name("parked.jsonl")
        copyfile(native.paths[COPY], parked)
        patch.setattr(source_scan, "time_ns", lambda: time_ns() + 3_000_000_000)
        snapshots = _record_snapshot_descriptors(patch)
        cache = _OriginCache()
        counts = {"pid": os.getpid(), "uid": os.geteuid()}
        with native.registry.writer() as writer:
            journal = RoutingJournal(writer, ScopeState(writer))
            prepared = journal.prepare(LIVE, selected)
            journal.reserve_batch(prepared)
            assert journal.cursor_for(LIVE, selected) == prepared.progress
            snapshots.clear()
            with writer._inventory_cycle(cache) as inventory:
                writer._native_delta(
                    writer.view(),
                    CaptureChange(A, LIVE, True),
                    selected,
                    None,
                    inventory=inventory,
                )
            counts["inventory-snapshots"] = snapshots.copy()
            counts["parked-before-links"] = _descriptor_receipt(parked, parked.stat())
            counts["linked-snapshots"] = []
            counts["linked-refusals"] = 0
            for link in (Path.symlink_to, Path.hardlink_to):
                snapshots.clear()
                parked.unlink()
                link(parked, native.paths[LIVE])
                with (
                    writer._inventory_cycle(cache) as inventory,
                    pytest.raises(BoundaryUnavailable, match="Complete metadata"),
                ):
                    writer._native_delta(
                        writer.view(),
                        CaptureChange(A, LIVE, True),
                        selected,
                        None,
                        inventory=inventory,
                    )
                counts["linked-refusals"] += 1
                counts["linked-snapshots"].extend(snapshots)
        with native.registry.writer() as reopened:
            journal = RoutingJournal(reopened, ScopeState(reopened))
            cursor = journal.cursor_for(LIVE, selected)
            assert cursor == prepared.progress
            counts["persisted-sequence"] = journal.as_of().sequence
            counts["persisted-cursor"] = cursor.checkpoint.cursor.offset
        print(json.dumps(counts))


def _grok_audit(tmp_path):
    from conftest import install_legacy_monitor_qualification

    with pytest.MonkeyPatch.context() as patch:
        install_legacy_monitor_qualification(patch, lambda: tmp_path)
        native = NativeJournalFixture(tmp_path, patch, independent_copy=True)
        root = tmp_path / "grok"
        parked_id = "10000000-0000-4000-8000-000000000116"
        for session in (SESSION, parked_id):
            directory = root / session
            directory.mkdir(parents=True)
            (directory / "updates.jsonl").write_bytes(
                (FIXTURES / "updates.jsonl")
                .read_bytes()
                .replace(SESSION.encode(), session.encode())
            )
            (directory / "usage.json").write_bytes(
                (FIXTURES / "usage.json")
                .read_bytes()
                .replace(SESSION.encode(), session.encode())
            )
        witness_file = root / "origin-revision"
        witness_file.write_bytes(b"verified-origin-generation-1")
        selected = root / SESSION / "updates.jsonl"
        patch.setattr(source_scan, "time_ns", lambda: time_ns() + 3_000_000_000)
        source_id = UUID(int=6)
        configuration = replace(
            native.roots[LIVE], path=root, cutoff=datetime(2026, 1, 1, tzinfo=UTC)
        )
        snapshots = _record_snapshot_descriptors(patch)
        origins = []

        def verify_origin(path):
            session = path.parent.name
            with path.open("rb") as stream:
                if session.encode() not in stream.readline():
                    return None
                origins.append(_descriptor_receipt(path, os.fstat(stream.fileno())))
            return GrokOrigin(
                session_id=session,
                system="Darwin",
                architecture="arm64",
                version="1.0.77",
                build="50ca579fa996",
                executable_digest=GROK_BINARY,
                format_version=1,
                lineage_id=session,
                incarnation=native.evidence.pseudonymize("grok-incarnation", session),
                checkout=None,
            )

        def witness_for(source_root):
            return source_root.evidence.pseudonymize(
                "grok-inventory-witness", sha256(witness_file.read_bytes()).hexdigest()
            )

        reader = GrokAdapter(verify_origin, inventory_witness=witness_for)
        locator = next(
            item
            for item in reader.discover(configuration)
            if item._source.path == selected
        )
        cache = _OriginCache()
        counts = {"pid": os.getpid(), "uid": os.geteuid()}
        with native.registry.writer() as writer:
            writer.approve_source(
                SourceApprovalRequest(
                    source_id,
                    "grok",
                    "grok-build-macos",
                    "Darwin",
                    "arm64",
                    "1.0.77",
                    1,
                    str(root),
                )
            )
            state = ScopeState(writer, grok_reader=reader)
            before = witness_file.stat()
            for phase in ("baseline", "replaced"):
                if phase == "replaced":
                    staged = witness_file.with_name("next-origin-revision")
                    staged.write_bytes(b"verified-origin-generation-2")
                    staged.replace(witness_file)
                snapshots.clear()
                origins.clear()
                with writer._inventory_cycle(cache) as inventory:
                    batch = state.read_source(source_id, locator, inventory=inventory)
                assert batch._locator._source.path == selected
                counts[f"{phase}-snapshots"] = snapshots.copy()
                counts[f"{phase}-origins"] = origins.copy()
            counts["before-inode"] = before.st_ino
            counts["after-inode"] = witness_file.stat().st_ino
            counts["sideband-bytes"] = witness_file.read_bytes().decode()
        print(json.dumps(counts))


def test_grok_inventory_audits_replaced_sideband_and_selected_descriptor(tmp_path):
    traces = _run_inventory_audit("grok", tmp_path)
    assert traces["before-inode"] != traces["after-inode"]
    assert traces["sideband-bytes"] == "verified-origin-generation-2"
    root = tmp_path / "grok"
    selected = root / SESSION / "updates.jsonl"
    (parked,) = (path for path in root.glob("*/updates.jsonl") if path != selected)
    usage = selected.with_name("usage.json")
    selected_receipt = _descriptor_receipt(selected, selected.stat())
    parked_receipt = _descriptor_receipt(parked, parked.stat())
    usage_receipt = _descriptor_receipt(usage, usage.stat())
    assert selected_receipt[1:] != parked_receipt[1:]
    for phase in ("baseline", "replaced"):
        assert sorted(traces[f"{phase}-snapshots"]) == sorted(
            [selected_receipt, usage_receipt]
        )
        assert [row for row in traces[f"{phase}-origins"] if row[0] == str(parked)] == [
            parked_receipt
        ]


def test_grok_inventory_routes_selected_stream_and_refreshes_fake_sideband(
    grok_capture_policy, monkeypatch
):
    case = grok_capture_policy
    case.write(case.rows, 2)
    other, write_other = case.add_stream()
    write_other(case.rows, 2)
    root = case.root.path
    source = case.locator()._source
    selected, parked = source.path, other()._source.path
    lease = case.writer.lease
    root_identity = source.snapshot.identity[len(root.parts) - 1][:2]
    lease.identities = (root_identity,)
    stamp = 10_000_000_000
    versions = {selected: stamp, parked: stamp}
    generation = "first"
    verified, opened = [], []

    def verify(path):
        verified.append(path)
        origin = case.find_origin(path)
        return replace(origin, checkout=None) if origin is not None else None

    def witness(configuration):
        return configuration.evidence.pseudonymize("sideband", generation)

    def probe(path):
        snapshot = grok_source._probe(path)
        return source_scan._Snapshot(
            snapshot.identity,
            (stamp,) * (len(snapshot.identity) - 1),
            SimpleNamespace(
                st_size=snapshot.stat.st_size,
                st_mtime_ns=versions[path],
                st_ctime_ns=versions[path],
                st_mode=stat.S_IFREG | 0o600,
                st_nlink=1,
            ),
        )

    def catalog(path, expected):
        assert (path, expected) == (root, root_identity)
        chain = source.snapshot.identity[: len(root.parts)]
        return {
            path: source_scan._DirectoryCatalog(
                chain,
                (expected, stamp, stamp),
                {path: probe(path) for path in versions},
            )
        }

    open_snapshot = grok_source._open_snapshot

    def observe_open(path, **options):
        if path.name == "updates.jsonl":
            opened.append(path)
        return open_snapshot(path, **options)

    monkeypatch.setattr(source_scan, "_probe", probe)
    monkeypatch.setattr(source_scan, "_complete_catalog", catalog)
    monkeypatch.setattr(source_scan, "_revalidate_catalog", Mock())
    monkeypatch.setattr(source_scan, "time_ns", lambda: stamp + 3_000_000_000)
    monkeypatch.setattr(grok_source, "_open_snapshot", observe_open)
    reader = GrokAdapter(verify, inventory_witness=witness)
    scopes = ScopeState(case.writer, grok_reader=reader)
    locator = next(
        item for item in reader.discover(case.root) if item._source.path == selected
    )
    before = case.writer.view()
    cache = _OriginCache()
    for phase, expected in (
        ("baseline", 1),
        ("unchanged", 0),
        ("changed", 1),
        ("sideband", 1),
    ):
        if phase == "changed":
            versions[parked] += 1
        if phase == "sideband":
            generation = "second"
        verified.clear()
        opened.clear()
        with case.writer._inventory_cycle(cache) as inventory:
            batch = scopes.read_source(case.source_id, locator, inventory=inventory)
        current = batch._locator._source
        assert batch.observations and case.writer.view() == before
        assert batch._locator.stream_ref == locator.stream_ref
        assert (
            current.path,
            current.snapshot.identity,
            current.origin,
            current.root,
        ) == (
            locator._source.path,
            locator._source.snapshot.identity,
            locator._source.origin,
            locator._source.root,
        )
        assert verified.count(parked) == expected
        if phase == "unchanged":
            assert verified == [selected] and opened == [selected]
    opaque = ScopeState(case.writer, grok_reader=GrokAdapter(verify))
    assert opaque.read_source(case.source_id, locator).observations
    with (
        case.writer._inventory_cycle(cache) as inventory,
        pytest.raises(LedgerError, match="Complete Grok metadata"),
    ):
        opaque.read_source(case.source_id, locator, inventory=inventory)


@pytest.mark.parametrize(
    "fault", ["duplicate", "hardlink", "symlink", "limit", "denied"]
)
def test_incomplete_or_ambiguous_catalog_refuses_selected_stream(
    request, monkeypatch, fault
):
    if fault in {"duplicate", "limit", "denied"}:
        _assert_inventory_policy_refuses(request, monkeypatch, fault)
        return

    _assert_inventory_refuses_linked_transcript(request, monkeypatch, fault)


def _assert_inventory_refuses_linked_transcript(request, monkeypatch, link):
    native, parked, host = _metadata_catalog(request, monkeypatch)
    active = native.paths[LIVE]
    (selected,) = (
        locator
        for locator in native.adapter.discover(native.roots[LIVE])
        if locator._source._path == active
    )
    original_info = host.info

    def entries(path):
        if path in (active, parked):
            metadata = original_info(active)
            metadata.st_nlink = 2
            return metadata
        return original_info(path)

    if link == "hardlink":
        monkeypatch.setattr(host, "info", entries)
    else:
        del native.files.contents[parked]
        host.symlinks[parked] = active
    forbidden = Mock(side_effect=AssertionError("linked transcript payload was read"))
    monkeypatch.setattr(source_scan, "_open_snapshot", forbidden)
    cache = _OriginCache()
    with (
        native.registry.writer() as writer,
        writer._inventory_cycle(cache) as inventory,
        pytest.raises(BoundaryUnavailable, match="Complete metadata"),
    ):
        writer._native_delta(
            writer.view(),
            CaptureChange(A, LIVE, True),
            selected,
            None,
            inventory=inventory,
        )
    forbidden.assert_not_called()
    assert not cache._entries


def _assert_inventory_policy_refuses(request, monkeypatch, fault):
    native, selected, parked, walk_catalog = request.getfixturevalue(
        "inventory_transcripts"
    )
    active = native.paths[LIVE]
    if fault == "duplicate":
        native.files.contents[parked] = native.files.contents[active]
        message = "Expected the unique current native stream"
    else:
        root = active.parent
        descriptor = native.files._identity(root)
        root_info = SimpleNamespace(
            st_dev=descriptor[0], st_ino=descriptor[1], st_mtime_ns=1, st_ctime_ns=1
        )
        entries = [
            SimpleNamespace(
                name=path.name,
                stat=Mock(
                    return_value=SimpleNamespace(
                        st_mode=stat.S_IFREG | 0o600,
                        st_nlink=1,
                        st_dev=1,
                        st_ino=inode,
                    )
                ),
            )
            for inode, path in enumerate((active, parked), 20)
        ]

        def scan_directory(fd):
            assert fd == descriptor
            if fault == "denied":
                raise PermissionError("injected inventory enumeration failure")
            return nullcontext(TranscriptDirectoryEntry(entry) for entry in entries)

        monkeypatch.setattr(source_scan, "_complete_catalog", walk_catalog)
        monkeypatch.setattr(
            source_scan,
            "_directory_filesystem",
            SimpleNamespace(scan=scan_directory, descriptor_info=lambda fd: root_info),
        )
        if fault == "limit":
            monkeypatch.setattr(source_scan, "_INVENTORY_MAX_ENTRIES", 1)
        opened = Mock(
            side_effect=AssertionError("incomplete inventory opened a transcript")
        )
        monkeypatch.setattr(source_scan, "_open_snapshot", opened)
        message = "Complete metadata inventory"
    cache = _OriginCache()
    with (
        native.registry.writer() as writer,
        writer._inventory_cycle(cache) as inventory,
        pytest.raises(BoundaryUnavailable, match=message),
    ):
        writer._native_delta(
            writer.view(),
            CaptureChange(A, LIVE, True),
            selected,
            None,
            inventory=inventory,
        )
    if fault != "duplicate":
        opened.assert_not_called()
        assert not cache._entries
        if fault == "limit":
            entries[0].stat.assert_called_once_with(follow_symlinks=False)
            entries[1].stat.assert_not_called()


def test_metadata_inventory_rejects_changed_sibling_before_return_and_same_cycle_retry(
    request, monkeypatch
):
    native, parked, _ = _metadata_catalog(request, monkeypatch)
    (selected,) = (
        locator
        for locator in native.adapter.discover(native.roots[LIVE])
        if locator._source._path == native.paths[LIVE]
    )
    original = source_scan._revalidate_catalog
    cache = _OriginCache()

    def changed(catalog):
        monkeypatch.setattr(source_scan, "_revalidate_catalog", original)
        native.files.contents[parked] += b"\n"
        original(catalog)

    monkeypatch.setattr(source_scan, "_revalidate_catalog", changed)
    with (
        native.registry.writer() as writer,
        writer._inventory_cycle(cache) as inventory,
    ):
        for _ in range(2):
            with pytest.raises(BoundaryUnavailable):
                writer._current_candidate(
                    writer.view(), LIVE, selected, inventory=inventory
                )
        assert not cache._entries


def test_cache_renews_through_same_authority_and_rejects_closed_or_foreign_writer(
    inventory_policy, monkeypatch
):
    case = inventory_policy
    writer = case.writer
    adapter = ProviderAdapter()
    cache = _OriginCache()
    with writer._inventory_cycle(cache) as old:
        baseline = tuple(adapter._inventory_discover(case.root, old))
        assert len(baseline) == 2
        assert len(cache._entries) == 2
    assert case.parked in case.opened
    case.opened.clear()
    with pytest.raises(_InventoryUnavailable, match="expired"):
        old._require_writer(writer)

    reopened = Registry(writer.root, Mock(identities=writer.lease.identities))
    monkeypatch.setattr(reopened, "view", writer.view)
    monkeypatch.setattr(reopened, "source_evidence", writer.source_evidence)
    with reopened._inventory_cycle(cache) as current:
        with pytest.raises(_InventoryUnavailable, match="another writer"):
            old._require_writer(reopened)
        assert tuple(adapter._inventory_discover(case.root, current)) == baseline
    assert case.opened == []

    foreign = case.foreign
    empty = replace(writer.view(), sources=(), source_key_id=None)
    monkeypatch.setattr(foreign, "view", lambda: empty)
    with pytest.raises(BoundaryUnavailable, match="established"):
        with foreign._inventory_cycle(cache):
            pytest.fail("keyless inventory opened")
    assert foreign.view().source_key_id is None
    empty = replace(empty, source_key_id=foreign.source_evidence().key_id)
    with pytest.raises(_InventoryUnavailable, match="another inventory"):
        with foreign._inventory_cycle(cache):
            pytest.fail("foreign inventory opened")


def test_existing_journal_entry_uses_only_explicit_inventory_cycle(
    inventory_transcripts, monkeypatch
):
    native, selected, parked, _ = inventory_transcripts
    opened = []
    original = source_scan._open_snapshot

    @contextmanager
    def tracked(path, **kwargs):
        opened.append(path)
        with original(path, **kwargs) as observed:
            yield observed

    monkeypatch.setattr(source_scan, "_open_snapshot", tracked)
    cache = _OriginCache()
    with native.registry.writer() as writer:
        journal = RoutingJournal(writer, ScopeState(writer))
        with writer._inventory_cycle(cache):
            baseline = journal.prepare(LIVE, selected)
        assert baseline.candidates and parked in opened
        opened.clear()
        with writer._inventory_cycle(cache):
            current = journal.prepare(LIVE, selected)
            assert current.progress == baseline.progress
            with pytest.raises(BoundaryUnavailable, match="already active"):
                with writer._inventory_cycle(_OriginCache()):
                    pytest.fail("nested cycle entered")
        assert native.paths[LIVE] in opened and parked not in opened
        opened.clear()
        assert journal.prepare(LIVE, selected).progress == baseline.progress
        assert parked in opened


@pytest.mark.parametrize("age", [-1, 1_000_000])
def test_previously_cached_origin_reauthenticates_if_clock_is_racy_or_future(
    inventory_policy, age
):
    case = inventory_policy
    writer = case.writer
    cache = _OriginCache()
    adapter = ProviderAdapter()
    with writer._inventory_cycle(cache) as inventory:
        baseline = tuple(adapter._inventory_discover(case.root, inventory))
    assert case.parked in case.opened
    assert cache._entries
    case.now = case.stamp + age
    for _ in range(2):
        case.opened.clear()
        with writer._inventory_cycle(cache) as inventory:
            assert tuple(adapter._inventory_discover(case.root, inventory)) == baseline
        assert case.parked in case.opened


def test_replaced_approved_root_never_reuses_a_warm_origin(request, monkeypatch):
    native, parked, _ = _metadata_catalog(request, monkeypatch)
    selected = next(
        locator
        for locator in native.adapter.discover(native.roots[LIVE])
        if locator._source._path == native.paths[LIVE]
    )
    cache = _OriginCache()
    with native.registry.writer() as writer:
        with writer._inventory_cycle(cache) as inventory:
            writer._current_candidate(
                writer.view(), LIVE, selected, inventory=inventory
            )
        assert any(path[0] == parked for path in cache._entries)
        directory = monitor_registry._directory

        def observe_replacement(path, **options):
            observed = directory(path, **options)
            if path == str(parked.parent):
                return replace(observed, identity=(1, 9999))
            return observed

        native.files.identities[parked.parent] = (1, 9999)
        monkeypatch.setattr(monitor_registry, "_directory", observe_replacement)
        opened = Mock(side_effect=AssertionError("metadata read from a replaced root"))
        monkeypatch.setattr(source_scan, "_open_snapshot", opened)
        with writer._inventory_cycle(cache) as inventory:
            with pytest.raises(LedgerError, match="identity changed"):
                writer._current_candidate(
                    writer.view(), LIVE, selected, inventory=inventory
                )
        opened.assert_not_called()


def test_native_inventory_rejects_raced_membership_and_replaced_inode(tmp_path):
    root = tmp_path / "approved"
    nested = root / "nested"
    nested.mkdir(parents=True)
    (nested / "transcript.jsonl").write_bytes(b"fixture\n")
    original = root.stat()
    pinned = (original.st_dev, original.st_ino)
    catalog = source_scan._complete_catalog(root, pinned)
    assert root in catalog and nested in catalog
    source_scan._revalidate_catalog(catalog)

    (root / "membership-change").touch()
    with pytest.raises(_InventoryUnavailable, match="directory changed"):
        source_scan._revalidate_catalog(catalog)
    retired = root.with_name("retired-source-root")
    root.rename(retired)
    copytree(retired, root)
    assert root.stat().st_ino != original.st_ino
    with pytest.raises(_InventoryUnavailable, match="root changed"):
        source_scan._complete_catalog(root, pinned)


@pytest.mark.parametrize(
    "when", ["during-walk", "root-revalidation", "nested-revalidation"]
)
def test_superseded_directory_witness_holds_catalog_without_staging(
    request, monkeypatch, when
):
    native, parked, tree = _metadata_catalog(request, monkeypatch, nested=True)
    selected = native.locator(LIVE)
    changed = native.roots[LIVE].path if when == "root-revalidation" else parked.parent
    marker = changed / "membership-change"

    def change_directory():
        native.files.contents[marker] = b""
        tree.versions[changed] += 1

    if when == "during-walk":

        @contextmanager
        def change_after_scan(fd):
            with tree.scandir(fd) as entries:
                yield entries
            if tree.descriptors[fd] == changed:
                monkeypatch.setattr(
                    source_scan._directory_filesystem, "scan", tree.scandir
                )
                change_directory()

        monkeypatch.setattr(
            source_scan._directory_filesystem, "scan", change_after_scan
        )
    else:

        def revalidate(catalog):
            monkeypatch.setattr(source_scan, "_revalidate_catalog", _REVALIDATE_CATALOG)
            change_directory()
            _REVALIDATE_CATALOG(catalog)

        monkeypatch.setattr(source_scan, "_revalidate_catalog", revalidate)

    cache = _OriginCache()
    with native.registry.writer() as writer:
        with writer._inventory_cycle(cache) as inventory:
            for _ in range(2):
                with pytest.raises(BoundaryUnavailable, match="Complete metadata"):
                    writer._current_candidate(
                        writer.view(), LIVE, selected, inventory=inventory
                    )
            assert marker in native.files.contents and tree.versions[changed] == 2
            assert not cache._entries
        with writer._inventory_cycle(cache) as refreshed:
            _, current = writer._current_candidate(
                writer.view(), LIVE, selected, inventory=refreshed
            )
            assert current.stream_ref == selected.stream_ref


def _metadata_catalog(request, monkeypatch, *, nested=False):
    native, _, parked, walk_catalog = request.getfixturevalue("inventory_transcripts")
    files = native.files
    root = parked.parent
    if nested:
        subdirectory = root / "nested"
        moved = subdirectory / parked.name
        files.contents[moved] = files.contents.pop(parked)
        parked = moved
        tree = NativeDirectoryMetadata(files, root, subdirectory)
    else:
        tree = NativeDirectoryMetadata(files, root)

    tree.install(monkeypatch)
    monkeypatch.setattr(source_scan, "_complete_catalog", walk_catalog)
    monkeypatch.setattr(source_scan, "_revalidate_catalog", _REVALIDATE_CATALOG)
    return native, parked, tree


def test_inventory_rechecks_root_identity_even_without_existing_registry_match(
    request,
    monkeypatch,
):
    native, parked, _ = _metadata_catalog(request, monkeypatch)
    directory = parked.parent
    files = native.files
    original = files._identity(directory)
    replacement = (original[0], 999)
    cache = _OriginCache()
    with native.registry.writer() as writer:
        with writer._inventory_cycle(cache) as inventory:
            files.identities[directory] = replacement
            with pytest.raises(_InventoryUnavailable, match="Complete metadata"):
                tuple(
                    ProviderAdapter()._inventory_discover(native.roots[LIVE], inventory)
                )
            files.identities[directory] = original
            with pytest.raises(_InventoryUnavailable, match="Complete metadata"):
                tuple(
                    ProviderAdapter()._inventory_discover(native.roots[LIVE], inventory)
                )
            assert not cache._entries
        with writer._inventory_cycle(cache) as inventory:
            assert (
                len(
                    tuple(
                        ProviderAdapter()._inventory_discover(
                            native.roots[LIVE], inventory
                        )
                    )
                )
                == 2
            )


def test_midcycle_key_identity_change_refuses_existing_writer_cache(
    inventory_policy, monkeypatch
):
    case = inventory_policy
    writer = case.writer
    adapter = ProviderAdapter()
    with writer._inventory_cycle(_OriginCache()) as current:
        assert tuple(adapter._inventory_discover(case.root, current))
        before = writer.view()
        assert before.source_key_id is not None
        successor = sha256(before.source_key_id.encode()).hexdigest()
        monkeypatch.setattr(
            writer, "view", lambda: replace(before, source_key_id=successor)
        )
        case.opened.clear()
        with pytest.raises(BoundaryUnavailable, match="authority changed"):
            tuple(adapter._inventory_discover(case.root, current))
        assert case.opened == []


if __name__ == "__main__":
    {"native": _native_audit, "grok": _grok_audit}[sys.argv[1]](Path(sys.argv[2]))

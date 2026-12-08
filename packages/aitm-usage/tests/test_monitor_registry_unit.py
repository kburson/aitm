"""Verify registry identity and capture custody through injected observations."""

import os
import stat
from contextlib import nullcontext
from dataclasses import replace
from io import BytesIO
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock
from uuid import UUID

import pytest
from grok_capture_policy_cases import grok_capture_policy as grok_capture_policy
from test_monitor_registry import (
    PROJECT_A,
    PROJECT_B,
    SOURCE,
    _advance,
    _approve,
    _locate,
    _MemoryDesktopLog,
)
from test_monitor_registry import registry_policy as registry_policy

from aitm_usage import monitor_registry as policy
from aitm_usage.ledger import ConflictError, LedgerError
from aitm_usage.sources.scan import _OriginCache

pytestmark = pytest.mark.usefixtures("legacy_monitor_qualification")
ROOT = Path("/fixture/monitor")
STATE = Path("/fixture/project")
CAPTURE = Path("/fixture/rollouts")
COMMAND = UUID(int=195)
CHANGE = policy.CaptureChange(PROJECT_A, SOURCE, True)
KEY = b"r" * 32
EVIDENCE = policy._ServiceEvidence(KEY)
PHYSICAL = policy._PhysicalDirectory(str(STATE), (1, 3))
PROJECT = policy.RegisteredProject(PROJECT_A, PHYSICAL, "Fixture", None, (), None)
REQUEST = policy.ProjectRegistrationRequest(PROJECT_A, str(STATE), "Fixture")


@pytest.fixture
def writer(monkeypatch):
    lease = SimpleNamespace(check=Mock(), identities=((1, 1), (1, 2)))
    writer = policy.Registry(ROOT, lease)
    pin = SimpleNamespace(
        path=ROOT, fd=8, check=Mock(), filesystem=SimpleNamespace(sync=Mock())
    )
    files = {policy._SOURCE_KEY_FILE: KEY}
    publish = Mock(return_value=True)

    def read(selected, name, *args):
        assert selected is pin
        return files.get(name)

    def write(selected, name, raw, *, replace_pending=False):
        assert selected is pin
        if not replace_pending and name in files:
            return False
        files[name] = raw
        return True

    publish.side_effect = write
    monkeypatch.setattr(policy, "_pin_directory", lambda _: nullcontext(pin))
    monkeypatch.setattr(policy, "_path_exists", lambda path: path == ROOT)
    monkeypatch.setattr(policy, "_read_state", read)
    monkeypatch.setattr(policy, "_read_private", read)
    monkeypatch.setattr(policy, "_publish", publish)
    view = policy.RegistryView(projects=(PROJECT,), source_key_id=EVIDENCE.key_id)
    writer._save(view)
    publish.reset_mock()
    return writer, files, pin, publish


@pytest.mark.parametrize(
    ("construct", "message"),
    [
        (
            lambda: policy.ControlCommand(COMMAND, CHANGE, format="other"),
            "control command",
        ),
        (
            lambda: policy.ControlReceipt(
                COMMAND, policy.ControlStatus.APPLIED, "invalid"
            ),
            "command digest",
        ),
        (lambda: policy._PhysicalDirectory(str(STATE), (1,)), "directory identity"),
        (lambda: policy.RegistryView(format="other"), "registry version"),
        (lambda: policy.RegistryView(source_key_id="invalid"), "source key identity"),
    ],
)
def test_registry_rejects_unrecognized_persisted_wire_shapes(construct, message):
    with pytest.raises(ValueError, match=message):
        construct()


def test_source_reference_requires_bound_namespace_and_keyed_value():
    for namespace, value in (("Invalid", "fixture"), ("native", "")):
        with pytest.raises(ValueError, match="namespace and identifier"):
            EVIDENCE.pseudonymize(namespace, value)
    with pytest.raises(LedgerError, match="Unverified monitor source reference"):
        EVIDENCE.validate_source_ref(object())
    foreign = policy._ServiceEvidence(b"x" * 32)
    with pytest.raises(LedgerError, match="Unverified monitor source reference"):
        EVIDENCE.validate_source_ref(foreign.pseudonymize("native", "fixture"))


@pytest.mark.parametrize(
    "path", ["relative/path", "/fixture/../other", "/fixture/\x00bad"]
)
def test_directory_requires_qualified_absolute_path_before_physical_read(
    monkeypatch, path
):
    resolve = Mock()
    monkeypatch.setattr(Path, "resolve", resolve)
    with pytest.raises(ValueError, match="absolute directory"):
        policy._directory(path)


def test_physical_directory_and_ancestry_refuse_changed_observations(monkeypatch):
    monkeypatch.setattr(Path, "resolve", lambda path, **_: path)
    monkeypatch.setattr(Path, "is_dir", lambda _: False)
    with pytest.raises(ValueError, match="physical directory"):
        policy._directory(str(STATE))
    with pytest.raises(LedgerError, match="identity changed"):
        policy._ancestry(PHYSICAL)


@pytest.mark.parametrize(
    ("mode", "expected"),
    [
        ("retired-mismatch", "changed during read"),
        ("retired-mode-changed", "identity changed"),
        ("one-replacement", None),
    ],
)
def test_read_state_retries_only_raced_unlinked_descriptor_and_bounds_bytes(
    mode, expected
):
    name = "registry.json"
    inode = 43
    owner = 501
    info = os.stat_result((stat.S_IFREG | 0o600, inode, 1, 1, owner, 0, 7, 0, 0, 0))
    unlinked = os.stat_result(
        (
            stat.S_IFREG | (0o644 if mode == "retired-mode-changed" else 0o600),
            inode if mode == "retired-mode-changed" else inode + 1,
            1,
            0,
            owner,
            0,
            7,
            0,
            0,
            0,
        )
    )
    observed = [unlinked, info] if mode == "one-replacement" else [unlinked] * 3
    filesystem = SimpleNamespace(
        entry_info=Mock(return_value=info),
        open_read_at=Mock(return_value=11),
        reader=lambda _: nullcontext(BytesIO(b"fixture")),
        descriptor_info=Mock(side_effect=observed),
        effective_uid=lambda: owner,
        check_acl=Mock(),
    )
    root = SimpleNamespace(filesystem=filesystem, fd=5, check=Mock())
    if expected is None:
        assert policy._read_state(root, name, 4) == b"fixtu"
        assert filesystem.open_read_at.call_count == 2
        root.check.assert_called_once_with()
    else:
        with pytest.raises(LedgerError, match=expected):
            policy._read_state(root, name, 4)
        assert filesystem.open_read_at.call_count == (
            3 if mode == "retired-mismatch" else 1
        )
        root.check.assert_not_called()


@pytest.mark.parametrize(
    "condition", ["duplicate-project", "queued-receipt", "too-large", "write-bound"]
)
def test_registry_rejects_noncanonical_identity_inventory_and_caps_snapshot(
    writer, monkeypatch, condition
):
    registry, files, _, publish = writer
    original = registry.view()
    key = policy._STATE_FILE
    if condition == "duplicate-project":
        files[key] = policy._encode_registry(
            replace(original, projects=(PROJECT, PROJECT))
        )
    elif condition == "queued-receipt":
        receipt = policy.ControlReceipt(COMMAND, policy.ControlStatus.QUEUED, "a" * 64)
        files[key] = policy._encode_registry(replace(original, receipts=(receipt,)))
    else:
        monkeypatch.setattr(policy, "_MAX_REGISTRY_BYTES", len(files[key]) - 1)
    before = files.copy()
    message = (
        "Duplicate private monitor registry"
        if condition in ("duplicate-project", "queued-receipt")
        else "registry is too large"
    )
    with pytest.raises(LedgerError, match=message):
        if condition == "write-bound":
            registry._save(original)
        else:
            registry.view()
    assert files == before
    publish.assert_not_called()


@pytest.mark.parametrize("condition", ["race", "missing", "short", "changed"])
def test_source_evidence_never_replaces_established_monitor_key(
    writer, monkeypatch, condition
):
    registry, files, _, publish = writer
    name = policy._SOURCE_KEY_FILE
    if condition == "race":
        registry._save(replace(registry.view(), source_key_id=None))
        publish.reset_mock()
        publish.side_effect = None
        publish.return_value = False
        files.pop(name)
        monkeypatch.setattr(
            policy, "os", SimpleNamespace(urandom=lambda size: b"x" * size)
        )
    elif condition == "missing":
        files.pop(name)
    else:
        files[name] = b"x" if condition == "short" else b"x" * 32
    before = files.copy()
    with pytest.raises(LedgerError, match="already exists|unavailable|changed"):
        registry.source_evidence()
    assert files == before
    assert publish.call_count == (condition == "race")


@pytest.mark.parametrize(
    ("case", "message"),
    [
        ("empty-name", "display name"),
        ("driver", "default provider"),
        ("nested-state", "separate from project state"),
        ("changed-state", "state identity changed"),
        ("changed-adopted-key", "Adopted project key changed"),
        ("shared-state", "already registered"),
    ],
)
def test_project_registration_refuses_unverified_project_identity_without_writes(
    writer, monkeypatch, case, message
):
    registry, _, _, publish = writer
    request = REQUEST
    view = registry.view()
    current = PHYSICAL
    if case == "empty-name":
        request = replace(request, display_name="")
    elif case == "driver":
        request = replace(request, default_driver="unknown")
    elif case == "nested-state":
        current = replace(current, path=str(ROOT / "project"))
    elif case == "changed-state":
        current = replace(current, identity=(2, 3))
    elif case == "changed-adopted-key":
        view = replace(view, projects=(replace(PROJECT, adopted_key_id="a" * 64),))
        monkeypatch.setattr(policy, "_path_exists", lambda _: True)
        monkeypatch.setattr(
            policy,
            "Ledger",
            SimpleNamespace(
                open=Mock(
                    return_value=SimpleNamespace(
                        identity=SimpleNamespace(key_id="b" * 64)
                    )
                )
            ),
        )
    elif case == "shared-state":
        request = replace(request, project_id=PROJECT_B)
    monkeypatch.setattr(policy, "_directory", Mock(return_value=current))
    with pytest.raises((ValueError, ConflictError), match=message):
        registry._register(view, request)
    publish.assert_not_called()


def test_source_approval_refuses_unqualified_tuple_and_duplicate_installation(
    registry_policy, monkeypatch
):
    registry = registry_policy.registry
    with registry.writer() as writer:
        current = _approve(writer, policy, registry_policy.root)
        initial = writer.view()
        request = current.approval
        monkeypatch.setattr(writer, "_require_live_source", Mock(return_value=object()))
        with pytest.raises(ValueError, match="Invalid approved source tuple"):
            writer.approve_source(replace(request, client_version="invalid client"))
        with pytest.raises(ConflictError, match="already has an identity"):
            writer.approve_source(replace(request, source_id=UUID(int=199)))
        assert writer.view() == initial


def test_monitor_metadata_inventory_holds_key_and_approval_for_its_lifetime(
    writer, monkeypatch
):
    registry, _, _, _ = writer
    with pytest.raises(policy.BoundaryUnavailable, match="current metadata inventory"):
        registry._current_inventory(object())
    assert registry._current_inventory(None) is None
    actual = registry.source_evidence()
    replaced = policy._ServiceEvidence(b"x" * 32)
    monkeypatch.setattr(
        registry, "source_evidence", Mock(side_effect=[actual, replaced])
    )
    with pytest.raises(policy.BoundaryUnavailable, match="inventory key changed"):
        with registry._inventory_cycle(_OriginCache()):
            pytest.fail("inventory used substituted authority")

    monkeypatch.setattr(registry, "source_evidence", Mock(return_value=actual))
    with registry._inventory_cycle(_OriginCache()) as cycle:
        assert registry._current_inventory(None) is cycle
        with pytest.raises(
            policy.BoundaryUnavailable, match="approved metadata inventory root"
        ):
            cycle._approved(CAPTURE)
    assert registry._current_inventory(None) is None


@pytest.mark.parametrize(
    ("condition", "message"),
    [
        ("lease", "matching coordinator lease"),
        ("invalid-progress", "Invalid persisted"),
        ("duplicate-progress", "Duplicate persisted"),
        ("different-bytes", "conflicting bytes"),
        ("changed-receipt", "receipt changed"),
    ],
)
def test_inbox_replay_never_retires_unverified_commands_or_progress(
    writer, monkeypatch, condition, message
):
    registry, _, _, publish = writer
    lease = registry.lease
    command = policy.ControlCommand(COMMAND, CHANGE)
    progress = ()
    locked = object()
    inbox = SimpleNamespace(
        root=ROOT,
        publication=Mock(return_value=nullcontext(locked)),
        iter_pending=Mock(return_value=iter([command])),
        discard=Mock(),
    )
    if condition == "lease":
        lease = object()
    elif condition == "invalid-progress":
        progress = (object(),)
    elif condition == "duplicate-progress":
        ref = EVIDENCE.pseudonymize("native", "fixture")
        cursor = policy.SourceCursor(ref, ref, ref, 0, ref)
        item = policy.CaptureProgress(PROJECT_A, SOURCE, cursor, 0, ref)
        progress = (item, item)
    else:
        digest = "0" * 64 if condition == "different-bytes" else command.payload_digest
        receipt = policy.ControlReceipt(COMMAND, policy.ControlStatus.APPLIED, digest)
        registry._save(replace(registry.view(), receipts=(receipt,)))
        publish.reset_mock()
        if condition == "changed-receipt":
            monkeypatch.setattr(registry, "command_status", Mock(return_value=None))
    with pytest.raises(LedgerError, match=message):
        registry.apply_pending(inbox, lease, None, progress=progress)
    inbox.discard.assert_not_called()
    publish.assert_not_called()


@pytest.mark.parametrize(
    "condition", ["unrelated-missing", "unrelated-visible", "adopted-missing"]
)
def test_legacy_mutation_never_opens_unrelated_or_unverified_project(
    monkeypatch, condition
):
    adopted = replace(PROJECT, adopted_key_id="a" * 64)
    registry = SimpleNamespace(view=lambda: policy.RegistryView(projects=(adopted,)))
    monkeypatch.setattr(policy, "Registry", Mock(return_value=registry))
    monkeypatch.setattr(policy, "default_monitor_root", lambda: ROOT)
    monkeypatch.setattr(
        policy, "_path_exists", lambda _: condition == "unrelated-visible"
    )
    directory = Mock(return_value=policy._PhysicalDirectory("/fixture/other", (2, 3)))
    monkeypatch.setattr(policy, "_directory", directory)
    opened = Mock()
    monkeypatch.setattr(policy, "Ledger", SimpleNamespace(open=opened))
    if condition == "adopted-missing":
        with pytest.raises(LedgerError, match="identity changed"):
            policy.check_legacy_mutation(STATE)
    else:
        policy.check_legacy_mutation(Path("/fixture/other"))
    assert directory.call_count == (condition == "unrelated-visible")
    opened.assert_not_called()


@pytest.fixture
def admitted_capture(registry_policy):
    native, reader, root, registry = (
        registry_policy.native,
        registry_policy.reader,
        registry_policy.root,
        registry_policy.registry,
    )
    log = _MemoryDesktopLog(native, root.path / "live.jsonl")
    with registry.writer() as writer:
        source = _approve(writer, policy, root)
        boundary = _advance(writer, CHANGE, log, reader, root)
        epoch = writer.set_permission(CHANGE, boundary)
        yield writer, source, log, reader, root, boundary, epoch


@pytest.mark.parametrize(
    "condition", ["gap-start", "open-gap", "empty-span", "same-enabled"]
)
def test_capture_epochs_refuse_invalid_gaps_and_classify_enabled_span(
    admitted_capture, monkeypatch, condition
):
    writer, _, _, _, _, _, epoch = admitted_capture
    if condition == "gap-start":
        with pytest.raises(ValueError, match="gap starts after its fence"):
            replace(epoch, gap_start=epoch.ordinal + 1)
    elif condition == "open-gap":
        with pytest.raises(ValueError, match="must withhold admission"):
            replace(epoch, gap_start=epoch.ordinal, gap_open=True)
    elif condition == "empty-span":
        with pytest.raises(ValueError, match="span must be nonempty"):
            writer.span_disposition(
                PROJECT_A, SOURCE, epoch.stream_ref, epoch.ordinal, epoch.ordinal
            )
    else:
        earlier = replace(
            epoch, ordinal=epoch.ordinal + 2, generation=epoch.generation + 1
        )
        monkeypatch.setattr(
            writer,
            "view",
            Mock(return_value=replace(writer.view(), epochs=(epoch, earlier))),
        )
        assert (
            writer.span_disposition(
                PROJECT_A, SOURCE, epoch.stream_ref, epoch.ordinal, earlier.ordinal + 1
            )
            is policy.Eligibility.ELIGIBLE
        )


@pytest.mark.parametrize(
    "condition",
    [
        "pending",
        "untyped-permission",
        "multi-stream",
        "untyped-enrollment",
        "already-enrolled",
    ],
)
def test_direct_capture_mutation_rejects_conflict_with_original_writer_state(
    admitted_capture, monkeypatch, condition
):
    writer, _, _, _, _, boundary, epoch = admitted_capture
    view = writer.view()
    if condition == "pending":
        digest = policy.ControlCommand(COMMAND, CHANGE).payload_digest
        pending = policy._PendingCapture(COMMAND, digest, CHANGE, (), ())
        view = replace(view, pending_capture=(pending,))
    elif condition == "multi-stream":
        ref = EVIDENCE.pseudonymize("stream", "different")
        other = replace(epoch, stream_ref=ref)
        view = replace(view, epochs=(*view.epochs, other))
    elif condition == "already-enrolled":
        ref = EVIDENCE.pseudonymize("capture-boundary", "different")
        view = replace(view, epochs=(replace(epoch, boundary_ref=ref),))
    monkeypatch.setattr(writer, "view", Mock(return_value=view))
    save = Mock()
    monkeypatch.setattr(writer, "_save", save)
    with pytest.raises(
        LedgerError,
        match="already pending|boundary is unavailable|all native streams|already enrolled",
    ):
        if condition == "untyped-enrollment":
            writer.enroll_stream(PROJECT_A, SOURCE, object())
        elif condition == "already-enrolled":
            writer.enroll_stream(PROJECT_A, SOURCE, boundary)
        else:
            writer.set_permission(
                CHANGE, object() if condition == "untyped-permission" else boundary
            )
    save.assert_not_called()


@pytest.mark.parametrize(
    "condition",
    ["invalid-checkpoint", "not-admitted", "wrong-source-tuple", "outside-bound"],
)
def test_collection_progress_requires_admitted_source_tuple_and_exact_prefix(
    admitted_capture, monkeypatch, condition
):
    writer, source, _, reader, root, boundary, epoch = admitted_capture
    locator = _locate(reader, root)
    cursor = boundary.observed.checkpoint
    view = writer.view()
    if condition == "invalid-checkpoint":
        cursor = object()
    elif condition == "not-admitted":
        monkeypatch.setattr(
            writer, "view", Mock(return_value=replace(view, permissions=()))
        )
    else:
        provider = cursor.provider
        position = SimpleNamespace(
            provider=provider.provider,
            client_version=provider.client_version,
            format_version=provider.format_version,
            native_surface=policy.NativeSurface(source.approval.surface),
            partial_ordinal=epoch.ordinal if condition == "outside-bound" else None,
            cursor=cursor.cursor,
            next_ordinal=epoch.ordinal + 1,
        )
        if condition == "wrong-source-tuple":
            cursor = replace(cursor, provider=replace(provider, format_version=99))
        monkeypatch.setattr(policy, "_capture_position", Mock(return_value=position))
    with pytest.raises(
        LedgerError,
        match="verified native collection|requires an admitted|differs from the native|outside the authorized",
    ):
        writer.capture_progress(CHANGE, locator, cursor)


@pytest.fixture
def grok_epoch(grok_capture_policy):
    f = grok_capture_policy
    command = f.submit(54, True)
    (applied,) = f.evaluate()
    assert applied.command_id == command.command_id
    view = f.writer.view()
    epoch = next(
        item for item in policy._grok_records(view) if type(item) is policy._GrokEpoch
    )
    (approved,) = view.sources
    live = f.writer._require_live_source(approved)
    grant = f.writer._grok_enrollment_grant(view, command.payload, live)
    view = replace(view, grok_records=(*policy._grok_records(view), grant))
    return f, command, applied, view, epoch, grant


@pytest.mark.parametrize(
    "condition",
    [
        "cut",
        "epoch",
        "pending",
        "offer",
        "installation",
        "digest",
        "witness",
        "duplicate",
    ],
)
def test_private_grok_records_require_one_exact_fenced_lineage(grok_epoch, condition):
    f, command, _, view, epoch, grant = grok_epoch
    identity = epoch.identity
    cut = epoch.start
    arm = policy._GrokArm(identity, cut, cut)
    wrong_identity = replace(identity, project_id=PROJECT_A)
    changes = {
        "cut": ("boundary exceeds", lambda: replace(cut, ordinal=cut.offset + 1)),
        "epoch": (
            "end precedes",
            lambda: replace(epoch, start=replace(cut, ordinal=1, offset=2), end=cut),
        ),
        "pending": (
            "ordered Grok capture fence",
            lambda: policy._GrokPending(
                command.command_id, command.payload_digest, command.payload, (), ()
            ),
        ),
        "offer": (
            "boundary or open arm",
            lambda: policy._GrokCaptureOffer(
                identity, object(), f.writer.lease, cut, arm
            ),
        ),
        "installation": (
            "Invalid pinned Grok grant",
            lambda: replace(grant, root_identity=(1,)),
        ),
        "digest": ("original enable command", lambda: replace(grant, digest="f" * 64)),
        "witness": (
            "Invalid private Grok grant witnesses",
            lambda: replace(grant, witnesses=(replace(arm, identity=wrong_identity),)),
        ),
        "duplicate": (
            "Conflicting private Grok capture",
            lambda: replace(view, grok_records=(*view.grok_records, epoch)),
        ),
    }
    message, build = changes[condition]
    with pytest.raises(ValueError, match=message):
        build()


@pytest.mark.parametrize(
    "condition", ["missing-enable", "frozen-without-epoch", "armed-with-epoch"]
)
def test_grok_grant_readback_requires_applied_enable_and_matching_witness(
    grok_epoch, condition
):
    _, _, applied, view, epoch, grant = grok_epoch
    if condition == "missing-enable":
        altered = replace(
            view, receipts=tuple(row for row in view.receipts if row != applied)
        )
    elif condition == "frozen-without-epoch":
        frozen = policy._GrokFrozenCut(epoch.identity, epoch.start)
        altered = replace(view, grok_records=(replace(grant, witnesses=(frozen,)),))
    else:
        armed = policy._GrokArm(epoch.identity, epoch.start, epoch.start)
        altered = replace(
            view, grok_records=(epoch, replace(grant, witnesses=(armed,)))
        )
    with pytest.raises(
        LedgerError, match="applied Grok grant|matching epoch|also has an epoch"
    ):
        policy._check_grok_grants(altered)
    assert type(policy._grok_view(view, ())) is policy.RegistryView


def test_grok_armed_capture_withholds_span_until_exact_cut(grok_epoch):
    f, _, _, _, epoch, _ = grok_epoch
    f.write(f.rows[:2], 0)
    f.submit(55, False)
    assert f.evaluate() == ()
    view = f.writer.view()
    pending = next(
        item for item in policy._grok_records(view) if type(item) is policy._GrokPending
    )
    (arm,) = pending.arms
    assert arm.identity == epoch.identity
    start = arm.prefix.ordinal
    assert (
        policy._grok_span_disposition(view, epoch.identity, start, start + 1)
        is policy.Eligibility.UNKNOWN
    )
    assert policy._grok_read_fences(view, epoch.identity)[0] == arm.prefix.offset

    different = replace(
        epoch.identity,
        stream=EVIDENCE.pseudonymize("stream", "not-the-armed-stream"),
    )
    assert policy._grok_read_fences(view, different) == (0, ())
    assert (
        policy._grok_span_disposition(view, different, 0, 1)
        is policy.Eligibility.UNKNOWN
    )

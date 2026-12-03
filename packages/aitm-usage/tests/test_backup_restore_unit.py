"""Retained-command replay and restore decisions with controlled custody."""

import hashlib
import json
from contextlib import contextmanager, nullcontext
from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, call
from uuid import UUID

import pytest

from aitm_usage import backup, install
from aitm_usage.ledger import Ledger, LedgerError, LedgerIdentity, WriterActive
from aitm_usage.scopes import _InboxSnapshot, _Publication
from aitm_usage.types import (
    BoundaryKind,
    CommandDigest,
    CommandReceipt,
    InboxCommand,
    ItemKey,
    ItemKind,
    ItemParent,
    LedgerView,
    MarkerDisposition,
    Provider,
    Revision,
    ScopeMarker,
    SourceAnchorCommand,
    WorkPhase,
)

_PROJECT = UUID(int=638)
_ROOT = Path("/fixture/registered")
_SOURCE = Path("/fixture/retained")
_STAGING = _ROOT / ".restore"
_KEY = b"k" * 32
_IDENTITY = LedgerIdentity(_PROJECT, hashlib.sha256(_KEY).hexdigest())
_LIVE = Ledger(_ROOT, _IDENTITY, _KEY)
_CANDIDATE = replace(_LIVE, root=_STAGING)
_COMMAND_ID = UUID(int=943)
_CHILD = ItemKey(ItemKind.ISSUE, 943)
_PARENT = ItemKey(ItemKind.ISSUE, 83)
_COMMAND = InboxCommand(
    _COMMAND_ID, _PROJECT, ItemParent(_COMMAND_ID, _PROJECT, _CHILD, _PARENT)
)
_DIGEST = _CANDIDATE.validate_command(_COMMAND)
_CONFIG = _CANDIDATE.pseudonymize("configuration", "current")
_SESSION = _CANDIDATE.pseudonymize("claude-session", "session")
_KEY_REF = _CANDIDATE.pseudonymize("inbox-command", str(_COMMAND_ID))
_EMPTY = LedgerView(_PROJECT, 7, (), ())


def _view(*receipts):
    return replace(
        _EMPTY,
        revisions=tuple(
            Revision(_KEY_REF, index, receipt)
            for index, receipt in enumerate(receipts, start=1)
        ),
    )


def _ack(receipt):
    acknowledgment = receipt.acknowledgment
    return json.dumps(
        {
            "command_id": str(acknowledgment.command_id),
            "digest": {"value": acknowledgment.digest.value},
            "disposition": acknowledgment.disposition.value,
        },
        sort_keys=True,
        separators=(",", ":"),
    ).encode()


@pytest.fixture
def queue(monkeypatch):
    project, inbox, acks, sessions = (SimpleNamespace(fd=x) for x in range(11, 15))
    observations = SimpleNamespace(
        pending=_InboxSnapshot((_Publication(_COMMAND, b"pending"),), 0, False, 0),
        children={backup.ACKS_NAME: acks, backup.CLAUDE_SESSIONS_NAME: sessions},
        stored={acks.fd: {}, sessions.fd: {}},
        live_view=_EMPTY,
        candidate_receipt=None,
        live_receipt=None,
    )

    def child(pin, name, *, create):
        assert not create
        expected_parent = inbox if name == backup.ACKS_NAME else project
        assert pin is expected_parent
        return nullcontext(observations.children[name])

    def read_publications(actual, candidate):
        assert (actual, candidate) == (inbox, _CANDIDATE)
        return observations.pending

    def read_receipt(ledger, command):
        assert command == observations.pending.publications[0].command
        assert ledger in (_CANDIDATE, _LIVE)
        return (
            observations.candidate_receipt
            if ledger is _CANDIDATE
            else observations.live_receipt
        )

    def live_view(ledger):
        assert ledger is _LIVE
        return observations.live_view

    def authorized_config(ledger, view):
        assert ledger is _CANDIDATE
        return None, SimpleNamespace(configuration_ref=_CONFIG)

    def list_acknowledgments(fd):
        assert fd == acks.fd
        return tuple(observations.stored[fd])

    observations.list_acknowledgments = Mock(side_effect=list_acknowledgments)
    observations.ack_fd = acks.fd
    acks.filesystem = SimpleNamespace(list_entries=observations.list_acknowledgments)
    observe_anchor = Mock(return_value=object())
    monkeypatch.setattr(backup, "_staged_anchor", observe_anchor)
    monkeypatch.setattr(backup, "_authorized_config", authorized_config)
    monkeypatch.setattr(backup, "_private_child", child)
    monkeypatch.setattr(backup, "_read_publications", read_publications)
    monkeypatch.setattr(
        backup, "_read_private", lambda pin, name: observations.stored[pin.fd].get(name)
    )
    monkeypatch.setattr(
        backup,
        "os",
        SimpleNamespace(
            listdir=Mock(
                side_effect=AssertionError(
                    "acknowledgments bypassed the pinned filesystem"
                )
            )
        ),
        raising=False,
    )
    monkeypatch.setattr(Ledger, "as_of", live_view)
    monkeypatch.setattr(Ledger, "command_receipt", read_receipt)
    observations.check = lambda view=_EMPTY: backup._validate_queue(
        project, inbox, _LIVE, _CANDIDATE, view
    )
    observations.acks = observations.stored[acks.fd]
    observations.session_files = observations.stored[sessions.fd]
    observations.observe_anchor = observe_anchor
    return observations


@pytest.mark.parametrize("kind", ["invalid", "halted"])
def test_queue_refuses_unsafe_publication_before_reading_acknowledgments(
    queue, monkeypatch, kind
):
    queue.pending = replace(
        queue.pending,
        invalid=int(kind == "invalid"),
        relationship_halted=kind == "halted",
    )
    open_acks = Mock(
        side_effect=AssertionError("unsafe input reached acknowledgment custody")
    )
    monkeypatch.setattr(backup, "_private_child", open_acks)

    with pytest.raises(backup.BackupError, match="Retained pending inbox is unsafe"):
        queue.check()

    open_acks.assert_not_called()


def test_empty_queue_without_ack_directory_does_not_compare_live_view(
    queue, monkeypatch
):
    queue.pending = replace(queue.pending, publications=())
    queue.children[backup.ACKS_NAME] = None
    observe = Mock(side_effect=AssertionError("empty queue reached live replay"))
    monkeypatch.setattr(Ledger, "as_of", observe)
    queue.check()
    observe.assert_not_called()
    queue.list_acknowledgments.assert_not_called()


@pytest.mark.parametrize(
    "fault",
    [
        "exact",
        "publication-temporary",
        "wrong-filename",
        "noncanonical",
        "conflicting-digest",
        "malformed",
        "listed-then-missing",
    ],
)
def test_acknowledgment_requires_exact_retained_receipt_bytes(queue, fault):
    receipt = CommandReceipt(_COMMAND, _DIGEST, MarkerDisposition.ACCEPTED)
    name, raw = f"{_COMMAND_ID}.json", _ack(receipt)
    if fault == "publication-temporary":
        queue.acks[".publishing-retained"] = b"incomplete write"
    elif fault == "wrong-filename":
        name = f"{UUID(int=921)}.json"
    elif fault == "noncanonical":
        raw += b"\n"
    elif fault == "conflicting-digest":
        raw = _ack(replace(receipt, digest=CommandDigest("sha256:" + "1" * 64)))
    elif fault == "malformed":
        raw = b"not a receipt"
    if fault == "listed-then-missing":
        queue.list_acknowledgments.side_effect = None
        queue.list_acknowledgments.return_value = (name,)
    else:
        queue.acks[name] = raw
    expected = dict(queue.acks)
    queue.pending = replace(queue.pending, publications=())

    if fault in {"exact", "publication-temporary"}:
        queue.check(_view(receipt))
    else:
        with pytest.raises(backup.BackupError, match="no exact backup receipt"):
            queue.check(_view(receipt))
    assert queue.acks == expected
    queue.list_acknowledgments.assert_called_once_with(queue.ack_fd)


@pytest.mark.parametrize(
    "state",
    [
        "same-command-retained",
        "command-missing",
        "historical-digest-changed",
        "pending-never-recorded",
    ],
)
def test_pending_ack_can_match_earlier_revision_only_for_same_retained_command(
    queue, state
):
    pending_digest = (
        CommandDigest("sha256:" + "1" * 64)
        if state == "historical-digest-changed"
        else _DIGEST
    )
    pending = CommandReceipt(_COMMAND, pending_digest, MarkerDisposition.PENDING)
    final = CommandReceipt(_COMMAND, _DIGEST, MarkerDisposition.ACCEPTED)
    queued = state != "command-missing"
    before = _ack(pending)
    queue.acks[f"{_COMMAND_ID}.json"] = before
    queue.pending = replace(
        queue.pending, publications=queue.pending.publications if queued else ()
    )
    queue.live_receipt = queue.candidate_receipt = final
    view = _view(final) if state == "pending-never-recorded" else _view(pending, final)
    if state == "same-command-retained":
        queue.check(view)
    else:
        with pytest.raises(backup.BackupError, match="no exact backup receipt"):
            queue.check(view)
    assert queue.acks == {f"{_COMMAND_ID}.json": before}


@pytest.mark.parametrize(
    "case",
    [
        "matching-uncommitted",
        "advanced-uncommitted",
        "advanced-pending",
        "advanced-finalized",
        "conflicting-receipt",
    ],
)
def test_retained_command_requires_equal_replay_view_unless_finalized(queue, case):
    if case != "matching-uncommitted":
        queue.live_view = replace(_EMPTY, sequence=8)
    if case in {"advanced-pending", "advanced-finalized"}:
        disposition = (
            MarkerDisposition.PENDING
            if case == "advanced-pending"
            else MarkerDisposition.ACCEPTED
        )
        queue.candidate_receipt = queue.live_receipt = CommandReceipt(
            _COMMAND, _DIGEST, disposition
        )
    if case == "conflicting-receipt":
        queue.live_receipt = CommandReceipt(
            _COMMAND, _DIGEST, MarkerDisposition.CONFLICT
        )

    if case in {"matching-uncommitted", "advanced-finalized"}:
        queue.check()
    else:
        message = (
            "different replay view"
            if case in {"advanced-uncommitted", "advanced-pending"}
            else "conflicts with restored history"
        )
        with pytest.raises(backup.BackupError, match=message):
            queue.check()
    assert not queue.acks


@pytest.mark.parametrize("case", ["exact", "wrong-configuration", "missing-stage"])
def test_pending_anchor_requires_matching_configuration_and_staged_authority(
    queue, case
):
    config = _CONFIG if case != "wrong-configuration" else _SESSION
    anchor = SourceAnchorCommand(_COMMAND_ID, _PROJECT, config, _SESSION)
    command = InboxCommand(_COMMAND_ID, _PROJECT, anchor)
    queue.pending = replace(
        queue.pending, publications=(_Publication(command, b"anchor"),)
    )
    if case == "missing-stage":
        queue.observe_anchor.return_value = None

    if case == "exact":
        queue.check()
    else:
        with pytest.raises(
            backup.BackupError, match="pending anchor authority is unsafe"
        ):
            queue.check()
    if case == "wrong-configuration":
        queue.observe_anchor.assert_not_called()
    else:
        queue.observe_anchor.assert_called_once_with(_LIVE, anchor)


@pytest.mark.parametrize("case", ["exact", "missing-directory", "invalid-session"])
def test_pending_claude_marker_requires_exact_session_authority(
    queue, case, monkeypatch
):
    marker = ScopeMarker(
        _COMMAND_ID,
        Provider.CLAUDE,
        _SESSION,
        1,
        BoundaryKind.REQUEST,
        _CONFIG,
        datetime(2026, 11, 20, tzinfo=UTC),
        _CHILD,
        WorkPhase.DEVELOPMENT,
        _KEY_REF,
        _PROJECT,
    )
    command = InboxCommand(_COMMAND_ID, _PROJECT, marker)
    queue.pending = replace(
        queue.pending, publications=(_Publication(command, b"marker"),)
    )
    session_filename = Mock(return_value="session.json")
    monkeypatch.setattr(backup, "_session_filename", session_filename)
    if case == "missing-directory":
        queue.children[backup.CLAUDE_SESSIONS_NAME] = None
    else:
        queue.session_files["session.json"] = json.dumps(
            _SESSION.value if case == "exact" else _CONFIG.value
        ).encode()

    if case == "exact":
        queue.check()
    else:
        with pytest.raises(
            backup.BackupError, match="pending Claude session authority is unsafe"
        ):
            queue.check()
    if case == "missing-directory":
        session_filename.assert_not_called()
    else:
        session_filename.assert_called_once_with(_SESSION)


@pytest.fixture
def restore_boundary(monkeypatch):
    pins = {
        path: SimpleNamespace(
            path=path, fd=index + 11, check=Mock(), identities=((1, index + 1),)
        )
        for index, path in enumerate(
            (
                _ROOT,
                _ROOT / backup.STORE_NAME,
                _SOURCE,
                _STAGING,
                _STAGING / backup.STORE_NAME,
            )
        )
    }
    guard, lease, inbox = (SimpleNamespace(check=Mock()) for _ in range(3))
    authority = {"registration.json": b"exact registered configuration"}
    stored = SimpleNamespace(
        authority=authority.copy(),
        live=_LIVE,
        files={_ROOT: ("live",), _STAGING: ("staged",)},
    )
    frozen = backup.BackupReceipt(
        _PROJECT, _IDENTITY.key_id, _IDENTITY.schema_version, 7, "4" * 64
    )
    stopped, swap = Mock(), Mock()
    held = set()

    @contextmanager
    def hold(name, pin):
        assert name not in held
        held.add(name)
        try:
            yield pin
        finally:
            held.remove(name)

    def project_guard(root, project_id):
        assert (root, project_id) == (_ROOT, _PROJECT)
        return hold("project", guard)

    def writer_lease(path):
        assert path == _ROOT / backup.LOCK_NAME and "project" in held
        return hold("writer", lease)

    def fence(pin):
        assert pin is inbox
        return hold("publication", pin)

    def check_queue(project, pending, live, candidate, view):
        assert held == {"project", "writer", "publication"}
        assert (project, pending, live, candidate, view) == (
            pins[_ROOT],
            inbox,
            _LIVE,
            _CANDIDATE,
            _EMPTY,
        )
        validate_queue(project, pending, live, candidate, view)

    outside = Mock()
    verify_bundle = Mock(return_value=(_CANDIDATE, _EMPTY, authority, frozen))

    def read_authority(pin, names):
        assert pin is pins[_ROOT] and names == tuple(authority)
        return stored.authority

    def public_swap(project, staged, original):
        assert (project, staged) == (pins[_ROOT], pins[_STAGING])
        assert original == (
            pins[_ROOT / backup.STORE_NAME].identities[-1],
            pins[_STAGING / backup.STORE_NAME].identities[-1],
        )
        assert held == {"project", "writer", "publication"}, (
            "swap escaped a restore guard"
        )
        assert stopped.call_count == 2, "store swap requires stopped-state revalidation"
        assert outside.call_count == 2, "store swap requires a containment recheck"
        assert all(
            pin.check.call_count for pin in (*pins.values(), guard, lease, inbox)
        )
        swap(project, staged)

    validate_queue = Mock()
    for name, fake in {
        "project_guard": project_guard,
        "_lease": writer_lease,
        "_pin_directory": lambda path: nullcontext(pins[path]),
        "_require_outside": outside,
        "_restore_staging": lambda root: nullcontext(_STAGING),
        "_state_files": lambda path: stored.files[path],
        "_verify_bundle": verify_bundle,
        "_authority": read_authority,
        "_private_child": lambda *_, **__: nullcontext(inbox),
        "_publication": fence,
        "_validate_queue": check_queue,
        "_swap_store": public_swap,
    }.items():
        monkeypatch.setattr(backup, name, fake)
    monkeypatch.setattr(Ledger, "open", lambda *_: stored.live)
    return SimpleNamespace(
        stored=stored,
        frozen=frozen,
        stopped=stopped,
        swap=swap,
        pins=pins,
        held=held,
        outside=outside,
        verify_bundle=verify_bundle,
        validate_queue=validate_queue,
        run=lambda: backup._restore_stopped(_SOURCE, _LIVE, stopped),
    )


def test_restore_checks_custody_under_publication_guard_and_returns_verified_receipt(
    restore_boundary,
):
    case = restore_boundary

    result = case.run()

    assert result == backup.RestoreReceipt(
        _PROJECT, _IDENTITY.key_id, _IDENTITY.schema_version, 7, "4" * 64
    )
    case.swap.assert_called_once_with(case.pins[_ROOT], case.pins[_STAGING])
    assert case.stopped.call_args_list == [call(), call()]
    assert case.validate_queue.call_count == 1
    case.verify_bundle.assert_called_once_with(_SOURCE, _STAGING, _IDENTITY)
    assert (
        case.outside.call_args_list
        == [call(case.pins[_ROOT / backup.STORE_NAME], _SOURCE)] * 2
    )
    assert not case.held


@pytest.mark.parametrize(
    "drift",
    [
        "identity",
        "live-files",
        "staged-files",
        "authority",
        "authority-initial",
        "service",
        "bundle",
    ],
)
def test_restore_preserves_live_store_when_final_preconditions_fail(
    restore_boundary, drift
):
    case = restore_boundary
    if drift == "identity":
        case.stored.live = replace(_LIVE, identity=replace(_IDENTITY, key_id="f" * 64))

    if drift == "authority-initial":
        case.stored.authority = dict(case.stored.authority, changed=b"different")

    def pending(*_):
        if drift == "authority":
            case.stored.authority = dict(case.stored.authority, changed=b"different")
        elif drift == "live-files":
            case.stored.files[_ROOT] = ("replaced live store",)
        elif drift == "staged-files":
            case.stored.files[_STAGING] = ("replaced staged store",)

    case.validate_queue.side_effect = pending
    if drift == "service":
        case.stopped.side_effect = [None, LedgerError("service started")]
    if drift == "bundle":
        case.pins[_SOURCE].check.side_effect = OSError("bundle moved")
    message = {
        "identity": "Restore target identity mismatch",
        "live-files": "Private restore store files changed",
        "staged-files": "Private restore store files changed",
        "authority": "Retained private authority changed",
        "authority-initial": "Retained private authority differs from the backup",
        "service": "Invalid private restore bundle or target",
        "bundle": "Invalid private restore bundle or target",
    }[drift]
    with pytest.raises(backup.BackupError, match=message):
        case.run()

    case.swap.assert_not_called()
    assert not case.held


@pytest.mark.parametrize(
    "failure", ["unsupported", "bool-schema", "identity", "writer-active"]
)
def test_public_restore_refuses_invalid_identity_or_keeps_writer_error(
    monkeypatch, failure
):
    expected = _IDENTITY
    if failure == "unsupported":
        expected = replace(expected, schema_version=99)
    elif failure == "bool-schema":
        expected = replace(expected, schema_version=True)
    actual = (
        replace(_LIVE, identity=replace(_IDENTITY, key_id="f" * 64))
        if failure == "identity"
        else _LIVE
    )
    error = WriterActive("busy")
    open_ledger = Mock(return_value=actual)
    if failure == "writer-active":
        open_ledger.side_effect = error
    restore = Mock(
        side_effect=AssertionError("refused identity reached service restore")
    )
    monkeypatch.setattr(Ledger, "open", open_ledger)
    monkeypatch.setattr(install, "restore_for_agent", restore)
    if failure == "writer-active":
        with pytest.raises(WriterActive) as refused:
            backup.restore(_SOURCE, _ROOT, expected)
        assert refused.value is error
    else:
        message = (
            "Restore target identity mismatch"
            if failure == "identity"
            else "Unsupported restore schema"
        )
        with pytest.raises(backup.BackupError, match=message):
            backup.restore(_SOURCE, _ROOT, expected)
    restore.assert_not_called()
    if failure in {"unsupported", "bool-schema"}:
        open_ledger.assert_not_called()


def test_stopped_restore_preserves_writer_error_and_releases_project_guard(
    restore_boundary, monkeypatch
):
    case = restore_boundary
    error = WriterActive("writer still running")
    lease = Mock(side_effect=error)
    monkeypatch.setattr(backup, "_lease", lease)

    with pytest.raises(WriterActive) as refused:
        case.run()

    assert refused.value is error
    lease.assert_called_once_with(_ROOT / backup.LOCK_NAME)
    case.verify_bundle.assert_not_called()
    case.swap.assert_not_called()
    assert not case.held


def test_public_restore_delegates_with_opened_ledger_and_supervisor(monkeypatch):
    receipt = backup.RestoreReceipt(
        _PROJECT, _IDENTITY.key_id, _IDENTITY.schema_version, 7, "4" * 64
    )
    open_ledger = Mock(return_value=_LIVE)
    supervisor = object()
    make_supervisor = Mock(return_value=supervisor)
    restore = Mock(return_value=receipt)
    monkeypatch.setattr(Ledger, "open", open_ledger)
    monkeypatch.setattr(install, "ServiceSupervisor", make_supervisor)
    monkeypatch.setattr(install, "restore_for_agent", restore)

    assert backup.restore(_SOURCE, _ROOT, _IDENTITY) == receipt

    open_ledger.assert_called_once_with(_ROOT, _PROJECT)
    make_supervisor.assert_called_once_with(_LIVE)
    restore.assert_called_once_with(_LIVE, _SOURCE, supervisor)


def test_public_restore_normalizes_ledger_open_failure(monkeypatch):
    open_ledger = Mock(side_effect=LedgerError("private ledger details"))
    restore = Mock(side_effect=AssertionError("ledger failed to open"))
    monkeypatch.setattr(Ledger, "open", open_ledger)
    monkeypatch.setattr(install, "restore_for_agent", restore)

    with pytest.raises(
        backup.BackupError, match="^Restore target is not a stopped compatible project$"
    ) as refused:
        backup.restore(_SOURCE, _ROOT, _IDENTITY)

    assert refused.value.__suppress_context__
    restore.assert_not_called()

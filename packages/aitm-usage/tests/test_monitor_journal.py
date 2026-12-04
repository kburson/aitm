"""Exercise routing journal authority with real native capture and scope evidence."""

import json
import shlex
from contextlib import ExitStack, contextmanager, nullcontext
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock
from uuid import UUID

import pytest
from journal_disposition_cases import DispositionRows, _Rows
from monitor_scope_snapshot_cases import disposition_snapshot
from native_registry_cases import native_registry_policy
from paired_settlement_cases import (
    _assert_pair_refuses_before_write,
    _issued_pair,
    assert_committed_release_conflict_is_local,
    assert_pair_refuses_changed_authority,
    assert_pair_refuses_changed_completion,
)
from paired_settlement_cases import _bytes as _settlement_bytes
from scanner_policy_cases import NativeTranscriptFiles
from scope_state_cases import route_admission_case
from test_codex import (
    AFTER,
    CUTOFF,
    begin,
    counter,
    end,
    response,
    startup,
    tool_call,
    tool_output,
    usage,
    write,
)
from test_monitor_scope import (
    _COMPLETION_FILE_CASES,
    _COMPLETION_NATIVE_DISPROOFS,
    _damage_completed_disposition,
)

from aitm_usage import monitor_registry
from aitm_usage._monitor_qualification import (
    _InstallationProof,
    _LiveSourceTuple,
)
from aitm_usage.ledger import ConflictError, Ledger, LedgerError
from aitm_usage.monitor_registry import (
    CaptureChange,
    ProjectRegistrationRequest,
    Registry,
    SourceApprovalRequest,
)
from aitm_usage.monitor_scope import Mark, Scope, ScopeState
from aitm_usage.sources.adapter import ProviderAdapter, SourceRoot
from aitm_usage.types import (
    Availability,
    BoundaryKind,
    DiagnosticCode,
    ItemKey,
    ItemKind,
    Provider,
    WorkPhase,
)

pytestmark = pytest.mark.usefixtures("legacy_monitor_qualification")

A, B, LIVE, COPY = (UUID(int=number) for number in range(1, 5))


@pytest.fixture
def late_projection_policy(monkeypatch):
    from test_monitor_scope import MemoryNativeScopeFixture

    from aitm_usage import monitor_journal, scopes

    native = MemoryNativeScopeFixture(monkeypatch)
    store = _ClaimJournalRows(native.evidence)
    monkeypatch.setattr(monitor_journal, "JournalStore", lambda _: store)
    monkeypatch.setattr(scopes, "_read_private", native.state_files.read)
    return _journal_disposition_scenario(native)


def _journal_disposition_scenario(native):
    from test_monitor_scope import (
        SOURCE,
        _authorize_handoff,
        _issue,
        _queue_policy_disposition,
        _verify,
    )

    from aitm_usage.monitor_journal import RoutingJournal
    from aitm_usage.monitor_scope import Disposition

    @contextmanager
    def prepare(release_previous=False):
        with native.registry.writer() as writer:
            scopes = ScopeState(writer)
            journal = RoutingJournal(writer, scopes)
            owner = scopes.operator(A)
            mark_id, hold_id, legacy_id, command_id = (
                UUID(int=number) for number in range(0x630, 0x634)
            )
            mark = Mark(mark_id, _issue(A, 209), native.receipt_ref(mark_id))
            scopes.authorize(mark, owner)
            _, mark_at = native.append(mark_id)
            batch = scopes.read_source(SOURCE, native.locator())
            scopes.apply_mark(
                mark, _verify(scopes, native, mark, owner, batch, mark_at)
            )
            prior = journal.prepare(SOURCE, native.locator())
            journal.reserve_batch(prior)
            assert journal.cursor_for(SOURCE, native.locator()) is None
            # Seed the verified earlier cursor as fixture setup. The ordinary
            # journal retains the unresolved preexisting routing diagnostics.
            sequence = journal.as_of().sequence + 1
            with journal._store.transaction(write=True) as connection:
                journal._write_progress(connection, prior._read, sequence)
            prior_cursor = journal.cursor_for(SOURCE, native.locator())
            assert prior_cursor == prior.progress

            handoff, _ = _authorize_handoff(
                scopes, native, hold_id, A, _issue(B, 209), 1
            )
            _, held_at = native.append(hold_id)
            legacy = Disposition(
                legacy_id,
                A,
                hold_id,
                native.receipt_ref(legacy_id),
                release_previous=True,
            )
            scopes.authorize(legacy, owner)
            _, legacy_at = native.append(legacy_id)
            batch = scopes.read_source(SOURCE, native.locator())
            receipt = _verify(scopes, native, handoff, owner, batch, held_at)
            assert receipt.affected.start <= legacy_at < receipt.affected.end
            assert (receipt.affected.start, receipt.affected.end) == (41, 62)

            prepared = journal.prepare(SOURCE, native.locator())
            first, later, *_ = (
                item
                for item in prepared.candidates
                if receipt.affected.start <= item.observation.usage.boundary.ordinal
                and item.observation.span_end <= receipt.affected.end
            )
            assert journal.reserve(first, prepared.progress).status == "pending"
            assert journal.cursor_for(SOURCE, native.locator()) == prior_cursor
            hold = scopes.hold(receipt, retain_route_target=True)
            prefix = native._transcript_bytes()

            command = Disposition(
                command_id, A, hold_id, native.receipt_ref(command_id), release_previous
            )
            publication = _queue_policy_disposition(native, writer, scopes, command)
            inbox, reader, request, _, target, batch, followup, when = publication
            terminal = scopes.verify_boundary(command, owner, batch, target)
            proof = scopes.verify_route_disposition(command, terminal)
            assert batch.cursor is None
            assert proof.hold == hold and hold.state == "held"
            assert proof.record.boundary.ordinal >= hold.affected.end
            assert (
                proof.record.boundary.session_ref,
                proof.record.boundary.stream_ref,
            ) == (
                hold.position.session_ref,
                hold.position.stream_ref,
            )
            yield SimpleNamespace(
                native=native,
                scopes=scopes,
                journal=journal,
                owner=owner,
                source_id=SOURCE,
                first=first.observation.key,
                later=later.observation.key,
                proof=proof,
                command=command,
                inbox=inbox,
                reader=reader,
                request=request,
                legacy=legacy,
                legacy_at=legacy_at,
                followup=followup,
                when=when,
                prefix=prefix,
                prior_cursor=prior_cursor,
            )

    return prepare


def _prior_journal_rows(journal):
    with journal._store.transaction() as connection:
        return {
            table: connection.execute(
                f"SELECT * FROM {table} ORDER BY rowid"
            ).fetchall()
            for table in (
                "claims",
                "claim_revisions",
                "disputes",
                "content_disputes",
                "progress",
            )
        }


@pytest.mark.parametrize("release_previous", [False, True], ids=["gap", "resolved"])
def test_journal_records_native_disposition_without_settlement(
    monkeypatch, release_previous
):
    from aitm_usage.monitor_journal import _stream
    from aitm_usage.sources.adapter import StreamCursor
    from aitm_usage.types import ProviderCheckpoint, SourceCheckpoint, _encode

    case, journal, store, proof, key = _disposition_with_first_claim(
        monkeypatch, release=release_previous
    )
    batch = case.terminal._batch
    source_id, locator = batch.source_id, batch._locator
    saved_prefix = case.snapshot.held_route_targets[0].prefix
    cursor = StreamCursor(
        SourceCheckpoint(saved_prefix, ProviderCheckpoint(Provider.CODEX))
    )
    stream = _stream(source_id, locator)
    store.progress[stream] = _encode(
        cursor, StreamCursor, validate_ref=store.evidence.validate_source_ref
    ).encode()
    assert journal.cursor_for(source_id, locator) == cursor
    before = journal.as_of()
    scope = case.state.view()
    snapshot = case.snapshot
    claims = store.claims.copy()
    case.publish.reset_mock()

    change = journal.record_disposition(proof)
    assert change.sequence == before.sequence + 1
    assert change.disposition.record == proof.record
    assert change.disposition.record.outcome == (
        "resolved" if release_previous else "gap"
    )
    assert change.disposition.hold_digest == proof.hold.command_digest
    assert journal.record_disposition(proof) == change

    after = journal.as_of()
    assert replace(after, sequence=before.sequence, dispositions=()) == before
    assert journal.as_of(before.sequence) == before
    (projection,) = after.dispositions
    assert projection.change == change and projection.affected == (key,)
    assert case.state.view() == scope
    assert case.snapshot is snapshot
    assert store.claims == claims
    assert journal.cursor_for(source_id, locator) == cursor
    case.publish.assert_not_called()


def test_journal_disposition_preserves_old_projection_when_late_claim_arrives(
    late_projection_policy,
):
    from test_monitor_scope import _finish_disposition_turn, _verify

    from aitm_usage.monitor_journal import RoutingJournal

    with late_projection_policy() as case:
        journal, scopes, native = case.journal, case.scopes, case.native
        before = journal.as_of()
        scope_bytes = native._scope_bytes()
        scope_view = scopes.view()
        assert journal.cursor_for(case.source_id, native.locator()) == case.prior_cursor
        change = journal.record_disposition(case.proof)
        recorded = journal.as_of()
        assert recorded.dispositions[0].affected == (case.first,)
        assert native._scope_bytes() == scope_bytes
        assert scopes.view() == scope_view
        assert journal.cursor_for(case.source_id, native.locator()) == case.prior_cursor
        _finish_disposition_turn(native, case.followup, case.when)
        assert native._transcript_bytes().startswith(case.prefix)
        with pytest.raises(LedgerError):
            journal.record_disposition(case.proof)
        assert journal.as_of() == recorded
        batch = scopes.read_source(case.source_id, native.locator())
        legacy = _verify(scopes, native, case.legacy, case.owner, batch, case.legacy_at)
        assert scopes.dispose(case.legacy, legacy).state == "resolved"
        resolved_view = scopes.view()
        resolved_bytes = native._scope_bytes()
        with pytest.raises(LedgerError, match="Current scope hold cannot authorize"):
            journal.record_disposition(case.proof)
        assert journal.as_of() == recorded
        assert scopes.view() == resolved_view
        assert native._scope_bytes() == resolved_bytes
        assert journal.cursor_for(case.source_id, native.locator()) == case.prior_cursor
        prepared = journal.prepare(case.source_id, native.locator())
        (late,) = (
            item for item in prepared.candidates if item.observation.key == case.later
        )
        assert journal.reserve(late, prepared.progress).status == "pending"
        newer = journal.as_of()
        assert newer.dispositions[0].change == change
        assert set(newer.dispositions[0].affected) == {case.first, case.later}
        assert journal.as_of(change.sequence) == recorded
        assert journal.as_of(before.sequence) == before

    with native.registry.writer() as writer:
        reopened = RoutingJournal(writer, ScopeState(writer))
        assert reopened.as_of() == newer
        assert reopened.as_of(change.sequence) == recorded
        assert reopened.as_of(before.sequence) == before


def test_journal_disposition_rolls_back_sequence_and_row_on_final_recheck(
    late_projection_policy, monkeypatch
):
    with late_projection_policy() as case:
        journal = case.journal
        sequence = journal.as_of().sequence
        scope_bytes = case.native._scope_bytes()
        _assert_disposition_final_recheck_rolls_back(
            monkeypatch, journal, case.scopes, case.proof
        )
        assert case.native._scope_bytes() == scope_bytes
        assert (
            journal.cursor_for(case.source_id, case.native.locator())
            == case.prior_cursor
        )
        assert journal.record_disposition(case.proof).sequence == sequence + 1


def _assert_disposition_final_recheck_rolls_back(monkeypatch, journal, scopes, proof):
    before = journal.as_of()
    require = scopes.require_route_disposition
    checks = []

    def fail_final(proof):
        record = require(proof)
        checks.append(record)
        if len(checks) == 2:
            raise LedgerError("injected final authority refusal")
        return record

    with monkeypatch.context() as patch:
        patch.setattr(scopes, "require_route_disposition", fail_final)
        with pytest.raises(LedgerError, match="injected final authority refusal"):
            journal.record_disposition(proof)
    assert checks == [proof.record] * 2
    assert journal.as_of() == before


@pytest.mark.parametrize(
    "change", ["copy", "foreign-issuer", "consumed", "revoked", "expired", "withdrawn"]
)
def test_journal_disposition_requires_live_issuer_even_on_replay(
    journal_disposition_policy, change
):
    _assert_record_requires_current_proof(journal_disposition_policy, change)


@pytest.fixture
def journal_disposition_policy(monkeypatch):
    from aitm_usage import monitor_journal

    case = route_admission_case(monkeypatch, CUTOFF)
    writer = case.state.registry
    store = DispositionRows(writer.source_evidence())
    monkeypatch.setattr(monitor_journal, "JournalStore", lambda _: store)
    journal = monitor_journal.RoutingJournal(writer, case.state)
    proof = case.state.verify_route_disposition(case.command, case.terminal)
    return case, journal, store, proof


def _disposition_with_first_claim(monkeypatch, *, release=False):
    from aitm_usage import monitor_journal as journal_module
    from aitm_usage.monitor_types import ObservationTimeBasis
    from aitm_usage.types import ClientVersion, TokenCounts, UsageObservation, _encode

    case = route_admission_case(monkeypatch, CUTOFF, release=release)
    writer = case.state.registry
    evidence = writer.source_evidence()
    store = _ClaimJournalRows(evidence)
    monkeypatch.setattr(journal_module, "JournalStore", lambda _: store)
    journal = journal_module.RoutingJournal(writer, case.state)
    proof = case.state.verify_route_disposition(case.command, case.terminal)

    hold = proof.hold
    position = hold.position
    boundary = case.snapshot.held_route_targets[0].boundary
    observed = UsageObservation(
        boundary,
        case.when,
        ClientVersion.CODEX_0_167_0_ALPHA_3_2,
        1,
        TokenCounts(input_tokens=4, total_tokens=4),
        Availability.COMPLETE,
    )
    material = journal_module._UsageMaterial(
        observed, Scope(hold.project_id), ObservationTimeBasis.NATIVE_USAGE_EVENT
    )
    origin = journal_module.ClaimEvidence(
        position.source_id,
        position.surface,
        position.session_ref,
        position.stream_ref,
        hold.affected.start,
        hold.affected.end,
        1,
        boundary.boundary_ref,
    )
    claim = journal_module._ClaimPayload(material, origin)
    key = evidence.pseudonymize("fixture-observation", "initial-claim")
    store.commits.add(1)
    store.claims[key.value] = (
        str(hold.project_id),
        journal_module._claim_digest(material),
        _encode(claim, journal_module._ClaimPayload).encode(),
        1,
    )
    return case, journal, store, proof, key


def _assert_record_requires_current_proof(journal_case, change):
    from aitm_usage.monitor_control import _filename
    from aitm_usage.monitor_journal import RoutingJournal

    case, journal, store, proof = journal_case
    recorded = journal.record_disposition(proof)
    assert journal.record_disposition(proof) == recorded
    before = journal.as_of()
    scope = case.snapshot
    rows = store.rows.copy()
    writes = tuple(store.writes)
    if change == "copy":
        proof = replace(proof)
    elif change == "foreign-issuer":
        writer = case.state.registry
        journal = RoutingJournal(writer, ScopeState(writer))
    elif change == "consumed":
        del case.files.inbox_files[_filename(case.command.command_id)]
    elif change == "revoked":
        case.reader.revoke(case.request.grant_id)
    elif change == "withdrawn":
        case.reader.withdraw(case.request.grant_id)
    else:
        case.witness_at += timedelta(minutes=2)
    with pytest.raises(LedgerError):
        journal.record_disposition(proof)
    assert journal.as_of() == before
    assert journal.as_of(recorded.sequence).dispositions[0].change == recorded
    assert case.snapshot is scope
    assert store.rows == rows
    assert tuple(store.writes) == writes


@pytest.mark.parametrize("conflict", ["same-command", "same-hold"])
def test_journal_disposition_conflicting_durable_replay_preserves_the_row(
    journal_disposition_policy, conflict
):
    from aitm_usage.types import _encode

    _, journal, store, proof = journal_disposition_policy
    written = journal.record_disposition(proof)
    payload = written.disposition
    record = payload.record
    evidence = store.evidence
    if conflict == "same-command":
        payload = replace(payload, hold_digest="0" * 64)
        expected = "command changed"
    else:
        other_id = UUID(int=0x634)
        boundary = replace(
            record.boundary,
            receipt_ref=evidence.pseudonymize("scope-receipt", str(other_id)),
        )
        payload = replace(
            payload, record=replace(record, command_id=other_id, boundary=boundary)
        )
        expected = "hold already has"
    raw = _encode(payload, type(payload), validate_ref=evidence.validate_source_ref)
    _, hold, sequence, commit, _ = store.rows.pop(str(record.command_id))
    command = str(payload.record.command_id)
    expected_row = (command, hold, sequence, commit, raw.encode("utf-8"))
    store.rows[command] = expected_row
    before = journal.as_of()
    writes = tuple(store.writes)
    with pytest.raises(ConflictError, match=expected):
        journal.record_disposition(proof)
    assert journal.as_of() == before
    assert store.rows == {command: expected_row}
    assert tuple(store.writes) == writes


@pytest.mark.parametrize(
    "damage", ["foreign-field", "noncanonical", "empty", "wrong-receipt", "wrong-hold"]
)
def test_journal_disposition_reader_refuses_invalid_stored_evidence(
    monkeypatch, damage
):
    _assert_disposition_reader_refuses_row(monkeypatch, damage)


def _damage_disposition_row(hold, raw, damage, evidence):
    contents = json.loads(raw)
    if damage == "foreign-field":
        contents["foreign"] = None
    elif damage == "empty":
        contents["end"] = contents["start"]
    elif damage == "wrong-receipt":
        contents["record"]["boundary"]["receipt_ref"] = evidence.pseudonymize(
            "scope-receipt", "other"
        ).value
    elif damage == "wrong-hold":
        hold = str(UUID(int=0x635))
    changed = json.dumps(contents, separators=(",", ":")).encode("utf-8")
    return hold, changed + b"\n" if damage == "noncanonical" else changed


def _assert_disposition_reader_refuses_row(monkeypatch, damage):
    from aitm_usage import monitor_journal
    from aitm_usage.types import _encode

    snapshot, evidence = disposition_snapshot()
    (hold,), (record,) = snapshot.holds, snapshot.route_dispositions
    payload = monitor_journal._JournalDispositionPayload(
        hold.project_id,
        hold.position,
        hold.affected.start,
        hold.affected.end,
        hold.command_digest,
        record,
    )
    raw = _encode(
        payload, type(payload), validate_ref=evidence.validate_source_ref
    ).encode()
    row = (str(record.command_id), str(record.hold_id), 1, 1, raw)

    def execute(sql, parameters=()):
        if "coalesce(max(sequence)" in sql:
            return SimpleNamespace(fetchone=lambda: (1,))
        assert sql.startswith("SELECT ")
        if "FROM route_dispositions d" in sql and parameters[0] == 1:
            return (row,)
        return ()

    connection = SimpleNamespace(execute=execute)
    store = SimpleNamespace(
        evidence=evidence,
        transaction=lambda: nullcontext(connection),
        _current_version=lambda _: 4,
    )
    monkeypatch.setattr(monitor_journal, "JournalStore", Mock(return_value=store))
    coordinator = SimpleNamespace(lease=object())
    journal = monitor_journal.RoutingJournal(coordinator, ScopeState(coordinator))
    assert journal.as_of().dispositions[0].change.disposition == payload
    altered_hold, altered_bytes = _damage_disposition_row(
        row[1], row[4], damage, evidence
    )
    row = row[0], altered_hold, row[2], row[3], altered_bytes
    with pytest.raises(LedgerError, match="Invalid stored routing journal disposition"):
        journal.as_of()
    assert journal.as_of(0).dispositions == ()


def test_journal_disposition_projects_each_matching_origin_once(monkeypatch):
    from aitm_usage.monitor_journal import (
        ContentDispute,
        OwnershipDispute,
        _affected_disposition_keys,
        _ContentEdge,
    )
    from aitm_usage.monitor_types import NativeSurface

    _, journal, _, proof, first_key = _disposition_with_first_claim(monkeypatch)
    change = journal.record_disposition(proof)
    payload = change.disposition
    (first,) = journal.as_of().claims
    assert first.key == first_key
    origin = first.evidence
    evidence = journal._store.evidence

    def key(label):
        return evidence.pseudonymize("fixture-observation", label)

    other_source = replace(origin, source_id=UUID(int=0x636))
    contender_key = key("ownership")
    assert contender_key not in proof.hold.affected.observation_keys
    accepted_key = key("content-accepted")
    rival_key = key("content-contender")
    claims = [first, replace(first, key=contender_key, project_id=UUID(int=0x635))]
    for label, wrong_origin in (
        ("source", other_source),
        ("surface", replace(origin, surface=NativeSurface.CLAUDE_CODE_MACOS)),
        ("session", replace(origin, session_ref=key("different-session"))),
        ("stream", replace(origin, stream_ref=key("different-stream"))),
        ("left", replace(origin, start=payload.start - 1, end=payload.start)),
        ("right", replace(origin, start=payload.end, end=payload.end + 1)),
    ):
        claims.append(replace(first, key=key(label), evidence=wrong_origin))

    prefix = payload.record.prefix
    matching_edge = _ContentEdge(
        key("material"),
        origin,
        origin.end,
        prefix.anchor_ref,
        prefix.locator_ref,
        prefix.incarnation_ref,
    )
    other_edge = replace(matching_edge, origin=other_source)
    disputes = [
        OwnershipDispute(contender_key, payload.project_id, origin, change.sequence),
        OwnershipDispute(first.key, payload.project_id, origin, change.sequence),
        OwnershipDispute(
            key("foreign-project"), UUID(int=0x635), origin, change.sequence
        ),
    ]
    content = [
        ContentDispute(
            accepted_key,
            payload.project_id,
            key("common-a"),
            matching_edge,
            other_edge,
            change.sequence,
        ),
        ContentDispute(
            rival_key,
            payload.project_id,
            key("common-b"),
            other_edge,
            matching_edge,
            change.sequence,
        ),
    ]
    expected = tuple(
        sorted(
            (first.key, contender_key, accepted_key, rival_key),
            key=lambda ref: ref.value,
        )
    )
    assert _affected_disposition_keys(payload, claims, disputes, content) == expected


class _JournalTranscriptInputs:
    def turn(self, number, *, checkout=A, increment=4, prior=None):
        turn = UUID(int=0x200 + number)
        time = AFTER + timedelta(seconds=number)
        prior = 4 * (number - 1) if prior is None else prior
        total = usage(prior + increment, prior + increment)
        last = usage(increment, increment)
        return [
            *begin(self.anchors[checkout], turn, time=time),
            response(f"native-response-{number}", total, last, time=time, turn=turn),
            counter(total, last, time=time),
            end(turn, time=time),
        ]

    def locator(self, source=LIVE):
        (locator,) = self.adapter.discover(self.roots[source])
        return locator

    def _source_rows(self, source, rows):
        if source != COPY or not self.independent_copy:
            return rows
        replacement = str(UUID(int=0x1190))
        prepared = []
        for row in rows:
            payload = dict(row["payload"])
            fields = (
                ("id", "session_id")
                if row["type"] == "session_meta"
                else ("session_id", "thread_id")
            )
            payload.update({name: replacement for name in fields if name in payload})
            prepared.append({**row, "payload": payload})
        return prepared


class NativeJournalFixture(_JournalTranscriptInputs):
    def __init__(self, base, monkeypatch, *, independent_copy=False):
        monkeypatch.setattr("aitm_usage.ledger._control_root", lambda: base / "control")
        monkeypatch.setattr(
            "aitm_usage.sources.adapter.platform.system", lambda: "Darwin"
        )
        monkeypatch.setattr(
            "aitm_usage.sources.adapter.platform.machine", lambda: "arm64"
        )
        self.independent_copy = independent_copy
        self.registry = Registry(base / "monitor")
        self.adapter = ProviderAdapter()
        self.anchors = {key: base / f"checkout-{key.int}" for key in (A, B)}
        self.ledgers = {}
        self.paths = {}
        self.roots = {}
        with self.registry.writer() as writer:
            self.evidence = writer.source_evidence()
            for key, anchor in self.anchors.items():
                anchor.mkdir()
                ledger = self.ledgers[key] = Ledger.initialize(
                    base / f"project-{key.int}", key
                )
                writer.register_project(
                    ProjectRegistrationRequest(
                        key,
                        str(ledger.root),
                        f"Project {key.int}",
                        anchors=(str(anchor),),
                    )
                )

            for source_id in (LIVE, COPY):
                root = base / f"transcripts-{source_id.int}"
                root.mkdir()
                path = self.paths[source_id] = root / "desktop.jsonl"
                self.roots[source_id] = SourceRoot(
                    root, CUTOFF, tuple(self.anchors.values()), self.evidence
                )
                checkout = B if source_id == COPY and independent_copy else A
                write(
                    path,
                    self._source_rows(
                        source_id,
                        [
                            startup(self.anchors[checkout], originator="Codex Desktop"),
                            *self.turn(1, checkout=checkout),
                        ],
                    ),
                )
                writer.approve_source(
                    SourceApprovalRequest(
                        source_id,
                        "codex",
                        "codex-desktop-macos",
                        "Darwin",
                        "arm64",
                        "0.167.0-alpha.3.2",
                        1,
                        str(root),
                    )
                )
                armed = [
                    (change, writer.capture_frontier(change, self.locator(source_id)))
                    for project in (A, B)
                    for change in (CaptureChange(project, source_id, True),)
                ]
                self.append(source_id, self.turn(2, checkout=checkout))
                for change, frontier in armed:
                    proof = writer.verify_boundary(
                        change, self.locator(source_id), frontier
                    )
                    writer.set_permission(change, proof)

    def append(self, source, rows):
        write(self.paths[source], self._source_rows(source, rows), append=True)


@pytest.fixture
def native(tmp_path, monkeypatch):
    return NativeJournalFixture(tmp_path, monkeypatch)


class _ClaimJournalRows(DispositionRows):
    """Model the current claims and cursor rows needed by capture policy tests."""

    def __init__(self, evidence):
        super().__init__(evidence)
        self.claims = {}
        self.progress = {}
        self.disputes = {}

    @contextmanager
    def transaction(self, *, write=False):
        claims = self.claims.copy()
        progress = self.progress.copy()
        disputes = self.disputes.copy()
        try:
            with super().transaction(write=write):
                yield self
        except Exception:
            self.claims, self.progress, self.disputes = claims, progress, disputes
            raise
        if not write:
            assert (self.claims, self.progress, self.disputes) == (
                claims,
                progress,
                disputes,
            )

    def execute(self, sql, parameters=()):
        if sql == "PRAGMA user_version":
            return _Rows([(self._current_version(self),)])
        if sql.startswith("SELECT cursor FROM progress WHERE "):
            cursor = self.progress.get(parameters)
            return _Rows() if cursor is None else _Rows([(cursor,)])
        if sql.startswith("INSERT INTO progress("):
            *stream, sequence, cursor = parameters
            assert sequence in self.commits
            self.progress[tuple(stream)] = cursor
            return _Rows()
        if sql == "SELECT project,digest,payload,sequence FROM claims WHERE key = ?":
            (key,) = parameters
            row = self.claims.get(key)
            return _Rows() if row is None else _Rows([row])
        if sql.startswith("INSERT INTO claims("):
            key, project, digest, payload, sequence = parameters
            assert key not in self.claims and sequence in self.commits
            self.claims[key] = project, digest, payload, sequence
            return _Rows()
        if sql.startswith("SELECT key,project,payload,digest,sequence FROM claims"):
            (limit,) = parameters
            return _Rows(
                sorted(
                    (
                        (key, project, payload, digest, sequence)
                        for key, (
                            project,
                            digest,
                            payload,
                            sequence,
                        ) in self.claims.items()
                        if sequence <= limit
                    ),
                    key=lambda row: (row[-1], row[0]),
                )
            )
        if (
            sql
            == "SELECT sequence FROM disputes WHERE (key,contender,digest,evidence) = (?,?,?,?)"
        ):
            sequence = self.disputes.get(parameters)
            return _Rows() if sequence is None else _Rows([(sequence,)])
        if sql.startswith("INSERT INTO disputes("):
            *identity, sequence = parameters
            assert tuple(identity) not in self.disputes and sequence in self.commits
            self.disputes[tuple(identity)] = sequence
            return _Rows()
        if sql == "SELECT min(sequence) FROM disputes WHERE key = ?":
            (key,) = parameters
            sequence = min(
                (sequence for row, sequence in self.disputes.items() if row[0] == key),
                default=None,
            )
            return _Rows([(sequence,)])
        if sql.startswith("SELECT key, contender, evidence, sequence FROM disputes "):
            (limit,) = parameters
            return _Rows(
                (key, contender, raw, sequence)
                for (key, contender, _, raw), sequence in sorted(
                    self.disputes.items(), key=lambda entry: (entry[1], entry[0])
                )
                if sequence <= limit
            )
        if sql.startswith(
            (
                "SELECT sequence,payload FROM content_disputes WHERE key = ?",
                "SELECT sequence,later_ordinal,material,predecessor,payload FROM claim_revisions",
            )
        ):
            return _Rows()
        return super().execute(sql, parameters)


class _ClaudeJournalRows(_ClaimJournalRows):
    """Supply immutable committed revision rows to the real journal readers."""

    _READ_REVISIONS = (
        "SELECT sequence,later_ordinal,material,predecessor,payload"
        " FROM claim_revisions WHERE key = ?"
    )

    def __init__(self, evidence):
        super().__init__(evidence)
        self.revisions = {}
        self.content_disputes = {}

    @contextmanager
    def transaction(self, *, write=False):
        revisions = self.revisions.copy()
        disputes = self.content_disputes.copy()
        try:
            with super().transaction(write=write):
                yield self
        except Exception:
            self.revisions = revisions
            self.content_disputes = disputes
            raise
        if not write:
            assert self.revisions == revisions and self.content_disputes == disputes

    def execute(self, sql, parameters=()):
        from aitm_usage.monitor_journal import (
            _CONTENT_DISPUTE_ROWS,
            _OWNERSHIP_DISPUTE_ROWS,
        )

        if sql.startswith("INSERT INTO content_disputes("):
            key, sequence, raw = parameters
            assert key in self.claims and key not in self.content_disputes
            assert sequence in self.commits
            self.content_disputes[key] = sequence, raw
            return _Rows()
        if sql == "SELECT sequence,payload FROM content_disputes WHERE key = ?":
            (key,) = parameters
            row = self.content_disputes.get(key)
            return _Rows() if row is None else _Rows([row])
        if sql.startswith(_CONTENT_DISPUTE_ROWS):
            return self._joined_content(sql, parameters)
        if sql.startswith(_OWNERSHIP_DISPUTE_ROWS):
            assert not self.disputes
            return _Rows()
        if sql.startswith(
            "SELECT d.key,c.project,c.payload,c.digest,d.sequence,d.payload"
            " FROM content_disputes d JOIN claims"
        ):
            return self._joined_content(sql, parameters)
        if sql == "SELECT count(*) FROM claim_revisions":
            assert not parameters
            return _Rows([(len(self.revisions),)])
        if sql.startswith("INSERT INTO claim_revisions("):
            key, sequence, ordinal, material, predecessor, payload = parameters
            identity = key, material
            assert identity not in self.revisions and sequence in self.commits
            self.revisions[identity] = sequence, ordinal, material, predecessor, payload
            return _Rows()
        if sql.startswith(self._READ_REVISIONS):
            key, *criteria = parameters
            if sql == self._READ_REVISIONS + " AND material = ?":
                (material,) = criteria
                row = self.revisions.get((key, material))
                return _Rows() if row is None else _Rows([row])
            rows = [row for (claim, _), row in self.revisions.items() if claim == key]
            if sql == self._READ_REVISIONS:
                assert not criteria
                return _Rows(rows)
            assert sql == (
                self._READ_REVISIONS + " AND sequence <= ?"
                " ORDER BY sequence DESC, later_ordinal DESC LIMIT 1"
            )
            (cutoff,) = criteria
            latest = max(
                (row for row in rows if row[0] <= cutoff),
                key=lambda row: row[:2],
                default=None,
            )
            return _Rows() if latest is None else _Rows([latest])
        return super().execute(sql, parameters)

    def _joined_content(self, sql, parameters):
        for key, (sequence, raw) in sorted(
            self.content_disputes.items(), key=lambda row: (row[1][0], row[0])
        ):
            if "d.sequence <= ?" in sql:
                (limit,) = parameters
                includes = sequence <= limit
            elif "d.sequence > ?" in sql:
                (limit,) = parameters
                includes = sequence > limit
            else:
                assert "d.sequence=? AND d.key=?" in sql
                includes = parameters == (sequence, key)
            if includes:
                project, digest, first, _ = self.claims[key]
                yield key, project, first, digest, sequence, raw


class _MemoryJournalTranscripts(_JournalTranscriptInputs):
    def __init__(self, monkeypatch, *, competing=False, independent_copy=False):
        from aitm_usage import monitor_journal

        if independent_copy:
            assert competing
        self.independent_copy = independent_copy
        self.files = NativeTranscriptFiles(monkeypatch)
        self.anchors = {A: self.files.checkout}
        if competing:
            self.anchors[B] = self.files.checkout.with_name("other-checkout")
            self.files.checkout_paths.add(self.anchors[B])
        self.adapter = ProviderAdapter()
        self.evidence = monitor_registry._ServiceEvidence(b"j" * 32)
        self.roots = {
            source: SourceRoot(
                self.files.root / str(source),
                CUTOFF,
                tuple(self.anchors.values()),
                self.evidence,
            )
            for source in (LIVE, COPY)
        }
        self.paths = {
            source: root.path / "desktop.jsonl" for source, root in self.roots.items()
        }

        def physical(path):
            return monitor_registry._PhysicalDirectory(
                str(path), self.files._identity(path)
            )

        monkeypatch.setattr(
            "aitm_usage.sources.adapter.platform.system", lambda: "Darwin"
        )
        monkeypatch.setattr(
            "aitm_usage.sources.adapter.platform.machine", lambda: "arm64"
        )
        projects = tuple(
            monitor_registry.RegisteredProject(
                project,
                physical(Path("/fixture") / f"project-{project.int}"),
                f"Project {project.int}",
                None,
                (physical(anchor),),
                None,
            )
            for project, anchor in self.anchors.items()
        )
        installations = tuple(
            _InstallationProof(
                physical(root.path),
                _LiveSourceTuple(
                    "codex",
                    "codex-desktop-macos",
                    "Darwin",
                    "arm64",
                    "0.167.0-alpha.3.2",
                    1,
                ),
                self.evidence.pseudonymize("executable", "fixture"),
            )
            for root in self.roots.values()
        )
        state = native_registry_policy(
            monkeypatch,
            self.files,
            control=physical(Path("/fixture/monitor")),
            projects=projects,
            installations=installations,
            evidence=self.evidence,
        )
        self.registry = state.registry
        self.state_files = state.files
        journal = _ClaimJournalRows(self.evidence)
        monkeypatch.setattr(monitor_journal, "JournalStore", lambda _: journal)
        with self.registry.writer() as writer:
            for source, root in self.roots.items():
                checkout = B if source == COPY and independent_copy else A
                self.files.write(
                    self.paths[source],
                    self._source_rows(
                        source,
                        [
                            startup(self.anchors[checkout], originator="Codex Desktop"),
                            *self.turn(1, checkout=checkout),
                        ],
                    ),
                )
                writer.approve_source(
                    SourceApprovalRequest(
                        source,
                        "codex",
                        "codex-desktop-macos",
                        "Darwin",
                        "arm64",
                        "0.167.0-alpha.3.2",
                        1,
                        str(root.path),
                    )
                )
                armed = [
                    (change, writer.capture_frontier(change, self.locator(source)))
                    for project in self.anchors
                    for change in (CaptureChange(project, source, True),)
                ]
                self.append(source, self.turn(2, checkout=checkout))
                for change, frontier in armed:
                    proof = writer.verify_boundary(
                        change, self.locator(source), frontier
                    )
                    writer.set_permission(change, proof)

    def append(self, source, rows):
        path = self.paths[source]
        previous = self.files.contents[path]
        self.files.write(path, self._source_rows(source, rows))
        self.files.contents[path] = previous + self.files.contents[path]


@pytest.fixture
def journal_transcript_policy(monkeypatch):
    return _MemoryJournalTranscripts(monkeypatch)


def test_verified_first_claim_is_immutable_across_exact_replay(
    journal_transcript_policy,
):
    from aitm_usage.monitor_journal import RoutingJournal

    native = journal_transcript_policy

    with native.registry.writer() as writer:
        journal = RoutingJournal(writer, ScopeState(writer))
        locator = native.locator()
        prepared = journal.prepare(LIVE, locator)
        (candidate,) = prepared.candidates
        outcome = journal.reserve(candidate, prepared.progress)
        assert outcome.status == "pending"
        assert outcome.key == candidate.observation.key
        assert outcome.project_id == A
        first = journal.as_of()
        (claim,) = first.claims
        assert claim.project_id == A
        assert claim.usage.tokens.input_tokens == 4
        assert claim.usage.tokens.output_tokens == 4
        assert journal.cursor_for(LIVE, locator) == prepared.progress

        replay = journal.prepare(LIVE, native.locator())
        (original,) = replay.candidates
        assert journal.reserve(original, replay.progress).status == "replay"
        assert journal.as_of() == first


def test_journal_rejects_cloned_proof_and_foreign_physical_cursor(
    journal_transcript_policy,
):
    from aitm_usage.monitor_journal import RoutingJournal

    native = journal_transcript_policy

    with native.registry.writer() as writer:
        journal = RoutingJournal(writer, ScopeState(writer))
        live, copied = native.locator(), native.locator(COPY)
        prepared = journal.prepare(LIVE, live)
        copy = journal.prepare(COPY, copied)
        (candidate,) = prepared.candidates
        with pytest.raises(LedgerError):
            journal.reserve(replace(candidate), prepared.progress)
        with pytest.raises(LedgerError):
            journal.reserve(candidate, replace(prepared.progress))
        with pytest.raises(LedgerError):
            journal.reserve(candidate, copy.progress)
        assert journal.as_of().claims == ()
        assert journal.cursor_for(LIVE, live) is None
        assert journal.cursor_for(COPY, copied) is None


def test_native_transcript_copy_deduplicates_but_a_distinct_retry_counts(
    journal_transcript_policy,
):
    from aitm_usage.monitor_journal import RoutingJournal

    native = journal_transcript_policy
    with native.registry.writer() as writer:
        journal = RoutingJournal(writer, ScopeState(writer))
        live, copied = native.locator(), native.locator(COPY)
        # Both installations are independently admitted against their own
        # exact physical prefixes. Copy bytes without replacing the enrolled inode.
        native.files.contents[native.paths[COPY]] = native.files.contents[
            native.paths[LIVE]
        ]
        prepared = journal.prepare(LIVE, live)
        (first,) = prepared.candidates
        first_result = journal.reserve(first, prepared.progress)
        assert first_result.status == "pending"

        copy = journal.prepare(COPY, copied)
        (reproduced,) = copy.candidates
        assert reproduced.observation.key == first.observation.key
        assert (
            prepared.progress.checkpoint.cursor.locator_ref
            != copy.progress.checkpoint.cursor.locator_ref
        )
        assert (
            prepared.progress.checkpoint.cursor.incarnation_ref
            != copy.progress.checkpoint.cursor.incarnation_ref
        )
        assert journal.reserve(reproduced, copy.progress).status == "replay"
        assert journal.cursor_for(LIVE, live) == prepared.progress
        assert journal.cursor_for(COPY, copied) == copy.progress
        assert [claim.key for claim in journal.as_of().claims] == [first_result.key]

        native.append(LIVE, native.turn(3))
        retry = journal.prepare(LIVE, native.locator())
        _, second = retry.candidates
        assert (
            second.observation.usage.request_ref != first.observation.usage.request_ref
        )
        assert second.observation.usage.tokens == first.observation.usage.tokens
        second_result = journal.reserve(second, retry.progress)
        assert second_result.status == "pending"
        assert second_result.key != first_result.key
        assert {claim.key for claim in journal.as_of().claims} == {
            first_result.key,
            second_result.key,
        }


def test_competing_project_claims_cannot_double_charge(monkeypatch):
    from aitm_usage.monitor_journal import RoutingJournal

    native = _MemoryJournalTranscripts(monkeypatch, competing=True)
    copy_path = native.paths[COPY]
    copy_prefix = native.files.contents[copy_path]
    native.append(COPY, native.turn(3, checkout=B))
    native.append(LIVE, native.turn(3))
    with native.registry.writer() as writer:
        journal = RoutingJournal(writer, ScopeState(writer))
        live = journal.prepare(LIVE, native.locator())
        copied = journal.prepare(COPY, native.locator(COPY))
        (_, contender) = copied.candidates
        assert live.candidates[-1].observation.key == contender.observation.key

        initial, winner = journal.reserve_batch(live)
        assert (initial.status, winner.status) == ("pending", "pending")
        assert winner.project_id == A
        before = journal.as_of()

        repeated_initial, dispute = journal.reserve_batch(copied)
        assert (repeated_initial.status, dispute.status) == ("replay", "disputed")
        assert dispute.key == winner.key
        assert journal.cursor_for(COPY, native.locator(COPY)) is None
        after = journal.as_of()
        assert after.claims == before.claims
        (record,) = after.disputes
        assert record.key == winner.key
        assert record.contender == B
        assert record.sequence > before.sequence

        retry = journal.prepare(COPY, native.locator(COPY))
        journal.reserve_batch(retry)
        assert journal.as_of() == after
        assert journal.cursor_for(COPY, native.locator(COPY)) is None

    with native.registry.writer() as writer:
        journal = RoutingJournal(writer, ScopeState(writer))
        assert journal.as_of(before.sequence) == before
        assert journal.as_of() == after
        owner_replay = journal.prepare(LIVE, native.locator())
        (original,) = (
            item
            for item in owner_replay.candidates
            if item.observation.key == winner.key
        )
        assert journal.reserve(original, owner_replay.progress).status == "disputed"
        assert journal.as_of() == after

        native.files.contents[copy_path] = copy_prefix
        native.append(COPY, native.turn(3, checkout=A, increment=5))
        changed = journal.prepare(COPY, native.locator(COPY))
        (unrecorded,) = (
            item for item in changed.candidates if item.observation.key == winner.key
        )
        assert unrecorded.route.project_id == A
        assert unrecorded.observation.usage != original.observation.usage
        assert journal.reserve(unrecorded, changed.progress).status == "held"
        assert journal.cursor_for(COPY, native.locator(COPY)) is None
        assert journal.cursor_for(LIVE, native.locator()) == live.progress
        assert journal.as_of() == after


def test_changed_same_owner_usage_is_held_without_advancing_prior_cursor(
    journal_transcript_policy,
):
    from aitm_usage.monitor_journal import RoutingJournal

    native = journal_transcript_policy

    with native.registry.writer() as writer:
        journal = RoutingJournal(writer, ScopeState(writer))
        first = journal.prepare(LIVE, native.locator())
        (owner,) = first.candidates
        assert journal.reserve(owner, first.progress).status == "pending"
        copy = journal.prepare(COPY, native.locator(COPY))
        (duplicate,) = copy.candidates
        assert journal.reserve(duplicate, copy.progress).status == "replay"

        native.append(LIVE, native.turn(3))
        live = journal.prepare(LIVE, native.locator())
        _, new_claim = live.candidates
        assert journal.reserve(new_claim, live.progress).status == "pending"
        before = journal.as_of()

        native.append(COPY, native.turn(3, increment=7))
        changed = journal.prepare(COPY, native.locator(COPY))
        _, candidate = changed.candidates
        assert candidate.observation.key == new_claim.observation.key
        assert candidate.observation.usage.tokens.input_tokens == 7
        assert journal.reserve(candidate, changed.progress).status == "held"
        assert journal.as_of() == before
        assert journal.cursor_for(COPY, native.locator(COPY)) == copy.progress


def test_reservation_and_cursor_commit_together(journal_transcript_policy, monkeypatch):
    from aitm_usage.monitor_journal import RoutingJournal

    native = journal_transcript_policy
    locator = native.locator()
    with native.registry.writer() as writer:
        journal = RoutingJournal(writer, ScopeState(writer))
        prepared = journal.prepare(LIVE, locator)
        (candidate,) = prepared.candidates
        initial = journal.as_of()
        write_progress = RoutingJournal._write_progress

        def fail_after_writing_progress(self, *args, **kwargs):
            write_progress(self, *args, **kwargs)
            raise RuntimeError("injected before commit")

        with monkeypatch.context() as fault:
            fault.setattr(
                RoutingJournal, "_write_progress", fail_after_writing_progress
            )
            with pytest.raises(RuntimeError, match="injected before commit"):
                journal.reserve(candidate, prepared.progress)

    with native.registry.writer() as writer:
        reopened = RoutingJournal(writer, ScopeState(writer))
        assert reopened.as_of() == initial
        assert reopened.cursor_for(LIVE, locator) is None
        prepared = reopened.prepare(LIVE, locator)
        (candidate,) = prepared.candidates
        committed = reopened.reserve(candidate, prepared.progress)
        assert committed.status == "pending"
        assert reopened.cursor_for(LIVE, locator) == prepared.progress
        (claim,) = reopened.as_of().claims
        assert claim.key == committed.key
        assert claim.usage.tokens.input_tokens == 4


def test_partial_batch_keeps_prior_across_reopen_until_whole_batch_settles(
    journal_transcript_policy,
):
    from aitm_usage.monitor_journal import RoutingJournal

    native = journal_transcript_policy
    with native.registry.writer() as writer:
        journal = RoutingJournal(writer, ScopeState(writer))
        initial = journal.prepare(LIVE, native.locator())
        (first,) = initial.candidates
        assert journal.reserve(first, initial.progress).status == "pending"

        native.append(LIVE, [*native.turn(3), *native.turn(4)])
        next_read = journal.prepare(LIVE, native.locator())
        _, staged, outstanding = next_read.candidates
        assert journal.reserve(staged, next_read.progress).status == "pending"
        assert journal.cursor_for(LIVE, native.locator()) == initial.progress
        assert [claim.key for claim in journal.as_of().claims] == [
            first.observation.key,
            staged.observation.key,
        ]

    with native.registry.writer() as writer:
        reopened = RoutingJournal(writer, ScopeState(writer))
        locator = native.locator()
        assert reopened.cursor_for(LIVE, locator) == initial.progress
        replay = reopened.prepare(LIVE, locator)
        assert [item.observation.key for item in replay.candidates] == [
            first.observation.key,
            staged.observation.key,
            outstanding.observation.key,
        ]
        assert [item.status for item in reopened.reserve_batch(replay)] == [
            "replay",
            "replay",
            "pending",
        ]
        assert reopened.cursor_for(LIVE, locator) == replay.progress
        assert replay.progress == next_read.progress
        assert len(reopened.as_of().claims) == 3


def test_stale_expected_prior_and_replaced_incarnation_are_refused(
    journal_transcript_policy,
):
    from aitm_usage.monitor_journal import RoutingJournal

    native = journal_transcript_policy
    with native.registry.writer() as writer:
        journal = RoutingJournal(writer, ScopeState(writer))
        old = journal.prepare(LIVE, native.locator())
        (first,) = old.candidates
        native.append(LIVE, native.turn(3))
        current = journal.prepare(LIVE, native.locator())
        journal.reserve_batch(current)
        with pytest.raises(LedgerError):
            journal.reserve(first, old.progress)

        original = native.paths[LIVE]
        prior = native.locator()
        old_identity = native.files.identities.pop(original)
        replaced = native.locator()
        assert native.files.identities[original] != old_identity
        assert prior.stream_ref == replaced.stream_ref
        assert journal.cursor_for(LIVE, replaced) is None
        with pytest.raises(LedgerError):
            journal.prepare(LIVE, replaced)
        assert len(journal.as_of().claims) == 2


def test_existing_native_identity_conflict_diagnostic_blocks_progress(
    journal_transcript_policy,
):
    from aitm_usage.monitor_journal import RoutingJournal

    native = journal_transcript_policy

    with native.registry.writer() as writer:
        state = ScopeState(writer)
        journal = RoutingJournal(writer, state)
        first = journal.prepare(LIVE, native.locator())
        (candidate,) = first.candidates
        assert journal.reserve(candidate, first.progress).status == "pending"

        conflicting_turn = native.turn(4)
        conflicting_turn[2]["payload"]["thread_id"] = str(UUID(int=0xBAD))
        native.append(LIVE, [*native.turn(3), *conflicting_turn])
        locator = native.locator()
        adapter_read = native.adapter.read_delta(locator, None)
        assert any(
            item.code is DiagnosticCode.IDENTITY_CONFLICT
            for item in adapter_read.diagnostics
        )
        scope_read = state.read_source(LIVE, locator)
        assert any(
            item.code is DiagnosticCode.IDENTITY_CONFLICT
            for item in scope_read.diagnostics
        )
        assert scope_read.cursor is not None

        blocked = journal.prepare(LIVE, locator)
        journal.reserve_batch(blocked)
        assert journal.cursor_for(LIVE, locator) == first.progress


def test_unfinished_native_turn_cannot_reserve_without_a_cursor(
    journal_transcript_policy,
):
    from aitm_usage.monitor_journal import RoutingJournal

    native = journal_transcript_policy

    native.append(LIVE, native.turn(3)[:-1])
    with native.registry.writer() as writer:
        state = ScopeState(writer)
        journal = RoutingJournal(writer, state)
        locator = native.locator()
        assert state.read_source(LIVE, locator).cursor is None
        with pytest.raises(LedgerError):
            journal.prepare(LIVE, locator)
        assert journal.as_of().claims == ()
        assert journal.cursor_for(LIVE, locator) is None


def test_copy_without_verified_native_session_cannot_create_an_owner(
    journal_transcript_policy,
):
    from aitm_usage.monitor_journal import RoutingJournal

    native = journal_transcript_policy

    original = native.locator()
    copy_path = native.paths[LIVE].with_name("no-session.jsonl")
    header = startup(native.anchors[A], originator="Codex Desktop")
    del header["payload"]["id"]
    del header["payload"]["session_id"]
    native.files.write(copy_path, [header, *native.turn(1), *native.turn(2)])
    copy = next(
        item
        for item in native.adapter.discover(native.roots[LIVE])
        if item.stream_ref != original.stream_ref
    )
    assert copy._source.session_ref is None
    assert copy.stream_ref == copy._source.locator_ref

    with native.registry.writer() as writer:
        journal = RoutingJournal(writer, ScopeState(writer))
        with pytest.raises(LedgerError):
            journal.prepare(LIVE, copy)
        assert journal.as_of().claims == ()
        assert journal.cursor_for(LIVE, original) is None


def _append_terminal_receipt(native, command_id, *, project=None):
    turn = native.turn(3)
    moment = AFTER + timedelta(seconds=3)
    if project is None:
        project = native.ledgers[A]
    call, output = tool_call(project), tool_output(command_id)
    call["timestamp"] = output["timestamp"] = moment.isoformat()
    followup = UUID(int=0x204)
    next_moment = moment + timedelta(seconds=1)
    # The result arrives after the preceding response's counter. Codex
    # links it to the next turn start, beyond the last admitted usage.
    # Its delayed pre-cutoff counter closes that turn structurally.
    native.append(
        LIVE,
        [
            *turn[:2],
            call,
            *turn[2:4],
            output,
            turn[-1],
            *begin(native.anchors[A], followup, time=next_moment),
            counter(usage(16, 16), usage(4, 4), time=CUTOFF - timedelta(seconds=1)),
            end(followup, time=next_moment),
        ],
    )


def test_terminal_receipt_without_following_usage_requires_exact_scope_event(
    journal_transcript_policy,
):
    from aitm_usage.monitor_journal import RoutingJournal

    native = journal_transcript_policy
    command_id = UUID(int=0x301)
    scope = Scope(A, ItemKey(ItemKind.ISSUE, 118), WorkPhase.PLANNING)
    receipt = native.evidence.pseudonymize("scope-receipt", str(command_id))
    mark = Mark(command_id, scope, receipt)

    with native.registry.writer() as writer:
        state = ScopeState(writer)
        journal = RoutingJournal(writer, state)
        initial = journal.prepare(LIVE, native.locator())
        (first,) = initial.candidates
        assert journal.reserve(first, initial.progress).status == "pending"

        _append_terminal_receipt(native, command_id, project=state._ledger(A))
        locator = native.locator()
        batch = state.read_source(LIVE, locator)
        assert batch.diagnostics == ()
        assert batch.cursor.checkpoint.cursor.offset == len(
            native.files.contents[native.paths[LIVE]]
        )
        (target,) = [
            item for item in batch.boundaries if item.boundary.receipt_ref == receipt
        ]
        assert target.boundary.kind is BoundaryKind.TURN
        assert all(
            item.span_end <= target.boundary.ordinal for item in batch.observations
        )

        unsettled = journal.prepare(LIVE, locator)
        assert [result.status for result in journal.reserve_batch(unsettled)] == [
            "replay",
            "pending",
        ]
        assert journal.cursor_for(LIVE, locator) == initial.progress
        staged = journal.as_of()
        assert len(staged.claims) == 2

        authority = state.operator(A)
        state.authorize(mark, authority)
        verified = state.verify_boundary(mark, authority, batch, target)
        assert state.apply_mark(mark, verified).status == "applied"

    with native.registry.writer() as writer:
        journal = RoutingJournal(writer, ScopeState(writer))
        assert journal.cursor_for(LIVE, locator) == initial.progress
        settled = journal.prepare(LIVE, locator)
        assert [result.status for result in journal.reserve_batch(settled)] == [
            "replay",
            "replay",
        ]
        assert journal.cursor_for(LIVE, locator) == settled.progress
        assert journal.as_of().claims == staged.claims

        native.append(LIVE, native.turn(5))
        next_read = journal.prepare(LIVE, native.locator())
        result = journal.reserve(next_read.candidates[-1], next_read.progress)
        assert result.status == "pending"
        assert journal.as_of().claims[-1].scope == scope


def test_journal_reconfirms_visible_scope_replacement_before_durable_progress(
    journal_transcript_policy, monkeypatch
):
    from aitm_usage import monitor_scope
    from aitm_usage.monitor_journal import RoutingJournal

    native = journal_transcript_policy
    command_id = UUID(int=0x305)
    scope = Scope(A, ItemKey(ItemKind.ISSUE, 118), WorkPhase.PLANNING)
    receipt = native.evidence.pseudonymize("scope-receipt", str(command_id))
    mark = Mark(command_id, scope, receipt)
    with native.registry.writer() as writer:
        state = ScopeState(writer)
        journal = RoutingJournal(writer, state)
        initial = journal.prepare(LIVE, native.locator())
        journal.reserve_batch(initial)
        original = journal.as_of()
        project = writer.view().projects[0]
        ledger = Ledger.open(Path(project.state.path), A)
        _append_terminal_receipt(native, command_id, project=ledger)
        locator = native.locator()
        batch = state.read_source(LIVE, locator)
        (target,) = [
            item for item in batch.boundaries if item.boundary.receipt_ref == receipt
        ]
        authority = state.operator(A)
        state.authorize(mark, authority)
        proof = state.verify_boundary(mark, authority, batch, target)
        files = native.state_files
        publish = monitor_scope._publish

        def publish_then_sync(directory, name, data, *, replace_pending):
            publish(directory, name, data, replace_pending=replace_pending)
            monitor_scope._snapshot_filesystem(directory).sync(directory.fd)

        def interrupted_scope_sync(fd):
            root = files.descriptors[fd]
            if root == writer.root and "scope-v1.json" in files.files[root]:
                raise OSError("scope directory sync interrupted")

        with monkeypatch.context() as interrupted:
            interrupted.setattr(monitor_scope, "_publish", publish_then_sync)
            interrupted.setattr(
                monitor_scope,
                "_snapshot_filesystem",
                lambda _: SimpleNamespace(sync=interrupted_scope_sync),
            )
            with pytest.raises(OSError, match="scope directory sync"):
                state.apply_mark(mark, proof)
            assert state.view().events
            prepared = journal.prepare(LIVE, locator)
            with pytest.raises(OSError, match="scope directory sync"):
                journal.reserve_batch(prepared)

        assert journal.as_of() == original
        assert journal.cursor_for(LIVE, locator) == initial.progress
        prepared = journal.prepare(LIVE, locator)
        journal.reserve_batch(prepared)
        assert journal.cursor_for(LIVE, locator) == prepared.progress
        assert len(journal.as_of().claims) == len(original.claims) + 1


@pytest.fixture
def journal_claude(tmp_path, monkeypatch):
    from test_monitor_scope import ClaudeScopeFixture, NativeScopeFixture

    monkeypatch.setattr("aitm_usage.ledger._control_root", lambda: tmp_path / "control")
    return ClaudeScopeFixture(NativeScopeFixture(tmp_path, monkeypatch))


@pytest.fixture
def journal_claude_policy(monkeypatch):
    from test_monitor_scope import ClaudeScopeFixture, MemoryNativeScopeFixture

    from aitm_usage import monitor_journal

    native = MemoryNativeScopeFixture(monkeypatch, with_claude=True)
    rows = _ClaudeJournalRows(native.evidence)

    def open_rows(writer):
        assert writer.root == native.registry.root
        assert writer.source_evidence() == rows.evidence
        return rows

    monkeypatch.setattr(monitor_journal, "JournalStore", open_rows)
    return ClaudeScopeFixture(native)


def _claude_candidates(prepared, ordinal):
    return tuple(
        item
        for item in prepared.candidates
        if item.observation.usage.boundary.ordinal == ordinal
    )


def _claim_for(view, key):
    (claim,) = (claim for claim in view.claims if claim.key == key)
    return claim


def _prepare_claude_mark(state, native):
    from test_claude import SESSION as CLAUDE_SESSION
    from test_claude import _native_tool_turn

    command_id = UUID(int=0x450)
    scope = Scope(A, ItemKey(ItemKind.ISSUE, 201), WorkPhase.PLANNING)
    command = Mark(command_id, scope, native.native.receipt_ref(command_id))
    owner = state.operator(A)
    state.authorize(command, owner)
    invocation = shlex.join(
        (
            "aitm-usage",
            "--project",
            str(native.native.ledgers[A].root),
            "scope",
            "mark",
            "--marker",
            "/private/tmp/marker.json",
            "--session-id",
            str(CLAUDE_SESSION),
            "--json",
        )
    )
    native.append(
        *_native_tool_turn(
            native.anchor,
            invocation,
            json.dumps({"command_id": str(command_id), "status": "queued"}),
        )
    )
    batch = native.read(state)
    target = native.native.target(batch, command_id)
    boundary = state.verify_boundary(command, owner, batch, target)
    return command, boundary


def test_causal_revision_survives_stale_replay_after_restart(journal_claude_policy):
    from test_claude import usage as claude_usage

    from aitm_usage.monitor_journal import RoutingJournal

    native = journal_claude_policy
    registry = native.native.registry
    with registry.writer() as writer:
        native.approve(writer)
        ordinal = native.append(native.request(3, stop=None))
        journal = RoutingJournal(writer, ScopeState(writer))
        first = journal.prepare(native.source_id, native.locator())
        (original,) = _claude_candidates(first, ordinal)
        journal.reserve_batch(first)
        prior = journal.as_of()
        saved = _claim_for(prior, original.observation.key)
        assert journal.cursor_for(native.source_id, native.locator()) is None

    with registry.writer() as writer:
        scopes = ScopeState(writer)
        command, boundary = _prepare_claude_mark(scopes, native)
        assert scopes.apply_mark(command, boundary).status == "applied"
        native.append(
            native.request(3, counts=claude_usage(output=6), stop=None),
            native.request(3, counts=claude_usage(output=7)),
        )
        journal = RoutingJournal(writer, scopes)
        prepared = journal.prepare(native.source_id, native.locator())
        original, middle, latest = _claude_candidates(prepared, ordinal)
        assert journal.reserve(latest, prepared.progress).status == "held"
        assert journal.as_of() == prior

        outcomes = journal.reserve_batch(prepared)
        selected = tuple(
            outcome
            for candidate, outcome in zip(prepared.candidates, outcomes, strict=True)
            if candidate in (original, middle, latest)
        )
        assert [outcome.status for outcome in selected] == [
            "replay",
            "pending",
            "pending",
        ]
        assert selected[1].sequence == selected[2].sequence == prior.sequence + 1
        current = journal.as_of()
        revised = _claim_for(current, original.observation.key)
        assert revised.usage.tokens.output_tokens == 7
        assert revised.revision == 3 and revised.sequence == current.sequence
        assert (revised.project_id, revised.scope, revised.evidence) == (
            saved.project_id,
            saved.scope,
            saved.evidence,
        )
        assert revised.usage.observed_at == saved.usage.observed_at
        assert journal.as_of(prior.sequence) == prior
        assert journal.cursor_for(native.source_id, native.locator()) is None

    with registry.writer() as writer:
        journal = RoutingJournal(writer, ScopeState(writer))
        replay = journal.prepare(native.source_id, native.locator())
        original, older, latest = _claude_candidates(replay, ordinal)
        for candidate in (older, original, latest):
            assert journal.reserve(candidate, replay.progress).status == "replay"
        assert journal.as_of() == current
        assert journal.as_of(prior.sequence) == prior
        assert journal.cursor_for(native.source_id, native.locator()) is None


def test_claude_revision_cold_reads_behind_an_earlier_persisted_cursor(
    journal_claude_policy,
):
    _assert_claude_cold_read_preserves_cursor(
        journal_claude_policy, explicit_quota=False
    )


def test_journal_claude_explicit_quota_gap_preserves_earlier_cursor(
    journal_claude_policy,
):
    _assert_claude_cold_read_preserves_cursor(
        journal_claude_policy, explicit_quota=True
    )


def _assert_claude_cold_read_preserves_cursor(native, *, explicit_quota):
    from test_claude import MODEL, cost, model_counts, rate_event
    from test_claude import usage as claude_usage

    from aitm_usage.monitor_journal import RoutingJournal

    registry = native.native.registry
    with registry.writer() as writer:
        native.approve(writer)
        ordinal = native.append(native.request(3, stop=None))
        journal = RoutingJournal(writer, ScopeState(writer))
        first = journal.prepare(native.source_id, native.locator())
        journal.reserve_batch(first)
        cursor = first.progress
        assert journal.cursor_for(native.source_id, native.locator()) is None
        sequence = journal.as_of().sequence + 1
        # Represent an exact earlier isolated checkpoint. The real quota
        # diagnostic remains unresolved and cannot grant progress in this leaf.
        with journal._store.transaction(write=True) as connection:
            journal._write_progress(connection, first._read, sequence)

    quota_at = None
    if explicit_quota:
        invalid_quota = rate_event(native.anchor)
        invalid_quota["rate_limit_info"] = {}
        quota_at = native.append(invalid_quota)
    native.append(
        native.request(3, counts=claude_usage(output=6)),
        cost(**{MODEL: model_counts(14, 6, 15, 9, 12)}),
    )
    with registry.writer() as writer:
        journal = RoutingJournal(writer, ScopeState(writer))
        assert journal.cursor_for(native.source_id, native.locator()) == cursor
        prepared = journal.prepare(native.source_id, native.locator())
        original, successor, terminal = _claude_candidates(prepared, ordinal)
        for candidate in (successor, terminal):
            assert journal._scopes.verified_revision(
                prepared._read.batch, candidate.observation
            )
        assert original.observation.revision == 1
        batch = prepared._read.batch
        (diagnostic,) = batch.diagnostics
        assert diagnostic.code is DiagnosticCode.COVERAGE_GAP
        assert diagnostic.provider is Provider.CLAUDE
        assert batch.source_id == native.source_id
        assert diagnostic.source_ref == native.locator().stream_ref
        raw = native._transcript_bytes().splitlines()
        if explicit_quota:
            assert diagnostic.ordinal == quota_at
            assert json.loads(raw[quota_at])["type"] == "rate_limit_event"
        else:
            assert all(json.loads(line)["type"] != "rate_limit_event" for line in raw)
        assert all(
            candidate.route.project_id == A
            and candidate.route.scope == original.route.scope
            for candidate in (original, successor, terminal)
        )
        assert len(prepared.candidates) == len(prepared._read.batch.observations)
        assert journal._boundaries_settled(
            prepared._read, journal._scopes.view(prepared._read.batch)
        )
        outcomes = journal.reserve_batch(prepared)
        assert all(outcome.status in ("replay", "pending") for outcome in outcomes)
        selected = [
            outcome.status
            for candidate, outcome in zip(prepared.candidates, outcomes, strict=True)
            if candidate in (original, successor, terminal)
        ]
        assert selected == ["replay", "pending", "pending"]
        assert journal.cursor_for(native.source_id, native.locator()) == cursor


@pytest.mark.parametrize("rewrite", ["before-original", "between-edges", "predecessor"])
def test_v2_claude_replay_requires_the_whole_durable_edge(
    journal_claude_policy, rewrite
):
    from test_claude import usage as claude_usage
    from test_claude import user as claude_user

    from aitm_usage.monitor_journal import RoutingJournal

    native = journal_claude_policy
    registry = native.native.registry
    with registry.writer() as writer:
        native.approve(writer)
        before = native.append(claude_user(native.anchor))
        ordinal = native.append(native.request(3, stop=None))
        journal = RoutingJournal(writer, ScopeState(writer))
        journal.reserve_batch(journal.prepare(native.source_id, native.locator()))
        between = native.append(claude_user(native.anchor))
        native.append(native.request(3, counts=claude_usage(output=6), stop=None))
        current = journal.prepare(native.source_id, native.locator())
        original, successor = _claude_candidates(current, ordinal)
        assert journal.reserve(successor, current.progress).status == "pending"
        saved = journal.as_of()

    rows = [json.loads(line) for line in native._transcript_bytes().splitlines()]
    if rewrite == "predecessor":
        rows[ordinal]["message"]["usage"] = claude_usage(output=5)
    else:
        edited = before if rewrite == "before-original" else between
        rows[edited]["message"]["content"] = "rewritten without changing usage"
    native._write_rows(rows)
    native.append(native.request(3, counts=claude_usage(output=7)))

    with registry.writer() as writer:
        scopes = ScopeState(writer)
        journal = RoutingJournal(writer, scopes)
        prepared = journal.prepare(native.source_id, native.locator())
        _, known, later = _claude_candidates(prepared, ordinal)
        assert known.observation.usage == successor.observation.usage
        assert scopes.verified_revision(prepared._read.batch, known.observation)
        assert scopes.verified_revision(prepared._read.batch, later.observation)
        for candidate in (known, later):
            assert journal.reserve(candidate, prepared.progress).status == "held"
        assert journal.as_of() == saved
        assert _claim_for(saved, original.observation.key).revision == 2


def test_v1_layout_genesis_reauthenticates_normalized_material_after_capture(
    journal_claude_policy,
):
    from test_claude import usage as claude_usage
    from test_claude import user as claude_user

    from aitm_usage.monitor_journal import RoutingJournal

    native = journal_claude_policy
    registry = native.native.registry
    with registry.writer() as writer:
        native.approve(writer)
        padding = native.append(claude_user(native.anchor))
        ordinal = native.append(native.request(3, stop=None))
        journal = RoutingJournal(writer, ScopeState(writer))
        current = journal.prepare(native.source_id, native.locator())
        (original,) = _claude_candidates(current, ordinal)
        journal.reserve_batch(current)
        saved = journal.as_of()
        with journal._store.transaction() as connection:
            assert connection.execute(
                "SELECT count(*) FROM claim_revisions"
            ).fetchone() == (0,)

    rows = [json.loads(line) for line in native._transcript_bytes().splitlines()]
    rows[padding]["message"]["content"] = "rewritten after the original capture witness"
    native._write_rows(rows)
    native.append(native.request(3, counts=claude_usage(output=6)))
    with registry.writer() as writer:
        journal = RoutingJournal(writer, ScopeState(writer))
        prepared = journal.prepare(native.source_id, native.locator())
        replay, successor = _claude_candidates(prepared, ordinal)
        assert replay.observation.usage == original.observation.usage
        assert journal.reserve(successor, prepared.progress).status == "pending"
        assert journal.as_of(saved.sequence) == saved


def test_claude_revision_archive_can_replay_but_cannot_advance_owner(
    journal_claude_policy, monkeypatch
):
    from test_claude import usage as claude_usage

    from aitm_usage.monitor_journal import RoutingJournal, _original_capture

    native = journal_claude_policy
    registry = native.native.registry
    with registry.writer() as writer:
        native.approve(writer)
        ordinal = native.append(native.request(3, stop=None))
        journal = RoutingJournal(writer, ScopeState(writer))
        first = journal.prepare(native.source_id, native.locator())
        journal.reserve_batch(first)
        native.append(native.request(3, counts=claude_usage(output=6), stop=None))
        current = journal.prepare(native.source_id, native.locator())
        _, successor = _claude_candidates(current, ordinal)
        assert journal.reserve(successor, current.progress).status == "pending"
        saved = journal.as_of()
        original_evidence = _claim_for(saved, successor.observation.key).evidence
        assert _original_capture(
            current._read.batch, A, original_evidence, writer.view()
        )

        archive_source = UUID(int=7)
        _expose_claude_archive_directory(native, archive_source, monkeypatch)
        rows = [json.loads(line) for line in native._transcript_bytes().splitlines()]
        path, locate = _claude_archive(native, writer, rows, archive_source)
        locator = locate()

        archive = journal.prepare(archive_source, locator)
        assert not _original_capture(
            archive._read.batch, A, original_evidence, writer.view()
        )
        original, known = _claude_candidates(archive, ordinal)
        assert known.observation.key == successor.observation.key
        assert journal.reserve(original, archive.progress).status == "replay"
        assert journal.reserve(known, archive.progress).status == "replay"

        native.files.write(
            path, [native.request(3, counts=claude_usage(output=7))], append=True
        )
        locator = locate()
        extended = journal.prepare(archive_source, locator)
        _, _, new = _claude_candidates(extended, ordinal)
        assert journal._scopes.verified_revision(extended._read.batch, new.observation)
        assert journal.reserve(new, extended.progress).status == "held"
        assert journal.as_of() == saved
        assert journal.cursor_for(native.source_id, native.locator()) is None
        assert journal.cursor_for(archive_source, locator) is None


def test_claude_journal_never_bypasses_a_disabled_intermediate(journal_claude_policy):
    from test_claude import usage as claude_usage

    from aitm_usage.monitor_journal import RoutingJournal

    native = journal_claude_policy
    registry = native.native.registry
    with registry.writer() as writer:
        native.approve(writer)
        ordinal = native.append(native.request(3, stop=None))
        journal = RoutingJournal(writer, ScopeState(writer))
        first = journal.prepare(native.source_id, native.locator())
        journal.reserve_batch(first)
        saved = journal.as_of()
        native.apply_capture(writer, A, False, 4)
        native.append(native.request(3, counts=claude_usage(output=6), stop=None))
        native.apply_capture(writer, A, True, 5)
        native.append(native.request(3, counts=claude_usage(output=7)))
        prepared = journal.prepare(native.source_id, native.locator())
        _, disabled, later = _claude_candidates(prepared, ordinal)
        for candidate in (disabled, later):
            assert journal.reserve(candidate, prepared.progress).status == "held"
        assert journal.as_of() == saved
        assert journal.cursor_for(native.source_id, native.locator()) is None


def test_claude_revision_rolls_back_when_the_final_read_check_fails(
    journal_claude_policy, monkeypatch
):
    from test_claude import usage as claude_usage

    from aitm_usage.monitor_journal import RoutingJournal

    native = journal_claude_policy
    registry = native.native.registry
    with registry.writer() as writer:
        native.approve(writer)
        ordinal = native.append(native.request(3, stop=None))
        journal = RoutingJournal(writer, ScopeState(writer))
        first = journal.prepare(native.source_id, native.locator())
        journal.reserve_batch(first)
        saved = journal.as_of()
        native.append(native.request(3, counts=claude_usage(output=6)))
        prepared = journal.prepare(native.source_id, native.locator())
        _, successor = _claude_candidates(prepared, ordinal)
        _assert_failed_final_read(monkeypatch, journal, successor, prepared.progress)
        assert journal.as_of() == saved

    with registry.writer() as writer:
        journal = RoutingJournal(writer, ScopeState(writer))
        assert journal.as_of() == saved
        assert journal.cursor_for(native.source_id, native.locator()) is None
        prepared = journal.prepare(native.source_id, native.locator())
        _, successor = _claude_candidates(prepared, ordinal)
        assert journal.reserve(successor, prepared.progress).status == "pending"
        assert journal.as_of().sequence == saved.sequence + 1


def _assert_failed_final_read(monkeypatch, journal, candidate, progress):
    fresh = journal._fresh_view
    observed = []

    def reject_final(connection, read):
        if observed:
            raise LedgerError("injected final native custody failure")
        observed.append(read)
        return fresh(connection, read)

    with monkeypatch.context() as fault:
        fault.setattr(journal, "_fresh_view", reject_final)
        with pytest.raises(LedgerError, match="injected final native custody failure"):
            journal.reserve(candidate, progress)


def test_verified_claude_revision_does_not_change_saved_original_scope(
    journal_claude_policy,
):
    from test_claude import usage as claude_usage

    from aitm_usage.monitor_journal import RoutingJournal

    native = journal_claude_policy
    registry = native.native.registry
    with registry.writer() as writer:
        native.approve(writer)
        scopes = ScopeState(writer)
        command, boundary = _prepare_claude_mark(scopes, native)
        ordinal = native.append(native.request(3, stop=None))
        journal = RoutingJournal(writer, scopes)
        first = journal.prepare(native.source_id, native.locator())
        (original,) = _claude_candidates(first, ordinal)
        assert journal.reserve(original, first.progress).status == "pending"
        saved = journal.as_of()
        assert _claim_for(saved, original.observation.key).scope is None

        assert scopes.apply_mark(command, boundary).status == "applied"
        native.append(native.request(3, counts=claude_usage(output=6)))
        prepared = journal.prepare(native.source_id, native.locator())
        _, successor = _claude_candidates(prepared, ordinal)
        proof = scopes.verified_revision(prepared._read.batch, successor.observation)
        assert proof is not None and proof.route.scope == command.scope
        assert journal.reserve(successor, prepared.progress).status == "held"
        assert journal.as_of() == saved


def test_journal_refuses_mismatched_v1_first_claim_payload(journal_transcript_policy):
    from aitm_usage.monitor_journal import RoutingJournal, _ClaimPayload
    from aitm_usage.types import _decode, _encode

    native = journal_transcript_policy
    with native.registry.writer() as writer:
        journal = RoutingJournal(writer, ScopeState(writer))
        locator = native.locator()
        prepared = journal.prepare(LIVE, locator)
        (candidate,) = prepared.candidates
        assert journal.reserve(candidate, prepared.progress).status == "pending"
        key = candidate.observation.key.value
        claims = journal._store.claims
        project_id, digest, raw, sequence = claims[key]
        original = _decode(raw, _ClaimPayload)
        changed_usage = replace(
            original.material.usage,
            observed_at=original.material.usage.observed_at + timedelta(seconds=1),
        )
        corrupt = replace(
            original, material=replace(original.material, usage=changed_usage)
        )
        claims[key] = (
            project_id,
            digest,
            _encode(corrupt, _ClaimPayload).encode(),
            sequence,
        )

        replay = journal.prepare(LIVE, locator)
        (same,) = replay.candidates
        with pytest.raises(LedgerError, match="Stored first claim material changed"):
            journal.reserve(same, replay.progress)
        with pytest.raises(LedgerError, match="Stored first claim material changed"):
            journal.as_of()


def _claude_archive(native, writer, rows, source_id, *, projects=(A,), relocate=False):
    root_path = native.root.path.with_name(f"claude-archive-{source_id.int}")
    path = root_path / "claude.jsonl"
    root = replace(native.root, path=root_path)
    if native.files is None:
        root_path.mkdir()
        if relocate:
            native.path.rename(path)
        write_rows = write
    else:
        if relocate:
            native.files.contents[path] = native.files.contents.pop(native.path)
            native.files.identities[path] = native.files.identities.pop(native.path)
        write_rows = native.files.write
    write_rows(path, rows[:1])
    writer.approve_source(
        SourceApprovalRequest(
            source_id,
            "claude",
            "claude-code-macos",
            "Darwin",
            "arm64",
            "2.1.318",
            1,
            str(root_path),
        )
    )

    def locate():
        (locator,) = native.native.adapter.discover(root)
        return locator

    armed = [
        (change, writer.capture_frontier(change, locate()))
        for project in projects
        for change in (CaptureChange(project, source_id, True),)
    ]
    write_rows(path, rows[1:3], append=True)
    for change, frontier in armed:
        proof = writer.verify_boundary(change, locate(), frontier)
        writer.set_permission(change, proof)
    write_rows(path, rows[3:], append=True)
    return path, locate


def _expose_claude_archive_directory(native, source_id, monkeypatch):
    root = native.root.path.with_name(f"claude-archive-{source_id.int}")
    observed = monitor_registry._PhysicalDirectory(
        str(root), native.files._identity(root)
    )
    directory = monitor_registry._directory
    resolve = Path.resolve

    def directory_at(path, **options):
        return observed if path == observed.path else directory(path, **options)

    def resolve_path(path, *args, **kwargs):
        return path if path == root else resolve(path, *args, **kwargs)

    monkeypatch.setattr(monitor_registry, "_directory", directory_at)
    monkeypatch.setattr(Path, "resolve", resolve_path)


def _common_claude_revision(native, writer):
    from test_claude import usage as claude_usage

    from aitm_usage.monitor_journal import RoutingJournal

    native.approve(writer)
    ordinal = native.append(native.request(3, stop=None))
    journal = RoutingJournal(writer, ScopeState(writer))
    journal.reserve_batch(journal.prepare(native.source_id, native.locator()))
    native.append(native.request(3, counts=claude_usage(output=6), stop=None))
    prepared = journal.prepare(native.source_id, native.locator())
    _, common = _claude_candidates(prepared, ordinal)
    assert journal.reserve(common, prepared.progress).status == "pending"
    rows = [json.loads(line) for line in native._transcript_bytes().splitlines()]
    return journal, ordinal, rows


@pytest.mark.parametrize("descendant", [False, True], ids=["head-child", "later-head"])
def test_verified_claude_branches_record_one_durable_content_dispute(
    request, descendant, monkeypatch
):
    from test_claude import usage as claude_usage

    from aitm_usage.monitor_journal import RoutingJournal

    fixture = "journal_claude_policy" if descendant else "journal_claude"
    native = request.getfixturevalue(fixture)
    registry = native.native.registry
    source_id, exact_source = UUID(int=7), UUID(int=8)
    if descendant:
        for archive_id in (source_id, exact_source, UUID(int=9), UUID(int=10)):
            _expose_claude_archive_directory(native, archive_id, monkeypatch)
    write_rows = native.files.write if descendant else write

    def archive_bytes(path):
        return native.files.contents[path] if descendant else path.read_bytes()

    with registry.writer() as writer:
        journal, ordinal, prefix = _common_claude_revision(native, writer)
        archive_path, locate = _claude_archive(native, writer, prefix, source_id)
        before = journal.as_of()
        stale = journal.prepare(source_id, locate())
        assert all(item.status == "replay" for item in journal.reserve_batch(stale))
        assert journal.as_of() == before

        native.append(native.request(3, counts=claude_usage(output=7)))
        write_rows(
            archive_path,
            [native.request(3, counts=claude_usage(output=8))],
            append=True,
        )
        live = journal.prepare(native.source_id, native.locator())
        rival = journal.prepare(source_id, locate())
        _, live_common, accepted = _claude_candidates(live, ordinal)
        _, rival_common, contender = _claude_candidates(rival, ordinal)
        live_proof = journal._scopes.verified_revision(
            live._read.batch, live_common.observation
        )
        rival_proof = journal._scopes.verified_revision(
            rival._read.batch, rival_common.observation
        )
        assert live_proof.witness.prefix_ref == rival_proof.witness.prefix_ref
        assert (
            live._read.batch._native_cursor.incarnation_ref
            != rival._read.batch._native_cursor.incarnation_ref
        )
        assert contender.observation.usage != accepted.observation.usage
        assert journal._scopes.verified_revision(
            rival._read.batch, contender.observation
        )
        assert journal.reserve(contender, rival.progress).status == "held"
        assert journal.as_of() == before
        if not descendant:
            persisted = _prior_journal_rows(journal)
            _assert_failed_final_read(monkeypatch, journal, accepted, live.progress)
            assert journal.as_of() == before
            assert _prior_journal_rows(journal) == persisted
        assert journal.reserve(accepted, live.progress).status == "pending"

        exact_rows = [
            json.loads(line) for line in native._transcript_bytes().splitlines()
        ]
        _, exact_locate = _claude_archive(native, writer, exact_rows, exact_source)
        exact = journal.prepare(exact_source, exact_locate())
        _, _, copy = _claude_candidates(exact, ordinal)
        assert journal.reserve(copy, exact.progress).status == "replay"

        if descendant:
            native.append(native.request(3, counts=claude_usage(output=9)))
            latest = journal.prepare(native.source_id, native.locator())
            *_, fourth = _claude_candidates(latest, ordinal)
            assert journal.reserve(fourth, latest.progress).status == "pending"
            equal_source = UUID(int=9)
            _, equal_locate = _claude_archive(
                native,
                writer,
                [*prefix, native.request(3, counts=claude_usage(output=9))],
                equal_source,
            )
            equal = journal.prepare(equal_source, equal_locate())
            *_, equal_usage = _claude_candidates(equal, ordinal)
            assert equal_usage.observation.usage == fourth.observation.usage
            assert equal_usage.observation.revision != fourth.observation.revision
            assert journal._scopes.verified_revision(
                equal._read.batch, equal_usage.observation
            )
            before_equal = journal.as_of()
            assert journal.reserve(equal_usage, equal.progress).status == "held"
            assert journal.as_of() == before_equal
        saved = journal.as_of()
        rival = journal.prepare(source_id, locate())
        *_, contender = _claude_candidates(rival, ordinal)
        _assert_failed_final_read(monkeypatch, journal, contender, rival.progress)
        assert journal.as_of() == saved
        outcome = journal.reserve(contender, rival.progress)
        assert outcome.status == "disputed" and outcome.project_id == A
        disputed = journal.as_of()
        assert disputed.claims == saved.claims
        (record,) = disputed.content_disputes
        (content_change,) = journal.dispute_changes(saved.sequence)
        assert content_change.dispute.record == record
        candidate = journal.publication_candidate(content_change)
        assert candidate.basis == "content"
        assert record.key == contender.observation.key and record.project_id == A
        assert record.sequence == outcome.sequence == saved.sequence + 1
        assert record.common == rival_proof.witness.successor_material
        assert record.accepted.origin.source_id == native.source_id
        assert record.contender.origin.source_id == source_id
        assert record.accepted.incarnation_ref != record.contender.incarnation_ref
        assert journal.as_of(saved.sequence) == saved
        assert journal.cursor_for(native.source_id, native.locator()) is None
        assert journal.cursor_for(source_id, locate()) is None

        foreign_source = UUID(int=10)
        rival_rows = [
            json.loads(line) for line in archive_bytes(archive_path).splitlines()
        ]
        _, foreign_locate = _claude_archive(native, writer, rival_rows, foreign_source)
        foreign = journal.prepare(foreign_source, foreign_locate())
        *_, same_rival = _claude_candidates(foreign, ordinal)
        assert same_rival.observation.usage == contender.observation.usage
        assert journal._scopes.verified_revision(
            foreign._read.batch, same_rival.observation
        )
        assert journal.reserve(same_rival, foreign.progress).status == "held"
        assert journal.as_of() == disputed

    with registry.writer() as writer:
        journal = RoutingJournal(writer, ScopeState(writer))
        assert journal.publication_candidate(content_change) == candidate
        live = journal.prepare(native.source_id, native.locator())
        outcomes = [
            journal.reserve(candidate, live.progress).status
            for candidate in _claude_candidates(live, ordinal)
        ]
        assert outcomes == ["held", "held", "disputed"] + (
            ["held"] if descendant else []
        )
        rival = journal.prepare(source_id, locate())
        assert [
            journal.reserve(candidate, rival.progress).status
            for candidate in _claude_candidates(rival, ordinal)
        ] == ["held", "held", "disputed"]
        exact = journal.prepare(exact_source, exact_locate())
        assert (
            journal.reserve(
                _claude_candidates(exact, ordinal)[-1], exact.progress
            ).status
            == "disputed"
        )
        assert journal.as_of() == disputed
        assert journal.as_of(saved.sequence) == saved
        if not descendant:
            from aitm_usage.monitor_journal import _ContentDisputePayload
            from aitm_usage.types import _decode, _encode

            with journal._store.transaction(write=True) as connection:
                (raw,) = connection.execute(
                    "SELECT payload FROM content_disputes WHERE key = ?",
                    (record.key.value,),
                ).fetchone()
                payload = _decode(raw, _ContentDisputePayload)
                noncanonical = raw + b" "
                assert _decode(noncanonical, _ContentDisputePayload) == payload
                connection.execute(
                    "UPDATE content_disputes SET payload=? WHERE key=?",
                    (noncanonical, record.key.value),
                )
            with pytest.raises(LedgerError, match="Verified journal-only publication"):
                journal.publication_candidate(content_change)
            with pytest.raises(LedgerError, match="Verified journal-only publication"):
                journal.dispute_changes(saved.sequence)
            with journal._store.transaction(write=True) as connection:
                altered = replace(
                    payload,
                    accepted=replace(
                        payload.accepted, prefix_ref=record.contender.prefix_ref
                    ),
                )
                connection.execute(
                    "UPDATE content_disputes SET payload = ? WHERE key = ?",
                    (
                        _encode(altered, _ContentDisputePayload).encode(),
                        record.key.value,
                    ),
                )
            with pytest.raises(LedgerError, match="Verified journal-only publication"):
                journal.publication_candidate(content_change)
            with pytest.raises(LedgerError, match="Stored content dispute"):
                journal.as_of()
            assert journal.as_of(saved.sequence) == saved


def test_claude_rewritten_common_prefix_cannot_create_a_content_dispute(
    journal_claude_policy, monkeypatch
):
    from test_claude import usage as claude_usage
    from test_claude import user as claude_user

    native = journal_claude_policy
    registry = native.native.registry
    source_id = UUID(int=7)
    _expose_claude_archive_directory(native, source_id, monkeypatch)
    with registry.writer() as writer:
        native.approve(writer)
        padding = native.append(claude_user(native.anchor))
        ordinal = native.append(native.request(3, stop=None))
        from aitm_usage.monitor_journal import RoutingJournal

        journal = RoutingJournal(writer, ScopeState(writer))
        journal.reserve_batch(journal.prepare(native.source_id, native.locator()))
        native.append(native.request(3, counts=claude_usage(output=6), stop=None))
        current = journal.prepare(native.source_id, native.locator())
        _, common = _claude_candidates(current, ordinal)
        assert journal.reserve(common, current.progress).status == "pending"
        prefix = [json.loads(line) for line in native._transcript_bytes().splitlines()]
        archive_path, locate = _claude_archive(native, writer, prefix, source_id)
        native.append(native.request(3, counts=claude_usage(output=7)))
        live = journal.prepare(native.source_id, native.locator())
        assert (
            journal.reserve(_claude_candidates(live, ordinal)[-1], live.progress).status
            == "pending"
        )
        changed = [
            json.loads(line)
            for line in native.files.contents[archive_path].splitlines()
        ]
        changed[padding]["message"]["content"] = (
            "changed raw prefix, equal normalized counters"
        )
        native.files.write(archive_path, changed)
        native.files.write(
            archive_path,
            [native.request(3, counts=claude_usage(output=8))],
            append=True,
        )
        rival = journal.prepare(source_id, locate())
        _, archived_common, contender = _claude_candidates(rival, ordinal)
        original_proof = journal._scopes.verified_revision(
            live._read.batch, _claude_candidates(live, ordinal)[1].observation
        )
        archived_proof = journal._scopes.verified_revision(
            rival._read.batch, archived_common.observation
        )
        assert (
            original_proof.witness.successor_material
            == archived_proof.witness.successor_material
        )
        assert original_proof.witness.prefix_ref != archived_proof.witness.prefix_ref
        assert journal._scopes.verified_revision(
            rival._read.batch, contender.observation
        )
        assert journal.reserve(contender, rival.progress).status == "held"
        assert journal.as_of().content_disputes == ()


@pytest.mark.parametrize("ownership_first", [True, False], ids=["before", "after"])
def test_claude_content_and_ownership_disputes_remain_separate(
    journal_claude_policy, monkeypatch, ownership_first
):
    from test_claude import usage as claude_usage

    native = journal_claude_policy
    source_id, other_source = UUID(int=7), UUID(int=8)
    _expose_claude_archive_directory(native, source_id, monkeypatch)
    _expose_claude_archive_directory(native, other_source, monkeypatch)
    with native.native.registry.writer() as writer:
        journal, ordinal, prefix = _common_claude_revision(native, writer)
        _, locate = _claude_archive(
            native,
            writer,
            [*prefix, native.request(3, counts=claude_usage(output=8))],
            source_id,
        )
        other_rows = [
            {**row, "cwd": str(native.native.anchors[B])}
            for row in prefix[: ordinal + 1]
        ]
        _, other_locate = _claude_archive(
            native, writer, other_rows, other_source, projects=(B,)
        )
        native.append(native.request(3, counts=claude_usage(output=7)))
        live = journal.prepare(native.source_id, native.locator())
        original, _, accepted = _claude_candidates(live, ordinal)
        assert journal.reserve(accepted, live.progress).status == "pending"
        saved = journal.as_of()
        other = journal.prepare(other_source, other_locate())
        (foreign,) = _claude_candidates(other, ordinal)
        assert foreign.route.project_id == B
        assert foreign.observation.key == original.observation.key
        rival = journal.prepare(source_id, locate())
        *_, contender = _claude_candidates(rival, ordinal)
        assert contender.route.project_id == A
        assert journal._scopes.verified_revision(
            rival._read.batch, contender.observation
        )

        if ownership_first:
            ownership = journal.reserve(foreign, other.progress)
            assert journal.reserve(contender, rival.progress).status == "held"
        else:
            assert journal.reserve(contender, rival.progress).status == "disputed"
            ownership = journal.reserve(foreign, other.progress)
        assert ownership.status == "disputed" and ownership.project_id == A
        assert journal.reserve(original, live.progress) == ownership
        current = journal.as_of()
        assert current.claims == saved.claims
        (record,) = current.disputes
        assert record.contender == B and record.sequence == ownership.sequence
        assert len(current.content_disputes) == int(not ownership_first)
        assert journal.cursor_for(source_id, locate()) is None
        assert journal.cursor_for(other_source, other_locate()) is None


def test_claude_genesis_alone_cannot_prove_a_common_dispute_parent(
    journal_claude_policy, monkeypatch
):
    from test_claude import usage as claude_usage

    from aitm_usage.monitor_journal import RoutingJournal

    native = journal_claude_policy
    source_id = UUID(int=7)
    _expose_claude_archive_directory(native, source_id, monkeypatch)
    with native.native.registry.writer() as writer:
        native.approve(writer)
        ordinal = native.append(native.request(3, stop=None))
        journal = RoutingJournal(writer, ScopeState(writer))
        journal.reserve_batch(journal.prepare(native.source_id, native.locator()))
        prefix = [json.loads(line) for line in native._transcript_bytes().splitlines()]
        _, locate = _claude_archive(
            native,
            writer,
            [*prefix, native.request(3, counts=claude_usage(output=8))],
            source_id,
        )
        native.append(native.request(3, counts=claude_usage(output=7)))
        live = journal.prepare(native.source_id, native.locator())
        _, accepted = _claude_candidates(live, ordinal)
        assert journal.reserve(accepted, live.progress).status == "pending"
        saved = journal.as_of()
        rival = journal.prepare(source_id, locate())
        original = live._read.batch._native_cursor
        archived = rival._read.batch._native_cursor
        assert original.source_ref == archived.source_ref
        assert original.incarnation_ref != archived.incarnation_ref
        _, contender = _claude_candidates(rival, ordinal)
        assert journal._scopes.verified_revision(
            rival._read.batch, contender.observation
        )
        assert journal.reserve(contender, rival.progress).status == "held"
        assert journal.as_of() == saved


def test_claude_common_usage_repeat_cannot_create_a_content_dispute(
    journal_claude_policy, monkeypatch
):
    from test_claude import usage as claude_usage

    from aitm_usage.monitor_journal import _distinct_accepted_child

    native = journal_claude_policy
    source_id = UUID(int=7)
    _expose_claude_archive_directory(native, source_id, monkeypatch)
    with native.native.registry.writer() as writer:
        journal, ordinal, prefix = _common_claude_revision(native, writer)
        _, locate = _claude_archive(
            native,
            writer,
            [*prefix, native.request(3, counts=claude_usage(output=6), stop=None)],
            source_id,
        )
        native.append(native.request(3, counts=claude_usage(output=7)))
        live = journal.prepare(native.source_id, native.locator())
        _, common, accepted = _claude_candidates(live, ordinal)
        assert journal.reserve(accepted, live.progress).status == "pending"
        saved = journal.as_of()
        repeat = journal.prepare(source_id, locate())
        _, repeated_common = _claude_candidates(repeat, ordinal)
        assert repeated_common.observation.usage == common.observation.usage
        assert journal.reserve(repeated_common, repeat.progress).status == "replay"
        proof = journal._scopes.verified_revision(live._read.batch, common.observation)
        with journal._store.transaction() as connection:
            assert (
                _distinct_accepted_child(
                    connection,
                    common.observation.key,
                    proof.witness.successor_material,
                    common.observation.usage,
                    journal._store.evidence,
                )
                is None
            )
        assert journal.as_of() == saved


@pytest.mark.parametrize("control", ["equal-child", "disabled", "relocated"])
def test_claude_conflict_requires_distinct_usage_and_current_independent_custody(
    journal_claude_policy, monkeypatch, control
):
    from test_claude import usage as claude_usage
    from test_claude import user as claude_user

    native = journal_claude_policy
    source_id = UUID(int=7)
    _expose_claude_archive_directory(native, source_id, monkeypatch)
    write_rows = native.files.write
    with native.native.registry.writer() as writer:
        journal, ordinal, prefix = _common_claude_revision(native, writer)
        native.append(native.request(3, counts=claude_usage(output=7)))
        live = journal.prepare(native.source_id, native.locator())
        _, _, accepted = _claude_candidates(live, ordinal)
        accepted_proof = journal._scopes.verified_revision(
            live._read.batch, accepted.observation
        )
        assert journal.reserve(accepted, live.progress).status == "pending"
        saved = journal.as_of()
        archive_path, locate = _claude_archive(
            native, writer, prefix, source_id, relocate=control == "relocated"
        )
        if control == "equal-child":
            write_rows(archive_path, [claude_user(native.anchor)], append=True)
        if control == "disabled":
            disable = CaptureChange(A, source_id, False)
            frontier = writer.capture_frontier(disable, locate())
            write_rows(archive_path, [native.request(4)], append=True)
            writer.set_permission(
                disable, writer.verify_boundary(disable, locate(), frontier)
            )
        output = 7 if control == "equal-child" else 8
        write_rows(
            archive_path,
            [native.request(3, counts=claude_usage(output=output))],
            append=True,
        )
        if control == "disabled":
            enable = CaptureChange(A, source_id, True)
            frontier = writer.capture_frontier(enable, locate())
            write_rows(archive_path, [native.request(5)], append=True)
            writer.set_permission(
                enable, writer.verify_boundary(enable, locate(), frontier)
            )
        rival = journal.prepare(source_id, locate())
        _, _, contender = _claude_candidates(rival, ordinal)
        proof = journal._scopes.verified_revision(
            rival._read.batch, contender.observation
        )
        if control == "disabled":
            assert proof is None
        else:
            assert proof is not None
            assert (
                proof.witness.predecessor_material
                == accepted_proof.witness.predecessor_material
            )
            assert proof.witness.prefix_ref != accepted_proof.witness.prefix_ref
        if control == "equal-child":
            assert contender.observation.usage == accepted.observation.usage
        if control == "relocated":
            original_cursor = live._read.batch._native_cursor
            rival_cursor = rival._read.batch._native_cursor
            assert original_cursor.locator_ref != rival_cursor.locator_ref
            assert original_cursor.incarnation_ref == rival_cursor.incarnation_ref
        assert journal.reserve(contender, rival.progress).status == "held"
        assert journal.as_of() == saved


def test_journal_holds_keyed_grok_contradiction_without_touching_codex(monkeypatch):
    from test_monitor_scope import SOURCE, MemoryNativeScopeFixture

    from aitm_usage import monitor_journal
    from aitm_usage.monitor_journal import RoutingJournal
    from aitm_usage.monitor_scope import resolve_route

    native = MemoryNativeScopeFixture(monkeypatch, with_grok=True)
    store = _ClaimJournalRows(native.evidence)
    monkeypatch.setattr(monitor_journal, "JournalStore", lambda _: store)
    source_id = UUID(int=6)
    root, reader, usage_path = native.grok_source(monkeypatch, lambda *_: None)
    (locator,) = reader.discover(root)

    with native.registry.writer() as writer:
        state = ScopeState(writer, grok_reader=reader)
        journal = RoutingJournal(writer, state)
        codex = native.locator()
        initial = journal.prepare(SOURCE, codex)
        journal.reserve_batch(initial)
        before = journal.as_of()
        assert before.claims and journal.cursor_for(SOURCE, codex) == initial.progress
        writer.approve_source(
            SourceApprovalRequest(
                source_id,
                "grok",
                "grok-build-macos",
                "Darwin",
                "arm64",
                "1.0.77",
                1,
                str(root.path),
            )
        )
        original_view = state.view()
        clean = state.read_source(source_id, locator)
        assert len(clean.observations) == 2
        first = clean.observations[0]
        body = json.loads(native.files.contents[usage_path])
        body["turns"][0]["modelUsage"]["grok-4.7-build"]["costUsdTicks"] += 1
        native.files.contents[usage_path] = json.dumps(body).encode()
        conflict = state.read_source(source_id, locator)
        (diagnostic,) = conflict.diagnostics
        assert diagnostic.code is DiagnosticCode.IDENTITY_CONFLICT
        assert diagnostic.observation_key == first.key
        assert conflict.observations == clean.observations[1:]
        assert not any(epoch.source_id == source_id for epoch in writer.view().epochs)
        scoped = state.view(conflict)
        assert all(
            resolve_route(o, writer.view(), scoped).status == "held"
            for o in conflict.observations
        )
        with pytest.raises(LedgerError, match="verified native session"):
            journal.prepare(source_id, locator)
        assert state.view() == original_view
        assert journal.as_of() == before
        assert journal.cursor_for(SOURCE, codex) == initial.progress


def test_journal_holds_independently_admitted_claude_copy_with_changed_scope(
    journal_claude_policy, monkeypatch
):
    from test_claude import usage as claude_usage

    from aitm_usage.monitor_journal import RoutingJournal, _claim_span

    native = journal_claude_policy
    with native.native.registry.writer() as writer:
        native.approve(writer)
        scopes = ScopeState(writer)
        command, boundary = _prepare_claude_mark(scopes, native)
        assert scopes.apply_mark(command, boundary).status == "applied"
        journal = RoutingJournal(writer, scopes)
        ordinal = native.append(native.request(3, stop=None))
        first = journal.prepare(native.source_id, native.locator())
        assert (
            journal.reserve(
                _claude_candidates(first, ordinal)[0], first.progress
            ).status
            == "pending"
        )
        native.append(native.request(3, counts=claude_usage(output=6)))
        live = journal.prepare(native.source_id, native.locator())
        _, revised = _claude_candidates(live, ordinal)
        assert revised.route.scope == command.scope
        assert journal.reserve(revised, live.progress).status == "pending"
        witness = scopes.verified_revision(live._read.batch, revised.observation)
        assert witness is not None
        saved = journal.as_of()
        live_cursor = journal.cursor_for(native.source_id, native.locator())
        copy_source = UUID(int=7)
        _expose_claude_archive_directory(native, copy_source, monkeypatch)
        prefix = [json.loads(line) for line in native._transcript_bytes().splitlines()]
        _, locate = _claude_archive(native, writer, prefix, copy_source)
        copy = journal.prepare(copy_source, locate())
        _, reproduced = _claude_candidates(copy, ordinal)
        assert reproduced.observation.key == revised.observation.key
        assert reproduced.route.project_id == A and reproduced.route.scope is None
        copied_witness = scopes.verified_revision(
            copy._read.batch, reproduced.observation
        )
        assert copied_witness is not None
        assert (
            copied_witness.witness.successor_material
            == witness.witness.successor_material
        )
        assert copied_witness.witness.prefix_ref == witness.witness.prefix_ref
        reserve_revision = journal._reserve_revision
        checked = []

        def compare_scope(
            connection, candidate, position, registry, sequence, first, held, content
        ):
            assert candidate is reproduced
            assert candidate.route.scope is None
            assert first.material.scope == command.scope
            assert candidate.observation.time_basis is first.material.time_basis
            assert (
                candidate.observation.usage.observed_at
                == first.material.usage.observed_at
            )
            assert _claim_span(position) == _claim_span(first.evidence)
            witness_checks = []

            def stop_at_witness(batch, observation):
                witness_checks.append((batch, observation))
                return None

            # Compare the single scope field at the guarded decision. The
            # control stops at the next check before it can record any effect.
            with monkeypatch.context() as patch:
                patch.setattr(scopes, "verified_revision", stop_at_witness)
                result = reserve_revision(
                    connection,
                    candidate,
                    position,
                    registry,
                    sequence,
                    first,
                    held,
                    content,
                )
                assert result is held and not witness_checks
                matching = replace(
                    candidate,
                    route=replace(candidate.route, scope=first.material.scope),
                )
                assert (
                    reserve_revision(
                        connection,
                        matching,
                        position,
                        registry,
                        sequence,
                        first,
                        held,
                        content,
                    )
                    is held
                )
                assert witness_checks == [(copy._read.batch, candidate.observation)]
            checked.append(candidate)
            return result

        with monkeypatch.context() as patch:
            patch.setattr(journal, "_reserve_revision", compare_scope)
            assert journal.reserve(reproduced, copy.progress).status == "held"
        assert checked == [reproduced]
        assert (
            journal.as_of() == saved
            and journal.cursor_for(copy_source, locate()) is None
        )
        assert journal.cursor_for(native.source_id, native.locator()) == live_cursor


def test_journal_distinguishes_generic_native_codex_gap_from_quota(
    journal_transcript_policy,
):
    from aitm_usage.monitor_journal import RoutingJournal

    native = journal_transcript_policy
    with native.registry.writer() as writer:
        journal = RoutingJournal(writer, ScopeState(writer))
        prior = journal.prepare(LIVE, native.locator())
        journal.reserve_batch(prior)
        assert journal.cursor_for(LIVE, native.locator()) == prior.progress
        saved = journal.as_of()
        turn = native.turn(3)
        native.append(LIVE, [*turn[:2], turn[-1]])
        locator = native.locator()
        current = journal.prepare(LIVE, locator)
        batch = current._read.batch
        (diagnostic,) = batch.diagnostics
        assert diagnostic.code is DiagnosticCode.COVERAGE_GAP
        assert diagnostic.provider is Provider.CODEX
        assert diagnostic.source_ref == locator.stream_ref and batch.source_id == LIVE
        raw = native.files.contents[native.paths[LIVE]].splitlines()
        assert json.loads(raw[diagnostic.ordinal])["payload"]["type"] == "task_complete"
        assert journal._boundaries_settled(current._read, journal._scopes.view(batch))
        assert all(
            result.status == "replay" for result in journal.reserve_batch(current)
        )
        assert journal.as_of() == saved
        assert journal.cursor_for(LIVE, locator) == prior.progress


@pytest.mark.parametrize("mixed", [False, True], ids=["aggregate-overlap", "mixed"])
def test_journal_holds_native_claude_agent_overlap_and_mixed_diagnostics(
    journal_claude_policy, mixed
):
    from test_claude import rate_event
    from test_monitor_adapters import _restart_rows

    from aitm_usage.monitor_journal import RoutingJournal

    native = journal_claude_policy
    with native.native.registry.writer() as writer:
        native.approve(writer)
        native.append(native.request(3))
        journal = RoutingJournal(writer, ScopeState(writer))
        early = journal.prepare(native.source_id, native.locator())
        journal.reserve_batch(early)
        assert journal.cursor_for(native.source_id, native.locator()) is None
        # Preserve the verified earlier cursor as fixture setup.
        sequence = journal.as_of().sequence + 1
        with journal._store.transaction(write=True) as connection:
            journal._write_progress(connection, early._read, sequence)
        rows, _ = _restart_rows("nested", native.anchor)
        start = native.append(*rows[:2], rows[-1], *rows[2:-1])
        quota_at = None
        if mixed:
            invalid_quota = rate_event(native.anchor)
            invalid_quota["rate_limit_info"] = {}
            quota_at = native.append(invalid_quota, native.request(4))
        locator = native.locator()
        current = journal.prepare(native.source_id, locator)
        batch = current._read.batch
        assert batch.source_id == native.source_id
        assert all(
            item.provider is Provider.CLAUDE and item.source_ref == locator.stream_ref
            for item in batch.diagnostics
        )
        overlap = [
            item.ordinal
            for item in batch.diagnostics
            if item.code is DiagnosticCode.OVERLAP_UNVERIFIED
        ]
        assert start + 2 in overlap
        raw = [json.loads(line) for line in native._transcript_bytes().splitlines()]
        assert raw[start + 2]["toolUseResult"]["status"] == "completed"
        assert any(
            item.usage.availability is Availability.UNKNOWN
            for item in batch.observations
        )
        if mixed:
            assert any(
                item.code is DiagnosticCode.COVERAGE_GAP and item.ordinal == quota_at
                for item in batch.diagnostics
            )
            assert raw[quota_at]["type"] == "rate_limit_event"
            assert any(
                item.code is DiagnosticCode.UNRECONCILED_USAGE
                for item in batch.diagnostics
            )
        journal.reserve_batch(current)
        assert journal.cursor_for(native.source_id, locator) == early.progress


def test_v3_upgrade_preserves_native_journal_historical_views(tmp_path, monkeypatch):
    from aitm_usage._monitor_journal_store import _open
    from aitm_usage.monitor_journal import RoutingJournal

    native = NativeJournalFixture(tmp_path, monkeypatch)
    with native.registry.writer() as writer:
        journal = RoutingJournal(writer, ScopeState(writer))
        first = journal.prepare(LIVE, native.locator())
        journal.reserve_batch(first)
        early = journal.as_of()
        assert early.claims
        native.append(LIVE, native.turn(3))
        latest = journal.prepare(LIVE, native.locator())
        journal.reserve_batch(latest)
        current = journal.as_of()
        assert current.sequence > early.sequence
        assert journal.cursor_for(LIVE, native.locator()) == latest.progress
        rows = _prior_journal_rows(journal)
        database = writer.root / "routing-journal-v1" / "journal.sqlite3"
        # Use the real native data as a v3 fixture by removing the empty v4 table.
        with _open(database, write=True) as connection:
            connection.execute("BEGIN IMMEDIATE")
            assert (
                connection.execute("SELECT * FROM route_dispositions").fetchall() == []
            )
            connection.execute("DROP TABLE route_dispositions")
            connection.execute("PRAGMA user_version = 3")
            connection.execute("COMMIT")

        with _open(database, write=False) as connection:
            assert connection.execute("PRAGMA user_version").fetchone() == (3,)
            assert (
                connection.execute(
                    "SELECT name FROM sqlite_schema WHERE name = 'route_dispositions'"
                ).fetchone()
                is None
            )

    with native.registry.writer() as writer:
        journal = RoutingJournal(writer, ScopeState(writer))
        with journal._store.transaction() as connection:
            assert connection.execute("PRAGMA user_version").fetchone() == (4,)
        assert journal.as_of() == current
        assert journal.as_of(early.sequence) == early
        assert _prior_journal_rows(journal) == rows
        assert journal.cursor_for(LIVE, native.locator()) == latest.progress


@pytest.fixture
def journal_pair(native, tmp_path, monkeypatch, capsys):
    yield from _journal_pair(native, monkeypatch, tmp_path=tmp_path, capsys=capsys)


class _PairedClaimJournalRows(_ClaimJournalRows):
    """Expose committed ownership, settlement, and progress bytes to the journal."""

    def __init__(self, evidence):
        super().__init__(evidence)
        self.version = 4
        self.pairs = {}
        self.progress_by_commit = {}

    @contextmanager
    def transaction(self, *, write=False):
        before = (self.version, self.pairs.copy(), self.progress_by_commit.copy())
        try:
            with super().transaction(write=write):
                yield self
        except Exception:
            self.version, self.pairs, self.progress_by_commit = before
            raise
        if not write:
            assert (self.version, self.pairs, self.progress_by_commit) == before

    def _current_version(self, connection):
        assert connection is self
        return self.version

    def _enable_paired(self, connection):
        assert connection is self and self.version == 4
        self.version = 5

    def execute(self, sql, parameters=()):
        if sql == "SELECT * FROM route_dispositions":
            assert not parameters
            return SimpleNamespace(
                fetchall=lambda: [
                    (command, hold, sequence, payload)
                    for command, hold, sequence, _, payload in self.rows.values()
                ]
            )
        if sql in {
            "SELECT 1 FROM route_dispositions WHERE command IN (?,?,?,?)"
            " OR hold IN (?,?,?,?) LIMIT 1",
            "SELECT 1 FROM route_dispositions WHERE command IN (?,?)"
            " OR hold IN (?,?) LIMIT 1",
        }:
            count = len(parameters) // 2
            return _Rows(
                (1,)
                for command, hold, *_ in self.rows.values()
                if command in parameters[:count] or hold in parameters[count:]
            )
        if sql == "SELECT sequence FROM claims WHERE key = ?":
            (key,) = parameters
            claim = self.claims.get(key)
            return _Rows([(claim[-1],)] if claim is not None else [])
        if sql == "SELECT sequence FROM disputes WHERE key = ?":
            (key,) = parameters
            return SimpleNamespace(
                fetchall=lambda: [
                    (sequence,)
                    for (claim, *_), sequence in self.disputes.items()
                    if claim == key
                ]
            )
        if sql == "SELECT 1 FROM content_disputes WHERE key = ?":
            return _Rows()
        if sql == "SELECT payload,digest FROM claims WHERE key = ?":
            (key,) = parameters
            row = self.claims.get(key)
            return _Rows([(row[2], row[1])] if row is not None else [])
        if sql.startswith("INSERT INTO progress("):
            *key, data = parameters
            result = super().execute(sql, parameters)
            self.progress_by_commit[tuple(key)] = data
            return result
        if sql == (
            "SELECT cursor FROM progress"
            " WHERE (source,surface,stream,locator,incarnation,sequence) = (?,?,?,?,?,?)"
        ):
            cursor = self.progress_by_commit.get(parameters)
            return _Rows([(cursor,)] if cursor is not None else [])
        if sql == "SELECT count(*) FROM progress WHERE sequence = ?":
            (sequence,) = parameters
            return _Rows(
                [(sum(key[-1] == sequence for key in self.progress_by_commit),)]
            )
        if sql == "INSERT INTO paired_settlements VALUES (?,?)":
            sequence, data = parameters
            assert sequence in self.commits and sequence not in self.pairs
            self.pairs[sequence] = data
            return _Rows()
        if sql == (
            "SELECT s.sequence,s.payload,c.sequence FROM paired_settlements s"
            " LEFT JOIN commits c ON c.sequence=s.sequence"
            " WHERE s.sequence <= ? ORDER BY s.sequence"
        ):
            (limit,) = parameters
            return _Rows(
                (seq, data, seq if seq in self.commits else None)
                for seq, data in sorted(self.pairs.items())
                if seq <= limit
            )
        return super().execute(sql, parameters)


@pytest.fixture
def journal_pair_policy(monkeypatch):
    from test_ledger import _memory_ledger

    from aitm_usage import ledger as ledger_module
    from aitm_usage import monitor_journal, scopes

    native = _MemoryJournalTranscripts(monkeypatch, competing=True)
    journal = _PairedClaimJournalRows(native.evidence)
    monkeypatch.setattr(monitor_journal, "JournalStore", lambda _: journal)
    native.ledgers = {}
    for project in native.registry.view().projects:
        path = Path(project.state.path)
        ledger = _memory_ledger(
            ledger_module, project.project_id, project.project_id.bytes
        )
        native.ledgers[project.project_id] = replace(ledger, root=path)
        native.state_files.ensure(path)
        native.state_files.identities[project.state.path] = project.state

    def open_ledger(path, project):
        ledger = native.ledgers[project]
        assert path == ledger.root
        return ledger

    monkeypatch.setattr(Ledger, "open", open_ledger)
    monkeypatch.setattr(scopes, "_read_private", native.state_files.read)
    yield from _journal_pair(native, monkeypatch)


def _journal_pair(native, monkeypatch, *, tmp_path=None, capsys=None):
    from test_monitor_scope import (
        NativeScopeFixture,
        _append_completed_disposition,
        _issue,
        _queue_policy_disposition,
        _sealed_disposition,
    )

    from aitm_usage.monitor_journal import RoutingJournal
    from aitm_usage.monitor_scope import Disposition, Handoff
    from aitm_usage.sources.scan import checkout_anchor_reference

    memory = isinstance(native, _MemoryJournalTranscripts)

    class Carrier(NativeScopeFixture):
        def __init__(self, source_id, project, clock):
            self.source_id, self.project, self.clock = source_id, project, clock
            self.registry, self.evidence = native.registry, native.evidence
            self.anchors, self.ledgers = native.anchors, native.ledgers
            self.path = native.paths[source_id]
            self.total, self.turn = 8, 2
            self.creator_account = None

        def locator(self):
            return native.locator(self.source_id)

        def _transcript_bytes(self):
            if memory:
                return native.files.contents[self.path]
            return super()._transcript_bytes()

        def _replace_transcript(self, contents):
            if memory:
                native.files.contents[self.path] = contents
            else:
                super()._replace_transcript(contents)

        def _append_rows(self, rows):
            native.append(self.source_id, rows)

        def append(self, command_id=None, *, checkout=None, **kwargs):
            return super().append(command_id, checkout=self.project, **kwargs)

        def append_boundary(self, command_id, *, shared=False):
            def append_turn(name, *, command=None):
                self.turn += 1
                turn = UUID(int=0x200 + self.turn)
                when = AFTER + timedelta(seconds=self.turn)
                self.total += 4
                delta, total = usage(4, 4), usage(self.total, self.total)
                rows = begin(self.anchors[self.project], turn, time=when)
                if command is not None:
                    call = tool_call(self.ledgers[self.project])
                    call["timestamp"] = when.isoformat()
                    rows.append(call)
                rows += [
                    response(name, total, delta, time=when, turn=turn),
                    counter(total, delta, time=when),
                ]
                if command is not None:
                    output = tool_output(command)
                    output["timestamp"] = when.isoformat()
                    rows.append(output)
                self._append_rows([*rows, end(turn, time=when)])

            append_turn(f"boundary-tool-{command_id}", command=command_id)
            if shared and self.project == A:
                self.padding(1)
            ordinal = len(self._transcript_bytes().splitlines())
            append_turn(
                "paired-obligation" if shared else f"boundary-usage-{command_id}"
            )
            return ordinal

        def padding(self, count):
            when = AFTER + timedelta(seconds=self.turn)
            rows = [
                {
                    "type": "response_item",
                    "timestamp": when.isoformat(),
                    "payload": {"type": "reasoning", "summary": []},
                }
                for _ in range(count)
            ]
            self._append_rows(rows)

        def prepare(self, writer, journal):
            state = ScopeState(writer, clock=lambda: self.clock[0])
            auth = state.operator(self.project)
            mark_id, hold_id, self.command_id = (
                UUID(int=0x900 + 0x10 * self.source_id.int + i) for i in range(3)
            )
            mark = Mark(mark_id, _issue(self.project, 210), self.receipt_ref(mark_id))
            if self.project == B:
                self.turn = 5
                self.padding(1)
            state.authorize(mark, auth)
            ordinal = self.append_boundary(mark_id)
            batch = state.read_source(self.source_id, self.locator())
            assert (
                state.apply_mark(
                    mark,
                    state.verify_boundary(
                        mark, auth, batch, self.target(batch, mark_id, ordinal)
                    ),
                ).status
                == "applied"
            )

            handoff = Handoff(
                hold_id,
                self.project,
                _issue(B if self.project == A else A, 210),
                1,
                checkout_anchor_reference(self.evidence, self.anchors[self.project]),
                self.receipt_ref(hold_id),
            )
            state.authorize(handoff, auth)
            self.turn = 9
            ordinal = self.append_boundary(hold_id, shared=True)
            batch = state.read_source(self.source_id, self.locator())
            receipt = state.verify_boundary(
                handoff, auth, batch, self.target(batch, hold_id, ordinal)
            )
            prepared = journal.prepare(self.source_id, self.locator())
            candidate = next(
                item
                for item in prepared.candidates
                if item.observation.usage.boundary.ordinal == ordinal + 2
            )
            result = journal.reserve(candidate, prepared.progress)
            self.hold = state.hold(receipt, retain_route_target=True)
            self.state, self.auth = state, auth
            self.command = Disposition(
                self.command_id,
                self.project,
                self.hold.command_id,
                self.receipt_ref(self.command_id),
                True,
            )
            return result

        def complete(self, writer):
            if self.project == B:
                self.turn = 12
                self.padding(10)

            def append(carrier, command, request, stdout):
                return _append_completed_disposition(
                    carrier, command, request, stdout, project_id=self.project
                )

            grant_id = UUID(int=0xA00 + self.source_id.int)
            if memory:
                publication = _queue_policy_disposition(
                    self,
                    writer,
                    self.state,
                    self.command,
                    source_id=self.source_id,
                    grant_id=grant_id,
                    append=append,
                )
            else:
                with monkeypatch.context() as patch:
                    patch.setattr(
                        "test_monitor_scope._append_ordered_disposition", append
                    )
                    publication = _sealed_disposition(
                        self,
                        writer,
                        self.state,
                        self.command,
                        tmp_path,
                        patch,
                        capsys,
                        source_id=self.source_id,
                        grant_id=grant_id,
                    )
            _, self.reader, self.request, _, _, _, self.closed_turn, self.when = (
                publication
            )

        def prove(self):
            batch = self.state.read_source(
                self.source_id, self.locator(), qualify_completion=True
            )
            target = self.target(batch, self.command_id)
            return self.state.verify_settlement_side(
                self.command, self.auth, batch, target
            )

        def late_usage(self):
            self.total += 4
            total, delta = usage(self.total, self.total), usage(4, 4)
            self._append_rows(
                [
                    response(
                        "same-turn-after-close",
                        total,
                        delta,
                        time=self.when,
                        turn=self.closed_turn,
                    ),
                    counter(total, delta, time=self.when),
                ]
            )

    clock = [datetime(2026, 11, 10, tzinfo=UTC)]
    owner, rival = Carrier(LIVE, A, clock), Carrier(COPY, B, clock)
    with ExitStack() as leases:
        writer = leases.enter_context(native.registry.writer())

        def restart():
            leases.close()
            current = leases.enter_context(native.registry.writer())
            return RoutingJournal(current, ScopeState(current, clock=lambda: clock[0]))

        journal = RoutingJournal(writer, ScopeState(writer))
        for side in (owner, rival):
            prepared = journal.prepare(side.source_id, side.locator())
            journal.reserve_batch(prepared)
            assert (
                journal.cursor_for(side.source_id, side.locator()) == prepared.progress
            )
        first, dispute = owner.prepare(writer, journal), rival.prepare(writer, journal)
        assert first.status == "pending" and dispute.status == "disputed"
        assert first.key == dispute.key
        for side in (owner, rival):
            side.complete(writer)

        def scope_bytes():
            if memory:
                return native.state_files.files[writer.root]["scope-v1.json"]
            return (writer.root / "scope-v1.json").read_bytes()

        def recorded_rows():
            if not memory:
                return _prior_journal_rows(journal)
            store = journal._store
            return (
                store.commits.copy(),
                store.rows.copy(),
                store.claims.copy(),
                store.disputes.copy(),
                store.progress.copy(),
            )

        yield SimpleNamespace(
            journal=journal,
            writer=writer,
            registry=native.registry,
            owner=owner,
            rival=rival,
            key=first.key,
            first=first,
            dispute=dispute,
            clock=clock,
            restart=restart,
            scope_bytes=scope_bytes,
            recorded_rows=recorded_rows,
        )


def test_pair_settles_two_frontiers_and_preserves_first_ownership(journal_pair_policy):
    _assert_pair_commit(journal_pair_policy)


def _assert_pair_commit(case):
    journal = case.journal
    before = journal.as_of()
    owner, rival = case.owner.prove(), case.rival.prove()
    scope_bytes = case.scope_bytes()
    old = [
        journal.cursor_for(side.source_id, side.locator())
        for side in (case.owner, case.rival)
    ]
    with journal._store.transaction() as connection:
        assert connection.execute("PRAGMA user_version").fetchone() == (4,)
    change = journal.settle_disposition(case.key, owner, rival)
    assert change.sequence == before.sequence + 1
    assert journal.as_of(before.sequence) == before
    settled = journal.as_of()
    assert settled.settlements == (change,)
    assert settled.disputes == before.disputes
    assert all(claim in settled.claims for claim in before.claims)
    assert change.paired.owner.release.hold.project_id == A
    assert change.paired.rival.release.hold.project_id == B
    assert case.scope_bytes() == scope_bytes
    for carrier, previous, proof in zip(
        (case.owner, case.rival), old, (owner, rival), strict=True
    ):
        assert (
            journal.cursor_for(carrier.source_id, carrier.locator())
            == proof.progress.cursor
        )
        assert previous != proof.progress.cursor
        assert carrier.hold in carrier.state.view().holds
    with journal._store.transaction() as connection:
        assert connection.execute("PRAGMA user_version").fetchone() == (5,)
        assert connection.execute(
            "SELECT count(*) FROM progress WHERE sequence = ?", (change.sequence,)
        ).fetchone() == (2,)
    assert journal.settle_disposition(case.key, owner, rival) == change
    assert journal.as_of().sequence == change.sequence
    return change


@pytest.mark.parametrize("broken", ["owner", "rival"])
@pytest.mark.parametrize(
    "failure",
    ["late", "copy", "grant", "expired-hold", "changed-route", "disabled", "swap"],
)
def test_pair_refuses_one_bad_side_without_moving_either_frontier(
    request, monkeypatch, broken, failure
):
    index = int(broken == "rival")
    if failure in {"copy", "expired-hold", "changed-route"}:
        assert_pair_refuses_changed_authority(monkeypatch, index, failure)
        return
    if failure == "late":
        _assert_pair_refuses_late_same_turn_usage(monkeypatch, index)
        return

    case = request.getfixturevalue("journal_pair_policy")
    journal = case.journal
    good = [case.owner.prove(), case.rival.prove()]
    carriers = (case.owner, case.rival)
    source = carriers[index]
    prior = journal.as_of()
    original_rows = case.recorded_rows()
    if failure == "grant":
        source.reader.withdraw(source.request.grant_id)
    elif failure == "disabled":
        source.append()
        change = CaptureChange(source.project, source.source_id, False)
        frontier = case.writer.capture_frontier(change, source.locator())
        source.append()
        boundary = case.writer.verify_boundary(change, source.locator(), frontier)
        case.writer.set_permission(change, boundary)
    elif failure == "swap":
        good.reverse()
    scope_bytes = case.scope_bytes()
    if failure in {"grant", "disabled"}:
        monkeypatch.setattr(
            journal,
            "_build_settlement_change",
            Mock(
                side_effect=AssertionError(
                    "invalid authority reached settlement writes"
                )
            ),
        )
    reason = "Paired settlement first ownership changed" if failure == "swap" else None
    with pytest.raises(LedgerError, match=reason):
        journal.settle_disposition(case.key, *good)
    assert journal.as_of() == prior
    assert case.recorded_rows() == original_rows
    assert case.scope_bytes() == scope_bytes
    with journal._store.transaction() as connection:
        assert connection.execute("PRAGMA user_version").fetchone() == (4,)


def _assert_pair_refuses_late_same_turn_usage(monkeypatch, index):
    case = _issued_pair(monkeypatch)
    source = case.carriers[index]
    good = case.carriers[1 - index]
    delta, total = usage(4, 4), usage(source.total + 4, source.total + 4)
    session = source.fixture.session_id
    late = [
        response(
            "same-turn-after-close",
            total,
            delta,
            time=source.when,
            turn=source.turn,
            thread=session,
            root=session,
        ),
        counter(total, delta, time=source.when),
    ]
    case.contents[source.path] += _settlement_bytes(late)
    assert good.issuer.completion_witness(
        good.command, good.authority, good.batch, good.target
    )
    assert (
        source.issuer.completion_witness(
            source.command, source.authority, source.batch, source.target
        )
        is None
    )
    _assert_pair_refuses_before_write(
        monkeypatch, case, case.proofs, "current owned completion proof"
    )


def test_pair_rolls_back_staged_upgrade_claims_and_both_cursors(
    journal_pair, monkeypatch
):
    case = journal_pair
    journal = case.journal
    prior, rows = journal.as_of(), _prior_journal_rows(journal)
    owner, rival = case.owner.prove(), case.rival.prove()
    build = journal._build_settlement_change

    def append_after_stage(*args):
        result = build(*args)
        case.owner.late_usage()
        return result

    monkeypatch.setattr(journal, "_build_settlement_change", append_after_stage)
    with pytest.raises(LedgerError, match="Expected a current|Settlement requires"):
        journal.settle_disposition(case.key, owner, rival)
    assert journal.as_of() == prior
    assert _prior_journal_rows(journal) == rows
    with journal._store.transaction() as connection:
        assert connection.execute("PRAGMA user_version").fetchone() == (4,)


def test_committed_pair_survives_expired_grant_hold_and_late_same_turn_usage(
    journal_pair_policy, monkeypatch
):
    from aitm_usage.monitor_control import _scope_now
    from aitm_usage.scope_admission import WITNESS_LIFETIME

    case = journal_pair_policy
    journal = case.journal
    owner, rival = case.owner.prove(), case.rival.prove()
    change = journal.settle_disposition(case.key, owner, rival)
    later = _scope_now() + WITNESS_LIFETIME + timedelta(seconds=1)
    monkeypatch.setattr("aitm_usage.monitor_control._scope_now", lambda: later)
    with pytest.raises(LedgerError, match="Scope consumer is unavailable"):
        journal.settle_disposition(case.key, owner, rival)
    assert journal.as_of(change.sequence).settlements == (change,)
    case.clock[0] = case.owner.hold.expires_at
    assert len(case.owner.state.expire()) == 2
    with journal._store.transaction() as connection:
        releases, conflicts = journal._effective_releases(connection)
        batch = case.owner.state.read_source(case.owner.source_id, case.owner.locator())
        effective = case.owner.state._journal_view(batch, releases, conflicts)
        assert (
            next(
                hold
                for hold in effective.holds
                if hold.command_id == case.owner.hold.command_id
            ).state
            == "resolved"
        )
        assert all(hold.state == "gap" for hold in case.owner.state.view().holds)

    case.owner.late_usage()
    for reopening in (False, True):
        if reopening:
            journal = case.restart()
        cursor = journal.cursor_for(case.owner.source_id, case.owner.locator())
        assert cursor == owner.progress.cursor
        batch = journal._scopes.read_source(
            case.owner.source_id, case.owner.locator(), cursor=cursor
        )
        assert DiagnosticCode.COVERAGE_GAP in {item.code for item in batch.diagnostics}
        assert not batch.observations
        if batch.cursor is None:
            with pytest.raises(LedgerError, match="verified journal cursor"):
                journal.prepare(case.owner.source_id, case.owner.locator())
        else:
            prepared = journal.prepare(case.owner.source_id, case.owner.locator())
            assert journal.reserve_batch(prepared) == ()
        assert journal.cursor_for(case.owner.source_id, case.owner.locator()) == cursor
        assert journal.as_of().settlements == (change,)


@pytest.mark.parametrize(
    "conflict", ["legacy-resolution", "changed-hold", "changed-route", "v4-proposal"]
)
def test_committed_pair_conflict_stalls_affected_source_without_regressing_history(
    request, conflict, monkeypatch
):
    if conflict != "v4-proposal":
        assert_committed_release_conflict_is_local(monkeypatch, conflict)
        return

    from test_monitor_scope import _queue_policy_disposition

    from aitm_usage.monitor_journal import RoutingJournal
    from aitm_usage.monitor_scope import Disposition

    case = request.getfixturevalue("journal_pair_policy")
    journal, carrier = case.journal, case.owner
    owner, rival = carrier.prove(), case.rival.prove()
    change = journal.settle_disposition(case.key, owner, rival)
    history = journal.as_of(change.sequence)
    state = carrier.state._snapshot()
    command_id = UUID(int=0xA20)
    command = Disposition(
        command_id,
        A,
        carrier.hold.command_id,
        carrier.receipt_ref(command_id),
        True,
    )
    _, _, _, _, target, batch, followup, when = _queue_policy_disposition(
        carrier,
        case.writer,
        carrier.state,
        command,
        source_id=carrier.source_id,
        grant_id=UUID(int=0xA21),
    )
    terminal = carrier.state.verify_boundary(command, carrier.auth, batch, target)
    proposal = carrier.state.verify_route_disposition(command, terminal)
    RoutingJournal(case.writer, carrier.state).record_disposition(proposal)
    # Separate the v4 journal conflict from the scope proposal in this control.
    carrier.state._save(state)
    carrier.total += 4
    delta, total = usage(4, 4), usage(carrier.total, carrier.total)
    carrier._append_rows(
        [
            response(
                "complete-competing-next-turn",
                total,
                delta,
                time=when,
                turn=followup,
            ),
            counter(total, delta, time=when),
            end(followup, time=when),
        ],
    )
    with pytest.raises(LedgerError, match="Committed settlement conflicts"):
        journal.prepare(carrier.source_id, carrier.locator())
    assert (
        journal.cursor_for(carrier.source_id, carrier.locator())
        == owner.progress.cursor
    )
    assert journal.as_of(change.sequence) == history
    case.rival.append()
    assert journal.prepare(case.rival.source_id, case.rival.locator()).candidates


def test_corrupt_pair_payload_refuses_routing_without_moving_frontiers(
    journal_pair_policy,
):
    case = journal_pair_policy
    journal, carrier = case.journal, case.owner
    owner, rival = carrier.prove(), case.rival.prove()
    before = journal.as_of()
    change = journal.settle_disposition(case.key, owner, rival)
    journal._store.pairs[change.sequence] = b"{}"
    assert journal.as_of(before.sequence) == before
    with pytest.raises(LedgerError, match="Invalid stored paired settlement"):
        journal.as_of()
    carrier.append()
    with pytest.raises(LedgerError, match="Invalid stored paired settlement"):
        journal.prepare(carrier.source_id, carrier.locator())
    assert (
        journal.cursor_for(carrier.source_id, carrier.locator())
        == owner.progress.cursor
    )
    assert (
        journal.cursor_for(case.rival.source_id, case.rival.locator())
        == rival.progress.cursor
    )


@pytest.mark.parametrize("side", [0, 1], ids=["owner", "rival"])
@pytest.mark.parametrize("disproof", _COMPLETION_NATIVE_DISPROOFS)
def test_pair_preserves_frontiers_when_one_native_completion_is_invalid(
    request, monkeypatch, side, disproof
):
    if disproof not in _COMPLETION_FILE_CASES:
        assert_pair_refuses_changed_completion(monkeypatch, side, disproof)
        return
    if side == 1 and disproof in {"missing-baseline", "physical-tail"}:
        _assert_pair_refuses_changed_prefix(monkeypatch, side, disproof)
        return

    case = request.getfixturevalue("journal_pair_policy")
    carriers = (case.owner, case.rival)
    bad, other = carriers[side], carriers[1 - side]
    prior, rows = case.journal.as_of(), case.recorded_rows()
    proofs = tuple(carrier.prove() for carrier in carriers)
    _damage_completed_disposition(
        bad, disproof, bad.when, bad.closed_turn, other_project=other.project
    )
    good = other.prove()
    assert (
        good.hold == proofs[1 - side].hold
        and good.progress.cursor == proofs[1 - side].progress.cursor
    )
    if disproof == "missing-baseline":
        with pytest.raises(LedgerError, match="lost its enrolled physical prefix"):
            bad.state.read_source(bad.source_id, bad.locator(), qualify_completion=True)
    else:
        batch = bad.state.read_source(
            bad.source_id, bad.locator(), qualify_completion=True
        )
        targets = [
            target
            for target in batch.boundaries
            if target.boundary.receipt_ref == bad.command.receipt_ref
        ]
        assert all(
            bad.state.completion_witness(bad.command, bad.auth, batch, target) is None
            for target in targets
        )
    monkeypatch.setattr(
        case.journal,
        "_build_settlement_change",
        Mock(
            side_effect=AssertionError("invalid completion reached settlement writes")
        ),
    )
    with pytest.raises(LedgerError):
        case.journal.settle_disposition(case.key, *proofs)
    assert case.journal.as_of() == prior
    assert case.recorded_rows() == rows


def _assert_pair_refuses_changed_prefix(monkeypatch, side, disproof):
    from test_monitor_scope import _damage_completion_rows

    from aitm_usage.sources.scan import _capture_position, _CaptureDiscontinuity

    case = _issued_pair(monkeypatch)
    bad, good = case.carriers[side], case.carriers[1 - side]
    source = bad.batch._locator._source
    if disproof == "missing-baseline":
        _damage_completion_rows(
            bad.rows,
            disproof,
            bad.when,
            bad.turn,
            other_checkout=Path("/fixture/unused-checkout"),
            total=bad.total,
        )
        case.contents[bad.path] = _settlement_bytes(bad.rows)
        with pytest.raises(_CaptureDiscontinuity):
            fixed = bad.held_target.prefix
            _capture_position(source, fixed, fixed=fixed)
    else:
        case.contents[bad.path] += b'{"type":'
        current = _capture_position(source, None)
        assert current.partial_ordinal is not None
        assert current.cursor != bad.batch._native_cursor

    good_proof = good.issuer.verify_settlement_side(
        good.command, good.authority, good.batch, good.target
    )
    assert good_proof.hold == case.proofs[1 - side].hold
    assert good_proof.progress.cursor == case.proofs[1 - side].progress.cursor
    assert (
        bad.issuer.completion_witness(bad.command, bad.authority, bad.batch, bad.target)
        is None
    )
    _assert_pair_refuses_before_write(
        monkeypatch, case, case.proofs, "current owned completion proof"
    )


def test_pair_resumes_clean_next_turn_from_committed_prefix_after_restart(
    journal_pair_policy, monkeypatch
):
    from test_monitor_scope import _queue_policy_disposition

    from aitm_usage.monitor_journal import RoutingJournal
    from aitm_usage.monitor_scope import Disposition

    case = journal_pair_policy
    change = _assert_pair_commit(case)
    historical = case.journal.as_of(change.sequence)
    carriers = (case.owner, case.rival)
    committed = tuple(
        case.journal.cursor_for(carrier.source_id, carrier.locator())
        for carrier in carriers
    )
    journal = case.restart()
    assert journal is not case.journal
    assert journal._scopes is not case.journal._scopes
    with journal._store.transaction() as connection:
        assert connection.execute("PRAGMA user_version").fetchone() == (5,)
        assert connection.execute(
            "SELECT count(*) FROM progress WHERE sequence = ?", (change.sequence,)
        ).fetchone() == (2,)
    for carrier, cursor in zip(carriers, committed, strict=True):
        prior = journal.cursor_for(carrier.source_id, carrier.locator())
        assert prior == cursor
        carrier.append()
        prepared = journal.prepare(carrier.source_id, carrier.locator())
        (new,) = prepared.candidates
        assert new.observation.key != case.key
        (claim,) = journal.reserve_batch(prepared)
        assert claim.status == "pending" and claim.project_id == carrier.project
        assert (
            journal.cursor_for(carrier.source_id, carrier.locator())
            == prepared.progress
        )
        assert prepared.progress != prior
    assert journal.as_of(change.sequence) == historical
    assert journal.as_of().settlements == (change,)

    carrier = case.owner
    state = journal._scopes
    command_id = UUID(int=0xA20)
    command = Disposition(
        command_id,
        A,
        carrier.hold.command_id,
        carrier.receipt_ref(command_id),
        True,
    )
    _, _, _, _, target, batch, _, _ = _queue_policy_disposition(
        carrier,
        journal._writer,
        state,
        command,
        source_id=carrier.source_id,
        grant_id=UUID(int=0xA21),
    )
    terminal = state.verify_boundary(command, state.operator(A), batch, target)
    proof = state.verify_route_disposition(command, terminal)
    disposition_journal = RoutingJournal(journal._writer, state)
    with disposition_journal._store.transaction() as connection:
        rows = connection.execute("SELECT * FROM route_dispositions").fetchall()
    before_writes = len(disposition_journal._store.writes)
    _assert_disposition_final_recheck_rolls_back(
        monkeypatch, disposition_journal, state, proof
    )
    assert disposition_journal._store.writes[before_writes:] == [
        "INSERT OR IGNORE INTO commits VALUES (?)",
        "INSERT INTO route_dispositions VALUES (?, ?, ?, ?)",
    ]
    with disposition_journal._store.transaction() as connection:
        assert connection.execute("SELECT * FROM route_dispositions").fetchall() == rows


@pytest.mark.parametrize(
    "after_commit", (False, True), ids=("before-commit", "after-commit")
)
def test_paired_revocation_retains_only_committed_history(
    request, monkeypatch, legacy_monitor_qualification, after_commit
):
    from contextlib import contextmanager
    from types import MethodType

    from test_monitor_qualification import qualify

    case = request.getfixturevalue(
        "journal_pair" if after_commit else "journal_pair_policy"
    )
    monkeypatch.setattr(
        case.writer,
        "_require_live_source",
        MethodType(legacy_monitor_qualification, case.writer),
    )
    if after_commit:
        qualify(case.writer)
    owner, rival = case.owner.prove(), case.rival.prove()
    journal = case.journal
    before = journal.as_of()

    def cursor(proof):
        return journal.cursor_for(proof._batch.source_id, proof._batch._locator)

    previous_cursors = tuple(map(cursor, (owner, rival)))
    transaction = journal._store.transaction
    build = journal._build_settlement_change

    @contextmanager
    def revoke_after_commit(*, write=False):
        with transaction(write=write) as connection:
            yield connection
        if write:
            case.writer._live_profile = None

    def revoke_before_commit(*arguments):
        result = build(*arguments)
        assert result[1]
        case.writer._live_profile = None
        return result

    if after_commit:
        monkeypatch.setattr(journal._store, "transaction", revoke_after_commit)
    else:
        monkeypatch.setattr(journal, "_build_settlement_change", revoke_before_commit)
    with pytest.raises(LedgerError, match="qualification"):
        journal.settle_disposition(case.key, owner, rival)

    after = journal.as_of()
    if after_commit:
        assert len(after.settlements) == 1
        assert after.settlements[0].sequence == before.sequence + 1
        assert all(claim in after.claims for claim in before.claims)
        assert tuple(map(cursor, (owner, rival))) == (
            owner.progress.cursor,
            rival.progress.cursor,
        )
    else:
        assert after == before
        assert tuple(map(cursor, (owner, rival))) == previous_cursors
    with pytest.raises(LedgerError, match="qualification"):
        journal.settle_disposition(case.key, owner, rival)
    assert journal.as_of() == after


def test_coverage_upgrade_preserves_a_real_paired_settlement(
    journal_pair, monkeypatch, legacy_monitor_qualification
):
    from types import MethodType

    case = journal_pair
    journal = case.journal
    prior = journal.settle_disposition(case.key, case.owner.prove(), case.rival.prove())
    before = journal.as_of()
    with journal._store.transaction() as connection:
        assert journal._store._current_version(connection) == 5
    assert journal.coverage_changes(0) == ()

    monkeypatch.setattr(
        case.writer,
        "_require_live_source",
        MethodType(legacy_monitor_qualification, case.writer),
    )
    locator = case.owner.locator()
    cursor = journal.cursor_for(case.owner.source_id, locator)
    with pytest.raises(LedgerError, match="qualification"):
        journal.prepare(case.owner.source_id, locator)
    (covered,) = journal.coverage_changes(before.sequence)
    assert covered.sequence == before.sequence + 1
    with journal._store.transaction() as connection:
        assert journal._store._current_version(connection) == 6
    assert journal.as_of(before.sequence) == before
    assert journal.as_of().settlements == (prior,)
    assert journal.as_of().claims == before.claims
    assert journal.cursor_for(case.owner.source_id, locator) == cursor


def test_paired_settlement_can_follow_a_coverage_first_v6_upgrade(
    journal_pair, monkeypatch, legacy_monitor_qualification
):
    from types import MethodType

    from test_monitor_qualification import qualify

    case = journal_pair
    journal = case.journal
    with journal._store.transaction() as connection:
        assert journal._store._current_version(connection) == 4
    monkeypatch.setattr(
        case.writer,
        "_require_live_source",
        MethodType(legacy_monitor_qualification, case.writer),
    )
    with pytest.raises(LedgerError, match="qualification"):
        journal.prepare(case.owner.source_id, case.owner.locator())
    (event,) = journal.coverage_changes(0)
    with journal._store.transaction() as connection:
        assert journal._store._current_version(connection) == 6

    qualify(case.writer)
    settlement = journal.settle_disposition(
        case.key, case.owner.prove(), case.rival.prove()
    )
    assert settlement.sequence == event.sequence + 1
    assert journal.as_of().settlements == (settlement,)
    assert journal.as_of(event.sequence).settlements == ()
    assert journal.coverage_changes(0) == (event,)
    with journal._store.transaction() as connection:
        assert journal._store._current_version(connection) == 6


class _DisputePublicationRows(_ClaimJournalRows):
    """Expose canonical ownership rows and their original claim to publication."""

    def __init__(self, evidence):
        super().__init__(evidence)
        self.version = 4

    @contextmanager
    def transaction(self, *, write=False):
        with super().transaction(write=write) as connection:
            self._current_version(connection)
            yield connection
            self._current_version(connection)

    def _current_version(self, connection):
        assert connection is self
        return self.version

    def _enable_delivery(self, connection):
        assert connection is self and self.version == 6
        self.version = 7

    def execute(self, sql, parameters=()):
        from aitm_usage.monitor_journal import (
            _CONTENT_DISPUTE_ROWS,
            _OWNERSHIP_DISPUTE_ROWS,
        )

        if sql.startswith(
            (
                _CONTENT_DISPUTE_ROWS,
                "SELECT s.sequence,s.payload,c.sequence FROM paired_settlements",
            )
        ):
            return _Rows()
        order = " ORDER BY d.sequence,d.key,d.contender,d.digest,d.evidence"
        rows = []
        if sql == _OWNERSHIP_DISPUTE_ROWS + " WHERE d.sequence > ?" + order:
            (after,) = parameters
            selected = (
                (key, contender, digest, evidence, sequence)
                for (
                    key,
                    contender,
                    digest,
                    evidence,
                ), sequence in self.disputes.items()
                if sequence > after
            )
        elif sql == _OWNERSHIP_DISPUTE_ROWS + " WHERE d.sequence=? AND d.key=?" + order:
            selected = (
                (key, contender, digest, evidence, sequence)
                for (
                    key,
                    contender,
                    digest,
                    evidence,
                ), sequence in self.disputes.items()
                if (sequence, key) == parameters
            )
        else:
            return super().execute(sql, parameters)
        for key, contender, digest, evidence, sequence in sorted(
            selected, key=lambda row: (row[-1], *row[:-1])
        ):
            project, claim_digest, raw, _ = self.claims[key]
            rows.append(
                (key, contender, project, digest, evidence, sequence, raw, claim_digest)
            )
        return _Rows(rows)


def test_journal_only_candidate_verifies_distinct_disputes_at_one_sequence(monkeypatch):
    from test_monitor_journal_store import _journal_metadata

    from aitm_usage import monitor_journal
    from aitm_usage._monitor_journal_store import _DELIVERY_SCHEMA_VERSION, JournalStore
    from aitm_usage.monitor_journal import ClaimEvidence, RoutingJournal
    from aitm_usage.types import _decode

    native = _MemoryJournalTranscripts(monkeypatch, competing=True)
    store = _DisputePublicationRows(native.evidence)
    monkeypatch.setattr(monitor_journal, "JournalStore", lambda _: store)

    for number in (3, 4):
        native.append(LIVE, native.turn(number))
        native.append(COPY, native.turn(number, checkout=B))
    with native.registry.writer() as writer:
        journal = RoutingJournal(writer, ScopeState(writer))
        owner = journal.prepare(LIVE, native.locator())
        journal.reserve_batch(owner)
        contender = journal.prepare(COPY, native.locator(COPY))
        assert [d.status for d in journal.reserve_batch(contender)].count(
            "disputed"
        ) == 2
        before = journal.as_of()
        first, second = journal.dispute_changes(0)
        assert first.sequence == second.sequence
        assert (first.dispute.record, second.dispute.record) == before.disputes
        one = journal.publication_candidate(first)
        two = journal.publication_candidate(second)
        assert one.basis == two.basis == "ownership"
        assert one.identity != two.identity
        assert journal.publication_candidate(first) == one
        assert journal.as_of() == before
        owner = writer.view().projects[0]
        ledger = Ledger.open(Path(owner.state.path), A)
        for false in (
            replace(first.dispute, row_digest="0" * 64),
            replace(first.dispute, identity=two.identity),
            replace(
                first.dispute,
                identity=ledger.pseudonymize("foreign-journal-proof", "candidate"),
            ),
            replace(first.dispute, record=second.dispute.record),
        ):
            for _ in range(2):
                with pytest.raises(LedgerError):
                    journal.publication_candidate(replace(first, dispute=false))
        key = first.dispute.record.key.value
        (identity,) = (row for row in store.disputes if row[0] == key)
        raw = identity[-1]
        noncanonical = raw + b" "
        assert _decode(noncanonical, ClaimEvidence) == first.dispute.record.evidence
        altered = (*identity[:-1], noncanonical)
        store.disputes[altered] = store.disputes.pop(identity)
        with pytest.raises(LedgerError, match="Verified journal-only publication"):
            journal.publication_candidate(first)
        with pytest.raises(LedgerError, match="Verified journal-only publication"):
            journal.dispute_changes(0)
        assert journal.publication_candidate(second) == two

        previous_commit = first.sequence - 1
        assert previous_commit in store.commits
        del store.disputes[altered]
        store.disputes[identity] = previous_commit
        moved, unchanged = journal.dispute_changes(0)
        assert moved.sequence == previous_commit and unchanged == second
        assert journal.publication_candidate(moved).identity != one.identity
        with pytest.raises(LedgerError, match="Verified journal-only publication"):
            journal.publication_candidate(first)

        # Observe supported schema transitions while keeping the encoded rows fixed.
        store.version = 6
        journal.enable_delivery(journal.as_of().sequence)
        assert journal.dispute_changes(0) == (moved, second)
        assert journal.publication_candidate(second) == two
        schema = _journal_metadata(monkeypatch, _DELIVERY_SCHEMA_VERSION + 1)
        schema_owner = SimpleNamespace(_key_id="fixture-key")
        monkeypatch.setattr(
            store,
            "_current_version",
            lambda _: JournalStore._current_version(schema_owner, schema),
        )
        for read in (
            lambda: journal.dispute_changes(0),
            lambda: journal.publication_candidate(second),
        ):
            with pytest.raises(LedgerError, match="Unsupported routing journal schema"):
                read()
        assert schema.execute("PRAGMA user_version").fetchone() == (
            _DELIVERY_SCHEMA_VERSION + 1,
        )


def test_journal_only_candidates_refuse_pre_content_dispute_schema(
    journal_transcript_policy, monkeypatch
):
    from test_monitor_journal_store import _journal_metadata

    from aitm_usage._monitor_journal_store import JournalStore
    from aitm_usage.monitor_journal import (
        _OWNERSHIP_DISPUTE_ROWS,
        ClaimEvidence,
        JournalChange,
        RoutingJournal,
    )
    from aitm_usage.types import _encode

    native = journal_transcript_policy
    with native.registry.writer() as writer:
        journal = RoutingJournal(writer, ScopeState(writer))
        journal.reserve_batch(journal.prepare(LIVE, native.locator()))
        (claim,) = journal.as_of().claims
        rows = journal._store
        key = claim.key.value
        project, digest, original, _ = rows.claims[key]
        sequence = claim.sequence + 1
        rows.commits.add(sequence)
        dispute = (
            key,
            str(B),
            project,
            digest,
            _encode(claim.evidence, ClaimEvidence).encode(),
            sequence,
            original,
            digest,
        )
        read_rows = rows.execute
        version = rows._current_version(rows)

        def execute(query, values=()):
            if query.startswith(_OWNERSHIP_DISPUTE_ROWS):
                assert version >= 3, "unsupported schema reached dispute rows"
                return _Rows([dispute])
            return read_rows(query, values)

        monkeypatch.setattr(rows, "execute", execute)
        monkeypatch.setattr(rows, "_current_version", lambda _: version)
        (change,) = journal.dispute_changes(0)
        assert journal.publication_candidate(change).basis == "ownership"
        version = 2
        schema_reader = _journal_metadata(monkeypatch, version)
        schema_owner = SimpleNamespace(_key_id="fixture-key")
        monkeypatch.setattr(
            rows,
            "_current_version",
            lambda _: JournalStore._current_version(schema_owner, schema_reader),
        )
        for read in (
            lambda: journal.dispute_changes(0),
            lambda: journal.publication_candidate(change),
        ):
            with pytest.raises(LedgerError, match="Verified journal-only publication"):
                read()
        assert rows.commits == {claim.sequence, sequence}
        for field in ("coverage", "paired", "disposition"):
            with pytest.raises(ValueError):
                JournalChange(
                    change.sequence, dispute=change.dispute, **{field: object()}
                )

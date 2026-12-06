"""Verify journal custody, durable rows, and settlement with in-memory stores."""

from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock
from uuid import UUID

import pytest
from delivery_policy_cases import delivery_destination, delivery_journal_rows
from journal_disposition_cases import _Rows
from test_monitor_delivery import _journal, _reserve
from test_monitor_journal import LIVE, A, B
from test_monitor_journal import (
    journal_disposition_policy as journal_disposition_policy,
)
from test_monitor_journal import journal_pair_policy as journal_pair_policy
from test_monitor_journal import journal_transcript_policy as journal_transcript_policy

from aitm_usage import monitor_journal as policy
from aitm_usage.ledger import Ledger, LedgerError
from aitm_usage.monitor_registry import RegistryView, _project
from aitm_usage.monitor_scope import ScopeState
from aitm_usage.monitor_writer import ProjectDelivery
from aitm_usage.types import _encode

pytestmark = pytest.mark.usefixtures("legacy_monitor_qualification")


@pytest.fixture
def delivery_case(journal_transcript_policy, monkeypatch):
    native = journal_transcript_policy
    rows = delivery_journal_rows(monkeypatch, native.registry)
    with native.registry.writer() as writer:
        journal = _journal(writer)
        (reserved,) = _reserve(native, journal)
        rows.delivery_enabled = True
        ticket = journal.reserve_delivery(reserved.key, 1)
        project = _project(writer.view(), A)
        ledger = Ledger.open(Path(project.state.path), A)
        destination, _ = delivery_destination(monkeypatch, journal, ledger)
        delivery = ProjectDelivery.attach(journal, destination)
        receipt = delivery.commit(ticket)
        yield SimpleNamespace(
            journal=journal,
            rows=rows,
            ticket=ticket,
            receipt=receipt,
            delivery=delivery,
            key=reserved.key,
            destination=destination,
        )


@pytest.mark.parametrize("failure", ["schema", "invalid-revision", "wrong-owner"])
def test_destination_reservation_rejects_unqualified_claim_state(
    delivery_case, failure
):
    case = delivery_case
    revision = 1
    if failure == "schema":
        case.rows.delivery_enabled = False
    elif failure == "invalid-revision":
        revision = True
    elif failure == "wrong-owner":
        owner, *retained = case.rows.claims[case.key.value]
        assert owner == str(A)
        case.rows.claims[case.key.value] = (B.hex, *retained)
    before = (case.rows.commits.copy(), case.rows.claims.copy())
    with pytest.raises(policy._DeliveryRefused, match="unavailable|identity changed"):
        case.journal.reserve_delivery(case.key, revision)
    assert (case.rows.commits, case.rows.claims) == before


@pytest.mark.parametrize(
    "failure",
    ["wrong-coordinator", "invalid-proof", "readback", "changed-ack", "changed-claim"],
)
def test_acknowledgment_rejects_unverified_identity_without_advancing_commit(
    delivery_case, monkeypatch, failure
):
    case = delivery_case
    delivery, ticket, receipt = case.delivery, case.ticket, case.receipt
    if failure == "wrong-coordinator":
        delivery = object()
    elif failure == "invalid-proof":
        ticket = object()
    elif failure == "readback":
        monkeypatch.setattr(ProjectDelivery, "_readback", Mock(return_value=None))
    elif failure == "changed-ack":
        ack = case.journal.ack(delivery, ticket, receipt)
        altered = replace(ack, receipt=replace(receipt, sequence=receipt.sequence + 1))
        monkeypatch.setattr(case.journal, "_acknowledged", Mock(return_value=altered))
    elif failure == "changed-claim":
        monkeypatch.setattr(case.journal, "_delivery_claim", Mock(return_value=None))

    before = (case.rows.commits.copy(), case.rows.acks.copy())
    with pytest.raises(
        policy._DeliveryRefused, match="Verified destination acknowledgment"
    ):
        case.journal.ack(delivery, ticket, receipt)
    assert (case.rows.commits, case.rows.acks) == before


@pytest.mark.parametrize("failure", ["duplicate", "seal", "commit", "sequence"])
def test_delivery_replay_preserves_durable_ack_on_inconsistent_readback(
    delivery_case, monkeypatch, failure
):
    case = delivery_case
    ack = case.journal.ack(case.delivery, case.ticket, case.receipt)
    ((identity, persisted),) = case.rows.acks.items()
    baseline = case.rows.acks.copy()
    execute = case.rows.execute

    def query(sql, params=()):
        if (
            sql
            == policy._DELIVERY_ACK_ROWS
            + " WHERE (a.project,a.claim_key,a.revision)=(?,?,?)"
        ):
            assert params == identity
            if failure == "duplicate":
                return SimpleNamespace(fetchall=lambda: [persisted, persisted])
            if failure == "seal":
                row = (*persisted[:7], "bad-seal", *persisted[8:])
                return SimpleNamespace(fetchall=lambda: [row])
            if failure == "commit":
                return SimpleNamespace(fetchall=lambda: [(*persisted[:-1], None)])
        return execute(sql, params)

    monkeypatch.setattr(case.rows, "execute", query)
    if failure == "sequence":
        expected = replace(
            ack,
            receipt=replace(ack.receipt, claim_sequence=ack.receipt.claim_sequence + 1),
        )
        monkeypatch.setattr(case.journal, "_acknowledged", Mock(return_value=expected))
        monkeypatch.setattr(
            policy,
            "LEDGER_SQLITE",
            SimpleNamespace(schema_version=lambda _: policy._DELIVERY_SCHEMA_VERSION),
        )
        with pytest.raises(policy._DeliveryRefused, match="sequence changed"):
            case.journal._delivery_capacity(case.rows, A)
    else:
        with pytest.raises(
            policy._DeliveryRefused, match="Verified destination acknowledgment"
        ):
            case.journal.ack(case.delivery, case.ticket, case.receipt)
    assert case.rows.acks == baseline


@pytest.mark.parametrize(
    "condition",
    ["source-changed", "cursor-changed", "concurrent-cursor", "registry-changed"],
)
def test_prepare_preserves_prior_on_read_identity_or_snapshot_drift(
    journal_transcript_policy, monkeypatch, condition
):
    native = journal_transcript_policy
    with native.registry.writer() as writer:
        journal = policy.RoutingJournal(writer, ScopeState(writer))
        locator = native.locator()
        batch = journal._scopes.read_source(LIVE, locator)
        if condition == "source-changed":
            batch = replace(batch, source_id=UUID(int=93))
        elif condition in ("cursor-changed", "concurrent-cursor"):
            cursor = batch.cursor
            if condition == "cursor-changed":
                checkpoint = cursor.checkpoint
                position = replace(
                    checkpoint.cursor,
                    locator_ref=native.evidence.pseudonymize("locator", "foreign"),
                )
                batch = replace(
                    batch,
                    cursor=replace(
                        cursor, checkpoint=replace(checkpoint, cursor=position)
                    ),
                )
            else:
                monkeypatch.setattr(
                    journal, "_cursor", Mock(side_effect=[None, cursor])
                )
        elif condition == "registry-changed":
            observed = SimpleNamespace(_registry=RegistryView())
            monkeypatch.setattr(
                journal._scopes, "_journal_view", Mock(return_value=observed)
            )

        monkeypatch.setattr(journal._scopes, "read_source", Mock(return_value=batch))
        before = journal.as_of()
        with pytest.raises(
            LedgerError, match="cursor identity|cursor changed|registry changed"
        ):
            journal.prepare(LIVE, locator)
        assert journal.as_of() == before


def test_journal_capacity_and_custody_reject_wrong_constructor_inputs(
    journal_transcript_policy, monkeypatch
):
    native = journal_transcript_policy
    with native.registry.writer() as writer:
        open_store = Mock()
        monkeypatch.setattr(policy, "JournalStore", open_store)
        with pytest.raises(ValueError, match="positive destination capacity"):
            policy.RoutingJournal(writer, ScopeState(writer), pending_per_project=False)
        with pytest.raises(LedgerError, match="same coordinator"):
            policy.RoutingJournal(writer, SimpleNamespace(registry=object()))
        open_store.assert_not_called()


def test_cursor_and_historical_reads_require_committed_same_stream_frontier(
    journal_transcript_policy, monkeypatch
):
    native = journal_transcript_policy
    with native.registry.writer() as writer:
        journal = policy.RoutingJournal(writer, ScopeState(writer))
        locator = native.locator()
        prepared = journal.prepare(LIVE, locator)
        stream = policy._stream(LIVE, locator)
        cursor = prepared.progress
        checkpoint = cursor.checkpoint
        foreign = native.evidence.pseudonymize("fixture-cursor", "other")
        changed = replace(
            cursor,
            checkpoint=replace(
                checkpoint, cursor=replace(checkpoint.cursor, source_ref=foreign)
            ),
        )
        conn = SimpleNamespace(
            execute=Mock(
                return_value=_Rows([(_encode(changed, type(changed)).encode(),)])
            )
        )
        with pytest.raises(LedgerError, match="changed its native stream"):
            journal._cursor(conn, stream)
        with pytest.raises(
            ValueError, match="Journal coverage sequence is unavailable"
        ):
            journal.coverage_changes(-1)
        with pytest.raises(
            LedgerError, match="journal-only publication is unavailable"
        ):
            journal.dispute_changes(-1)
        with monkeypatch.context() as patch:
            patch.setattr(journal._store, "_current_version", Mock(return_value=0))
            with pytest.raises(
                LedgerError, match="journal-only publication is unavailable"
            ):
                journal.dispute_changes(0)
        with pytest.raises(ValueError, match="Journal sequence is unavailable"):
            journal.as_of(True)
        with pytest.raises(LedgerError, match="batch was not issued"):
            journal.reserve_batch(replace(prepared))


def test_ownership_dispute_read_refuses_missing_or_noncanonical_first_claim(
    delivery_case,
):
    case = delivery_case
    evidence = case.rows.evidence
    project, digest, raw, sequence = case.rows.claims[case.key.value]
    with pytest.raises(LedgerError, match="missing its first claim"):
        policy._dispute_original((project, None, digest), evidence)
    with pytest.raises(ValueError, match="Noncanonical original project"):
        policy._dispute_original((UUID(project).hex, raw, digest), evidence)
    first = policy._stored_claim(raw, digest)
    captured = _encode(first.evidence, policy.ClaimEvidence).encode()
    with pytest.raises(ValueError, match="Noncanonical stored ownership dispute"):
        policy._verified_ownership_change(
            (
                case.key.value,
                B.hex,
                project,
                digest,
                captured,
                sequence + 1,
                raw,
                digest,
            ),
            evidence,
        )
    with pytest.raises(ValueError, match="nonempty native span"):
        replace(first.evidence, end=first.evidence.start)
    with pytest.raises(ValueError, match="successor journal revision"):
        policy._RevisionPayload(first.material.usage, 1, case.key, case.key, case.key)
    with pytest.raises(ValueError, match="routing journal dispute"):
        policy._JournalDispute(first, case.key, A, digest)
    with pytest.raises(ValueError, match="distinct journal change"):
        policy.JournalChange(1, paired=object(), coverage=object())


def test_native_claim_refuses_unrouted_usage_and_holds_successor_without_genesis(
    journal_transcript_policy,
):
    native = journal_transcript_policy
    with native.registry.writer() as writer:
        journal = policy.RoutingJournal(writer, ScopeState(writer))
        (candidate,) = journal.prepare(LIVE, native.locator()).candidates
        missing = replace(candidate, route=replace(candidate.route, project_id=None))
        invalid = replace(
            candidate, observation=replace(candidate.observation, usage=object())
        )
        successor = replace(
            candidate, observation=replace(candidate.observation, revision=2)
        )
        with journal._store.transaction() as connection:
            with pytest.raises(LedgerError, match="no verified project"):
                journal._claim(connection, missing, None, writer.view(), 1)
            for altered in (invalid, successor):
                result = journal._claim(connection, altered, None, writer.view(), 1)
                assert result.status is policy.ClaimStatus.HELD
        assert not journal.as_of().claims


def test_route_disposition_cannot_change_hold_between_verification_and_commit(
    journal_disposition_policy, monkeypatch
):
    _, journal, rows, proof = journal_disposition_policy
    original = journal._scopes.require_route_disposition(proof)
    different = replace(original, hold_id=UUID(int=92))
    for records, message in (
        ([different], "changed its hold"),
        ([original, different], "changed before commit"),
    ):
        with monkeypatch.context() as patch:
            patch.setattr(
                journal._scopes, "require_route_disposition", Mock(side_effect=records)
            )
            with pytest.raises(LedgerError, match=message):
                journal.record_disposition(proof)
        assert rows.rows == {} and rows.commits == set()


@pytest.fixture
def issued_pair(journal_pair_policy):
    case = journal_pair_policy
    return case, case.owner.prove(), case.rival.prove()


@pytest.mark.parametrize(
    "condition", ["wrong-side", "transactional-readback", "committed-readback"]
)
def test_paired_settlement_verifies_independent_sides_and_both_readbacks(
    issued_pair, monkeypatch, condition
):
    case, owner, rival = issued_pair
    journal = case.journal
    before = journal.as_of()
    original_rows = case.recorded_rows()
    if condition == "wrong-side":
        rival = owner
    else:
        original = journal._settlements
        seen = 0

        def read(connection, sequence):
            nonlocal seen
            stored = original(connection, sequence)
            if not stored:
                return stored
            seen += 1
            hidden = seen == (1 if condition == "transactional-readback" else 2)
            return (policy.JournalChange(sequence),) if hidden else stored

        monkeypatch.setattr(journal, "_settlements", read)
    message = {
        "wrong-side": "independent settlement proofs",
        "transactional-readback": "failed transactional readback",
        "committed-readback": "failed committed readback",
    }[condition]
    with pytest.raises(LedgerError, match=message):
        journal.settle_disposition(case.key, owner, rival)
    if condition != "committed-readback":
        assert case.recorded_rows() == original_rows
        assert journal.as_of() == before
    else:
        assert journal.as_of().sequence == before.sequence + 1


@pytest.mark.parametrize(
    "condition",
    ["missing-commit", "repeated-pair", "missing-progress", "missing-dispute"],
)
def test_settlement_history_requires_exact_commit_progress_and_unique_claim_custody(
    issued_pair, monkeypatch, condition
):
    case, owner, rival = issued_pair
    journal = case.journal
    settled = journal.settle_disposition(case.key, owner, rival)
    rows = journal._store
    original = rows.execute

    def query(sql, params=()):
        selected = original(sql, params)
        if sql.startswith(
            "SELECT s.sequence,s.payload,c.sequence FROM paired_settlements s"
        ):
            (row,) = selected
            if condition == "missing-commit":
                return _Rows([(*row[:2], None)])
            if condition == "repeated-pair":
                return _Rows([row, row])
        if condition == "missing-progress" and "AND (source" in sql:
            return _Rows()
        if condition == "missing-progress" and sql.startswith(
            "SELECT cursor FROM progress WHERE (source,surface,stream,locator,incarnation,sequence)"
        ):
            return _Rows()
        if condition == "missing-dispute" and sql.startswith(
            "SELECT sequence FROM disputes WHERE (key,contender"
        ):
            return _Rows()
        return selected

    monkeypatch.setattr(rows, "execute", query)
    with pytest.raises(
        LedgerError, match="Invalid stored paired settlement|ownership dispute changed"
    ):
        journal.as_of(settled.sequence)


@pytest.mark.parametrize(
    "condition", ["missing-terminal", "missing-obligation", "wrong-route"]
)
def test_settlement_side_requires_one_exact_routed_native_obligation(
    issued_pair, monkeypatch, condition
):
    case, owner, _ = issued_pair
    journal = case.journal
    if condition == "missing-terminal":
        owner = replace(owner, _terminal=replace(owner._terminal, project_context=None))
    elif condition == "missing-obligation":
        _, view = journal._settled_side(
            case.key, owner, (), frozenset(), case.first.sequence
        )
        monkeypatch.setattr(owner._issuer, "_journal_view", Mock(return_value=view))
        owner = replace(owner, progress=replace(owner.progress, proofs=()))
    else:
        monkeypatch.setattr(
            policy, "resolve_route", Mock(return_value=SimpleNamespace(status=None))
        )
    with pytest.raises(
        LedgerError, match="owned terminal|native obligation|not exactly routed"
    ):
        journal._settled_side(case.key, owner, (), frozenset(), case.first.sequence)


@pytest.mark.parametrize(
    "condition",
    [
        "historical-proposal",
        "no-dispute",
        "overlapping-history",
        "changed-committed-evidence",
    ],
)
def test_build_settlement_refuses_unproven_or_conflicting_pair_history(
    issued_pair, monkeypatch, condition
):
    case, owner, rival = issued_pair
    journal = case.journal
    key = case.key
    if condition == "historical-proposal":
        rival = replace(rival, command=owner.command)
    elif condition == "no-dispute":
        journal._store.disputes.clear()
    else:
        change = journal.settle_disposition(key, owner, rival)
        if condition == "overlapping-history":
            key = journal._store.evidence.pseudonymize("new", "other-key")
        else:
            original = journal._settled_side

            def read(*args):
                result, view = original(*args)
                if args[1] is owner:
                    result = replace(result, request_digest="f" * 64)
                return result, view

            monkeypatch.setattr(journal, "_settled_side", read)
        assert journal.as_of().settlements == (change,)
    before = case.recorded_rows()
    with journal._store.transaction() as connection:
        with pytest.raises(
            LedgerError,
            match="historical proposal|exactly one ownership|committed history|retry changed",
        ):
            journal._build_settlement_change(connection, key, owner, rival)
    assert case.recorded_rows() == before


@pytest.mark.parametrize(
    "condition",
    [
        "nonadvancing",
        "other-hold",
        "other-receipt",
        "preexisting-only",
        "overlap",
        "different-claim",
        "unrouted-extra",
        "excluded-extra",
        "pending-extra",
        "conflicted-extra",
        "replay-changed",
    ],
)
def test_settlement_progress_advances_only_after_every_native_obligation_is_accounted(
    issued_pair, monkeypatch, condition
):
    case, owner, _ = issued_pair
    journal = case.journal
    same = case.key
    settled, view = journal._settled_side(
        same, owner, (), frozenset(), case.first.sequence
    )
    retained = journal.cursor_for(case.owner.source_id, case.owner.locator())
    ordinal = retained.checkpoint.provider.ordinal
    if condition == "nonadvancing":
        monkeypatch.setattr(journal, "_cursor", Mock(return_value=settled.cursor))
    elif condition == "other-hold":
        view = replace(view, holds=(owner.hold,))
    elif condition == "other-receipt":
        monkeypatch.setattr(journal, "_boundaries_settled", Mock(return_value=False))
    elif condition == "different-claim":
        settled = replace(settled, claim=replace(settled.claim, capture_generation=8))
    elif condition in ("preexisting-only", "overlap"):
        proof = owner.progress.proofs[0]
        adjusted = replace(
            proof,
            position=replace(proof.position, ordinal=ordinal),
            end=ordinal + (1 if condition == "preexisting-only" else 2),
        )
        owner = replace(owner, progress=replace(owner.progress, proofs=(adjusted,)))
    else:
        extra_key = journal._store.evidence.pseudonymize("settlement", "extra")
        original = next(
            proof for proof in owner.progress.proofs if proof.observation.key == same
        )
        extra = replace(
            original, observation=replace(original.observation, key=extra_key)
        )
        owner = replace(
            owner,
            progress=replace(owner.progress, proofs=(*owner.progress.proofs, extra)),
        )
        status = (
            None
            if condition in ("unrouted-extra", "excluded-extra")
            else policy.RouteStatus.ROUTED
        )
        monkeypatch.setattr(
            policy, "resolve_route", Mock(return_value=SimpleNamespace(status=status))
        )
        monkeypatch.setattr(
            journal, "_known_excluded", Mock(return_value=condition == "excluded-extra")
        )
        result_status = {
            "pending-extra": policy.ClaimStatus.PENDING,
            "conflicted-extra": policy.ClaimStatus.HELD,
            "replay-changed": policy.ClaimStatus.REPLAY,
        }.get(condition)
        if result_status is not None:
            monkeypatch.setattr(
                journal,
                "_claim",
                Mock(
                    return_value=policy.ClaimDisposition(result_status, extra_key, A, 1)
                ),
            )

    write = Mock()
    monkeypatch.setattr(journal, "_write_progress", write)
    if condition in ("preexisting-only", "excluded-extra", "pending-extra"):
        with journal._store.transaction(write=True) as connection:
            journal._advance_settlement_side(connection, same, owner, settled, view, 10)
        write.assert_called_once()
    else:
        before = case.recorded_rows()
        with (
            pytest.raises(
                LedgerError,
                match="native prefix|held span|unrelated receipt|prior cursor|disputed copy|unrouted native usage|unrelated claim conflict|replay changed its span",
            ),
            journal._store.transaction(write=True) as connection,
        ):
            journal._advance_settlement_side(connection, same, owner, settled, view, 10)
        write.assert_not_called()
        assert case.recorded_rows() == before

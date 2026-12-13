"""Reconcile one native pilot delivery after its original verified Close."""

from __future__ import annotations

import argparse
from datetime import datetime
from hashlib import sha256
from json import dumps
from pathlib import Path
from typing import TYPE_CHECKING
from uuid import UUID

from aitm_usage.effort.delivery_capture import (
    CaptureFault,
    DeliveryRecorder,
    DeliveryScope,
    verify_bundle,
)
from aitm_usage.effort.delivery_cli import _read
from aitm_usage.effort.delivery_publication import publish_delivery_qualification
from delivery_pilot import REPOSITORY, pilot_claim
from delivery_pilot_evidence import read_pilot_evidence
from verify_pr import EvidenceGitHub, Hold

if TYPE_CHECKING:
    from aitm_core.cli.delivery_source import HostedCloseSource
    from aitm_core.delivery.dispatch_ledger import DispatchLedger
    from aitm_core.delivery.hosted_receipt import HostedValidationObserver


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise CaptureFault(message)


def _millis(stamp: str) -> float:
    return datetime.fromisoformat(stamp).timestamp() * 1_000


def _one(rows, message):
    found = tuple(rows)
    _require(len(found) == 1, message)
    return found[0]


def _assignment(binding: str, generation: int) -> str:
    return f"{binding}:{generation}"


def _native_lineage(boundaries, attempt, pickup, dispatch, *, require_transfer=True):
    sessions = [
        event
        for event in boundaries
        if event.event_type == "core.session.started"
        and event.attempt == attempt
        and event.purpose == "implementation"
    ]
    transfers = [
        event
        for event in boundaries
        if event.event_type == "core.attempt.implementation-rebound"
        and event.attempt == attempt
    ]
    _require(
        (bool(transfers) or not require_transfer)
        and len(sessions) == len(transfers) + 1,
        "Native pickup and cold handoff lineage is incomplete.",
    )
    first = sessions[0]
    started = _one(
        (
            event
            for event in boundaries
            if event.event_type == "core.attempt.started"
            and event.attempt == attempt
            and event.operation == pickup.operation
        ),
        "The native pickup has no matching Core attempt start.",
    )
    _require(
        pickup.attempt == attempt
        and first.sequence < started.sequence < pickup.sequence
        and (not transfers or pickup.sequence < transfers[0].sequence)
        and (first.binding, first.generation) == (started.binding, started.generation),
        "Native pickup does not reach the first implementation holder.",
    )
    observed = [first]
    prior = first
    last_sequence = pickup.sequence
    for rebound, holder in zip(transfers, sessions[1:], strict=True):
        retired = _one(
            (
                event
                for event in boundaries
                if event.event_type == "core.session.ended"
                and event.attempt == attempt
                and event.operation == rebound.operation
            ),
            "Native handoff lacks the retired implementation holder.",
        )
        _require(
            last_sequence < retired.sequence < holder.sequence < rebound.sequence
            and holder.operation == rebound.operation
            and (retired.binding, retired.generation, retired.session)
            == (prior.binding, prior.generation, prior.session)
            and holder.session != prior.session
            and (rebound.prior_binding, rebound.prior_generation)
            == (prior.binding, prior.generation)
            and (rebound.binding, rebound.generation)
            == (holder.binding, holder.generation),
            "Native handoff does not continue the same implementation lineage.",
        )
        observed.extend((retired, holder, rebound))
        prior = holder
        last_sequence = rebound.sequence
    _require(
        (prior.binding, prior.generation) == (dispatch.assignment, dispatch.generation),
        "The latest native holder differs from the hosted assignment.",
    )
    return observed, transfers


def _managed_handoffs(rows, native, first, done):
    transfers = [row for row in rows if row["kind"] == "transfer"]
    _require(
        len(transfers) == len(native), "Managed and native handoff counts disagree."
    )
    for row, event in zip(transfers, native, strict=True):
        _require(
            row["assignment"]
            == _assignment(event.prior_binding, event.prior_generation)
            and row["facts"]["successor"]
            == _assignment(event.binding, event.generation)
            and row["utc_ms"] >= _millis(event.timestamp),
            "Managed handoff differs from the native implementation transfer.",
        )
    _require(
        rows[0]["assignment"] == _assignment(first.binding, first.generation),
        "Managed enrollment has a different pickup holder.",
    )
    block_events = {
        row["id"]
        for row in rows
        if row["kind"] == "block" and row["id"].endswith(":forward")
    }
    observations = {
        row["facts"]["request"]: row
        for row in rows
        if row["kind"] == "block-observed" and row["facts"]["intent"] in block_events
    }
    replies = {
        row["id"]: row
        for row in rows
        if row["kind"] == "decision"
        and row["id"].endswith(":forward")
        and row["facts"]["disposition"] == "reply"
    }
    pauses = []
    for resume in rows:
        if (
            resume["kind"] != "decision-observed"
            or (reply := replies.get(resume["facts"]["intent"])) is None
        ):
            continue
        observed = observations.get(resume["facts"]["request"])
        if observed is not None and any(
            observed["sequence"] < row["sequence"] < reply["sequence"]
            and observed["utc_ms"] <= _millis(event.timestamp) <= reply["utc_ms"]
            for row, event in zip(transfers, native, strict=True)
        ):
            pauses.append([observed["id"], resume["id"]])
    _require(
        bool(pauses)
        and rows[-1]["facts"]["source"] == done.event
        and rows[-1]["utc_ms"] >= _millis(done.timestamp),
        "Managed coverage lacks the observed cold user pause or exact native Done.",
    )
    return [row["id"] for row in transfers], pauses


def _managed_work(rows, dispatch, receipt, review_id):
    starts = [row for row in rows if row["kind"] == "work-start"]
    ends = {row["facts"]["operation"]: row for row in rows if row["kind"] == "work-end"}
    tools = [row for row in starts if row["facts"]["role"] == "tool"]
    _require(
        bool(tools)
        and all(row["id"] == row["facts"]["operation"] + ":start" for row in tools),
        "The delivery lacks complete supervised tool coverage.",
    )
    hosted = _one(
        (row for row in starts if row["facts"]["role"] == "ci"),
        "Exactly one managed CI operation must cover the hosted dispatch.",
    )
    end = ends[hosted["facts"]["operation"]]
    _require(
        hosted["facts"]["operation"] == dispatch.operation
        and hosted["facts"]["source"] == dispatch.operation
        and hosted["assignment"]
        == _assignment(dispatch.assignment, dispatch.generation)
        and hosted["utc_ms"] <= _millis(receipt.sent.sent_at)
        and end["utc_ms"] >= _millis(receipt.evidence.job.completed_at)
        and (end["facts"]["outcome"], end["facts"]["exit_code"]) == ("exited", 0),
        "Managed CI coverage differs from the exact hosted operation or interval.",
    )
    reviewer = _one(
        (row for row in starts if row["facts"]["role"] == "review"),
        "Exactly one independently timed reviewer must cover the accepted pilot review.",
    )
    review_end = ends[reviewer["facts"]["operation"]]
    _require(
        reviewer["facts"]["operation"] == review_id
        and reviewer["id"] == review_id + ":start"
        and review_end["id"] == review_id + ":end"
        and reviewer["facts"]["source"] == dispatch.commit
        and reviewer["assignment"]
        == _assignment(dispatch.assignment, dispatch.generation)
        and (review_end["facts"]["outcome"], review_end["facts"]["exit_code"])
        == ("exited", 0),
        "Managed reviewer interval differs from the exact accepted native review.",
    )
    review = {
        "native_review": review_id,
        "candidate": dispatch.commit,
        "start_event": reviewer["id"],
        "start_utc_ms": reviewer["utc_ms"],
        "end_event": review_end["id"],
        "end_utc_ms": review_end["utc_ms"],
    }
    return (
        [hosted["id"], end["id"]],
        [[row["id"], ends[row["facts"]["operation"]]["id"]] for row in tools],
        review,
    )


def _require_enrollment(basis: HostedCloseSource, scope: DeliveryScope) -> None:
    dispatch = basis.receipt.sent.claim.scope
    _require(
        (dispatch.project, dispatch.story, dispatch.cycle)
        == (str(scope.project), scope.story, str(scope.cycle))
        and dispatch.store == basis.store
        and dispatch.operation == basis.enrollment.operation
        and basis.inventory.story == basis.close.story == dispatch.story,
        "Producer capture and native delivery do not cover the same enrolled cycle.",
    )


def reconcile_capture(
    basis, scope: DeliveryScope, bundle: bytes, checkpoint: dict
) -> dict:
    """Join all mandatory managed observations to the original native cycle."""
    _require_enrollment(basis, scope)
    rows = verify_bundle(bundle, checkpoint)
    inventory, close, receipt = basis.inventory, basis.close, basis.receipt
    dispatch = receipt.sent.claim.scope
    terminal = inventory.terminal
    _require(
        checkpoint["scope"] == scope.wire()
        and (close.attempt, close.generation) == (dispatch.attempt, dispatch.generation)
        and inventory.policy == close.policy == dispatch.policy
        and basis.workflow == dispatch.core_workflow
        and not inventory.missing
        and terminal is not None
        and close.delivery_digest == terminal.delivery_proof_digest
        and rows[0]["id"] == basis.enrollment.operation,
        "Producer capture and native delivery do not cover the same enrolled cycle.",
    )
    boundaries = [
        event
        for event in inventory.boundaries
        if event.sequence >= inventory.cycle_first_sequence
    ]
    done = _one(
        (
            event
            for event in boundaries
            if event.event == terminal.event and event.phase == "done"
        ),
        "Original native Done was not observed.",
    )
    pickup = _one(
        (event for event in boundaries if event.phase == "pickup"),
        "Exactly one native pickup is required for the pilot cycle.",
    )
    intervals = inventory.parking_intervals
    _require(
        tuple(span.phase for span in intervals) == ("backlog", "ready")
        and all(span.exit is not None for span in intervals)
        and intervals[0].exit.sequence <= intervals[1].entry.sequence
        and intervals[1].exit.sequence <= pickup.sequence < done.sequence,
        "Authoritative Backlog and Ready intervals are incomplete.",
    )
    phase_marks = [row for row in rows if row["kind"] == "phase"]
    _require(
        [(row["facts"]["phase"], row["facts"]["source"]) for row in phase_marks]
        == [("ready", intervals[1].entry.event), ("active", pickup.event)]
        and all(
            row["utc_ms"] >= _millis(event.timestamp)
            for row, event in zip(
                phase_marks, (intervals[1].entry, pickup), strict=True
            )
        ),
        "Managed parking and pickup markers differ from native events.",
    )
    lineage, transfers = _native_lineage(boundaries, close.attempt, pickup, dispatch)
    handoffs, pauses = _managed_handoffs(rows, transfers, lineage[0], done)
    _require(
        rows[-1]["assignment"] == _assignment(dispatch.assignment, dispatch.generation),
        "Managed Done is not held by the native hosted assignment.",
    )
    hosted, tools, reviewer = _managed_work(rows, dispatch, receipt, basis.review_id)
    hosted_start = next(row["sequence"] for row in rows if row["id"] == hosted[0])
    user_boundaries = {"block", "block-observed", "decision", "decision-observed"}
    _require(
        all(
            row["kind"] not in user_boundaries or row["sequence"] < hosted_start
            for row in rows
        ),
        "Every controlled user pause must finish before the hosted observation starts.",
    )
    return {
        "bundle_sha256": sha256(bundle).hexdigest(),
        "checkpoint": checkpoint,
        "parking": [
            {"phase": span.phase, "entry": span.entry.event, "exit": span.exit.event}
            for span in intervals
        ],
        "pickup": pickup.event,
        "assignment_events": [event.event for event in lineage],
        "managed_transfer_events": handoffs,
        "managed_pause_events": pauses,
        "managed_tool_events": tools,
        "managed_reviewer_interval": reviewer,
        "managed_hosted_events": hosted,
        "authoritative_hosted_job": {
            "started_at": receipt.evidence.job.started_at,
            "completed_at": receipt.evidence.job.completed_at,
        },
        "done": done.event,
    }


def publish_qualified_pilot(
    basis: HostedCloseSource,
    scope: DeliveryScope,
    bundle: bytes,
    ledger: DispatchLedger,
    observe: HostedValidationObserver,
    expected_head: str,
) -> tuple[str, str]:
    """Reread producer and provider custody before attempting planning publication."""
    _require_enrollment(basis, scope)
    producer = DeliveryRecorder(ledger.producer_database(basis.enrollment.operation))
    coverage = reconcile_capture(basis, scope, bundle, producer.checkpoint(scope))
    installation = basis.installation
    remote = installation.store.planning_remote
    _require(
        bool(remote) and installation.store.planning_ref == "refs/heads/planning",
        "The installed Core store has no authorized planning publication route.",
    )
    receipt = basis.receipt
    sent = receipt.sent
    _require(
        bool(sent.send_id) and bool(sent.sent_at),
        "The native send has no retained intent.",
    )
    dispatch_value = ledger.recover(sent.claim)
    acknowledged = ledger.acknowledged(sent.claim, sent.send_id)
    observed = observe(sent.claim.scope, dispatch_value, sent.sent_at, acknowledged)
    _require(
        observed == receipt.evidence,
        "Fresh provider readback differs from the exact native delivery receipt.",
    )
    terminal = basis.inventory.terminal
    envelope = dumps(
        {
            "schema": "aitm.delivery-pilot-qualification/v1",
            "tracking_issue": 1148,
            "scope": scope.wire(),
            "store": basis.store,
            "operation": basis.enrollment.operation + ":qualify",
            "expected_head": expected_head,
            "native": {
                "close_commit": basis.origin,
                "close_receipt_sha256": terminal.close_receipt_digest,
                "delivery_proof_sha256": terminal.delivery_proof_digest,
                "journal_sha256": basis.inventory.journal_sha256,
                "attempt": sent.claim.scope.attempt,
                "generation": sent.claim.scope.generation,
                "assignment": sent.claim.scope.assignment,
            },
            "provider": {
                "receipt_sha256": receipt.digest,
                "operation": sent.claim.scope.operation,
                "run": receipt.evidence.run_id,
                "attempt": receipt.evidence.run_attempt,
                "invocation": receipt.evidence.invocation,
                "job_started_at": receipt.evidence.job.started_at,
                "job_completed_at": receipt.evidence.job.completed_at,
            },
            "coverage": coverage,
        },
        sort_keys=True,
        separators=(",", ":"),
        allow_nan=False,
    ).encode()
    return publish_delivery_qualification(
        scope,
        installation.repository.root,
        remote,
        expected_head=expected_head,
        terminal_commit=basis.origin,
        source_blobs=basis.source_blobs,
        bundle=bundle,
        qualification=envelope,
    )


def main(argv=None):
    from aitm_core.cli.delivery_source import read_hosted_close
    from aitm_core.delivery.dispatch_ledger import DispatchLedger
    from aitm_core.delivery.hosted_receipt import HostedRunEvidence
    from aitm_core.setup.journal import state_directory
    from aitm_core.store.objects import GitCommandError

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--story", type=int, required=True)
    parser.add_argument("--project", type=UUID, required=True)
    parser.add_argument("--cycle", type=UUID, required=True)
    parser.add_argument(
        "--bundle", type=Path, required=True, help="The exact exported sealed bundle"
    )
    parser.add_argument(
        "--expected-head",
        required=True,
        help="The verified planning head to which this publication is fenced",
    )
    args = parser.parse_args(argv)
    github = EvidenceGitHub(REPOSITORY)

    def observe(scope, value, sent_at, acknowledged):
        return HostedRunEvidence.model_validate(
            read_pilot_evidence(
                github,
                pilot_claim(scope),
                value,
                sent_at=sent_at,
                acknowledged_run_id=acknowledged,
            )
        )

    try:
        scope = DeliveryScope(args.project, args.story, args.cycle)
        basis = read_hosted_close(scope.story)
        ledger = DispatchLedger(state_directory(basis.installation.repository))
        path, revision = publish_qualified_pilot(
            basis,
            scope,
            _read(args.bundle),
            ledger,
            observe,
            args.expected_head,
        )
    except (OSError, ValueError, GitCommandError, Hold) as error:
        print(dumps({"status": "hold", "reason": str(error)}))
        return 1
    print(dumps({"status": "qualified", "path": path, "publication_commit": revision}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

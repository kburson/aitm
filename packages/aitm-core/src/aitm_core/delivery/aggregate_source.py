"""Read an admitted native epic Close and the children it originally qualified."""

from dataclasses import dataclass
from datetime import datetime
from hashlib import sha256
from json import dumps
from pathlib import PurePosixPath
from types import SimpleNamespace
from uuid import uuid4

from aitm_core.aggregation import (
    CURRENT,
    PinnedScope,
    aggregate_children,
    delivery_evidence_paths,
    pin_aggregate_scope,
)
from aitm_core.cli.delivery_source import DeliverySourceResult, _read_installed
from aitm_core.delivery.dispatch_ledger import DispatchHold
from aitm_core.delivery.source_inventory import SourceInventory
from aitm_core.epic_metrics import build_report, report_path
from aitm_core.events import core_reducers, fold
from aitm_core.machine.guards import GuardCall
from aitm_core.machine.obligations import HOSTED_DELIVERY
from aitm_core.machine.profile import WorkflowEdge
from aitm_core.models.common import LocalOutcome
from aitm_core.models.events import EventEnvelope, validate_envelope
from aitm_core.models.evidence import GuardEvaluated, OutcomeRecorded
from aitm_core.models.lifecycle import Signoff, StateChange
from aitm_core.models.operations import (
    AuthorityOrigin,
    BlobWrite,
    EventAppend,
    FinalizationIntent,
    Operation,
    OperationCategory,
    OperationOwner,
    ReadExpectation,
    RelatedWriteSet,
    story_event_path,
)
from aitm_core.signoff import CloseReceipt, _close_path, _deduplicate_reads
from aitm_core.store.git_backend import _Record, _record_path
from aitm_core.store.installation import Installation


@dataclass(frozen=True, slots=True)
class AggregateCloseSource:
    store: str
    origin: str
    parent: str
    inventory: SourceInventory
    close: CloseReceipt
    terminal: EventEnvelope
    children: tuple[tuple[int, str], ...]
    aggregate_reads: tuple[ReadExpectation, ...]


def _require(condition: bool, reason: str) -> None:
    if not condition:
        raise DispatchHold(reason)


def _events(raw: bytes) -> tuple[EventEnvelope, ...]:
    return tuple(validate_envelope(line) for line in raw.splitlines(keepends=True))


def read_aggregate_close(
    installation: Installation, story: int, *, requested: str | None = None
) -> AggregateCloseSource:
    """Re-evaluate the aggregate from the frozen parent of its original Close."""
    result = _read_installed(
        installation, uuid4().hex, story, requested, allow_local_hosted_policy=True
    )
    if not isinstance(result, DeliverySourceResult):
        raise DispatchHold("Epic planning history lacks native admission.")
    inventory = result.inventory

    done = next(
        (
            row
            for row in reversed(inventory.boundaries)
            if row.phase == "done" and row.sequence >= inventory.cycle_first_sequence
        ),
        None,
    )
    if done is None:
        raise DispatchHold("The admitted cycle lacks an epic Done event.")
    repo = installation.repository
    snapshot = repo.read_tree(inventory.commit)
    journal_path = story_event_path(story)
    record_path = _record_path(done.operation)
    close_path = _close_path(story, done.operation)
    current = repo.read_blobs(snapshot.tree, (journal_path, record_path, close_path))
    if any(raw is None for raw in current.values()):
        raise DispatchHold("The native aggregate operation receipt is absent.")
    origin = repo.record_origin(snapshot, record_path)
    original = repo.read_blobs(origin.tree, (journal_path, record_path, close_path))
    record = _Record.model_validate_json(current[record_path])
    close = CloseReceipt.model_validate_json(current[close_path])
    _require(
        close.workflow.terminal
        and close.workflow.state_id == inventory.lifecycle_state
        and close.workflow.revision == result.workflow_digest,
        "An epic delivery needs a current native Done.",
    )
    if close.housekeeping:
        from aitm_core.housekeeping.routes import retained

        retained(repo, snapshot, close)
    _require(
        repo.parent(origin) == record.base
        and record.command.operation_id == done.operation
        and record.command.local == LocalOutcome.COMPLETED
        and record.authorization is not None
        and record.authorization.allowed
        and record.authorization.origin == AuthorityOrigin.REGISTERED
        and record.authorization.extension is None
        and close.operation == done.operation
        and close.story == story
        and close.attempt is None
        and close.delivery_digest is None
        and close.disposition == "delivered"
        and close.policy == inventory.policy == done.policy
        and close.content == original[close_path] == current[close_path]
        and original[record_path] == current[record_path]
        and original[journal_path] is not None
        and current[journal_path].startswith(original[journal_path])
        and all(
            repo.has_regular_blob(tree, path)
            for tree in (origin.tree, snapshot.tree)
            for path in (journal_path, record_path, close_path)
        ),
        "Aggregate Close authority or immutable bytes disagree.",
    )
    parent = repo.read_tree(record.base)
    previous = repo.read_blobs(parent.tree, (journal_path, record_path, close_path))
    journal, before = original[journal_path], previous[journal_path]
    _require(
        bool(before)
        and journal.startswith(before)
        and previous[record_path] is None
        and previous[close_path] is None,
        "Aggregate Close lacks its original append boundary.",
    )
    rows = _events(journal[len(before) :])
    ordinary = tuple(row for row in rows if row.type != "core.action.pending")
    _require(
        tuple(row.type for row in ordinary)
        == (
            "core.signoff.recorded",
            "core.outcome.recorded",
            "core.guard.evaluated",
            "core.state.changed",
        )
        and all(row.operation_id == done.operation for row in rows),
        "The original epic Close batch disagrees.",
    )
    sign, outcome, guard, terminal = ordinary
    signed = Signoff.model_validate_json(dumps(sign.data))
    closed = OutcomeRecorded.model_validate_json(dumps(outcome.data))
    checked = GuardEvaluated.model_validate_json(dumps(guard.data))
    change = StateChange.model_validate_json(dumps(terminal.data))
    metrics = report_path(story)
    artifacts = repo.read_blobs(origin.tree, (close.retro, metrics))
    _require(
        (signed.retro, signed.confidence, signed.by, signed.verdict)
        == (close.retro, close.confidence, close.author, "delivered")
        and closed.phase == "close"
        and closed.disposition == change.disposition == "delivered"
        and closed.workflow == change.to_state == close.workflow
        and change.to_state.terminal
        and terminal.id == done.event
        and checked in record.guards
        and checked.operation == close.operation
        and checked.guard == HOSTED_DELIVERY.terminal_guard
        and checked.policy_digest == close.policy
        and checked.workflow == close.workflow
        and checked.ok
        and checked.code == CURRENT
        and closed.proof_refs
        == (*close.proof_refs, f"close-receipt:{sha256(close.content).hexdigest()}")
        and all(
            artifacts[path]
            and repo.has_regular_blob(origin.tree, path)
            and sha256(artifacts[path]).hexdigest() == digest
            for path, digest in (
                (close.retro, close.retro_digest),
                (metrics, close.epic_metrics_digest),
            )
        ),
        "Aggregate guard or signed outcomes disagree.",
    )
    state = fold(_events(before), core_reducers())
    life = state.domains["lifecycle"]
    _require(
        state.story_id == story
        and life.kind == "epic"
        and life.workflow_state == change.from_state
        and change.from_state.state_id == change.edge.source
        and change.to_state.state_id == change.edge.target,
        "The original aggregate preimage is not the same epic.",
    )
    paths = (
        journal_path,
        *(item.path for item in life.accepted_documents.values()),
        *(story_event_path(number) for number in life.relationships.children),
    )
    blobs = dict(repo.read_blobs(parent.tree, paths))
    blobs.update(repo.read_blobs(parent.tree, delivery_evidence_paths(life, blobs)))
    call = GuardCall(
        HOSTED_DELIVERY.terminal_guard,
        1,
        "edge",
        parent,
        life,
        WorkflowEdge.model_validate(
            {
                "from": change.edge.source,
                "to": change.edge.target,
                "kind": "terminal",
                "operation": HOSTED_DELIVERY.finalize,
            }
        ),
        blobs,
        close.policy,
    )
    evaluation = aggregate_children(call)
    roster = pin_aggregate_scope(call)
    _require(
        isinstance(roster, PinnedScope)
        and (evaluation.status, evaluation.code, evaluation.reason)
        == ("pass", checked.code, checked.reason)
        and all(
            repo.has_regular_blob(parent.tree, read.path) for read in evaluation.reads
        ),
        "The original accepted child scope cannot be reconstructed.",
    )
    children = []
    for child in roster.children.values():
        if (
            child.terminal is None
            or child.life.transitions[-1].disposition != "delivered"
        ):
            raise DispatchHold(
                "The epic roster includes an unmeasured scope resolution."
            )
        children.append((child.life.story_id, child.terminal.operation_id))
    return AggregateCloseSource(
        result.store_uuid,
        origin.revision,
        parent.revision,
        inventory,
        close,
        terminal,
        tuple(sorted(children)),
        evaluation.reads,
    )


def verify_aggregate_close_request(
    installation: Installation, source: AggregateCloseSource, owner: OperationOwner
) -> None:
    """Bind an ordinary aggregate to the recorded native transaction and guard reads."""
    repo = installation.repository
    before, after = repo.read_tree(source.parent), repo.read_tree(source.origin)
    close = source.close
    journal = story_event_path(close.story)
    metrics = report_path(close.story)
    close_path = _close_path(close.story, close.operation)
    record_path = _record_path(close.operation)
    paths = (journal, metrics, close_path, close.retro, record_path)
    old, current = (
        repo.read_blobs(before.tree, paths),
        repo.read_blobs(after.tree, paths),
    )
    old_events = old[journal]
    rows = _events(current[journal][len(old_events) :])
    _require(
        all(row.actor == owner.actor for row in rows)
        and not any(
            row.type == "core.state.changed" and row.id != source.terminal.id
            for row in rows
        ),
        "Aggregate Close does not belong to the enrolled planning holder.",
    )
    state = fold(_events(old_events), core_reducers())
    outcome = next(
        OutcomeRecorded.model_validate_json(dumps(row.data))
        for row in rows
        if row.type == "core.outcome.recorded"
    )
    manifest = None
    endpoint = datetime.fromisoformat(source.terminal.ts)
    if close.housekeeping:
        from datetime import UTC

        from aitm_core.housekeeping.routes import retained

        manifest = retained(repo, after, close)
        endpoint = datetime.fromtimestamp(manifest["scope"]["cutoff"] / 1000, UTC)
    _, metric_reads = build_report(
        SimpleNamespace(
            story=close.story,
            raw=old_events,
            state=state,
            life=state.domains["lifecycle"],
            repo=repo,
            snapshot=before,
        ),
        outcome,
        endpoint,
    )
    prior = {path: old[path] for path in (close.retro, close_path, metrics)}
    writes = [BlobWrite(path=close_path, content=close.content)]
    if old[close.retro] is None:
        writes.append(BlobWrite(path=close.retro, content=current[close.retro]))
    if old[metrics] != current[metrics]:
        writes.append(BlobWrite(path=metrics, content=current[metrics]))
        if old[metrics] is not None:
            archive = str(
                PurePosixPath(metrics).parent
                / "epic-metrics-history"
                / (sha256(old[metrics]).hexdigest() + ".md")
            )
            prior[archive] = repo.read_blobs(before.tree, (archive,))[archive]
            if prior[archive] is None:
                writes.append(BlobWrite(path=archive, content=old[metrics]))
    reads = _deduplicate_reads(
        (
            ReadExpectation(path=journal, digest=sha256(old_events).hexdigest()),
            *(
                ReadExpectation(
                    path=path, digest=None if raw is None else sha256(raw).hexdigest()
                )
                for path, raw in prior.items()
            ),
            *source.aggregate_reads,
            *metric_reads,
        )
    )
    if manifest is not None and "changes" in manifest:
        from aitm_core.housekeeping.routes import manifest_path

        path = manifest_path(close.story, close.operation)
        raw = repo.read_blobs(after.tree, (path,))[path]
        writes.insert(1, BlobWrite(path=path, content=raw))
        reads = (*reads, ReadExpectation(path=path, digest=None))
    change = RelatedWriteSet(
        read_set=reads,
        writes=tuple(writes),
        events=(
            EventAppend(
                story=close.story,
                records=tuple(row.raw_record.removesuffix(b"\n") for row in rows),
            ),
        ),
    )
    record = _Record.model_validate_json(current[record_path])
    expected = Operation(
        operation_id=close.operation,
        owner=owner,
        policy_digest=close.policy,
        category=OperationCategory.NORMAL,
        intent=FinalizationIntent(
            kind="closeout.signoff",
            version=1,
            related_preconditions=reads,
            payload=close.content,
        ),
        change=change,
        guards=record.guards,
        pending_actions=tuple(
            row.id for row in rows if row.type == "core.action.pending"
        ),
    )
    _require(
        len(record.guards) == 1
        and record.guards[0].read_set_digest == change.read_set_digest
        and record.request_digest == expected.request_digest,
        "Original aggregate operation is missing exact native read-set custody.",
    )

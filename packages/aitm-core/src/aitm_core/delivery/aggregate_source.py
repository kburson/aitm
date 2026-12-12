"""Read an admitted native epic Close and the children it originally qualified."""

from dataclasses import dataclass
from hashlib import sha256
from json import dumps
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
from aitm_core.epic_metrics import report_path
from aitm_core.events import core_reducers, fold
from aitm_core.machine.guards import GuardCall
from aitm_core.machine.obligations import HOSTED_DELIVERY
from aitm_core.machine.profile import WorkflowEdge
from aitm_core.models.common import LocalOutcome
from aitm_core.models.events import EventEnvelope, validate_envelope
from aitm_core.models.evidence import GuardEvaluated, OutcomeRecorded
from aitm_core.models.lifecycle import Signoff, StateChange
from aitm_core.models.operations import AuthorityOrigin, story_event_path
from aitm_core.signoff import CloseReceipt, _close_path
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
    if inventory.lifecycle_state != "done":
        raise DispatchHold("An epic delivery needs a current native Done.")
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
    )

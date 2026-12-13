"""Read the durable spend of one exact managed check from its story history."""

from dataclasses import dataclass
from re import fullmatch

from aitm_core.events import StoryState
from aitm_core.models.attempts import AttemptRecord, ExecutionRecorded
from aitm_core.models.evidence import DeliverableCheckEffective
from aitm_core.models.verification import DELIVERABLE_ACTION, MANAGED_EXECUTOR
from aitm_core.reducers.evidence import EvidenceState
from aitm_core.store.workspace import BindingConflict

EFFECTIVE_EVENT = "core.deliverable.check-effective"


def check_request_id(slot: str, ordinal: int) -> str:
    return f"deliverable-check:{slot}:{ordinal}"


@dataclass(frozen=True, slots=True)
class CheckSpend:
    ordinal: int
    latest: ExecutionRecorded | None
    effective: DeliverableCheckEffective | None

    def next_ordinal(self, *, retry: bool) -> int:
        if self.latest is None:
            return 1
        if self.effective is not None:
            raise BindingConflict("The exact check already has effective evidence.")
        if self.latest.phase != "finished" or self.latest.outcome not in (
            "passed",
            "failed",
            "cancelled",
        ):
            raise BindingConflict("The exact check still has an unsettled claim.")
        if not retry:
            raise BindingConflict("Retry explicitly to spend another check ordinal.")
        return self.ordinal + 1


def check_spend(
    state: StoryState, attempt: AttemptRecord, slot: str, *, store: str, ref: str
) -> CheckSpend:
    prefix = f"deliverable-check:{slot}:"
    rows = {}
    for history in attempt.executions.values():
        first = history[0]
        if not first.request_id.startswith(prefix):
            continue
        suffix = first.request_id.removeprefix(prefix)
        if (
            fullmatch(r"[1-9][0-9]{0,11}", suffix) is None
            or (first.action_key, first.executor)
            != (DELIVERABLE_ACTION, MANAGED_EXECUTOR)
            or (first.authority_store, first.authority_ref) != (store, ref)
            or first.generation != attempt.generation
            or int(suffix) in rows
        ):
            raise BindingConflict(
                "Retained deliverable spend has inconsistent authority."
            )
        rows[int(suffix)] = history[-1]
    ordinal = len(rows)
    if set(rows) != set(range(1, ordinal + 1)):
        raise BindingConflict("Retained deliverable spend has a gap.")
    latest = rows.get(ordinal)
    evidence = state.domains.get("evidence")
    markers = (
        [
            row.payload
            for row in evidence.facts.get(EFFECTIVE_EVENT, ())
            if isinstance(row.payload, DeliverableCheckEffective)
            and row.payload.slot_digest == slot
        ]
        if isinstance(evidence, EvidenceState)
        else []
    )
    if not markers:
        return CheckSpend(ordinal, latest, None)
    if len(markers) != 1 or latest is None:
        raise BindingConflict("Retained deliverable effect has inconsistent authority.")
    marker = markers[0]
    if (
        latest.candidate is None
        or (latest.phase, latest.outcome) != ("finished", "passed")
        or (
            marker.attempt,
            marker.generation,
            marker.binding,
            marker.ordinal,
            marker.execution_id,
            marker.admission_commit,
            marker.capture_manifest,
            marker.receipt_proof,
        )
        != (
            attempt.started.attempt,
            attempt.generation,
            attempt.binding,
            ordinal,
            latest.execution_id,
            latest.admission_commit,
            latest.candidate.capture_manifest,
            latest.proof,
        )
    ):
        raise BindingConflict(
            "Retained deliverable effect disagrees with the latest spend."
        )
    return CheckSpend(ordinal, latest, marker)

"""Serialize Core ref updates and check the literal target's checkout exclusion."""

import json
from collections.abc import Callable, Iterator
from contextlib import ExitStack, contextmanager
from enum import StrEnum
from hashlib import sha256
from pathlib import Path
from uuid import uuid4

from aitm_core.models.common import LocalOutcome
from aitm_core.store.backend import Snapshot
from aitm_core.store.git_backend import ValidationRejected
from aitm_core.store.objects import GitCommandError, Repository
from aitm_core.store.refs import GitRefAdapter, RefUpdate
from aitm_core.store.refs import RefIdentity as RefIdentity
from aitm_core.store.state_filesystem import (
    STATE_FILESYSTEM,
    StateFilesystem,
    StateLockUnavailable,
)
from aitm_core.store.validation import ValidationReport

COOPERATIVE_LIMIT = "The clone lock covers supported Core operations. External Git commands operate independently of it."


class RefMutationKind(StrEnum):
    PLANNING = "planning"
    DELIVERY = "delivery"


type HistoryCheck = Callable[[str], ValidationReport]
type PlanningTransitionCheck = Callable[[Snapshot, Snapshot | None], ValidationReport]
type DeliveryCheck = Callable[[Snapshot, Snapshot], None]


def _worktrees(repository: Repository, target: RefIdentity) -> tuple[str, ...]:
    return tuple(
        str(path) for path in GitRefAdapter(repository).checked_out_paths(target)
    )


def _receipt_path(state: Path, target: RefIdentity) -> Path:
    return (
        state
        / "ref-fences"
        / (sha256(target.name.encode("utf-8")).hexdigest() + ".json")
    )


def _state_record_bytes(value: dict) -> bytes:
    return (json.dumps(value, sort_keys=True) + "\n").encode()


def _atomic_write(
    path: Path, value: dict, *, filesystem: StateFilesystem | None = None
) -> None:
    selected = STATE_FILESYSTEM if filesystem is None else filesystem
    selected.replace(path, _state_record_bytes(value))


class Gate:
    def __init__(
        self,
        repository: Repository,
        target: RefIdentity,
        purpose: RefMutationKind,
        state: Path,
        planning_validation: HistoryCheck | None,
        delivery_validation: DeliveryCheck | None,
        filesystem: StateFilesystem,
        planning_transition: PlanningTransitionCheck | None = None,
    ) -> None:
        self.refs = GitRefAdapter(repository)
        self.target = target
        self.purpose = RefMutationKind(purpose)
        self.fence = _receipt_path(state, target)
        self.planning_validation = planning_validation
        self.planning_transition = planning_transition
        self.delivery_validation = delivery_validation
        self.filesystem = filesystem
        self.before: Snapshot | None = None
        self.candidate: Snapshot | None = None

    def assert_excluded(self) -> None:
        if self.filesystem.exists(self.fence):
            raise ValidationRejected(
                f"{self.target.name} is fenced pending explicit checkout reconciliation. {COOPERATIVE_LIMIT}"
            )
        locations = self.refs.checked_out_paths(self.target)
        if locations:
            raise ValidationRejected(
                f"{self.target.name} is checked out. {COOPERATIVE_LIMIT}"
            )

    def __call__(self, before: Snapshot, candidate: Snapshot | None) -> None:
        self.before = before
        self.candidate = candidate
        if self.purpose == RefMutationKind.PLANNING:
            target = before if candidate is None else candidate
            if self.planning_transition is not None:
                report = self.planning_transition(before, candidate)
            elif self.planning_validation is not None:
                report = self.planning_validation(target.revision)
            else:
                raise ValidationRejected("configured planning validation is required")
            if (
                report.outcome != LocalOutcome.COMPLETED
                or report.tip != target.revision
            ):
                raise ValidationRejected(
                    report.reason or "planning history validation refused"
                )
        elif candidate is not None:
            if self.delivery_validation is None:
                raise ValidationRejected("delivery content validation is required")
            self.delivery_validation(before, candidate)
        self.assert_excluded()

    def postcheck(self) -> None:
        locations = self.refs.checked_out_paths(self.target)
        if not locations:
            return
        prefix = f"refs/aitm/recovery/checkout-{uuid4().hex}"
        old = self.before.revision if self.before else None
        new = self.refs.revision(self.target)
        refs = {
            f"{prefix}/{label}": tip
            for label, tip in (("old", old), ("observed", new))
            if tip is not None
        }
        receipt = {
            "schema": "aitm.checkout-fence/v1",
            "ref": self.target.name,
            "old": old,
            "observed": new,
            "candidate": self.candidate.revision if self.candidate else None,
            "recovery_refs": list(refs),
            "worktrees": [str(path) for path in locations],
        }
        _atomic_write(self.fence, receipt, filesystem=self.filesystem)
        if refs:
            self.refs.apply_transaction(
                tuple(
                    RefUpdate(RefIdentity(name), revision, None)
                    for name, revision in refs.items()
                )
            )
        raise ValidationRejected(
            f"An external checkout of {self.target.name} was observed. "
            f"Publication requires explicit checkout reconciliation. {COOPERATIVE_LIMIT}"
        )


@contextmanager
def ref_gate(
    repository: Repository,
    target_ref: RefIdentity,
    purpose: RefMutationKind,
    *,
    planning_validation: HistoryCheck | None = None,
    planning_transition: PlanningTransitionCheck | None = None,
    delivery_validation: DeliveryCheck | None = None,
    filesystem: StateFilesystem | None = None,
) -> Iterator[Gate]:
    """Hold a clone-common lock across the caller's supported ref operation."""
    state = GitRefAdapter(repository).common_directory(target_ref) / "aitm"
    selected = STATE_FILESYSTEM if filesystem is None else filesystem
    with ExitStack() as stack:
        try:
            stack.enter_context(selected.lock(state / "ref-mutation.lock"))
        except StateLockUnavailable as error:
            raise ValidationRejected(
                "The clone lock is unavailable on this host."
            ) from error
        gate = Gate(
            repository,
            target_ref,
            purpose,
            state,
            planning_validation,
            delivery_validation,
            selected,
            planning_transition,
        )
        gate.assert_excluded()
        observed = gate.refs.revision(target_ref)
        if observed is not None:
            gate.before = repository.read_tree(observed)
        try:
            yield gate
        finally:
            try:
                gate.postcheck()
            except GitCommandError as error:
                raise ValidationRejected(
                    f"Could not verify checkout exclusion. {COOPERATIVE_LIMIT}"
                ) from error

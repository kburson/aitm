"""Resume exact terminal retirement without changing the original disposition."""

from collections.abc import Callable
from dataclasses import dataclass
from hashlib import sha256
from typing import Literal, Protocol, Self

import rfc8785
from pydantic import model_validator

from aitm_core.delivery.proofs import VerifiedDeliveryProof
from aitm_core.managed.claims import Custody
from aitm_core.managed.incarnations import (
    Incarnation,
    IncarnationRecord,
    ManagedPublicationPending,
    ResourceKey,
    _View,
)
from aitm_core.managed.retirement_fence import (
    CleanupCursor,
    CleanupEffect,
    CleanupKind,
    HostControlProof,
    ParentResource,
    RetirementAuthority,
    RetirementFence,
)
from aitm_core.models.config import DeliveryTarget, Name, Oid
from aitm_core.models.events import DIGEST
from aitm_core.models.operations import OperationFact, Positive, ReadExpectation
from aitm_core.models.source_review import CodeReviewSource
from aitm_core.store.backend import Snapshot


class OwnedWorktree(OperationFact):
    """An opaque owning-manager identity, never a caller-selected path."""

    identity: Name
    generation: Positive


class ScrapSource(OperationFact):
    parent: ParentResource
    retained: Name
    evidence: Name


class RetirementIntent(OperationFact):
    incarnation: Incarnation
    parent: ParentResource
    custody: Custody
    pull_request: Name
    disposition: Literal["delivered", "abandoned", "scrap"]
    terminal_event: Name
    delivery: VerifiedDeliveryProof | None = None
    retained_source: ScrapSource | None = None
    worktree: OwnedWorktree | None = None

    @model_validator(mode="after")
    def exact_terminal_scope(self) -> Self:
        if (
            self.custody.kind != "terminal"
            or self.parent.source != self.incarnation.source
            or self.parent.incarnation != self.incarnation.identity
        ):
            raise ValueError("Retirement requires the exact terminal incarnation.")
        proof = self.delivery
        if (self.disposition == "delivered") != (proof is not None):
            raise ValueError("Delivered retirement requires its historical delivery.")
        if proof is not None and (
            proof.authority != "managed-git"
            or proof.review.story != self.incarnation.key.story
            or proof.target != self.incarnation.target
            or not isinstance(proof.review.reviewed, CodeReviewSource)
            or proof.review.reviewed.head != self.parent.head
        ):
            raise ValueError("The historical delivery differs from the bound source.")
        if (self.disposition == "scrap") != (self.retained_source is not None) or (
            self.retained_source is not None
            and self.retained_source.parent != self.parent
        ):
            raise ValueError("Scrap requires a retained source for this exact head.")
        return self

    @property
    def effects(self) -> tuple[CleanupKind, ...]:
        effects: list[CleanupKind] = ["delete-source"]
        if self.disposition != "delivered":
            effects.insert(0, "close-pr")
        if self.worktree is not None:
            effects.append("remove-worktree")
        return tuple(effects)

    @property
    def digest(self) -> str:
        return sha256(rfc8785.dumps(self.model_dump(mode="json"))).hexdigest()


class PullRequestObservation(OperationFact):
    pull_request: Name
    source: ParentResource
    target: DeliveryTarget
    state: Literal["open", "closed", "merged"]
    evidence: Name
    landed: Oid | None = None

    @model_validator(mode="after")
    def check_landed(self) -> Self:
        if (self.state == "merged") != (self.landed is not None):
            raise ValueError("A merged PR requires an exact landed commit.")
        return self


class ClosePullRequest(OperationFact):
    effect_id: DIGEST
    fence: RetirementFence
    pull_request: Name
    target: DeliveryTarget
    expected_state: Literal["open"] = "open"


class DeleteSourceRef(OperationFact):
    """The planning pins bind the published send to its original C84 admission."""

    effect_id: DIGEST
    parent: ParentResource
    pull_request: Name
    target: DeliveryTarget
    expected_state: Literal["closed", "merged"]
    landed: Oid | None = None
    control: HostControlProof
    preconditions: tuple[ReadExpectation, ...]

    @model_validator(mode="after")
    def check_fence(self) -> Self:
        if (
            self.control.fence.parent != self.parent
            or not self.preconditions
            or (self.expected_state == "merged") != (self.landed is not None)
        ):
            raise ValueError("Deletion must pin its exact parent and published order.")
        return self


class RemoveWorktree(OperationFact):
    effect_id: DIGEST
    key: ResourceKey
    fence: RetirementFence
    owned: OwnedWorktree


type HostRequest = ClosePullRequest | DeleteSourceRef
type RetirementRequest = ClosePullRequest | DeleteSourceRef | RemoveWorktree


class HostRetirementQualification(OperationFact):
    schema_version: Literal[1] = 1
    request: HostRequest
    evidence: Name


class ClosedPullRequest(OperationFact):
    request: ClosePullRequest
    observation: PullRequestObservation


class DeletedSourceRef(OperationFact):
    request: DeleteSourceRef
    deletion: Literal["expected-oid", "exclusive-writer"]
    evidence: Name
    source_absent: Literal[True]


class RemovedWorktree(OperationFact):
    request: RemoveWorktree
    evidence: Name


class ReplayRetirement(OperationFact):
    """A qualified adapter can repeat only this same atomically fenced request."""

    request: RetirementRequest
    evidence: Name


type HostReceipt = ClosedPullRequest | DeletedSourceRef
type RetirementReceipt = ClosedPullRequest | DeletedSourceRef | RemovedWorktree


class RetirementHost(Protocol):
    def observe_pull_request(
        self, intent: RetirementIntent
    ) -> PullRequestObservation | None: ...

    def control(self, fence: RetirementFence) -> HostControlProof | None: ...

    def verify_control(
        self, fence: RetirementFence, proof: HostControlProof
    ) -> bool: ...

    def verify_scrap(self, intent: RetirementIntent, source: ScrapSource) -> bool:
        """Verify independently recoverable source at the bound OID."""
        ...

    def qualify(self, request: HostRequest) -> HostRetirementQualification | None: ...

    def send(
        self, request: HostRequest, qualification: HostRetirementQualification
    ) -> None:
        """Atomically enforce the exact request and its host predicates."""
        ...

    def reconcile(self, request: HostRequest) -> HostReceipt | ReplayRetirement | None:
        """Read exact effect attribution or authorization to replay the same send."""
        ...


class RetirementWorktrees(Protocol):
    def admit(self, request: RemoveWorktree) -> bool:
        """Verify quiescence, ownership, and preservation or disposition of local work."""
        ...

    def send(self, request: RemoveWorktree) -> None:
        """Remove only the owned worktree while enforcing its admitted identity."""
        ...

    def reconcile(
        self, request: RemoveWorktree
    ) -> RemovedWorktree | ReplayRetirement | None: ...


@dataclass(frozen=True, slots=True)
class RetirementResult:
    status: Literal["verified", "pending", "held", "unsupported"]
    reason: str | None = None
    evidence: tuple[str, ...] = ()
    invalidate_host_evidence: bool = False


class _Held(ValueError):
    def __init__(self, reason: str, *, invalidate: bool = False) -> None:
        super().__init__(reason)
        self.invalidate = invalidate


class _Unsupported(ValueError):
    pass


class RetirementService:
    """Use the existing C84 parent order to journal terminal cleanup progress."""

    def __init__(
        self,
        authority: RetirementAuthority,
        host: RetirementHost,
        worktrees: RetirementWorktrees,
        verify_terminal: Callable[[RetirementIntent, Snapshot], bool],
    ) -> None:
        self.authority = authority
        self.host = host
        self.worktrees = worktrees
        self.verify_terminal = verify_terminal

    def run(self, intent: RetirementIntent) -> RetirementResult:
        try:
            return self._run(RetirementIntent.model_validate(intent))
        except ManagedPublicationPending as error:
            return RetirementResult("pending", str(error))
        except OSError:
            return RetirementResult(
                "pending", "The terminal effect response is uncertain."
            )
        except _Held as error:
            return RetirementResult(
                "held", str(error), invalidate_host_evidence=error.invalidate
            )
        except _Unsupported as error:
            return RetirementResult("unsupported", str(error))
        except ValueError as error:
            return RetirementResult("held", str(error))

    def _current(self, intent: RetirementIntent) -> tuple[_View, IncarnationRecord]:
        managed = self.authority.managed
        view = managed._view()
        record = managed._read(view, intent.incarnation.key)
        if (
            record is None
            or record.incarnation != intent.incarnation
            or record.custody != intent.custody
            or self.verify_terminal(intent, view.snapshot) is not True
        ):
            raise _Held(
                "Exact published terminal custody or disposition is unavailable."
            )
        draft = record.draft
        if (
            draft is None
            or draft.state != "settled"
            or draft.proof is None
            or draft.proof.result != intent.pull_request
        ):
            raise _Held(
                "The prior managed PR effect is unresolved or belongs elsewhere."
            )
        self.authority._require("retirement", view, intent.parent, intent.custody)
        return view, record

    def _run(self, intent: RetirementIntent) -> RetirementResult:
        while True:
            view, record = self._current(intent)
            state = record.retirement
            fence = state.fence
            if fence is None:
                self.authority.begin_retirement(
                    intent.incarnation.key, intent.parent, intent.custody
                )
                continue
            if fence != RetirementFence(parent=intent.parent, custody=intent.custody):
                raise _Held(
                    "The current retirement fence belongs to a different intent."
                )
            cursor = state.cleanup
            effects = () if cursor is None else cursor.effects
            if cursor is not None and (cursor.intent, cursor.plan) != (
                intent.digest,
                intent.effects,
            ):
                raise _Held(
                    "A different cleanup intent already owns the terminal fence."
                )
            outstanding = (
                effects[-1] if effects and effects[-1].evidence is None else None
            )
            if outstanding is None and len(effects) == len(intent.effects):
                return RetirementResult(
                    "verified",
                    evidence=tuple(
                        effect.evidence for effect in effects if effect.evidence
                    ),
                )

            kind = outstanding.kind if outstanding else intent.effects[len(effects)]
            pr = self._observe_pr(intent, kind)
            if outstanding is None:
                observed_closed = kind == "close-pr" and pr.state == "closed"
                effect, preconditions = self._propose(
                    intent, fence, kind, observed_closed=observed_closed
                )
                request = self._request(intent, fence, effect)
                if not effect.observe_only:
                    self._qualify(request)
                next_cursor = CleanupCursor(
                    intent=intent.digest,
                    plan=intent.effects,
                    effects=(*effects, effect),
                )
                record, newly_published = self._publish(
                    view, record, next_cursor, preconditions=preconditions
                )
                if not newly_published:
                    continue
            else:
                effect = outstanding
                request = self._request(intent, fence, effect)

            if effect.observe_only:
                receipt = self._settle_observed_close(intent, request)
            elif outstanding is None:
                receipt = self._send(intent, record, request)
            else:
                receipt = self._reconcile(request)
                if isinstance(receipt, ReplayRetirement):
                    if receipt.request != request:
                        raise _Held(
                            "Replay authority does not match the outstanding effect."
                        )
                    receipt = self._send(intent, record, request)

            if receipt is None:
                return RetirementResult("pending", f"Awaiting exact {kind} readback.")
            view, current = self._current(intent)
            if current != record:
                continue
            active = current.retirement.cleanup
            assert active is not None
            evidence = self._evidence(request, receipt)
            settled = effect.model_copy(update={"evidence": evidence})
            successor = active.model_copy(
                update={"effects": (*active.effects[:-1], settled)}
            )
            self._publish(view, current, successor)

    def _observe_pr(
        self, intent: RetirementIntent, kind: CleanupKind
    ) -> PullRequestObservation:
        observed = self.host.observe_pull_request(intent)
        if not isinstance(observed, PullRequestObservation):
            raise _Held("No qualified observation for the bound pull request.")
        if (observed.pull_request, observed.source, observed.target) != (
            intent.pull_request,
            intent.parent,
            intent.incarnation.target,
        ):
            raise _Held(
                "Host PR scope changed; prior host evidence is invalid.",
                invalidate=True,
            )
        proof = intent.delivery
        if proof is not None:
            assert proof.result is not None
            expected = (
                observed.state == "merged" and observed.landed == proof.result.commit
            )
        elif kind == "close-pr":
            expected = observed.state in ("open", "closed")
        else:
            expected = observed.state == "closed"
        if not expected:
            raise _Held(
                "Host PR state differs from the terminal disposition.", invalidate=True
            )
        return observed

    def _propose(
        self,
        intent: RetirementIntent,
        fence: RetirementFence,
        kind: CleanupKind,
        *,
        observed_closed: bool,
    ) -> tuple[CleanupEffect, tuple[ReadExpectation, ...]]:
        if observed_closed:
            return CleanupEffect(kind=kind, observe_only=True), ()
        if kind == "remove-worktree":
            return CleanupEffect(kind=kind), ()
        if kind == "close-pr":
            return CleanupEffect(kind=kind), self._ready(
                intent, self.host.control(fence)
            )
        if (
            intent.retained_source is not None
            and self.host.verify_scrap(intent, intent.retained_source) is not True
        ):
            raise _Held(
                "Scrap recovery is unavailable independently of the source ref."
            )
        control = self.host.control(fence)
        preconditions = self._ready(intent, control)
        assert control is not None
        return CleanupEffect(
            kind=kind, control=control, preconditions=preconditions
        ), preconditions

    def _ready(
        self, intent: RetirementIntent, control: HostControlProof | None
    ) -> tuple[ReadExpectation, ...]:
        result = self.authority.readiness(
            intent.incarnation.key,
            intent.parent,
            intent.custody,
            control,
            self.host.verify_control,
        )
        if result.status != "ready":
            raise _Held(result.reason or "Retirement is held by C84.")
        return result.preconditions

    @staticmethod
    def _request(
        intent: RetirementIntent, fence: RetirementFence, effect: CleanupEffect
    ) -> RetirementRequest:
        identity = sha256(f"{intent.digest}:{effect.kind}".encode()).hexdigest()
        if effect.kind == "close-pr":
            return ClosePullRequest(
                effect_id=identity,
                fence=fence,
                pull_request=intent.pull_request,
                target=intent.incarnation.target,
            )
        if effect.kind == "delete-source":
            assert effect.control is not None
            landed = None
            if intent.delivery is not None:
                assert intent.delivery.result is not None
                landed = intent.delivery.result.commit
            return DeleteSourceRef(
                effect_id=identity,
                parent=intent.parent,
                pull_request=intent.pull_request,
                target=intent.incarnation.target,
                expected_state="merged" if intent.delivery is not None else "closed",
                landed=landed,
                control=effect.control,
                preconditions=effect.preconditions,
            )
        assert intent.worktree is not None
        return RemoveWorktree(
            effect_id=identity,
            key=intent.incarnation.key,
            fence=fence,
            owned=intent.worktree,
        )

    def _qualify(
        self, request: RetirementRequest
    ) -> HostRetirementQualification | None:
        if isinstance(request, RemoveWorktree):
            if self.worktrees.admit(request) is not True:
                raise _Held(
                    "The owning manager has not admitted exact safe worktree removal."
                )
            return None
        proof = self.host.qualify(request)
        if (
            not isinstance(proof, HostRetirementQualification)
            or proof.request != request
        ):
            raise _Unsupported(
                "The exact scoped host retirement effect is unsupported."
            )
        return proof

    def _send(
        self,
        intent: RetirementIntent,
        sent: IncarnationRecord,
        request: RetirementRequest,
    ) -> RetirementReceipt | None:
        qualification = self._qualify(request)
        if isinstance(request, DeleteSourceRef):
            if (
                intent.retained_source is not None
                and self.host.verify_scrap(intent, intent.retained_source) is not True
            ):
                raise _Held("Scrap recovery became unavailable before source deletion.")
            self._ready(intent, request.control)
            self._observe_pr(intent, "delete-source")
        elif isinstance(request, ClosePullRequest):
            self._ready(intent, self.host.control(request.fence))
            observed = self._observe_pr(intent, "close-pr")
            if observed.state == "closed":
                return self._read_receipt(request)

        _, current = self._current(intent)
        if current != sent:
            raise _Held("Published authority changed before retirement send.")
        if isinstance(request, RemoveWorktree):
            self.worktrees.send(request)
        else:
            assert qualification is not None
            self.host.send(request, qualification)
        return self._read_receipt(request)

    def _settle_observed_close(
        self, intent: RetirementIntent, request: RetirementRequest
    ) -> ClosedPullRequest:
        assert isinstance(request, ClosePullRequest)
        observation = self._observe_pr(intent, "close-pr")
        if observation.state != "closed":
            raise _Held(
                "The terminal PR state changed before settlement.", invalidate=True
            )
        return ClosedPullRequest(request=request, observation=observation)

    def _reconcile(
        self, request: RetirementRequest
    ) -> RetirementReceipt | ReplayRetirement | None:
        if isinstance(request, RemoveWorktree):
            return self.worktrees.reconcile(request)
        return self.host.reconcile(request)

    def _read_receipt(self, request: RetirementRequest) -> RetirementReceipt | None:
        observed = self._reconcile(request)
        return None if isinstance(observed, ReplayRetirement) else observed

    @staticmethod
    def _evidence(request: RetirementRequest, receipt: RetirementReceipt) -> str:
        if isinstance(receipt, ClosedPullRequest) and receipt.request == request:
            observed = receipt.observation
            if (
                observed.pull_request,
                observed.source,
                observed.target,
                observed.state,
            ) == (
                receipt.request.pull_request,
                receipt.request.fence.parent,
                receipt.request.target,
                "closed",
            ):
                return observed.evidence
        elif (
            isinstance(receipt, DeletedSourceRef)
            and receipt.request == request
            and receipt.deletion == receipt.request.control.deletion
            and receipt.source_absent is True
        ):
            return receipt.evidence
        elif isinstance(receipt, RemovedWorktree) and receipt.request == request:
            return receipt.evidence
        raise _Held("Retirement readback does not cover the exact dispatched effect.")

    def _publish(
        self,
        view: _View,
        record: IncarnationRecord,
        cursor: CleanupCursor,
        *,
        preconditions: tuple[ReadExpectation, ...] = (),
    ) -> tuple[IncarnationRecord, bool]:
        state = record.retirement.model_copy(update={"cleanup": cursor})
        return self.authority.managed._advance(
            view, record, retirement=state, preconditions=preconditions
        )

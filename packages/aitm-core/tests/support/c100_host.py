"""File-backed external host for the installed C100 workflow witness."""

import json
import os
import subprocess
from collections.abc import Iterator
from contextlib import contextmanager
from fcntl import LOCK_EX, flock
from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import NotRequired, TypedDict

from aitm_core.managed.claims import Effect, EffectClaim
from aitm_core.managed.incarnations import Incarnation
from aitm_core.managed.provision import ProvisionQualification, ProvisionReadback
from aitm_core.models.attempts import SourceSnapshot
from aitm_core.models.common import RefObservation
from aitm_core.models.config import DeliveryTarget
from aitm_core.providers.githost import (
    DeliveryRequest,
    DeliveryResult,
    FetchResult,
    ProtectionRules,
    ProtectResult,
    PublicationIntent,
    PublicationResult,
    RemoteRef,
    ReviewRequest,
    ReviewResult,
)
from aitm_core.providers.managed import (
    ChangeManagedReadiness,
    ManagedPrCoordinates,
    ManagedQualification,
    ManagedRequest,
    ManagedResult,
    MergeManagedPullRequest,
    OrderedManagedDispatch,
    OrderedManagedQualification,
    OrderedManagedReceipt,
    OrderedManagedRequest,
    OrderedScope,
    PushManagedSource,
    RefreshManagedSource,
    RetargetManagedPullRequest,
)
from aitm_core.store.refs import RefIdentity


class _PullRequest(TypedDict):
    incarnation: dict
    target: dict
    target_incarnation: str | None
    draft: bool
    authorization_epoch: int
    landed: str | None


class _MergeFault(TypedDict):
    operation: str
    dispatch: str | None
    hold: bool
    calls: int


class _State(TypedDict):
    lose_next_draft_ack: bool
    merge_fault: NotRequired[_MergeFault]
    provision: dict[str, dict]
    ordered: dict[str, dict]
    prs: dict[str, _PullRequest]


class Host:
    """Persist exact send attribution and move only the disposable bare code refs."""

    name = "fixture"

    def __init__(self, state_path: Path, code_remote: Path):
        self.state_path = state_path
        self.code_remote = code_remote

    def read_state(self) -> _State:
        try:
            return json.loads(self.state_path.read_text())
        except FileNotFoundError:
            return {
                "lose_next_draft_ack": False,
                "provision": {},
                "ordered": {},
                "prs": {},
            }

    @contextmanager
    def _edit(self) -> Iterator[_State]:
        self.state_path.parent.mkdir(parents=True, exist_ok=True)
        with self.state_path.with_suffix(".lock").open("a") as lock:
            flock(lock, LOCK_EX)
            state = self.read_state()
            yield state
            with NamedTemporaryFile(
                mode="w", dir=self.state_path.parent, delete_on_close=False
            ) as next_state:
                json.dump(state, next_state, sort_keys=True)
                next_state.flush()
                os.fsync(next_state.fileno())
                os.replace(next_state.name, self.state_path)

    def arm_draft_ack_loss(self) -> None:
        with self._edit() as state:
            state["lose_next_draft_ack"] = True

    def arm_merge_ack_loss(self, operation: str) -> None:
        with self._edit() as state:
            assert "merge_fault" not in state
            state["merge_fault"] = {
                "operation": operation,
                "dispatch": None,
                "hold": True,
                "calls": 0,
            }

    def release_merge_readback(self, dispatch: str) -> None:
        with self._edit() as state:
            fault = state["merge_fault"]
            assert fault["dispatch"] == dispatch and fault["hold"]
            fault["hold"] = False

    def _git(
        self, *args: str, input_: str | None = None
    ) -> subprocess.CompletedProcess:
        return subprocess.run(
            ["git", "--git-dir", str(self.code_remote), *args],
            capture_output=True,
            text=True,
            input=input_,
            check=False,
        )

    def _commit(self, ref: str) -> str | None:
        result = self._git("rev-parse", "--verify", f"{ref}^{{commit}}")
        return result.stdout.strip() if result.returncode == 0 else None

    def _tree(self, commit: str) -> str | None:
        result = self._git("rev-parse", "--verify", f"{commit}^{{tree}}")
        return result.stdout.strip() if result.returncode == 0 else None

    def _ref_transaction(self, *statements: str) -> None:
        result = self._git("update-ref", "--stdin", input_="\n".join(statements) + "\n")
        if result.returncode:
            raise ConnectionError(
                f"Fixture host ref lease failed: {result.stderr.strip()}"
            )

    def qualify(self, incarnation: Incarnation, policy: str) -> ProvisionQualification:
        return ProvisionQualification(
            repository=incarnation.key.repository,
            mode="same-base",
            policy=policy,
            evidence=("fixture:qualified-provision",),
        )

    def fetch_candidate(self, ref: RemoteRef) -> FetchResult:
        return FetchResult(
            target=ref,
            status="observed",
            observation=RefObservation(
                ref=ref.ref.name,
                remote=ref.remote or ref.repository,
                observed_commit=self._commit(ref.ref.name),
            ),
            evidence=("fixture:bare-ref",),
        )

    def protect_branch(
        self, branch: RemoteRef, rules: ProtectionRules
    ) -> ProtectResult:
        return ProtectResult(target=branch, rules=rules, status="unsupported")

    def publish(self, intent: PublicationIntent) -> PublicationResult:
        return PublicationResult(intent=intent, status="unsupported")

    def observe_delivery(self, request: DeliveryRequest) -> DeliveryResult:
        return DeliveryResult(
            request=request, status="unsupported", evidence=("fixture:ordered-only",)
        )

    def observe_review(self, request: ReviewRequest) -> ReviewResult:
        return ReviewResult(
            request=request, status="unsupported", evidence=("fixture:ordered-only",)
        )

    def file_url(self, ref: RemoteRef, path: str) -> str:
        raise NotImplementedError("The local fixture host has no web surface.")

    def commit_url(self, repository: str, sha: str) -> str:
        raise NotImplementedError("The local fixture host has no web surface.")

    def default_branch(self, repository: str) -> RemoteRef:
        result = self._git("symbolic-ref", "--quiet", "HEAD")
        if result.returncode:
            raise ConnectionError("Fixture bare host has no symbolic default branch.")
        return RemoteRef(repository=repository, ref=RefIdentity(result.stdout.strip()))

    def perform_managed(
        self, request: ManagedRequest, qualification: ManagedQualification
    ) -> ManagedResult:
        return ManagedResult(
            request=request,
            status="unsupported",
            reason="Fixture requires ordered effects.",
        )

    def observe_target(self, incarnation: Incarnation) -> FetchResult:
        target = incarnation.target
        return self.fetch_candidate(
            RemoteRef(repository=target.repository, ref=RefIdentity(target.ref))
        )

    def send_branch(self, incarnation: Incarnation, claim: EffectClaim) -> None:
        receipt = self._provision_receipt(incarnation, claim, "branch")
        with self._edit() as state:
            if receipt.dispatch in state["provision"]:
                raise ConnectionError(
                    "Fixture host already recorded that branch dispatch."
                )
            self._ref_transaction(
                f"verify {incarnation.target.ref} {incarnation.target_base}",
                f"create {incarnation.source.ref} {incarnation.source_head}",
            )
            state["provision"][receipt.dispatch] = receipt.model_dump(mode="json")

    def send_draft(
        self, incarnation: Incarnation, claim: EffectClaim, branch: ProvisionReadback
    ) -> None:
        receipt = self._provision_receipt(incarnation, claim, "draft")
        pr = receipt.drafts[0]
        with self._edit() as state:
            if (
                pr in state["prs"]
                or receipt.dispatch in state["provision"]
                or branch.effect != "branch"
                or branch.incarnation != incarnation
                or state["provision"].get(branch.dispatch)
                != branch.model_dump(mode="json")
            ):
                raise ConnectionError(
                    "Fixture host lost exact branch attribution at draft send."
                )
            self._ref_transaction(
                f"verify {incarnation.source.ref} {incarnation.source_head}",
                f"verify {incarnation.target.ref} {incarnation.target_base}",
            )
            state["prs"][pr] = {
                "incarnation": incarnation.model_dump(mode="json"),
                "target": incarnation.target.model_dump(mode="json"),
                "target_incarnation": incarnation.target_incarnation,
                "draft": True,
                "authorization_epoch": 0,
                "landed": None,
            }
            state["provision"][receipt.dispatch] = receipt.model_dump(mode="json")
            lose_ack = state["lose_next_draft_ack"]
            state["lose_next_draft_ack"] = False
        if lose_ack:
            raise ConnectionError(
                "Fixture host lost the draft response after recording it."
            )

    @staticmethod
    def _provision_receipt(
        incarnation: Incarnation, claim: EffectClaim, effect: Effect
    ) -> ProvisionReadback:
        if (
            claim.state != "sent"
            or claim.effect != effect
            or claim.identity != incarnation.claim_identity(effect)
            or claim.dispatch is None
        ):
            raise ConnectionError(
                "Fixture host requires the exact sent provision claim."
            )
        draft = effect == "draft"
        return ProvisionReadback(
            effect=effect,
            incarnation=incarnation,
            claim=claim.identity,
            dispatch=claim.dispatch,
            protected=True,
            drafts=(str(incarnation.key.story),) if draft else (),
            draft=draft,
            evidence=f"fixture:{effect}:{claim.dispatch}",
        )

    def observe(
        self, incarnation: Incarnation, claim: EffectClaim
    ) -> ProvisionReadback | None:
        payload = self.read_state()["provision"].get(claim.dispatch)
        if payload is None:
            return None
        receipt = ProvisionReadback.model_validate_json(json.dumps(payload))
        if (receipt.incarnation, receipt.effect, receipt.claim, receipt.dispatch) == (
            incarnation,
            claim.effect,
            claim.identity,
            claim.dispatch,
        ):
            return receipt
        return None

    def coordinates(self, incarnation: Incarnation) -> ManagedPrCoordinates | None:
        pr = str(incarnation.key.story)
        binding = self.read_state()["prs"].get(pr)
        if binding is None:
            return None
        origin = Incarnation.model_validate(binding["incarnation"])
        if (origin.key, origin.source, origin.identity) != (
            incarnation.key,
            incarnation.source,
            incarnation.identity,
        ):
            return None
        return self._coordinates(pr, origin, binding)

    def _coordinates(
        self, pr: str, origin: Incarnation, binding: _PullRequest
    ) -> ManagedPrCoordinates | None:
        target = DeliveryTarget.model_validate(binding["target"])
        source_head = self._commit(origin.source.ref)
        target_base = self._commit(target.ref)
        source_tree = self._tree(source_head) if source_head is not None else None
        if source_head is None or source_tree is None or target_base is None:
            return None
        return ManagedPrCoordinates(
            source=SourceSnapshot(commit=source_head, tree=source_tree),
            target=target,
            target_base=target_base,
            pull_request=pr,
            draft=binding["draft"],
            target_incarnation=binding["target_incarnation"],
            authorization_epoch=binding["authorization_epoch"],
        )

    @staticmethod
    def _order_binding(
        state: _State, scope: OrderedScope
    ) -> tuple[Incarnation, _PullRequest] | None:
        pr = scope.expected.pull_request
        binding = state["prs"].get(pr)
        if binding is None or pr != str(scope.story):
            return None
        origin = Incarnation.model_validate(binding["incarnation"])
        if (origin.key.role, origin.source, origin.identity) != (
            scope.role,
            scope.source,
            scope.incarnation,
        ):
            return None
        return origin, binding

    def qualify_ordered(
        self, request: OrderedManagedRequest, digest: str
    ) -> OrderedManagedQualification | None:
        scope = request.scope
        if (
            scope.capability_version != 1
            or self._order_binding(self.read_state(), scope) is None
        ):
            return None
        return OrderedManagedQualification(
            provider=scope.provider,
            repository=scope.source.repository,
            route=request.route,
            version=scope.capability_version,
            intent=digest,
            evidence=("fixture:qualified-ordered-host",),
        )

    def dispatch_ordered(
        self, send: OrderedManagedDispatch, qualification: OrderedManagedQualification
    ) -> None:
        fault = self.read_state().get("merge_fault")
        if (
            isinstance(send.request, MergeManagedPullRequest)
            and fault is not None
            and fault["operation"] == send.request.scope.operation_id
        ):
            # Count attempts before duplicate refusal. Receipt identity alone
            # cannot distinguish an accidental repeated provider invocation.
            with self._edit() as state:
                state["merge_fault"]["calls"] += 1
        request = send.request
        scope = request.scope
        expected = scope.expected
        with self._edit() as state:
            match = self._order_binding(state, scope)
            if match is None or not qualification.matches(request, send.intent):
                raise ConnectionError(
                    "Fixture host has no exact qualified order binding."
                )
            origin, binding = match
            if (
                send.dispatch in state["ordered"]
                or binding["landed"] is not None
                or self._coordinates(expected.pull_request, origin, binding) != expected
            ):
                raise ConnectionError(
                    "Fixture host ordered coordinates changed before send."
                )
            receipt = self._apply(send, binding)
            state["ordered"][send.dispatch] = receipt.model_dump(mode="json")
            fault = state.get("merge_fault")
            lose_ack = (
                isinstance(request, MergeManagedPullRequest)
                and fault is not None
                and fault["operation"] == scope.operation_id
                and fault["dispatch"] is None
            )
            if lose_ack:
                assert fault is not None
                fault["dispatch"] = send.dispatch
        if lose_ack:
            raise ConnectionError(
                "Fixture host lost the merge response after recording it."
            )

    def _apply(
        self, send: OrderedManagedDispatch, binding: _PullRequest
    ) -> OrderedManagedReceipt:
        request = send.request
        scope = request.scope
        expected = scope.expected
        source = f"verify {scope.source.ref} {expected.source.commit}"
        target = f"verify {expected.target.ref} {expected.target_base}"
        extra: list[str] = []
        updates = {}
        landed = None
        hold = scope.hold
        if hold is not None and request.route in ("ready", "merge"):
            if hold.decision == "hold" or (
                hold.decision == "repair"
                and (hold.repair_pull_request, hold.repair_head)
                != (expected.pull_request, expected.source.commit)
            ):
                raise ConnectionError(
                    "Fixture host protected-default hold blocks this send."
                )
        if isinstance(
            request, (PushManagedSource, RefreshManagedSource, MergeManagedPullRequest)
        ):
            if self._commit(request.result.commit) != request.result.commit or (
                self._tree(request.result.commit) != request.result.tree
            ):
                raise ConnectionError("Fixture host lacks the exact commit and tree.")
        if isinstance(request, (PushManagedSource, RefreshManagedSource)):
            source = f"update {scope.source.ref} {request.result.commit} {expected.source.commit}"
            updates = {
                "source": request.result,
                "authorization_epoch": expected.authorization_epoch + 1,
            }
        elif isinstance(request, ChangeManagedReadiness):
            updates = {"draft": request.route == "redraft"}
        elif isinstance(request, RetargetManagedPullRequest):
            extra.append(f"verify {request.destination.ref} {request.destination_base}")
            updates = {
                "target": request.destination,
                "target_base": request.destination_base,
                "target_incarnation": request.destination_incarnation,
                "authorization_epoch": expected.authorization_epoch + 1,
            }
        else:
            assert isinstance(request, MergeManagedPullRequest)
            landed = request.result
            target = (
                f"update {expected.target.ref} {landed.commit} {expected.target_base}"
            )
            updates = {"target_base": landed.commit}
        coordinates = expected.model_copy(update=updates)
        receipt = OrderedManagedReceipt(
            send=send,
            coordinates=coordinates,
            evidence=(f"fixture:ordered:{send.dispatch}",),
            landed=landed,
            source_retained=True if landed is not None else None,
        )
        self._ref_transaction(source, target, *extra)
        binding.update(
            target=coordinates.target.model_dump(mode="json"),
            target_incarnation=coordinates.target_incarnation,
            draft=coordinates.draft,
            authorization_epoch=coordinates.authorization_epoch,
            landed=landed.commit if landed is not None else None,
        )
        return receipt

    def observe_ordered(
        self, request: OrderedManagedRequest, claim: str, dispatch: str
    ) -> OrderedManagedReceipt | None:
        state = self.read_state()
        fault = state.get("merge_fault")
        if fault is not None and fault["dispatch"] == dispatch and fault["hold"]:
            return None
        payload = state["ordered"].get(dispatch)
        if payload is None:
            return None
        receipt = OrderedManagedReceipt.model_validate_json(json.dumps(payload))
        if (receipt.send.request, receipt.send.claim, receipt.send.dispatch) == (
            request,
            claim,
            dispatch,
        ):
            return receipt
        return None

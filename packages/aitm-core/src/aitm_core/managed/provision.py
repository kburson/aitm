"""Resume separately published managed branch and draft creation claims."""

from collections.abc import Callable
from dataclasses import dataclass, replace
from hashlib import sha256
from typing import Literal, Protocol

from aitm_core.decomposition import DecompositionUnavailable
from aitm_core.events import UnavailableReducer, core_reducers, fold
from aitm_core.machine.preparation import (
    BINDING_PREPARATION,
    PreparationIntent,
    PreparationPort,
    PreparationReceipt,
)
from aitm_core.managed.claims import (
    Custody,
    Effect,
    EffectClaim,
    EffectProof,
    ManagedConflict,
)
from aitm_core.managed.incarnations import (
    Incarnation,
    IncarnationRecord,
    ManagedAuthority,
    ManagedPublicationPending,
    ResourceKey,
    _SourceOwner,
    _View,
)
from aitm_core.managed.retirement_fence import (
    Dependent,
    ParentResource,
    RetirementAuthority,
)
from aitm_core.managed.targets import TargetUnavailable, pin_target_parent
from aitm_core.models.common import LocalOutcome, PublicationOutcome
from aitm_core.models.config import Name, Oid
from aitm_core.models.events import DIGEST, EventActor
from aitm_core.models.lifecycle import LifecycleState
from aitm_core.models.operations import (
    AuthorityOrigin,
    BlobWrite,
    FinalizationIntent,
    Operation,
    OperationCategory,
    OperationFact,
    OperationOwner,
    ReadExpectation,
    RelatedWriteSet,
    WriteAuthorization,
    story_event_path,
)
from aitm_core.providers.githost import FetchResult
from aitm_core.services import ServicePorts, UnavailablePort, backend, mutate
from aitm_core.store.backend import Snapshot
from aitm_core.store.objects import GitCommandError
from aitm_core.store.publication import PublicationStatus, Publisher


@dataclass(frozen=True, slots=True)
class ProvisionRequest:
    incarnation: Incarnation
    custody: Custody
    bootstrap: str | None = None
    parent_key: ResourceKey | None = None
    preparation: PreparationIntent | None = None
    preconditions: tuple[ReadExpectation, ...] = ()
    workflow_digest: str | None = None


class ProvisionQualification(OperationFact):
    repository: Name
    mode: Literal["same-base", "ahead-only"]
    policy: DIGEST
    evidence: tuple[Name, ...]


class BootstrapProvenance(OperationFact):
    commit: Oid
    parent: Oid
    unchanged_tree: Oid
    principal: Name
    purpose: Literal["provisioning"] = "provisioning"


class ProvisionReadback(OperationFact):
    """The host observed the exact effect and attributes it to its claimed dispatch."""

    effect: Effect
    incarnation: Incarnation
    claim: DIGEST
    dispatch: Name
    protected: bool
    drafts: tuple[Name, ...] = ()
    draft: bool = False
    evidence: Name

    @property
    def content(self) -> bytes:
        return self.model_dump_json().encode()

    @property
    def digest(self) -> str:
        return sha256(self.content).hexdigest()

    @property
    def path(self) -> str:
        return _receipt_path(self.incarnation, self.effect, self.claim, self.dispatch)


class ProvisionHost(Protocol):
    def qualify(
        self, incarnation: Incarnation, policy: str
    ) -> ProvisionQualification | None: ...

    def observe_target(self, incarnation: Incarnation) -> FetchResult | None: ...

    def send_branch(self, incarnation: Incarnation, claim: EffectClaim) -> None:
        """Create only the branch using the exact expected host and dispatch fences."""
        ...

    def send_draft(
        self, incarnation: Incarnation, claim: EffectClaim, branch: ProvisionReadback
    ) -> None:
        """Create only the draft for the exact current branch and declared target."""
        ...

    def observe(
        self, incarnation: Incarnation, claim: EffectClaim
    ) -> ProvisionReadback | EffectProof | None:
        """Observe exact attribution or qualified evidence permitting safe replay."""
        ...


@dataclass(frozen=True, slots=True)
class ProvisionResult:
    status: Literal["verified", "pending", "refused", "unsupported"]
    reason: str | None = None
    branch: ProvisionReadback | None = None
    draft: ProvisionReadback | None = None
    bootstrap: BootstrapProvenance | None = None
    provenance: str | None = None
    operation_id: str | None = None
    recovery_ref: str | None = None
    reads: tuple[ReadExpectation, ...] = ()

    @property
    def pull_request(self) -> str | None:
        return self.draft.drafts[0] if self.draft is not None else None

    @property
    def evidence(self) -> tuple[str, ...]:
        if self.status != "verified":
            return ()
        assert self.provenance and self.branch is not None and self.draft is not None
        return self.provenance, self.branch.path, self.draft.path


class _ProvisionIntent(OperationFact):
    schema_version: Literal["aitm.provisioning/v1"] = "aitm.provisioning/v1"
    incarnation: Incarnation
    qualification: ProvisionQualification
    bootstrap: BootstrapProvenance | None = None

    @property
    def path(self) -> str:
        return provision_intent_path(self.incarnation)


def provision_intent_path(incarnation: Incarnation) -> str:
    digest = sha256(incarnation.model_dump_json().encode()).hexdigest()
    return _path(incarnation.key.story, f"intent-{digest}")


@dataclass(frozen=True, slots=True)
class _Scope:
    view: _View
    pins: tuple[ReadExpectation, ...]
    parent: ResourceKey | None
    reuse: bool = False


@dataclass(frozen=True, slots=True)
class _ParentLink:
    resource: ParentResource
    dependent: Dependent
    receipts: tuple[ReadExpectation, ...]


class _Refusal(ValueError):
    pass


class _Unsupported(ValueError):
    pass


def _path(story: int, name: str) -> str:
    root = story_event_path(story).removesuffix("events.jsonl")
    return f"{root}evidence/provisioning/{name}.json"


def _receipt_path(
    resource: Incarnation, effect: Effect, claim: str, dispatch: str
) -> str:
    identity = sha256(f"{claim}\0{dispatch}".encode()).hexdigest()
    return _path(resource.key.story, f"{effect}-{identity}")


def _same_observed_effect(
    observed: ProvisionReadback | EffectProof | None, retained: ProvisionReadback
) -> bool:
    return isinstance(observed, ProvisionReadback) and observed.model_dump(
        exclude={"evidence"}
    ) == retained.model_dump(exclude={"evidence"})


def _expectation(path: str, content: bytes | None) -> ReadExpectation:
    return ReadExpectation(
        path=path, digest=sha256(content).hexdigest() if content is not None else None
    )


def _readback_matches(
    incarnation: Incarnation, claim: EffectClaim, evidence: ProvisionReadback
) -> bool:
    return (
        evidence.incarnation == incarnation
        and evidence.effect == claim.effect
        and evidence.claim == claim.identity
        and evidence.dispatch == claim.dispatch
        and evidence.protected
        and (
            (not evidence.drafts and not evidence.draft)
            if claim.effect == "branch"
            else (len(evidence.drafts) == 1 and evidence.draft)
        )
    )


def read_provision_readback(
    record: IncarnationRecord,
    effect: Effect,
    read: Callable[[str], bytes | None],
) -> ProvisionReadback:
    """Read the retained C83 receipt bound to the exact settled effect."""
    claim = getattr(record, effect)
    if claim is None or claim.state != "settled" or claim.proof is None:
        raise ManagedConflict(f"The {effect} has no durable verified association.")
    path = _receipt_path(
        record.incarnation, effect, claim.identity, claim.proof.dispatch
    )
    content = read(path)
    if content is None:
        raise ManagedConflict(f"The published {effect} readback is unavailable.")
    receipt = ProvisionReadback.model_validate_json(content)
    if (
        receipt.path != path
        or receipt.content != content
        or not _readback_matches(record.incarnation, claim, receipt)
        or ProvisioningService._proof(receipt) != claim.proof
    ):
        raise ManagedConflict(
            f"The published {effect} does not match its claimed dispatch."
        )
    return receipt


class ProvisioningService:
    """Apply C81's custody and C84's parent ordering at the staged host boundary."""

    def __init__(
        self,
        managed: ManagedAuthority,
        host: ProvisionHost,
        authorize: Callable[[ProvisionRequest, Snapshot, str], bool],
        *,
        retirement: RetirementAuthority | None = None,
    ) -> None:
        if (
            retirement is not None
            and retirement.managed.installation != managed.installation
        ):
            raise ValueError("retirement and provisioning must use one installation")
        self.managed = managed
        self.host = host
        self.authorize = authorize
        self.retirement = retirement

    def _blob(self, view: _View, path: str) -> bytes | None:
        return self.managed.repo.read_blobs(view.snapshot.tree, (path,))[path]

    def _scope(self, request: ProvisionRequest) -> _Scope:
        incarnation = request.incarnation
        view = self.managed._view()
        if (
            request.workflow_digest is not None
            and view.workflow_digest != request.workflow_digest
        ):
            raise ManagedConflict("The committed provisioning workflow changed.")
        if (
            incarnation.key.repository != self.managed.installation.code_repository
            or request.custody.kind == "terminal"
            or self.authorize(request, view.snapshot, view.policy) is not True
        ):
            raise _Refusal("The caller lacks current provisioning authority.")
        path = story_event_path(incarnation.key.story)
        raw = self._blob(view, path)
        state = fold((raw or b"").splitlines(keepends=True), core_reducers())
        story = state.domains.get("lifecycle")
        if state.story_id != incarnation.key.story or not isinstance(
            story, LifecycleState
        ):
            raise _Refusal("An exact graduated story is required.")
        if story.workflow_state.terminal:
            raise _Refusal("A terminal story cannot provision a new resource.")
        if story.delivery_target is None:
            raise ManagedConflict("The story has no explicit delivery target.")
        if story.delivery_target != incarnation.target:
            raise _Refusal(
                "The request differs from the effective literal delivery target."
            )
        backfill = story.target_backfill
        if backfill is not None and (
            backfill.source != incarnation.source
            or backfill.target_incarnation != incarnation.target_incarnation
            or backfill.source_incarnation not in (None, incarnation.identity)
        ):
            raise _Refusal("The request differs from the accepted target association.")

        owner_path = _SourceOwner(
            source=incarnation.target, key=incarnation.key, incarnation="lookup"
        ).path
        stored = self._blob(view, owner_path)
        pins = [_expectation(path, raw), _expectation(owner_path, stored)]
        parent_key = None
        parent_record = None
        if stored is not None:
            owner = _SourceOwner.model_validate_json(stored)
            if (
                owner.source != incarnation.target
                or owner.incarnation != incarnation.target_incarnation
                or request.parent_key not in (None, owner.key)
                or owner.key.story == incarnation.key.story
            ):
                raise _Refusal(
                    "The declared managed parent differs from literal host ownership."
                )
            parent_key = owner.key
            parent_record = self.managed._read(view, parent_key)
            if parent_record is None or parent_record.custody.kind == "terminal":
                raise ManagedConflict(
                    "The exact active parent reservation is unavailable."
                )
        elif (
            incarnation.target_incarnation is not None or request.parent_key is not None
        ):
            raise ManagedConflict(
                "The declared parent resource has not been provisioned."
            )

        store = backend(self.managed.repo, self.managed.installation.store)
        own = self.managed._read(view, incarnation.key)
        parent_reads, integration_source = pin_target_parent(
            store,
            view.snapshot,
            view.policy,
            incarnation.key.story,
            incarnation.target,
            story,
            own,
            parent_record,
            requires_source_reservation=False,
        )
        pins.extend((*parent_reads, *request.preconditions))
        intent = request.preparation
        reuse = False
        if intent is not None:
            reuse = self._check_preparation(
                request,
                intent,
                view,
                story,
                integration_source is not None
                and not integration_source.requires_absence,
            )
            pins.extend((*intent.reads, intent.retained_read))
        self._check_pins(view, tuple(pins))
        return _Scope(view, tuple(dict.fromkeys(pins)), parent_key, reuse)

    def _check_preparation(
        self,
        request: ProvisionRequest,
        intent: PreparationIntent,
        view: _View,
        story: LifecycleState,
        existing_integration: bool,
    ) -> bool:
        resource = request.incarnation
        scope = intent.scope
        if (
            scope.store != view.snapshot.store
            or scope.policy != view.policy
            or scope.story != resource.key.story
            or scope.workflow != story.workflow_state
            or scope.owner.binding is None
            or scope.owner.extension is not None
            or scope.attempt is None
            or (
                request.custody.kind == "session"
                and (
                    request.custody.principal
                    not in (scope.owner.binding, scope.owner.actor.session)
                    or request.custody.generation != scope.owner.generation
                    or request.custody.attempt != scope.attempt
                )
            )
            or scope.target != resource.target
            or scope.branch != resource.source.ref
            or scope.source is None
            or (
                scope.source.commit != resource.source_head and not existing_integration
            )
            or self.managed.repo.commit_tree_oid(scope.source.commit)
            != scope.source.tree
            or not any(
                action.identifier == BINDING_PREPARATION.id
                and action.version == BINDING_PREPARATION.version
                for action in intent.actions
            )
        ):
            raise _Refusal(
                "The retained transition preparation names different coordinates."
            )
        return scope.source.commit != resource.source_head

    def _check_pins(self, view: _View, pins: tuple[ReadExpectation, ...]) -> None:
        blobs = self.managed.repo.read_blobs(
            view.snapshot.tree, tuple(dict.fromkeys(pin.path for pin in pins))
        )
        if any(_expectation(pin.path, blobs[pin.path]) != pin for pin in pins):
            raise ManagedConflict("Provisioning inputs changed before dispatch.")

    def _check_target(self, incarnation: Incarnation) -> None:
        actual = self.host.observe_target(incarnation)
        if not isinstance(actual, FetchResult):
            raise ManagedConflict("The literal target has no qualified observation.")
        actual = FetchResult.model_validate(actual)
        if (
            actual.target.repository != incarnation.target.repository
            or actual.target.ref.name != incarnation.target.ref
        ):
            raise _Refusal(
                "The observed host target is different from the declared target."
            )
        if (
            actual.observation is None
            or actual.observation.observed_commit != incarnation.target_base
            or not actual.evidence
        ):
            raise ManagedConflict(
                "The literal target is absent, changed or unverified."
            )

    def _parent_link(
        self, request: ProvisionRequest, scope: _Scope
    ) -> _ParentLink | None:
        if scope.parent is None:
            return None
        if self.retirement is None:
            raise ManagedConflict("The managed parent admission route is unavailable.")
        incarnation = request.incarnation
        record = self.managed._read(scope.view, scope.parent)
        if record is None or record.settled_branch_proof is None:
            raise ManagedConflict(
                "The parent lacks verified managed branch provenance."
            )
        branch = self._retained_readback(scope.view, record, "branch")
        proof = self._retained_readback(scope.view, record, "draft")
        if not _same_observed_effect(
            self.host.observe(record.incarnation, record.draft), proof
        ):
            raise ManagedConflict("The parent draft association is no longer current.")
        head = ParentResource(
            source=incarnation.target,
            incarnation=incarnation.target_incarnation,
            head=incarnation.target_base,
        )
        dependent = Dependent(
            story=incarnation.key.story,
            resource=incarnation.identity,
            operation=incarnation.operation,
            route="provision",
        )
        return _ParentLink(
            head,
            dependent,
            (
                _expectation(branch.path, branch.content),
                _expectation(proof.path, proof.content),
            ),
        )

    def _parent(
        self,
        request: ProvisionRequest,
        scope: _Scope,
        *,
        reserved: IncarnationRecord | None = None,
    ) -> tuple[ReadExpectation, ...]:
        link = self._parent_link(request, scope)
        if link is None:
            return ()
        assert self.retirement is not None and scope.parent is not None
        if reserved is not None:
            self.retirement.admit(
                scope.parent,
                link.resource,
                link.dependent,
                request.custody,
                preconditions=tuple(
                    dict.fromkeys(
                        (
                            *scope.pins,
                            *link.receipts,
                            *self._reservation_pins(scope.view, reserved),
                        )
                    )
                ),
            )
        return (
            *link.receipts,
            *self.retirement.admission_preconditions(
                scope.parent,
                link.resource,
                link.dependent,
                request.custody,
            ),
        )

    def _intent(self, request: ProvisionRequest, scope: _Scope) -> _ProvisionIntent:
        resource = request.incarnation
        qualification = self.host.qualify(resource, scope.view.policy)
        if (
            not isinstance(qualification, ProvisionQualification)
            or qualification.repository != resource.key.repository
            or qualification.policy != scope.view.policy
            or not qualification.evidence
        ):
            raise _Unsupported(
                "The host has no current scoped provisioning qualification."
            )
        provisional = _ProvisionIntent(
            incarnation=resource, qualification=qualification
        )
        raw = self._retained_bytes(scope.view, provisional.path)
        retained = (
            _ProvisionIntent.model_validate_json(raw) if raw is not None else None
        )
        if retained is not None and (
            retained.incarnation != resource
            or retained.qualification.repository != qualification.repository
            or retained.qualification.policy != qualification.policy
            or retained.qualification.mode != qualification.mode
            or not retained.qualification.evidence
        ):
            raise ManagedConflict(
                "The current host qualification differs from retained authority."
            )
        bootstrap = None
        if qualification.mode == "same-base":
            if (
                request.bootstrap is not None
                or resource.source_head != resource.target_base
            ):
                raise _Refusal(
                    "The same-base route requires the literal target commit."
                )
        else:
            repo = self.managed.repo
            if (
                request.bootstrap is None
                or request.bootstrap != resource.source_head
                or repo.commit_header_parents(resource.source_head)
                != (resource.target_base,)
            ):
                raise _Refusal(
                    "Bootstrap requires the exact upstream as its sole parent."
                )
            tree = repo.commit_tree_oid(resource.target_base)
            if repo.commit_tree_oid(resource.source_head) != tree:
                raise _Refusal("The bootstrap commit changes the upstream tree.")
            principal = request.custody.principal
            if retained is not None:
                if retained.bootstrap is None:
                    raise ManagedConflict(
                        "The retained source was not a qualified bootstrap."
                    )
                principal = retained.bootstrap.principal
            bootstrap = BootstrapProvenance(
                commit=resource.source_head,
                parent=resource.target_base,
                unchanged_tree=tree,
                principal=principal,
            )
        if retained is not None:
            if retained.bootstrap != bootstrap:
                raise ManagedConflict(
                    "The retained bootstrap differs from the exact Git object."
                )
            return retained
        return provisional.model_copy(update={"bootstrap": bootstrap})

    def _retained_bytes(self, view: _View, path: str) -> bytes | None:
        shared = self._blob(view, path)
        if shared is not None:
            return shared
        repo = self.managed.repo
        local = repo.tip()
        if local.revision == view.snapshot.revision:
            return None
        return repo.read_blobs(local.tree, (path,))[path]

    def _publish(
        self, view: _View, path: str, content: bytes, pins: tuple[ReadExpectation, ...]
    ) -> None:
        prior = self._blob(view, path)
        if prior is not None:
            if prior != content:
                raise ManagedConflict("The exact retained provisioning record changed.")
            return
        repo = self.managed.repo
        all_pins = tuple(dict.fromkeys((*pins, _expectation(path, None))))
        self._check_pins(view, all_pins)
        change = RelatedWriteSet(
            read_set=all_pins, writes=(BlobWrite(path=path, content=content),)
        )
        owner = OperationOwner(actor=EventActor(kind="tool", harness="core-provision"))
        key = sha256((path + "\0" + view.policy).encode() + content).hexdigest()
        operation = Operation(
            operation_id=f"managed-provision:{key}",
            owner=owner,
            policy_digest=view.policy,
            category=OperationCategory.NORMAL,
            intent=FinalizationIntent(
                kind="core.managed.provisioning-record",
                version=1,
                related_preconditions=all_pins,
                payload=content,
            ),
            change=change,
        )

        def authorize(candidate, requested):
            return WriteAuthorization(
                allowed=candidate == owner and requested == change,
                origin=AuthorityOrigin.REGISTERED,
            )

        ports = ServicePorts(write_authorization=authorize)
        if (
            repo.tip().revision != view.snapshot.revision
            and repo.read_blobs(repo.tip().tree, (path,))[path] == content
        ):
            publisher = Publisher(self.managed.installation, ports)
            retained = publisher.request(operation.operation_id)
            if retained != operation:
                raise ManagedConflict(
                    "The pending record lacks its exact current authority."
                )
            result = publisher.publish(operation.operation_id)
            if result.status is not PublicationStatus.PUBLISHED:
                raise ManagedPublicationPending(
                    operation.operation_id, result.recovery_ref
                )
        else:
            result = mutate(
                self.managed.installation, operation, view.snapshot, ports=ports
            ).command
            if result.local != LocalOutcome.COMPLETED:
                raise ManagedConflict("The provisioning record could not be committed.")
            if result.publication != PublicationOutcome.VERIFIED:
                raise ManagedPublicationPending(result.operation_id, result.recovery)

    def _retained_readback(
        self, view: _View, record: IncarnationRecord, effect: Effect
    ) -> ProvisionReadback:
        return read_provision_readback(
            record, effect, lambda path: self._blob(view, path)
        )

    @staticmethod
    def _proof(receipt: ProvisionReadback) -> EffectProof:
        return EffectProof(
            kind="adopted",
            claim=receipt.claim,
            dispatch=receipt.dispatch,
            evidence=receipt.evidence,
            result=receipt.incarnation.source.ref
            if receipt.effect == "branch"
            else receipt.drafts[0],
            receipt_digest=receipt.digest,
        )

    def _effect(
        self, request: ProvisionRequest, intent: _ProvisionIntent, effect: Effect
    ) -> ProvisionReadback:
        resource = request.incarnation
        key, custody = resource.key, request.custody
        claim = self.managed.prepare(key, custody, effect)
        if claim.state == "prepared":
            scope = self._scope(request)
            if scope.view.policy != intent.qualification.policy:
                raise ManagedConflict("Provisioning policy changed before dispatch.")
            self._check_target(resource)
            intent_raw = intent.model_dump_json().encode()
            if self._blob(scope.view, intent.path) != intent_raw:
                raise ManagedConflict(
                    "Verified shared provisioning intent is unavailable."
                )
            pins = (
                *scope.pins,
                _expectation(intent.path, intent_raw),
                *self._parent(request, scope),
            )
            if effect == "branch":
                send = self.host.send_branch
            else:
                current = self.managed._read(scope.view, key)
                if current is None:
                    raise ManagedConflict(
                        "The managed source reservation is unavailable."
                    )
                branch = self._retained_readback(scope.view, current, "branch")
                pins = (*pins, _expectation(branch.path, branch.content))
                if not _same_observed_effect(
                    self.host.observe(resource, current.branch), branch
                ):
                    raise ManagedConflict(
                        "The draft requires the current qualified branch."
                    )

                def send(incarnation, claim):
                    self.host.send_draft(incarnation, claim, branch)

            self.managed.dispatch(
                key,
                custody,
                effect,
                send,
                preconditions=tuple(dict.fromkeys(pins)),
                workflow_digest=request.workflow_digest,
                policy_digest=intent.qualification.policy,
            )

        view = self.managed._view()
        current = self.managed._require(view, key, custody, "reconcile")
        claim = getattr(current, effect)
        if claim is None or claim.state == "prepared":
            raise ManagedConflict(
                f"The {effect} has no exact published send to reconcile."
            )
        actual = self.host.observe(resource, claim)
        if claim.state == "settled":
            retained = self._retained_readback(view, current, effect)
            if not _same_observed_effect(actual, retained):
                raise ManagedConflict(
                    f"Current {effect} observation does not match its durable association."
                )
            return retained

        if isinstance(actual, EffectProof) and actual.kind != "adopted":
            self.managed.reconcile(
                key,
                custody,
                effect,
                actual,
                lambda inc, sent, proof: self.host.observe(inc, sent) == proof,
            )
            raise ManagedConflict(f"The {effect} can resume under the same claim.")
        if not isinstance(actual, ProvisionReadback) or not _readback_matches(
            resource, claim, actual
        ):
            raise ManagedConflict(f"The {effect} outcome is unverified or ambiguous.")

        prior = self._retained_bytes(view, actual.path)
        if prior is not None:
            retained = ProvisionReadback.model_validate_json(prior)
            if retained.content != prior or not _same_observed_effect(actual, retained):
                raise ManagedConflict(
                    f"The prior {effect} readback differs from current observation."
                )
            actual = retained
        story = story_event_path(key.story)
        self._publish(
            view,
            actual.path,
            actual.content,
            (
                _expectation(story, self._blob(view, story)),
                _expectation(current.path, self._blob(view, current.path)),
            ),
        )
        self.managed.reconcile(
            key,
            custody,
            effect,
            self._proof(actual),
            lambda inc, sent, proof: (
                _same_observed_effect(self.host.observe(inc, sent), actual)
                and self._blob(self.managed._view(), actual.path) == actual.content
            ),
        )
        return actual

    def _reuse(self, request: ProvisionRequest, scope: _Scope) -> ProvisionResult:
        """Read an integration branch's current head without changing creation proof."""
        resource = request.incarnation
        current = self.managed._require(
            scope.view, resource.key, request.custody, "reconcile"
        )
        if current.incarnation != resource or current.retirement.fence is not None:
            raise ManagedConflict(
                "The original integration reservation has changed or is retiring."
            )
        branch = self._retained_readback(scope.view, current, "branch")
        draft = self._retained_readback(scope.view, current, "draft")
        qualification = self.host.qualify(resource, scope.view.policy)
        if (
            not isinstance(qualification, ProvisionQualification)
            or qualification.repository != resource.key.repository
            or qualification.policy != scope.view.policy
            or not qualification.evidence
        ):
            raise _Unsupported(
                "The host has no current scoped provisioning qualification."
            )
        path = _ProvisionIntent(incarnation=resource, qualification=qualification).path
        raw = self._blob(scope.view, path)
        if raw is None:
            raise ManagedConflict(
                "The original integration provisioning intent is unavailable."
            )
        original = _ProvisionIntent.model_validate_json(raw)
        if (
            original.path != path
            or original.incarnation != resource
            or original.qualification.policy != qualification.policy
            or original.qualification.mode != qualification.mode
            or not original.qualification.evidence
            or (
                request.bootstrap is not None
                and (
                    original.bootstrap is None
                    or original.bootstrap.commit != request.bootstrap
                )
            )
        ):
            raise ManagedConflict(
                "The retained integration provenance differs from current authority."
            )

        assert (
            request.preparation is not None
            and request.preparation.scope.source is not None
        )
        if self.retirement is None:
            raise ManagedConflict(
                "Current integration branch attribution is unavailable."
            )
        share = ParentResource(
            source=resource.source,
            incarnation=resource.identity,
            head=request.preparation.scope.source.commit,
        )
        live, retained = self.retirement._checked_parent(resource.key, share)
        if (
            live != scope.view
            or retained != current
            or not _same_observed_effect(
                self.host.observe(resource, current.draft), draft
            )
        ):
            raise ManagedConflict(
                "The integration branch or draft is no longer current."
            )
        parent_pins = self._parent(request, scope)
        if self._scope(request) != scope:
            raise ManagedConflict(
                "Integration pickup authority changed during observation."
            )
        return self._verified_proof(
            scope, current, original, branch, draft, parent_pins
        )

    def _reservation_pins(
        self, view: _View, current: IncarnationRecord
    ) -> tuple[ReadExpectation, ...]:
        successor = current.model_copy(update={"revision": current.revision + 1})
        ownership = _SourceOwner.from_incarnation(current.incarnation)
        revision = self._blob(view, current.path)
        owner = self._blob(view, ownership.path)
        if revision is None or owner is None:
            raise ManagedConflict("Verified managed resource authority is unavailable.")
        return (
            _expectation(current.path, revision),
            _expectation(successor.path, None),
            _expectation(ownership.path, owner),
        )

    def _verified_proof(
        self,
        scope: _Scope,
        current: IncarnationRecord,
        intent: _ProvisionIntent,
        branch: ProvisionReadback,
        draft: ProvisionReadback,
        parent_pins: tuple[ReadExpectation, ...],
    ) -> ProvisionResult:
        reads = tuple(
            dict.fromkeys(
                (
                    *scope.pins,
                    *parent_pins,
                    *self._reservation_pins(scope.view, current),
                    _expectation(intent.path, intent.model_dump_json().encode()),
                    _expectation(branch.path, branch.content),
                    _expectation(draft.path, draft.content),
                )
            )
        )
        self._check_pins(scope.view, reads)
        return ProvisionResult(
            "verified",
            branch=branch,
            draft=draft,
            bootstrap=intent.bootstrap,
            provenance=intent.path,
            reads=reads,
        )

    def provision(self, request: ProvisionRequest) -> ProvisionResult:
        """Return readiness only after exact branch and draft readback and repin."""
        branch = None
        try:
            scope = self._scope(request)
            self._check_target(request.incarnation)
            if scope.reuse:
                return self._reuse(request, scope)
            intent = self._intent(request, scope)
            self._parent_link(request, scope)
            record = self.managed._read(scope.view, request.incarnation.key)
            if record is None:
                self.managed.reserve(request.incarnation, request.custody)
            scope = self._scope(request)
            record = self.managed._read(scope.view, request.incarnation.key)
            if (
                record is None
                or record.incarnation != request.incarnation
                or record.custody != request.custody
            ):
                raise ManagedConflict(
                    "The request differs from current managed custody."
                )
            if scope.view.policy != intent.qualification.policy:
                raise ManagedConflict(
                    "Provisioning policy changed before intent publication."
                )
            if scope.parent is not None:
                self._parent(request, scope, reserved=record)
                scope = self._scope(request)
                if scope.view.policy != intent.qualification.policy:
                    raise ManagedConflict(
                        "Provisioning policy changed before intent publication."
                    )
            self._publish(
                scope.view, intent.path, intent.model_dump_json().encode(), scope.pins
            )
            branch = self._effect(request, intent, "branch")
            draft = self._effect(request, intent, "draft")
            final = self._scope(request)
            self._check_target(request.incarnation)
            parent_pins = self._parent(request, final)
            current = self.managed._require(
                final.view, request.incarnation.key, request.custody, "reconcile"
            )
            for effect, receipt in (("branch", branch), ("draft", draft)):
                retained = self._retained_readback(final.view, current, effect)
                if retained != receipt or not _same_observed_effect(
                    self.host.observe(current.incarnation, getattr(current, effect)),
                    retained,
                ):
                    raise ManagedConflict(
                        "Provisioning readback changed before pickup."
                    )
            return self._verified_proof(
                final, current, intent, branch, draft, parent_pins
            )
        except ManagedPublicationPending as error:
            return ProvisionResult(
                "pending",
                str(error),
                branch=branch,
                operation_id=error.operation_id,
                recovery_ref=error.recovery_ref,
            )
        except (
            DecompositionUnavailable,
            ManagedConflict,
            TargetUnavailable,
            OSError,
            GitCommandError,
            UnavailablePort,
            UnavailableReducer,
        ) as error:
            return ProvisionResult("pending", str(error), branch=branch)
        except _Unsupported as error:
            return ProvisionResult("unsupported", str(error))
        except ValueError as error:
            return ProvisionResult("refused", str(error))


def preparation_adapter(
    service: ProvisioningService,
    bind_request: Callable[[PreparationIntent], ProvisionRequest | None],
) -> PreparationPort:
    """Consume only the published C97 scope and return verified provisioning evidence."""

    def prepare(intent: PreparationIntent) -> PreparationReceipt | None:
        request = bind_request(intent)
        if request is None:
            return None
        result = service.provision(replace(request, preparation=intent))
        if result.status != "verified" or not result.reads:
            return None
        return PreparationReceipt(intent.digest, result.evidence, result.reads)

    return prepare

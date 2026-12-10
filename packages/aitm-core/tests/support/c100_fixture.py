"""Disposable installed runtime for the cold C100 proof."""

from dataclasses import replace
from hashlib import sha256
from json import dumps, loads
from os import environ
from pathlib import Path

from c100_host import Host

from aitm_core.cli.managed_catalog import PrReviewDetail
from aitm_core.delivery.intent import DeliveryClaim, DeliveryIntent, TargetMutationGrant
from aitm_core.delivery.reconcile import read_admitted_claim
from aitm_core.delivery.record import _effective
from aitm_core.delivery.refresh import HostedCheckReceipt, RefreshedDeliveryApplication
from aitm_core.events import core_reducers, fold
from aitm_core.ext.api import Extension, ManagedLifecycleRegistration
from aitm_core.ext.registry import load_extensions
from aitm_core.machine.guards import ImplementationBinding
from aitm_core.managed.claims import Custody
from aitm_core.managed.governed_effects import (
    OrderedEffectAuthority,
    verify_merge_reservation,
)
from aitm_core.managed.incarnations import Incarnation, ManagedAuthority, ResourceKey
from aitm_core.managed.lifecycle_runtime import (
    GovernedPrEffectInvocation,
    GovernedPrReadInvocation,
    GovernedPrRecoveryInvocation,
    HostedPhaseInvocation,
    ManagedLifecycleAccess,
    PickupInvocation,
    RetainedGovernedIntent,
    ScopedReviewEvidence,
)
from aitm_core.managed.operations import (
    GovernedPrBasis,
    GovernedPrPolicy,
    GovernedPrService,
    ObservationScope,
    RefreshPublication,
)
from aitm_core.managed.provision import (
    ProvisioningService,
    ProvisionRequest,
    preparation_adapter,
    read_provision_readback,
)
from aitm_core.models.attempts import SourceSnapshot
from aitm_core.models.binding import StoryRef
from aitm_core.models.events import EventActor
from aitm_core.models.lifecycle import DeliveryTarget
from aitm_core.models.operations import (
    BlobWrite,
    ExtensionOwner,
    FinalizationIntent,
    Operation,
    OperationCategory,
    OperationOwner,
    ReadExpectation,
    RelatedWriteSet,
    story_event_path,
)
from aitm_core.models.source_review import SourceReviewRecord
from aitm_core.providers.managed import (
    ChangeManagedReadiness,
    ManagedOperation,
    ManagedProviderRegistration,
    MergeManagedPullRequest,
    OrderedScope,
    PushManagedSource,
    resolve_ordered_managed,
)
from aitm_core.reviews.activation import ReviewAuthority, _load
from aitm_core.reviews.source import capsule_path, read_capsule
from aitm_core.rules.trips import current_attempt
from aitm_core.services import ServicePorts, mutate, preflight_policy
from aitm_core.setup.init import _active_installation
from aitm_core.store.git_backend import _record_path
from aitm_core.store.objects import Repository
from aitm_core.store.workspace import BindingConflict, Workspace
from aitm_core.verification.capture import CaptureManifest, manifest_applicable
from aitm_core.verification.guards import (
    CandidateVerification,
    HostedCandidate,
    LocalCandidateProof,
    VerificationBasis,
    latest_managed_pre_push,
)
from aitm_core.verification.receipts import read_retained_capture
from aitm_core.verification.review_equivalence import (
    EquivalenceResult,
    ObservedTargetAdvance,
    ReviewCandidate,
    ReviewedScope,
    ReviewScope,
    compare_review_scope,
)

PROVIDER = "c100-fixture"


def scope_file(repo):
    return repo.common_directory() / "c100-scope.json"


def make_host(record):
    state = loads(record.read_bytes())
    return Host(record.with_name("c100-broker.json"), Path(state["code_remote"]))


class PublishedHost(Host):
    def dispatch_ordered(self, send, qualification):
        if isinstance(send.request, MergeManagedPullRequest):
            self.verify_published_merge(send)
        super().dispatch_ordered(send, qualification)

    def verify_published_merge(self, send):
        installation, _ = _active_installation(
            Repository(Path.cwd(), "refs/heads/c100-probe")
        )
        repo = installation.repository
        remote = repo._git(
            "ls-remote", "--refs", installation.store.planning_remote, repo.ref
        )
        revision, named = remote.decode().split()
        assert named == repo.ref
        snapshot = repo.read_tree(revision)
        request = send.request
        evidence = story_event_path(request.scope.story).removesuffix("events.jsonl")
        manifest_path = f"{evidence}evidence/delivery-admission/{request.claim}.json"
        raw = repo.read_blobs(snapshot.tree, (manifest_path,))[manifest_path]
        assert raw is not None, "C41 claim was not published before the host send"
        claim = DeliveryClaim.model_validate_json(raw)
        assert (
            claim.digest == send.delivery_claim
            and claim.hosted.dispatch == send.dispatch
        )
        pin = claim.hosted.read
        sent = repo.read_blobs(snapshot.tree, (pin.path,))[pin.path]
        assert sent is not None and sha256(sent).hexdigest() == pin.digest
        assert verify_merge_reservation(
            sent,
            path=pin.path,
            repository=request.scope.source.repository,
            pull_request=request.scope.expected.pull_request,
            incarnation=request.scope.incarnation,
            dispatch=send.dispatch,
            delivery_intent=request.claim,
        )


def broker_factory():
    record = scope_file(Repository(Path.cwd(), "refs/heads/c100-probe"))
    state = loads(record.read_bytes())
    return PublishedHost(
        record.with_name("c100-broker.json"), Path(state["code_remote"])
    )


class Runtime:
    def __init__(self, installation, policy, record):
        self.installation = installation
        self.repo = installation.repository
        self.policy = policy
        self.state = loads(record.read_bytes())
        self.host = make_host(record)
        self.story = self.state["story"]
        self.journal = story_event_path(self.story)
        self.initial = SourceSnapshot.model_validate(self.state["initial"])
        self.resource = Incarnation(
            key=ResourceKey(
                story=self.story,
                repository=installation.code_repository,
                role="working",
            ),
            operation="c100-prepare",
            identity="c100-work-incarnation",
            source=DeliveryTarget(
                repository=installation.code_repository, ref=self.state["source_ref"]
            ),
            target=DeliveryTarget.model_validate(self.state["target"]),
            source_head=self.initial.commit,
            target_base=self.initial.commit,
        )
        self.managed = ManagedAuthority(installation, self.authorize_managed)

    def lease(self):
        workspace = Workspace(self.installation)
        # Phase handlers also invoke evidence readers while holding this
        # non-reentrant Workspace lock. They perform the locked checks.
        return workspace.require(
            StoryRef(story=self.story),
            self.state["binding"],
            self.state["generation"],
            self.state["session"],
        )

    def custody(self):
        lease = self.lease()
        return Custody(
            kind="session",
            principal=lease.session,
            generation=lease.generation,
            attempt=lease.attempt,
        )

    def provisioner(self):
        return Custody(kind="provisioning", principal="c100-provisioner", generation=1)

    def access(self, operation, *, operation_id=None):
        lease = self.lease()
        return ManagedLifecycleAccess(
            self.installation,
            self.story,
            lease.session,
            operation,
            binding=lease.identity,
            generation=lease.generation,
            operation_id=operation_id,
        )

    def authorize_managed(self, resource, custody, action, policy):
        if resource != self.resource or policy != self.policy.source.digest:
            return False
        if action in ("reserve", "release-custody", "prepare", "dispatch", "reconcile"):
            return custody == self.provisioner()
        return action == "accept-custody" and custody == self.custody()

    def authorize_provision(self, request, snapshot, policy):
        return (
            request.incarnation == self.resource
            and request.custody == self.provisioner()
            and snapshot == self.repo.tip()
            and policy == self.policy.source.digest
        )

    def pickup(self, access):
        service = ProvisioningService(self.managed, self.host, self.authorize_provision)
        lease = self.lease()

        def prepared(intent):
            if (
                intent.scope.story == self.story
                and intent.scope.owner.binding == lease.identity
                and intent.scope.owner.generation == lease.generation
                and intent.scope.attempt == lease.attempt
                and intent.scope.source == self.initial
                and intent.scope.branch == self.resource.source.ref
                and intent.scope.target == self.resource.target
            ):
                return ProvisionRequest(self.resource, self.provisioner())
            return None

        def observed(call, binding):
            record = self.managed.read(self.resource.key)
            if record is None or binding != lease:
                return None
            receipt = read_provision_readback(
                record,
                "draft",
                lambda path: self.repo.read_blobs(call.snapshot.tree, (path,))[path],
            )
            if receipt is None or receipt.drafts != (str(self.story),):
                return None
            return ImplementationBinding(
                call.snapshot,
                self.story,
                binding.identity,
                binding.generation,
                binding.branch,
                binding.source,
                self.resource.target,
                binding.attempt,
            )

        return PickupInvocation(
            access,
            ServicePorts(
                transition_preparation=preparation_adapter(service, prepared),
                implementation_binding=observed,
            ),
        )

    def resolve(self, operation, expected):
        try:
            if operation == "core.managed.pickup":
                return self.pickup(self.access(operation))
            if operation == "core.managed.pr.push":
                return self.governed_push()
            if operation == "core.managed.pr.reconcile":
                return self.governed_recovery(operation)
            if operation in {
                "core.managed.pr.observe",
                "core.managed.pr.refresh-target",
            }:
                return self.governed_read(operation)
            if operation in {"core.managed.pr.ready", "core.managed.pr.merge"}:
                return self.governed_delivery(operation)
        except BindingConflict:
            return None
        return None

    def attempt(self, snapshot):
        raw = self.repo.read_blobs(snapshot.tree, (self.journal,))[self.journal]
        return current_attempt(fold(raw.splitlines(keepends=True), core_reducers()))

    def hosted_candidate(self, coordinates):
        observed = self.state.get("tested")
        if coordinates is None or observed is None:
            return None
        tested = SourceSnapshot.model_validate(observed)
        if self.repo.commit_tree_oid(
            tested.commit
        ) != tested.tree or self.repo.commit_header_parents(tested.commit) != (
            coordinates.target_base,
            coordinates.source.commit,
        ):
            return None
        return HostedCandidate(
            self.installation.code_repository,
            int(coordinates.pull_request),
            coordinates.target.ref,
            coordinates.target_base,
            coordinates.source,
            tested,
        )

    def hosted_check(self, target):
        observation = self.state.get("hosted")
        if observation is None:
            return None
        return (
            HostedCandidate(
                observation["repository"],
                observation["pull_request"],
                observation["target"],
                observation["base"],
                SourceSnapshot.model_validate(observation["source"]),
                SourceSnapshot.model_validate(observation["tested"]),
            ),
            observation["outcome"],
        )

    def verification(self, snapshot, coordinates, *, for_push=False):
        active = self.attempt(snapshot)
        lease = self.lease()
        if active is None or (active.binding, active.generation) != (
            lease.identity,
            lease.generation,
        ):
            return None, None
        run = latest_managed_pre_push(active)
        if (
            run is None
            or run.phase != "finished"
            or run.outcome != "passed"
            or not run.proof
        ):
            return None, None
        basis = VerificationBasis(
            self.story,
            active.started.attempt,
            active.generation,
            run.candidate,
            self.policy.source.digest,
            "story-tagged",
            True,
            None if for_push else self.hosted_candidate(coordinates),
        )
        return basis, run

    def local_proof(self, basis, run):
        manifest = read_retained_capture(
            self.repo,
            run,
            story=self.story,
            policy=self.policy.source.digest,
        )
        if manifest is None or not manifest_applicable(
            self.installation,
            self.lease(),
            self.policy,
            CaptureManifest.model_validate_json(manifest),
        ):
            return None
        return LocalCandidateProof(
            basis.story,
            basis.attempt,
            basis.generation,
            basis.candidate,
            basis.policy,
            "passed",
        )

    def candidate_verification(self):
        def basis(call):
            return self.verification(
                call.snapshot, self.host.coordinates(self.resource)
            )[0]

        def local(current):
            snapshot = self.repo.tip()
            exact, run = self.verification(
                snapshot, self.host.coordinates(self.resource)
            )
            if exact != current or run is None:
                return None
            return self.local_proof(current, run)

        return CandidateVerification(basis, local, self.hosted_check)

    def observation_scope(self, coordinates):
        lease = self.lease()
        return ObservationScope(
            self.installation.code_repository,
            coordinates.pull_request,
            self.resource.identity,
            self.story,
            lease.identity,
            lease.generation,
        )

    def current_pr(self, session, pinned, *, for_push=False):
        if session != self.state["session"]:
            return None
        checked = preflight_policy(self.installation)
        snapshot = self.repo.tip()
        if (
            checked.policy is None
            or checked.policy.source.digest != self.policy.source.digest
            or checked.views.planning.observed_commit != snapshot.revision
            or (pinned is not None and pinned != snapshot)
        ):
            return None
        coordinates = self.host.coordinates(self.resource)
        if coordinates is None:
            return None
        raw = self.repo.read_blobs(snapshot.tree, (self.journal,))[self.journal]
        state = fold(raw.splitlines(keepends=True), core_reducers())
        active = current_attempt(state)
        evidence = state.domains.get("evidence")
        verification, execution = self.verification(
            snapshot, coordinates, for_push=for_push
        )
        local = (
            self.local_proof(verification, execution)
            if verification is not None
            else None
        )
        basis = GovernedPrBasis(
            session=session,
            snapshot=snapshot,
            access=self.observation_scope(coordinates),
            provider=PROVIDER,
            role="working",
            source=self.resource.source,
            expected=coordinates,
            custody=self.custody(),
            policy_digest=self.policy.source.digest,
            workflow_digest=self.policy.workflow.digest,
            policy=GovernedPrPolicy(
                DeliveryTarget(
                    repository=self.installation.code_repository,
                    ref=self.installation.store.code_default_ref,
                )
            ),
            capabilities=frozenset(
                {
                    ("push", 1),
                    ("observe", 1),
                    ("refresh-target", 1),
                    ("ready", 1),
                    ("merge", 1),
                }
            ),
            proof_refs=(execution.proof,) if execution is not None else (),
            read_pins=(
                ReadExpectation(path=self.journal, digest=sha256(raw).hexdigest()),
            ),
            observe_fields=frozenset(("state", "ci", "review")),
            source_role="working",
            attempt=active,
            verification=verification,
            verification_epoch=coordinates.authorization_epoch,
            local=local,
            hosted=self.hosted_check,
            hosted_pr=int(coordinates.pull_request),
            delivery_fenced=bool(
                evidence and evidence.facts.get("core.delivery.admitted", ())
            ),
        )

        if (
            not for_push
            and evidence
            and evidence.effective_reviews
            and verification is not None
            and verification.hosted is not None
        ):
            return self.reviewed_basis(basis, checked)
        return basis

    def review_authority(self, **extra_ports):
        lease = self.lease()
        return ReviewAuthority(
            Workspace(self.installation),
            self.story,
            lease.identity,
            lease.generation,
            lease.session,
            ServicePorts(
                candidate_verification=self.candidate_verification(), **extra_ports
            ),
        )

    def refresh_path(self, result):
        root = self.journal.removesuffix("events.jsonl")
        digest = sha256(result.model_dump_json().encode()).hexdigest()
        return f"{root}c100-fixture/refresh/{digest}.json"

    def retain_refresh(self, basis, result):
        if basis.session != self.lease().session or basis.snapshot != self.repo.tip():
            return None
        content = result.model_dump_json().encode()
        path = self.refresh_path(result)
        before = self.repo.read_blobs(basis.snapshot.tree, (path,))[path]
        if before is not None:
            return self.verified_refresh(basis.snapshot, result)
        reads = (*basis.read_pins, ReadExpectation(path=path, digest=None))
        operation = Operation(
            operation_id=f"c100-fixture.refresh:{sha256(content).hexdigest()}",
            owner=OperationOwner(
                actor=EventActor(kind="tool", harness=PROVIDER, session=basis.session),
                extension=ExtensionOwner(name=PROVIDER, version="1.0.0"),
            ),
            policy_digest=basis.policy_digest,
            category=OperationCategory.NORMAL,
            intent=FinalizationIntent(
                kind="c100-fixture.refresh",
                version=1,
                related_preconditions=reads,
                payload=content,
            ),
            change=RelatedWriteSet(
                read_set=reads, writes=(BlobWrite(path=path, content=content),)
            ),
        )
        command = mutate(self.installation, operation, basis.snapshot).command
        if (command.local, command.publication) != ("completed", "verified"):
            return None
        return self.verified_refresh(self.repo.tip(), result)

    def verified_refresh(self, snapshot, result, checked=None):
        checked = (
            checked if checked is not None else preflight_policy(self.installation)
        )
        if (
            checked.views.shared is None
            or checked.views.shared.status != "verified"
            or checked.views.planning.observed_commit != snapshot.revision
        ):
            return None
        content = result.model_dump_json().encode()
        identity = f"c100-fixture.refresh:{sha256(content).hexdigest()}"
        path = self.refresh_path(result)
        receipt_path = _record_path(identity)
        files = self.repo.read_blobs(snapshot.tree, (path, receipt_path))
        raw = files[path]
        receipt = files[receipt_path]
        if raw != content or receipt is None:
            return None
        stored = loads(receipt)
        if (
            stored["command"]["operation_id"] != identity
            or stored["command"]["local"] != "completed"
            or stored["authorization"]["extension"]
            != {"name": PROVIDER, "version": "1.0.0"}
            or stored["authorization"]["owned_paths"] != [path]
            or self.repo.record_origin(snapshot, path)
            != self.repo.record_origin(snapshot, receipt_path)
        ):
            return None
        return RefreshPublication(
            EquivalenceResult.model_validate_json(raw),
            ReadExpectation(path=path, digest=sha256(raw).hexdigest()),
        )

    def scope_material(self, target, source):
        diff = self.repo._git("diff", "--binary", f"{target}...{source}")
        requirements = self.repo._git(
            "ls-tree",
            "-r",
            source,
            "--",
            "checker.py",
            "pyproject.toml",
            "uv.lock",
        )
        return sha256(diff).hexdigest(), sha256(requirements).hexdigest()

    def reviewed_basis(self, basis, checked):
        authority = self.review_authority()
        view = _load(authority, checked=checked)
        if view.snapshot != basis.snapshot:
            return basis
        activations = [
            row
            for row in view.evidence.facts.get("core.review.activated", ())
            if view.evidence.effective_reviews.get(row.payload.review_id) == row.payload
        ]
        if len(activations) != 1:
            return basis
        row = activations[0]
        active = row.payload
        admission = active.candidate_admission
        if admission is None:
            return basis
        review = _effective(view, active.review_id)
        original = review.reviewed
        diff, requirements = self.scope_material(original.base, original.head)
        former = ReviewScope(
            story=self.story,
            attempt=review.attempt,
            generation=review.generation,
            incarnation=self.resource.identity,
            pull_request=admission.pull_request,
            source=original,
            tested=admission.hosted_tested,
            diff_digest=diff,
            requirements_digest=requirements,
            policy_digest=basis.policy_digest,
        )
        hosted = basis.verification.hosted
        next_diff, next_requirements = self.scope_material(
            hosted.base, hosted.source.commit
        )
        candidate_scope = former.model_copy(
            update={
                "source": original.model_copy(
                    update={
                        "base": hosted.base,
                        "head": hosted.source.commit,
                        "tree": hosted.source.tree,
                        "input_manifest": basis.verification.candidate.capture_manifest,
                    }
                ),
                "tested": hosted.tested,
                "diff_digest": next_diff,
                "requirements_digest": next_requirements,
            }
        )
        advance = None
        if original.base != hosted.base and self.repo.is_ancestor(
            original.base, hosted.base
        ):
            advance = ObservedTargetAdvance(
                previous=former.hosted,
                candidate=candidate_scope.hosted,
                proof_ref=f"fixture-target-ancestry:{original.base}:{hosted.base}",
            )
        previous = ReviewedScope(former, active, row.envelope.id)
        candidate = ReviewCandidate(candidate_scope, advance)
        comparison = compare_review_scope(previous, candidate)
        retained = (
            self.verified_refresh(view.snapshot, comparison, checked)
            if advance
            else None
        )
        capsule = capsule_path(self.story, active.review_id)
        pins = (
            *basis.read_pins,
            ReadExpectation(path=capsule, digest=review.capsule_digest),
        )
        if retained is not None:
            # C41 supplies its own mandatory story, capsule, and claim pins.
            # The ordered operation carries only the additional C99 proof.
            pins = (retained.read,)
        intent, ci_ref = self.delivery_intent(basis, review, retained)
        proofs = basis.proof_refs + ((ci_ref,) if ci_ref else ())
        if intent is not None:

            def grant(proposed):
                coordinates = self.host.coordinates(self.resource)
                if (
                    proposed != intent
                    or coordinates != basis.expected
                    or self.hosted_check(hosted) != (hosted, "passed")
                ):
                    return None
                return TargetMutationGrant(
                    intent=proposed.digest,
                    authorization="fixture-current-exact-target",
                    proof_refs=(ci_ref, retained.read.path),
                )

            authority = self.review_authority(delivery_mutation_authority=grant)
        return replace(
            basis,
            retained_refresh=retained,
            reviewed=previous,
            candidate=candidate,
            review_authority=authority,
            delivery_intent=intent,
            read_pins=pins,
            proof_refs=proofs,
        )

    def delivery_intent(self, basis, review, retained):
        hosted = basis.verification.hosted
        if (
            retained is None
            or retained.result.status != "target-tip-equivalent"
            or self.hosted_check(hosted) != (hosted, "passed")
        ):
            return None, None
        comparison = retained.result
        prior = comparison.invalidated_admission
        ci_ref = (
            "fixture-ci:"
            + sha256(dumps(self.state["hosted"], sort_keys=True).encode()).hexdigest()
        )
        admission = prior.model_copy(
            update={"base": hosted.base, "hosted_tested": hosted.tested}
        )
        application = RefreshedDeliveryApplication(
            equivalence=comparison,
            admission=admission,
            ci=HostedCheckReceipt(candidate=hosted, outcome="passed", proof_ref=ci_ref),
        )
        merge_base = (
            self.repo._git("merge-base", hosted.base, hosted.source.commit)
            .decode()
            .strip()
        )
        return DeliveryIntent(
            review=review,
            target=basis.expected.target,
            previous_target=hosted.base,
            merge_base=merge_base,
            method="merge",
            result=hosted.tested,
            application=application,
        ), ci_ref

    def ordered(self, authorize, reconcile):
        def provider(intent, snapshot):
            return resolve_ordered_managed(
                self.policy, load_extensions(self.policy), intent.request
            )

        return OrderedEffectAuthority(
            self.managed,
            authorize,
            provider,
            authorize_reconcile=reconcile,
        )

    def service(self, *, for_push=False):
        return GovernedPrService(
            lambda actor, pinned: self.current_pr(actor, pinned, for_push=for_push),
            lambda *_: None,
            self.ordered,
            self.retain_refresh,
            self.observe_fields,
        )

    def ordered_scope(self, operation_id, coordinates):
        return OrderedScope(
            provider=PROVIDER,
            capability_version=1,
            operation_id=operation_id,
            story=self.story,
            role="working",
            incarnation=self.resource.identity,
            source=self.resource.source,
            expected=coordinates,
            proof_refs=("fixture-scope-expectation",),
        )

    def governed_push(self):
        coordinates = self.host.coordinates(self.resource)
        if coordinates is None:
            return None
        head = self.repo.resolve_commit_ref(self.resource.source.ref)
        current = SourceSnapshot(commit=head, tree=self.repo.commit_tree_oid(head))
        identity = self.state.get("push")
        if identity is None:
            return None
        access = self.access("core.managed.pr.push", operation_id=identity)
        return GovernedPrEffectInvocation(
            access,
            self.service(for_push=True),
            PushManagedSource(
                scope=self.ordered_scope(identity, coordinates), result=current
            ),
        )

    def observe_fields(self, scope, fields):
        observed = self.host.read_state()["prs"].get(scope.pull_request)
        values = {
            "state": "merged"
            if observed["landed"]
            else "draft"
            if observed["draft"]
            else "open",
            "ci": self.state.get("hosted", {}).get("outcome", "unavailable"),
            "review": "pending",
        }
        return {field: values[field] for field in fields}

    def review_evidence(self, scope):
        view = _load(self.review_authority())
        current = [
            row.payload
            for row in view.evidence.facts.get("core.review.recorded", ())
            if (row.payload.attempt, row.payload.generation)
            == (view.attempt.started.attempt, view.attempt.generation)
        ]
        if not current:
            return None
        row = current[-1]
        path = capsule_path(self.story, row.review_id)
        raw = self.repo.read_blobs(view.snapshot.tree, (path,))[path]
        capsule = read_capsule(raw, row, story=self.story)
        review = SourceReviewRecord.model_validate_json(capsule.record)
        return ScopedReviewEvidence(
            scope,
            PrReviewDetail(
                review_id=review.record_id,
                source=review.source,
                verdict=review.verdict,
                findings=review.findings,
                projection="pending",
            ),
        )

    def governed_read(self, operation):
        coordinates = self.host.coordinates(self.resource)
        if coordinates is None:
            return None
        return GovernedPrReadInvocation(
            self.access(operation),
            self.service(),
            self.observation_scope(coordinates),
            self.review_evidence,
        )

    def governed_delivery(self, operation):
        route = operation.split(".")[-1]
        identity = self.state.get(route)
        if identity is None:
            return None
        basis = self.current_pr(self.state["session"], None)
        if basis is None:
            return None
        scope = self.ordered_scope(identity, basis.expected)
        if route == "ready":
            request = ChangeManagedReadiness(scope=scope, route="ready")
        else:
            # Core checks the current hosted candidate before examining any C41
            # claim. This proposal carries no grant until exact CI is present.
            result = SourceSnapshot.model_validate(self.state["tested"])
            intent = basis.delivery_intent
            claim = (
                intent.digest
                if intent is not None
                else sha256(identity.encode()).hexdigest()
            )
            request = MergeManagedPullRequest(
                scope=scope, claim=claim, method="merge", result=result
            )
        return GovernedPrEffectInvocation(
            self.access(operation, operation_id=identity),
            self.service(),
            request,
        )

    def governed_recovery(self, operation):
        original = self.state.get("recovery_operation")
        if (
            original is None
            or environ.get("C101_FIXTURE_PRINCIPAL") != self.state["session"]
        ):
            return None
        access = self.access(operation, operation_id=original)
        authority = self.review_authority()
        view = _load(authority)
        record = self.managed.read(self.resource.key)
        if record is None or record.governed is None:
            return None
        retained = record.governed.slot.intent
        request = retained.request
        if (
            not isinstance(request, MergeManagedPullRequest)
            or request.scope.operation_id != original
        ):
            return None
        observations = [
            row
            for row in view.evidence.facts.get("core.delivery.admitted", ())
            if row.payload.attempt == view.attempt.started.attempt
        ]
        if len(observations) != 1:
            return None
        claim = read_admitted_claim(view, observations[0])
        if (
            claim.intent.digest != request.claim
            or claim.hosted is None
            or claim.hosted.dispatch != record.governed.slot.claim.dispatch
            or claim.binding != access.binding
        ):
            return None
        raw = self.repo.read_blobs(view.snapshot.tree, (record.path,))[record.path]
        if raw is None:
            return None

        def current(session, pinned):
            basis = self.current_pr(session, pinned, for_push=True)
            return (
                replace(basis, review_authority=authority, delivery_intent=claim.intent)
                if basis is not None and basis.snapshot == view.snapshot
                else None
            )

        return GovernedPrRecoveryInvocation(
            access,
            replace(self.service(), current=current),
            RetainedGovernedIntent(
                retained,
                view.snapshot,
                ReadExpectation(path=record.path, digest=sha256(raw).hexdigest()),
            ),
        )

    def resolve_hosted_phase(self, request):
        mode = self.state.get("mode")
        if mode == "absent":
            return None
        access = self.access(request.operation)
        if mode == "foreign":
            from dataclasses import replace

            access = replace(access, binding="foreign")
        return HostedPhaseInvocation(
            access,
            ServicePorts(candidate_verification=self.candidate_verification()),
        )


def factory(installation, policy):
    record = scope_file(installation.repository)
    return Runtime(installation, policy, record)


def manifest():
    return Extension(
        name=PROVIDER,
        namespace=PROVIDER,
        version="1.0.0",
        requires_core=">=0.1",
        owned_paths=("stories/*/*/c100-fixture/**",),
        managed_lifecycle=ManagedLifecycleRegistration(factory=factory),
        managed_provider=ManagedProviderRegistration(
            factory=broker_factory,
            capabilities=((ManagedOperation.PROVISION, 1),),
            ordered_capabilities=(("push", 1), ("ready", 1), ("merge", 1)),
        ),
    )

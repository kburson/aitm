"""Typed Core access for one signed phase. Core still evaluates every guard."""

from dataclasses import asdict
from datetime import UTC, datetime

import rfc8785
from aitm_core.delivery.observe import DeliveryObservation
from aitm_core.delivery.remote import OrdinaryMergeReceipt
from aitm_core.events import core_reducers, fold
from aitm_core.housekeeping.drift import Decision
from aitm_core.housekeeping.hosted import Receipt
from aitm_core.housekeeping.model import Observation, Scope, Target
from aitm_core.housekeeping.routes import verify_manifest
from aitm_core.machine.housekeeping import CHECKS
from aitm_core.managed.lifecycle_runtime import (
    HostedPhaseInvocation,
    HostedPhaseRequest,
    ManagedLifecycleAccess,
)
from aitm_core.models.attempts import BindingPurpose, SourceSnapshot
from aitm_core.models.binding import StoryRef
from aitm_core.models.operations import story_event_path
from aitm_core.services import ServicePorts
from aitm_core.setup.journal import state_directory
from aitm_core.signoff import CloseReceipt, _close_path
from aitm_core.store.workspace import Workspace
from aitm_core.verification.capture import CaptureManifest, manifest_applicable
from aitm_core.verification.guards import (
    CandidateVerification,
    HostedCandidate,
    LocalCandidateProof,
    VerificationBasis,
    current_attempt,
    latest_managed_pre_push,
)
from aitm_core.verification.receipts import read_retained_capture

from . import _session, pickup
from .configured import require, text
from .configured_board import Board
from .configured_close import Close
from .signoff_batch import SignoffBatch
from .source import digest, positive


def validate_slots(slots, expected):
    require(
        len(slots) == len(CHECKS)
        and {name for _, name in slots} == set(CHECKS)
        and all(phase in ("onExit", "onEnter") for phase, _ in slots)
        and digest(slots) == digest(expected)
    )


def immutable(value):
    return tuple(map(immutable, value)) if isinstance(value, list) else value


class Native:
    """Bind verifier facts to the actual Core housekeeping request."""

    def __init__(self, session, scope):
        self.session = session
        self.scope = scope
        self.request = None

    def authorized(self, scope, operation):
        self.session.require_mounted()
        return self.scope == scope and operation == self.session.route.operation

    def facts(self):
        require(self.request is not None)
        return self.session.route.read(
            ("native", asdict(self.scope), self.request.slots)
        )

    def resolve(self, request):
        s = self.scope
        require(
            self.authorized(s, request.operation)
            and request.outcome == s.outcome == "delivered"
            and request.life.story_id == s.story
            and request.policy == s.policy
            and request.retro.digest == s.evidence
            and request.generation == s.generation
            and not request.reversal
        )
        validate_slots(request.slots, self.session.action["slots"])
        self.request = request
        self.snapshot = self.facts()
        self.accepted = self.snapshot["accepted"]
        return s

    def read(self, request, name):
        require(
            request is self.request and self.authorized(self.scope, request.operation)
        )
        if name == "exceptions" and name not in self.accepted:
            return None
        value = immutable(self.accepted[name])
        return Receipt(
            self.scope,
            request.operation,
            name,
            value,
            digest([asdict(self.scope), request.operation, name, value]),
        )

    def authenticate(self, receipt):
        return self.read(self.request, receipt.field) == receipt and (
            self.session.close.batch is not None
            or self.facts()["accepted"] == self.accepted
        )

    def observe(self, scope, target):
        require(
            self.authorized(scope, self.session.route.operation)
            and target.authority == scope.repo
            and target.story == scope.story
        )
        if target.field == "signoff":
            return self.request.approval()
        facts = self.snapshot if self.session.close.batch is not None else self.facts()
        value = immutable(facts["observed"][target.field])
        return Observation(value, digest([asdict(scope), target.field, value]))

    def drift_decisions(self, scope):
        session = self.session
        require(self.authorized(scope, session.route.operation))
        if session.mode != "audit":
            return ()
        record, pin, tip = session.manifest()
        fields = {"status": session.close.terminal}
        for row in record["results"]:
            for delta in row["comparisons"]:
                key = delta["target"]["field"]
                if key in {
                    "actual",
                    "actual-coverage",
                    "disposition",
                    "cost",
                    "size",
                    "estimate",
                    "linked-pr",
                    "blocked",
                }:
                    value = immutable(delta["desired"])
                    if key == "estimate":
                        value = value[0]
                    require(fields.setdefault(key, value) == value)
        require(len(fields) == 9)
        result = []
        for key, value in fields.items():
            expected = Observation(value, pin)
            live = session.close.board.observe(scope.item, key)
            result.append(
                Decision(
                    scope,
                    Target(scope.repo, scope.story, key),
                    expected,
                    expected,
                    live,
                    str(session.route.destination.reader),
                    tip,
                    session.route.operation,
                    datetime.now(UTC).isoformat(),
                )
            )
        return tuple(result)


class Session:
    def __init__(self, op, action):
        self.route = op.route
        self.mode = action["mode"]
        self.story = action["story"]
        self.action = action
        self.close = None
        s = op.schedule
        require(
            s.leaf is not None
            and positive(self.story)
            and self.story in (s.parent, s.leaf)
        )
        self.anchor, self.policy = op.local.resolve()
        self.repo = self.anchor.repository
        if self.mode in ("signoff", "audit"):
            scope = Scope(**action["scope"])
            require(
                scope.story == self.story
                and scope.kind == ("epic" if self.story == s.parent else "story")
            )
            board = Board(self.route, self.story, action["issue"])
            batch = None
            if self.mode == "signoff" and getattr(op, "signoff", False):
                require(not s.effects)
                pending = (
                    state_directory(self.repo)
                    / "signoff"
                    / (digest(s.operation) + ".json")
                )

                def before_write():
                    self.require_mounted()
                    require(self.matches(*op.local.resolve()))

                def send(method, path, body):
                    self.require_mounted()
                    op.local.primary.request(
                        self.route.actor, method, path, body, gate=before_write
                    )

                batch = SignoffBatch(
                    board, scope, action["previous"], action["terminal"], pending, send
                )
            self.close = Close(
                board,
                scope,
                Native(self, scope),
                action["previous"],
                action["terminal"],
                batch,
            )
        else:
            require(
                self.story == s.leaf
                and self.mode in ("pickup", "test", "promote", "review.pass", "deliver")
            )
        if self.mode != "audit":
            self.lease = Workspace(self.anchor).lookup(StoryRef(story=self.story))
            require(
                self.lease.active
                and (self.lease.identity, self.lease.generation, self.lease.session)
                == (action["binding"], action["generation"], action["session"])
            )
            if self.close:
                require(self.close.scope.generation == self.lease.generation)
        self.route.check()
        require(
            self.route.read(("phase", op.pin, s.basis, self.story, self.mode)) is True
        )

    def authenticated(self):
        self.route.active()
        # Batch reads share the invocation snapshot. Each send checks live policy.
        if self.close is not None and self.close.batch is not None:
            return True
        return self.matches(*self.route.operator.local.resolve())

    def matches(self, installation, policy):
        return (
            installation.store == self.anchor.store
            and self.route.destination.matches(installation)
            and policy.source == self.policy.source
            and policy.workflow.digest == self.policy.workflow.digest
            and policy.revision == self.policy.revision
        )

    def require_mounted(self):
        require(_session.get() is self and self.authenticated())

    def arguments(self):
        self.require_mounted()
        a = self.action
        n = str(self.story)
        if self.mode == "audit":
            return ["actions", "retry", n, self.route.operation, *a["action_args"]]
        flags = [
            "--binding",
            self.lease.identity,
            "--generation",
            str(self.lease.generation),
            "--session",
            self.lease.session,
        ]
        if self.mode == "signoff":
            return [
                "signoff",
                n,
                *flags,
                "--retro",
                a["retro"],
                "--confidence",
                str(a["confidence"]),
            ]
        if self.mode == "pickup":
            return ["managed", "pickup", n, *flags, "--target", a["target"]]
        if self.mode == "test":
            return ["test", n, *flags]
        if self.mode == "promote":
            return ["promote", n, *flags, "--target", a["target"]]
        if self.mode == "review.pass":
            return [
                "review",
                "pass",
                "--story",
                n,
                *flags,
                "--evidence",
                a["evidence"],
                "--identity-map",
                a["identities"],
            ]
        require(self.mode == "deliver" and text(a.get("review")))
        if self.lease.purpose == BindingPurpose.DELIVERABLE:
            require(self.lease.branch is None and "base" not in a)
            return [
                "deliver",
                "--story",
                n,
                *flags,
                "--method",
                "archive",
                "--review",
                a["review"],
            ]
        require(text(a.get("base")))
        return [
            "deliver",
            "--story",
            n,
            *flags,
            "--merge-base",
            a["base"],
            "--method",
            "merge",
            "--review",
            a["review"],
        ]

    def pickup_grant(self, request):
        self.require_mounted()
        require(
            self.mode == "pickup"
            and request.story == self.story
            and request.binding == self.lease.identity
            and request.generation == self.lease.generation
            and request.session == self.lease.session
        )
        raw = self.route.read(("pickup-grant", request.model_dump(mode="json")))
        return pickup.Grant.model_validate_json(rfc8785.dumps(raw))

    def observe_pickup(self, request):
        grant = request.grant
        require(
            self.pickup_grant(grant.request) == grant
            and self.route.read(
                ("pickup", grant.model_dump(mode="json"), request.intent.digest)
            )
            is True
        )
        return pickup.Receipt(grant=grant, intent_digest=request.intent.digest)

    def candidate_ports(self):
        def hosted():
            self.require_mounted()
            row = self.route.read(
                ("candidate", self.story, self.lease.attempt, self.lease.generation)
            )
            require(positive(row["number"]) and row["passed"] is True)
            return HostedCandidate(
                self.anchor.code_repository,
                row["number"],
                self.route.destination.code_ref,
                row["base"],
                SourceSnapshot.model_validate(row["source"]),
                SourceSnapshot.model_validate(row["tested"]),
            )

        def execution(snapshot):
            path = story_event_path(self.story)
            data = self.repo.read_blobs(snapshot.tree, (path,))[path]
            state = fold(data.splitlines(keepends=True), core_reducers())
            attempt = current_attempt(state)
            require(
                attempt is not None
                and (attempt.binding, attempt.generation, attempt.started.attempt)
                == (self.lease.identity, self.lease.generation, self.lease.attempt)
            )
            run = latest_managed_pre_push(attempt)
            require(
                run is not None
                and run.phase == "finished"
                and run.outcome == "passed"
                and bool(run.proof)
            )
            raw = read_retained_capture(
                self.repo, run, story=self.story, policy=self.policy.source.digest
            )
            # Transition sync can refresh path revisions after the session opens.
            current = Workspace(self.anchor).require(
                self.lease.scope,
                self.lease.identity,
                self.lease.generation,
                self.lease.session,
            )
            require(
                current.attempt == self.lease.attempt
                and bool(raw)
                and manifest_applicable(
                    self.anchor,
                    current,
                    self.policy,
                    CaptureManifest.model_validate_json(raw),
                )
            )
            return run, not state.domains["lifecycle"].relationships.children

        def basis(call):
            run, ready = execution(call.snapshot)
            observed = hosted()
            require(run.candidate.source == observed.source)
            return VerificationBasis(
                self.story,
                self.lease.attempt,
                self.lease.generation,
                run.candidate,
                self.policy.source.digest,
                "story-tagged",
                ready,
                observed,
            )

        def local(current):
            run, _ = execution(self.repo.tip())
            require(current.candidate == run.candidate)
            return LocalCandidateProof(
                self.story,
                self.lease.attempt,
                self.lease.generation,
                run.candidate,
                self.policy.source.digest,
                run.outcome,
            )

        def observe(expected):
            actual = hosted()
            require(actual == expected)
            return actual, "passed"

        return ServicePorts(
            candidate_verification=CandidateVerification(basis, local, observe)
        )

    def phase(self, req):
        self.require_mounted()
        require(
            self.mode in ("signoff", "test", "review.pass", "promote")
            and req
            == HostedPhaseRequest(
                self.mode,
                self.story,
                self.lease.identity,
                self.lease.generation,
                self.lease.session,
            )
        )
        access = ManagedLifecycleAccess(
            self.anchor,
            self.story,
            self.lease.session,
            self.mode,
            binding=self.lease.identity,
            generation=self.lease.generation,
        )
        ports = (
            ServicePorts()
            if self.mode in ("test", "signoff")
            else self.candidate_ports()
        )
        return HostedPhaseInvocation(access, ports)

    def handoff(self, req):
        return (
            self.mode == "signoff"
            and self.phase(req) is not None
            and type(self.close) is Close
        )

    def coordinator(self, req):
        require(self.handoff(req))
        return self.close

    def observe_ordinary_merge(self, request):
        self.require_mounted()
        require(
            self.mode == "deliver"
            and request.matches(self.anchor, self.policy)
            and (request.binding, request.generation, request.session)
            == (self.lease.identity, self.lease.generation, self.lease.session)
            and request.planning == self.repo.tip().revision
            and request.inputs.review.story == self.story
            and request.inputs.review.review_id == self.action["review"]
            and request.inputs.previous_target == self.action["base"]
        )
        fact = self.route.read(
            (
                "merge",
                request.operation_id,
                request.inputs.review.reviewed.head,
                request.inputs.previous_target,
                request.planning,
            )
        )
        refs = tuple(fact[key] for key in ("merge", "review", "ci"))
        require(all(map(text, refs)) and len(set(refs)) == 3)
        return OrdinaryMergeReceipt(
            operation_id=request.operation_id,
            observation=DeliveryObservation(
                target=request.inputs.target,
                previous=request.inputs.previous_target,
                result=fact["result"],
                method="merge",
                authority=self.anchor.code_remote,
                proof_refs=refs,
            ),
        )

    def manifest(self):
        self.require_mounted()
        require(self.mode == "audit")
        tip = self.repo.tip()
        d = self.route.destination
        op = self.route.operation

        def blob(path):
            return self.repo.read_blobs(tip.tree, (path,))[path]

        close = CloseReceipt.model_validate_json(blob(_close_path(self.story, op)))
        require(close.story == self.story and close.operation == op)
        record = verify_manifest(
            blob, self.story, op, close.housekeeping, d.workflow, d.policy
        )
        validate_slots(record["slots"], self.action["slots"])
        require(
            Scope(**record["scope"]) == self.close.scope
            and self.route.read(
                ("published", tip.revision, self.story, op, close.housekeeping)
            )
            is True
        )
        return record, close.housekeeping, tip.revision

    def published(self, story):
        require(
            story == self.story
            and self.verify_publication(self.close.scope, self.route.operation)
        )
        return self.route.operation, self.close

    def verify_publication(self, scope, operation):
        self.manifest()
        return (
            scope == self.close.scope
            and operation == self.route.operation
            and self.close.confirmed(scope, operation)
        )

"""Observe existing implementation resources. Session authority never supplies Core services."""

from hashlib import sha256
from typing import Annotated, Literal

from aitm_core.cli.managed_catalog import (
    Branch,
    ManagedFact,
    PickupArguments,
    Positive,
    Text,
)
from aitm_core.jit import Baseline, Coverage, prepare_jit
from aitm_core.machine.guards import ImplementationBinding
from aitm_core.machine.preparation import (
    PreparationAction,
    PreparationIntent,
    PreparationReceipt,
)
from aitm_core.managed.lifecycle_runtime import ManagedLifecycleAccess, PickupInvocation
from aitm_core.models.attempts import ObjectId, SourceSnapshot
from aitm_core.models.config import DeliveryTarget
from aitm_core.models.events import DIGEST
from aitm_core.models.operations import ReadExpectation, story_event_path
from aitm_core.services import ServicePorts
from pydantic import Field

from . import _session


class Grant(ManagedFact):
    """Pre-existing, independently verified draft pinned in the story's attachments."""

    request: PickupArguments
    installation: Text
    remote: Text
    revision: ObjectId
    policy: DIGEST
    workflow: DIGEST
    attempt: Text
    branch: Branch
    source: SourceSnapshot
    target: DeliveryTarget
    base: ObjectId
    number: Positive
    draft: Literal[True]
    proof_refs: Annotated[tuple[Text, ...], Field(min_length=1)]

    @property
    def read(self):
        folder = story_event_path(self.request.story).removesuffix("events.jsonl")
        return ReadExpectation(
            path=folder + "attachments/pickup.json",
            digest=sha256(self.model_dump_json().encode()).hexdigest(),
        )

    def matches(self, runtime, args):
        i, p = runtime.installation, runtime.policy
        return (
            self.request == args
            and args.target in (None, "dev")
            and self.installation == i.store.store_uuid
            and self.remote == i.code_remote
            and self.revision == p.revision
            and self.policy == p.source.digest
            and self.workflow == p.workflow.digest
            and self.target.repository == i.code_repository
            and self.target.ref != self.branch
            and self.target.ref.startswith("refs/heads/")
        )

    def accepts(self, intent, store):
        s = intent.scope
        args = self.request
        return (
            intent.actions
            == (PreparationAction(identifier="core.dev.prepare-binding", version=1),)
            and s.store == store
            and s.policy == self.policy
            and s.workflow.revision == self.workflow
            and s.workflow.state_id == "plan"
            and s.destination == "dev"
            and s.mode == "enforce"
            and s.operation == "core.attempt.begin-or-resume"
            and s.plan_generation is not None
            and (s.story, s.owner.binding, s.owner.generation, s.owner.actor.session)
            == (args.story, args.binding, args.generation, args.session)
            and (s.branch, s.attempt, s.source, s.target)
            == (self.branch, self.attempt, self.source, self.target)
        )


class Request(ManagedFact):
    grant: Grant
    intent: PreparationIntent


class Receipt(ManagedFact):
    grant: Grant
    intent_digest: DIGEST


def _active(runtime):
    session = runtime.session
    return (
        _session.get() is session
        and session.authenticated() is True
        and session.matches(runtime.installation, runtime.policy) is True
    )


def _eligible(story, lease, scope):
    if story.graduation.source_kind == "plan-entry":
        return True  # Core qualifies the parent plan and child JIT separately.
    plan = story.accepted_documents.get("plan")
    jit = story.jit
    if (
        story.graduation.source_kind != "draft"
        or story.kind != "story"
        or story.graduation.parent is not None
        or story.relationships.parent is not None
        or story.relationships.children
        or not plan
        or plan.policy_digest != scope.policy
        or plan.plan_generation != scope.plan_generation
        or not jit
        or jit.outcome != "accepted"
    ):
        return False
    coverage = Coverage(
        baseline=Baseline(kind="source", snapshot=lease.source),
        plan_digest=plan.canonical_digest,
        plan_generation=plan.plan_generation,
        attempt=lease.attempt,
        attempt_generation=lease.generation,
        paths=jit.coverage_paths,
    )
    return prepare_jit(coverage, plan) == jit


def project(runtime, expected):
    """Resolve only a typed grant from the currently mounted coordinator."""
    try:
        if type(expected) is not PickupArguments or not _active(runtime):
            return None
        raw = runtime.session.pickup_grant(expected.model_copy(deep=True))
        if type(raw) is not Grant:
            return None
        grant = Grant.model_validate_json(raw.model_dump_json(warnings="error"))
        if not grant.matches(runtime, expected) or not _active(runtime):
            return None
        store = runtime.installation.repository.identity
    except Exception:
        return None

    prepared = None

    def read(intent):
        try:
            if (
                type(intent) is not PreparationIntent
                or not grant.accepts(intent, store)
                or not grant.matches(runtime, expected)
                or not _active(runtime)
            ):
                return False
            request = Request(grant=grant, intent=intent).model_copy(deep=True)
            raw = runtime.session.observe_pickup(request)
            if (
                type(raw) is not Receipt
                or request.grant != grant
                or request.intent != intent
            ):
                return False
            receipt = Receipt.model_validate_json(raw.model_dump_json(warnings="error"))
            return (
                receipt.intent_digest == intent.digest
                and receipt.grant == grant
                and _active(runtime)
            )
        except Exception:
            return False

    def prepare(intent):
        nonlocal prepared
        prepared = None
        if not read(intent):
            return None
        prepared = intent
        return PreparationReceipt(intent.digest, grant.proof_refs, (grant.read,))

    def binding(call, lease):
        if (
            prepared is None
            or call.snapshot.store != store
            or call.story.story_id != expected.story
            or call.story.delivery_target != grant.target
            or not lease.active
            or lease.purpose != "implementation"
            or lease.anchor != runtime.installation.store
            or (lease.scope.story, lease.identity, lease.generation, lease.session)
            != (expected.story, expected.binding, expected.generation, expected.session)
            or (lease.attempt, lease.branch, lease.source)
            != (grant.attempt, grant.branch, grant.source)
            or not _eligible(call.story, lease, prepared.scope)
            or not read(prepared)
        ):
            return None
        return ImplementationBinding(
            call.snapshot,
            expected.story,
            lease.identity,
            lease.generation,
            lease.branch,
            lease.source,
            grant.target,
            lease.attempt,
        )

    return PickupInvocation(
        ManagedLifecycleAccess(
            runtime.installation,
            expected.story,
            expected.session,
            "core.managed.pickup",
            binding=expected.binding,
            generation=expected.generation,
        ),
        ServicePorts(transition_preparation=prepare, implementation_binding=binding),
    )

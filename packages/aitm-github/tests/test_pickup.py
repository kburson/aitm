"""Only a current coordinator can observe a previously prepared child."""

from types import SimpleNamespace as NS

import pytest
from aitm_core.cli.managed_catalog import PickupArguments
from aitm_core.machine.preparation import (
    PreparationAction,
    PreparationIntent,
    PreparationScope,
)
from aitm_core.models.attempts import SourceSnapshot
from aitm_core.models.config import DeliveryTarget
from aitm_core.models.events import EventActor
from aitm_core.models.lifecycle import WorkflowObservation
from aitm_core.models.operations import OperationOwner

from aitm_github.adoption import authorized_session, runtime


@pytest.mark.parametrize(
    "case",
    [
        "valid",
        "expired",
        "withdrawn",
        "foreign",
        "missing",
        "malformed",
        "wrong-proof",
        "not-receipt",
        "wrong-intent",
        "wrong-target",
        "wrong-lease",
        "wrong-policy",
        "wrong-action",
        "wrong-store",
        "unbound",
        "exception",
        "moved",
    ],
)
def test_existing_pickup(case):
    from aitm_github.pickup import Grant, Receipt

    args = PickupArguments(
        story=17, session="writer", binding="b", generation=3, target="dev"
    )
    i = NS(
        code_repository="example/work",
        code_remote="fixture",
        store=NS(store_uuid="fixture"),
        repository=NS(identity="store"),
    )
    policy = NS(
        revision="a" * 40, source=NS(digest="b" * 64), workflow=NS(digest="c" * 64)
    )
    source = SourceSnapshot(commit="a" * 40, tree="3" * 40)
    target = DeliveryTarget(repository=i.code_repository, ref="refs/heads/trunk")
    grant = Grant(
        request=args,
        installation="fixture",
        remote="fixture",
        revision=policy.revision,
        policy=policy.source.digest,
        workflow=policy.workflow.digest,
        attempt="attempt",
        branch="refs/heads/child",
        source=source,
        target=target,
        base="d" * 40,
        number=1,
        draft=True,
        proof_refs=("verified:resource",),
    )
    owner = OperationOwner(
        actor=EventActor(kind="tool", harness="aitm-cli", session="writer"),
        binding="b",
        generation=3,
    )
    scope = PreparationScope(
        store="store",
        story=17,
        owner=owner,
        policy=grant.policy,
        workflow=WorkflowObservation(
            workflow_id="test", revision=grant.workflow, state_id="plan", label="Plan"
        ),
        destination="dev",
        operation="core.attempt.begin-or-resume",
        source=source,
        target=target,
        branch=grant.branch,
        attempt=grant.attempt,
        plan_generation=1,
        mode="enforce",
    )
    action = PreparationAction(identifier="core.dev.prepare-binding", version=1)
    if case == "wrong-action":
        action = action.model_copy(update={"version": 2})
    if case == "wrong-store":
        scope = scope.model_copy(update={"store": "elsewhere"})
    intent = PreparationIntent(scope=scope, actions=(action,), reads=())

    class Session:
        active = True
        reads = 0

        def authenticated(self):
            return self.active

        def matches(self, installation, p):
            return installation is i and p is policy

        def pickup_grant(self, request):
            assert request == args
            if case == "expired":
                self.active = False
            if case == "foreign":
                return grant.model_copy(
                    update={"request": args.model_copy(update={"generation": 7})}
                )
            if case == "wrong-policy":
                return grant.model_copy(update={"policy": "0" * 64})
            if case == "missing":
                return None
            if case == "malformed":
                return grant.model_copy(update={"number": -1})
            return grant

        def observe_pickup(self, request):
            self.reads += 1
            assert request.intent == intent and request.grant == grant
            if case == "exception":
                raise RuntimeError("private")
            if case == "withdrawn" and self.reads == 2:
                self.active = False
            if case == "not-receipt":
                return None
            proof = grant
            if case == "wrong-proof" or (case == "moved" and self.reads == 2):
                proof = grant.model_copy(update={"base": "e" * 40})
            return Receipt(
                grant=proof,
                intent_digest="0" * 64 if case == "wrong-intent" else intent.digest,
            )

        def phase(self, *a):
            pytest.fail("phase")

        def ordered(self, *a):
            pytest.fail("mutation")

    session = Session()
    with authorized_session(session):
        host = runtime(i, policy)
        assert host.resolve("core.managed.pickup", object()) is None
        invocation = host.resolve("core.managed.pickup", args)
        if case in ("expired", "foreign", "wrong-policy", "missing", "malformed"):
            assert invocation is None
            return
        assert invocation is not None
        ports = invocation.ports
        assert ports.housekeeping is ports.candidate_verification is None
        if case != "unbound":
            receipt = ports.transition_preparation(intent)
            if case in (
                "wrong-proof",
                "not-receipt",
                "wrong-intent",
                "wrong-action",
                "wrong-store",
                "exception",
            ):
                assert receipt is None
                return
            assert (
                receipt.reads == (grant.read,)
                and receipt.intent_digest == intent.digest
            )
            lease = NS(
                scope=NS(story=17),
                identity="b",
                generation=3,
                session="writer",
                attempt="attempt",
                branch=grant.branch,
                source=source,
                active=True,
                purpose="implementation",
                anchor=i.store,
            )
            call = NS(
                snapshot=NS(store="store"),
                story=NS(
                    story_id=17,
                    delivery_target=target,
                    graduation=NS(source_kind="plan-entry"),
                ),
            )
            if case == "wrong-target":
                call.story.delivery_target = None
            if case == "wrong-lease":
                lease.session = "other"
            result = ports.implementation_binding(call, lease)
            assert (result is not None) == (case == "valid")
    assert ports.transition_preparation(intent) is None

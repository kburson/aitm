"""Controlled coordinator. GitHub credentials and network are never consulted."""

from dataclasses import replace
from types import SimpleNamespace as NS

import pytest
from aitm_core.cli.managed_catalog import PrOperationArguments
from aitm_core.managed.claims import Custody
from aitm_core.managed.governed_state import GovernedIntent
from aitm_core.managed.lifecycle_runtime import (
    GovernedPrEffectInvocation,
    GovernedPrRecoveryInvocation,
    ManagedLifecycleAccess,
    RetainedGovernedIntent,
)
from aitm_core.managed.operations import GovernedPrService
from aitm_core.providers.managed import (
    ChangeManagedReadiness,
    OrderedManagedDispatch,
    OrderedManagedReceipt,
)
from test_broker import ordered, provider

from aitm_github import extension
from aitm_github.adoption import authorized_session

READY = "core.managed.pr.ready"
RECOVER = "core.managed.pr.reconcile"


class Broker:
    count = 0
    observed = None
    live = True
    lose = False

    def qualify(self, intent, snapshot):
        return self.grant

    def consume(self, grant, send):
        if not self.live or self.count or grant != self.grant or send != self.send:
            return False
        self.count += 1
        self.observed = OrderedManagedReceipt(
            send=send,
            coordinates=send.request.scope.expected.model_copy(update={"draft": False}),
            evidence=("attributed",),
        )
        if self.lose:
            raise OSError("reply lost")
        return True

    def observe(self, send):
        return self.observed


@pytest.fixture
def context():
    from aitm_github.ordered import Actors, Grant, ReadyBinding

    github, _ = provider()
    s = ordered()
    request = ChangeManagedReadiness(route="ready", scope=s)
    intent = GovernedIntent(
        request=request,
        custody=Custody(
            kind="session", principal="session", generation=1, attempt="try"
        ),
        policy="a" * 64,
        workflow="b" * 64,
    )
    args = PrOperationArguments(
        story=1,
        session="session",
        binding="bind",
        generation=1,
        incarnation="one",
        pull_request="4",
        operation_id="write",
    )
    install = NS(code_repository=s.source.repository)
    access = ManagedLifecycleAccess(
        install, 1, "session", READY, binding="bind", generation=1, operation_id="write"
    )
    service = GovernedPrService(None, None, None, None, None)
    invocation = GovernedPrEffectInvocation(access, service, request)
    actors = Actors(github.host.scope.actor_id, 8, 9)
    broker = Broker()
    broker.grant = Grant(
        intent.digest,
        github.host.scope.repository_id,
        actors,
        "single-use",
        2**40,
        True,
    )
    broker.send = OrderedManagedDispatch(
        request=request, intent=intent.digest, claim="c" * 64, dispatch="dispatch"
    )
    binding = ReadyBinding(
        invocation, NS(installation=install), github.host, actors, broker
    )
    ctx = NS(
        args=args,
        install=install,
        binding=binding,
        broker=broker,
        intent=intent,
        request=request,
        active=True,
        match=True,
    )
    ctx.session = NS(
        authenticated=lambda: ctx.active,
        matches=lambda i, p: ctx.match and i == install and p == "policy",
        ready=lambda op, args: ctx.binding,
    )
    with authorized_session(ctx.session):
        ctx.runtime = extension().managed_lifecycle.factory(install, "policy")
        yield ctx


def resolve(ctx, recover=False):
    if recover:
        effect = ctx.binding.invocation
        original = RetainedGovernedIntent(ctx.intent, None, None)
        ctx.binding = replace(
            ctx.binding,
            invocation=GovernedPrRecoveryInvocation(
                replace(effect.access, capability=RECOVER), effect.service, original
            ),
        )
    call = ctx.runtime.resolve(RECOVER if recover else READY, ctx.args)
    assert call is not None
    return call.service.open_effects(lambda *_: True, lambda *_: True).resolve(
        ctx.intent, object()
    )


def proof(p, c):
    return p.qualify_ordered(c.request, c.intent.digest)


def observe(p, c):
    return p.observe_ordered(c.request, c.broker.send.claim, "dispatch")


def test_unapproved_draft_and_lost_reply(context):
    c = context
    p = resolve(c)
    assert observe(p, c) is None
    token = proof(p, c)
    assert token.matches(c.request, c.intent.digest)
    c.broker.lose = True
    with pytest.raises(OSError):
        p.dispatch_ordered(c.broker.send, token)
    with pytest.raises(ValueError):
        p.dispatch_ordered(c.broker.send, token)
    fresh = resolve(c, True)
    assert proof(fresh, c) is None
    assert observe(fresh, c) == c.broker.observed
    assert observe(fresh, c).coordinates.draft is False
    assert c.broker.count == 1


@pytest.mark.parametrize(
    "change",
    [
        "actor",
        "duplicate",
        "expired",
        "policy",
        "session",
        "stop",
        "atomic",
        "grant",
        "source",
        "base",
        "edited",
        "claim",
        "other",
    ],
)
def test_refuse_before_effect(context, change):
    c = context
    p = resolve(c)
    token = proof(p, c)
    g = c.broker.grant
    send = c.broker.send
    if change == "actor":
        c.broker.grant = replace(g, actors=replace(g.actors, writer=11))
    if change == "duplicate":
        c.broker.grant = replace(g, actors=replace(g.actors, reviewer=g.actors.writer))
    if change == "expired":
        c.broker.grant = replace(g, expires=1)
    if change == "policy":
        c.match = False
    if change == "session":
        c.active = False
    if change == "stop":
        c.broker.live = False
    if change == "atomic":
        c.broker.grant = replace(g, atomic=False)
    if change == "grant":
        c.broker.grant = replace(g, reference="other")
    if change == "edited":
        token = token.model_copy(update={"evidence": ("other",)})
    if change == "claim":
        send = send.model_copy(update={"claim": "d" * 64})
    if change in ("base", "source", "other"):
        ex = c.request.scope.expected
        key, val = {
            "source": ("source", ex.source.model_copy(update={"commit": "1" * 40})),
            "base": ("target_base", "1" * 40),
            "other": ("pull_request", "5"),
        }[change]
        bound = c.request.scope.model_copy(
            update={"expected": ex.model_copy(update={key: val})}
        )
        send = send.model_copy(
            update={"request": c.request.model_copy(update={"scope": bound})}
        )
    with pytest.raises(ValueError):
        p.dispatch_ordered(send, token)
    assert c.broker.count == 0


def test_wrong_pr_and_unattributed_receipt(context):
    c = context
    p = resolve(c)
    p.dispatch_ordered(c.broker.send, proof(p, c))
    r = c.broker.observed
    assert observe(p, c) == r
    other = r.coordinates.model_copy(update={"pull_request": "5"})
    foreign = c.request.model_copy(
        update={
            "scope": c.request.scope.model_copy(
                update={"expected": other.model_copy(update={"draft": True})}
            )
        }
    )
    c.broker.observed = OrderedManagedReceipt(
        send=r.send.model_copy(update={"request": foreign}),
        coordinates=other,
        evidence=r.evidence,
    )
    assert observe(p, c) is None
    c.broker.observed = r.coordinates
    assert observe(p, c) is None
    c.broker.observed = r
    assert p.observe_ordered(c.request, "d" * 64, "dispatch") is None
    c.match = False
    assert observe(p, c) is None


def test_unrelated_or_rebound(context):
    c = context
    for suffix in (
        "merge",
        "push",
        "refresh-source",
        "retarget",
        "redraft",
        "reconcile",
    ):
        assert c.runtime.resolve("core.managed.pr." + suffix, c.args) is None
    assert (
        c.runtime.resolve(READY, c.args.model_copy(update={"pull_request": "5"}))
        is None
    )
    p = resolve(c)
    with authorized_session(NS(authenticated=lambda: True)):
        assert proof(p, c) is None
    assert p.qualify_ordered(c.request, "d" * 64) is None


def test_missing_binding_and_grant(context):
    c = context
    old = c.binding
    c.binding = None
    assert c.runtime.resolve(READY, c.args) is None
    c.binding = replace(old, actors=replace(old.actors, ci=old.actors.writer))
    assert c.runtime.resolve(READY, c.args) is None
    c.binding = old
    assert (
        c.runtime.resolve(READY, c.args.model_copy(update={"session": "wrong"})) is None
    )
    p = resolve(c)
    c.broker.grant = None
    assert proof(p, c) is None
    c.broker.observed = OrderedManagedReceipt.model_construct(
        send=c.broker.send, coordinates=c.request.scope.expected, evidence=("wrong",)
    )
    assert observe(p, c) is None
    del c.session.ready
    assert c.runtime.resolve(READY, c.args) is None


def test_admitted_basis(context):
    c = context
    service = c.runtime.resolve(READY, c.args).service
    resolve_intent = service.open_effects(None, None).resolve
    for bad in [
        dict(workflow=None),
        dict(custody=c.intent.custody.model_copy(update={"generation": 2})),
    ]:
        assert resolve_intent(c.intent.model_copy(update=bad), None) is None
    c.match = False
    assert resolve_intent(c.intent, None) is None


def test_denied_hold(context):
    from aitm_core.providers.managed import OrderedHold

    c = context
    hold = OrderedHold(decision="hold", ref="refs/heads/main", revision="f" * 40)
    request = c.request.model_copy(
        update={"scope": c.request.scope.model_copy(update={"hold": hold})}
    )
    c.intent = c.intent.model_copy(update={"request": request})
    c.broker.grant = replace(c.broker.grant, intent=c.intent.digest)
    p = resolve(c)
    assert p.qualify_ordered(request, c.intent.digest) is None


def test_unrecognized_role_pins_and_redraft(context):
    c = context
    old = c.binding
    c.binding = replace(old, actors=None)
    assert c.runtime.resolve(READY, c.args) is None
    redraft = ChangeManagedReadiness(
        route="redraft",
        scope=c.request.scope.model_copy(
            update={
                "expected": c.request.scope.expected.model_copy(update={"draft": False})
            }
        ),
    )
    c.binding = replace(old, invocation=replace(old.invocation, request=redraft))
    assert c.runtime.resolve(READY, c.args) is None

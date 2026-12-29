"""Controlled coordinator. GitHub credentials and network are never consulted."""

import sys
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace as NS

import pytest
from aitm_core.cli.managed_catalog import (
    PickupArguments,
    PrOperationArguments,
    PrRetargetArguments,
    PrSourceArguments,
)
from aitm_core.machine.preparation import (
    PreparationAction,
    PreparationIntent,
    PreparationScope,
)
from aitm_core.managed.claims import Custody
from aitm_core.managed.governed_state import GovernedIntent
from aitm_core.managed.lifecycle_runtime import (
    GovernedPrEffectInvocation,
    GovernedPrRecoveryInvocation,
    ManagedLifecycleAccess,
    RetainedGovernedIntent,
)
from aitm_core.managed.operations import GovernedPrService
from aitm_core.models.attempts import SourceSnapshot
from aitm_core.models.config import DeliveryTarget
from aitm_core.models.events import EventActor
from aitm_core.models.lifecycle import WorkflowObservation
from aitm_core.models.operations import OperationOwner
from aitm_core.providers.managed import (
    ChangeManagedReadiness,
    OrderedHold,
    OrderedManagedDispatch,
    OrderedManagedReceipt,
    PushManagedSource,
    RefreshManagedSource,
    RetargetManagedPullRequest,
)
from test_broker import ordered, provider, source, target

from aitm_github import extension
from aitm_github.adoption import authorized_session, runtime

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
            coordinates=self.result,
            evidence=("attributed",),
        )
        if self.lose:
            raise OSError("reply lost")
        return True

    def observe(self, send, repository_id, actors):
        assert (repository_id, actors.writer, actors.reviewer, actors.ci) == (
            42,
            7,
            8,
            9,
        )
        return self.observed


@pytest.fixture
def context():
    from aitm_github.ordered import Actors, Grant, OrderedBinding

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
    broker.result = s.expected.model_copy(update={"draft": False})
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
    binding = OrderedBinding(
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
        ordered=lambda op, args: ctx.binding,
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
    call = ctx.runtime.resolve(
        RECOVER if recover else ctx.binding.invocation.access.capability, ctx.args
    )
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
def test_refuse_before_effect(operation, change):
    c = operation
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
    del c.session.ordered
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


@pytest.fixture(params=["ready", "push", "refresh-source", "retarget"])
def operation(request, context):
    c = context
    if request.param == "ready":
        return c
    action = "core.managed.pr." + request.param
    original = c.binding.invocation
    args = c.args.model_dump()
    scope = c.request.scope
    if request.param == "retarget":
        dto = RetargetManagedPullRequest(
            scope=scope,
            destination=target("next"),
            destination_base="f" * 40,
            destination_incarnation="next",
        )
        c.args = PrRetargetArguments(
            **args,
            destination=dto.destination.ref,
            destination_base=dto.destination_base,
            destination_incarnation="next",
        )
        change = dict(
            target=dto.destination,
            target_base=dto.destination_base,
            target_incarnation="next",
        )
    else:
        kind = PushManagedSource if request.param == "push" else RefreshManagedSource
        dto = kind(scope=scope, result=source("d"))
        c.args = PrSourceArguments(**args, head=dto.result.commit, tree=dto.result.tree)
        change = dict(source=dto.result)
    c.broker.result = scope.expected.model_copy(
        update=dict(change, authorization_epoch=1)
    )
    c.binding = replace(
        c.binding,
        invocation=replace(
            original, access=replace(original.access, capability=action), request=dto
        ),
    )
    c.request = dto
    c.intent = c.intent.model_copy(update={"request": dto})
    c.broker.grant = replace(c.broker.grant, intent=c.intent.digest)
    c.broker.send = c.broker.send.model_copy(
        update={"request": dto, "intent": c.intent.digest}
    )
    return c


def test_catalog_recovery(operation):
    c = operation
    p = resolve(c)
    c.broker.lose = True
    token = proof(p, c)
    with pytest.raises(OSError):
        p.dispatch_ordered(c.broker.send, token)
    with pytest.raises(ValueError):
        p.dispatch_ordered(c.broker.send, token)
    c.args = PrOperationArguments(
        **c.args.model_dump(include=set(PrOperationArguments.model_fields))
    )
    cold = resolve(c, True)
    assert proof(cold, c) is None
    with pytest.raises(ValueError):
        cold.dispatch_ordered(c.broker.send, token)
    assert observe(cold, c).coordinates == c.broker.result
    saved = c.broker.observed
    for bad in (
        {"authorization_epoch": 7},
        {"pull_request": "5"},
        {"target_base": "0" * 40},
    ):
        c.broker.observed = saved.model_copy(
            update={"coordinates": c.broker.result.model_copy(update=bad)}
        )
        assert observe(cold, c) is None
    c.broker.observed = None
    assert observe(cold, c) is None
    assert c.broker.count == 1


@pytest.mark.parametrize("decision", ["hold", "clear", "repair"])
def test_admission_rewrite(operation, decision):
    c = operation
    repair = (
        dict(repair_pull_request="4", repair_head="a" * 40)
        if decision == "repair"
        else {}
    )
    hold = OrderedHold(
        decision=decision, ref="refs/heads/main", revision="f" * 40, **repair
    )
    scope = c.request.scope.model_copy(
        update={"hold": hold, "proof_refs": ("admitted",)}
    )
    c.request = c.request.model_copy(update={"scope": scope})
    c.intent = c.intent.model_copy(update={"request": c.request})
    c.broker.grant = replace(c.broker.grant, intent=c.intent.digest)
    permitted = decision == "clear" or (
        decision == "repair" and c.request.route == "ready"
    )
    assert (proof(resolve(c), c) is not None) == permitted


def test_argument_substitution(operation):
    c = operation
    other = {
        "retarget": {"destination_base": "3" * 40},
        "ready": {"pull_request": "7"},
    }.get(c.request.route, {"tree": "3" * 40})
    assert (
        c.runtime.resolve(
            c.binding.invocation.access.capability, c.args.model_copy(update=other)
        )
        is None
    )
    assert c.runtime.resolve("core.managed.pr.merge", c.args) is None


def test_request_for_another_route_cannot_ride_ready_access(context):
    c = context
    other = PushManagedSource(scope=c.request.scope, result=source("d"))
    c.binding = replace(
        c.binding, invocation=replace(c.binding.invocation, request=other)
    )
    assert c.runtime.resolve(READY, c.args) is None


@pytest.fixture
def local(context, tmp_path):
    from aitm_github.local_ready import Attestation, Ledger, Permit, Session

    c = context
    c.ledger = Ledger(tmp_path / "private.sqlite")
    c.ledger.create()
    c.permit = Permit(c.intent, c.broker.grant, "d" * 64, "e" * 64)
    c.ledger.issue(c.permit)
    c.published = c.broker.send
    c.current = c.permit
    c.atomic = True
    c.write = True
    c.read = True
    c.facts = Attestation("d" * 64, "e" * 64, c.intent.policy, "try", 7)
    c.policy = object()
    c.host = NS(
        current=lambda p: c.atomic and c.write and c.current == p,
        published=lambda p: c.published,
        apply=lambda p, s: c.broker.consume(p.grant, s),
        observe=lambda p, s: (
            c.broker.observe(s, 42, p.grant.actors) if c.read else None
        ),
    )

    def session():
        return Session(
            c.ledger,
            c.permit,
            c.binding.invocation,
            c.binding.managed,
            c.binding.host,
            c.host,
            c.policy,
            lambda: c.facts if c.active else None,
        )

    c.session_factory = session
    return c


def test_local_lost_reply_reopens_read_only(local):
    c = local
    with authorized_session(c.session_factory()):
        c.runtime = extension().managed_lifecycle.factory(c.install, c.policy)
        p = resolve(c)
        c.broker.lose = True
        with pytest.raises(OSError):
            p.dispatch_ordered(c.broker.send, proof(p, c))
    c.ledger.revoke(c.permit)
    call = c.binding.invocation
    c.binding = replace(
        c.binding,
        invocation=GovernedPrRecoveryInvocation(
            replace(call.access, capability=RECOVER),
            call.service,
            RetainedGovernedIntent(c.intent, None, None),
        ),
    )
    c.write = False
    for _ in range(2):
        with authorized_session(c.session_factory()):
            c.runtime = extension().managed_lifecycle.factory(c.install, c.policy)
            p = resolve(c)
            assert observe(p, c) == c.broker.observed
            assert proof(p, c) is None
            c.read = False
            assert observe(p, c) is None
            c.read = True
    assert c.broker.count == 1


@pytest.mark.parametrize(
    "change",
    [
        "attempt",
        "policy",
        "workflow",
        "role",
        "operation_id",
        "proof_refs",
        "pull_request",
        "draft",
        "source",
        "target_base",
        "authorization_epoch",
        "hold",
        "repair",
    ],
)
def test_local_exact_intent(local, change):
    c = local
    work = c.intent
    s = c.request.scope
    expected = s.expected
    if change == "attempt":
        work = work.model_copy(
            update={"custody": work.custody.model_copy(update={"attempt": "other"})}
        )
    elif change in ("policy", "workflow"):
        work = work.model_copy(update={change: "f" * 64})
    elif change in ("hold", "repair"):
        s = s.model_copy(
            update={
                "hold": OrderedHold(
                    ref="refs/heads/stop",
                    revision="d" * 40,
                    decision=change,
                    **(
                        {
                            "repair_pull_request": "4",
                            "repair_head": expected.source.commit,
                        }
                        if change == "repair"
                        else {}
                    ),
                )
            }
        )
    elif change in ("role", "operation_id", "proof_refs"):
        s = s.model_copy(
            update={change: ("other",) if change == "proof_refs" else "other"}
        )
    else:
        value = dict(
            pull_request="5",
            draft=False,
            source=source("e"),
            target_base="e" * 40,
            authorization_epoch=1,
        )[change]
        s = s.model_copy(
            update={"expected": expected.model_copy(update={change: value})}
        )
    work = work.model_copy(
        update={"request": c.request.model_copy(update={"scope": s})}
    )
    session = c.session_factory()
    assert session.qualify(work, None) is None
    if change in ("hold", "repair", "draft"):
        with pytest.raises(ValueError):
            replace(
                c.permit, intent=work, grant=replace(c.permit.grant, intent=work.digest)
            )


@pytest.mark.parametrize(
    "change",
    [
        "installation",
        "build",
        "actors",
        "expired",
        "atomic",
        "revoked",
        "unpublished",
        "dispatch",
        "claim",
        "stop",
        "missing",
        "session",
    ],
)
def test_local_refusals(local, change):
    c = local
    session = c.session_factory()
    token = session.qualify(c.intent, None)
    assert token == c.permit.grant
    if change in ("installation", "build"):
        c.permit = replace(c.permit, **{change: "9" * 64})
        c.current = c.permit
        session = c.session_factory()
    elif change == "actors":
        token = replace(token, actors=replace(token.actors, reviewer=12))
    elif change == "expired":
        token = replace(token, expires=1)
    elif change == "atomic":
        c.atomic = False
    elif change == "revoked":
        c.ledger.revoke(c.permit)
    elif change == "missing":
        c.ledger.path.unlink()
    elif change == "unpublished":
        c.published = None
    elif change == "session":
        c.active = False
    elif change == "stop":
        c.write = False
    else:
        c.published = c.published.model_copy(update={change: "e" * 64})
    if change == "missing":
        with pytest.raises(OSError):
            session.consume(token, c.broker.send)
        with pytest.raises(OSError):
            session.observe(c.broker.send, 42, c.binding.actors)
        assert not c.ledger.path.exists()
    else:
        assert not session.consume(token, c.broker.send)
    assert c.broker.count == 0


def test_local_competing_reservations(local):
    import sqlite3
    from concurrent.futures import ThreadPoolExecutor

    c = local
    sends = []
    c.host.apply = lambda p, s: sends.append(s) is None

    def send(_):
        return c.session_factory().consume(c.permit.grant, c.broker.send)

    with ThreadPoolExecutor(2) as pool:
        assert sorted(pool.map(send, range(2))) == [False, True]
    assert sends == [c.broker.send]
    assert c.session_factory().qualify(c.intent, None) is None
    with pytest.raises(sqlite3.IntegrityError):
        c.ledger.issue(
            replace(c.permit, grant=replace(c.permit.grant, reference="another"))
        )


def test_local_stop_between_reserve_and_host(local):
    c = local
    calls = iter([True, False])
    c.host.current = lambda p: next(calls)
    with pytest.raises(OSError):
        c.session_factory().consume(c.permit.grant, c.broker.send)
    c.host.current = lambda p: True
    fresh = c.session_factory()
    assert not fresh.consume(c.permit.grant, c.broker.send)
    assert fresh.observe(c.broker.send, 42, c.binding.actors) is None
    assert c.broker.count == 0


@pytest.mark.parametrize(
    "pin",
    ["build", "installation", "policy", "attempt", "actor", "session", "operation_id"],
)
def test_local_live_attestation_rechecked(local, pin):
    c = local
    session = c.session_factory()
    assert session.qualify(c.intent, None)
    if pin in ("session", "operation_id"):
        call = session.invocation
        session = replace(
            session,
            invocation=replace(call, access=replace(call.access, **{pin: "changed"})),
        )
    else:
        c.facts = replace(c.facts, **{pin: 12 if pin == "actor" else "9" * 64})
    assert not session.consume(c.permit.grant, c.broker.send)
    assert c.broker.count == 0


def test_local_denies_different_mount_and_unknown_revocation(local):
    c = local
    session = c.session_factory()
    assert session.ordered("core.managed.pr.push", c.args) is None
    with authorized_session(session):
        factory = extension().managed_lifecycle.factory
        assert factory(c.install, object()) is None
        assert factory(NS(code_repository=c.install.code_repository), c.policy) is None
    with pytest.raises(ValueError):
        c.ledger.revoke(replace(c.permit, build="9" * 64))


def test_local_storage_disappears_before_commit(local):
    c = local

    def lookup(p):
        c.ledger.path.unlink()
        return c.published

    c.host.published = lookup
    with pytest.raises(OSError):
        c.session_factory().consume(c.permit.grant, c.broker.send)
    assert not c.ledger.path.exists()
    assert c.broker.count == 0


def test_local_host_drift_after_commit_cannot_replay(local):
    c = local
    c.host.apply = lambda p, s: False
    with pytest.raises(OSError):
        c.session_factory().consume(c.permit.grant, c.broker.send)
    assert not c.session_factory().consume(c.permit.grant, c.broker.send)
    assert c.broker.count == 0


def test_local_rejects_observation_drift(local):
    c = local
    assert c.session_factory().consume(c.permit.grant, c.broker.send)
    bad = c.broker.observed.model_copy(update={"coordinates": c.request.scope.expected})
    c.host.observe = lambda p, s: bad
    assert c.session_factory().observe(c.broker.send, 42, c.binding.actors) is None
    assert c.session_factory().observe(c.broker.send, 43, c.binding.actors) is None


def test_local_expired_permit_cannot_send(local):
    c = local
    c.permit = replace(c.permit, grant=replace(c.permit.grant, expires=1))
    c.ledger = replace(c.ledger, path=c.ledger.path.with_name("expired"))
    c.ledger.create()
    c.ledger.issue(c.permit)
    c.current = c.permit
    assert c.session_factory().qualify(c.intent, None) is None


def test_local_corrupt_ledger_is_uncertain(local):
    c = local
    c.ledger.path.write_bytes(b"not a database")
    session = c.session_factory()
    with pytest.raises(OSError):
        session.qualify(c.intent, None)
    with pytest.raises(OSError):
        session.observe(c.broker.send, 42, c.binding.actors)
    assert c.broker.count == 0


@pytest.fixture
def creation():
    from aitm_core.cli.managed_catalog import CreateArguments
    from aitm_core.managed.claims import EffectClaim
    from aitm_core.managed.incarnations import (
        Incarnation,
        IncarnationRecord,
        ResourceKey,
    )
    from aitm_core.managed.provision import ProvisionReadback, ProvisionRequest

    from aitm_github.ordered import Actors
    from aitm_github.provision import CREATE, Evidence, Permit, Session

    s = ordered()
    key = ResourceKey(story=1, repository=s.source.repository, role="working")
    resource = Incarnation(
        key=key,
        operation="open",
        identity="new",
        source=s.source,
        target=s.expected.target,
        source_head=s.expected.target_base,
        target_base=s.expected.target_base,
    )
    owner = Custody(kind="provisioning", principal="operator", generation=1)
    request = ProvisionRequest(resource, owner, workflow_digest="e" * 64)
    grant = Permit(
        request,
        CREATE,
        "a" * 64,
        "b" * 64,
        "c" * 64,
        "attempt",
        42,
        Actors(7, 8, 9),
        "scope",
        2**40,
        "same-base",
    )

    def claim(effect):
        return EffectClaim(
            identity=resource.claim_identity(effect), effect=effect, policy=grant.policy
        ).mark_sent(effect + "-send", owner)

    branch, draft = claim("branch"), claim("draft")
    record = IncarnationRecord(
        incarnation=resource, custody=owner, branch=branch, draft=draft
    )
    c = NS(
        g=grant,
        r=resource,
        b=branch,
        d=draft,
        state=record,
        live=True,
        sends=[],
        policy=object(),
    )

    def fact(k):
        return ProvisionReadback(
            effect=k.effect,
            incarnation=resource,
            claim=k.identity,
            dispatch=k.dispatch,
            protected=True,
            draft=k == draft,
            drafts=("PR1",) if k == draft else (),
            evidence=k.effect,
        )

    c.branch = fact(branch)
    c.draft = fact(draft)
    c.proof = Evidence(42, 7, c.branch)
    c.seen = c.branch
    c.install = NS(code_repository=key.repository)
    c.managed = NS(installation=c.install, read=lambda key: c.state)
    c.port = NS(
        current=lambda g: c.live and g == c.g,
        supports=lambda g: g.mode == "same-base",
        create=lambda g, k, prior: c.sends.append((k, prior)) is None,
        retained=lambda g, k: c.proof,
        observe=lambda g, k: c.seen,
        target=lambda g: "target",
    )
    c.session = Session(grant, c.managed, c.policy, c.port)
    c.args = CreateArguments(story=1, session="operator", operation_id="open")
    return c


def test_create_mount_rejects_partial_and_reused_service(creation):
    from aitm_core.managed.claims import ManagedConflict

    c = creation
    with authorized_session(c.session):
        factory = extension().managed_lifecycle.factory
        runtime = factory(c.install, c.policy)
        assert factory(c.install, object()) is None
        assert runtime.resolve(READY, c.args) is None
        assert runtime.resolve_hosted_phase(object()) is None
        invocation = runtime.resolve(c.g.capability, c.args)
        assert invocation.service.retirement is None
        with pytest.raises(ManagedConflict):
            invocation.service.provision(c.g.request)
        c.state = None
        with pytest.raises(ManagedConflict):
            invocation.service.provision(c.g.request)
    assert runtime.resolve(c.g.capability, c.args) is None
    assert not c.sends


@pytest.mark.parametrize(
    "key,value",
    [
        ("story", 2),
        ("operation_id", "other"),
        ("operation_id", None),
        ("session", "worker"),
    ],
)
def test_create_exact_arguments(creation, key, value):
    c = creation
    with authorized_session(c.session):
        runtime = extension().managed_lifecycle.factory(c.install, c.policy)
        assert (
            runtime.resolve(c.g.capability, c.args.model_copy(update={key: value}))
            is None
        )


@pytest.mark.parametrize(
    "change",
    ["policy", "actor", "target", "lost", "fenced", "replaced", "denied", "absent"],
)
def test_branch_requires_live_claim(creation, change):
    from aitm_core.managed.claims import ManagedConflict

    c = creation
    with authorized_session(c.session):
        _begin_create(c)
        assert c.session.qualify(c.r, c.g.policy).mode == "same-base"
        assert c.session.observe_target(c.r) == "target"
        k = c.b
        if change == "policy":
            k = k.model_copy(update={"policy": "1" * 64})
        elif change == "actor":
            c.g = replace(c.g, actors=replace(c.g.actors, writer=12))
        elif change == "target":
            c.r = c.r.model_copy(update={"target_base": "1" * 40})
        elif change == "lost":
            c.port.create = lambda *_: False
        elif change == "fenced":
            c.state = NS(
                incarnation=c.r,
                custody=c.g.request.custody,
                retirement=NS(fence="retiring"),
                branch=c.b,
            )
        elif change == "replaced":
            c.state = c.state.model_copy(
                update={"incarnation": c.r.model_copy(update={"identity": "foreign"})}
            )
        elif change == "denied":
            c.live = False
        else:
            c.state = None
        with pytest.raises((ManagedConflict, OSError)):
            c.session.send_branch(c.r, k)
        assert not c.sends


def test_branch_ack_and_fresh_observation(creation):
    c = creation
    with authorized_session(c.session):
        _begin_create(c)
        c.session.send_branch(c.r, c.b)
        assert c.sends == [(c.b, None)]
        assert c.session.observe(c.r, c.b) == c.branch
        c.live = False
        assert c.session.observe(c.r, c.b) is None
        assert c.session.qualify(c.r, c.g.policy) is None
    assert c.session.observe_target(c.r) is None


@pytest.mark.parametrize(
    "change",
    [
        "actor",
        "repository",
        "pr",
        "drift",
        "unprotected",
        "missing",
        "claim",
        "dispatch",
        "reused",
    ],
)
def test_draft_requires_independent_attribution(creation, change):
    c = creation
    c.proof = replace(c.proof, receipt=c.draft)
    c.seen = c.draft
    with authorized_session(c.session):
        assert c.session.observe(c.r, c.d) == c.draft
        if change == "actor":
            c.proof = replace(c.proof, actor=8)
        elif change == "repository":
            c.proof = replace(c.proof, repository_id=43)
        elif change == "pr":
            c.seen = c.draft.model_copy(update={"drafts": ("PR2",)})
        elif change == "drift":
            c.seen = c.branch
        elif change == "unprotected":
            c.seen = c.draft.model_copy(update={"protected": False})
        elif change == "missing":
            c.proof = None
        elif change == "reused":
            c.seen = c.draft.model_copy(
                update={"incarnation": c.r.model_copy(update={"identity": "other"})}
            )
        else:
            c.seen = c.draft.model_copy(update={change: "a" * 64})
        assert c.session.observe(c.r, c.d) is None


@pytest.mark.parametrize(
    "change",
    ["capability", "policy", "workflow", "role", "terminal", "evidence", "mode"],
)
def test_invalid_creation_permit(creation, change):
    c = creation
    updated = {
        "capability": dict(capability=READY),
        "policy": dict(policy="invalid"),
        "workflow": dict(request=replace(c.g.request, workflow_digest=None)),
        "role": dict(actors=replace(c.g.actors, ci=7)),
        "terminal": dict(
            request=replace(
                c.g.request,
                custody=c.g.request.custody.model_copy(update={"kind": "terminal"}),
            )
        ),
        "evidence": dict(evidence=" "),
        "mode": dict(mode="unknown"),
    }[change]
    with pytest.raises(ValueError):
        replace(c.g, **updated)


def test_reconcile_draft_only_on_exact_settled_branch(creation):
    from aitm_core.managed.claims import EffectProof, ManagedConflict

    from aitm_github.provision import RECONCILE

    c = creation
    c.g = replace(c.g, capability=RECONCILE)
    session = replace(c.session, permit=c.g)
    proof = EffectProof(
        claim=c.b.identity,
        dispatch=c.b.dispatch,
        kind="adopted",
        evidence=c.branch.evidence,
        result=c.r.identity,
        receipt_digest=c.branch.digest,
    )
    with authorized_session(session):
        prior = c.state
        c.state = prior.model_copy(
            update={"draft": c.d.model_copy(update={"state": "prepared"})}
        )
        session.admit(c.g.request)
        c.state = prior
        with pytest.raises(ManagedConflict):
            session.send_draft(c.r, c.d, c.branch)
        c.state = c.state.model_copy(update={"branch": c.b.reconcile(proof)})
        with pytest.raises(ManagedConflict):
            session.send_draft(
                c.r, c.d, c.branch.model_copy(update={"dispatch": "foreign"})
            )
        assert not c.sends
        session.send_draft(c.r, c.d, c.branch)
        assert c.sends == [(c.d, c.branch)]
        with pytest.raises(ManagedConflict):
            session.send_draft(c.r, c.d, c.branch)
        assert len(c.sends) == 1


def test_invalid_host_evidence_does_not_clear_claim(creation):
    c = creation
    c.seen = None
    with authorized_session(c.session):
        assert c.session.observe(c.r, c.b) is None
        c.seen = c.branch.model_copy(update={"drafts": ("foreign",)})
        c.proof = replace(c.proof, receipt=c.seen)
        assert c.session.observe(c.r, c.b) is None
        assert (
            c.session.observe(c.r, c.b.model_copy(update={"state": "prepared"})) is None
        )


def test_expired_creation_session_never_mounts(creation):
    c = creation
    c.g = replace(c.g, expires=1)
    assert not replace(c.session, permit=c.g).authenticated()


def _begin_create(c):
    prior = c.state
    c.state = None
    c.session.admit(c.g.request)
    c.state = prior


def test_sent_at_restart_cannot_replay(creation):
    from aitm_core.managed.claims import ManagedConflict

    from aitm_github.provision import RECONCILE

    c = creation
    c.g = replace(c.g, capability=RECONCILE)
    session = replace(c.session, permit=c.g)
    with authorized_session(session):
        session.admit(c.g.request)
        with pytest.raises(ManagedConflict):
            session.send_branch(c.r, c.b)
        assert session.observe(c.r, c.b) == c.branch
        assert not c.sends


def test_host_does_not_support_draft_mode(creation):
    c = creation
    c.port.supports = lambda g: False
    with authorized_session(c.session):
        assert c.session.qualify(c.r, c.g.policy) is None


# Reuse Core's simulated store fixtures without replacing the installed provider.
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "aitm-core"))
try:
    from tests.unit.test_c83 import boundary as boundary
    from tests.unit.test_c83 import scope as scope
finally:
    sys.path.pop(0)


@pytest.mark.parametrize("case", ["normal", "ambiguous", "lost", "foreign", "reuse"])
def test_installed_order(scope, case):
    from aitm_core.cli.managed_lifecycle import dispatch_managed
    from aitm_core.managed.lifecycle_runtime import InstalledManagedRuntime
    from tests.unit.test_c83 import CUSTODY, DEFAULT, ProvisionRequest

    from aitm_github.provision import (
        CREATE,
        RECONCILE,
        Actors,
        Evidence,
        Permit,
        Session,
    )

    host, start, cold = scope
    if case == "lost":
        host.lost = {"branch", "draft"}
    view = start.managed._view()
    request = ProvisionRequest(DEFAULT, CUSTODY, workflow_digest=view.workflow_digest)
    records = {}

    class Port:
        def supports(self, p):
            return p.mode == "same-base"

        def current(self, p):
            return p.request == request

        def target(self, p):
            return host.observe_target(DEFAULT)

        def create(self, p, k, branch):
            assert k.effect not in records
            if case == "reuse" and k.effect == "branch":
                return False
            try:
                if k.effect == "branch":
                    host.send_branch(DEFAULT, k)
                else:
                    host.send_draft(DEFAULT, k, branch)
            finally:
                records[k.effect] = Evidence(42, 7, host.observe(DEFAULT, k))
            if case == "ambiguous" and k.effect == "branch":
                raise ValueError("malformed reply")
            return True

        def retained(self, p, k):
            return records.get(k.effect)

        def observe(self, p, k):
            seen = host.observe(DEFAULT, k)
            if case == "foreign" and k.effect == "draft":
                return seen.model_copy(update={"drafts": ("foreign",)})
            return seen

    def run(core, op):
        m = core.managed
        g = Permit(
            request,
            op,
            "a" * 64,
            "b" * 64,
            view.policy,
            "attempt",
            42,
            Actors(7, 8, 9),
            "trusted",
            2**40,
            "same-base",
        )
        policy = object()
        with authorized_session(Session(g, m, policy, Port())):
            installed = extension().managed_lifecycle.factory(m.installation, policy)
            result = dispatch_managed(
                op,
                dict(
                    story=DEFAULT.key.story,
                    session=CUSTODY.principal,
                    operation_id=DEFAULT.operation,
                ),
                runtime=InstalledManagedRuntime(m.installation, installed),
            )
            return result

    out = run(start, CREATE)
    assert out.detail and out.detail.status == (
        "verified" if case == "normal" else "pending"
    ), out
    if case == "lost":
        assert [s for s, _ in host.transmissions] == ["branch"]
        assert not run(cold(), CREATE).detail
        assert run(cold(), RECONCILE).detail.status == "pending"
    for _ in range(2):
        result = run(cold(), RECONCILE)
        assert result.detail and result.detail.status == (
            "pending" if case in ("foreign", "reuse") else "verified"
        ), result
    assert [s for s, _ in host.transmissions] == (
        [] if case == "reuse" else ["branch", "draft"]
    )


@pytest.fixture
def terminal(boundary):
    from aitm_core.managed import retire as api
    from aitm_core.managed.incarnations import ManagedAuthority
    from aitm_core.managed.retirement_fence import RetirementAuthority
    from tests.unit.test_c85 import (
        CUSTODY,
        KEY,
        TERMINAL,
        Host,
        abandoned,
        owned_branch,
        settle_branch_and_draft,
    )

    from aitm_github.retire import Actors, Journal, Permit, Session

    host = Host(api)
    intent = abandoned(api).model_copy(update={"worktree": None})
    c = NS(
        host=host,
        api=api,
        policy=object(),
        valid=True,
        refs={"other": "unchanged", intent.parent.source.ref: intent.parent.head},
        journal={},
    )
    c.grant = Permit(
        intent, "a" * 64, "b" * 64, "c" * 64, "cleanup", 42, Actors(7, 8, 9), 2**40
    )

    class Port:
        def current(self):
            return c.grant

        def terminal(self, grant, snapshot):
            return c.valid

        def apply(self, g, r, q):
            assert g == c.grant
            assert c.refs.get(intent.parent.source.ref) == intent.parent.head
            try:
                host.send(r, q)
            finally:
                if host.absent:
                    c.refs.pop(intent.parent.source.ref)
                c.journal[r.effect_id] = Journal(42, 7, "cleanup", host.reconcile(r))

        def retained(self, g, r):
            return c.journal.get(r.effect_id)

        def observe(self, g, r):
            if isinstance(r, api.ClosePullRequest):
                return api.ClosedPullRequest(request=r, observation=host.pull_request)
            if intent.parent.source.ref not in c.refs:
                return api.DeletedSourceRef(
                    request=r,
                    deletion="expected-oid",
                    evidence="cas-delete",
                    source_absent=True,
                )
            return None

        observe_pull_request = host.observe_pull_request
        control = host.control
        verify_control = host.verify_control
        qualify = host.qualify

    c.port = Port()

    def build(identity):
        managed = ManagedAuthority(identity.installation, lambda *_: True)
        return RetirementAuthority(
            managed,
            authorize=lambda *_: True,
            observe_branch=lambda p, r: (
                owned_branch(p, r) if c.refs.get(p.source.ref) == p.head else None
            ),
        )

    m = build(boundary.sender).managed
    settle_branch_and_draft(m)
    m.rebind(KEY, CUSTODY, TERMINAL)
    c.session = lambda: Session(c.grant, build(boundary.cold()), c.policy, c.port)
    return c


def _retire(c):
    from aitm_core.cli.managed_lifecycle import dispatch_managed
    from aitm_core.managed.lifecycle_runtime import InstalledManagedRuntime

    from aitm_github.retire import RETIRE

    session = c.session()
    i = c.grant.intent
    install = session.authority.managed.installation
    with authorized_session(session):
        runtime = extension().managed_lifecycle.factory(install, c.policy)
        out = dispatch_managed(
            RETIRE,
            dict(
                story=i.incarnation.key.story,
                session=i.custody.principal,
                operation_id=i.digest,
            ),
            runtime=InstalledManagedRuntime(install, runtime),
        )
        assert out.detail, out
        return out.detail.status


@pytest.mark.parametrize(
    "case", ["ordinary", "delivered", "closed", "lost", "malformed"]
)
def test_terminal_complete(terminal, case):
    from tests.unit.test_c85 import delivered

    c = terminal
    h = c.host
    api = c.api
    if case == "closed":
        h.pull_request = h.pull_request.model_copy(update={"state": "closed"})
    if case == "delivered":
        i = delivered(api, c.grant.intent)
        c.grant = replace(c.grant, intent=i)
        h.pull_request = h.pull_request.model_copy(
            update={"state": "merged", "landed": i.delivery.result.commit}
        )
    if case == "lost":
        h.lost = {api.ClosePullRequest, api.DeleteSourceRef}
        assert _retire(c) == "pending"
        assert len(h.effects) == 1 and len(c.refs) == 2
        assert _retire(c) == "pending"
    if case == "malformed":
        apply = c.port.apply

        def lost(*args):
            apply(*args)
            raise ValueError("unknown reply")

        c.port.apply = lost
        assert _retire(c) == "pending"
        c.port.apply = apply
    assert _retire(c) == "verified"
    assert _retire(c) == "verified"
    assert [type(r) for r in h.effects] == (
        [api.DeleteSourceRef]
        if case in ("delivered", "closed")
        else [api.ClosePullRequest, api.DeleteSourceRef]
    )
    assert c.refs == {"other": "unchanged"}


@pytest.mark.parametrize(
    "change",
    [
        "missing",
        "actor",
        "attempt",
        "repository",
        "mismatch",
        "recreated",
        "absent",
        "moved",
    ],
)
def test_terminal_pending(terminal, change):
    c = terminal
    deletion = change in ("recreated", "absent")
    c.host.lost = {c.api.DeleteSourceRef if deletion else c.api.ClosePullRequest}
    assert _retire(c) == "pending"
    prior = list(c.host.effects)
    k = prior[-1].effect_id
    j = c.journal[k]
    if change in ("missing", "absent"):
        c.journal.pop(k)
    elif change == "actor":
        c.journal[k] = replace(j, actor=8)
    elif change == "attempt":
        c.journal[k] = replace(j, attempt="other")
    elif change == "repository":
        c.journal[k] = replace(j, repository_id=43)
    elif change == "mismatch":
        c.journal[k] = replace(
            j,
            receipt=j.receipt.model_copy(
                update={
                    "observation": j.receipt.observation.model_copy(
                        update={"evidence": "other"}
                    )
                }
            ),
        )
    else:
        c.refs[c.grant.intent.parent.source.ref] = "f" * 40
    assert _retire(c) in ("pending", "held")
    assert c.host.effects == prior


@pytest.mark.parametrize("change", ["authority", "pr", "qualification", "control"])
def test_terminal_refusal(terminal, change):
    c = terminal
    if change == "authority":
        c.valid = False
    if change == "pr":
        c.host.pull_request = c.host.pull_request.model_copy(
            update={"pull_request": "foreign"}
        )
    if change == "qualification":
        c.host.unsupported.add(c.api.ClosePullRequest)
    if change == "control":
        c.port.verify_control = lambda *_: False
    assert _retire(c) == ("unsupported" if change == "qualification" else "held")
    assert not c.host.effects


def test_terminal_binding(terminal):
    from aitm_core.cli.managed_catalog import RetireArguments
    from tests.unit.test_c85 import abandoned

    from aitm_github.retire import RETIRE

    c = terminal
    s = c.session()
    i = c.grant.intent
    install = s.authority.managed.installation
    args = RetireArguments(
        story=i.incarnation.key.story,
        session=i.custody.principal,
        operation_id=i.digest,
    )
    with authorized_session(s):
        factory = extension().managed_lifecycle.factory
        runtime = factory(install, c.policy)
        assert factory(install, object()) is None
        assert runtime.resolve(READY, args) is None
        assert runtime.resolve_hosted_phase(object()) is None
        assert (
            runtime.resolve(RETIRE, args.model_copy(update={"operation_id": "other"}))
            is None
        )
        service = runtime.resolve(RETIRE, args).service
        c.grant = replace(c.grant, actors=replace(c.grant.actors, writer=12))
        assert service.run(i).status == "held"
    assert s.resolve(RETIRE, args) is None
    assert not c.host.effects
    assert not replace(s, permit=replace(s.permit, expires=1)).authenticated()
    retained = c.api.ScrapSource(
        parent=i.parent, retained="retained-recovery", evidence="proof"
    )
    for value in (
        abandoned(c.api),
        i.model_copy(update={"disposition": "scrap", "retained_source": retained}),
        i.model_copy(update={"retained_source": retained}),
    ):
        with pytest.raises(ValueError):
            replace(c.grant, intent=value)


def test_terminal_recovery_rejects_unpublished_or_replayed_effect(terminal):
    c = terminal
    i = c.grant.intent
    session = c.session()
    with authorized_session(session):
        assert session.reconcile(object()) is None
    c.host.lost.add(c.api.ClosePullRequest)
    assert _retire(c) == "pending"
    (request,) = c.host.effects
    assert session.observe_pull_request(i) is None
    assert session.qualify(request) is None
    assert session.reconcile(request) is None
    with authorized_session(session):
        session.admit(i)
        with pytest.raises(ValueError):
            session.admit(i)
        with pytest.raises(ValueError):
            session.send(request, session.qualify(request))
        assert (
            session.reconcile(request.model_copy(update={"pull_request": "other"}))
            is None
        )
        assert session.reconcile(request) == c.host.reconcile(request)

        def corrupt(*args):
            raise ValueError("malformed evidence")

        c.port.observe = corrupt
        assert session.reconcile(request) is None
    assert c.host.effects == [request]


def test_terminal_custody_substitution(terminal):
    c = terminal
    i = c.grant.intent
    c.grant = replace(
        c.grant,
        intent=i.model_copy(
            update={"custody": i.custody.model_copy(update={"generation": 9})}
        ),
    )
    assert _retire(c) == "held"
    session = c.session()
    with authorized_session(session):
        assert session.reconcile(object()) is None
    assert not c.host.effects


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
@pytest.mark.parametrize("root", [False, True])
def test_existing_pickup(case, root):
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
            if root:
                _standalone(call, lease, policy.source.digest)
            if case == "wrong-target":
                call.story.delivery_target = None
            if case == "wrong-lease":
                lease.session = "other"
            if root and case == "valid":
                story = call.story
                for obj, key, wrong in (
                    (story, "kind", "epic"),
                    (story.graduation, "parent", 1),
                    (story.relationships, "parent", 1),
                    (story, "jit", None),
                    (story.accepted_documents["plan"], "plan_generation", 2),
                    (story.accepted_documents["plan"], "canonical_digest", "1" * 64),
                    (lease, "branch", "refs/heads/other"),
                    (lease, "source", source.model_copy(update={"commit": "e" * 40})),
                    (lease, "active", False),
                ):
                    old = getattr(obj, key)
                    setattr(obj, key, wrong)
                    assert ports.implementation_binding(call, lease) is None
                    setattr(obj, key, old)
                for key, value in (
                    ("attempt", "old"),
                    ("attempt_generation", 1),
                    ("baseline_snapshot", None),
                    ("outcome", "hold"),
                ):
                    jit = story.jit
                    story.jit = jit.model_copy(update={key: value})
                    assert ports.implementation_binding(call, lease) is None
                    story.jit = jit
            result = ports.implementation_binding(call, lease)
            assert (result is not None) == (case == "valid")
    assert ports.transition_preparation(intent) is None


def _standalone(call, lease, policy):
    from aitm_core.jit import Baseline, Coverage, prepare_jit

    story = call.story
    story.kind = "story"
    story.graduation = NS(source_kind="draft", parent=None)
    story.relationships = NS(parent=None, children=())
    plan = NS(
        role="plan", canonical_digest="d" * 64, plan_generation=1, policy_digest=policy
    )
    story.accepted_documents = {"plan": plan}
    call.policy_digest = policy
    story.jit = prepare_jit(
        Coverage(
            baseline=Baseline(kind="source", snapshot=lease.source),
            plan_digest=plan.canonical_digest,
            plan_generation=plan.plan_generation,
            attempt=lease.attempt,
            attempt_generation=lease.generation,
            paths=("src",),
            complete=True,
        ),
        plan,
    )

"""Mount the real governed service and inspect exact recovery through C87."""

from dataclasses import replace
from hashlib import sha256
from json import dumps, loads

from typer.testing import CliRunner

from aitm_core.cli.app import build_cli
from aitm_core.cli.managed_catalog import PrReviewDetail
from aitm_core.cli.managed_lifecycle import dispatch_managed
from aitm_core.delivery.refresh import HostedCheckReceipt, RefreshedDeliveryApplication
from aitm_core.managed.governed_effects import OrderedEffectAuthority
from aitm_core.managed.lifecycle_runtime import (
    GovernedPrEffectInvocation,
    GovernedPrReadInvocation,
    GovernedPrRecoveryInvocation,
    ManagedLifecycleAccess,
    RetainedGovernedIntent,
    ScopedReviewEvidence,
)
from aitm_core.managed.operations import DestinationAdmission, SourceWriteGrant
from aitm_core.models.config import DeliveryTarget
from aitm_core.models.operations import ReadExpectation
from aitm_core.models.source_review import SourceReviewRecord
from aitm_core.providers.managed import (
    ChangeManagedReadiness,
    OrderedScope,
    PushManagedSource,
    RefreshManagedSource,
    RetargetManagedPullRequest,
)
from aitm_core.reviews.activation import _load
from aitm_core.reviews.source import read_capsule
from aitm_core.services import ServicePorts
from tests.integration.test_c88 import CHECK_PROOF, build_governed_boundary
from tests.unit.test_governed_effects import Host
from tests.unit.test_managed_lifecycle_cli import FixtureRuntime


def invoke(fixture, suffix, invocation_for, **expected):
    operation = f"core.managed.pr.{suffix}"
    scope = fixture.access
    authority = ManagedLifecycleAccess(
        fixture.managed.installation,
        scope.story,
        fixture.actor,
        operation,
        binding=scope.binding,
        generation=scope.generation,
        operation_id=expected.get("operation_id"),
    )
    runtime = FixtureRuntime({operation: invocation_for(authority)})
    args = {
        "story": scope.story,
        "session": fixture.actor,
        "binding": scope.binding,
        "generation": scope.generation,
        "pull_request": scope.pull_request,
        "incarnation": scope.incarnation,
        **expected,
    }
    flags = []
    for key, value in args.items():
        if key != "story":
            flags.extend(
                (
                    "--" + key.replace("_", "-"),
                    dumps(value) if isinstance(value, tuple) else str(value),
                )
            )
    run = CliRunner().invoke(
        build_cli(ports=ServicePorts(managed_lifecycle=runtime)),
        ["managed", f"pr-{suffix}", str(scope.story), *flags, "--json"],
    )
    reply = loads(run.output)
    assert reply["operation"] == operation
    assert reply["schema"] == "aitm.managed-operation-result/v1"
    return reply, runtime, args


def ordered_subject(tmp_path, monkeypatch, route):
    tmp_path.mkdir()
    b = build_governed_boundary(tmp_path, monkeypatch)
    current = b.service.current(b.actor, None)
    result = current.verification.candidate.source
    prior_tip = b.old_intent.review.reviewed.base
    old_tree = b.repo.commit_tree_oid(prior_tip)
    coords = current.expected.model_copy(
        update={"draft": route in {"ready", "retarget"}}
    )
    if route in {"push", "refresh"}:
        previous = result.model_copy(update={"commit": prior_tip, "tree": old_tree})
        coords = coords.model_copy(update={"source": previous})
    b.runtime.ci = (current.verification.hosted, "passed")
    scope = OrderedScope(
        provider=current.provider,
        capability_version=1,
        operation_id=f"c89:{route}",
        story=current.access.story,
        role=current.role,
        incarnation=current.access.incarnation,
        source=current.source,
        expected=coords,
        proof_refs=("request",),
    )
    grant = destination = None
    proof_refs = ()
    args = {"operation_id": scope.operation_id}
    if route == "ready":
        request = ChangeManagedReadiness(route="ready", scope=scope)
    elif route == "retarget":
        target = DeliveryTarget(
            repository=coords.target.repository, ref="refs/heads/epic/another"
        )
        path = ".aitm/fixture/retarget-authority.json"
        content = target.model_dump_json().encode()
        planning = b.planning
        planning.publish({**planning.files[planning.tip().tree], path: content})
        destination = DestinationAdmission(
            target,
            prior_tip,
            None,
            "authorized-retarget",
            reads=(ReadExpectation(path=path, digest=sha256(content).hexdigest()),),
        )
        proof_refs = (destination.proof_ref,)
        request = RetargetManagedPullRequest(
            scope=scope, destination=target, destination_base=prior_tip
        )
        args.update(destination=target.ref, destination_base=prior_tip)
    else:
        kind = PushManagedSource if route == "push" else RefreshManagedSource
        request = kind(scope=scope, result=result)
        args.update(head=result.commit, tree=result.tree)
        if route == "refresh":
            grant = SourceWriteGrant(
                "refresh",
                coords.source,
                result,
                current.source,
                coords.target_base,
                "authorized-refresh",
            )
            proof_refs = (grant.proof_ref,)

    def read(session, pin):
        live = b.service.current(session, pin)
        if live is None:
            return None
        return replace(
            live,
            expected=coords,
            capabilities=frozenset({(route, 1)}),
            source_role="working",
            source_write=grant,
            retarget=destination,
            proof_refs=(*live.proof_refs, *proof_refs),
        )

    host = Host()
    service = replace(
        b.service,
        current=read,
        open_effects=lambda authorize, observe: OrderedEffectAuthority(
            b.managed, authorize, lambda *_: host, authorize_reconcile=observe
        ),
    )
    suffix = "refresh-source" if route == "refresh" else route
    reply, _, _ = invoke(
        b, suffix, lambda a: GovernedPrEffectInvocation(a, service, request), **args
    )
    assert reply["result"]["local"] == "completed", reply
    assert reply["detail"]["status"] == "verified"
    assert len(host.sends) == 1
    assert host.sends[0].request.route == route


def test_installed_managed_pr_routes_keep_scope_and_exact_recovery(
    tmp_path, monkeypatch
):
    for route in ("push", "refresh", "ready", "retarget"):
        with monkeypatch.context() as case:
            ordered_subject(tmp_path / route, case, route)

    merge_path = tmp_path / "merged"
    merge_path.mkdir()
    finding = {"finding_id": "F-1", "required": True, "disposition": "resolved"}
    b = build_governed_boundary(merge_path, monkeypatch, findings=(finding,))
    queried = []

    def current(session, snapshot):
        live = b.service.current(session, snapshot)
        if live is None:
            return None
        return replace(
            live,
            capabilities=live.capabilities | {("observe", 1)},
            observe_fields=frozenset({"state", "ci", "review"}),
        )

    def host_read(scope, fields):
        queried.append((scope, fields))
        return {
            "state": "open",
            "ci": b.runtime.ci[1],
            "review": "approved",
            "foreign": "secret",
        }

    def structured(scope):
        view = _load(b.authority)
        recorded = view.evidence.reviews[b.activation.review_id]
        raw, _ = view.capsules[recorded.review_id]
        capsule = read_capsule(raw, recorded, story=scope.story)
        review = SourceReviewRecord.model_validate_json(capsule.record)
        assert review.generation == scope.generation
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

    service = replace(b.service, current=current, observe=host_read)

    def read_invocation(access):
        return GovernedPrReadInvocation(access, service, b.access, structured)

    observed, runtime, args = invoke(
        b,
        "observe",
        read_invocation,
        fields=("state", "ci", "review"),
    )
    assert observed["detail"]["state"] == "open"
    assert observed["detail"]["ci"] == "pending"
    assert observed["detail"]["review"] == "approved"
    assert observed["detail"]["independent_review"]["projection"] == "pending"
    assert observed["detail"]["independent_review"]["findings"] == [finding]
    assert "foreign" not in observed["detail"]
    direct = dispatch_managed(
        "core.managed.pr.observe", loads(dumps(args)), runtime=runtime
    )
    assert direct.detail.model_dump(mode="json") == observed["detail"]
    assert direct.result.local == "completed"
    before = len(queried)
    for bad, status in (
        ({"generation": args["generation"] + 1}, "refused"),
        ({"story": b.access.story + 1}, "refused"),
        ({"fields": ["unknown"]}, "integrity-error"),
    ):
        denied = dispatch_managed(
            "core.managed.pr.observe", args | bad, runtime=runtime
        )
        assert denied.local == status
    assert len(queried) == before
    assert dispatch_managed("core.managed.pr.observe", args).local == "unavailable"
    origin = runtime.invocations["core.managed.pr.observe"]
    wrong_review = replace(
        origin,
        review_evidence=lambda scope: replace(
            structured(scope), scope=replace(scope, pull_request="foreign")
        ),
    )
    refused = dispatch_managed(
        "core.managed.pr.observe",
        args,
        runtime=FixtureRuntime({"core.managed.pr.observe": wrong_review}),
    )
    assert refused.local == "refused" and refused.detail is None

    refreshed, _, _ = invoke(b, "refresh-target", read_invocation)
    assert refreshed["detail"]["status"] == "retained"
    comparison = b.runtime.refresh.result
    current_ci = b.candidate.scope.hosted
    new_ci = HostedCheckReceipt(
        candidate=current_ci, outcome="passed", proof_ref=CHECK_PROOF
    )
    updated = comparison.invalidated_admission.model_copy(
        update={"base": current_ci.base, "hosted_tested": current_ci.tested}
    )
    intent, request = b.approve(
        RefreshedDeliveryApplication(
            equivalence=comparison, admission=updated, ci=new_ci
        )
    )

    def merge_invocation(access):
        return GovernedPrEffectInvocation(access, service, request)

    merge_args = dict(
        operation_id=request.scope.operation_id,
        method="merge",
        head=intent.result.commit,
        tree=intent.result.tree,
    )
    denied, _, _ = invoke(b, "merge", merge_invocation, **merge_args)
    assert denied["result"]["local"] == "unavailable"
    assert b.host.sends == []

    b.runtime.ci = (current_ci, "passed")
    pending, _, _ = invoke(b, "merge", merge_invocation, **merge_args)
    assert pending["detail"]["status"] == "pending", pending
    assert pending["result"]["recovery"] == request.scope.operation_id
    assert len(b.host.sends) == 1

    def recover(access):
        published = b.managed.read(b.key)
        snapshot = b.planning.tip()
        raw = b.planning.read_blobs(snapshot.tree, (published.path,))[published.path]
        retained = RetainedGovernedIntent(
            published.governed.slot.intent,
            snapshot,
            ReadExpectation(path=published.path, digest=sha256(raw).hexdigest()),
        )
        return GovernedPrRecoveryInvocation(access, service, retained)

    delivered, runtime, recovery_args = invoke(
        b, "reconcile", recover, operation_id=request.scope.operation_id
    )
    assert delivered["result"]["publication"] == "verified", delivered
    assert delivered["detail"]["result"] == intent.result.model_dump(mode="json")
    assert b.repo.resolve_commit_ref(intent.target.ref) == intent.result.commit
    assert len(b.host.sends) == 1
    repeat = dispatch_managed(
        "core.managed.pr.reconcile", recovery_args, runtime=runtime
    )
    assert repeat.detail.model_dump(mode="json") == delivered["detail"]
    denied = dispatch_managed(
        "core.managed.pr.reconcile",
        recovery_args | {"operation_id": "another-original"},
        runtime=runtime,
    )
    assert denied.local == "refused"
    original = runtime.invocations["core.managed.pr.reconcile"]
    damaged = replace(
        original,
        original=replace(
            original.original,
            record=original.original.record.model_copy(update={"digest": "0" * 64}),
        ),
    )
    denied = dispatch_managed(
        "core.managed.pr.reconcile",
        recovery_args,
        runtime=FixtureRuntime({"core.managed.pr.reconcile": damaged}),
    )
    assert denied.local == "unavailable" and denied.detail is None
    assert len(b.host.sends) == 1

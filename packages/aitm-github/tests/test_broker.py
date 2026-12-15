"""Simulated broker preconditions never invoke GitHub."""

from dataclasses import replace

import pytest
from aitm_core.models.attempts import SourceSnapshot
from aitm_core.models.config import DeliveryTarget
from aitm_core.providers.githost import RemoteRef
from aitm_core.providers.managed import (
    ChangeManagedReadiness,
    ManagedOperation,
    ManagedPrCoordinates,
    ManagedRequest,
    MergeManagedPullRequest,
    OrderedScope,
    PushManagedSource,
    RefreshManagedSource,
    RetargetManagedPullRequest,
)
from aitm_core.store.refs import RefIdentity
from test_githost import provider
from test_host import scope

from aitm_github.host import Unavailable


def target(name):
    return DeliveryTarget(repository=scope().repository, ref="refs/heads/" + name)


def source(sha):
    return SourceSnapshot(commit=sha * 40, tree="c" * 40)


def ordered():
    return OrderedScope(
        provider="github",
        capability_version=1,
        operation_id="write",
        story=1,
        role="worker",
        incarnation="one",
        source=target("topic"),
        proof_refs=("proof",),
        expected=ManagedPrCoordinates(
            source=source("a"),
            target=target("main"),
            target_base="b" * 40,
            pull_request="4",
            draft=True,
        ),
    )


def test_ordered_proposals_require_broker_snapshot():
    from aitm_github.broker import Fixture, proposal

    s = ordered()
    operations = [
        PushManagedSource(scope=s, result=source("e")),
        RefreshManagedSource(scope=s, result=source("e")),
        ChangeManagedReadiness(scope=s, route="ready"),
        RetargetManagedPullRequest(
            scope=s, destination=target("next"), destination_base="f" * 40
        ),
    ]
    github, ex = provider()
    for op in operations:
        fixture = Fixture(scope(), "attempt", s, fast_forward=("a" * 40, "e" * 40))
        assert proposal(fixture, op).route == op.route
        assert github.qualify_ordered(op, "0" * 64) is None
        with pytest.raises(Unavailable):
            github.dispatch_ordered(None, None)
        for changed in [
            replace(fixture, held=True),
            replace(fixture, scope=s.model_copy(update={"incarnation": "other"})),
        ]:
            with pytest.raises(Unavailable):
                proposal(changed, op)
    assert ex.calls == []
    push = proposal(fixture, operations[0])
    assert push.arguments["force"] is False
    assert push.arguments["expected"] == "a" * 40
    assert push.arguments["refspec"] == "e" * 40 + ":refs/heads/topic"
    ready = s.model_copy(
        update={"expected": s.expected.model_copy(update={"draft": False})}
    )
    for method in ("merge", "squash", "rebase", "fast-forward"):
        with pytest.raises(Unavailable):
            proposal(
                replace(fixture, scope=ready),
                MergeManagedPullRequest(
                    scope=ready, method=method, claim="e" * 64, result=source("e")
                ),
            )


def managed(op):
    def ref(name):
        return RemoteRef(
            repository=scope().repository, ref=RefIdentity("refs/heads/" + name)
        )

    return ManagedRequest(
        operation=op,
        provider="github",
        capability_version=1,
        operation_id="write",
        story=1,
        role="worker",
        incarnation="one",
        source=ref("topic"),
        target=ref("main"),
        source_head="a" * 40,
        target_base="b" * 40,
        pull_request="4" if op == ManagedOperation.RETIRE else None,
    )


def test_draft_proposal_and_exact_retirement():
    from aitm_github.broker import Fixture, Removal, proposal, retired

    fixture = Fixture(scope(), "attempt", ordered())
    create = managed(ManagedOperation.PROVISION)
    request = managed(ManagedOperation.RETIRE)
    draft = proposal(fixture, create)
    assert draft.arguments["draft"] and draft.arguments["base"] == "main"
    assert draft.arguments["head"] == "topic"
    retirement = proposal(fixture, request)
    assert retirement.arguments["expected"] == "a" * 40
    assert not retired(retirement, absence_proof=None, closed=True)
    assert not retired(retirement, absence_proof="wrong", closed=True)
    proof = Removal(retirement.key, 42, "refs/heads/topic", "4", True)
    assert retired(retirement, absence_proof=proof, closed=True)
    assert not retired(
        retirement, absence_proof=replace(proof, absent=False), closed=True
    )
    for changed in (
        dict(held=True),
        dict(protected=True),
        dict(default_branch="topic"),
        dict(owned=False),
    ):
        with pytest.raises(Unavailable):
            proposal(replace(fixture, **changed), request)
    with pytest.raises(Unavailable):
        proposal(fixture, request.model_copy(update={"incarnation": "two"}))


def test_recover_observed_fixtures():
    from aitm_core.providers.githost import PublicationIntent
    from test_delivery import side

    from aitm_github.broker import Fixture, proposal, recover

    gh, ex = provider()
    s = ordered()
    f = Fixture(scope(), "attempt", s, fast_forward=("a" * 40, "e" * 40))
    create = managed(ManagedOperation.PROVISION)
    retire = managed(ManagedOperation.RETIRE)
    assert gh.perform_managed(create, None).status == "unsupported"
    assert (
        gh.publish(
            PublicationIntent(
                operation_id="one", target=create.target, candidate="a" * 40
            )
        ).status
        == "unsupported"
    )
    assert gh.observe_ordered(None, None, None) is None
    row = dict(
        user={"id": 7},
        id=42,
        number=4,
        state="open",
        merged=False,
        draft=True,
        head=side("topic", "a" * 40),
        base=side("main", "b" * 40),
        body=proposal(f, create).arguments["body"],
    )
    f = replace(f, pull_id=42, creation_marker=row["body"])
    heads = ["refs/heads/topic"]

    def handler(m, p, d):
        if "matching-refs" in p:
            return [
                {"ref": v, "object": {"type": "commit", "sha": row["head"]["sha"]}}
                for v in heads
            ]
        if "pulls?" in p:
            return [row]
        return row

    ex.handler = handler
    assert recover(gh.host, f, create).status == "verified"
    row["body"] = "wrong"
    assert recover(gh.host, f, create).status == "hold"
    row["body"] = proposal(f, create).arguments["body"]
    push = PushManagedSource(scope=s, result=source("e"))
    assert recover(gh.host, f, push).status == "hold"
    row["head"]["sha"] = "e" * 40
    assert recover(gh.host, f, push).status == "verified"
    row["head"]["sha"] = "a" * 40
    row["draft"] = False
    assert (
        recover(gh.host, f, ChangeManagedReadiness(scope=s, route="ready")).status
        == "verified"
    )
    row["draft"] = True
    row["base"] = side("next", "f" * 40)
    assert (
        recover(
            gh.host,
            f,
            RetargetManagedPullRequest(
                scope=s, destination=target("next"), destination_base="f" * 40
            ),
        ).status
        == "verified"
    )
    row["base"] = side("main", "b" * 40)
    row["state"] = "closed"
    assert recover(gh.host, f, retire).status == "hold"
    heads.clear()
    assert recover(gh.host, f, retire).status == "verified"
    row["merged"] = True
    assert recover(gh.host, f, retire).status == "hold"
    for bad in [
        replace(f, protected=True),
        replace(f, default_branch="topic"),
        replace(f, fast_forward=None),
        replace(f, host=replace(scope(), repository="other/aitm-m2-524-test")),
    ]:
        with pytest.raises(Unavailable):
            proposal(bad, push)
    with pytest.raises((Unavailable, ValueError)):
        proposal(f, ChangeManagedReadiness(scope=s, route="redraft"))
    with pytest.raises((Unavailable, ValueError)):
        proposal(
            f,
            RetargetManagedPullRequest(
                scope=s, destination=target("topic"), destination_base="f" * 40
            ),
        )

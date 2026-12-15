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

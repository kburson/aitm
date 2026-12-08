"""C82 accepts only an explicit positively observed target for an existing story."""

from dataclasses import replace
from unittest.mock import Mock

import pytest

from aitm_core.events import EMPTY_LOG_DIGEST, core_reducers, fold
from aitm_core.models.common import LocalOutcome, RefObservation
from aitm_core.models.config import DeliveryTarget
from aitm_core.models.events import EventActor, EventEnvelope
from aitm_core.models.operations import OperationOwner, story_event_path
from aitm_core.providers.githost import FetchResult, RemoteRef
from aitm_core.store.refs import RefIdentity
from tests.support.pickup import no_processes as no_processes
from tests.unit.test_c20_workflow import boundary as boundary

STORY = 235
PATH = story_event_path(STORY)
NOW = "2026-12-08T15:00:00+00:00"
OWNER = OperationOwner(actor=EventActor(kind="tool", harness="target-test"))
TARGET = DeliveryTarget(repository="fixture-code", ref="refs/heads/trunk")
SOURCE = DeliveryTarget(repository=TARGET.repository, ref="refs/heads/work-235")
TIP = "a" * 40


def graduation(target=None):
    data = {
        "kind": "story",
        "source_kind": "draft",
        "source_id": "prior-issue",
        "source_digest": "b" * 64,
        "issue": "local:235",
        "initial_state": {
            "workflow_id": "project",
            "revision": "c" * 64,
            "state_id": "plan",
            "label": "Plan",
        },
    }
    if target is not None:
        data["delivery_target"] = target.model_dump()
    return (
        EventEnvelope(
            v=1,
            id="prior-graduation",
            ts=NOW,
            type="core.story.graduated",
            story=STORY,
            actor=OWNER.actor,
            operation_id="prior-graduation",
            sequence=1,
            prior_log_digest=EMPTY_LOG_DIGEST,
            data=data,
        )
        .model_dump_json(exclude_none=True)
        .encode()
        + b"\n"
    )


def observation(target=TARGET, *, commit=TIP):
    ref = RemoteRef(repository=target.repository, ref=RefIdentity(target.ref))
    return FetchResult(
        target=ref,
        status="observed",
        observation=RefObservation(
            ref=target.ref, remote=target.repository, observed_commit=commit
        ),
        evidence=("fixture:exact-target",),
    )


def request():
    from aitm_core.managed.targets import TargetBackfillRequest

    return TargetBackfillRequest(
        story=STORY,
        operation_id="provide-target",
        owner=OWNER,
        at=NOW,
        source=SOURCE,
        target=TARGET,
    )


def seed(boundary, target=None):
    repo = boundary.sender.installation.repository
    before = repo.observe_shared()[1]
    new = repo.create_commit(before, {PATH: graduation(target)}, "prior-graduation")
    repo.shared = new
    repo.observe_shared()
    return repo


def run(
    installation, candidate, *, observed=None, authorized=True, source_observed=None
):
    from aitm_core.managed.targets import backfill_target

    return backfill_target(
        installation,
        candidate,
        authorize=Mock(return_value=authorized),
        observe=Mock(
            side_effect=lambda ref: (
                observed if ref == candidate.target else source_observed
            )
        ),
    )


@pytest.mark.parametrize(
    "defect",
    ["unauthorized", "absent", "foreign", "foreign-readback", "self", "redeclared"],
)
def test_no_backfill_is_published_for_unqualified_targets(
    boundary, no_processes, defect
):
    prior = TARGET if defect == "redeclared" else None
    repo = seed(boundary, prior)
    candidate = request()
    if defect == "self":
        candidate = replace(candidate, target=SOURCE)
    if defect == "redeclared":
        candidate = replace(
            candidate, target=TARGET.model_copy(update={"ref": "refs/heads/other"})
        )
    seen = (
        observation(TARGET.model_copy(update={"ref": "refs/heads/sibling"}))
        if defect == "foreign"
        else observation(commit=None if defect == "absent" else TIP)
    )
    if defect == "foreign-readback":
        seen = seen.model_copy(
            update={
                "observation": seen.observation.model_copy(
                    update={"ref": "refs/heads/sibling"}
                )
            }
        )
    before = repo.shared.revision
    result = run(
        boundary.sender.installation,
        candidate,
        observed=seen,
        authorized=defect != "unauthorized",
    )
    assert result is not None and result.local in {
        LocalOutcome.REFUSED,
        LocalOutcome.UNAVAILABLE,
    }
    assert before == repo.shared.revision


@pytest.mark.parametrize(
    "scenario",
    [
        "child",
        "wrong-issuance",
        "unreserved",
        "reserved-absent",
        "reserved-foreign",
        "sent",
        "idempotency-only",
        "settled",
    ],
)
def test_branch_backfill_requires_current_owner_and_pinned_scope(
    boundary, no_processes, scenario
):
    from json import dumps, loads

    from aitm_core.decomposition import prepare_decomposition, prepare_plan_entry
    from aitm_core.graduation import GraduatedRecord, graduation_path
    from aitm_core.managed.claims import EffectProof
    from aitm_core.managed.incarnations import (
        Custody,
        Incarnation,
        ManagedAuthority,
        ResourceKey,
    )
    from aitm_core.models.common import PublicationOutcome
    from aitm_core.providers.backlog import GraduationIntent, IssueRef
    from aitm_core.services import backend, preflight_policy
    from tests.integration.test_c29 import append, epic_fixture
    from tests.unit.test_c72 import ENTRIES

    installation = boundary.sender.installation
    repo = installation.repository
    policy = preflight_policy(installation).policy.source.digest
    branch = DeliveryTarget(repository=TARGET.repository, ref="refs/heads/integration")
    files, _, _ = epic_fixture(
        policy,
        entries=ENTRIES,
        aggregation={"integration_owner": "first", "upstream": TARGET.model_dump()},
    )
    owner_path = story_event_path(17)
    owner_log = loads(files[owner_path])
    if scenario in {"child", "wrong-issuance"}:
        owner_log["data"]["delivery_target"] = TARGET.model_dump()
    else:
        owner_log["data"].pop("delivery_target", None)
    files[owner_path] = dumps(owner_log).encode() + b"\n"
    subject_path = story_event_path(18)
    subject_log = loads(files[subject_path])
    subject_log["data"].pop("delivery_target", None)
    subject_log["data"].update(
        source_kind="draft", source_id="older-issue", parent=None
    )

    unlinked = {"parent": None, "children": [], "blocked_by": [], "blocking": []}
    files[subject_path] = append(
        dumps(subject_log).encode() + b"\n",
        "core.link.changed",
        {"before": unlinked, "after": unlinked | {"parent": 16}},
    )
    repo.shared = repo.create_commit(repo.shared, files, "aggregate-fixture")
    repo.observe_shared()
    parent_log = fold(
        files[story_event_path(16)].splitlines(keepends=True), core_reducers()
    )
    parent = parent_log.domains["lifecycle"]
    plan = parent.accepted_documents["plan"]
    store = backend(repo, installation.store)
    frozen = prepare_decomposition(
        store, repo.shared, 16, plan.canonical_digest, policy
    )
    issuance = {}
    for number, key in ((17, "first"), (18, "second")):
        entry = prepare_plan_entry(frozen, key)
        issued = GraduatedRecord(
            intent=GraduationIntent(
                operation_id=f"issued-{number}",
                issuer=installation.issuer,
                shared=False,
                source=entry,
                parent=16,
                delivery_target=TARGET if number == 17 else branch,
            ),
            issue=IssueRef(
                issuer=installation.issuer,
                number=99 if scenario == "wrong-issuance" and number == 17 else number,
            ),
            operation=f"issued-{number}",
            workflow_digest=policy,
        )
        issuance[graduation_path(entry)] = issued.model_dump_json().encode()
    repo.shared = repo.create_commit(repo.shared, issuance, "issued-fixture")
    repo.observe_shared()
    authority = ManagedAuthority(installation, lambda *_: True)
    key = ResourceKey(story=17, repository=TARGET.repository, role="working")
    custody = Custody(kind="provisioning", principal="service", generation=1)
    owner_request = replace(request(), story=17, source=branch)
    if scenario == "unreserved":
        before = repo.shared
        result = run(installation, owner_request, observed=observation())
        assert result.local == LocalOutcome.UNAVAILABLE and repo.shared == before
        return
    authority.reserve(
        Incarnation(
            key=key,
            operation="reserve-parent",
            identity="live-generation",
            source=branch,
            source_head=TIP,
            target=TARGET,
            target_base=TIP,
        ),
        custody,
    )
    if scenario.startswith("reserved-"):
        before = repo.shared
        branch_tip = None if scenario == "reserved-absent" else TIP
        result = run(
            installation,
            owner_request,
            observed=observation(),
            source_observed=observation(branch, commit=branch_tip),
        )
        if scenario == "reserved-foreign":
            assert result.local == LocalOutcome.UNAVAILABLE and repo.shared == before
        else:
            assert result.local == LocalOutcome.COMPLETED, result
            assert authority.read(key).branch is None
            owner_stream = repo.read_blobs(repo.shared.tree, (owner_path,))[owner_path]
            owner_state = fold(owner_stream.splitlines(keepends=True), core_reducers())
            assert owner_state.domains["lifecycle"].target_backfill.source_absence
        return
    authority.prepare(key, custody, "branch")
    authority.dispatch(key, custody, "branch", lambda *_: None)
    sent = authority.read(key).branch
    if scenario in {"sent", "idempotency-only"}:
        if scenario == "idempotency-only":
            authority.reconcile(
                key,
                custody,
                "branch",
                EffectProof(
                    claim=sent.identity,
                    dispatch=sent.dispatch,
                    kind="provider-idempotency",
                    evidence="fixture:idempotency",
                ),
                lambda *_: True,
            )
        before = repo.shared
        result = run(
            installation,
            owner_request,
            observed=observation(),
            source_observed=observation(branch, commit=None),
        )
        assert result.local == LocalOutcome.UNAVAILABLE and repo.shared == before
        return
    authority.reconcile(
        key,
        custody,
        "branch",
        EffectProof(
            claim=sent.identity,
            dispatch=sent.dispatch,
            kind="adopted",
            evidence="fixture:branch-qualified",
            result=branch.ref,
            receipt_digest="e" * 64,
        ),
        lambda *_: True,
    )
    managed = authority.read(key)
    if scenario == "settled":
        result = run(installation, owner_request, observed=observation())
        assert result.local == LocalOutcome.COMPLETED, result
        operation = boundary.transactions[-1][2]
        assert managed.path in {read.path for read in operation.change.read_set}
        return
    candidate = replace(
        request(),
        story=18,
        source=SOURCE.model_copy(update={"ref": "refs/heads/child"}),
        target=branch,
        target_incarnation="old-generation",
    )
    parent_path = story_event_path(16)
    parent_raw = repo.read_blobs(repo.shared.tree, (parent_path,))[parent_path]
    reciprocal = {
        "parent": None,
        "children": [17, 18],
        "blocked_by": [],
        "blocking": [],
    }
    mismatched = reciprocal | {"children": [17]}
    broken = append(
        parent_raw, "core.link.changed", {"before": reciprocal, "after": mismatched}
    )
    repo.shared = repo.create_commit(
        repo.shared, {parent_path: broken}, "parent-removed-child"
    )
    result = run(
        installation,
        replace(candidate, target_incarnation="live-generation"),
        observed=observation(branch),
    )
    assert result.local == LocalOutcome.REFUSED and "reciprocal" in result.evidence[0]
    fixed = append(
        broken, "core.link.changed", {"before": mismatched, "after": reciprocal}
    )
    repo.shared = repo.create_commit(
        repo.shared, {parent_path: fixed}, "parent-restored-child"
    )

    before = repo.shared
    refused = run(installation, candidate, observed=observation(branch))
    assert refused.local == LocalOutcome.UNAVAILABLE
    assert repo.shared == before

    result = run(
        installation,
        replace(candidate, target_incarnation="live-generation"),
        observed=observation(branch),
    )
    if scenario == "wrong-issuance":
        assert result.local == LocalOutcome.UNAVAILABLE
        assert "issuance" in result.evidence[0]
        return
    assert (result.local, result.publication) == (
        LocalOutcome.COMPLETED,
        PublicationOutcome.VERIFIED,
    ), result
    operation = boundary.transactions[-1][2]
    next_path = managed.model_copy(update={"revision": managed.revision + 1}).path
    pins = {item.path: item.digest for item in operation.change.read_set}
    assert pins[managed.path] is not None
    assert pins[parent_path] is not None
    assert pins[plan.path] is not None
    assert pins[parent.accepted_documents["design"].path] is not None
    assert pins[graduation_path(prepare_plan_entry(frozen, "first"))] is not None
    assert next_path in pins and pins[next_path] is None


def test_unreconciled_prior_claim_leaves_backfill_pending(boundary, no_processes):
    from aitm_core.managed.incarnations import (
        Custody,
        Incarnation,
        ManagedAuthority,
        ResourceKey,
    )

    repo = seed(boundary)
    installation = boundary.sender.installation
    authority = ManagedAuthority(installation, lambda *_: True)
    key = ResourceKey(story=STORY, repository=TARGET.repository, role="working")
    custody = Custody(kind="provisioning", principal="service", generation=1)
    authority.reserve(
        Incarnation(
            key=key,
            operation="old-resource",
            identity="old-generation",
            source=SOURCE,
            source_head=TIP,
            target=TARGET,
            target_base=TIP,
        ),
        custody,
    )
    authority.prepare(key, custody, "branch")
    authority.dispatch(key, custody, "branch", lambda *_: None)
    before = repo.shared
    result = run(installation, request(), observed=observation())
    assert result.local == LocalOutcome.UNAVAILABLE
    assert "reconciliation" in result.evidence[0]
    assert repo.shared == before

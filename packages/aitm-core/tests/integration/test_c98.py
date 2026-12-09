"""Replay the pinned pre-cutover story history in an independent fixture clone."""

from dataclasses import replace
from hashlib import sha256

import rfc8785

from aitm_core.config import resolve_policy
from aitm_core.delivery.proofs import (
    DeliveryReview,
    RevisionMapping,
    VerifiedDeliveryProof,
)
from aitm_core.delivery.record import _verified_fact, delivery_proof_path
from aitm_core.documents import canonicalize
from aitm_core.machine.cutover import (
    CutoverRequest,
    ObservedResource,
    reconcile_workflow_revision,
)
from aitm_core.machine.guards import ImplementationBinding
from aitm_core.machine.obligations import HOSTED_DELIVERY
from aitm_core.machine.profile import load_profile
from aitm_core.managed.claims import Custody, EffectClaim, EffectProof
from aitm_core.managed.incarnations import Incarnation, IncarnationRecord, ResourceKey
from aitm_core.models.attempts import ExecutionCandidate, SourceSnapshot
from aitm_core.models.common import RefObservation, RefreshResult
from aitm_core.models.config import DeliveryTarget
from aitm_core.models.documents import DocumentSchema
from aitm_core.models.evidence import CandidateAdmissionEvidence, GuardEvaluated
from aitm_core.models.lifecycle import WorkflowObservation
from aitm_core.models.operations import story_event_path
from aitm_core.models.source_review import CodeReviewSource
from aitm_core.store.objects import Repository
from tests.integration.test_c47 import commit, git
from tests.support.c07 import DEFAULT, PLANNING, WORKFLOW, installation, settings_at

TARGET = DeliveryTarget(repository="fixture/repository", ref="refs/heads/trunk")
SOURCE = SourceSnapshot(commit="1" * 40, tree="2" * 40)
STAMP = "2026-01-02T12:24:20.123456789Z"


def workflow(states, *, design, dev):
    settings = f'''schema = "aitm.workflow/v1"
id = "fixture"
contract = "core.hosted-delivery/v1"

[lifecycle]
terminal = "done"
non_delivery = "done"
reopen_design = "{design}"
reopen_plan = "plan"

[recovery]
design_rework = "{design}"
implementation_rework = "{dev}"
trip = "refine"
scope_pivot = "refine"
'''
    settings += "".join(
        f'\n[[states]]\nid = "{state}"\nlabel = "{state.title()}"\n' for state in states
    )
    return settings.encode()


def stream(story, state, old_digest, *additional):
    initial = "plan" if state == "done" else state
    events = [
        (
            "core.story.graduated",
            {
                "kind": "story",
                "source_kind": "draft",
                "source_id": f"fixture-{story}",
                "source_digest": "0" * 64,
                "issue": f"https://example.invalid/issues/{story}",
                "initial_state": {
                    "workflow_id": "fixture",
                    "revision": old_digest,
                    "state_id": initial,
                    "label": initial.title(),
                    "terminal": False,
                },
                "delivery_target": TARGET.model_dump(mode="json"),
            },
        )
    ]
    if state == "done":
        source = events[0][1]["initial_state"]
        events.append(
            (
                "core.state.changed",
                {
                    "from": source,
                    "to": {
                        **source,
                        "state_id": "done",
                        "label": "Done",
                        "terminal": True,
                    },
                    "edge": {
                        "id": "discarded-fixture",
                        "workflow_id": "fixture",
                        "revision": old_digest,
                        "source": "plan",
                        "target": "done",
                        "kind": "terminal",
                    },
                    "mode": "advisory",
                    "disposition": "abandoned",
                },
            )
        )
    if state in {"develop", "test", "review"}:
        events.append(
            (
                "core.attempt.started",
                {
                    "attempt": f"attempt-{story}",
                    "generation": 1,
                    "plan_generation": 1,
                    "source": SOURCE.model_dump(mode="json"),
                    "binding": f"binding-{story}",
                    "allowance_millis": 60_000,
                },
            )
        )
        events.append(
            (
                "core.attempt.clock.changed",
                {
                    "attempt": f"attempt-{story}",
                    "generation": 1,
                    "cause_event_id": f"fixture:{story}:2",
                    "from": None,
                    "to": "active",
                    "observed_at": STAMP,
                    "used_millis": 0,
                },
            )
        )
    events.extend(additional)
    wire = bytearray()
    for index, (name, data) in enumerate(events, 1):
        wire.extend(
            rfc8785.dumps(
                {
                    "v": 1,
                    "id": f"fixture:{story}:{index}",
                    "ts": STAMP,
                    "type": name,
                    "story": story,
                    "actor": {"kind": "agent", "harness": "fixture"},
                    "operation_id": f"fixture:{story}",
                    "sequence": index,
                    "prior_log_digest": sha256(wire).hexdigest(),
                    "data": data,
                }
            )
            + b"\n"
        )
    return bytes(wire)


def verified_merge(story, policy_digest):
    base = "3" * 40
    merged = SourceSnapshot(commit="4" * 40, tree=SOURCE.tree)
    reviewed = CodeReviewSource(
        kind="code",
        repository=TARGET.repository,
        scope=TARGET.ref,
        base=base,
        head=SOURCE.commit,
        tree=SOURCE.tree,
        input_manifest="5" * 64,
    )
    review = DeliveryReview(
        story=story,
        attempt=f"attempt-{story}",
        generation=1,
        review_id="review-fixture",
        activation_event="open-fixture",
        capsule_digest="6" * 64,
        policy_digest=policy_digest,
        activation_capture="7" * 64,
        reviewed=reviewed,
        proof_refs=("review-proof",),
    )
    return VerifiedDeliveryProof(
        review=review,
        target=TARGET,
        authority="ordinary-git",
        method="merge",
        previous_target=base,
        merge_base=base,
        result=merged,
        ordered_parents=(base, SOURCE.commit),
        mapping=(RevisionMapping(source=SOURCE, result=merged),),
        proof_refs=("exact-fixture-merge",),
    )


def settled_resource(policy_digest):
    custody = Custody(
        kind="session", principal="fixture-owner", generation=1, attempt="attempt-8"
    )
    instance = Incarnation(
        key=ResourceKey(story=8, repository=TARGET.repository, role="story"),
        operation="fixture-resource",
        identity="incarnation-8",
        source=DeliveryTarget(repository=TARGET.repository, ref="refs/heads/story-8"),
        target=TARGET,
        source_head=SOURCE.commit,
        target_base="3" * 40,
    )
    claims = {}
    for effect, result in (("branch", instance.source.ref), ("draft", "fixture-pr-8")):
        identity = instance.claim_identity(effect)
        sent = EffectClaim(
            identity=identity, effect=effect, policy=policy_digest
        ).mark_sent(effect, custody)
        claims[effect] = sent.reconcile(
            EffectProof(
                claim=identity,
                dispatch=effect,
                kind="adopted",
                evidence="fixture-provider",
                result=result,
                receipt_digest="e" * 64,
            )
        )
    return IncarnationRecord(incarnation=instance, custody=custody, **claims)


def test_workflow_cutover_from_a_second_clone(tmp_path):
    writer = tmp_path / "writer"
    writer.mkdir()
    git(writer, "init", "-b", "records")
    (writer / "README.md").write_text("# Planning fixture\n")
    genesis = commit(writer, "Create the fixture planning root")
    git(writer, "switch", "--orphan", "trunk")
    settings = settings_at(genesis).encode()
    (writer / ".aitm.toml").write_bytes(settings)
    workflow_path = writer / WORKFLOW
    workflow_path.parent.mkdir(parents=True)
    workflow_path.write_bytes(
        workflow(
            (
                "backlog",
                "refine",
                "ready-for-plan",
                "plan",
                "develop",
                "test",
                "review",
                "done",
            ),
            design="refine",
            dev="develop",
        )
    )
    old_digest = sha256(workflow_path.read_bytes()).hexdigest()
    old_code = commit(writer, "Admit the original workflow")
    workflow_path.write_bytes(
        workflow(
            (
                "backlog",
                "design",
                "refine",
                "ready-for-plan",
                "plan",
                "dev",
                "review",
                "done",
            ),
            design="design",
            dev="dev",
        )
    )
    new_code = commit(writer, "Admit the revised workflow")
    policy_digest = sha256(settings).hexdigest()
    git(writer, "switch", "records")
    cases = {
        1: "backlog",
        2: "plan",
        3: "test",
        4: "done",
        5: "unknown",
        6: "plan",
        7: "review",
        8: "review",
    }
    input_streams = {}
    design = (
        b'---\n{"schema":"aitm.doc/v1","role":"design","story":6}\n---\nExact design.\n'
    )
    design_path = ".aitm/stories/000/6/design/current.md"
    identity = canonicalize(design, DocumentSchema())
    acceptance = {
        "role": "design",
        "path": design_path,
        "canonical_version": identity.schema_version,
        "canonical_digest": identity.canonical_sha256,
        "raw_digest": identity.raw_sha256,
        "review_refs": ["exact-doc-review"],
        "levels": ["xpr"],
        "policy_digest": policy_digest,
        "source_planning_sha": "8" * 40,
        "plan_generation": 1,
    }
    plan_path = ".aitm/stories/000/6/plan/current.md"
    plan = design.replace(b'"design"', b'"plan"')
    plan_identity = canonicalize(plan, DocumentSchema())
    plan_fact = acceptance | {
        "role": "plan",
        "path": plan_path,
        "canonical_digest": plan_identity.canonical_sha256,
        "raw_digest": plan_identity.raw_sha256,
        "levels": ["sar"],
    }
    proof = verified_merge(7, policy_digest)
    proof_path = delivery_proof_path(7, proof.digest)
    additional = {
        6: (
            ("core.doc.accepted", acceptance),
            ("core.doc.accepted", plan_fact),
            (
                "core.estimate.set",
                {
                    "phase": "plan",
                    "agent_hours": 2.5,
                    "size": "S",
                    "priority": "P1",
                },
            ),
        ),
        7: (("core.delivery.verified", _verified_fact(proof).model_dump(mode="json")),),
    }
    for story, state in cases.items():
        path = story_event_path(story)
        input_streams[path] = stream(
            story, state, old_digest, *additional.get(story, ())
        )
    input_streams[proof_path] = proof.content
    input_streams[design_path] = design
    input_streams[plan_path] = plan
    resource = settled_resource(policy_digest)
    input_streams[resource.path] = rfc8785.dumps(resource.model_dump(mode="json"))
    for path, data in input_streams.items():
        file = writer / path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_bytes(data)
    tip = commit(writer, "Retain the original workflow history")
    clone = tmp_path / "clone"
    git(tmp_path, "clone", "--no-local", "-b", "records", str(writer), str(clone))
    git(clone, "branch", "trunk", "origin/trunk")
    repository = Repository(clone, PLANNING)
    snapshot = repository.read_tree(tip)
    blobs = repository.read_blobs(snapshot.tree, tuple(input_streams))
    assert blobs == input_streams
    installed = installation(repository, genesis)
    source, current = (
        load_profile(
            resolve_policy(
                installed,
                RefreshResult(
                    local=RefObservation(
                        ref=DEFAULT,
                        observed_commit=code,
                    )
                ),
            )
        )
        for code in (old_code, new_code)
    )
    assert source.source.digest == old_digest
    assert (source.source.revision, current.source.revision) == (old_code, new_code)
    request = CutoverRequest(snapshot, 1, source, current, policy_digest, blobs)
    backlog = reconcile_workflow_revision(request)
    assert backlog.state.state_id == "backlog"
    assert backlog.next_state.state_id == "design"
    assert backlog == reconcile_workflow_revision(request)

    early = reconcile_workflow_revision(replace(request, story=2))
    assert early.status == "recovery"
    assert early.state.state_id == "design"

    binding = ImplementationBinding(
        snapshot, 3, "binding-3", 1, "refs/heads/story-3", SOURCE, TARGET, "attempt-3"
    )
    active = reconcile_workflow_revision(replace(request, story=3, binding=binding))
    assert active.state.state_id == "dev"
    assert active.verification_required
    assert active.attempt.clock_mode == "active"
    assert (
        active.history_digest == sha256(input_streams[story_event_path(3)]).hexdigest()
    )

    held = reconcile_workflow_revision(replace(request, story=3))
    assert held.status == "held"
    pending = reconcile_workflow_revision(
        replace(
            request, story=3, binding=binding, pending_host_effects=("original-send",)
        )
    )
    assert pending.status == "held"
    assert pending.reason == "pending-host-effects"

    terminal = reconcile_workflow_revision(replace(request, story=4))
    assert terminal.state.terminal
    assert terminal.state.revision == old_digest
    assert terminal.retained_disposition == "abandoned"
    assert reconcile_workflow_revision(replace(request, story=5)).status == "held"
    current_design = reconcile_workflow_revision(replace(request, story=6))
    assert current_design.state.state_id == "plan"
    assert current_design.recheck_at_pickup
    assert current_design.plan_digest == plan_identity.canonical_sha256
    assert len(current_design.estimate_digests["plan"]) == 64
    stale_design = reconcile_workflow_revision(
        replace(request, story=6, policy_digest="9" * 64)
    )
    assert stale_design.state.state_id == "design"
    assert stale_design.plan_digest == current_design.plan_digest
    assert stale_design.estimate_digests == current_design.estimate_digests
    merged = reconcile_workflow_revision(replace(request, story=7))
    assert merged.status == "closeout"
    assert merged.state.state_id == "review"
    assert merged.verified_delivery == proof
    assert merged.attempt.started.attempt == "attempt-7"
    assert (
        reconcile_workflow_revision(
            replace(request, story=7, blobs={**blobs, proof_path: b"changed"})
        ).status
        == "held"
    )
    binding8 = replace(
        binding,
        story=8,
        identity="binding-8",
        attempt="attempt-8",
        branch=resource.incarnation.source.ref,
    )
    review_request = replace(request, story=8, binding=binding8)
    unmerged = reconcile_workflow_revision(review_request)
    assert unmerged.status == "recovery"
    assert unmerged.state.state_id == "dev"
    assert unmerged.verification_required

    observed = ObservedResource(resource.incarnation, "fixture-owner", "fixture-pr-8")
    resource_request = replace(
        review_request, resource=resource, resource_observation=observed
    )
    assert (
        reconcile_workflow_revision(
            replace(
                resource_request,
                resource_observation=replace(observed, owner="different-owner"),
            )
        ).reason
        == "managed-resource-reconciliation"
    )
    admitted = CandidateAdmissionEvidence(
        attempt="attempt-8",
        generation=1,
        candidate=ExecutionCandidate(source=SOURCE),
        execution_id="fixture-execution",
        execution_proof="fixture-exact-execution",
        pull_request=8,
        repository=TARGET.repository,
        target=TARGET.ref,
        base=resource.incarnation.target_base,
        hosted_tested=SOURCE,
    )
    admission = GuardEvaluated(
        operation="fixture-entry",
        read_set_digest="d" * 64,
        policy_digest=policy_digest,
        workflow=WorkflowObservation(
            workflow_id=current.id,
            revision=current.source.digest,
            state_id="review",
            label="Review",
        ),
        slot="onEnter",
        guard=HOSTED_DELIVERY.candidate_guard,
        guard_version="1",
        ok=True,
        code="verified-fixture-entry",
        mode="enforce",
        candidate_admission=admitted,
    )
    review = reconcile_workflow_revision(
        replace(resource_request, review_guard=admission, current_candidate=SOURCE)
    )
    assert review.status == "mapped"
    assert review.state.state_id == "review"
    assert review.resource_eligible_at_pickup == "incarnation-8"
    assert (
        reconcile_workflow_revision(
            replace(request, story=6, state_mappings=(("plan", "done"),))
        ).status
        == "held"
    )
    assert repository.read_blobs(snapshot.tree, tuple(input_streams)) == input_streams
    assert git(clone, "rev-parse", PLANNING) == tip

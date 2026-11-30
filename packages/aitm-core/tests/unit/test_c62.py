"""Exercise exact accepted aggregate scope and delivery evidence without effects."""

from dataclasses import replace
from hashlib import sha256
from json import dumps

import pytest

from aitm_core.aggregation import aggregate_children, delivery_evidence_paths
from aitm_core.delivery.proofs import (
    DeliveryReview,
    RevisionMapping,
    VerifiedDeliveryProof,
)
from aitm_core.delivery.record import _verified_fact, delivery_proof_path
from aitm_core.documents import canonicalize
from aitm_core.machine.guards import GuardCall
from aitm_core.machine.profile import WorkflowEdge
from aitm_core.models.attempts import SourceSnapshot
from aitm_core.models.config import DeliveryTarget
from aitm_core.models.decomposition import PlanEntry
from aitm_core.models.documents import DocumentSchema
from aitm_core.models.lifecycle import (
    DocumentAcceptance,
    Graduation,
    LifecycleState,
    Relationships,
    WorkflowObservation,
)
from aitm_core.models.operations import story_event_path
from aitm_core.models.source_review import CodeReviewSource
from aitm_core.store.backend import Snapshot
from tests.unit.test_c15 import OWNER
from tests.unit.test_c71_split import append_events
from tests.unit.test_c72 import ENTRIES, POLICY

EPIC = 16
FIRST = 17
SECOND = 18
PLAN = ".aitm/stories/000/16/plan/current.md"
WORKFLOW = WorkflowObservation(
    workflow_id="project", revision="c" * 64, state_id="review", label="Check"
)
TERMINAL = WORKFLOW.model_copy(
    update={"state_id": "closed", "label": "Close", "terminal": True}
)
UPSTREAM = DeliveryTarget(repository="fixture", ref="refs/heads/trunk")
RESOLUTION = {
    "story": FIRST,
    "disposition": "abandoned",
    "reason": "The reviewed plan removes this obsolete requirement.",
    "resolved_dependents": ["second"],
}


def proof():
    source = SourceSnapshot(commit="1" * 40, tree="2" * 40)
    return VerifiedDeliveryProof(
        review=DeliveryReview(
            story=SECOND,
            attempt="attempt-18",
            generation=1,
            review_id="approved",
            activation_event="activated",
            capsule_digest="4" * 64,
            policy_digest=POLICY,
            activation_capture="5" * 64,
            reviewed=CodeReviewSource(
                kind="code",
                repository=UPSTREAM.repository,
                scope=UPSTREAM.ref,
                base="3" * 40,
                head=source.commit,
                tree=source.tree,
                input_manifest="5" * 64,
            ),
            proof_refs=("verified:ci",),
        ),
        target=UPSTREAM,
        authority="ordinary-git",
        method="fast-forward",
        previous_target="3" * 40,
        merge_base="3" * 40,
        result=source,
        mapping=(RevisionMapping(source=source, result=source),),
        proof_refs=("verified:git",),
    )


def child_history(
    number, key, disposition, *, delivery=None, stale=False, successor=None
):
    identity = Graduation(
        kind="story",
        source_kind="plan-entry",
        source_id=f"{EPIC}:{key}",
        source_digest="f" * 64
        if stale
        else PlanEntry.model_validate_json(dumps(ENTRIES[key])).digest,
        issue=f"fixture-{number}",
        parent=EPIC,
        initial_state=WORKFLOW,
        delivery_target=UPSTREAM,
    )
    raw = append_events(
        b"",
        OWNER,
        number,
        "graduate",
        [("core.story.graduated", identity.model_dump(mode="json"))],
        policy=POLICY,
    )
    if delivery is not None:
        raw = append_events(
            raw,
            OWNER,
            number,
            "verified",
            [
                (
                    "core.delivery.verified",
                    _verified_fact(delivery).model_dump(mode="json"),
                )
            ],
            policy=POLICY,
        )
    rows = [
        (
            "core.state.changed",
            {
                "from": WORKFLOW.model_dump(mode="json"),
                "to": TERMINAL.model_dump(mode="json"),
                "edge": {
                    "id": "core.story.finalize-delivery",
                    "workflow_id": "project",
                    "revision": WORKFLOW.revision,
                    "source": "review",
                    "target": "closed",
                    "kind": "terminal",
                },
                "mode": "enforce",
                "disposition": disposition,
                "attempt": "attempt-18" if delivery is not None else None,
                "replacement_story": successor,
            },
        )
    ]
    if delivery is not None:
        rows.append(
            (
                "core.outcome.recorded",
                {
                    "phase": "close",
                    "workflow": TERMINAL.model_dump(mode="json"),
                    "disposition": "delivered",
                    "actual_agent_hours": None,
                    "qualification": "unknown",
                    "proof_refs": [
                        "delivery:verified:1",
                        delivery_proof_path(number, delivery.digest),
                    ],
                },
            )
        )
    return append_events(raw, OWNER, number, "close", rows, policy=POLICY)


def candidate(
    *,
    resolution=RESOLUTION,
    owner="second",
    upstream=UPSTREAM,
    stale=False,
    abandoned_owner=False,
    replacement=False,
):
    header = {
        "schema": "aitm.doc/v1",
        "story": EPIC,
        "role": "plan",
        "decomposition": ENTRIES,
        "aggregation": {
            "integration_owner": owner,
            "upstream": upstream.model_dump(mode="json") if upstream else None,
            "scope_resolutions": {"first": resolution}
            if resolution is not None
            else {},
        },
    }
    body = f"---\n{dumps(header)}\n---\nAccepted aggregate scope.\n".encode()
    identity = canonicalize(body, DocumentSchema())
    design_path = ".aitm/stories/000/16/design/accepted.md"
    design = (
        b'---\n{"schema":"aitm.doc/v1","story":16,"role":"design"}\n---\nAccepted.\n'
    )
    design_identity = canonicalize(design, DocumentSchema())

    def accepted(role, path, content):
        return DocumentAcceptance(
            role=role,
            path=path,
            canonical_version="aitm.authored-content/v1",
            canonical_digest=content.canonical_sha256,
            raw_digest=content.raw_sha256,
            review_refs=("review:accepted",),
            levels=("xpr",),
            policy_digest=POLICY,
            source_planning_sha="8" * 40,
            plan_generation=1,
        )

    epic = LifecycleState(
        story_id=EPIC,
        kind="epic",
        graduation=Graduation(
            kind="epic",
            source_kind="draft",
            source_id="epic",
            source_digest="a" * 64,
            issue="local-16",
            initial_state=WORKFLOW,
            delivery_target=UPSTREAM,
        ),
        relationships=Relationships(children=(FIRST, SECOND)),
        accepted_documents={
            "plan": accepted("plan", PLAN, identity),
            "design": accepted("design", design_path, design_identity),
        },
    )
    delivery = proof()
    proof_path = delivery_proof_path(SECOND, delivery.digest)
    blobs = {
        PLAN: body,
        design_path: design,
        story_event_path(FIRST): child_history(
            FIRST,
            "first",
            "superseded" if replacement else "abandoned",
            stale=stale,
            successor=SECOND if replacement else None,
        ),
        story_event_path(SECOND): child_history(
            SECOND,
            "second",
            "abandoned" if abandoned_owner else "delivered",
            delivery=None if abandoned_owner else delivery,
        ),
        proof_path: delivery.content,
    }
    call = GuardCall(
        "core.closeout.terminal-disposition-valid",
        1,
        "onEnter",
        Snapshot("store", "planning", "tree"),
        epic,
        WorkflowEdge.model_validate(
            {"from": "review", "to": "closed", "kind": "terminal"}
        ),
        blobs,
        POLICY,
    )
    return call, proof_path


def test_aggregate_matches_the_upstream_delivery_and_pins_exact_inputs():
    call, proof_path = candidate()
    result = aggregate_children(call)
    assert result.status == "pass", result
    pinned = {read.path: read.digest for read in result.reads}
    assert pinned[proof_path] == sha256(call.blobs[proof_path]).hexdigest()
    assert pinned[PLAN] == sha256(call.blobs[PLAN]).hexdigest()
    assert all(
        path in pinned for path in (story_event_path(FIRST), story_event_path(SECOND))
    )
    assert delivery_evidence_paths(call.story, call.blobs) == (proof_path,)


@pytest.mark.parametrize(
    ("changes", "code"),
    [
        ({"resolution": None}, "aggregate-required-child-undelivered"),
        (
            {"resolution": {**RESOLUTION, "resolved_dependents": []}},
            "aggregate-scope-resolution-inapplicable",
        ),
        (
            {"resolution": {**RESOLUTION, "story": SECOND}},
            "aggregate-scope-resolution-inapplicable",
        ),
        (
            {
                "resolution": {
                    **RESOLUTION,
                    "disposition": "duplicate",
                    "replacement": SECOND,
                }
            },
            "aggregate-scope-resolution-inapplicable",
        ),
        ({"stale": True}, "stale-child-scope"),
        ({"abandoned_owner": True}, "aggregate-integration-delivery-required"),
        ({"owner": "unknown"}, "aggregate-plan-scope-invalid"),
        (
            {"upstream": UPSTREAM.model_copy(update={"ref": "refs/heads/other"})},
            "aggregate-integration-target-mismatch",
        ),
    ],
)
def test_aggregate_holds_invalid_required_scope(changes, code):
    call, _ = candidate(**changes)
    result = aggregate_children(call)
    assert result.status == "blocked"
    assert result.code == code


@pytest.mark.parametrize("change", ["absent", "modified"])
def test_typed_delivery_fact_alone_does_not_satisfy_upstream(change):
    call, proof_path = candidate()
    invalid = None if change == "absent" else call.blobs[proof_path] + b"\n"
    result = aggregate_children(
        replace(call, blobs={**call.blobs, proof_path: invalid})
    )
    assert result.code == "aggregate-integration-delivery-required"
    assert result.status == "blocked"


def test_pure_aggregate_uses_the_individually_declared_deliveries():
    call, _ = candidate(owner=None, upstream=None)
    assert aggregate_children(call).status == "pass"


def test_epic_cannot_target_its_own_story_as_a_child():
    call, _ = candidate()
    loop = call.story.model_copy(
        update={"relationships": Relationships(children=(EPIC,))}
    )
    assert aggregate_children(replace(call, story=loop)).code == "aggregate-self-target"


def test_replaced_scope_requires_the_accepted_delivered_replacement():
    resolution = {**RESOLUTION, "disposition": "superseded", "replacement": SECOND}
    call, _ = candidate(resolution=resolution, replacement=True)
    assert aggregate_children(call).status == "pass"

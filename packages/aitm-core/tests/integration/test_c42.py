"""Retained managed-run and delivery evidence seeds for workflow tests."""

from datetime import datetime
from hashlib import sha256
from json import dumps, loads

from aitm_core.events import core_reducers, fold
from aitm_core.execution.admission import ExecutionRequest
from aitm_core.models.attempts import (
    AttemptStarted,
    ClockChanged,
    ExecutionCandidate,
    ExecutionRecorded,
    SourceSnapshot,
)
from aitm_core.models.evidence import (
    ExpansionRecorded,
    ExpansionReserved,
    ReviewActivated,
    ReviewRecorded,
)
from aitm_core.models.lifecycle import LinkChange, Relationships
from aitm_core.models.operations import story_event_path
from aitm_core.models.source_review import (
    CodeReviewSource,
    ReviewBundleFile,
    SourceReviewer,
    SourceReviewRecord,
)
from aitm_core.models.verification import CaptureManifest
from aitm_core.relationships import EventContext, read_graph
from aitm_core.reviews.source import ReviewCapsule, capsule_path
from aitm_core.reviews.topology import IdentityMapping, Participant
from aitm_core.rules.trips import _append
from aitm_core.setup.journal import state_directory
from aitm_core.verification.receipts import VerificationReceipt
from tests.integration.test_c22 import OWNER, STAMP
from tests.unit.test_c15 import graduated


def publish_fixture(repo, snapshot, data, identity):
    written = repo.create_commit(snapshot, data, identity)
    assert repo.compare_and_swap(written.revision, snapshot.revision)
    return written


def append_fixture(context, graph, story, rows, *, include_nulls=False):
    path = story_event_path(story)
    raw = graph.logs[path]
    append = _append(
        context, graph.states[story], raw, rows, include_null_data=include_nulls
    )
    return raw + b"\n".join(append.records) + b"\n"


def seed_managed_run(repo, binding, source, policy):
    snapshot = repo.tip()
    context = EventContext(
        "fixture-c42-verification", OWNER, STAMP, policy.source.digest
    )
    manifest = CaptureManifest(
        authority_store=binding.anchor.store_uuid,
        story=16,
        attempt=binding.attempt,
        binding=binding.identity,
        generation=binding.generation,
        branch=binding.branch,
        source=source,
        policy=SourceSnapshot(commit=policy.revision, tree=policy.tree),
        policy_digest=policy.source.digest,
        declarations=(),
        output_roots=(),
        entries=(),
    )
    request = ExecutionRequest(
        story=16,
        attempt=binding.attempt,
        generation=binding.generation,
        binding=binding.identity,
        session=binding.session,
        request_id="fixture-request",
        action_key="core.verify.local-pre-push",
        executor="fixture-executor",
        candidate=ExecutionCandidate(source=source, capture_manifest=manifest.digest),
    )
    qualified = ExecutionRecorded(
        attempt=binding.attempt,
        generation=binding.generation,
        execution_id=request.execution_id,
        request_id=request.request_id,
        action_key=request.action_key,
        executor=request.executor,
        authority_store=binding.anchor.store_uuid,
        authority_ref=repo.ref,
        expected_prior_version=snapshot.revision,
        source=binding.source,
        phase="prepared",
        candidate=request.candidate,
    )
    admitted = qualified.model_copy(
        update={"phase": "admitted", "proof": "admission:fixture"}
    )
    started = admitted.model_copy(
        update={
            "phase": "started",
            "admission_commit": snapshot.revision,
            "proof": "dispatch:fixture",
        }
    )
    receipt = VerificationReceipt(
        request=request,
        admission_commit=snapshot.revision,
        source=source,
        capture_manifest=manifest.digest,
        policy_digest=policy.source.digest,
        environment_identity="b" * 64,
        environment_inventory="c" * 64,
        selected_assurance="captured-export",
        proven_assurance="captured-export",
        command=("fixture-verification",),
        result="passed",
        exit_code=0,
        stdout_sha256="d" * 64,
        stderr_sha256="e" * 64,
    )
    custody = state_directory(repo) / "verification" / "runs" / request.execution_id
    custody.mkdir(parents=True)
    receipt.retain(custody / "receipt.json", manifest)
    finished = started.model_copy(
        update={
            "phase": "finished",
            "outcome": "passed",
            "proof": receipt.proof,
        }
    )
    rows = [
        ("core.execution.recorded", row, row.phase)
        for row in (qualified, admitted, started, finished)
    ]
    publish_fixture(
        repo,
        snapshot,
        {
            story_event_path(16): append_fixture(
                context, read_graph(repo, snapshot), 16, rows
            )
        },
        context.operation,
    )
    return manifest, finished


def superseding_managed_run(execution):
    prepared = execution.model_copy(
        update={
            "execution_id": "superseding-verification",
            "request_id": "superseding-request",
            "phase": "prepared",
            "outcome": None,
            "admission_commit": None,
            "proof": None,
        }
    )
    admitted = prepared.model_copy(
        update={"phase": "admitted", "proof": "new-admission"}
    )
    started = admitted.model_copy(
        update={
            "phase": "started",
            "admission_commit": execution.admission_commit,
            "proof": "new-dispatch",
        }
    )
    failed = started.model_copy(
        update={
            "phase": "finished",
            "outcome": "failed",
            "proof": "new-failed-proof",
        }
    )
    return prepared, admitted, started, failed


def seed_activated_review(
    repo,
    binding,
    policy,
    manifest,
    execution,
    target,
    previous,
    *,
    findings=(),
    candidate_admission=None,
):
    snapshot = repo.tip()
    graph = read_graph(repo, snapshot)
    context = EventContext("fixture-c42-pass", OWNER, STAMP, policy.source.digest)
    source = manifest.source
    reviewed = CodeReviewSource(
        kind="code",
        repository=target.repository,
        scope=target.ref,
        base=previous,
        head=source.commit,
        tree=source.tree,
        input_manifest=manifest.digest,
    )
    response = b"Independent pass.\n"
    raw = (
        SourceReviewRecord(
            schema="aitm.source-review/v1",
            record_id="pass",
            story=16,
            attempt=binding.attempt,
            generation=binding.generation,
            source=reviewed,
            implementations=(Participant("fixture", "writer", "agent"),),
            reviewer=SourceReviewer(
                participant=Participant("fixture", "reviewer", "different"),
                host="fixture",
                model="peer",
                effort="high",
                provenance="independent native review",
            ),
            reviewed_at=None,
            verdict="pass",
            findings=findings,
            responses=(
                ReviewBundleFile(path="answer.md", digest=sha256(response).hexdigest()),
            ),
            adapter_version="1",
            assurance="declared-manual",
        )
        .model_dump_json(by_alias=True)
        .encode()
    )
    capsule = ReviewCapsule(
        record=raw,
        files={"answer.md": response},
        source_bytes=manifest.content,
        identities=IdentityMapping("fixture", ()),
        execution_id=execution.execution_id,
        execution_proof=execution.proof,
        policy_digest=policy.source.digest,
    )
    path = capsule_path(16, "pass")
    recognized = ReviewRecorded(
        attempt=binding.attempt,
        generation=binding.generation,
        source=source,
        review_id="pass",
        verdict="pass",
        reviewer_ref="fixture",
        proof_refs=(path, execution.proof),
        capsule_digest=capsule.digest,
    )
    active = ReviewActivated(
        attempt=binding.attempt,
        generation=binding.generation,
        source=source,
        review_id="pass",
        activation_capture=manifest.digest,
        candidate_admission=candidate_admission,
        policy_digest=policy.source.digest,
        proof_refs=recognized.proof_refs,
        reason="fixture qualified",
    )
    # The real promote's state event precedes this fixture's retained review.
    at = datetime.now().astimezone()
    from datetime import UTC

    at = at.astimezone(UTC)
    context = EventContext(
        context.operation, context.owner, at.isoformat(), context.policy_digest
    )
    clock = ClockChanged(
        attempt=binding.attempt,
        generation=binding.generation,
        cause_event_id=f"{context.operation}:activated:16",
        **{"from": "active", "to": "review-stopped"},
        observed_at=at,
        used_millis=0,
    )
    rows = [
        ("core.review.recorded", recognized, "verdict"),
        ("core.review.activated", active, "activated"),
        ("core.attempt.clock.changed", clock, "clock"),
    ]
    publish_fixture(
        repo,
        snapshot,
        {
            story_event_path(16): append_fixture(context, graph, 16, rows),
            path: capsule.content,
        },
        context.operation,
    )


def seed_related_expansion(repo, binding, policy):
    snapshot = repo.tip()
    graph = read_graph(repo, snapshot)
    child = graph.stories[16].relationships
    context = EventContext("fixture-c42-link", OWNER, STAMP, policy.source.digest)
    child_rows = [
        (
            "core.link.changed",
            LinkChange(
                before=child, after=child.model_copy(update={"blocking": (17,)})
            ),
            "origin",
        )
    ]
    fresh = loads(graduated())
    fresh["story"] = 17
    fresh["data"]["initial_state"] = {
        "workflow_id": "project",
        "revision": policy.workflow.digest,
        "state_id": "dev",
        "label": "Implement",
    }
    initial = dumps(fresh).encode() + b"\n"
    origin = fold(initial.splitlines(keepends=True), core_reducers())
    setup = EventContext("fixture-c42-origin-start", OWNER, STAMP, policy.source.digest)
    parent = AttemptStarted(
        attempt="origin-attempt",
        generation=1,
        plan_generation=1,
        source=binding.source,
        binding="origin-binding",
        allowance_millis=3000,
    )
    clock = ClockChanged(
        attempt="origin-attempt",
        generation=1,
        cause_event_id=f"{setup.operation}:started:17",
        **{"from": None, "to": "active"},
        observed_at=datetime.fromisoformat(STAMP),
        used_millis=0,
    )
    open_rows = _append(
        setup,
        origin,
        initial,
        [
            ("core.attempt.started", parent, "started"),
            ("core.attempt.clock.changed", clock, "clock"),
        ],
        include_null_data=True,
    )
    initial += b"\n".join(open_rows.records) + b"\n"
    origin = fold(initial.splitlines(keepends=True), core_reducers())
    reserved = ExpansionReserved(
        attempt="origin-attempt",
        generation=1,
        reservation="expansion-16",
        intent="fixture-reservation",
        holder="origin-binding",
        dependency=16,
    )
    paused = ClockChanged(
        attempt="origin-attempt",
        generation=1,
        cause_event_id=f"{context.operation}:expand:17",
        **{"from": "active", "to": "expansion-paused"},
        observed_at=datetime.fromisoformat(STAMP),
        used_millis=0,
    )
    expanded = ExpansionRecorded(
        attempt="origin-attempt",
        generation=1,
        reservation="expansion-16",
        child=16,
        kind="story",
        reason="retained fixture authority",
    )
    links = LinkChange(before=Relationships(), after=Relationships(blocked_by=(16,)))
    related = _append(
        context,
        origin,
        initial,
        [
            ("core.expansion.reserved", reserved, "expand"),
            ("core.attempt.clock.changed", paused, "pause"),
            ("core.expansion.recorded", expanded, "child"),
            ("core.link.changed", links, "child-link"),
        ],
    )
    publish_fixture(
        repo,
        snapshot,
        {
            story_event_path(16): append_fixture(context, graph, 16, child_rows),
            story_event_path(17): initial + b"\n".join(related.records) + b"\n",
        },
        context.operation,
    )

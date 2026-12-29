"""Run installed Spike review against a real planning authority and C35 witness."""

from dataclasses import asdict
from hashlib import sha256
from json import dumps, loads

import pytest

from aitm_core.documents import canonicalize
from aitm_core.events import core_reducers, fold
from aitm_core.models.binding import Binding
from aitm_core.models.deliverable_validation import (
    DeliverableValidationCheck,
    DeliverableValidationReceipt,
)
from aitm_core.models.documents import DocumentSchema
from aitm_core.models.evidence import DeliverableValidated
from aitm_core.models.lifecycle import Deliverable, DocumentAcceptance
from aitm_core.models.verification import (
    DeliverableCapturePin,
    DeliverableVerificationSubject,
)
from aitm_core.relationships import EventContext
from aitm_core.reviews.activation import (
    ReviewAuthority,
    ReviewUnavailable,
    reconcile_review,
)
from aitm_core.reviews.topology import Participant
from aitm_core.rules.trips import _append, current_attempt
from aitm_core.services import preflight_policy
from aitm_core.setup.init import _record_installation
from aitm_core.setup.journal import state_directory
from aitm_core.store.workspace import Workspace
from aitm_core.verification import run as verification_run
from tests.integration.test_c08 import DEFAULT, PLANNING, WORKFLOW, commit_file, git
from tests.integration.test_c08 import topology as topology
from tests.integration.test_c16 import cli
from tests.integration.test_c22 import OWNER, STAMP
from tests.integration.test_c28 import PROFILE
from tests.integration.test_deliverable_verification import (
    ARTIFACT,
    ATTEMPT,
    CHECK_ID,
    EVENTS,
    PLAN,
    SESSION,
    STORY,
    code_heads,
    planning_write,
    publish_research_baseline,
)
from tests.support.findings import PROTOTYPE_DIGEST, findings
from tests.unit.test_c15 import graduated

ARCHIVE = "refs/heads/research-archive"
PROFILE_WITH_TEST = (
    PROFILE.replace(
        b'id = "dev"\nlabel = "Implement"',
        b'id = "dev"\nlabel = "Implement"\nonExit = ["core.dev.deliverable-registered"]',
    ).replace(
        b'[[states]]\nid = "review"',
        b'[[states]]\nid = "test"\nlabel = "Test"\n\n[[states]]\nid = "review"',
    )
    + b"""
[[edges]]
from = "dev"
to = "test"

[[edges]]
from = "test"
to = "review"

[[edges]]
from = "review"
to = "dev"
kind = "rework"
operation = "core.attempt.resume-for-rework"
guards = ["core.review.rework-authorized"]
"""
)
NAMESPACE = "declared"
AUTHORS = (
    Participant(NAMESPACE, SESSION, "fixture-author"),
    Participant(NAMESPACE, "replacement-author", "fixture-replacement"),
)
REVIEWER = Participant(NAMESPACE, "independent-reviewer", "fixture-reviewer")


def story_log(anchor):
    repo = anchor.repository
    return repo.read_blobs(repo.tip().tree, (EVENTS,))[EVENTS]


def projection(anchor):
    return fold(story_log(anchor).splitlines(keepends=True), core_reducers())


def retained_events(topology, anchor, policy, operation, rows):
    assert preflight_policy(anchor).policy == policy
    current = story_log(anchor)
    batch = _append(
        EventContext(operation, OWNER, STAMP, policy.source.digest),
        fold(current.splitlines(keepends=True), core_reducers()),
        current,
        rows,
    )
    planning_write(topology, EVENTS, current + b"\n".join(batch.records) + b"\n")
    assert preflight_policy(anchor).policy == policy


def coordinates(holder):
    return (
        "--binding",
        holder.identity,
        "--generation",
        str(holder.generation),
        "--session",
        holder.session,
    )


def bind_deliverable(root, baseline, tree, author, previous):
    result = cli(
        root,
        "bind",
        str(STORY),
        "--deliverable",
        "--attempt",
        ATTEMPT,
        "--session",
        author.session,
        "--session-namespace",
        author.namespace,
        "--session-provider",
        author.provider,
        "--path",
        PLAN,
        "--path",
        ARTIFACT,
        "--commit",
        baseline,
        "--tree",
        tree,
        "--recover",
        previous.identity,
        "--generation",
        str(previous.generation),
    )
    return result


def install_spike(topology, managed):
    publish_research_baseline(topology)
    baseline = commit_file(topology.code, WORKFLOW, PROFILE_WITH_TEST)
    git(topology.code, "push", "-q", "origin", f"HEAD:{DEFAULT}", f"HEAD:{ARCHIVE}")
    anchor = topology.policy.installation
    policy = preflight_policy(anchor).policy
    assert policy is not None and policy.revision == baseline
    repo = anchor.repository
    tree = repo.read_tree(baseline).tree
    state_directory(repo).mkdir(parents=True, exist_ok=True)
    _record_installation(anchor, policy.revision)
    event = loads(graduated())
    event["data"].update(
        kind="spike",
        delivery_target={"repository": anchor.code_repository, "ref": ARCHIVE},
        initial_state={
            "workflow_id": "project",
            "revision": sha256(PROFILE_WITH_TEST).hexdigest(),
            "state_id": "plan",
            "label": "Prepare work",
        },
    )
    planning_write(topology, EVENTS, dumps(event).encode() + b"\n")
    artifact = findings(baseline)
    digest = sha256(artifact).hexdigest()
    command = f"uv run python check_spike.py {ARTIFACT} {digest}"
    header = {
        "schema": "aitm.doc/v1",
        "story": STORY,
        "role": "plan",
        "source": f"deliverable:{baseline}:{tree}",
        "deliverable-format": {
            "schema": "aitm.deliverable-format/v1",
            "kind": "utf8-text",
        },
        "deliverable-checks": {
            "schema": "aitm.deliverable-checks/v1",
            "checks": [{"check_id": CHECK_ID, "command": command}] if managed else [],
        },
    }
    body = b"---\n" + dumps(header).encode() + b"\n---\n# Spike plan\n"
    plan = canonicalize(body, DocumentSchema())
    planning_write(topology, PLAN, body)
    planning_write(topology, ARTIFACT, artifact)
    retained_events(
        topology,
        anchor,
        policy,
        "spike-accepted-plan",
        [
            (
                "core.doc.accepted",
                DocumentAcceptance(
                    role="plan",
                    path=PLAN,
                    canonical_version=plan.schema_version,
                    canonical_digest=plan.canonical_sha256,
                    raw_digest=plan.raw_sha256,
                    policy_digest=policy.source.digest,
                    source_planning_sha=repo.tip().revision,
                    review_refs=("fixture-plan",),
                    levels=("sar",),
                    plan_generation=1,
                ),
                "plan",
            )
        ],
    )
    root = repo.root
    planning = cli(root, "bind", str(STORY), "--session", "planner", "--path", PLAN)
    assert planning["local"] == "completed", planning
    result = bind_deliverable(
        root,
        baseline,
        tree,
        AUTHORS[0],
        Binding.model_validate_json(planning["evidence"][0]),
    )
    assert result["local"] == "completed", result
    holder = Binding.model_validate_json(result["evidence"][0])
    assert holder.generation == 2 and holder.branch is None
    args = coordinates(holder)
    jit = cli(
        root,
        "jit",
        "--story",
        str(STORY),
        *args,
        "--attempt",
        ATTEMPT,
        "--attempt-generation",
        "2",
        "--baseline",
        baseline,
        "--coverage",
        PLAN,
    )
    assert jit["local"] == "completed", jit
    promoted = cli(root, "promote", str(STORY), *args, "--target", "dev")
    assert promoted["local"] == "completed", promoted
    retained_events(
        topology,
        anchor,
        policy,
        "spike-registration",
        [
            (
                "core.deliverable.added",
                Deliverable(
                    prototype_sha256=PROTOTYPE_DIGEST,
                    deliverable_id="research",
                    path=ARTIFACT,
                    raw_digest=digest,
                    canonical_digest=digest,
                    attempt=ATTEMPT,
                    source_snapshot=baseline,
                ),
                "register",
            )
        ],
    )
    return anchor, policy, holder, plan.canonical_sha256, artifact, command


def validate(topology, anchor, policy, holder, plan, artifact, command, managed):
    digest = sha256(artifact).hexdigest()
    checks = ()
    if managed:
        request = verification_run.DeliverableExecutionRequest(
            subject=DeliverableVerificationSubject(
                story=STORY,
                attempt=ATTEMPT,
                binding=holder.identity,
                generation=holder.generation,
                source=holder.source,
                pin=DeliverableCapturePin(
                    deliverable_id="research",
                    path=ARTIFACT,
                    raw_digest=digest,
                    plan_digest=plan,
                ),
                check_id=CHECK_ID,
                command=command,
            ),
            session=holder.session,
        )
        prepared = verification_run.prepare_deliverable_verification(anchor, request)
        assert prepared.local == "completed", prepared
        result = verification_run.run_deliverable_verification(anchor, request)
        assert result.command.local == "completed" and result.proof, result
        checks = (DeliverableValidationCheck(check_id=CHECK_ID, proof=result.proof),)
    receipt = DeliverableValidationReceipt(
        story=STORY,
        attempt=ATTEMPT,
        generation=holder.generation,
        binding=holder.identity,
        policy_digest=policy.source.digest,
        plan_digest=plan,
        registration_event_id="spike-registration:register:16",
        deliverable_id="research",
        research_snapshot=holder.source,
        path=ARTIFACT,
        raw_digest=digest,
        canonical_digest=digest,
        format_kind="utf8-text",
        format_result="pass",
        checks=checks,
    )
    assert preflight_policy(anchor).policy == policy
    raw = story_log(anchor)
    batch = _append(
        EventContext(
            f"spike-validate-{holder.generation}", OWNER, STAMP, policy.source.digest
        ),
        fold(raw.splitlines(keepends=True), core_reducers()),
        raw,
        [
            (
                "core.deliverable.validated",
                DeliverableValidated(
                    attempt=ATTEMPT,
                    generation=holder.generation,
                    deliverable_id="research",
                    deliverable_digest=digest,
                    input_baseline=holder.source.commit,
                    check_policy=policy.source.digest,
                    result="pass",
                    proof_refs=tuple(check.proof for check in checks)
                    or ("format:utf8-text",),
                    validation_receipt=receipt.reference,
                ),
                "validate",
            )
        ],
    )
    git(topology.planning, "pull", "-q", "--ff-only", "origin", PLANNING)
    for path, data in (
        (EVENTS, raw + b"\n".join(batch.records) + b"\n"),
        (receipt.reference.path, receipt.content),
    ):
        destination = topology.planning / path
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(data)
        git(topology.planning, "add", path)
    git(topology.planning, "commit", "-qm", "Retain exact typed Spike validation")
    git(topology.planning, "push", "-q", "origin", f"HEAD:{PLANNING}")
    assert preflight_policy(anchor).policy == policy
    return receipt


def review_files(
    root, holder, artifact, authors, *, reviewer=REVIEWER, generation=None
):
    root.mkdir(exist_ok=True)
    response = b"Independent review of the exact registered research artifact."
    (root / "response.md").write_bytes(response)
    snapshot = holder.source
    envelope = {
        "schema": "aitm.source-review/v1",
        "record_id": f"review-{holder.generation}-{reviewer.session}",
        "story": STORY,
        "attempt": ATTEMPT,
        "generation": generation or holder.generation,
        "source": {
            "kind": "deliverable",
            "scope": ARCHIVE,
            "path": ARTIFACT,
            "digest": sha256(artifact).hexdigest(),
            "baseline": f"{snapshot.commit}:{snapshot.tree}",
        },
        "implementations": [asdict(author) for author in authors],
        "reviewer": {
            "participant": asdict(reviewer),
            "host": "fixture",
            "model": "fixture",
            "effort": "high",
            "provenance": "retained declared test reviewer",
        },
        "reviewed_at": None,
        "verdict": "pass",
        "findings": [],
        "responses": [{"path": "response.md", "digest": sha256(response).hexdigest()}],
        "adapter_version": "1",
        "assurance": "declared-manual",
    }
    record = root / "record.json"
    identities = root / "identities.json"
    record.write_text(dumps(envelope))
    identities.write_text(
        dumps(
            {
                "evidence": "Comparable fixture session identities",
                "bindings": [
                    {
                        "participant": asdict(person),
                        "session_id": person.session,
                        "provider_family": person.provider,
                    }
                    for person in (*AUTHORS, REVIEWER)
                ],
            }
        )
    )
    return "--evidence", str(record), "--identity-map", str(identities)


@pytest.mark.parametrize("managed", [False, True])
def test_installed_review_stops_only_on_exact_current_test_to_review_proof(
    topology, tmp_path, managed
):
    anchor, policy, holder, plan, artifact, command = install_spike(topology, managed)
    root = anchor.repository.root
    initial_heads = code_heads(root)
    review = review_files(tmp_path / "review", holder, artifact, AUTHORS[:1])
    args = coordinates(holder)
    missing = cli(root, "review", "pass", "--story", str(STORY), *args, *review)
    assert missing["local"] == "unavailable", missing
    assert not projection(anchor).domains["evidence"].reviews
    validate(topology, anchor, policy, holder, plan, artifact, command, managed)
    artifact_path = root / ARTIFACT
    if not managed:
        artifact_path.write_bytes(artifact + b"changed before intake")
        before = anchor.repository.tip()
        drift = cli(root, "review", "pass", "--story", str(STORY), *args, *review)
        assert drift["local"] == "refused", drift
        assert "workspace artifact changed" in " ".join(drift["evidence"])
        assert anchor.repository.tip() == before
        assert not projection(anchor).domains["evidence"].reviews
        artifact_path.write_bytes(artifact)
    retained = cli(root, "review", "pass", "--story", str(STORY), *args, *review)
    assert retained["local"] == "completed", retained
    assert current_attempt(projection(anchor)).clock_mode == "active"

    for destination in ("test", "review"):
        promoted = cli(root, "promote", str(STORY), *args, "--target", destination)
        assert promoted["local"] == "completed", promoted
        assert (
            projection(anchor).domains["lifecycle"].workflow_state.state_id
            == destination
        )
    for _ in range(2):
        result = cli(root, "review", "pass", "--story", str(STORY), *args, *review)
        assert result["local"] == "completed", result
    state = projection(anchor)
    assert len(state.domains["evidence"].reviews) == 1
    assert len(state.domains["evidence"].effective_reviews) == 1
    assert current_attempt(state).clock_mode == "review-stopped"
    assert len(current_attempt(state).clocks) == 2
    assert code_heads(root) == initial_heads

    if managed:
        attempt = current_attempt(state)
        (execution,) = attempt.executions
        receipt = (
            state_directory(anchor.repository)
            / "verification"
            / "runs"
            / execution
            / "receipt.json"
        )
        original = receipt.read_bytes()
        before = anchor.repository.tip()
        receipt.unlink()
        try:
            authority = ReviewAuthority(
                Workspace(anchor),
                STORY,
                holder.identity,
                holder.generation,
                holder.session,
            )
            with pytest.raises(ReviewUnavailable, match="no current effective proof"):
                reconcile_review(authority)
            assert anchor.repository.tip() == before
            assert projection(anchor) == state
        finally:
            receipt.write_bytes(original)

    if not managed:
        paused = current_attempt(state)
        refused = bind_deliverable(
            root, holder.source.commit, holder.source.tree, AUTHORS[1], holder
        )
        assert refused["local"] in {"refused", "conflict", "unavailable"}, refused
        assert current_attempt(projection(anchor)) == paused
        demoted = cli(
            root,
            "demote",
            str(STORY),
            *args,
            "--to",
            "dev",
            "--reason",
            "Perform explicit further research before handoff",
        )
        assert demoted["local"] == "completed", demoted
        active = current_attempt(projection(anchor))
        assert active.generation == 2 and active.clock_mode == "active"
        assert active.clocks[-1].used_millis >= paused.used_millis
        successor = bind_deliverable(
            root, holder.source.commit, holder.source.tree, AUTHORS[1], holder
        )
        assert successor["local"] == "completed", successor
        replacement = Binding.model_validate_json(successor["evidence"][0])
        assert replacement.generation == 3 and replacement.attempt == holder.attempt
        assert (
            current_attempt(projection(anchor)).started.allowance_millis
            == paused.started.allowance_millis
        )
        next_args = coordinates(replacement)
        validate(
            topology,
            anchor,
            policy,
            replacement,
            plan,
            artifact,
            command,
            managed=False,
        )
        invalid = cli(
            root, "review", "pass", "--story", str(STORY), *next_args, *review
        )
        assert invalid["local"] == "refused", invalid
        authors = review_files(
            tmp_path / "alias-review",
            replacement,
            artifact,
            AUTHORS,
            reviewer=AUTHORS[0],
        )
        self_review = cli(
            root, "review", "pass", "--story", str(STORY), *next_args, *authors
        )
        assert self_review["local"] == "refused", self_review
        fresh = review_files(tmp_path / "next-review", replacement, artifact, AUTHORS)
        for option, destination in (("--to", "test"), ("--target", "review")):
            result = cli(root, "promote", str(STORY), *next_args, option, destination)
            assert result["local"] == "completed", result
        stopped = cli(root, "review", "pass", "--story", str(STORY), *next_args, *fresh)
        assert stopped["local"] == "completed", stopped
        state = projection(anchor)
        active = current_attempt(state)
        assert active.generation == 3 and active.clock_mode == "review-stopped"
        assert len(active.clocks) == 4
        replay_negative_cases(story_log(anchor), state)

        artifact_path.write_bytes(artifact + b"changed after activation")
        authority = ReviewAuthority(
            Workspace(anchor),
            STORY,
            replacement.identity,
            replacement.generation,
            replacement.session,
        )
        resumed = reconcile_review(authority)
        assert resumed.command.local == "completed", resumed.command
        state = projection(anchor)
        active = current_attempt(state)
        assert active.clock_mode == "active" and len(active.clocks) == 5
        assert not state.domains["evidence"].effective_reviews
        rows = state.domains["evidence"].facts["core.review.invalidated"]
        assert rows[-1].payload.generation == 3 and rows[-1].payload.resumes_execution


def replay_negative_cases(raw, state):
    rows = state.domains["evidence"].facts["core.review.activated"]
    records = [loads(line) for line in raw.splitlines()]
    first_guard = rows[0].payload.deliverable_guard_event_id
    active = next(record for record in records if record["id"] == rows[-1].envelope.id)
    current_guard = active["data"]["deliverable_guard_event_id"]
    active["data"]["deliverable_guard_event_id"] = first_guard
    with pytest.raises(ValueError, match="current Review entry"):
        fold(rehash(records), core_reducers())
    active["data"]["deliverable_guard_event_id"] = current_guard

    source = active["data"]["source"]
    for field in ("commit", "tree"):
        original = source[field]
        source[field] = "f" * len(original)
        with pytest.raises(
            ValueError, match="invalid evidence payload for core.review.activated"
        ) as rejected:
            fold(rehash(records), core_reducers())
        assert "qualified research snapshot" in str(rejected.value.__cause__)
        source[field] = original

    index = next(
        i
        for i, record in enumerate(records)
        if record["type"] == "core.attempt.deliverable-rebound"
    )
    end, holder, rebound = records[index - 2 : index + 1]
    assert (
        end["type"] == "core.session.ended" and holder["type"] == "core.session.started"
    )
    for field in ("commit", "tree"):
        original = rebound["data"]["source"][field]
        rebound["data"]["source"][field] = "f" * len(original)
        holder["data"]["deliverable"]["source"][field] = rebound["data"]["source"][
            field
        ]
        if field == "commit":
            holder["data"]["head"] = rebound["data"]["source"][field]
        with pytest.raises(ValueError, match="retained predecessor|active predecessor"):
            fold(rehash(records), core_reducers())
        rebound["data"]["source"][field] = original
        holder["data"]["deliverable"]["source"][field] = original
        if field == "commit":
            holder["data"]["head"] = original

    rework = next(
        i
        for i, record in enumerate(records)
        if record["type"] == "core.review.invalidated"
    )
    forged = (
        records[:rework]
        + records[index - 2 : index + 1]
        + records[rework : index - 2]
        + records[index + 1 :]
    )
    with pytest.raises(ValueError, match="active predecessor"):
        fold(rehash(forged), core_reducers())


def rehash(records):
    digest = sha256()
    output = []
    for sequence, record in enumerate(records, 1):
        record["sequence"] = sequence
        record["prior_log_digest"] = digest.hexdigest()
        raw = dumps(record).encode() + b"\n"
        output.append(raw)
        digest.update(raw)
    return output

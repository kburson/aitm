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
from aitm_core.reviews.topology import Participant
from aitm_core.rules.trips import _append, current_attempt
from aitm_core.services import preflight_policy
from aitm_core.setup.init import _record_installation
from aitm_core.setup.journal import state_directory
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
    NATIVE,
    PLAN,
    SESSION,
    STORY,
    code_heads,
    planning_write,
    publish_research_baseline,
)
from tests.unit.test_c15 import graduated

ARCHIVE = "refs/heads/research-archive"
PROFILE_WITH_TEST = (
    PROFILE.replace(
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
    artifact = (NATIVE / "research.txt").read_bytes()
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
            "--target",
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
        for destination in ("test", "review"):
            result = cli(
                root, "promote", str(STORY), *next_args, "--target", destination
            )
            assert result["local"] == "completed", result
        stopped = cli(root, "review", "pass", "--story", str(STORY), *next_args, *fresh)
        assert stopped["local"] == "completed", stopped
        state = projection(anchor)
        active = current_attempt(state)
        assert active.generation == 3 and active.clock_mode == "review-stopped"
        assert len(active.clocks) == 4
        rows = state.domains["evidence"].facts["core.review.activated"]
        forged = substitute_review_guard(
            story_log(anchor),
            rows[-1].envelope.id,
            rows[0].payload.deliverable_guard_event_id,
        )
        with pytest.raises(ValueError, match="current Review entry"):
            fold(forged, core_reducers())


def substitute_review_guard(raw, activation_event, wrong_guard):
    digest = sha256()
    output = []
    for original in raw.splitlines(keepends=True):
        event = loads(original)
        changed = event["id"] == activation_event
        if changed:
            event["data"]["deliverable_guard_event_id"] = wrong_guard
        prior = digest.hexdigest()
        if changed or event["prior_log_digest"] != prior:
            event["prior_log_digest"] = prior
            original = dumps(event).encode() + b"\n"
        output.append(original)
        digest.update(original)
    return output

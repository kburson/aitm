"""Cold-restart closeout consumes actual C39 delivery in a single Git transaction."""

from datetime import datetime
from hashlib import sha256
from json import dumps, loads
from subprocess import run
from sys import executable

from aitm_core import signoff as closeout
from aitm_core.cli.evidence import handle
from aitm_core.cli.lifecycle import handle as transition
from aitm_core.delivery.record import delivery_proof_path
from aitm_core.events import core_reducers, fold
from aitm_core.evidence import EvidenceRequirement
from aitm_core.ext.api import CapabilitySlot, Extension
from aitm_core.models.attempts import (
    AttemptStarted,
    ClockChanged,
    ExecutionCandidate,
    ExecutionRecorded,
    SourceSnapshot,
)
from aitm_core.models.common import LocalOutcome
from aitm_core.models.config import DeliveryTarget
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
from aitm_core.rules.trips import _append, current_attempt
from aitm_core.services import ServicePorts, preflight_policy
from aitm_core.store.objects import Repository
from aitm_core.verification.guards import (
    CandidateVerification,
    HostedCandidate,
    LocalCandidateProof,
    VerificationBasis,
)
from aitm_core.verification.receipts import VerificationReceipt
from tests.integration.test_c08 import (
    PLANNING,
    WORKFLOW,
    commit_file,
    empty_planning_root,
    git,
    identify,
)
from tests.integration.test_c16 import cli
from tests.integration.test_c22 import OWNER, STAMP
from tests.integration.test_c28 import PROFILE
from tests.integration.test_c32 import bind_attempt
from tests.support.c07 import installation, settings_at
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
    qualified = ExecutionRecorded(
        attempt=binding.attempt,
        generation=binding.generation,
        execution_id="fixture-managed-run",
        request_id="fixture-request",
        action_key="core.verify.local-pre-push",
        executor="fixture-executor",
        authority_store=binding.anchor.store_uuid,
        authority_ref=repo.ref,
        expected_prior_version=snapshot.revision,
        source=binding.source,
        phase="prepared",
        candidate=ExecutionCandidate(source=source, capture_manifest=manifest.digest),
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
    finished = started.model_copy(
        update={
            "phase": "finished",
            "outcome": "passed",
            "proof": f"verification-receipt:{'e' * 64}",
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


def seed_activated_review(
    repo, binding, policy, manifest, execution, target, previous, *, findings=()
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


def test_signoff_is_atomic_and_cold_restart_replays_the_exact_result(
    tmp_path, monkeypatch
):
    git(tmp_path, "init", "-q", "-b", "trunk")
    identify(tmp_path)
    genesis = empty_planning_root(tmp_path)
    git(tmp_path, "update-ref", PLANNING, genesis)
    settings = (
        settings_at(genesis)
        .replace("enabled = []", 'enabled = ["fixture"]')
        .replace("uv run pytest", "uv run python verify.py")
        .replace('prepare_network = "deny"', 'prepare_network = "allow"')
    )
    commit_file(tmp_path, ".aitm.toml", settings.encode())
    configured_profile = PROFILE.replace(
        b'id = "closed"\nlabel = "Close"\n',
        b'id = "closed"\nlabel = "Close"\n'
        b'action = ["core.backlog.project", "fixture.audit.complete"]\n',
    )
    base = commit_file(tmp_path, WORKFLOW, configured_profile)
    extension = Extension(
        name="fixture",
        namespace="fixture",
        version="0.1.0",
        requires_core=">=0.1,<0.2",
        capabilities=(
            CapabilitySlot(
                id="fixture.audit.complete",
                version=1,
                kind="action",
                placements=("action",),
                execution="queued",
            ),
        ),
    )
    close_ports = ServicePorts(extension_declarations=(extension,))
    repo = Repository(tmp_path, PLANNING)
    anchor = installation(repo, genesis)
    target = DeliveryTarget(repository=anchor.code_repository, ref="refs/heads/trunk")

    def advance(path, raw):
        return publish_fixture(repo, repo.tip(), {path: raw}, "fixture-init").revision

    _, binding = bind_attempt(
        anchor,
        base,
        advance,
        delivery_target=target.model_dump(),
        workflow=configured_profile,
    )
    git(tmp_path, "switch", "-q", "verification")
    (tmp_path / "pyproject.toml").write_text(
        '[project]\nname = "completion-fixture"\nversion = "1.0.0"\nrequires-python = ">=3.13"\ndependencies = []\n'
    )
    run(
        (
            "uv",
            "lock",
            "--offline",
            "--no-index",
            "--no-python-downloads",
            "--python",
            executable,
        ),
        cwd=tmp_path,
        capture_output=True,
        check=True,
    )
    (tmp_path / "verify.py").write_text(
        "from pathlib import Path\nassert Path('feature.md').read_text() == 'reviewed bytes\\n'\n"
    )
    (tmp_path / "feature.md").write_text("reviewed bytes\n")
    git(tmp_path, "add", "pyproject.toml", "uv.lock", "verify.py", "feature.md")
    git(tmp_path, "commit", "-qm", "[#16] Verify and deliver reviewed bytes")
    source_commit = git(tmp_path, "rev-parse", "HEAD")
    source = SourceSnapshot(
        commit=source_commit, tree=repo.read_tree(source_commit).tree
    )
    coordinates = (
        "--binding",
        binding.identity,
        "--generation",
        str(binding.generation),
        "--session",
        binding.session,
    )
    missing = cli(tmp_path, "evidence", "reconcile", "16", *coordinates)
    assert missing["pending"] == [EvidenceRequirement.MANAGED_RERUN.value]
    git(tmp_path, "switch", "-q", "trunk")
    previous = commit_file(tmp_path, "untouched.md", b"target bytes\n")
    git(tmp_path, "switch", "-q", "verification")
    monkeypatch.chdir(tmp_path)
    policy = preflight_policy(anchor).policy
    prepared = cli(tmp_path, "test", "prepare", "16", *coordinates)
    assert prepared["local"] == "completed", prepared["evidence"]
    tested = cli(tmp_path, "test", "16", *coordinates)
    assert tested["local"] == "completed", tested["evidence"]
    receipt_path = tmp_path / loads(tested["evidence"][0])["receipt"]
    receipt = VerificationReceipt.model_validate_json(receipt_path.read_bytes())
    manifest = CaptureManifest.model_validate_json(
        receipt_path.with_name("manifest.json").read_bytes()
    )
    repo = anchor.repository
    attempt = current_attempt(read_graph(repo, repo.tip()).states[16])
    execution = attempt.executions[receipt.request.execution_id][-1]
    candidate = receipt.request.candidate
    hosted = HostedCandidate(
        target.repository, 123, target.ref, previous, source, source
    )
    basis = VerificationBasis(
        16,
        binding.attempt,
        binding.generation,
        candidate,
        policy.source.digest,
        "story-tagged",
        True,
        hosted,
    )
    candidate_ports = ServicePorts(
        extension_declarations=(extension,),
        candidate_verification=CandidateVerification(
            lambda _: basis,
            lambda _: LocalCandidateProof(
                16,
                binding.attempt,
                binding.generation,
                candidate,
                policy.source.digest,
                "passed",
            ),
            lambda subject: (subject, "passed"),
        ),
    )
    entered = transition(("promote",), ("16", *coordinates), ports=candidate_ports)
    assert entered.local == LocalOutcome.COMPLETED, entered
    observed = read_graph(repo, repo.tip()).states[16].domains["evidence"]
    (candidate_guard,) = (
        row.payload
        for row in observed.facts["core.guard.evaluated"]
        if row.payload.guard == "core.dev.review-candidate-current"
    )
    assert candidate_guard.candidate_admission.execution_proof == receipt.proof
    assert candidate_guard.candidate_admission.hosted_tested == source
    seed_activated_review(repo, binding, policy, manifest, execution, target, previous)
    seed_related_expansion(repo, binding, policy)
    git(tmp_path, "switch", "-q", "trunk")
    git(tmp_path, "merge", "-q", "--no-edit", "verification")
    assert git(tmp_path, "rev-parse", "HEAD^{tree}") != source.tree
    delivery = cli(
        tmp_path,
        "deliver",
        "--story",
        "16",
        "--review",
        "pass",
        "--merge-base",
        base,
        "--method",
        "merge",
        *coordinates,
    )
    assert delivery["local"] == "completed", delivery
    retro = tmp_path / ".aitm/stories/000/16/retro/completion.md"
    retro.parent.mkdir(parents=True, exist_ok=True)
    retro.write_text(
        "# Retrospective\n\nThe verified candidate met the accepted plan.\n"
    )
    relative = retro.relative_to(tmp_path).as_posix()
    args = ("16", "--retro", relative, "--confidence", "4", *coordinates)
    exact_delivery_tip = repo.tip()
    retained_graph = read_graph(repo, exact_delivery_tip)
    verified_fact = (
        retained_graph.states[16]
        .domains["evidence"]
        .facts["core.delivery.verified"][-1]
        .payload
    )
    retained_path = delivery_proof_path(16, verified_fact.receipt_digest)
    exact_proof = repo.read_blobs(exact_delivery_tip.tree, (retained_path,))[
        retained_path
    ]
    broken = publish_fixture(
        repo,
        exact_delivery_tip,
        {retained_path: exact_proof + b"\n"},
        "fixture-mixed-delivery",
    )
    held = cli(tmp_path, "signoff", *args, "--unverified")
    assert held["pending"] == [EvidenceRequirement.DELIVERY.value], held
    assert (
        repo.tip() == broken
        and repo.read_blobs(broken.tree, (relative,))[relative] is None
    )
    before = publish_fixture(
        repo, broken, {retained_path: exact_proof}, "fixture-restore-exact-delivery"
    )
    real_mutate = closeout.mutate

    enters_transaction = []

    def interrupted(*_args, **_kwargs):
        enters_transaction.append(True)
        raise OSError("interrupted before CAS")

    monkeypatch.setattr(closeout, "mutate", interrupted)
    assert (
        handle(("signoff",), args, ports=close_ports).local == LocalOutcome.UNAVAILABLE
    )
    assert enters_transaction == [True]
    assert (
        repo.tip() == before
        and repo.read_blobs(before.tree, (relative,))[relative] is None
    )

    def lost_ack(*a, **kw):
        result = real_mutate(*a, **kw)
        assert result.command.local == LocalOutcome.COMPLETED, (
            result.reason,
            result.command.evidence,
        )
        raise OSError("acknowledgment lost after CAS")

    monkeypatch.setattr(closeout, "mutate", lost_ack)
    assert (
        handle(("signoff",), args, ports=close_ports).local == LocalOutcome.UNAVAILABLE
    )
    landed = repo.tip()
    assert landed != before
    restarted = cli(tmp_path, "signoff", *args)
    assert restarted["local"] == "completed", restarted
    assert cli(tmp_path, "signoff", *args)["operation_id"] == restarted["operation_id"]
    assert repo.tip() == landed
    graph = read_graph(repo, landed)
    assert graph.stories[16].transitions[-1].disposition == "delivered"
    assert graph.stories[16].signoff.retro == relative
    assert current_attempt(graph.states[16]).clock_mode == "terminal-closed"
    assert current_attempt(graph.states[17]).clock_mode == "active"
    assert graph.stories[17].relationships.blocked_by == ()
    assert all(
        loads(raw)["operation_id"] == restarted["operation_id"]
        for story in (16, 17)
        for raw in graph.logs[story_event_path(story)].splitlines()[
            -(9 if story == 16 else 3) :
        ]
    )
    actions = graph.states[16].domains["evidence"].actions
    assert {row.pending.action_id for row in actions.values()} == {
        "core.backlog.project",
        "fixture.audit.complete",
    }
    for row in actions.values():
        assert row.pending.origin_operation == restarted["operation_id"]
        assert row.pending.attempt == binding.attempt
        assert row.pending.workflow == graph.stories[16].workflow_state
        assert row.result is None
    retained = next(row for row in actions.values() if row.pending.owner == "core")
    retro.write_text("A later edit is a different closeout.\n")
    assert cli(tmp_path, "signoff", *args)["local"] == "refused"
    assert repo.tip() == landed
    retro.write_bytes(repo.read_blobs(landed.tree, (relative,))[relative])
    replayed = cli(
        tmp_path,
        "actions",
        "retry",
        "16",
        restarted["operation_id"],
        "core",
        "core.backlog.project",
        "1",
        "1",
    )
    assert replayed["local"] == "completed", replayed
    completed_snapshot = repo.tip()
    after = read_graph(repo, completed_snapshot).states[16].domains["evidence"].actions
    assert after[retained.pending.key].result.outcome == "completed"

    event_path = story_event_path(16)
    complete_log = repo.read_blobs(completed_snapshot.tree, (event_path,))[event_path]
    lines = complete_log.splitlines(keepends=True)
    index = next(
        index
        for index, line in enumerate(lines)
        if (entry := loads(line))["type"] == "core.action.pending"
        and entry["data"]["action_id"] == "fixture.audit.complete"
    )
    incomplete_log = b"".join(lines[:index])
    for line in lines[index + 1 :]:
        entry = loads(line)
        entry["sequence"] -= 1
        entry["prior_log_digest"] = sha256(incomplete_log).hexdigest()
        incomplete_log += dumps(entry).encode() + b"\n"
    missing_action = publish_fixture(
        repo,
        completed_snapshot,
        {event_path: incomplete_log},
        "fixture-missing-terminal-action",
    )
    rejected = cli(tmp_path, "signoff", *args)
    assert rejected["local"] == "refused", rejected
    assert "The exact closeout batch cannot be reconstructed." in rejected["evidence"]
    assert repo.tip() == missing_action

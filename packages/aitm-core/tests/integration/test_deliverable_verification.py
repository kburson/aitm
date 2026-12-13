"""Native installed-path scaffold for the branchless execution prerequisite."""

from dataclasses import replace
from datetime import datetime
from hashlib import sha256
from json import dumps, loads
from pathlib import Path

import pytest

from aitm_core.documents import canonicalize
from aitm_core.events import core_reducers, fold
from aitm_core.models.attempts import AttemptStarted, ClockChanged
from aitm_core.models.binding import Binding
from aitm_core.models.common import LocalOutcome, PublicationOutcome
from aitm_core.models.documents import DocumentSchema
from aitm_core.models.lifecycle import Deliverable, DocumentAcceptance
from aitm_core.models.operations import story_event_path
from aitm_core.relationships import EventContext
from aitm_core.rules.trips import _append
from aitm_core.services import preflight_policy
from aitm_core.setup.init import _record_installation
from aitm_core.setup.journal import state_directory
from aitm_core.store.objects import Repository
from aitm_core.verification import run as verification_run
from tests.integration.test_c08 import (
    DEFAULT,
    PLANNING,
    WORKFLOW,
    commit_file,
    git,
)
from tests.integration.test_c08 import topology as topology
from tests.integration.test_c16 import cli
from tests.integration.test_c22 import OWNER, STAMP
from tests.integration.test_c28 import PROFILE
from tests.unit.test_c15 import graduated

STORY = 16
ATTEMPT = "spike-attempt"
SESSION = "spike-author"
CHECK_ID = "verify-report"
FAIL_COMMAND = "uv run python -c 'raise SystemExit(7)'"
ARTIFACT = ".aitm/stories/000/16/attachments/research.txt"
PLAN = ".aitm/stories/000/16/plan/accepted.md"
EVENTS = story_event_path(STORY)
NATIVE = Path(__file__).with_name("spike_fixture")


def code_heads(root):
    rows = git(root, "for-each-ref", "--format=%(refname) %(objectname)", "refs/heads")
    return tuple(row for row in rows.splitlines() if row.split()[0] != PLANNING)


def planning_write(topology, path, data):
    git(topology.planning, "pull", "-q", "--ff-only", "origin", PLANNING)
    return topology.advance_planning(path, data)


def publish_research_baseline(topology):
    commit_file(topology.code, WORKFLOW, PROFILE)
    settings = (topology.code / ".aitm.toml").read_bytes()
    commit_file(
        topology.code,
        ".aitm.toml",
        settings.replace(b'prepare_network = "deny"', b'prepare_network = "allow"'),
    )
    for filename in ("pyproject.toml", "uv.lock", "check_spike.py"):
        (topology.code / filename).write_bytes((NATIVE / filename).read_bytes())
    git(topology.code, "add", "pyproject.toml", "uv.lock", "check_spike.py")
    git(topology.code, "commit", "-qm", "Freeze locked Spike research baseline")
    git(topology.code, "push", "-q", "origin", f"HEAD:{DEFAULT}")
    return git(topology.code, "rev-parse", "HEAD")


def seed_spike(topology, command, *, declaration=True):
    started = loads(graduated())
    started["data"].update(
        kind="spike",
        initial_state={
            "workflow_id": "project",
            "revision": sha256(PROFILE).hexdigest(),
            "state_id": "dev",
            "label": "Implement",
        },
    )
    raw = dumps(started).encode() + b"\n"
    planning_write(topology, EVENTS, raw)
    header = {"schema": "aitm.doc/v1", "story": STORY, "role": "plan"}
    if declaration:
        header["deliverable-checks"] = {
            "schema": "aitm.deliverable-checks/v1",
            "checks": [
                {"check_id": CHECK_ID, "command": command},
                {"check_id": "intentional-failure", "command": FAIL_COMMAND},
            ],
        }
    plan = b"---\n" + dumps(header).encode() + b"\n---\n# Research plan\n"
    planning_write(topology, PLAN, plan)
    artifact = (NATIVE / "research.txt").read_bytes()
    planning_write(topology, ARTIFACT, artifact)
    return plan, sha256(artifact).hexdigest()


def bind_spike(anchor, baseline, policy):
    root = anchor.repository.root
    state_directory(anchor.repository).mkdir(parents=True, exist_ok=True)
    _record_installation(anchor, policy.revision)
    tree = anchor.repository.read_tree(baseline).tree
    result = cli(
        root,
        "bind",
        str(STORY),
        "--deliverable",
        "--attempt",
        ATTEMPT,
        "--session",
        SESSION,
        "--session-namespace",
        "declared",
        "--session-provider",
        "fixture-author",
        "--path",
        ARTIFACT,
        "--commit",
        baseline,
        "--tree",
        tree,
    )
    assert result["local"] == "completed", result
    lease = Binding.model_validate_json(result["evidence"][0])
    assert lease.branch is None
    return replace(anchor, repository=Repository(Path(lease.worktree), PLANNING)), lease


def attest_fixture(topology, anchor, lease, policy, raw, plan, digest):
    identity = canonicalize(plan, DocumentSchema())
    accepted = DocumentAcceptance(
        role="plan",
        path=PLAN,
        canonical_version="aitm.authored-content/v1",
        canonical_digest=identity.canonical_sha256,
        raw_digest=identity.raw_sha256,
        review_refs=("fixture-accepted",),
        levels=("sar",),
        policy_digest=policy.source.digest,
        source_planning_sha=anchor.repository.tip().revision,
        plan_generation=1,
    )
    started = AttemptStarted(
        attempt=lease.attempt,
        generation=lease.generation,
        plan_generation=1,
        source=lease.source,
        binding=lease.identity,
        allowance_millis=120_000,
    )
    event = EventContext("spike-fixture", OWNER, STAMP, policy.source.digest)
    clock = ClockChanged(
        attempt=lease.attempt,
        generation=lease.generation,
        cause_event_id="spike-fixture:open:16",
        **{"from": None, "to": "active"},
        observed_at=datetime.fromisoformat(STAMP),
        used_millis=0,
    )
    deliverable = Deliverable(
        deliverable_id="research",
        path=ARTIFACT,
        raw_digest=digest,
        canonical_digest=digest,
        attempt=lease.attempt,
        source_snapshot=lease.source.commit,
    )
    batch = _append(
        event,
        fold(raw.splitlines(keepends=True), core_reducers()),
        raw,
        [
            ("core.doc.accepted", accepted, "plan"),
            ("core.attempt.started", started, "open"),
            ("core.attempt.clock.changed", clock, "clock"),
            ("core.deliverable.added", deliverable, "artifact"),
        ],
        include_null_data=True,
    )
    planning_write(topology, EVENTS, raw + b"\n".join(batch.records) + b"\n")
    return identity.canonical_sha256


def installed_request(topology, *, declaration=True):
    from aitm_core.models.verification import (
        DeliverableCapturePin,
        DeliverableVerificationSubject,
    )
    from aitm_core.verification.run import DeliverableExecutionRequest

    baseline = publish_research_baseline(topology)
    artifact_digest = sha256((NATIVE / "research.txt").read_bytes()).hexdigest()
    command = f"uv run python check_spike.py {ARTIFACT} {artifact_digest}"
    plan, digest = seed_spike(topology, command, declaration=declaration)
    anchor = topology.policy.installation
    policy = preflight_policy(anchor).policy
    assert policy is not None
    anchor, lease = bind_spike(anchor, baseline, policy)
    raw = anchor.repository.read_blobs(anchor.repository.tip().tree, (EVENTS,))[EVENTS]
    plan_digest = attest_fixture(topology, anchor, lease, policy, raw, plan, digest)
    assert preflight_policy(anchor).outcome == LocalOutcome.COMPLETED
    subject = DeliverableVerificationSubject(
        story=STORY,
        attempt=lease.attempt,
        binding=lease.identity,
        generation=lease.generation,
        source=lease.source,
        pin=DeliverableCapturePin(
            deliverable_id="research",
            path=ARTIFACT,
            raw_digest=digest,
            plan_digest=plan_digest,
        ),
        check_id=CHECK_ID,
        command=command,
    )
    return anchor, DeliverableExecutionRequest(subject=subject, session=SESSION), policy


def test_real_check_runs_under_current_branchless_spike_binding(topology):
    from aitm_core.verification.deliverable_receipts import (
        read_deliverable_verification_receipt,
    )

    anchor, request, policy = installed_request(topology)
    repository = anchor.repository
    git(repository.root, "checkout", "-q", "--detach", topology.old_code)
    local_check = repository.root / "check_spike.py"
    local_check.write_text("raise SystemExit(98)\n")
    git(repository.root, "add", "check_spike.py")
    local_check.write_text("raise SystemExit(99)\n")
    heads, head = code_heads(repository.root), git(repository.root, "rev-parse", "HEAD")
    assert head != request.subject.source.commit
    cold = verification_run.run_deliverable_verification(anchor, request)
    assert cold.command.local == LocalOutcome.UNAVAILABLE and cold.proof is None

    prepared = verification_run.prepare_deliverable_verification(anchor, request)
    assert prepared.local == LocalOutcome.COMPLETED, prepared.evidence
    result = verification_run.run_deliverable_verification(anchor, request)
    assert result.command.local == LocalOutcome.COMPLETED, result.command.evidence
    assert result.command.publication == PublicationOutcome.VERIFIED
    assert result.execution_id and result.proof

    # Reopen repository custody as a fresh reader.
    anchor = replace(anchor, repository=Repository(repository.root, PLANNING))
    assert (code_heads(repository.root), git(repository.root, "rev-parse", "HEAD")) == (
        heads,
        head,
    )
    snapshot = anchor.repository.tip()
    receipt = read_deliverable_verification_receipt(
        anchor,
        snapshot=snapshot,
        subject=request.subject,
        policy_digest=policy.source.digest,
        proof=result.proof,
    )
    assert receipt is not None and receipt.request.execution_id == result.execution_id
    assert receipt.selected_assurance == receipt.proven_assurance == "captured-export"
    logs = state_directory(repository) / "verification" / "runs" / result.execution_id
    assert (
        logs / "stdout.log"
    ).read_bytes() == f"{request.subject.pin.raw_digest}\n".encode()
    raw = repository.read_blobs(snapshot.tree, (EVENTS,))[EVENTS]
    story = fold(raw.splitlines(keepends=True), core_reducers())
    execution = (
        story.domains["attempts"].attempts[ATTEMPT].executions[result.execution_id]
    )
    assert [item.phase for item in execution] == [
        "prepared",
        "admitted",
        "started",
        "finished",
    ]

    duplicate = verification_run.run_deliverable_verification(anchor, request)
    assert (duplicate.execution_id, duplicate.proof) == (
        result.execution_id,
        result.proof,
    )
    assert repository.tip() == snapshot

    failure_request = request.model_copy(
        update={
            "subject": request.subject.model_copy(
                update={
                    "check_id": "intentional-failure",
                    "command": FAIL_COMMAND,
                }
            )
        }
    )
    failed = verification_run.run_deliverable_verification(anchor, failure_request)
    assert failed.command.local == LocalOutcome.REFUSED and failed.proof is None
    snapshot = repository.tip()
    raw = repository.read_blobs(snapshot.tree, (EVENTS,))[EVENTS]
    history = fold(raw.splitlines(keepends=True), core_reducers()).domains["attempts"]
    failed_checks = [
        rows[-1]
        for execution_id, rows in history.attempts[ATTEMPT].executions.items()
        if execution_id != result.execution_id
    ]
    (observed,) = failed_checks
    assert (observed.phase, observed.outcome) == ("finished", "failed")
    assert (
        read_deliverable_verification_receipt(
            anchor,
            snapshot=snapshot,
            subject=failure_request.subject,
            policy_digest=policy.source.digest,
            proof=observed.proof,
        )
        is None
    )

    (repository.root / ARTIFACT).write_text("Changed local deliverable.\n")
    refused = verification_run.run_deliverable_verification(anchor, request)
    assert refused.command.local != LocalOutcome.COMPLETED and refused.proof is None
    assert repository.tip() == snapshot


@pytest.mark.parametrize(
    "case", ["missing-check", "changed-command", "omitted-declaration"]
)
def test_unapproved_managed_check_cannot_start(topology, case):
    anchor, request, _policy = installed_request(
        topology,
        declaration=case != "omitted-declaration",
    )
    if case != "omitted-declaration":
        prepared = verification_run.prepare_deliverable_verification(anchor, request)
        assert prepared.local == LocalOutcome.COMPLETED, prepared.evidence

    if case == "missing-check":
        request = request.model_copy(
            update={
                "subject": request.subject.model_copy(update={"check_id": "unlisted"})
            }
        )
    if case == "changed-command":
        request = request.model_copy(
            update={
                "subject": request.subject.model_copy(
                    update={"command": "uv run python -V"}
                )
            }
        )

    class NoLaunch:
        def start(self, _launch, _stdout, _stderr):
            pytest.fail("unapproved command reached start")

    before = anchor.repository.tip()
    result = verification_run.run_deliverable_verification(
        anchor,
        request,
        process_runner=NoLaunch(),
    )
    assert result.command.local == LocalOutcome.REFUSED
    assert result.execution_id is None and result.proof is None
    assert anchor.repository.tip() == before

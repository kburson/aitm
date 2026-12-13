"""Qualify retained branchless runs with isolated catalog and disk custody."""

from dataclasses import dataclass
from hashlib import sha256
from json import dumps, loads
from pathlib import Path

import pytest
import rfc8785

from aitm_core.events import core_reducers, fold
from aitm_core.execution.admission import ExecutionRequest
from aitm_core.models.attempts import ExecutionRecorded, SourceSnapshot
from aitm_core.models.operations import story_event_path
from aitm_core.relationships import EventContext
from aitm_core.reviews.topology import Participant
from aitm_core.rules.trips import _append
from aitm_core.setup.journal import state_directory
from aitm_core.store.backend import Snapshot
from aitm_core.verification.receipts import VerificationReceipt
from tests.integration.test_c22 import OWNER, STAMP, with_attempt
from tests.support.c07 import PLANNING, installation
from tests.unit.test_c15 import graduated
from tests.unit.test_deliverable_checks import (
    CHECK,
    COMMAND,
    PLAN,
    POLICY,
    STORY,
    acceptance,
    authored_plan,
)

SOURCE = SourceSnapshot(commit="b" * 40, tree="c" * 40)
EVENTS = story_event_path(STORY)
ARTIFACT = ".aitm/stories/000/16/attachments/research.txt"
ARTIFACT_BYTES = b"Qualified research result.\n"
STDOUT = b"check passed\n"
STDERR = b"checker used fixture stderr\n"
ACTION = "core.deliverable.validate"
EXECUTOR = "core.managed-verification/v1"
SESSION = "writer"
BINDING = "fixture-binding"
ATTEMPT = "fixture-attempt"
RECEIPT_ARGS = (
    "/fixture/uv",
    "--no-config",
    "run",
    "--no-sync",
    "--offline",
    "--no-python-downloads",
    "--",
    "python",
    "check_spike.py",
    "research.txt",
)


@dataclass
class ReceiptCatalog:
    git_common: Path
    blobs: dict[str, bytes]
    ref: str = PLANNING

    def validate_ref_name(self, ref):
        assert ref in {"refs/heads/trunk", PLANNING}

    def _oid(self, oid):
        assert len(oid) == 40
        int(oid, 16)
        return oid

    def common_directory(self):
        return self.git_common

    def tip(self):
        return Snapshot("fixture-store", "1" * 40, "2" * 40)

    def read_tree(self, revision):
        assert revision == self.tip().revision
        return self.tip()

    def read_blobs(self, tree, paths):
        assert tree == self.tip().tree
        return {path: self.blobs.get(path) for path in paths}


def append(raw, operation, *rows):
    ctx = EventContext(operation, OWNER, STAMP, POLICY)
    state = fold(raw.splitlines(keepends=True), core_reducers())
    batch = _append(ctx, state, raw, list(rows), include_null_data=True)
    return raw + b"\n".join(batch.records) + b"\n"


def execution_history(raw, receipt, authority_store, authority_ref, terminal):
    request = receipt.request
    facts = ExecutionRecorded(
        attempt=request.attempt,
        generation=request.generation,
        execution_id=request.execution_id,
        request_id=request.request_id,
        action_key=request.action_key,
        executor=request.executor,
        authority_store=authority_store,
        authority_ref=authority_ref,
        expected_prior_version="1" * 40,
        source=request.candidate.source,
        candidate=request.candidate,
        phase="prepared",
    )
    admitted = facts.model_copy(
        update={"phase": "admitted", "proof": "planning:fixture"}
    )
    started = facts.model_copy(
        update={
            "phase": "started",
            "admission_commit": receipt.admission_commit,
            "proof": "launch-claim:fixture",
        }
    )
    raw = append(
        raw,
        f"admission-{request.execution_id}",
        ("core.execution.recorded", facts, "prepared"),
        ("core.execution.recorded", admitted, "admitted"),
    )
    raw = append(
        raw,
        f"claim-{request.execution_id}",
        ("core.execution.recorded", started, "started"),
    )
    if terminal:
        finished = started.model_copy(
            update={"phase": "finished", "proof": receipt.proof, "outcome": "passed"}
        )
        return append(
            raw,
            f"finish-{request.execution_id}",
            ("core.execution.recorded", finished, "observed"),
        )
    return raw


@pytest.fixture
def receipt_fixture(tmp_path):
    from aitm_core.models.evidence import (
        DeliverableCheckEffective,
        DeliverableSession,
        SessionStarted,
    )
    from aitm_core.models.lifecycle import Deliverable
    from aitm_core.models.verification import (
        CapturedInput,
        CaptureManifest,
        DeliverableArtifact,
        DeliverableCapturePin,
        DeliverableVerificationSubject,
    )

    def build(
        *,
        terminal=True,
        effective=True,
        superseded=False,
        authority_store="fixture-store",
        authority_ref=PLANNING,
        command=RECEIPT_ARGS,
        assurance="captured-export",
    ):
        plan = authored_plan(checks=[CHECK])
        accepted = acceptance(plan)
        artifact_digest = sha256(ARTIFACT_BYTES).hexdigest()
        repo = ReceiptCatalog(tmp_path, {PLAN: plan, ARTIFACT: ARTIFACT_BYTES})
        anchor = installation(repo, "0" * 40)
        pin = DeliverableCapturePin(
            deliverable_id="report",
            path=ARTIFACT,
            raw_digest=artifact_digest,
            plan_digest=accepted.canonical_digest,
        )
        subject = DeliverableVerificationSubject(
            story=STORY,
            attempt=ATTEMPT,
            binding=BINDING,
            generation=1,
            source=SOURCE,
            pin=pin,
            check_id=CHECK["check_id"],
            command=COMMAND,
        )
        manifest = CaptureManifest(
            authority_store="fixture-store",
            story=STORY,
            attempt=ATTEMPT,
            binding=BINDING,
            generation=1,
            branch=None,
            source=SOURCE,
            policy=SOURCE,
            policy_digest=POLICY,
            declarations=(),
            output_roots=(),
            entries=(
                CapturedInput(
                    path=ARTIFACT,
                    origin="extra",
                    digest=artifact_digest,
                    executable=False,
                ),
            ),
            deliverable=DeliverableArtifact(path=ARTIFACT, raw_digest=artifact_digest),
        )
        slot = sha256(
            rfc8785.dumps(
                ["fixture-store", PLANNING, POLICY, subject.model_dump(mode="json")]
            )
        ).hexdigest()
        request = ExecutionRequest(
            story=STORY,
            attempt=ATTEMPT,
            generation=1,
            binding=BINDING,
            session=SESSION,
            request_id=f"deliverable-check:{slot}:1",
            action_key=ACTION,
            executor=EXECUTOR,
            candidate={"source": SOURCE, "capture_manifest": manifest.digest},
            deliverable_subject=subject,
        )
        receipt = VerificationReceipt(
            request=request,
            admission_commit="4" * 40,
            source=SOURCE,
            capture_manifest=manifest.digest,
            policy_digest=POLICY,
            environment_identity="e" * 64,
            environment_inventory="f" * 64,
            selected_assurance=assurance,
            proven_assurance=assurance,
            command=command,
            result="passed",
            exit_code=0,
            stdout_sha256=sha256(STDOUT).hexdigest(),
            stderr_sha256=sha256(STDERR).hexdigest(),
        )
        initial = loads(graduated())
        initial["data"]["kind"] = "spike"
        raw = dumps(initial).encode() + b"\n"
        holder = SessionStarted(
            session=SESSION,
            generation=1,
            attempt=ATTEMPT,
            purpose="deliverable",
            binding=BINDING,
            worktree=str(tmp_path),
            branch=None,
            head=SOURCE.commit,
            allowed_paths=(ARTIFACT,),
            deliverable=DeliverableSession(
                authority_store="fixture-store",
                authority_ref=PLANNING,
                source=SOURCE,
                participant=Participant("declared", SESSION, "fixture-author"),
            ),
        )
        raw = append(
            raw,
            "holder",
            ("core.session.started", holder, "start"),
            ("core.doc.accepted", accepted, "plan"),
        )
        raw = with_attempt(raw, STORY)
        raw = append(
            raw,
            "register",
            (
                "core.deliverable.added",
                Deliverable(
                    deliverable_id=pin.deliverable_id,
                    path=ARTIFACT,
                    raw_digest=artifact_digest,
                    canonical_digest=artifact_digest,
                    attempt=ATTEMPT,
                    source_snapshot=SOURCE.commit,
                ),
                "report",
            ),
        )
        raw = execution_history(raw, receipt, authority_store, authority_ref, terminal)
        if terminal and effective:
            marker = DeliverableCheckEffective(
                attempt=ATTEMPT,
                generation=1,
                binding=BINDING,
                execution_id=request.execution_id,
                slot_digest=slot,
                ordinal=1,
                admission_commit=receipt.admission_commit,
                capture_manifest=manifest.digest,
                receipt_proof=receipt.proof,
                policy_digest=POLICY,
            )
            raw = append(
                raw,
                "effect",
                ("core.deliverable.check-effective", marker, "qualified"),
            )
        if superseded:
            next_request = request.model_copy(
                update={"request_id": f"deliverable-check:{slot}:2"}
            )
            next_receipt = receipt.model_copy(update={"request": next_request})
            raw = execution_history(
                raw, next_receipt, authority_store, authority_ref, False
            )
        repo.blobs[EVENTS] = raw
        directory = (
            state_directory(repo) / "verification" / "runs" / request.execution_id
        )
        directory.parent.mkdir(parents=True, mode=0o700)
        directory.mkdir(mode=0o700)
        (directory / "stdout.log").write_bytes(STDOUT)
        (directory / "stderr.log").write_bytes(STDERR)
        receipt.retain(directory / "receipt.json", manifest)
        return anchor, subject, receipt, directory

    return build


def read(anchor, subject, receipt, *, proof=None):
    from aitm_core.verification.deliverable_receipts import (
        read_deliverable_verification_receipt,
    )

    return read_deliverable_verification_receipt(
        anchor,
        snapshot=anchor.repository.tip(),
        subject=subject,
        policy_digest=POLICY,
        proof=receipt.proof if proof is None else proof,
    )


def test_positive_lookup_reads_current_catalog_and_exact_logs(receipt_fixture):
    anchor, subject, receipt, _directory = receipt_fixture()
    assert read(anchor, subject, receipt) == receipt


@pytest.mark.parametrize(
    "filename", ["stdout.log", "stderr.log", "manifest.json", "receipt.json"]
)
def test_retained_file_drift_cannot_qualify(receipt_fixture, filename):
    anchor, subject, receipt, directory = receipt_fixture()
    path = directory / filename
    path.write_bytes(path.read_bytes() + b" drift")
    assert read(anchor, subject, receipt) is None


@pytest.mark.parametrize(
    "changes",
    [
        {"terminal": False},
        {"authority_store": "foreign-store"},
        {"authority_ref": "refs/heads/foreign"},
        {"command": (*RECEIPT_ARGS[:-1], "substituted.txt")},
    ],
    ids=["missing-finish", "wrong-store", "wrong-ref", "actual-command-substitution"],
)
def test_authority_or_executed_command_mismatch_refuses(receipt_fixture, changes):
    anchor, subject, receipt, _directory = receipt_fixture(**changes)
    assert read(anchor, subject, receipt) is None


@pytest.mark.parametrize(
    "updates",
    [
        {"check_id": "a-different-check"},
        {"generation": 2},
        {"binding": "a-different-holder"},
        {"command": "uv run python different.py"},
    ],
)
def test_proof_cannot_be_substituted_across_subjects(receipt_fixture, updates):
    anchor, subject, receipt, _directory = receipt_fixture()
    assert read(anchor, subject.model_copy(update=updates), receipt) is None


def test_unknown_proof_never_resolves_existing_catalog_run(receipt_fixture):
    anchor, subject, receipt, _directory = receipt_fixture()
    assert (
        read(anchor, subject, receipt, proof=f"verification-receipt:{'1' * 64}") is None
    )


def test_observed_pass_without_effective_marker_remains_unqualified_after_restart(
    receipt_fixture,
):
    anchor, subject, receipt, _directory = receipt_fixture(effective=False)
    assert read(anchor, subject, receipt) is None
    reopened = ReceiptCatalog(
        anchor.repository.git_common, dict(anchor.repository.blobs)
    )
    replacement = installation(reopened, "0" * 40)
    assert read(replacement, subject, receipt) is None


def test_older_effective_marker_cannot_qualify_after_newer_admission(receipt_fixture):
    anchor, subject, receipt, _directory = receipt_fixture(superseded=True)
    assert read(anchor, subject, receipt) is None


def test_ordinary_code_retained_wire_is_byte_compatible(tmp_path):
    from aitm_core.models.verification import CaptureManifest
    from aitm_core.verification.receipts import read_retained_capture

    expected_capture = (
        "c49854538d178fcd2cec71bb0ec9d7a2f4812a8623a30f444b83e14872189f9f"
    )
    expected_proof = "verification-receipt:032a30983388ef35f4a50c4a3ff189760311580aa69c66eac10b0a523f995df9"
    repo = ReceiptCatalog(tmp_path, {})
    manifest = CaptureManifest(
        authority_store="fixture-store",
        story=STORY,
        attempt=ATTEMPT,
        binding=BINDING,
        generation=1,
        branch="refs/heads/verification",
        source=SOURCE,
        policy=SOURCE,
        policy_digest=POLICY,
        declarations=(),
        output_roots=(),
        entries=(),
    )
    request = ExecutionRequest(
        story=STORY,
        attempt=ATTEMPT,
        generation=1,
        binding=BINDING,
        session=SESSION,
        request_id="legacy-check",
        action_key="core.verify.local-pre-push",
        executor=EXECUTOR,
        candidate={"source": SOURCE, "capture_manifest": manifest.digest},
    )
    receipt = VerificationReceipt(
        request=request,
        admission_commit="4" * 40,
        source=SOURCE,
        capture_manifest=manifest.digest,
        policy_digest=POLICY,
        environment_identity="e" * 64,
        environment_inventory="f" * 64,
        selected_assurance="captured-export",
        proven_assurance="captured-export",
        command=RECEIPT_ARGS,
        result="passed",
        exit_code=0,
        stdout_sha256=sha256(STDOUT).hexdigest(),
        stderr_sha256=sha256(STDERR).hexdigest(),
    )
    assert manifest.digest == expected_capture
    assert receipt.proof == expected_proof
    directory = state_directory(repo) / "verification" / "runs" / request.execution_id
    directory.mkdir(parents=True, mode=0o700)
    assert receipt.retain(directory / "receipt.json", manifest) == expected_proof
    finished = ExecutionRecorded(
        attempt=ATTEMPT,
        generation=1,
        execution_id=request.execution_id,
        request_id=request.request_id,
        action_key=request.action_key,
        executor=request.executor,
        authority_store="fixture-store",
        authority_ref=PLANNING,
        expected_prior_version="1" * 40,
        source=SOURCE,
        candidate=request.candidate,
        phase="finished",
        admission_commit=receipt.admission_commit,
        outcome="passed",
        proof=expected_proof,
    )
    assert (
        read_retained_capture(repo, finished, story=STORY, policy=POLICY)
        == manifest.content
    )


def test_writer_only_effective_marker_is_not_shared_authority(
    receipt_fixture, monkeypatch
):
    from dataclasses import replace
    from types import SimpleNamespace

    from aitm_core.models.common import LocalOutcome
    from aitm_core.verification import deliverable_receipts

    local, subject, receipt, _directory = receipt_fixture()
    anchor = replace(
        local, store=local.store.model_copy(update={"planning_remote": "origin"})
    )
    current = local.repository.tip().revision
    shared = SimpleNamespace(valid_tip="0" * 40)

    def cached(installation, *, cached):
        assert installation == anchor and cached
        return SimpleNamespace(
            outcome=LocalOutcome.COMPLETED,
            policy=SimpleNamespace(source=SimpleNamespace(digest=POLICY)),
            views=SimpleNamespace(
                shared=shared, planning=SimpleNamespace(observed_commit=current)
            ),
        )

    monkeypatch.setattr(deliverable_receipts, "preflight_policy", cached)
    assert read(anchor, subject, receipt) is None
    shared.valid_tip = current
    assert read(anchor, subject, receipt) == receipt


@pytest.mark.parametrize(
    "profile",
    [
        ("/usr/bin/sandbox-exec", "-p", "profile"),
        ("/usr/bin/bwrap", "--die-with-parent", "--chdir", "/capture/source", "--"),
    ],
)
def test_contained_retained_receipt_validates_wrapped_managed_argv(
    receipt_fixture, profile
):
    anchor, subject, receipt, _directory = receipt_fixture(
        command=(*profile, *RECEIPT_ARGS), assurance="contained"
    )
    assert read(anchor, subject, receipt) == receipt


def test_contained_receipt_cannot_claim_bare_export_argv(receipt_fixture):
    anchor, subject, receipt, _directory = receipt_fixture(assurance="contained")
    assert read(anchor, subject, receipt) is None

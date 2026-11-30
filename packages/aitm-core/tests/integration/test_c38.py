"""Exercise the installed managed proof, Review command and shared planning CAS."""

from dataclasses import replace
from hashlib import sha256
from json import dumps, loads
from pathlib import Path
from types import SimpleNamespace

import pytest

from aitm_core.cli.lifecycle import handle as transition
from aitm_core.cli.review_source import handle as review_command
from aitm_core.models.attempts import SourceSnapshot
from aitm_core.models.common import LocalOutcome, PublicationOutcome
from aitm_core.relationships import read_graph
from aitm_core.reviews import activation
from aitm_core.services import ServicePorts, preflight_policy
from aitm_core.store.binding_history import prepare_claim
from aitm_core.store.git_backend import _Record, _record_path
from aitm_core.store.workspace import BindingConflict, BindRequest, Workspace
from aitm_core.verification.guards import (
    CandidateVerification,
    HostedCandidate,
    LocalCandidateProof,
    VerificationBasis,
)
from aitm_core.verification.receipts import VerificationReceipt
from tests.integration.test_c08 import (
    DEFAULT,
    PLANNING,
    commit_file,
    configured_settings,
    git,
)
from tests.integration.test_c08 import topology as topology
from tests.integration.test_c16 import cli
from tests.integration.test_c32 import installed_attempt, overrun_activity
from tests.integration.test_c34 import captured_project
from tests.integration.test_c34 import wheel_origin as wheel_origin


def test_effective_review_is_published_with_clock_and_stop_precedence(
    topology, tmp_path, monkeypatch, wheel_origin
):
    target = {"repository": "fixtures/core", "ref": "refs/heads/trunk"}
    installation, binding = installed_attempt(
        topology,
        participant_args=(
            "--session-namespace",
            "fixture",
            "--session-provider",
            "codex",
        ),
        delivery_target=target,
    )
    root = Path(binding.worktree)
    git(root, "switch", "-q", "verification")
    _, url, _ = wheel_origin
    captured_project(root, tmp_path, url)
    (root / "verify.py").write_bytes(
        b"import fixture_dep\nassert fixture_dep.VALUE == 41\n"
    )
    git(root, "add", "verify.py")
    git(root, "commit", "-qm", "[#16] Verify prepared inputs")
    config = (
        configured_settings(topology.genesis)
        .replace("uv run pytest", "uv run python verify.py")
        .replace('prepare_network = "deny"', 'prepare_network = "allow"')
    )
    commit_file(topology.code, ".aitm.toml", config.encode())
    git(topology.code, "push", "-q", "origin", f"HEAD:{DEFAULT}")
    policy = preflight_policy(installation).policy
    assert policy is not None
    coordinates = (
        "--binding",
        binding.identity,
        "--generation",
        str(binding.generation),
        "--session",
        binding.session,
    )
    prepared = cli(root, "test", "prepare", "16", *coordinates)
    assert prepared["local"] == "completed", prepared
    tested = cli(root, "test", "16", *coordinates)
    assert tested["local"] == "completed", tested
    receipt_path = Path(loads(tested["evidence"][0])["receipt"])
    receipt = VerificationReceipt.model_validate_json(receipt_path.read_bytes())
    candidate = receipt.request.candidate
    hosted = HostedCandidate(
        target["repository"],
        123,
        target["ref"],
        binding.source.commit,
        candidate.source,
        candidate.source,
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
    checks = []

    def hosted_check(subject):
        checks.append(subject)
        return hosted, "passed"

    ports = ServicePorts(
        candidate_verification=CandidateVerification(
            lambda _call: basis,
            lambda _basis: LocalCandidateProof(
                16,
                binding.attempt,
                binding.generation,
                candidate,
                policy.source.digest,
                "passed",
            ),
            hosted_check,
        )
    )
    folder = tmp_path / "review-bundle"
    folder.mkdir()
    evidence = folder / "review.json"
    identity = folder / "identities.json"
    response = folder / "answer.md"
    answer = b"Independent effective review.\n"
    author = {"namespace": "fixture", "session": binding.session, "provider": "codex"}
    reviewer = {"namespace": "fixture", "session": "reviewer", "provider": "grok"}
    identity.write_text(
        dumps(
            {
                "evidence": "observed fixture sessions",
                "bindings": [
                    {
                        "participant": author,
                        "session_id": "author",
                        "provider_family": "openai",
                    },
                    {
                        "participant": reviewer,
                        "session_id": "reviewer",
                        "provider_family": "xai",
                    },
                ],
            }
        )
    )
    envelope = {
        "schema": "aitm.source-review/v1",
        "story": 16,
        "attempt": binding.attempt,
        "generation": binding.generation,
        "implementations": [author],
        "source": {
            "kind": "code",
            "repository": hosted.repository,
            "scope": hosted.target,
            "base": hosted.base,
            "head": candidate.source.commit,
            "tree": candidate.source.tree,
            "input_manifest": candidate.capture_manifest,
        },
        "reviewer": {
            "participant": reviewer,
            "host": "host",
            "model": "model",
            "effort": "high",
            "provenance": "observed fixture sessions",
        },
        "assurance": "declared-manual",
        "adapter_version": "1",
        "reviewed_at": None,
        "responses": [{"path": "answer.md", "digest": sha256(answer).hexdigest()}],
    }
    monkeypatch.chdir(root)

    def review(record_id, verdict, *, selected=ports, findings=(), **updated):
        evidence.write_text(
            dumps(
                {
                    **envelope,
                    "record_id": record_id,
                    "verdict": verdict,
                    "findings": findings,
                    **updated,
                }
            )
        )
        return review_command(
            ("review", verdict),
            (
                "--story",
                "16",
                "--evidence",
                str(evidence),
                "--identity-map",
                str(identity),
                *coordinates,
            ),
            ports=selected,
        )

    repo = installation.repository

    def state():
        return read_graph(repo, repo.tip()).states[16].domains

    before = repo.tip()
    assert review("pass-1", "pass").local == LocalOutcome.UNAVAILABLE
    response.write_bytes(answer)
    unavailable = review("pass-1", "pass", selected=ServicePorts())
    assert unavailable.local == LocalOutcome.UNAVAILABLE, unavailable
    same_session = review(
        "pass-1", "pass", reviewer={**envelope["reviewer"], "participant": author}
    )
    assert same_session.local == LocalOutcome.REFUSED, same_session
    identity_map = identity.read_bytes()
    identity.write_text(dumps({"evidence": "unmapped", "bindings": []}))
    unknown = review("pass-1", "pass")
    assert unknown.local == LocalOutcome.REFUSED and "unknown" in unknown.evidence[0], (
        unknown
    )
    identity.write_bytes(identity_map)
    stale = review("pass-1", "pass", source={**envelope["source"], "base": "f" * 40})
    assert stale.local == LocalOutcome.REFUSED, stale
    manifest_path = receipt_path.with_name("manifest.json")
    canonical_manifest = manifest_path.read_bytes()
    manifest_path.write_bytes(canonical_manifest + b" ")
    mismatch = review("pass-1", "pass")
    manifest_path.write_bytes(canonical_manifest)
    assert (
        mismatch.local == LocalOutcome.UNAVAILABLE and "capture" in mismatch.evidence[0]
    ), mismatch
    assert repo.tip() == before
    early = review("pass-1", "pass")
    assert (early.local, early.publication) == (
        LocalOutcome.COMPLETED,
        PublicationOutcome.VERIFIED,
    ), early
    assert state()["attempts"].attempts[binding.attempt].clock_mode == "active"
    assert state()["evidence"].reviews["pass-1"].verdict == "pass"
    assert not state()["evidence"].effective_reviews
    assert not checks

    manifest_path.write_bytes(canonical_manifest + b" ")
    try:
        without_exact_capture = transition(
            ("promote",), ("16", *coordinates), ports=ports
        )
        assert without_exact_capture.local == LocalOutcome.REFUSED
        path = _record_path(without_exact_capture.operation_id)
        record = _Record.model_validate_json(
            repo.read_blobs(repo.tip().tree, (path,))[path]
        )
        (missed,) = (
            guard
            for guard in record.guards
            if guard.guard == "core.dev.review-candidate-current"
        )
        assert missed.code == "unavailable:candidate-capture-unavailable"
        assert state()["lifecycle"].workflow_state.state_id == "dev"
        assert not checks
    finally:
        manifest_path.write_bytes(canonical_manifest)

    entered = transition(("promote",), ("16", *coordinates), ports=ports)
    assert (entered.local, entered.publication) == (
        LocalOutcome.COMPLETED,
        PublicationOutcome.VERIFIED,
    ), entered
    guards = state()["evidence"].facts["core.guard.evaluated"]
    source_guard = next(
        row.payload
        for row in guards
        if row.payload.guard == "core.dev.review-candidate-current" and row.payload.ok
    )
    evidence_source = source_guard.source_commits
    assert evidence_source.baseline == binding.source
    assert evidence_source.candidate == candidate.source
    assert evidence_source.commits == (candidate.source.commit,)
    admission = next(
        row.payload.candidate_admission
        for row in guards
        if row.payload.guard == "core.dev.review-candidate-current" and row.payload.ok
    )
    assert admission.attempt == binding.attempt
    assert admission.generation == binding.generation
    assert admission.candidate == candidate
    assert admission.execution_proof == receipt.proof
    assert admission.pull_request == hosted.pull_request
    assert admission.hosted_tested == hosted.tested
    mixed_hosted = replace(
        hosted, tested=hosted.tested.model_copy(update={"tree": "d" * 40})
    )
    mixed_ports = replace(
        ports,
        candidate_verification=replace(
            ports.candidate_verification,
            basis=lambda _: replace(basis, hosted=mixed_hosted),
            hosted=lambda subject: (subject, "passed"),
        ),
    )
    mismatched = review("pass-1", "pass", selected=mixed_ports)
    assert mismatched.local == LocalOutcome.UNAVAILABLE, mismatched
    assert "changed since Review admission" in str(mismatched.evidence)
    assert not state()["evidence"].effective_reviews
    original_mutate = activation.mutate
    injected = []

    def concurrent_edit(installation, operation, expected, **kwargs):
        if operation.intent.kind == "review.reconcile" and not injected:
            git(topology.planning, "pull", "-q", "--ff-only", "origin", PLANNING)
            injected.append(
                topology.advance_planning(
                    ".aitm/README.md", b"Concurrent planning edit.\n"
                )
            )
        return original_mutate(installation, operation, expected, **kwargs)

    monkeypatch.setattr(activation, "mutate", concurrent_edit)
    applied = review("pass-1", "pass")
    assert (applied.local, applied.publication) == (
        LocalOutcome.COMPLETED,
        PublicationOutcome.VERIFIED,
    ), applied
    assert injected and checks.count(hosted) >= 3
    effective = state()["evidence"].effective_reviews["pass-1"]
    assert effective.generation == binding.generation
    assert effective.activation_capture == candidate.capture_manifest
    stopped_tip = repo.tip()
    request = BindRequest(
        installation,
        binding.scope,
        binding.purpose,
        "successor",
        attempt=binding.attempt,
        branch=binding.branch,
        source=binding.source,
        branch_mode="refactor",
    )
    successor = binding.model_copy(
        update={
            "session": request.session,
            "generation": binding.generation + 1,
            "planning": SourceSnapshot(
                commit=stopped_tip.revision, tree=stopped_tip.tree
            ),
        }
    )
    with pytest.raises(BindingConflict, match="active implementation attempt"):
        prepare_claim(
            Workspace(installation),
            request,
            successor,
            binding,
            "fixture-rebound",
            None,
        )
    assert repo.tip() == stopped_tip
    assert state()["attempts"].attempts[binding.attempt].clock_mode == "review-stopped"
    assert review("pass-1", "pass").local == LocalOutcome.COMPLETED
    assert len(state()["evidence"].facts["core.review.activated"]) == 1

    finding = {"finding_id": "required", "required": True, "disposition": "open"}
    changes = review("changes-1", "changes", findings=(finding,))
    assert changes.local == LocalOutcome.COMPLETED, changes
    assert not state()["evidence"].effective_reviews
    assert state()["attempts"].attempts[binding.attempt].clock_mode == "active"
    assert review("pass-2", "pass").local == LocalOutcome.REFUSED

    overrun = overrun_activity(
        SimpleNamespace(
            session=binding.session,
            attempt=binding.attempt,
            generation=binding.generation,
            binding=binding.identity,
        )
    )
    stop_ports = replace(ports, activity_observations=lambda _request: overrun)
    stopped = review(
        "pass-2",
        "pass",
        selected=stop_ports,
        findings=({**finding, "disposition": "resolved"},),
    )
    assert stopped.local == LocalOutcome.REFUSED, stopped
    final = state()
    assert final["evidence"].reviews["pass-2"].verdict == "pass"
    assert not final["evidence"].effective_reviews
    assert (
        final["evidence"].facts["core.trip.recorded"][-1].payload.cause == "time-limit"
    )
    assert final["attempts"].attempts[binding.attempt].clock_mode == "terminal-closed"

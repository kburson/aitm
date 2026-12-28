"""Exercise the installed managed proof, Review command and shared planning CAS."""

from dataclasses import replace
from hashlib import sha256
from json import dumps, loads
from pathlib import Path
from types import SimpleNamespace

import pytest

from aitm_core.cli.deliver import handle as deliver_command
from aitm_core.cli.lifecycle import handle as transition
from aitm_core.delivery.observe import DeliveryObservation
from aitm_core.delivery.record import delivery_proof_path, read_delivery_proof
from aitm_core.models.config import DeliveryTarget
from aitm_core.cli.review_source import handle as review_command
from aitm_core.models.attempts import SourceSnapshot
from aitm_core.models.common import LocalOutcome, PublicationOutcome
from aitm_core.relationships import read_graph
from aitm_core.reviews import activation
from aitm_core.services import ServicePorts, preflight_policy
from aitm_core.store.binding_history import prepare_claim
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


def test_composed_binding_capture_review_git_delivery_and_cold_signoff(
    topology, tmp_path, monkeypatch, wheel_origin
):
    target = {"repository": topology.policy.installation.code_repository, "ref": "refs/heads/trunk"}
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
    commit_file(
        root, "verify.py", b"import fixture_dep\nassert fixture_dep.VALUE == 41\n"
    )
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
        policy.revision,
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

    entered = transition(("promote",), ("16", *coordinates), ports=ports)
    assert (entered.local, entered.publication) == (
        LocalOutcome.COMPLETED,
        PublicationOutcome.VERIFIED,
    ), entered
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

    previous = git(topology.code, "rev-parse", DEFAULT)
    assert previous == hosted.base
    git(topology.code, "fetch", "-q", str(root), "refs/heads/verification")
    assert git(topology.code, "rev-parse", "FETCH_HEAD") == candidate.source.commit
    base = git(topology.code, "merge-base", previous, "FETCH_HEAD")
    git(topology.code, "merge", "-q", "--no-ff", "--no-edit", "FETCH_HEAD")
    result, first, second = git(topology.code, "show", "-s", "--format=%H %P").split()
    assert (first, second) == (previous, candidate.source.commit)
    git(topology.code, "push", "-q", "origin", f"HEAD:{DEFAULT}")

    def positive(target, remote):
        assert target == DeliveryTarget(repository=hosted.repository, ref=DEFAULT)
        assert remote == installation.code_remote
        assert git(root, "ls-remote", remote, target.ref).split() == [result, target.ref]
        ref, first_parent, second_parent = git(
            topology.code, "show", "-s", "--format=%H %P", target.ref
        ).split()
        assert (ref, first_parent, second_parent) == (result, previous, candidate.source.commit)
        return DeliveryObservation(
            target=target, previous=first_parent, result=ref, method="merge",
            authority=remote, proof_refs=(f"fixture-actual-provider:{ref}",),
        )

    observed = deliver_command(
        ("deliver",),
        ("--story", "16", "--review", "pass-1", "--merge-base", base, "--method", "merge", *coordinates),
        ports=replace(ports, ordinary_delivery_observation=positive),
    )
    assert (observed.local, observed.publication) == (LocalOutcome.COMPLETED, PublicationOutcome.VERIFIED), observed
    retained = state()["evidence"].facts["core.delivery.verified"][-1].payload
    assert retained.source == candidate.source and retained.result_ref == result
    path = delivery_proof_path(16, retained.receipt_digest)
    proof_bytes = repo.read_blobs(repo.tip().tree, (path,))[path]
    delivery = read_delivery_proof(proof_bytes, retained)
    assert delivery.review.activation_capture == candidate.capture_manifest
    assert delivery.ordered_parents == (previous, candidate.source.commit)

    retro = root / ".aitm/stories/000/16/retro/aggregate.md"
    retro.parent.mkdir(parents=True, exist_ok=True)
    retro.write_text("# Aggregate retrospective\n\nExact authored proof survived process restart.\n")
    args = ("16", "--retro", retro.relative_to(root).as_posix(), "--confidence", "4", *coordinates)
    # A separate process reconstructs the complete authority from the durable store.
    closed = cli(root, "signoff", *args)
    assert (closed["local"], closed["publication"]) == ("completed", "verified"), closed
    committed = repo.tip()
    cached = cli(root, "signoff", *args)
    assert cached["local"] == "completed" and repo.tip() == committed, cached
    assert state()["lifecycle"].workflow_state.state_id == "closed"
    assert read_graph(repo, committed).stories[16].transitions[-1].disposition == "delivered"
    assert state()["attempts"].attempts[binding.attempt].clock_mode == "terminal-closed"
    print("Verified actual Git and locked verification, exact source review, positive ordinary delivery, and cold sign-off through one retained attempt.")

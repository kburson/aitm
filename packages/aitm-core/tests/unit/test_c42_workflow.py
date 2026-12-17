"""Exercise durable signoff through the installed routes with seeded Git facts."""

from functools import partial
from hashlib import sha256
from json import dumps, loads

import pytest

from aitm_core import signoff as closeout
from aitm_core.cli import evidence, lifecycle
from aitm_core.cli.evidence import handle
from aitm_core.cli.lifecycle import handle as transition
from aitm_core.delivery.record import delivery_proof_path, read_delivery_proof
from aitm_core.evidence import EvidenceRequirement
from aitm_core.ext.api import CapabilitySlot, Extension
from aitm_core.models.attempts import SourceSnapshot
from aitm_core.models.common import LocalOutcome
from aitm_core.models.config import DeliveryTarget
from aitm_core.models.evidence import CandidateAdmissionEvidence
from aitm_core.models.operations import story_event_path
from aitm_core.relationships import EventContext, read_graph
from aitm_core.rules.trips import current_attempt
from aitm_core.services import ServicePorts, preflight_policy
from aitm_core.setup.init import _record_installation
from aitm_core.verification.guards import (
    CandidateVerification,
    HostedCandidate,
    LocalCandidateProof,
    VerificationBasis,
)
from tests.integration.test_c22 import OWNER, STAMP
from tests.integration.test_c28 import PROFILE
from tests.integration.test_c42 import (
    append_fixture,
    publish_fixture,
    seed_activated_review,
    seed_managed_run,
    seed_related_expansion,
    superseding_managed_run,
)
from tests.support.c07 import DEFAULT, WORKFLOW, installation, settings_at
from tests.support.c41 import _seed_binding
from tests.support.replay import VERIFICATION, ReplayRepository
from tests.support.replay import replay_commands as replay_commands


@pytest.mark.parametrize(
    "defect",
    [
        None,
        "pending",
        "failed",
        "hosted-subject",
        "admitted-execution",
        "source-drift",
        "capture-drift",
        "missing-terminal-action",
        "preexisting-retro",
    ],
)
def test_signoff_is_atomic_and_cold_restart_replays_the_exact_result(
    replay_commands, tmp_path, monkeypatch, defect
):
    repo = ReplayRepository(tmp_path / "worktree")
    root = repo.root
    replay_commands.register(repo)
    cli = replay_commands.cli
    monkeypatch.setattr(evidence, "handle", partial(handle, ports=ServicePorts()))
    genesis = repo.genesis.revision
    settings = (
        settings_at(genesis)
        .replace("enabled = []", 'enabled = ["fixture"]')
        .replace('githost = "none"', 'githost = "github"')
    )
    configured_profile = PROFILE.replace(
        b'id = "closed"\nlabel = "Close"\n',
        b'id = "closed"\nlabel = "Close"\n'
        b'action = ["core.backlog.project", "fixture.audit.complete"]\n',
    )
    base = repo.create_commit(
        repo.tip_at(DEFAULT),
        {".aitm.toml": settings.encode(), WORKFLOW: configured_profile},
        "Configured closeout profile",
    )
    repo.refs[DEFAULT] = base.revision
    repo.base = base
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
    anchor = installation(repo, genesis)
    target = DeliveryTarget(repository=anchor.code_repository, ref="refs/heads/trunk")

    policy = preflight_policy(anchor).policy
    assert policy is not None
    _record_installation(anchor, policy.revision)
    binding = _seed_binding(repo, anchor, target, policy, profile=configured_profile)
    repo.refs[VERIFICATION] = base.revision
    repo.head = VERIFICATION
    repo.checkouts[root] = VERIFICATION
    candidate = repo._commit(
        base, {"feature.md": b"reviewed bytes\n"}, "[#16] Review candidate"
    )
    repo.available.add(candidate.revision)
    repo.refs[VERIFICATION] = candidate.revision
    source = SourceSnapshot(commit=candidate.revision, tree=candidate.tree)
    coordinates = (
        "--binding",
        binding.identity,
        "--generation",
        str(binding.generation),
        "--session",
        binding.session,
    )
    missing = cli(root, "evidence", "reconcile", "16", *coordinates)
    assert missing["pending"] == [EvidenceRequirement.MANAGED_RERUN.value]
    previous = repo.create_commit(
        base, {"untouched.md": b"target bytes\n"}, "Prior target"
    )
    repo.refs[DEFAULT] = previous.revision
    replay_commands.select(root)
    policy = preflight_policy(anchor).policy
    manifest, execution = seed_managed_run(repo, binding, source, policy)

    admission = CandidateAdmissionEvidence(
        attempt=binding.attempt,
        generation=binding.generation,
        candidate=execution.candidate,
        execution_id=execution.execution_id,
        execution_proof=execution.proof,
        pull_request=123,
        repository=target.repository,
        target=target.ref,
        base=previous.revision,
        hosted_tested=source,
    )

    hosted = HostedCandidate(
        target.repository, 123, target.ref, previous.revision, source, source
    )
    basis = VerificationBasis(
        16,
        binding.attempt,
        binding.generation,
        execution.candidate,
        policy.source.digest,
        "story-tagged",
        True,
        hosted,
    )
    candidate_verification = CandidateVerification(
        lambda _: basis,
        lambda _: LocalCandidateProof(
            16,
            binding.attempt,
            binding.generation,
            execution.candidate,
            policy.source.digest,
            "passed",
        ),
        lambda selected: (selected, "passed"),
    )

    source_observations = []
    capture_observations = []

    def source_observation(installation, selected, _policy):
        assert installation.repository is repo and selected.identity == binding.identity
        source_observations.append(selected.identity)
        if defect == "source-drift" and len(source_observations) == 2:
            return source.model_copy(update={"tree": "d" * 40})
        return source

    def applicable(installation, selected, _policy, capture):
        capture_observations.append(selected.identity)
        if defect == "capture-drift" and len(capture_observations) == 2:
            return False
        return (
            installation.repository is repo
            and selected.identity == binding.identity
            and capture == manifest
        )

    with monkeypatch.context() as patch:
        patch.setattr(lifecycle, "_source", source_observation)
        patch.setattr(lifecycle, "manifest_applicable", applicable)
        entered = transition(
            ("promote",),
            ("16", *coordinates),
            ports=ServicePorts(
                extension_declarations=(extension,),
                candidate_verification=candidate_verification,
            ),
        )
    if defect in {"source-drift", "capture-drift"}:
        assert entered.local == LocalOutcome.CONFLICT, entered
        assert any("changed before mutation" in item for item in entered.evidence)
        assert read_graph(repo, repo.tip()).stories[16].workflow_state.state_id == "dev"
        return
    assert entered.local == LocalOutcome.COMPLETED, "\n".join(entered.evidence)

    def append_run(*rows):
        current = repo.tip()
        graph = read_graph(repo, current)
        context = EventContext(
            f"newer-{rows[-1].phase}", OWNER, STAMP, policy.source.digest
        )
        raw = append_fixture(
            context,
            graph,
            16,
            [("core.execution.recorded", row, row.phase) for row in rows],
        )
        publish_fixture(repo, current, {story_event_path(16): raw}, context.operation)

    prepared, admitted, started, failed = superseding_managed_run(execution)
    if defect == "pending":
        append_run(prepared)
    if defect == "failed":
        append_run(prepared, admitted, started)
    activation_admission = admission
    if defect == "hosted-subject":
        activation_admission = admission.model_copy(
            update={
                "hosted_tested": SourceSnapshot(commit="a" * 40, tree="b" * 40),
            }
        )
    if defect == "admitted-execution":
        activation_admission = admission.model_copy(
            update={
                "execution_id": "different-execution",
                "execution_proof": "different-proof",
            }
        )
    seed_activated_review(
        repo,
        binding,
        policy,
        manifest,
        execution,
        target,
        previous.revision,
        candidate_admission=activation_admission,
    )
    if defect == "failed":
        append_run(failed)
    seed_related_expansion(repo, binding, policy)
    merged = repo.create_commit(
        previous, {"feature.md": b"reviewed bytes\n"}, "Ordinary merge"
    )
    repo.merge_parents[merged.revision] = candidate.revision
    repo.refs[DEFAULT] = merged.revision
    repo.head = DEFAULT
    repo.checkouts[root] = DEFAULT
    repo.reflog[:] = [
        (merged.revision, "merge verification: Merge made by the ort strategy."),
        (previous.revision, "commit: Prior target"),
    ]
    delivery = cli(
        root,
        "deliver",
        "--story",
        "16",
        "--review",
        "pass",
        "--merge-base",
        base.revision,
        "--method",
        "merge",
        *coordinates,
    )
    assert delivery["local"] == "completed", delivery
    retro = root / ".aitm/stories/000/16/retro/completion.md"
    retro.parent.mkdir(parents=True, exist_ok=True)
    retro.write_text(
        "# Retrospective\n\nThe verified candidate met the accepted plan.\n"
    )
    relative = retro.relative_to(root).as_posix()
    args = ("16", "--retro", relative, "--confidence", "4", *coordinates)
    exact_delivery_tip = repo.tip()
    if defect == "missing-terminal-action":
        refused = handle(("signoff",), args, ports=ServicePorts())
        assert refused.local == LocalOutcome.REFUSED, refused
        assert any(
            "Terminal action is unavailable" in item for item in refused.evidence
        )
        assert repo.tip() == exact_delivery_tip
        return
    if defect == "preexisting-retro":
        retained = retro.read_bytes()
        publish_fixture(
            repo, exact_delivery_tip, {relative: retained}, "prior-retrospective"
        )
        recorded = handle(("signoff",), args, ports=close_ports)
        assert recorded.local == LocalOutcome.COMPLETED, recorded
        assert repo.read_blobs(repo.tip().tree, (relative,))[relative] == retained
        return
    if defect is not None:
        reconciled = cli(root, "evidence", "reconcile", "16", *coordinates)
        reason = (
            EvidenceRequirement.MANAGED_RERUN
            if defect in {"pending", "failed"}
            else EvidenceRequirement.CANDIDATE
        )
        assert reconciled["pending"] == [reason.value], reconciled
        held = cli(root, "signoff", *args)
        assert held["local"] in {"refused", "unavailable"}, held
        assert repo.tip() == exact_delivery_tip
        assert repo.read_blobs(exact_delivery_tip.tree, (relative,))[relative] is None
        return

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
    proof = read_delivery_proof(exact_proof, verified_fact)
    assert proof is not None
    assert proof.previous_target == previous.revision
    assert proof.merge_base == base.revision
    assert proof.result == SourceSnapshot(commit=merged.revision, tree=merged.tree)
    assert proof.result.tree != admission.hosted_tested.tree
    assert proof.ordered_parents == (previous.revision, candidate.revision)
    assert proof.mapping[0].source == source
    assert set(repo.merge_checks) == {
        (previous.revision, candidate.revision, merged.tree)
    }
    assert all(not path.exists() for path in repo.scratch_roots)
    broken = publish_fixture(
        repo,
        exact_delivery_tip,
        {retained_path: exact_proof + b"\n"},
        "fixture-mixed-delivery",
    )
    held = cli(root, "signoff", *args, "--unverified")
    assert held["pending"] == [EvidenceRequirement.DELIVERY.value], held
    assert (
        repo.tip() == broken
        and repo.read_blobs(broken.tree, (relative,))[relative] is None
    )
    before = publish_fixture(
        repo, broken, {retained_path: exact_proof}, "fixture-restore-exact-delivery"
    )
    real_mutate = closeout.mutate

    def interrupted(*_args, **_kwargs):
        raise OSError("interrupted before CAS")

    with monkeypatch.context() as patch:
        patch.setattr(closeout, "mutate", interrupted)
        assert (
            handle(("signoff",), args, ports=close_ports).local
            == LocalOutcome.UNAVAILABLE
        )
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

    with monkeypatch.context() as patch:
        patch.setattr(closeout, "mutate", lost_ack)
        assert (
            handle(("signoff",), args, ports=close_ports).local
            == LocalOutcome.UNAVAILABLE
        )
    landed = repo.tip()
    assert landed != before and repo.parent(landed) == before.revision
    reloaded = replay_commands.restart(repo)
    assert reloaded is not repo and reloaded.tip() == landed
    restarted = cli(root, "signoff", *args)
    assert restarted["local"] == "completed", restarted
    assert cli(root, "signoff", *args)["operation_id"] == restarted["operation_id"]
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
    _assert_expansion_replay_requires_related_facts(
        repo, landed, restarted, graph, binding, retro, policy
    )
    retro.write_text("A later edit is a different closeout.\n")
    assert cli(root, "signoff", *args)["local"] == "refused"
    assert repo.tip() == landed
    retro.write_bytes(repo.read_blobs(landed.tree, (relative,))[relative])
    replayed = cli(
        root,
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
    rejected = cli(root, "signoff", *args)
    assert rejected["local"] == "refused", rejected
    assert "The exact closeout batch cannot be reconstructed." in rejected["evidence"]
    assert repo.tip() == missing_action


def _assert_expansion_replay_requires_related_facts(
    repo, landed, result, graph, binding, retro, policy
):
    from types import SimpleNamespace
    from unittest.mock import Mock

    import pytest

    identity = result["operation_id"]
    receipt_path = closeout._close_path(16, identity)
    receipt = closeout.CloseReceipt.model_validate_json(
        repo.read_blobs(landed.tree, (receipt_path,))[receipt_path]
    )
    request = closeout.RetroInput(
        story=16,
        path=receipt.retro,
        content=retro.read_bytes(),
        confidence=receipt.confidence,
        by=receipt.author,
    )
    parent_path = story_event_path(receipt.expansion_origin)
    signed_path = story_event_path(16)
    for related, message in [
        ({parent_path: None}, "resolution is missing"),
        (
            {parent_path: graph.logs[parent_path].splitlines(keepends=True)[0]},
            "resolution disagrees",
        ),
    ]:

        def read(tree, paths):
            if paths == (parent_path,):
                return related
            return repo.read_blobs(tree, paths)

        view = SimpleNamespace(
            policy=policy,
            story=16,
            repo=SimpleNamespace(read_blobs=Mock(side_effect=read)),
            snapshot=landed,
            raw=graph.logs[signed_path],
            life=graph.stories[16],
            binding=binding,
            attempt=current_attempt(graph.states[16]),
        )
        with pytest.raises(closeout.SignoffRefused, match=message):
            closeout._replay(view, request, identity)

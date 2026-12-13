from dataclasses import replace
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from aitm_core.machine.guards import GuardCall
from aitm_core.machine.obligations import HOSTED_DELIVERY
from aitm_core.machine.profile import WorkflowEdge
from aitm_core.verification.local_candidate import local_candidate_slot


def configured_slot():
    guard = HOSTED_DELIVERY.candidate_guard
    edge = WorkflowEdge.model_validate({"from": "dev", "to": "review"})
    installation = SimpleNamespace(code_remote=None, code_remote_ref=None)
    policy = SimpleNamespace(
        config=SimpleNamespace(providers=SimpleNamespace(githost="none"))
    )
    profile = SimpleNamespace(
        contract="core.hosted-delivery/v1",
        ordinary_edges=(edge,),
        states=(
            SimpleNamespace(id="dev", on_exit=(guard,)),
            SimpleNamespace(id="review", on_enter=(guard,)),
        ),
    )
    story = SimpleNamespace(
        kind="story", workflow_state=SimpleNamespace(state_id="dev")
    )
    return (
        installation,
        policy,
        profile,
        GuardCall(guard, 1, "onEnter", Mock(), story, edge, {}, "a" * 64),
    )


@pytest.mark.parametrize("phase", ["onExit", "onEnter"])
def test_local_candidate_selects_configured_review_slots(phase):
    installation, policy, profile, call = configured_slot()
    assert local_candidate_slot(
        installation, policy, profile, replace(call, phase=phase)
    )


@pytest.mark.parametrize(
    "mismatch",
    [
        "remote",
        "remote-ref",
        "hosted",
        "kind",
        "slot",
        "other-edge",
        "other-guard",
        "wrong-version",
        "undeclared",
    ],
)
def test_local_candidate_scope_refuses_unrelated_authority(mismatch):
    installation, policy, profile, call = configured_slot()
    match mismatch:
        case "remote":
            installation.code_remote = "origin"
        case "remote-ref":
            installation.code_remote_ref = "refs/heads/main"
        case "hosted":
            policy.config.providers.githost = "github"
        case "kind":
            call.story.kind = "spike"
        case "slot":
            call = replace(call, phase="edge")
        case "other-edge":
            call = replace(
                call, edge=WorkflowEdge.model_validate({"from": "dev", "to": "test"})
            )
        case "other-guard":
            call = replace(call, identifier="core.dev.source-current")
        case "wrong-version":
            call = replace(call, version=2)
        case "undeclared":
            profile.states[1].on_enter = ()
    assert not local_candidate_slot(installation, policy, profile, call)


def witness():
    from aitm_core.models.attempts import ExecutionCandidate, SourceSnapshot
    from aitm_core.models.evidence import LocalCandidateAdmissionEvidence

    return LocalCandidateAdmissionEvidence(
        attempt="attempt",
        generation=2,
        binding="binding",
        repository="repository",
        target="refs/heads/main",
        target_base=SourceSnapshot(commit="a" * 40, tree="b" * 40),
        branch="refs/heads/author",
        authority_store="local-store",
        authority_ref="refs/heads/planning",
        policy_digest="c" * 64,
        workflow_digest="d" * 64,
        policy_snapshot=SourceSnapshot(commit="a" * 40, tree="b" * 40),
        candidate=ExecutionCandidate(
            source=SourceSnapshot(commit="f" * 40, tree="e" * 40),
            capture_manifest="0" * 64,
        ),
        execution_id="1" * 64,
        admission_commit="2" * 40,
        execution_proof="verification-receipt:pending",
    )


@pytest.fixture
def local_proof():
    from aitm_core.models.evidence import SourceCommitEvidence
    from aitm_core.models.operations import ReadExpectation
    from aitm_core.verification.local_candidate import (
        LocalCandidateBasis,
        LocalVerificationEffect,
    )

    admitted = witness()
    effect = LocalVerificationEffect(
        admitted,
        Mock(),
        b"sealed capture",
        Mock(),
        ReadExpectation(path=".aitm/operations/record", digest="0" * 64),
    )
    commits = SourceCommitEvidence(
        baseline=admitted.target_base,
        candidate=admitted.candidate.source,
        commits=(admitted.candidate.source.commit,),
    )
    return LocalCandidateBasis(
        effect,
        commits,
        ReadExpectation(path=".aitm/stories/000/1/events.jsonl", digest="1" * 64),
    )


def test_local_source_same_for_both_slots_with_one_admission(local_proof):
    assert local_proof.guard("onExit").local_candidate_admission is None
    admitted = local_proof.guard("onEnter").local_candidate_admission
    assert admitted == local_proof.admission
    assert (
        local_proof.guard("onEnter").source_commits
        == local_proof.guard("onExit").source_commits
    )
    assert local_proof.guard("onEnter").reads == (
        local_proof.journal_read,
        local_proof.effect.record_read,
    )
    assert local_proof.source.base == admitted.target_base.commit
    assert local_proof.source.scope == admitted.target


@pytest.mark.parametrize(
    "defect",
    [
        None,
        "wrong-slot",
        "wrong-policy",
        "wrong-workflow",
        "missing-commits",
        "wrong-candidate",
        "hosted",
    ],
)
def test_guard_wire_requires_exact_local_entry_witness(local_proof, defect):
    from aitm_core.models.evidence import CandidateAdmissionEvidence, GuardEvaluated
    from aitm_core.models.lifecycle import WorkflowObservation

    local = local_proof.admission
    args = dict(
        operation="operation",
        read_set_digest="9" * 64,
        policy_digest=local.policy_digest,
        workflow=WorkflowObservation(
            workflow_id="delivery",
            revision=local.workflow_digest,
            state_id="review",
            label="Review",
        ),
        slot="onEnter",
        guard=HOSTED_DELIVERY.candidate_guard,
        ok=True,
        code="qualified",
        guard_version="1",
        mode="enforce",
        source_commits=local_proof.source_commits,
        local_candidate_admission=local,
    )
    match defect:
        case "wrong-slot":
            args["slot"] = "onExit"
        case "wrong-policy":
            args["policy_digest"] = "b" * 64
        case "wrong-workflow":
            args["workflow"] = args["workflow"].model_copy(
                update={"revision": "e" * 64}
            )
        case "missing-commits":
            args["source_commits"] = None
        case "wrong-candidate":
            args["source_commits"] = local_proof.source_commits.model_copy(
                update={"candidate": local.target_base}
            )
        case "hosted":
            args["candidate_admission"] = CandidateAdmissionEvidence(
                attempt=local.attempt,
                generation=local.generation,
                candidate=local.candidate,
                execution_id=local.execution_id,
                execution_proof=local.execution_proof,
                repository=local.repository,
                target=local.target,
                base=local.target_base.commit,
                pull_request=1,
                hosted_tested=local.candidate.source,
            )
    if defect is None:
        validated = GuardEvaluated(**args)
        assert (
            GuardEvaluated.model_validate_json(validated.model_dump_json()) == validated
        )
        args.pop("local_candidate_admission")
        assert "local_candidate_admission" not in GuardEvaluated(**args).model_dump()
    else:
        with pytest.raises(ValueError, match="local Review-entry"):
            GuardEvaluated(**args)


@pytest.mark.parametrize(
    "defect", [None, "generation", "capture", "policy", "source", "historical"]
)
def test_local_activation_must_match_exact_candidate(defect):
    from aitm_core.models.evidence import ReviewActivated

    local = witness()
    args = dict(
        review_id="review",
        attempt=local.attempt,
        generation=local.generation,
        source=local.candidate.source,
        policy_digest=local.policy_digest,
        proof_refs=("receipt",),
        reason="Qualified review",
        activation_capture=local.candidate.capture_manifest,
        local_candidate_admission=local,
    )
    match defect:
        case "generation":
            args["generation"] = 3
        case "capture":
            args["activation_capture"] = "9" * 64
        case "policy":
            args["policy_digest"] = "9" * 64
        case "source":
            args["source"] = local.target_base
        case "historical":
            args["reviewed_generation"] = 1
    if defect is None:
        assert ReviewActivated(**args).local_candidate_admission == local
        args.pop("local_candidate_admission")
        assert "local_candidate_admission" not in ReviewActivated(**args).model_dump()
    else:
        with pytest.raises(ValueError, match="local Review activation"):
            ReviewActivated(**args)


@pytest.fixture
def retained_managed(local_proof, tmp_path, monkeypatch):
    from hashlib import sha256

    from aitm_core.execution.admission import ExecutionRequest
    from aitm_core.models.attempts import ExecutionRecorded
    from aitm_core.models.verification import MANAGED_EXECUTOR, CaptureManifest
    from aitm_core.verification import local_candidate
    from aitm_core.verification.receipts import VerificationReceipt

    admitted = local_proof.admission
    manifest = CaptureManifest(
        authority_store=admitted.authority_store,
        story=1,
        attempt=admitted.attempt,
        binding=admitted.binding,
        generation=admitted.generation,
        branch=admitted.branch,
        source=admitted.candidate.source,
        policy=admitted.policy_snapshot,
        policy_digest=admitted.policy_digest,
        declarations=(),
        output_roots=(),
        entries=(),
    )
    candidate = admitted.candidate.model_copy(
        update={"capture_manifest": manifest.digest}
    )
    request = ExecutionRequest(
        story=1,
        attempt=admitted.attempt,
        generation=admitted.generation,
        binding=admitted.binding,
        session="local-author",
        request_id="real-request",
        action_key="core.verify.local-pre-push",
        executor=MANAGED_EXECUTOR,
        candidate=candidate,
    )
    stdout, stderr = b"check passed\n", b""
    receipt = VerificationReceipt(
        request=request,
        admission_commit=admitted.admission_commit,
        source=candidate.source,
        capture_manifest=manifest.digest,
        policy_digest=admitted.policy_digest,
        environment_identity="a" * 64,
        environment_inventory="b" * 64,
        selected_assurance="captured-export",
        proven_assurance="captured-export",
        command=("uv", "run", "checker"),
        result="passed",
        exit_code=0,
        stdout_sha256=sha256(stdout).hexdigest(),
        stderr_sha256=sha256(stderr).hexdigest(),
    )
    execution = ExecutionRecorded(
        attempt=request.attempt,
        generation=request.generation,
        execution_id=request.execution_id,
        request_id=request.request_id,
        action_key=request.action_key,
        executor=request.executor,
        authority_store=admitted.authority_store,
        authority_ref=admitted.authority_ref,
        expected_prior_version="3" * 40,
        source=admitted.target_base,
        phase="finished",
        candidate=candidate,
        admission_commit=receipt.admission_commit,
        outcome="passed",
        proof=receipt.proof,
    )
    admitted = admitted.model_copy(
        update={
            "candidate": candidate,
            "execution_id": execution.execution_id,
            "execution_proof": execution.proof,
        }
    )
    directory = tmp_path / "verification" / "runs" / execution.execution_id
    directory.mkdir(parents=True)
    receipt.retain(directory / "receipt.json", manifest)
    (directory / "stdout.log").write_bytes(stdout)
    (directory / "stderr.log").write_bytes(stderr)
    monkeypatch.setattr(local_candidate, "state_directory", lambda _: tmp_path)
    author = Mock()
    monkeypatch.setattr(local_candidate, "_active_holder", author)
    return SimpleNamespace(
        directory=directory,
        admitted=admitted,
        execution=execution,
        request=request,
        state=SimpleNamespace(story_id=1),
        attempt=object(),
        author=author,
        raw=manifest.content,
        installation=SimpleNamespace(repository=Mock()),
    )


@pytest.mark.parametrize(
    "defect",
    [
        None,
        "stdout",
        "stderr",
        "manifest",
        "receipt",
        "missing-log",
        "symlink-log",
        "wrong-store",
        "wrong-ref",
        "wrong-binding",
        "wrong-holder",
        "wrong-policy-snapshot",
        "wrong-branch",
        "wrong-proof",
        "nonterminal",
        "failed",
    ],
)
def test_retained_local_proof_reauthenticates_exact_managed_paths(
    retained_managed, defect
):
    from aitm_core.verification.local_candidate import _read_managed

    f = retained_managed
    admitted, execution = f.admitted, f.execution
    if defect in {"stdout", "stderr", "manifest", "receipt"}:
        names = {
            "stdout": "stdout.log",
            "stderr": "stderr.log",
            "manifest": "manifest.json",
            "receipt": "receipt.json",
        }
        path = f.directory / names[defect]
        path.chmod(0o600)
        path.write_bytes(path.read_bytes() + b" ")
    elif defect in {"missing-log", "symlink-log"}:
        path = f.directory / "stdout.log"
        if defect == "symlink-log":
            original = path.with_suffix(".original")
            path.rename(original)
            path.symlink_to(original)
        else:
            path.unlink()
    elif defect == "wrong-holder":
        f.author.return_value = None
    elif defect in {
        "wrong-store",
        "wrong-ref",
        "wrong-binding",
        "wrong-policy-snapshot",
        "wrong-branch",
        "wrong-proof",
    }:
        fields = {
            "wrong-store": ("authority_store", "wrong-store"),
            "wrong-ref": ("authority_ref", "refs/heads/wrong"),
            "wrong-binding": ("binding", "wrong"),
            "wrong-policy-snapshot": ("policy_snapshot", admitted.candidate.source),
            "wrong-branch": ("branch", "refs/heads/wrong"),
            "wrong-proof": ("execution_proof", "wrong"),
        }
        field, value = fields[defect]
        admitted = admitted.model_copy(update={field: value})
    elif defect in {"nonterminal", "failed"}:
        execution = execution.model_copy(
            update={"phase": "started"}
            if defect == "nonterminal"
            else {"outcome": "failed"}
        )

    if defect == "symlink-log":
        with pytest.raises(ValueError):
            _read_managed(f.installation, f.state, f.attempt, admitted, execution)
    else:
        actual = _read_managed(f.installation, f.state, f.attempt, admitted, execution)
        assert actual == (f.raw if defect is None else None)
    if defect is None:
        f.author.assert_called_once_with(
            f.state, f.attempt, admitted, f.request.session
        )


@pytest.mark.parametrize(
    "bad",
    [None, "consumed", "superseded", "before-cas", "unconfirmed", "missing-readback"],
)
def test_local_effective_writer_fences_cas_and_verifies_same_readback(
    retained_managed, local_proof, monkeypatch, bad
):
    from contextlib import nullcontext

    from aitm_core.execution import admission as admission_module
    from aitm_core.execution.admission import Admission, AdmissionService
    from aitm_core.models.common import CommandResult, LocalOutcome, PublicationOutcome
    from aitm_core.models.operations import story_event_path
    from aitm_core.reducers.evidence import EvidenceState
    from aitm_core.store.backend import OperationResult
    from aitm_core.store.workspace import AuthorityUnavailable, BindingConflict
    from aitm_core.verification import local_candidate

    f = retained_managed
    held = Admission(
        f.request,
        f.execution.execution_id,
        f.execution.authority_store,
        f.execution.authority_ref,
        f.execution.admission_commit,
    )
    completed = CommandResult(
        operation_id="marker-operation", local=LocalOutcome.COMPLETED
    )
    pending = completed.model_copy(update={"publication": PublicationOutcome.PENDING})
    state = SimpleNamespace(story_id=1, domains={})
    if bad == "consumed":
        state.domains["evidence"] = EvidenceState(
            1,
            facts={
                local_candidate.LOCAL_EFFECTIVE: (SimpleNamespace(payload=f.admitted),)
            },
        )
    graph = SimpleNamespace(
        states={1: state}, logs={story_event_path(1): b"exact journal"}
    )
    stage = SimpleNamespace(graph=graph, snapshot=object(), checked=object())
    service = Mock(
        workspace=SimpleNamespace(lock=nullcontext),
        _binding=Mock(return_value=object()),
        _view=Mock(return_value=stage),
        _receipt=Mock(return_value=held),
        _history=Mock(return_value=(f.execution,)),
    )
    expected = f.admitted, local_proof.source_commits, f.raw
    observation = Mock(return_value=expected)
    monkeypatch.setattr(local_candidate, "observe_local_execution", observation)
    observed = Mock()
    monkeypatch.setattr(admission_module, "check_candidate", observed)
    if bad == "superseded":
        observation.side_effect = BindingConflict("newest run changed")
    if bad == "before-cas":
        observation.side_effect = [expected, (*expected[:2], b"changed managed inputs")]
    if bad == "missing-readback":
        graph.logs.clear()
        graph.logs[story_event_path(1)] = None
    published = []
    service._build.return_value.operation_id = completed.operation_id

    def commit(_view, operation, *, confirm):
        confirm()
        published.append(operation)
        return OperationResult(
            pending if bad == "unconfirmed" else completed, stage.snapshot
        )

    service._commit.side_effect = commit
    service._published.side_effect = lambda cmd: (
        cmd.publication == PublicationOutcome.NOT_APPLICABLE
    )
    proof = Mock(
        return_value=SimpleNamespace(
            admission=f.admitted,
            effect=SimpleNamespace(
                marker=SimpleNamespace(operation_id=completed.operation_id)
            ),
        )
    )
    monkeypatch.setattr(local_candidate, "qualify_local_candidate", proof)
    if bad in {"consumed", "superseded", "before-cas"}:
        with pytest.raises(BindingConflict):
            AdmissionService._record_local_effective(service, held, f.execution)
        assert not published
    elif bad == "missing-readback":
        with pytest.raises(AuthorityUnavailable):
            AdmissionService._record_local_effective(service, held, f.execution)
        assert len(published) == 1
    else:
        assert AdmissionService._record_local_effective(service, held, f.execution) == (
            pending if bad else completed
        )
        assert len(published) == 1

    if bad is None:
        proof.assert_called_once_with(
            service.installation,
            binding=service._binding.return_value,
            checked=stage.checked,
            snapshot=stage.snapshot,
            raw=b"exact journal",
        )
    else:
        proof.assert_not_called()


@pytest.mark.parametrize(
    "drift", [None, "qualification", "apply", "cas", "lease", "reads"]
)
def test_installed_local_promote_qualifies_and_fences_both_slots(
    local_proof, monkeypatch, drift
):
    from contextlib import nullcontext

    from aitm_core.cli import lifecycle
    from aitm_core.machine.guards import GuardDecision
    from aitm_core.models.attempts import BindingPurpose
    from aitm_core.models.common import CommandResult, LocalOutcome
    from aitm_core.store.backend import OperationResult

    installation, policy, profile, call = configured_slot()
    profile.recovery = SimpleNamespace(design_rework="design")
    policy.source = SimpleNamespace(digest=local_proof.admission.policy_digest)
    policy.config.limits = SimpleNamespace(leaf_agent_hours=4)
    policy.config.enforcement = SimpleNamespace(mode="enforce")
    installation.store = SimpleNamespace()
    repo = Mock()
    stage = SimpleNamespace(
        policy=policy, views=object(), outcome=LocalOutcome.COMPLETED
    )
    bound = SimpleNamespace(
        purpose=BindingPurpose.IMPLEMENTATION,
        source=local_proof.admission.target_base,
        branch=local_proof.admission.branch,
        attempt=local_proof.admission.attempt,
    )
    workspace = SimpleNamespace(
        repo=repo, lock=nullcontext, require=Mock(return_value=bound)
    )
    for name, replacement in {
        "Repository": Mock(),
        "_active_installation": Mock(return_value=(installation, None)),
        "Workspace": Mock(return_value=workspace),
        "preflight_policy": Mock(return_value=stage),
        "preflight_policy_observation": Mock(return_value=stage),
        "backend": Mock(),
        "load_profile": Mock(return_value=profile),
        "load_extensions": Mock(),
        "local_pickup_installation": Mock(return_value=False),
        "_source": Mock(return_value=local_proof.admission.candidate.source),
    }.items():
        monkeypatch.setattr(lifecycle, name, replacement)

    held = GuardDecision("blocked", "candidate-target-stale")
    observed = []
    changed = False
    mutations = []

    def qualify(installed, binding, checked, observation):
        assert (installed, binding, checked) == (installation, bound, stage)
        observed.append(observation.phase)
        return held if changed or drift == "qualification" else local_proof

    def transact(_installation, operation, snapshot, *, ports):
        nonlocal changed
        assert ports.write_authorization(operation.owner, operation.change).allowed
        if drift == "cas":
            changed = True
        if drift == "lease":
            workspace.require.return_value = SimpleNamespace(
                **{**vars(bound), "receipt": "different"}
            )
        decision = ports.write_authorization(operation.owner, operation.change)
        if decision.allowed:
            mutations.append(operation)
        return OperationResult(
            CommandResult(
                operation_id="mutation",
                local=LocalOutcome.COMPLETED
                if decision.allowed
                else LocalOutcome.REFUSED,
            ),
            snapshot,
        )

    def transition(request):
        nonlocal changed
        first = request.guard(replace(call, phase="onExit"))
        second = request.guard(call)
        if drift == "qualification":
            assert first == second == held
            return OperationResult(
                CommandResult(operation_id="held", local=LocalOutcome.REFUSED),
                call.snapshot,
            )
        assert (first.status, second.status) == ("pass", "pass")
        assert first.local_candidate_admission is None
        assert second.local_candidate_admission == local_proof.admission
        guards = tuple(
            SimpleNamespace(
                ok=True,
                guard=call.identifier,
                slot=slot,
                read_set_digest="digest",
                source_commits=decision.source_commits,
                candidate_admission=None,
            )
            for slot, decision in (("onExit", first), ("onEnter", second))
        )
        change = SimpleNamespace(
            read_set_digest="digest",
            read_set=() if drift == "reads" else local_proof.reads,
        )
        if drift == "apply":
            changed = True
        operation = SimpleNamespace(owner=request.owner, guards=guards, change=change)
        return request.transact(operation, call.snapshot)

    monkeypatch.setattr(lifecycle, "qualify_local_guard", qualify)
    monkeypatch.setattr(lifecycle, "mutate", transact)
    monkeypatch.setattr(lifecycle, "transition", transition)
    result = lifecycle.handle(
        ("promote",),
        ("1", "--binding", "binding", "--generation", "2", "--session", "holder"),
    )
    assert observed[:2] == ["onExit", "onEnter"]
    if drift is None:
        assert result.local == LocalOutcome.COMPLETED and len(mutations) == 1
    else:
        assert result.local in (LocalOutcome.REFUSED, LocalOutcome.CONFLICT)
        assert not mutations


@pytest.mark.parametrize(
    "variant",
    [
        "local",
        "verified",
        "historical-continuity-code",
        "code-observation-drift",
        "stale-same-oid",
        "unknown-same-oid",
        "pending",
        "changed-frontier",
        "wrong-remote",
        "fenced",
    ],
)
def test_local_planning_requires_exact_authorized_writer_and_shared_frontier(
    variant, monkeypatch
):
    from aitm_core.models.common import LocalOutcome, RefObservation
    from aitm_core.store.continuity import ContinuityStatus, SharedFrontier
    from aitm_core.store.fetch import Freshness
    from aitm_core.verification import local_candidate

    revision, code = "a" * 40, "b" * 40
    snapshot = SimpleNamespace(revision=revision)
    default, planning = "refs/heads/trunk", "refs/heads/planning"
    repo = Mock(ref=planning)
    repo.read_tree.return_value = snapshot
    remote = None if variant == "local" else "planning-remote"
    installation = SimpleNamespace(
        repository=repo,
        store=SimpleNamespace(
            code_default_ref=default, planning_ref=planning, planning_remote=remote
        ),
    )
    checked = SimpleNamespace(
        outcome=LocalOutcome.COMPLETED,
        policy=SimpleNamespace(writes_fenced=variant == "fenced", revision=code),
        views=SimpleNamespace(
            local=RefObservation(
                ref=default,
                observed_commit="8" * 40
                if variant == "code-observation-drift"
                else code,
            ),
            planning=RefObservation(ref=planning, observed_commit=revision),
            code_freshness=Freshness.LOCAL_ONLY,
            shared=SharedFrontier(
                ContinuityStatus.VERIFIED,
                "0" * 40,
                revision,
                RefObservation(
                    ref=planning,
                    remote="wrong" if variant == "wrong-remote" else remote,
                    observed_commit=revision,
                ),
                False,
            ),
        ),
    )
    frontier = checked.views.shared
    if variant in {"stale-same-oid", "unknown-same-oid"}:
        checked.views.shared = replace(
            frontier,
            status=ContinuityStatus.STALE
            if variant == "stale-same-oid"
            else ContinuityStatus.UNKNOWN,
        )
    journal = SimpleNamespace(
        pending=object() if variant == "pending" else None,
        accepted=SimpleNamespace(
            frontier=replace(frontier, status=ContinuityStatus.STALE)
            if variant == "changed-frontier"
            else frontier,
            code="8" * 40 if variant == "historical-continuity-code" else code,
            writer_after=revision,
        ),
    )
    monkeypatch.setattr(local_candidate, "_direct_ref", lambda *_: revision)
    reader = Mock(return_value=SimpleNamespace(read=Mock(return_value=journal)))
    monkeypatch.setattr(local_candidate, "_ContinuityStore", reader)
    assert local_candidate._planning_current(installation, checked, snapshot) == (
        variant in {"local", "verified", "historical-continuity-code"}
    )
    if variant == "local":
        reader.assert_not_called()

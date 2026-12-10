"""Source review activation uses durable capsule evidence and current authority."""

from dataclasses import replace
from datetime import UTC, datetime
from hashlib import sha256
from json import dumps, loads
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from aitm_core.cli import review_source
from aitm_core.events import core_reducers, fold
from aitm_core.execution.admission import ExecutionRequest
from aitm_core.ext.api import CapabilitySlot
from aitm_core.ext.registry import load_extensions
from aitm_core.machine.profile import load_profile
from aitm_core.machine.source_guards import evaluate_source_exit
from aitm_core.machine.transitions import TransitionRequest, transition
from aitm_core.models.attempts import (
    ExecutionCandidate,
    ExecutionRecorded,
    SourceSnapshot,
)
from aitm_core.models.binding import Binding, StoryRef
from aitm_core.models.common import CommandResult, LocalOutcome, PublicationOutcome
from aitm_core.models.config import SourcePolicy
from aitm_core.models.evidence import ImplementationSession, SessionStarted
from aitm_core.models.identity import DeliveryTarget
from aitm_core.models.operations import (
    AuthorityOrigin,
    OperationOwner,
    PreflightOutcome,
    PreflightResult,
    WriteAuthorization,
    story_event_path,
)
from aitm_core.models.source_review import SourceFinding
from aitm_core.relationships import EventContext, StoryGraph
from aitm_core.reviews import activation
from aitm_core.reviews.source import ReviewCapsule, validate_outstanding
from aitm_core.reviews.source_record import SourceReviewRefusal
from aitm_core.reviews.topology import Participant
from aitm_core.rules import trips
from aitm_core.services import ServicePorts
from aitm_core.store import binding_history
from aitm_core.store.backend import (
    OperationContext,
    OperationResult,
    Snapshot,
    _apply_events,
    evaluate_operation,
)
from aitm_core.store.continuity import ContinuityStatus
from aitm_core.store.objects import Repository
from aitm_core.store.state_filesystem import STATE_FILESYSTEM
from aitm_core.store.workspace import BindingConflict, BindRequest, Workspace
from aitm_core.verification import capture
from aitm_core.verification.guards import (
    CandidateVerification,
    HostedCandidate,
    LocalCandidateProof,
    VerificationBasis,
)
from aitm_core.verification.receipts import VerificationReceipt, read_retained_capture
from tests.integration.test_c22 import OWNER, STAMP, with_attempt
from tests.integration.test_c28 import PROFILE
from tests.integration.test_c32 import overrun_activity
from tests.integration.test_c42 import superseding_managed_run
from tests.support.c07 import DEFAULT, PLANNING, installation
from tests.unit.test_c15 import graduated
from tests.unit.test_c73 import review as review
from tests.unit.test_c90_profile import snapshot as policy_snapshot


def test_capsule_round_trips_exact_evidence(review):
    payload, responses, history, _ = review
    raw = dumps(payload, indent=1).encode()
    path, response = next(iter(responses.items()))
    capsule = ReviewCapsule(
        record=raw,
        files={path: response},
        source_bytes=history.source_bytes,
        identities=history.identities,
        execution_id="retained-managed-run",
        execution_proof="verification-receipt:exact",
        policy_digest=sha256(b"policy").hexdigest(),
    )
    assert ReviewCapsule.model_validate_json(capsule.model_dump_json()) == capsule
    assert capsule.record == raw
    assert (
        replace(history, source_bytes=b"altered").source_bytes != capsule.source_bytes
    )


@pytest.mark.parametrize(
    "findings",
    [
        (),
        (SourceFinding(finding_id="F1", required=False, disposition="resolved"),),
        (SourceFinding(finding_id="F1", required=True, disposition="open"),),
    ],
)
def test_pass_cannot_drop_an_outstanding_required_finding(findings):
    original = SourceFinding(finding_id="F1", required=True, disposition="open")
    with pytest.raises(SourceReviewRefusal, match="F1"):
        validate_outstanding((original,), findings)


def test_pass_can_dispose_an_outstanding_finding():
    original = SourceFinding(finding_id="F1", required=True, disposition="open")
    validate_outstanding(
        (original,), (original.model_copy(update={"disposition": "resolved"}),)
    )


def test_recovered_effective_review_pins_current_manifest(review):
    from aitm_core.models.attempts import SourceSnapshot
    from aitm_core.models.evidence import ReviewActivated
    from aitm_core.reviews.activation import _activation_source_matches

    _, _, history, _ = review
    original = history.source
    current = original.model_copy(update={"input_manifest": "a" * 64})
    active = ReviewActivated(
        review_id="earlier-pass",
        attempt="attempt-1",
        generation=4,
        reviewed_generation=3,
        activation_capture=current.input_manifest,
        source=SourceSnapshot(commit=original.head, tree=original.tree),
        policy_digest="b" * 64,
        proof_refs=("proof",),
        reason="qualified",
    )
    assert _activation_source_matches(active, original, current)
    assert not _activation_source_matches(active, original, original)
    assert not _activation_source_matches(
        active, original, current.model_copy(update={"input_manifest": "c" * 64})
    )
    assert not _activation_source_matches(
        active, original, current.model_copy(update={"base": "f" * 40})
    )


def test_implementation_handoff_refuses_an_effective_review_clock():
    from aitm_core.events import core_reducers, fold
    from aitm_core.reducers.attempts import AttemptIntegrityError, fold_attempt
    from aitm_core.reducers.evidence import fold_evidence
    from tests.unit.test_c55 import START, clock, records
    from tests.unit.test_c608_binding import replacement, started

    events = records(
        (started("first", 1),), (START, clock("e2", None, "active")), replacement()
    )
    state = fold(events[:-3], core_reducers())
    attempts = state.domains["attempts"]
    prior = attempts.attempts["a1"].model_copy(
        update={
            "clocks": (
                *attempts.attempts["a1"].clocks,
                attempts.attempts["a1"]
                .clocks[-1]
                .model_copy(update={"to_mode": "review-stopped"}),
            )
        }
    )
    state = replace(
        state,
        domains={
            **state.domains,
            "attempts": attempts.model_copy(update={"attempts": {"a1": prior}}),
        },
    )
    ended, successor, rebound = events[-3:]
    state = fold_evidence(fold_evidence(state, ended), successor)
    with pytest.raises(AttemptIntegrityError, match="exact active predecessor"):
        fold_attempt(state, rebound)


@pytest.mark.parametrize(
    "defect", ["retired-alias", "unmapped-reviewer", "incomplete-history"]
)
def test_c38_uses_authoritative_implementers_from_every_generation(review, defect):
    from dataclasses import asdict
    from types import SimpleNamespace

    from aitm_core.events import core_reducers, fold
    from aitm_core.reviews.activation import ReviewUnavailable, _validate
    from aitm_core.reviews.topology import IdentityBinding, IdentityMapping, Participant
    from tests.unit.test_c55 import START, clock, records
    from tests.unit.test_c608_binding import replacement, started

    payload, responses, history, policy = review
    ready = records(
        (started("first", 1),), (START, clock("e2", None, "active")), replacement()
    )
    state = fold(ready, core_reducers())
    attempt = state.domains["attempts"].attempts["a1"]
    first = Participant("declared", "first", "agent")
    second = Participant("declared", "second", "agent")
    reviewer = Participant("reviewed", "former-alias", "agent")
    identities = [
        IdentityBinding(first, "first", "writer"),
        IdentityBinding(second, "second", "writer"),
    ]
    if defect != "unmapped-reviewer":
        identities.append(
            IdentityBinding(
                reviewer, "first" if defect == "retired-alias" else "reviewer", "writer"
            )
        )
    if defect == "incomplete-history":
        attempt = attempt.model_copy(update={"initial_implementation_event": None})
    payload.update(
        story=7,
        attempt="a1",
        generation=2,
        implementations=[asdict(first), asdict(second)],
    )
    payload["reviewer"]["participant"] = asdict(reviewer)
    view = SimpleNamespace(
        story=7,
        state=state,
        attempt=attempt,
        policy=SimpleNamespace(
            config=SimpleNamespace(review=SimpleNamespace(source=policy))
        ),
        binding=SimpleNamespace(anchor=SimpleNamespace(store_uuid="store")),
        capsules={},
    )
    expected = {
        "retired-alias": (SourceReviewRefusal, "same"),
        "unmapped-reviewer": (SourceReviewRefusal, "unknown"),
        "incomplete-history": (ReviewUnavailable, "history"),
    }[defect]
    with pytest.raises(expected[0], match=expected[1]):
        _validate(
            view,
            history.source,
            dumps(payload).encode(),
            responses,
            IdentityMapping("observed identity", tuple(identities)),
            history.source_bytes,
        )


class ReviewStore:
    """Seed exact workflow inputs and retain the production operation's writes."""

    validate_ref_name = Repository.validate_ref_name
    common_directory = Repository.common_directory

    ref = PLANNING

    def __init__(self, directory, files, *, story=16, code_repo=None):
        self.directory = directory
        self.story = story
        self.story_path = story_event_path(story)
        self.code_repo = code_repo
        self.versions = {}
        self.files = {}
        self.conflict = None
        self.checked = []
        self.hosted_checks = []
        self.publish(files)

    def __getattr__(self, name):
        if self.code_repo is None:
            raise AttributeError(name)
        return getattr(self.code_repo, name)

    def publish(self, files):
        index = len(self.versions) + 1
        self.current = Snapshot("review-memory", f"{index:040x}", f"{index + 100:040x}")
        self.versions[self.current.revision] = self.current
        self.files[self.current.tree] = files

    def tip(self):
        return self.current

    def read_tree(self, revision):
        return self.versions[revision]

    def read_blobs(self, tree, paths):
        return {path: self.files[tree].get(path) for path in paths}

    def read(self, snapshot, paths):
        return self.read_blobs(snapshot.tree, paths)

    def _git(self, *args):
        if args == ("rev-parse", "--path-format=absolute", "--git-common-dir"):
            return str(self.directory).encode() + b"\n"
        if self.code_repo is not None:
            return self.code_repo._git(*args)
        assert args == ("check-ref-format", DEFAULT)
        return b""

    def replay_revisions(self, baseline, candidate):
        if self.code_repo is not None:
            return self.code_repo.replay_revisions(baseline, candidate)
        assert (baseline, candidate) == (
            self.code_baseline.commit,
            self.code_source.commit,
        )
        return [candidate]

    def commit_header_parents(self, revision):
        if self.code_repo is not None:
            return self.code_repo.commit_header_parents(revision)
        assert revision == self.code_source.commit
        return (self.code_baseline.commit,)

    def read_commit_message(self, revision):
        if self.code_repo is not None:
            return self.code_repo.read_commit_message(revision)
        assert revision == self.code_source.commit
        return b"[#16] Verify prepared inputs\n"

    def _oid(self, oid):
        if self.code_repo is not None:
            return self.code_repo._oid(oid)
        assert oid in self.versions
        return oid

    def _run(self, *args):
        if self.code_repo is not None:
            return self.code_repo._run(*args)
        branch = "refs/heads/verification"
        if args == ("symbolic-ref", "-q", branch):
            return SimpleNamespace(returncode=1, stderr=b"")
        assert args in (
            ("show-ref", "--verify", "--hash", branch),
            ("rev-parse", "--verify", "--quiet", branch),
        )
        return SimpleNamespace(
            returncode=0, stdout=self.code_source.commit.encode() + b"\n"
        )

    def state(self):
        raw = self.files[self.current.tree][self.story_path]
        return fold(raw.splitlines(keepends=True), core_reducers())

    def mutate(self, anchor, operation, expected, *, ports, categories=None):
        assert anchor.repository is self and expected == self.current
        category = categories or {}
        if ports.activity_observations and operation.intent.kind == "review.reconcile":
            state = self.state()
            prior = self.files[expected.tree][REVIEW_STORY]
            graph = StoryGraph(
                {16: state.domains["lifecycle"]}, {16: state}, {REVIEW_STORY: prior}
            )
            attempt = trips.current_attempt(state)
            context = OperationContext(operation, expected, (attempt,))
            observations = tuple(ports.activity_observations(context))
            at = datetime.now(UTC)
            finding = trips.preflight_attempt(
                context, graph, observations, at, "enforce"
            )
            stop = trips.record_trip(
                context,
                finding,
                graph,
                self.workflow_profile,
                "enforce",
                at,
                repository=self,
            )
            assert stop is not None
            (append,) = stop.change.events
            self.publish(
                {
                    **self.files[expected.tree],
                    REVIEW_STORY: _apply_events(stop, append, prior, ""),
                }
            )
            return self.result(
                operation, LocalOutcome.REFUSED, finding.preflight.reason
            )
        paths = tuple(read.path for read in operation.change.read_set)
        choice = evaluate_operation(
            operation,
            expected,
            self.read_blobs(expected.tree, paths),
            ports=ports,
            categories=category,
        )
        if choice.outcome != LocalOutcome.COMPLETED:
            return self.result(operation, choice.outcome, choice.reason)
        if operation.intent.kind == "review.reconcile":
            assert choice.authorization is not None and choice.authorization.allowed
            self.checked.append(
                (expected, operation.change.read_set, len(self.hosted_checks))
            )
            if self.conflict:
                compete, self.conflict = self.conflict, None
                compete()
                return self.result(operation, LocalOutcome.CONFLICT, "competing update")
        assert all(raw is not None for raw in choice.writes.values())
        self.publish({**self.files[expected.tree], **choice.writes})
        return self.result(operation, LocalOutcome.COMPLETED)

    def result(self, operation, outcome, reason=None):
        return OperationResult(
            CommandResult(
                operation_id=operation.operation_id,
                local=outcome,
                publication=PublicationOutcome.VERIFIED,
                evidence=() if reason is None else (reason,),
            ),
            self.current,
            reason,
        )


REVIEW_STORY = story_event_path(16)


def add_facts(raw, owner, digest, operation, *rows):
    context = EventContext(operation, owner, STAMP, digest)
    state = fold(raw.splitlines(keepends=True), core_reducers())
    appended = trips._append(context, state, raw, list(rows))
    return raw + b"".join(line + b"\n" for line in appended.records)


@pytest.fixture
def source_boundary(tmp_path, monkeypatch, request):
    return build_source_boundary(
        tmp_path, monkeypatch, interleave=getattr(request, "param", False)
    )


def build_source_boundary(
    tmp_path, monkeypatch, *, interleave=False, composed=None, code=None
):
    code = code if code is not None else composed
    story = 16 if code is None else code.story
    generation = 1 if code is None else getattr(code, "generation", 1)
    story_path = story_event_path(story)
    policy = policy_snapshot(PROFILE)
    policy.source = SimpleNamespace(digest="e" * 64)
    policy.config.test = SimpleNamespace(inputs=())
    policy.config.providers = SimpleNamespace(githost="github")
    policy.config.extensions = SimpleNamespace(enabled=())
    policy.config.review = SimpleNamespace(
        source=SourcePolicy(
            record_schema="aitm.source-review/v1",
            independence="distinct-provider",
            assurances=("declared-manual",),
        )
    )
    profile = load_profile(policy)
    source = (
        SourceSnapshot(commit="1" * 40, tree="2" * 40) if code is None else code.source
    )
    baseline = (
        SourceSnapshot(commit="b" * 40, tree="c" * 40)
        if code is None
        else code.baseline
    )
    target = (
        DeliveryTarget(repository="fixtures/core", ref=DEFAULT)
        if code is None
        else code.target
    )
    files = {} if code is None else code.files
    seed = loads(files.get(story_path, graduated()))
    seed["data"]["initial_state"] = {
        "workflow_id": profile.id,
        "revision": profile.source.digest,
        "state_id": "dev",
        "label": "Implement",
    }
    seed["data"]["delivery_target"] = target.model_dump()
    raw = dumps(seed).encode() + b"\n"
    repo = ReviewStore(
        tmp_path,
        files | {story_path: raw},
        story=story,
        code_repo=None if code is None else code.repo,
    )
    repo.workflow_profile = profile
    repo.code_baseline, repo.code_source = baseline, source
    for observed in (baseline, source):
        repo.versions[observed.commit] = Snapshot(
            "review-memory", observed.commit, observed.tree
        )
    anchor = installation(repo, repo.tip().revision)
    anchor = replace(
        anchor,
        store=anchor.store.model_copy(update={"planning_remote": "fixture"}),
        code_repository=target.repository,
    )
    author = {"namespace": "fixture", "session": "writer", "provider": "codex"}
    reviewer = {"namespace": "fixture", "session": "reviewer", "provider": "grok"}
    binding = Binding(
        identity="fixture-binding",
        generation=generation,
        anchor=anchor.store,
        scope=StoryRef(story=story),
        purpose="implementation",
        session=author["session"],
        attempt="fixture-attempt",
        branch="refs/heads/verification" if code is None else code.branch,
        source=baseline,
        worktree=str(tmp_path),
        git_directory=str(tmp_path),
        planning={"commit": repo.tip().revision, "tree": repo.tip().tree},
        paths=(),
    )
    owner = OperationOwner(
        actor=OWNER.actor, binding=binding.identity, generation=generation
    )
    started = SessionStarted(
        session=binding.session,
        generation=generation,
        attempt=binding.attempt,
        purpose=binding.purpose,
        binding=binding.identity,
        worktree=binding.worktree,
        branch=binding.branch,
        head=baseline.commit,
        allowed_paths=(),
        implementation=ImplementationSession(
            authority_store=anchor.store.store_uuid,
            source=baseline,
            participant=Participant(**author),
        ),
    )
    raw = with_attempt(
        add_facts(
            raw,
            owner,
            policy.source.digest,
            "holder",
            ("core.session.started", started, "start"),
        ),
        story,
        source=baseline,
        generation=generation,
    )
    manifest = capture._manifest(anchor, binding, policy, source, (), ())
    candidate = ExecutionCandidate(source=source, capture_manifest=manifest.digest)
    request = ExecutionRequest(
        story=story,
        attempt=binding.attempt,
        generation=generation,
        binding=binding.identity,
        session=binding.session,
        request_id="managed",
        action_key="core.verify.local-pre-push",
        executor="fixture-executor",
        candidate=candidate,
    )
    receipt = VerificationReceipt(
        request=request,
        admission_commit="3" * 40,
        source=source,
        capture_manifest=manifest.digest,
        policy_digest=policy.source.digest,
        environment_identity="c" * 64,
        environment_inventory="d" * 64,
        selected_assurance="captured-export",
        proven_assurance="captured-export",
        command=("uv", "run", "verify"),
        result="passed",
        exit_code=0,
        stdout_sha256="a" * 64,
        stderr_sha256="b" * 64,
    )
    custody = tmp_path / "aitm" / "verification" / "runs" / request.execution_id
    custody.mkdir(parents=True)
    receipt.retain(custody / "receipt.json", manifest)
    execution = ExecutionRecorded(
        attempt=request.attempt,
        generation=generation,
        execution_id=request.execution_id,
        request_id=request.request_id,
        action_key=request.action_key,
        executor=request.executor,
        authority_store=anchor.store.store_uuid,
        authority_ref=repo.ref,
        expected_prior_version=repo.tip().revision,
        source=baseline,
        phase="prepared",
        candidate=candidate,
    )
    raw = add_facts(
        raw,
        owner,
        policy.source.digest,
        "admit",
        ("core.execution.recorded", execution, "prepared"),
        (
            "core.execution.recorded",
            execution.model_copy(
                update={"phase": "admitted", "proof": "planning:exact"}
            ),
            "admitted",
        ),
    )
    raw = add_facts(
        raw,
        owner,
        policy.source.digest,
        "claim",
        (
            "core.execution.recorded",
            execution.model_copy(
                update={
                    "phase": "started",
                    "admission_commit": receipt.admission_commit,
                    "proof": "launch-claim:exact",
                }
            ),
            "started",
        ),
    )
    if interleave:
        newer, *_ = superseding_managed_run(execution)
        raw = add_facts(
            raw,
            owner,
            policy.source.digest,
            "overlap",
            ("core.execution.recorded", newer, "prepared"),
        )
    raw = add_facts(
        raw,
        owner,
        policy.source.digest,
        "finish",
        (
            "core.execution.recorded",
            execution.model_copy(
                update={
                    "phase": "finished",
                    "admission_commit": receipt.admission_commit,
                    "outcome": "passed",
                    "proof": receipt.proof,
                }
            ),
            "finished",
        ),
    )
    repo.publish({**repo.files[repo.tip().tree], story_path: raw})

    def preflight(installation, **_):
        assert installation is anchor
        return SimpleNamespace(
            outcome=LocalOutcome.COMPLETED,
            policy=policy,
            views=SimpleNamespace(
                planning=SimpleNamespace(observed_commit=repo.tip().revision),
                shared=SimpleNamespace(
                    status=ContinuityStatus.VERIFIED, valid_tip=repo.tip().revision
                ),
            ),
        )

    def require(workspace, scope, identity, generation, session):
        assert workspace.installation is anchor
        assert (scope, identity, generation, session) == (
            binding.scope,
            binding.identity,
            generation,
            binding.session,
        )
        return binding

    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(review_source, "Repository", lambda *_: repo)
    monkeypatch.setattr(
        review_source, "_active_installation", lambda selected: (anchor, None)
    )
    monkeypatch.setattr(Workspace, "require", require)
    monkeypatch.setattr(activation, "preflight_policy", preflight)
    monkeypatch.setattr(activation, "backend", lambda *_: repo)
    monkeypatch.setattr(activation, "mutate", repo.mutate)
    monkeypatch.setattr(binding_history, "preflight_policy", preflight)
    monkeypatch.setattr(capture, "_source", lambda *_: source)
    monkeypatch.setattr(capture, "_tracked", lambda *_: {})

    hosted = HostedCandidate(
        target.repository,
        123,
        target.ref,
        baseline.commit if code is None else code.upstream_head,
        source,
        source,
    )
    basis = VerificationBasis(
        story,
        binding.attempt,
        generation,
        candidate,
        policy.source.digest,
        "story-tagged" if composed is None else "composed",
        True,
        hosted,
    )
    local = LocalCandidateProof(
        story, binding.attempt, generation, candidate, policy.source.digest, "passed"
    )
    checks = repo.hosted_checks

    def hosted_check(subject):
        checks.append(subject)
        return hosted, "passed"

    def current_basis(call):
        assert call.snapshot == repo.tip()
        assert (
            call.blobs[story_path]
            == repo.read_blobs(repo.tip().tree, (story_path,))[story_path]
        )
        return basis

    verification = CandidateVerification(current_basis, lambda _: local, hosted_check)

    def qualified_attempt(_):
        return PreflightResult(
            outcome=PreflightOutcome.PASSED, origin=AuthorityOrigin.FIXTURE
        )

    ports = ServicePorts(
        candidate_verification=verification,
        attempt_preflight=qualified_attempt,
        composed_source_observation=None if composed is None else composed.observe,
    )
    folder = tmp_path / "review"
    folder.mkdir()
    evidence = folder / "review.json"
    identity_map = folder / "identities.json"
    answer = folder / "answer.md"
    response = b"Independent effective review.\n"
    answer.write_bytes(response)
    identity_map.write_text(
        dumps(
            {
                "evidence": "fixture sessions",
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
        "story": story,
        "attempt": binding.attempt,
        "generation": generation,
        "implementations": [author],
        "source": {
            "kind": "code",
            "repository": hosted.repository,
            "scope": hosted.target,
            "base": hosted.base,
            "head": source.commit,
            "tree": source.tree,
            "input_manifest": manifest.digest,
        },
        "reviewer": {
            "participant": reviewer,
            "host": "host",
            "model": "model",
            "effort": "high",
            "provenance": "fixture sessions",
        },
        "assurance": "declared-manual",
        "adapter_version": "1",
        "reviewed_at": None,
        "responses": [{"path": "answer.md", "digest": sha256(response).hexdigest()}],
    }
    coords = (
        "--binding",
        binding.identity,
        "--generation",
        str(generation),
        "--session",
        binding.session,
    )

    def review(
        record_id="pass-1",
        verdict="pass",
        *,
        selected=ports,
        findings=(),
        evidence_path=None,
        **overrides,
    ):
        evidence.write_text(
            dumps(
                {
                    **envelope,
                    "record_id": record_id,
                    "verdict": verdict,
                    "findings": findings,
                    **overrides,
                }
            )
        )
        return review_source.handle(
            ("review", verdict),
            (
                "--story",
                str(story),
                "--evidence",
                str(evidence if evidence_path is None else evidence_path),
                "--identity-map",
                str(identity_map),
                *coords,
            ),
            ports=selected,
        )

    def enter_review(local_guard=None):
        edge = next(edge for edge in profile.ordinary_edges if edge.target == "review")
        states = {state.id: state for state in profile.states}
        identifiers = dict.fromkeys(
            (*states[edge.source].on_exit, *edge.guards, *states[edge.target].on_enter)
        )
        rules = tuple(
            CapabilitySlot(
                id=identifier,
                version=1,
                kind="guard",
                placements=("onEnter", "onExit"),
            )
            for identifier in identifiers
        )
        registry = load_extensions(policy, installed=(), builtins=rules)
        allowed = ServicePorts(
            attempt_preflight=qualified_attempt,
            write_authorization=lambda *_: WriteAuthorization(
                allowed=True, origin=AuthorityOrigin.REGISTERED
            ),
        )
        request = TransitionRequest(
            story=story,
            operation_id="promote",
            owner=owner,
            at=datetime.now(UTC).isoformat(),
            backend=repo,
            latest_snapshot=repo.tip,
            profile=profile,
            registry=registry,
            policy_digest=policy.source.digest,
            mode="enforce",
            guard=local_guard
            or (
                lambda call: verification(
                    call,
                    ordinary_source=lambda basis: evaluate_source_exit(
                        call, repo, binding, basis.candidate.source
                    ),
                    composed_source=None
                    if composed is None
                    else lambda basis: evaluate_source_exit(
                        call,
                        repo,
                        binding,
                        basis.candidate.source,
                        composed=composed.observe(call),
                        store=repo,
                    ),
                    managed_capture=lambda row: (
                        read_retained_capture(
                            repo, row, story=story, policy=policy.source.digest
                        )
                        is not None
                    ),
                )
            ),
            allowance_millis=3000,
            target="review",
            transact=lambda operation, pin: repo.mutate(
                anchor, operation, pin, ports=allowed
            ),
        )
        return transition(request).command

    def supersede(outcome):
        snapshot = repo.tip()
        raw = repo.read_blobs(snapshot.tree, (story_path,))[story_path]
        prepared, admitted, started, failed = superseding_managed_run(
            repo.state()
            .domains["attempts"]
            .attempts[binding.attempt]
            .executions[execution.execution_id][-1]
        )
        entries = (
            (prepared,)
            if outcome == "pending"
            else (prepared, admitted, started, failed)
        )
        updated = add_facts(
            raw,
            owner,
            policy.source.digest,
            "newer-verification",
            *(("core.execution.recorded", row, row.phase) for row in entries),
        )
        repo.publish({**repo.files[snapshot.tree], story_path: updated})

    return SimpleNamespace(
        repo=repo,
        story=story,
        binding=binding,
        anchor=anchor,
        ports=ports,
        policy=policy,
        execution=execution,
        review=review,
        enter_review=enter_review,
        supersede=supersede,
        hosted=hosted,
        checks=checks,
        answer=answer,
        evidence=evidence,
        identity_map=identity_map,
        envelope=envelope,
        manifest=custody / "manifest.json",
    )


def test_review_entry_retains_the_exact_tagged_source_lineage(source_boundary):
    b = source_boundary
    assert b.enter_review().local == LocalOutcome.COMPLETED
    guards = b.repo.state().domains["evidence"].facts["core.guard.evaluated"]
    decision = next(
        row.payload
        for row in guards
        if row.payload.guard == "core.dev.review-candidate-current"
    )
    retained = decision.source_commits
    assert retained.baseline == b.binding.source
    assert retained.candidate == b.hosted.source
    assert retained.commits == (b.hosted.source.commit,)
    admission = decision.candidate_admission
    assert admission.attempt == b.binding.attempt
    assert admission.generation == b.binding.generation
    assert admission.candidate.source == b.hosted.source
    assert admission.pull_request == b.hosted.pull_request
    assert admission.hosted_tested == b.hosted.tested
    assert b.review().local == LocalOutcome.COMPLETED
    (active,) = b.repo.state().domains["evidence"].effective_reviews.values()
    assert active.candidate_admission == admission
    assert admission.execution_proof in active.proof_refs


@pytest.mark.parametrize("outcome", ["pending", "failed"])
def test_review_activation_refuses_superseded_admission(source_boundary, outcome):
    b = source_boundary
    assert b.enter_review().local == LocalOutcome.COMPLETED
    b.supersede(outcome)
    result = b.review()
    state = b.repo.state()
    assert result.local == LocalOutcome.UNAVAILABLE, result
    assert not state.domains["evidence"].effective_reviews
    assert trips.current_attempt(state).clock_mode == "active"


@pytest.mark.parametrize("source_boundary", [True], indirect=True)
def test_dev_admission_refuses_older_run_that_finishes_after_newer_preparation(
    source_boundary,
):
    b = source_boundary
    before = b.repo.tip()
    assert b.enter_review().local == LocalOutcome.REFUSED
    assert b.repo.tip() == before
    assert not b.checks


def test_dev_admission_refuses_noncanonical_managed_capture(source_boundary):
    b = source_boundary
    b.manifest.write_bytes(b.manifest.read_bytes() + b" ")
    before = b.repo.tip()
    assert b.enter_review().local == LocalOutcome.REFUSED
    assert b.repo.tip() == before
    assert not b.checks


def test_review_activation_refuses_changed_hosted_tested_tree(source_boundary):
    b = source_boundary
    assert b.enter_review().local == LocalOutcome.COMPLETED
    provider = b.ports.candidate_verification
    mixed = replace(
        b.hosted, tested=b.hosted.tested.model_copy(update={"tree": "d" * 40})
    )
    alternate = replace(
        provider,
        basis=lambda call: replace(provider.basis(call), hosted=mixed),
        hosted=lambda subject: (subject, "passed"),
    )
    result = b.review(selected=replace(b.ports, candidate_verification=alternate))
    assert result.local == LocalOutcome.UNAVAILABLE, result
    assert not b.repo.state().domains["evidence"].effective_reviews


def assert_review_published(result):
    assert (result.local, result.publication) == (
        LocalOutcome.COMPLETED,
        PublicationOutcome.VERIFIED,
    ), result


@pytest.mark.parametrize(
    ("defect", "expected", "evidence"),
    [
        ("missing-response", LocalOutcome.UNAVAILABLE, "evidence"),
        ("missing-evaluator", LocalOutcome.UNAVAILABLE, "evaluator"),
        ("same-session", LocalOutcome.REFUSED, "same"),
        ("unknown-reviewer", LocalOutcome.REFUSED, "unknown"),
        ("incorrect-base", LocalOutcome.REFUSED, ""),
        ("tampered-capture", LocalOutcome.UNAVAILABLE, "capture"),
    ],
)
def test_review_refuses_invalid_evidence_without_a_write(
    source_boundary, defect, expected, evidence
):
    b = source_boundary
    before = b.repo.tip()
    options = {}
    if defect == "missing-response":
        b.answer.unlink()
    elif defect == "missing-evaluator":
        options["selected"] = ServicePorts()
    elif defect == "same-session":
        options["reviewer"] = {
            **b.envelope["reviewer"],
            "participant": b.envelope["implementations"][0],
        }
    elif defect == "unknown-reviewer":
        b.identity_map.write_text(dumps({"evidence": "unmapped", "bindings": []}))
    elif defect == "incorrect-base":
        options["source"] = {**b.envelope["source"], "base": "f" * 40}
    else:
        b.manifest.write_bytes(b.manifest.read_bytes() + b" ")
    result = b.review(**options)
    assert result.local == expected, result
    assert evidence in result.evidence[0].lower()
    assert b.repo.tip() == before and b.checks == []


def test_source_review_reads_envelope_alias_and_uses_target_proof_directory(
    source_boundary, tmp_path, monkeypatch
):
    alias = tmp_path / "review-alias.json"
    alias.symlink_to(source_boundary.evidence)

    selected_paths = []

    def selected_read(path):
        selected_paths.append(path)
        return path.read_bytes()

    monkeypatch.setattr(STATE_FILESYSTEM, "read", selected_read)

    assert_review_published(source_boundary.review(evidence_path=alias))
    assert selected_paths == [alias, source_boundary.identity_map]


def test_verified_review_retries_disjoint_cas_and_activates_once(source_boundary):
    b = source_boundary
    assert_review_published(b.review())
    early = b.repo.state()
    assert early.domains["evidence"].reviews["pass-1"].verdict == "pass"
    assert not early.domains["evidence"].effective_reviews
    capsule = activation.capsule_path(16, "pass-1")
    assert b.repo.read_blobs(b.repo.tip().tree, (capsule,))[capsule] is not None
    assert trips.current_attempt(early).clock_mode == "active" and b.checks == []
    assert_review_published(b.enter_review())
    assert b.checks == [b.hosted]

    def compete():
        b.repo.publish(
            {
                **b.repo.files[b.repo.tip().tree],
                ".aitm/README.md": b"Disjoint change.\n",
            }
        )

    b.repo.conflict = compete
    assert_review_published(b.review())
    (first, retry) = b.repo.checked
    assert first[0] != retry[0] and first[1] == retry[1]
    assert 1 < first[2] < retry[2]
    assert {item.path for item in first[1]} == {
        REVIEW_STORY,
        activation.capsule_path(16, "pass-1"),
    }
    assert len(b.checks) >= 3 and all(subject == b.hosted for subject in b.checks)
    tip = b.repo.tip()
    assert (
        b.repo.read_blobs(tip.tree, (".aitm/README.md",))[".aitm/README.md"]
        == b"Disjoint change.\n"
    )
    state = b.repo.state()
    effective = state.domains["evidence"].effective_reviews["pass-1"]
    assert (effective.generation, effective.activation_capture) == (
        1,
        b.envelope["source"]["input_manifest"],
    )
    attempt = trips.current_attempt(state)
    assert [clock.to_mode for clock in attempt.clocks] == ["active", "review-stopped"]
    bind = b.binding
    request = BindRequest(
        b.anchor,
        bind.scope,
        bind.purpose,
        "successor",
        attempt=bind.attempt,
        branch=bind.branch,
        source=bind.source,
        branch_mode="refactor",
    )
    successor = bind.model_copy(
        update={
            "session": request.session,
            "generation": 2,
            "planning": SourceSnapshot(commit=tip.revision, tree=tip.tree),
        }
    )
    with pytest.raises(BindingConflict, match="active implementation attempt"):
        binding_history.prepare_claim(
            Workspace(b.anchor), request, successor, bind, "rebound", None
        )
    assert b.repo.tip() == tip
    assert b.review().local == LocalOutcome.COMPLETED
    assert (
        b.repo.tip() == tip
        and len(trips.facts(b.repo.state(), "core.review.activated")) == 1
    )


def test_required_changes_resume_clock_and_time_limit_beats_new_pass(source_boundary):
    b = source_boundary
    assert_review_published(b.enter_review())
    assert_review_published(b.review())
    finding = {"finding_id": "required", "required": True, "disposition": "open"}
    assert_review_published(b.review("changes-1", "changes", findings=(finding,)))
    state = b.repo.state()
    assert not state.domains["evidence"].effective_reviews
    assert trips.current_attempt(state).clock_mode == "active"
    tip = b.repo.tip()
    assert b.review("pass-2").local == LocalOutcome.REFUSED
    assert b.repo.tip() == tip
    bind = b.binding
    overrun = overrun_activity(
        SimpleNamespace(
            session=bind.session,
            attempt=bind.attempt,
            generation=bind.generation,
            binding=bind.identity,
        )
    )
    stopped = b.review(
        "pass-2",
        selected=replace(b.ports, activity_observations=lambda _: overrun),
        findings=({**finding, "disposition": "resolved"},),
    )
    assert stopped.local == LocalOutcome.REFUSED, stopped
    state = b.repo.state()
    assert state.domains["evidence"].reviews["pass-2"].verdict == "pass"
    assert not state.domains["evidence"].effective_reviews
    assert trips.facts(state, "core.trip.recorded")[-1].cause == "time-limit"
    assert trips.current_attempt(state).clock_mode == "terminal-closed"


@pytest.fixture
def local_source_boundary(source_boundary, monkeypatch):
    from aitm_core.models.evidence import (
        LocalCandidateAdmissionEvidence,
        SourceCommitEvidence,
    )
    from aitm_core.models.operations import ReadExpectation
    from aitm_core.verification.local_candidate import (
        LocalCandidateBasis,
        LocalVerificationEffect,
    )

    fixture = source_boundary
    fixture.policy.config.providers.githost = "none"
    fixture.ports = replace(fixture.ports, candidate_verification=None)
    attempt = fixture.repo.state().domains["attempts"].attempts[fixture.binding.attempt]
    execution = attempt.executions[fixture.execution.execution_id][-1]
    admitted = LocalCandidateAdmissionEvidence(
        attempt=fixture.binding.attempt,
        generation=fixture.binding.generation,
        binding=fixture.binding.identity,
        repository=fixture.hosted.repository,
        target=fixture.hosted.target,
        target_base=fixture.binding.source,
        branch=fixture.binding.branch,
        authority_store=fixture.anchor.store.store_uuid,
        authority_ref=fixture.repo.ref,
        policy_digest=fixture.policy.source.digest,
        workflow_digest=fixture.policy.workflow.digest,
        policy_snapshot=SourceSnapshot(
            commit=fixture.policy.revision,
            tree=fixture.policy.tree,
        ),
        candidate=execution.candidate,
        execution_id=execution.execution_id,
        admission_commit=execution.admission_commit,
        execution_proof=execution.proof,
    )
    effect = LocalVerificationEffect(
        admitted,
        execution,
        fixture.manifest.read_bytes(),
        Mock(),
        ReadExpectation(path=".aitm/operations/local-test-marker.json", digest=None),
    )
    lineage = SourceCommitEvidence(
        baseline=admitted.target_base,
        candidate=admitted.candidate.source,
        commits=(admitted.candidate.source.commit,),
    )
    current = SimpleNamespace(
        target_ok=True, scope_ok=True, old_admission=admitted, lineage=lineage
    )

    def basis(raw):
        return LocalCandidateBasis(
            replace(effect, admission=current.old_admission),
            current.lineage,
            ReadExpectation(path=REVIEW_STORY, digest=sha256(raw).hexdigest()),
        )

    def observe(installation, *, binding, checked, snapshot, raw):
        from aitm_core.verification.local_candidate import LocalCandidateHold

        assert installation is fixture.anchor
        assert (binding.identity, binding.generation) == (
            fixture.binding.identity,
            fixture.binding.generation,
        )
        assert checked.policy == fixture.policy
        assert snapshot == fixture.repo.tip()
        if not current.target_ok:
            raise LocalCandidateHold(
                "blocked", "candidate-target-stale", "Exact target advanced."
            )
        return basis(raw)

    monkeypatch.setattr(activation, "qualify_local_candidate", observe)
    monkeypatch.setattr(
        activation,
        "read_local_effectiveness",
        lambda *_, **__: effect if current.scope_ok else None,
    )
    fixture.local_guard = lambda call: basis(call.blobs[REVIEW_STORY]).guard(call.phase)
    fixture.current = current
    fixture.local_admission = admitted
    return fixture


@pytest.mark.parametrize("early", [True, False])
def test_local_review_uses_entry_proof_and_stops_once(local_source_boundary, early):
    b = local_source_boundary

    def state():
        current = b.repo.state()
        return current.domains["evidence"], current.domains["attempts"].attempts[
            b.binding.attempt
        ]

    def reconcile():
        return activation.reconcile_review(
            activation.ReviewAuthority(
                Workspace(b.anchor),
                16,
                b.binding.identity,
                b.binding.generation,
                b.binding.session,
                b.ports,
            )
        ).command

    if early:
        assert_review_published(b.review(selected=b.ports))
        evidence, attempt = state()
        assert len(evidence.reviews) == 1
        assert not evidence.effective_reviews
        assert attempt.clock_mode == "active"
    assert b.enter_review(b.local_guard).local == LocalOutcome.COMPLETED

    if early:
        assert_review_published(reconcile())
    else:
        assert_review_published(b.review(selected=b.ports))
    evidence, attempt = state()
    (active,) = evidence.effective_reviews.values()
    assert active.local_candidate_admission == b.local_admission
    assert attempt.clock_mode == "review-stopped"
    before = b.repo.tip()
    assert_review_published(reconcile())
    assert b.repo.tip() == before
    b.current.scope_ok = False
    with pytest.raises(
        activation.ReviewUnavailable, match="effective local review proof"
    ):
        reconcile()
    assert b.repo.tip() == before


@pytest.mark.parametrize(
    "failure",
    [
        "legacy-entry",
        "target-advance",
        "lineage-drift",
        "generation-drift",
        "capsule-source",
        "current-read-unavailable",
    ],
)
def test_local_review_never_falls_back_or_moves_clock_on_mismatch(
    local_source_boundary, failure
):
    b = local_source_boundary
    if failure == "legacy-entry":
        assert b.enter_review().local == LocalOutcome.COMPLETED
        before = b.repo.tip()
        result = b.review(selected=b.ports)
        assert result.local == LocalOutcome.UNAVAILABLE
        assert b.repo.tip() == before
        return
    assert_review_published(b.review(selected=b.ports))
    assert b.enter_review(b.local_guard).local == LocalOutcome.COMPLETED
    before = b.repo.tip()
    if failure == "target-advance":
        b.current.target_ok = False
    elif failure == "lineage-drift":
        b.current.lineage = b.current.lineage.model_copy(
            update={"commits": (b.local_admission.target_base.commit,)}
        )
    elif failure in {"generation-drift", "capsule-source"}:
        state = b.repo.state()
        recorded = state.domains["evidence"].reviews["pass-1"]
        if failure == "generation-drift":
            state.domains["evidence"].reviews["pass-1"] = recorded.model_copy(
                update={"generation": 2}
            )
        else:
            state.domains["evidence"].reviews["pass-1"] = recorded.model_copy(
                update={"source": b.local_admission.target_base}
            )
        view = activation._load(
            activation.ReviewAuthority(
                Workspace(b.anchor),
                16,
                b.binding.identity,
                1,
                b.binding.session,
                b.ports,
            )
        )
        view.evidence.reviews["pass-1"] = state.domains["evidence"].reviews["pass-1"]
        with pytest.raises(
            activation.ReviewUnavailable, match="no longer matches local admission"
        ):
            activation._reconcile(view, None)
        assert b.repo.tip() == before
        return
    else:
        b.current.target_ok = False
    with pytest.raises(activation.ReviewUnavailable):
        activation.reconcile_review(
            activation.ReviewAuthority(
                Workspace(b.anchor),
                16,
                b.binding.identity,
                1,
                b.binding.session,
                b.ports,
            )
        )
    assert b.repo.tip() == before
    assert (
        b.repo.state().domains["attempts"].attempts[b.binding.attempt].clock_mode
        == "active"
    )

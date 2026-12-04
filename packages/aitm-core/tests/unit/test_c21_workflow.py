"""Local numbering, finalization and CLI replay over immutable fixture Git data."""

from dataclasses import replace
from datetime import UTC, datetime
from json import loads
from pathlib import Path
from types import SimpleNamespace

import pytest
from typer.testing import CliRunner

from aitm_core.cli import stories
from aitm_core.cli.app import build_cli
from aitm_core.drafts import CreateEntity, Intake
from aitm_core.graduation import (
    FinalizerRegistry,
    GraduationService,
    completed_record,
    ordinary_finalization,
)
from aitm_core.models.common import LocalOutcome, PublicationOutcome, RefObservation
from aitm_core.models.config import DeliveryTarget
from aitm_core.models.identity import FrozenFinalization
from aitm_core.models.lifecycle import Estimate
from aitm_core.models.operations import (
    EventAppend,
    FinalizationIntent,
    PreflightOutcome,
    ReadExpectation,
    RelatedWriteSet,
    story_event_path,
)
from aitm_core.providers.backlog import ActionKey, PublishedStory
from aitm_core.providers.local import LocalBacklog, ProjectionRecord
from aitm_core.relationships import read_graph
from aitm_core.services import preflight_policy
from aitm_core.setup import init as bootstrap
from aitm_core.store import fetch
from aitm_core.store.continuity import ContinuityStatus, SharedFrontier
from aitm_core.store.fetch import Freshness, RefreshedViews
from tests.integration.test_c11 import policy_inputs as policy_inputs
from tests.integration.test_c22 import (
    OWNER,
    PROFILE,
    STAMP,
    graduation_preflight,
    with_attempt,
)
from tests.support.c07 import DEFAULT, installation
from tests.support.c21 import AllocatorRepository
from tests.support.planning_repository import REMOTE
from tests.unit.test_c19_workflow import draft

LOCAL_REF = "refs/heads/project/records"
SEMANTIC = FinalizationIntent(
    kind="fixture.candidate", version=1, related_preconditions=(), payload=b"typed"
)


@pytest.fixture
def boundary(monkeypatch):
    repositories = {}

    def repository(root, ref):
        repo = repositories[Path(root)]
        assert ref in {
            repo.ref,
            "refs/heads/aitm-graduation-probe",
            "refs/heads/aitm-bootstrap-probe",
        }
        return repo

    def refresh(request):
        repo = request.installation.repository
        remote = request.installation.store.planning_remote
        shared = None
        if remote is not None:
            assert remote == REMOTE
            if repo.offline:
                shared = SharedFrontier(
                    ContinuityStatus.STALE,
                    repo.genesis.revision,
                    repo.shared.revision,
                    None,
                    False,
                )
            else:
                repo.observe_shared()
                observation = RefObservation(
                    ref=repo.ref, remote=remote, observed_commit=repo.shared.revision
                )
                shared = SharedFrontier(
                    ContinuityStatus.VERIFIED,
                    repo.genesis.revision,
                    repo.shared.revision,
                    observation,
                    False,
                )
        return RefreshedViews(
            local=RefObservation(ref=DEFAULT, observed_commit=repo.code.revision),
            planning=RefObservation(ref=repo.ref, observed_commit=repo.tip().revision),
            shared=shared,
            code_freshness=Freshness.FRESH if remote else Freshness.LOCAL_ONLY,
        )

    monkeypatch.setattr(stories, "Repository", repository)
    monkeypatch.setattr(bootstrap, "Repository", repository)
    monkeypatch.setattr(fetch, "refresh_refs", refresh)

    def register(repo):
        repo.root.mkdir()
        repositories[repo.root] = repo

    def cli(repo, *args):
        monkeypatch.chdir(repo.root)
        result = CliRunner().invoke(build_cli(), ["--json", "graduate", *args])
        assert result.exit_code == 0, (result.output, result.exception)
        return loads(result.output)

    return SimpleNamespace(register=register, cli=cli)


def finalizer(repo):
    choices = []

    def finalize(request, candidate):
        assert request == SEMANTIC
        child = candidate.child
        path = story_event_path(child)
        assert repo.read_blobs(candidate.snapshot.tree, (path,))[path] is None
        choices.append((child, candidate.snapshot.revision, candidate.events.operation))
        event = candidate.events.encode(
            child,
            "core.estimate.set",
            candidate.tails[child],
            Estimate(phase="refine", agent_hours=1, size="S", priority="P1"),
            "candidate-estimate",
        )
        return RelatedWriteSet(
            read_set=(ReadExpectation(path=path, digest=None),),
            events=(EventAppend(story=child, records=(event,)),),
        )

    return FinalizerRegistry().register_candidate_finalizer(
        SEMANTIC.kind, 1, finalize
    ), choices


def shared_fixture(tmp_path, boundary, *slugs):
    seeds = [draft(slug, slug) for slug in slugs]
    repo = AllocatorRepository(
        tmp_path / "left",
        {entity.document: raw for entity, raw in seeds},
        workflow=PROFILE.replace('"plan"', '"backlog"').encode(),
    )
    boundary.register(repo)

    def allocator(worker):
        anchor = installation(worker, worker.genesis.revision)
        anchor = replace(
            anchor, store=anchor.store.model_copy(update={"planning_remote": REMOTE})
        )
        policy = preflight_policy(anchor).policy
        assert policy is not None
        bootstrap._record_installation(anchor, policy.revision)
        return LocalBacklog(GraduationService(anchor, OWNER, stamp=STAMP))

    return repo, allocator, [entity for entity, _ in seeds]


def intent(allocator, entity, op, *, semantic=False):
    service = allocator.service
    prepared = service.prepare_draft(
        entity.identity,
        op,
        DeliveryTarget(repository=service.installation.code_repository, ref=DEFAULT),
    )
    if semantic:
        return prepared.model_copy(
            update={"finalization": FrozenFinalization.from_intent(SEMANTIC)}
        )
    return prepared


def assert_heads(repo):
    assert repo._git("for-each-ref", "--format=%(refname)", "refs/heads") == (
        b"refs/heads/records\nrefs/heads/trunk\n"
    )


def test_shared_allocator_rebuilds_losing_candidate(tmp_path, monkeypatch, boundary):
    repo, allocator, (left_entity, right_entity) = shared_fixture(
        tmp_path, boundary, "left-draft", "right-draft"
    )
    left = allocator(repo)
    rival = repo.join_worker(tmp_path / "right")
    boundary.register(rival)
    right = allocator(rival)
    right_intent = intent(right, right_entity, "right-intent")
    pristine = repo.tip()
    left_ordinary = intent(left, left_entity, "left-intent")
    assert (
        left_ordinary.source.snapshot.commit
        == right_intent.source.snapshot.commit
        == pristine.revision
    )
    build = GraduationService.build

    def fail_after_proposal(_service, _intent, issue, *_args, **_kwargs):
        assert issue.number == 1
        raise RuntimeError("Injected after proposal")

    with monkeypatch.context() as patch:
        patch.setattr(GraduationService, "build", fail_after_proposal)
        with pytest.raises(RuntimeError, match="Injected"):
            left.graduate(left_ordinary, ordinary_finalization())
    assert repo.tip() == repo.shared == pristine
    assert not any(
        path.startswith(".aitm/stories/") for path in repo.trees[pristine.tree]
    )
    assert not repo.pushes and not repo.outbound
    assert GraduationService.build is build

    registry, choices = finalizer(repo)
    left = LocalBacklog(replace(left.service, registry=registry))
    left_intent = intent(left, left_entity, "left-intent", semantic=True)
    winner_tips = []

    def compete(revision, expected):
        assert repo.tip() == pristine and repo.tip().revision == expected
        assert (
            revision != expected and repo.parent(repo.read_tree(revision)) == expected
        )
        assert not any(
            path.startswith(".aitm/stories/") for path in repo.trees[pristine.tree]
        )
        assert story_event_path(1) in repo.trees[repo.read_tree(revision).tree]
        winner = right.graduate(right_intent, ordinary_finalization())
        assert winner.issue.number == 1
        winner_tips.append(repo.shared)

    repo.before_send = compete
    result = left.graduate(left_intent, SEMANTIC)
    assert (
        result.issue.number == 2
        and result.command.publication == PublicationOutcome.VERIFIED
    )
    (winner,) = winner_tips
    assert [child for child, _, _ in choices] == [1, 2]
    assert [snapshot for _, snapshot, _ in choices] == [
        pristine.revision,
        winner.revision,
    ]
    assert choices[0][2] != choices[1][2]
    (lost, expected, accepted), (landed, retried, verified) = repo.pushes
    assert (expected, accepted, retried, verified) == (
        pristine.revision,
        False,
        winner.revision,
        True,
    )
    assert repo.parent(repo.read_tree(lost)) == pristine.revision
    assert landed == repo.tip().revision == repo.shared.revision
    assert rival.pushes == [(winner.revision, pristine.revision, True)]
    graph = read_graph(repo, repo.tip())
    assert "refine" not in graph.stories[1].estimates
    assert graph.stories[2].estimates["refine"].agent_hours == 1
    assert left._retained_intent("left-intent") == left_intent
    assert any(
        ref.startswith("refs/aitm/recovery/") and oid == lost
        for ref, oid in repo.outbound.items()
    )
    assert not any(
        ref.startswith("refs/aitm/recovery/") and oid == lost
        for ref, oid in rival.outbound.items()
    )
    assert left.graduate(left_intent, SEMANTIC).issue == result.issue
    assert boundary.cli(repo, "resume", "left-intent")["issue"] == 2
    assert boundary.cli(repo, "--draft", left_entity.identity)["issue"] == 2
    assert len(choices) == len(repo.pushes) == 2 and repo.shared.revision == landed
    assert_heads(repo)


def test_shared_graduation_recovers_lost_reply_and_projects_once(tmp_path, boundary):
    repo, allocator, (first, second, third) = shared_fixture(
        tmp_path, boundary, "first", "second", "third"
    )
    backlog = allocator(repo)
    for number, entity in enumerate((first, second), 1):
        prepared = intent(backlog, entity, f"seed-{number}")
        assert (
            backlog.graduate(prepared, ordinary_finalization()).issue.number == number
        )
    origin = story_event_path(1)
    raw = repo.trees[repo.shared.tree][origin]
    repo.shared = repo.create_commit(
        repo.shared, {origin: with_attempt(raw, 1)}, "fixture attempt"
    )
    request = intent(backlog, third, "third", semantic=True)
    pin = repo.tip()
    registry, choices = finalizer(repo)
    service = replace(backlog.service, registry=registry)
    blocked_calls = []
    denied = replace(
        service, ports=graduation_preflight(blocked_calls, PreflightOutcome.BLOCKED)
    )
    previous_pushes = list(repo.pushes)
    for candidate in (service, denied):
        result = LocalBacklog(candidate).graduate(request, SEMANTIC)
        assert result.issue is None and repo.tip() == repo.shared == pin
        assert repo.pushes == previous_pushes
    assert blocked_calls
    passed = []
    repo.lose_reply = True
    result = LocalBacklog(
        replace(service, ports=graduation_preflight(passed))
    ).graduate(request, SEMANTIC)
    assert (
        result.issue.number == 3
        and result.command.publication == PublicationOutcome.VERIFIED
    )
    assert [choice[0] for choice in choices] == [3] * len(choices)
    assert passed == [choices[-1][2]]
    assert repo.pushes[len(previous_pushes) :] == [
        (repo.shared.revision, pin.revision, True)
    ]
    published = repo.tip()
    assert read_graph(repo, published).stories[3].estimates["refine"].agent_hours == 1
    resumed = boundary.cli(repo, "resume", "third")
    assert resumed["issue"] == 3 and resumed["pending"] == ["project-backlog:third"]
    action = backlog.project_latest(
        PublishedStory(issue=result.issue, planning_commit=published.revision),
        ActionKey(operation_id="third", action_id="project-backlog"),
    )
    assert action.status == "completed"
    projected = repo.tip()
    path = backlog._projection_path(request.source)
    assert (
        ProjectionRecord.model_validate_json(repo.trees[projected.tree][path]).result
        == action
    )
    assert boundary.cli(repo, "resume", "third")["pending"] == []
    assert repo.tip() == repo.shared == projected
    assert repo.parent(projected) == published.revision
    assert len(repo.pushes) == len(previous_pushes) + 2
    assert set(read_graph(repo, projected).stories) == {1, 2, 3}


def test_unavailable_shared_frontier_cannot_allocate(tmp_path, boundary):
    repo, allocator, (source,) = shared_fixture(tmp_path, boundary, "offline")
    backlog = allocator(repo)
    request = intent(backlog, source, "offline")
    before = repo.tip()
    repo.offline = True
    result = backlog.graduate(request, ordinary_finalization())
    assert (
        result.issue is None
        and result.command.publication == PublicationOutcome.PENDING
    )
    assert result.command.local in {LocalOutcome.UNAVAILABLE, LocalOutcome.CONFLICT}
    assert repo.tip() == repo.shared == before
    assert not repo.pushes and backlog._retained_intent("offline") is None
    assert_heads(repo)


@pytest.fixture
def local_setup(tmp_path, boundary, policy_inputs):
    repo = AllocatorRepository(tmp_path / "local", {}, local_ref=LOCAL_REF)
    boundary.register(repo)
    request = bootstrap.InitRequest(
        repo.root,
        "trunk",
        "project/records",
        review_policy=Path(policy_inputs[1]).read_text(),
        workflow=PROFILE.replace('"plan"', '"backlog"'),
    )
    assert repo._ref(LOCAL_REF) is None
    proposal = bootstrap.prepare_init(request)
    assert repo.bootstrap_requests == [
        (("mktree",), b""),
        (("commit-tree", repo.genesis.tree, "-m", "aitm-planning-root: v1"), None),
        (
            ("update-ref", "--stdin"),
            (
                f"start\noption no-deref\ncreate {LOCAL_REF} {proposal.initial_tip}\n"
                "prepare\ncommit\n"
            ).encode(),
        ),
    ]
    pending = bootstrap.resume_init(request, proposal.operation_id)
    assert pending.command.publication == PublicationOutcome.PENDING
    assert pending.command.pending == ("committed-bootstrap-policy",)
    assert repo.trees[repo.code.tree] == {}
    exact = {
        name: (repo.root / name).read_bytes()
        for name in (".aitm.toml", "aitm-workflow.toml", ".gitignore")
    }
    assert exact[".aitm.toml"] == proposal.config.encode()
    assert exact["aitm-workflow.toml"] == proposal.workflow.encode()
    repo.code = repo.create_commit(repo.code, exact, "Land local policy")
    resumed = bootstrap.resume_init(request, proposal.operation_id)
    assert resumed.command.local == LocalOutcome.COMPLETED
    assert resumed.command.publication == PublicationOutcome.NOT_APPLICABLE
    anchor, revision = bootstrap._active_installation(repo)
    assert (
        anchor.store.planning_ref == LOCAL_REF
        and anchor.store.code_default_ref == DEFAULT
    )
    assert revision == repo.code.revision and anchor == resumed.installation
    return repo, anchor


def local_create(anchor, title):
    repo = anchor.repository
    policy = preflight_policy(anchor).policy
    assert policy is not None
    created = Intake(
        anchor,
        repo.tip(),
        policy.source.digest,
        OWNER,
        datetime(2026, 11, 27, tzinfo=UTC),
    ).create_draft(CreateEntity(title, "Original local body\n"))
    assert created.command.publication == PublicationOutcome.NOT_APPLICABLE
    return created


@pytest.fixture
def local_epic(local_setup, boundary):
    repo, anchor = local_setup
    created = local_create(anchor, "Local epic")
    before = repo.tip()
    head = boundary.cli(repo, "--draft", created.identity, "--kind", "epic")
    return repo, anchor, created, before, head


def test_local_bootstrap_and_cli_graduation_make_one_planning_commit(
    local_epic, boundary
):
    repo, anchor, created, before, head = local_epic
    assert head["issue"] == 1 and head["publication"] == "not-applicable"
    after = repo.tip()
    code = repo.code
    assert repo.parent(after) == before.revision
    moved = ".aitm/stories/000/1/draft.md"
    event = story_event_path(1)
    bodies = repo.read_blobs(after.tree, (created.document, moved, event))
    assert bodies[created.document] is None
    assert bodies[moved] == repo.trees[before.tree][created.document]
    facts = loads(bodies[event].splitlines()[0])["data"]
    assert facts["kind"] == "epic" and facts["initial_state"]["state_id"] == "backlog"
    assert facts["delivery_target"] == {
        "repository": anchor.code_repository,
        "ref": DEFAULT,
    }
    assert boundary.cli(repo, "--draft", created.identity)["issue"] == 1
    assert boundary.cli(repo, "resume", head["operation_id"])["issue"] == 1
    assert repo.tip() == after and repo.code == code and not repo.pushes


def test_local_attempt_preflight_protects_number_and_tip(local_epic):
    repo, anchor, _, _, head = local_epic
    assert head["issue"] == 1
    after = repo.tip()
    origin = story_event_path(1)
    raw = repo.trees[after.tree][origin]
    attempt = repo.create_commit(
        after, {origin: with_attempt(raw, 1)}, "fixture attempt"
    )
    assert repo.compare_and_swap(attempt.revision, after.revision)
    second = local_create(anchor, "Local attempt preflight")
    service = GraduationService(anchor, OWNER, stamp=STAMP)
    request = intent(LocalBacklog(service), second, "local-preflight")
    pin = repo.tip()
    blocked = []
    denied = replace(
        service, ports=graduation_preflight(blocked, PreflightOutcome.BLOCKED)
    )
    for candidate in (service, denied):
        result = LocalBacklog(candidate).graduate(request, ordinary_finalization())
        assert result.issue is None and repo.tip() == pin
        assert set(read_graph(repo, pin).stories) == {1}
    assert blocked
    passed = []
    result = LocalBacklog(
        replace(service, ports=graduation_preflight(passed))
    ).graduate(request, ordinary_finalization())
    assert result.issue.number == 2 and len(passed) == 1
    assert repo.parent(repo.tip()) == pin.revision and not repo.pushes
    assert completed_record(repo, repo.tip(), request.source).issue == result.issue

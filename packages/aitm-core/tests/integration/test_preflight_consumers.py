"""C70 qualification of the installed C31 policy at its consumer boundaries."""

import sys
from concurrent.futures import ThreadPoolExecutor
from contextlib import chdir, contextmanager
from dataclasses import dataclass, replace
from datetime import UTC, datetime
from hashlib import sha256
from json import dumps, loads
from unittest.mock import patch

import pytest
from typer.testing import CliRunner

from aitm_core.cli.app import build_cli
from aitm_core.graduation import (
    GraduationConflict,
    GraduationService,
    completed_record,
    ordinary_finalization,
)
from aitm_core.models.attempts import AttemptRecord
from aitm_core.models.binding import Binding, StoryRef
from aitm_core.models.common import LocalOutcome, PublicationOutcome
from aitm_core.models.config import DeliveryTarget
from aitm_core.models.operations import (
    AuthorityOrigin,
    OperationOwner,
    PreflightOutcome,
    WriteAuthorization,
    story_event_path,
)
from aitm_core.planning_evidence import PlanningContext, reconcile_attempt
from aitm_core.providers.backlog import ActionKey, GraduationIntent, PublishedStory
from aitm_core.providers.local import LocalBacklog, ProjectionRecord
from aitm_core.relationships import read_graph
from aitm_core.rules.expansion import expand
from aitm_core.rules.trips import current_attempt, facts, preflight_attempt
from aitm_core.services import (
    INSTALLED_ATTEMPT_PREFLIGHT,
    ServicePorts,
    backend,
    expansion_graduation,
    installed_attempt_observation,
    mutate,
    preflight_policy,
)
from aitm_core.setup.init import _active_installation
from aitm_core.store.backend import _preflight
from aitm_core.store.publication import Publisher
from aitm_core.store.workspace import Workspace
from tests.integration import test_provisional_implementation as adoption
from tests.integration import test_provisional_plan as provisional
from tests.integration.test_c08 import git
from tests.integration.test_c22 import OWNER, PROFILE, create_draft, with_attempt
from tests.integration.test_c61 import _added, _write
from tests.support.c07 import DEFAULT, PLANNING, WORKFLOW, installation, settings_at
from tests.support.c30 import prepare_expand_cli, seed
from tests.support.shared_store import SharedStoreFixture
from tests.unit.test_c15 import graduated
from tests.unit.test_c21_workflow import boundary as boundary
from tests.unit.test_c21_workflow import local_create
from tests.unit.test_c21_workflow import local_setup as local_setup
from tests.unit.test_c21_workflow import policy_inputs as policy_inputs


@pytest.fixture(scope="module")
def report(tmp_path_factory):
    scratch = tmp_path_factory.mktemp("c70")
    with SharedStoreFixture.create(
        scratch, scratch / "failure.json", with_planning_root=True
    ) as fixture:
        return qualify_preflight_consumers(fixture)


def test_reconcile_with_real_preflight(report):
    assert report.refusal == "provisional-implementation-pending"
    assert report.attachment == report.replay


def test_provisional_attempt_with_real_preflight(report):
    assert report.original.started.provisional
    assert report.original.started == report.attached.started
    assert report.original.clocks == report.attached.clocks
    assert report.original.allowance_millis == report.attached.allowance_millis
    assert report.original.used_millis == report.attached.used_millis
    assert report.attached.clock_mode == "active"


@pytest.mark.parametrize("case", ["local-build", "shared-build", "compete-lost-ack"])
def test_expand_with_real_preflight(case, request, tmp_path, monkeypatch):
    if case == "compete-lost-ack":
        proof = request.getfixturevalue("report")
        assert proof.candidates == (17, 18)
        assert proof.winner == 18
        assert proof.trip == "second-expansion"
    else:
        with SharedStoreFixture.create(
            tmp_path, tmp_path / "failure.json", with_planning_root=True
        ) as fixture:
            if case == "local-build":
                _local_failure(
                    fixture, request.getfixturevalue("local_setup"), monkeypatch
                )
            else:
                _shared_failure(fixture)


@contextmanager
def _decisions():
    """Read C31 returns without occupying the policy port."""
    assert ServicePorts().attempt_preflight is INSTALLED_ATTEMPT_PREFLIGHT
    rows = []
    previous = sys.getprofile()

    def observe(frame, event, result):
        if event != "return" or result is None:
            return
        if frame.f_code is _preflight.__code__:
            assert result.origin is not AuthorityOrigin.FIXTURE
        if frame.f_code is expansion_graduation.__code__:
            assert result.ports.attempt_installation is result.installation
            assert result.ports.attempt_preflight is INSTALLED_ATTEMPT_PREFLIGHT
        if frame.f_code is not preflight_attempt.__code__:
            return
        caller = frame.f_back
        assert caller.f_code is installed_attempt_observation.__code__
        assert caller.f_locals["ports"].attempt_preflight is INSTALLED_ATTEMPT_PREFLIGHT
        operation = frame.f_locals["context"].operation
        assert result.preflight.origin is AuthorityOrigin.REGISTERED
        rows.append(
            (
                operation.intent.kind,
                caller.f_back.f_code.co_name,
                result.preflight.outcome,
                result.preflight.reason,
            )
        )

    sys.setprofile(observe)
    try:
        yield rows
    finally:
        sys.setprofile(previous)


def _blocked_build(service, intent, issue, *args, **kwargs):
    assert issue.number == 17
    raise GraduationConflict("C70 construction failure")


def _reserved(repo, snapshot):
    graph = read_graph(repo, snapshot)
    state = graph.states[16]
    active = current_attempt(state)
    assert active.clock_mode == "expansion-paused" and not active.closed
    (reserved,) = facts(state, "core.expansion.reserved")
    assert reserved.attempt == active.started.attempt
    return graph, GraduationIntent.model_validate_json(reserved.intent)


def _only_reservation(repo):
    snapshot = repo.tip()
    graph, intent = _reserved(repo, snapshot)
    assert set(graph.stories) == {16}
    assert not facts(graph.states[16], "core.expansion.recorded")
    assert not facts(graph.states[16], "core.expansion.reservation-resolved")
    assert completed_record(repo, snapshot, intent.source) is None


def _local_failure(fixture, local_setup, monkeypatch):
    repo, anchor = local_setup
    seed(repo, story_event_path(16), with_attempt(graduated(), 16))
    draft = local_create(anchor, "Local child")
    prepare_expand_cli(repo, anchor, monkeypatch)
    monkeypatch.chdir(repo.root)
    args = [
        "--json",
        "expand",
        "16",
        "--kind",
        "story",
        "--draft",
        draft.identity,
        "--reason",
        "Blocker",
        "--binding",
        "fixture-binding",
        "--generation",
        "1",
        "--session",
        "writer",
    ]
    with _decisions() as rows, fixture.faults.allocation(_blocked_build):
        result = CliRunner().invoke(build_cli(), args)
    outcome = loads(result.stdout)
    assert outcome["local"] == "conflict" and outcome["evidence"] == [
        "C70 construction failure"
    ]
    _committed(rows, "expand")
    _only_reservation(repo)


def _committed(rows, kind):
    assert {
        caller
        for op, caller, decision, _ in rows
        if op == kind and decision is PreflightOutcome.PASSED
    } >= {"_stop_before_dispatch", "check"}, rows


def _shared(fixture):
    left, _ = fixture.clones
    root = left.parent(left.tip())
    config = settings_at(root).replace(
        'branch = "records"', 'branch = "records"\nremote = "origin"'
    )
    workflow = PROFILE.replace('"plan"', '"backlog"').encode()
    anchors = []
    for repo in fixture.clones:
        code = repo.facts.seed(
            None, {".aitm.toml": config.encode(), WORKFLOW: workflow}, "Policy"
        )
        repo.facts.refs[DEFAULT] = code.revision
        repo.facts.checkouts[repo.root] = DEFAULT
        repo.facts.head = DEFAULT
        anchor = installation(repo, root)
        anchors.append(
            replace(
                anchor,
                store=anchor.store.model_copy(update={"planning_remote": "origin"}),
            )
        )
    initial = loads(graduated())
    initial["data"]["initial_state"] = {
        "workflow_id": "delivery",
        "revision": sha256(workflow).hexdigest(),
        "state_id": "build",
        "label": "Develop",
    }
    start = left.create_commit(
        left.tip(),
        {story_event_path(16): with_attempt(dumps(initial).encode() + b"\n", 16)},
        "Origin",
    )
    assert left.compare_and_swap(start.revision, left.tip().revision)
    Publisher(anchors[0], ServicePorts())._push(start.revision, left.parent(start))
    draft = create_draft(anchors[0], "Blocking child")
    owner = OperationOwner(actor=OWNER.actor, binding="fixture-binding", generation=1)
    service = expansion_graduation(anchors[0], owner)
    assert service.ports.attempt_preflight is INSTALLED_ATTEMPT_PREFLIGHT
    assert service.ports.attempt_installation is anchors[0]
    return service, anchors[1], draft


def _shared_failure(fixture):
    service, _, draft = _shared(fixture)
    with (
        _decisions() as rows,
        fixture.faults.allocation(_blocked_build),
        pytest.raises(GraduationConflict, match="C70 construction failure"),
    ):
        expand(service, 16, draft.identity, "defect", "Blocker")
    _committed(rows, "expand")
    repo = service.installation.repository
    assert repo.tip().revision == fixture.git(fixture.remote, "rev-parse", PLANNING)
    _only_reservation(repo)


def _race(fixture):
    service, other, draft = _shared(fixture)
    repo = service.installation.repository
    competitor = LocalBacklog(
        GraduationService(
            other, OWNER, ports=ServicePorts(activity_observations=lambda _: ())
        )
    )
    ordinary = create_draft(service.installation, "Competing ordinary story")
    competition = competitor.service.prepare_draft(
        ordinary.identity,
        "competing-graduation",
        DeliveryTarget(repository=other.code_repository, ref=DEFAULT),
    )
    barrier = fixture.barrier("first-candidate")
    candidates = []
    acknowledged = []
    push = Publisher._push

    def compete():
        barrier.wait_until_paused()
        try:
            return competitor.graduate(competition, ordinary_finalization())
        finally:
            barrier.release()

    def lose_ack():
        acknowledged.append(fixture.git(fixture.remote, "rev-parse", PLANNING))
        raise OSError("Lost ACK after shared acceptance")

    def send(publisher, tip, expected):
        if publisher.repository is repo:
            graph = read_graph(repo, repo.read_tree(tip))
            records = facts(graph.states[16], "core.expansion.recorded")
            if records:
                (child,) = records
                candidates.append(child.child)
                if len(candidates) == 1:
                    _only_reservation(repo)
                    # C64's cat-file adapter looks up both ref and raw object IDs in refs.
                    _, request = _reserved(repo, repo.tip())
                    oid = repo.resolve_retained_ref(
                        LocalBacklog(service)._intent_ref(request.operation_id)
                    )
                    assert repo.facts.objects[oid] == request.model_dump_json().encode()
                    repo.facts.refs[oid] = oid
                    barrier.pause()
                    assert rival.result().issue.number == 17
                    assert (
                        fixture.git(fixture.remote, "rev-parse", PLANNING) != expected
                    )
                else:
                    with (
                        patch.object(publisher, "_push", push.__get__(publisher)),
                        fixture.faults.publication_ack(publisher, lose_ack),
                    ):
                        return publisher._push(tip, expected)
        return push(publisher, tip, expected)

    args = (service, 16, draft.identity, "defect", "Blocker")
    with (
        ThreadPoolExecutor(max_workers=1) as pool,
        patch.object(Publisher, "_push", send),
        _decisions() as rows,
    ):
        rival = pool.submit(compete)
        result = expand(*args)
        assert rival.result().command.publication == PublicationOutcome.VERIFIED
    assert result.command.local == LocalOutcome.COMPLETED, result
    assert result.command.publication == PublicationOutcome.VERIFIED
    assert sum(
        op == "core.graduated"
        and route == "check"
        and decision is PreflightOutcome.PASSED
        for op, route, decision, _ in rows
    ) == len(candidates)
    _committed(rows, "expand")
    _committed(rows, "core.graduated")
    winner = result.issue.number
    tip = repo.tip()
    assert acknowledged == [tip.revision]
    assert fixture.git(fixture.remote, "rev-parse", PLANNING) == tip.revision
    graph, intent = _reserved(repo, tip)
    assert graph.stories[16].relationships.blocked_by == (winner,)
    assert graph.stories[winner].relationships.blocking == (16,)
    assert graph.stories[17].relationships.blocking == ()
    assert graph.stories[winner].graduation.source_id == draft.identity
    for name in ("core.expansion.recorded", "core.expansion.reservation-resolved"):
        (fact,) = facts(graph.states[16], name)
        assert fact.child == winner and fact.reservation == intent.operation_id
    receipt = completed_record(repo, tip, intent.source)
    assert receipt.intent == intent and receipt.issue == result.issue
    competing_tip = repo.read_tree(repo.parent(tip))
    intermediate, held = _reserved(repo, competing_tip)
    assert held == intent and set(intermediate.stories) == {16, 17}
    assert not facts(intermediate.states[16], "core.expansion.reservation-resolved")
    reserved, held = _reserved(repo, repo.read_tree(repo.parent(competing_tip)))
    assert held == intent and set(reserved.stories) == {16}
    with _decisions() as replay:
        same = expand(*args)
    assert (
        "expand",
        "bound_attempt_check",
        PreflightOutcome.PASSED,
        "activity-unknown",
    ) in replay
    assert same.issue == result.issue and repo.tip() == tip
    assert same.command.operation_id == result.command.operation_id
    backlog = LocalBacklog(service)
    action = backlog.project_latest(
        PublishedStory(issue=result.issue, planning_commit=tip.revision),
        ActionKey(operation_id=intent.operation_id, action_id="project-backlog"),
    )
    assert action.status == "completed", action
    projection = backlog._projection_path(intent.source)
    projected = repo.tip()
    assert repo.parent(projected) == tip.revision
    assert (
        ProjectionRecord.model_validate_json(
            repo.read_blobs(projected.tree, (projection,))[projection]
        ).result
        == action
    )
    _reserved(repo, projected)
    with _decisions() as denied:
        second = expand(service, 16, ordinary.identity, "story", "Another blocker")
    assert (
        "expand",
        "bound_attempt_check",
        PreflightOutcome.BLOCKED,
        "second-expansion",
    ) in denied, denied
    assert second.command.local == LocalOutcome.REFUSED and second.command.evidence == (
        "second-expansion",
    ), second
    assert second.issue is None
    stopped = read_graph(repo, repo.tip())
    assert set(stopped.stories) == {16, 17, winner}
    assert repo.parent(repo.tip()) == projected.revision
    assert stopped.stories[16].relationships.blocked_by == (winner,)
    assert stopped.stories[winner].relationships.blocking == (16,)
    assert completed_record(repo, repo.tip(), intent.source) == receipt
    (trip,) = facts(stopped.states[16], "core.trip.recorded")
    attempt = current_attempt(stopped.states[16])
    assert trip.proof_refs == (f"planning:{projected.revision}",)
    assert (
        trip.attempt == attempt.started.attempt
        and attempt.closed
        and attempt.clock_mode == "terminal-closed"
    )
    assert stopped.stories[16].workflow_state.state_id == "backlog"
    assert repo.tip().revision == fixture.git(fixture.remote, "rev-parse", PLANNING)
    return tuple(candidates), winner, trip.cause


@dataclass(frozen=True)
class QualificationReport:
    original: AttemptRecord
    attached: AttemptRecord
    refusal: str
    attachment: str
    replay: str
    candidates: tuple[int, ...]
    winner: int
    trip: str


def _cli(root, *args):
    with chdir(root):
        result = CliRunner().invoke(build_cli(), ["--json", *map(str, args)])
    assert result.stdout, (args, result.exception)
    return loads(result.stdout), result.exit_code


def _unqualified(anchor, policy, holder, original):
    repo = anchor.repository
    owner = OperationOwner(
        actor=OWNER.actor, binding=holder.identity, generation=holder.generation
    )

    def publish(op, snapshot):
        def authorize(candidate, change):
            return WriteAuthorization(
                allowed=candidate == owner and change == op.change,
                origin=AuthorityOrigin.REGISTERED,
            )

        return mutate(
            anchor, op, snapshot, ports=ServicePorts(write_authorization=authorize)
        )

    ctx = PlanningContext(
        backend=backend(repo, anchor.store),
        snapshot=repo.tip(),
        owner=owner,
        policy_digest=policy.source.digest,
        operation_id="unqualified-adoption",
        at=datetime.now(UTC).isoformat(),
        publish=publish,
        scope=holder.scope,
        source=holder.source,
    )
    with _decisions() as rows:
        refused = reconcile_attempt(
            ctx, attempt=original.started.attempt, generation=original.generation
        )
    assert refused.command.local == LocalOutcome.REFUSED, refused
    assert (
        "attempt.reconcile",
        "check",
        PreflightOutcome.BLOCKED,
        "provisional-implementation-pending",
    ) in rows, rows
    assert repo.tip() == ctx.snapshot
    return refused.reason


def _adopt(scratch, monkeypatch):
    review = (
        "[review]" + settings_at("0" * 40).split("[review]")[1].split("[workflow]")[0]
    )
    path = _write(scratch / "review.toml", review)
    with patch.object(provisional, "cli", _cli), _decisions() as rows:
        case = provisional.accept_provisional_plan(
            scratch, monkeypatch, ("--review-policy", path)
        )
    root, repo, story = case.root, case.repo, case.story
    anchor, _ = _active_installation(repo)
    policy = preflight_policy(anchor).policy
    planning = Workspace(anchor).lookup(StoryRef(story=story))
    journal = story_event_path(story)
    _, raw, state = provisional._story(repo, journal)
    original = current_attempt(state)
    failed = {
        g.guard
        for g in facts(state, "core.guard.evaluated")
        if g.mode == "advisory" and not g.ok
    }
    assert {"core.plan.pickup-basis-current", "core.dev.binding-ready"} <= failed
    assert (
        "workspace-sync",
        "bound_attempt_check",
        PreflightOutcome.PASSED,
        "activity-unknown",
    ) in rows
    _committed(rows, "plan.accept")
    plan = state.domains["lifecycle"].accepted_documents["plan"]

    def reject(args):
        before = repo.tip()
        denied, status = _cli(root, *args)
        assert (status, denied["local"]) == (1, "refused")
        assert (
            "Reconciliation requires the current implementation binding."
            in denied["evidence"]
        )
        assert repo.tip() == before

    reject(adoption._reconcile(story, planning, original))
    git(root, "branch", adoption.BRANCH.removeprefix("refs/heads/"), policy.revision)
    bound, status = _cli(
        root,
        "bind",
        story,
        "--implementation",
        "--recover",
        planning.identity,
        "--generation",
        planning.generation,
        "--session",
        planning.session,
        "--session-namespace",
        adoption.NAMESPACE,
        "--session-provider",
        adoption.PROVIDER,
        "--attempt",
        original.started.attempt,
        "--branch",
        adoption.BRANCH,
        "--branch-mode",
        "existing",
        "--commit",
        policy.revision,
        "--tree",
        policy.tree,
        "--path",
        case.path,
    )
    assert status == 0, bound
    holder = Binding.model_validate_json(bound["evidence"][0])
    assert holder.generation == planning.generation + 1
    _, reserved, reserved_state = provisional._story(repo, journal)
    assert current_attempt(reserved_state) == original
    (reservation,) = _added(raw, reserved)
    assert reservation["type"] == "core.session.started"
    args = adoption._reconcile(story, holder, original)
    reject(
        tuple(
            "another-attempt" if value == original.started.attempt else value
            for value in args
        )
    )
    refusal = _unqualified(anchor, policy, holder, original)
    with _decisions() as decisions:
        result, status = _cli(root, *args)
    assert status == 0, result
    _committed(decisions, "attempt.reconcile")
    final, log, state = provisional._story(repo, journal)
    (attachment,) = _added(reserved, log)
    assert (
        attachment["type"] == "core.attempt.reconciled"
        and attachment["operation_id"] == result["operation_id"]
    )
    attached = current_attempt(state)
    assert (
        attached.binding,
        attached.generation,
        attached.source,
        attached.plan_generation,
    ) == (holder.identity, holder.generation, holder.source, plan.plan_generation)
    assert attached.initial_implementation_event == reservation["id"]
    assert provisional._start_and_clock(raw) == provisional._start_and_clock(log)
    replay, status = _cli(root, *args)
    assert status == 0 and repo.tip() == final
    return original, attached, refusal, result["operation_id"], replay["operation_id"]


def qualify_preflight_consumers(fixture: SharedStoreFixture) -> QualificationReport:
    race = _race(fixture)
    with pytest.MonkeyPatch.context() as monkeypatch:
        adoption_proof = _adopt(fixture.remote.parent, monkeypatch)
    return QualificationReport(*adoption_proof, *race)

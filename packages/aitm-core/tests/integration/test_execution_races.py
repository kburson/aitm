"""C65 execution fences with installed commands, disposable Git and C64 faults."""

from contextlib import chdir, contextmanager
from dataclasses import dataclass, replace
from datetime import datetime, timedelta
from json import loads
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import pytest

from aitm_core import services
from aitm_core.activity import ingest_activity
from aitm_core.cli import lifecycle
from aitm_core.cli.explanation import explain_installed
from aitm_core.events import core_reducers, fold
from aitm_core.execution.admission import AdmissionService, ExecutionRequest
from aitm_core.execution.executor import Executor, ProcessOutcome, dispatch
from aitm_core.graduation import GraduationService, completed_record
from aitm_core.models.attempts import ExecutionCandidate
from aitm_core.models.events import EventActor
from aitm_core.models.operations import (
    AuthorityOrigin,
    OperationOwner,
    PreflightOutcome,
)
from aitm_core.providers.identity import reservation_root
from aitm_core.relationships import read_graph
from aitm_core.rules.expansion import expand, resolve_expansion
from aitm_core.rules.trips import current_attempt, facts
from aitm_core.services import ServicePorts, expansion_graduation, preflight_policy
from aitm_core.store.objects import Repository
from aitm_core.store.workspace import Workspace
from aitm_core.verification.local_candidate import qualify_local_candidate
from tests.integration.test_c08 import git
from tests.integration.test_c32 import overrun_activity
from tests.integration.test_c61 import (
    AUTHOR,
    CLOCK,
    PLANNING,
    _added,
    _coords,
    _person,
    _rows,
    _write,
)
from tests.integration.test_core_walk import (
    CANDIDATE,
    FixturePolicy,
    LocalWalk,
    _integrate_and_close,
    _isolated_git,
    _verified_review,
    run_core_walk,
)
from tests.support.c07 import settings_at
from tests.support.shared_store import SharedStoreFixture, run_schedule

PENDING = "Expansion resolution is pending."


@dataclass(frozen=True)
class Observation:
    cause: str
    events: tuple[str, ...]
    receipt: str
    revision: str


@dataclass(frozen=True)
class QualificationReport:
    control_activation: str
    control_close: str
    cases: tuple[Observation, ...]


def _policy(root):
    # Reuse the existing explicit declared-manual policy, including its independence rule.
    review = settings_at("a" * 40).split("[review]")[1].split("[workflow]")[0]
    return FixturePolicy(
        "parkingless", _write(root / "review.toml", "[review]" + review)
    )


@contextmanager
def _baseline():
    with TemporaryDirectory() as scratch, pytest.MonkeyPatch.context() as env:
        _isolated_git(env)
        root = Path(scratch).resolve()
        policy = _policy(root)
        report = run_core_walk(policy, root)
        assert report.verification.source == report.source
        assert report.verification.result == "passed"
        assert report.signoff.disposition == "delivered"
        assert report.delivery.review.activation_event and report.restarted_operation
        yield (
            policy,
            report.delivery.review.activation_event,
            report.restarted_operation,
        )


def _ready(policy, root, *, shared=False, review_id="c49-peer"):
    walk = LocalWalk(policy, root, shared=shared)
    author = walk.pickup()
    source = walk.work(author)
    if shared:
        # Probe the actual child independently of Core's receipt and run-log writes.
        marker = root / "checker-launches"
        with (walk.root / "checker.py").open("a") as checker:
            checker.write(
                f"with open({str(marker)!r}, 'a') as log: log.write('started\\n')\n"
            )
        git(
            walk.root,
            "commit",
            "-qam",
            f"[#{walk.story}] Record C65 checker starts",
            "--amend",
        )
        source = source.model_copy(
            update={
                "commit": git(walk.root, "rev-parse", "HEAD"),
                "tree": git(walk.root, "rev-parse", "HEAD^{tree}"),
            }
        )
    path, receipt = walk.managed(author)
    if shared:
        assert marker.read_text() == "started\n"
    assert receipt.source == source
    tip, raw, _ = walk.published()
    holder = Workspace(walk.installation).require(
        author.scope, author.identity, author.generation, author.session
    )
    basis = qualify_local_candidate(
        walk.installation,
        binding=holder,
        checked=preflight_policy(walk.installation),
        snapshot=tip,
        raw=raw,
    )
    assert basis.admission.execution_proof == receipt.proof
    walk.review(review_id, author, basis.source, [_person(AUTHOR, "fixture")])
    (review,) = _added(raw, walk.published()[1])
    assert review["type"] == "core.review.recorded"
    assert review["data"]["source"] == source.model_dump()
    assert not walk.published()[2].domains["evidence"].effective_reviews

    def eligible():
        # A read-only CLI cannot refresh remote authority. Supply the installed evaluator
        # with actual fresh shared views for this positive control.
        if shared:
            checked = preflight_policy(walk.installation)
            tip = walk.published()[0]
            assert checked.views.shared.valid_tip == tip.revision
            detail, messages = explain_installed(
                "c65-eligible-edge", walk.story, tip, walk.installation, checked.views
            )
            assert detail and (detail.source, detail.target, detail.outcome) == (
                "dev",
                "review",
                "completed",
            ), messages
        else:
            detail = walk.explain("dev", "review")
        assert {(g.guard, g.slot, g.status, g.code) for g in detail.guards} == {
            (CANDIDATE, slot, "pass", "exact-local-candidate-verification-current")
            for slot in ("onExit", "onEnter")
        }
        return detail.policy_digest

    def retained():
        assert type(receipt).model_validate_json(path.read_bytes()) == receipt
        assert git(walk.root, "rev-parse", "HEAD") == source.commit
        return receipt.proof

    run_schedule(
        65, (("eligible review edge", eligible), ("retained candidate", retained))
    )
    return walk, author, source, path, receipt


def _allocation(walk, author, fixture):
    draft = walk.command(
        "draft",
        "new",
        "C65 blocked work",
        *walk.read_flags,
        "--body-file",
        walk.scratch / "scope.md",
    )
    owner = OperationOwner(
        actor=EventActor(kind="tool", harness="aitm-cli", session=author.session),
        binding=author.identity,
        generation=author.generation,
    )
    service = expansion_graduation(walk.installation, owner)
    build = GraduationService.build
    offered = []

    def lose_reply(selected, intent, issue, *args, **kwargs):
        build(selected, intent, issue, *args, **kwargs)
        offered.append((intent, issue))
        raise TimeoutError("C65 local identity response lost before commit")

    before = walk.published()[1]
    with (
        fixture.faults.allocation(lose_reply),
        pytest.raises(TimeoutError, match="C65 local identity"),
    ):
        expand(
            service, walk.story, draft["entity"]["identity"], "story", "C65 dependency"
        )
    ((intent, issue),) = offered
    pin, raw, state = walk.published()
    reserved, clock = _added(before, raw)
    assert reserved["type"] == "core.expansion.reserved"
    assert reserved["data"]["reservation"] == intent.operation_id
    assert clock["type"] == CLOCK and clock["data"]["cause_event_id"] == reserved["id"]
    active = current_attempt(state)
    assert active.clock_mode == "expansion-paused"
    assert (active.binding, active.generation) == (author.identity, author.generation)
    assert all(run[-1].phase == "finished" for run in active.executions.values())
    assert issue.number not in read_graph(walk.repo, pin).stories
    assert completed_record(walk.repo, pin, intent.source) is None
    external = f"{reservation_root(intent.source.semantic_key)}/reservation.json"
    assert walk.blob(pin, external) is None
    return owner, intent, pin, external, reserved["id"]


def _resume(walk, owner, intent, pin):
    assert walk.repo.tip() == pin
    before = walk.published()[1]
    document = intent.source.entity.document
    draft = walk.blob(pin, document)
    assert draft
    result = resolve_expansion(
        expansion_graduation(walk.installation, owner), walk.story, intent.operation_id
    )
    assert result.command.local == "completed", result
    tip, raw, state = walk.published()
    resolved, resumed = _added(before, raw)
    assert resolved["type"] == "core.expansion.reservation-resolved"
    assert resolved["data"]["disposition"] == "no-child"
    assert resolved["data"]["proof_refs"] == [f"local-allocation-fenced:{pin.revision}"]
    assert (
        resumed["type"] == CLOCK and resumed["data"]["cause_event_id"] == resolved["id"]
    )
    assert current_attempt(state).clock_mode == "active"
    assert (
        walk.blob(tip, document) == draft
        and completed_record(walk.repo, tip, intent.source) is None
    )
    assert set(read_graph(walk.repo, tip).stories) == {walk.story}
    return resolved["id"]


def _activate(walk, author, source):
    walk.promote("review", author)
    _, entry, state = walk.published()
    assert not state.domains["evidence"].effective_reviews
    assert current_attempt(state).clock_mode == "active"
    args = ("evidence", "reconcile", walk.story, *_coords(author))
    for first in (True, False):
        result = walk.command(*args, outcome="unavailable")
        assert "verified-delivery-required" in result["evidence"]
        if first:
            activated = walk.published()[:2]
        else:
            assert walk.published()[:2] == activated
    active, stop = _added(entry, activated[1])
    assert active["type"] == "core.review.activated"
    assert active["data"]["review_id"] == "c49-peer"
    assert active["data"]["source"] == source.model_dump()
    assert stop["type"] == CLOCK and stop["data"]["cause_event_id"] == active["id"]
    assert active["operation_id"] == stop["operation_id"]
    return active


def _promote(walk, author, ports=ServicePorts()):
    with chdir(walk.root):
        return lifecycle.handle(
            ("promote",),
            tuple(map(str, (walk.story, "--target", "review", *_coords(author)))),
            ports=ports,
        )


def _expansion(fixture, ready):
    walk, author, source, path, receipt = ready
    owner, intent, pin, _, reserved = _allocation(walk, author, fixture)
    before = walk.invariant()
    retained = path.read_bytes()
    test = walk.command("test", walk.story, *_coords(author), outcome="refused")
    assert test["evidence"] == [
        "Execution requires the current active implementation binding."
    ]
    observations = []
    observe = services.installed_attempt_observation

    def record(*args, **kwargs):
        result, graph = observe(*args, **kwargs)
        observations.append((args[1].snapshot, result.preflight))
        return result, graph

    with patch.object(services, "installed_attempt_observation", record):
        refused = _promote(walk, author)
    assert (refused.local, refused.evidence) == ("refused", (PENDING,))
    assert any(
        snapshot == pin
        and check.origin == AuthorityOrigin.REGISTERED
        and check.outcome == PreflightOutcome.BLOCKED
        and check.reason == PENDING
        for snapshot, check in observations
    )
    sign = walk.command(*walk.signoff("paused", author), outcome="refused")
    assert sign["evidence"] == [
        "Unresolved attempt or execution authority fences sign-off."
    ]
    assert walk.invariant() == before and path.read_bytes() == retained
    resolved = _resume(walk, owner, intent, pin)
    # A second run changes execution identity, so renew the review against its proof.
    fresh, active = _verified_review(walk, author, source)
    assert fresh.source == source and fresh.proof != receipt.proof
    _, close, _, tip, _ = _integrate_and_close(walk, author, source, active)
    assert close.disposition == "delivered"
    return Observation(
        PENDING, (reserved, resolved, active["id"]), receipt.proof, tip.revision
    )


def _rebuild(fixture, ready):
    walk, author, source, path, receipt = ready
    owner, intent, pin, external, reserved = _allocation(walk, author, fixture)
    # A competing reservation is sufficient to deny local non-issuance.
    competing = walk.repo.create_commit(
        pin, {external: b"reserved"}, "Competing identity pin"
    )
    assert walk.repo.compare_and_swap(competing.revision, pin.revision)
    try:
        held = resolve_expansion(
            expansion_graduation(walk.installation, owner),
            walk.story,
            intent.operation_id,
        )
        assert held.command.local == "refused"
        assert (
            held.reason
            == "A no-child disposition needs terminal non-issuance authority."
        )
        assert walk.repo.tip() == competing
    finally:
        assert walk.repo.compare_and_swap(pin.revision, competing.revision)
    resolved = _resume(walk, owner, intent, pin)
    active = _activate(walk, author, source)
    tip, raw, _ = walk.published()
    # Every prefix is read and folded independently, without the workspace projection.
    journal = walk.blob(tip, walk.journal).splitlines(keepends=True)
    assert b"".join(journal) == raw
    clocks = []
    for end, line in enumerate(journal, 1):
        row = loads(line)
        if row["type"] not in {CLOCK, "core.review.recorded"}:
            continue
        state = fold(journal[:end], core_reducers())
        attempt = current_attempt(state)
        if row["type"] == "core.review.recorded":
            assert (
                not state.domains["evidence"].effective_reviews
                and attempt.clock_mode == "active"
            )
        else:
            clocks.append((attempt.clock_mode, attempt.clocks[-1].cause_event_id))
    assert [mode for mode, _ in clocks] == [
        "active",
        "expansion-paused",
        "active",
        "review-stopped",
    ]
    causes = tuple(cause for _, cause in clocks[1:])
    assert causes == (reserved, resolved, active["id"])
    assert path.read_bytes() and current_attempt(state).clock_mode == "review-stopped"
    return Observation("review-stopped", causes, receipt.proof, tip.revision)


def _stop(walk, author, receipt, *, race=False):
    attempt = current_attempt(walk.published()[2])
    (sample,) = overrun_activity(receipt.request)
    start = attempt.clocks[-1].observed_at
    end = start + timedelta(milliseconds=attempt.allowance_millis + 1)
    records = ingest_activity(
        sample.producer,
        (
            replace(
                sample.observation, observed_at=start, recorded_at=end, ended_at=end
            ),
        ),
    ).records
    assert records[0].qualified
    ports = ServicePorts(activity_observations=lambda _: records)
    # Move only the installed lifecycle command's observation time to the fixture cutoff.
    with patch.object(lifecycle, "datetime", wraps=datetime) as clock:
        clock.now.return_value = end
        if race:
            pin = walk.repo.tip()
            other = walk.repo.create_commit(
                pin,
                {str(walk.directory / "attachments/c65-peer.md"): b"disjoint\n"},
                "C65 peer",
            )
            cas = Repository.compare_and_swap
            lost = []

            def interleave(repo, new, expected):
                if not lost and repo.ref == PLANNING and expected == pin.revision:
                    assert cas(repo, other.revision, expected)
                    lost.append(new)
                return cas(repo, new, expected)

            with patch.object(Repository, "compare_and_swap", interleave):
                conflict = _promote(walk, author, ports)
            assert conflict.local == "conflict" and len(lost) == 1, conflict
            assert walk.repo.tip() == other and walk.blob(
                other, walk.journal
            ) == walk.blob(pin, walk.journal)
        refused = _promote(walk, author, ports)
    assert (refused.local, refused.evidence) == ("refused", ("time-limit",)), refused
    tip, raw, state = walk.published()
    (trip,) = facts(state, "core.trip.recorded")
    assert (
        trip.cause == "time-limit" and sample.observation.source_id in trip.proof_refs
    )
    assert current_attempt(state).clock_mode == "terminal-closed"
    assert not state.domains["evidence"].effective_reviews
    (event,) = [row for row in _rows(raw) if row["type"] == "core.trip.recorded"]
    return tip, event["id"]


def _trip(_fixture, ready):
    walk, author, source, path, receipt = ready
    service = AdmissionService(walk.installation)
    request = ExecutionRequest(
        story=walk.story,
        binding=author.identity,
        session=author.session,
        generation=author.generation,
        attempt=author.attempt,
        candidate=ExecutionCandidate(source=source),
        request_id="c65-late",
        executor="fixture",
        action_key="managed-verification",
    )
    issued = service.admit(request)
    assert issued.admission is not None, issued
    before = walk.repo.tip()
    plan = walk.root / walk.plan
    accepted = walk.blob(before, walk.plan)
    authored = accepted + b"\nUnpublished C65 authored change.\n"
    plan.write_bytes(authored)
    launches = []
    stops = []

    def launch(selected):
        launches.append(selected)

        def wait():
            try:
                stops.append(_stop(walk, author, receipt, race=True))
            except Exception as error:
                # Executor turns callback exceptions into uncertain results.
                pytest.fail(f"Trip interleave failed: {error!r}")
            return ProcessOutcome("passed", "C65 observed completion")

        return wait

    executor = Executor(request.executor, launch)
    result = dispatch(service, issued.admission, executor)
    assert (
        result.observed and result.observed.outcome == "passed" and not result.effective
    ), result
    assert not dispatch(service, issued.admission, executor).effective
    assert launches == [request]
    ((stopped, event),) = stops
    tip, raw, state = walk.published()
    assert walk.blob(tip, walk.plan) == accepted and plan.read_bytes() == authored
    assert (
        walk.blob(tip, str(walk.directory / "attachments/c65-peer.md")) == b"disjoint\n"
    )
    assert path.read_bytes() and not state.domains["evidence"].effective_reviews
    assert (
        current_attempt(state).executions[request.execution_id][-1] == result.observed
    )
    assert not any(
        row["type"] == "core.review.activated"
        for row in _added(walk.blob(stopped, walk.journal), raw)
    )
    return Observation("time-limit", (event,), receipt.proof, tip.revision)


def _offline(_fixture, ready):
    walk, author, _, path, receipt = ready
    stale, raw, _ = walk.published()
    runs = path.parent.parent
    markers = {p: p.read_bytes() for p in runs.glob("*/stdout.log")}
    assert markers and path.with_name("stdout.log") in markers
    stopped, event = _stop(walk, author, receipt)
    assert git(walk.bare, "rev-parse", PLANNING) == stopped.revision
    assert walk.repo.compare_and_swap(stale.revision, stopped.revision)
    offline = walk.scratch / "offline.git"
    walk.bare.rename(offline)
    try:
        result = walk.command(
            "test", walk.story, *_coords(author), outcome="unavailable"
        )
        assert result["evidence"] == ["Fresh execution authority is unavailable."], (
            result
        )
        assert walk.state()[:2] == (stale, raw)
    finally:
        offline.rename(walk.bare)
    refused = walk.command("test", walk.story, *_coords(author), outcome="refused")
    assert refused["evidence"] == [
        "Execution requires the current active implementation binding."
    ], refused
    assert walk.published()[0] == stopped
    assert {p: p.read_bytes() for p in runs.glob("*/stdout.log")} == markers
    assert (walk.scratch / "checker-launches").read_text() == "started\n"
    return Observation("admission-fenced", (event,), receipt.proof, stopped.revision)


def _case(fixture, policy, scenario):
    scratch = TemporaryDirectory(prefix="aitm-c65-", delete=False)
    root = Path(scratch.name).resolve()
    try:
        ready = _ready(
            policy,
            root,
            shared=scenario is _offline,
            review_id="c65-early" if scenario is _expansion else "c49-peer",
        )
        observed = scenario(fixture, ready)
    except BaseException as error:
        error.add_note(f"Retained C65 workspace and results at {root}")
        raise
    scratch.cleanup()
    return observed


def run_execution_races(fixture: SharedStoreFixture) -> QualificationReport:
    with _baseline() as (policy, activation, close):
        return QualificationReport(
            activation,
            close,
            tuple(
                _case(fixture, policy, scenario)
                for scenario in (_expansion, _offline, _trip, _rebuild)
            ),
        )


@pytest.fixture(scope="module")
def baseline():
    with _baseline() as control:
        yield control[0]


@pytest.fixture
def shared_store(tmp_path):
    with SharedStoreFixture.create(tmp_path, tmp_path / "c65-failure.json") as fixture:
        yield fixture


def test_expansion_completion_fence(shared_store, baseline):
    assert _case(shared_store, baseline, _expansion).cause == PENDING


def test_shared_stop_no_test_launch(shared_store, baseline):
    assert _case(shared_store, baseline, _offline).cause == "admission-fenced"


def test_trip_before_sync_and_pass(shared_store, baseline):
    assert _case(shared_store, baseline, _trip).cause == "time-limit"


def test_reservation_and_review_rebuild(shared_store, baseline):
    assert _case(shared_store, baseline, _rebuild).cause == "review-stopped"

"""Exercise defect applicability against real pinned journals."""

from dataclasses import replace
from hashlib import sha256
from json import dumps, loads

import pytest

from aitm_core.events import core_reducers, fold
from aitm_core.machine.guards import GuardCall, _design
from aitm_core.machine.transitions import transition
from aitm_core.models.binding import StoryRef
from aitm_core.models.common import LocalOutcome
from aitm_core.models.events import EventActor
from aitm_core.models.lifecycle import Estimate
from aitm_core.models.operations import (
    AuthorityOrigin,
    OperationOwner,
    WriteAuthorization,
    story_event_path,
)
from aitm_core.planning_evidence import PlanningContext, exempt_design, run_estimate
from aitm_core.reviews.acceptance import accept_document
from aitm_core.reviews.turns import ReviewContext
from aitm_core.services import ServicePorts
from aitm_core.store.memory_backend import MemoryBackend
from tests.unit.test_c15 import graduated
from tests.unit.test_c26_acceptance import (
    DESIGN_PATH,
    PLAN_PATH,
    document,
    record,
)
from tests.unit.test_c26_acceptance import policy as policy
from tests.unit.test_c28_transitions import context as context

LOG = story_event_path(16)
REASON = "correction follows affected work"


def planning_context(origin="draft", case="clean", kind="defect"):
    event = loads(graduated())
    event["data"].update(
        kind=kind, source_kind=origin, parent=10 if origin == "plan-entry" else None
    )
    if kind == "defect" and case != "missing":
        event["data"]["design_exemption"] = REASON
    raw = dumps(event).encode() + b"\n"
    files = {PLAN_PATH: document("C", role="plan", path=PLAN_PATH).raw}
    if case == "artifact":
        files[DESIGN_PATH.replace("current", "alternate")] = b"placeholder"
    if case == "approval":
        event.update(
            type="core.doc.accepted",
            sequence=2,
            id="placeholder",
            prior_log_digest=sha256(raw).hexdigest(),
            data=dict(
                role="design",
                path=DESIGN_PATH,
                canonical_version="aitm.authored-content/v1",
                canonical_digest="a" * 64,
                raw_digest="b" * 64,
                review_refs=["placeholder"],
                levels=["xpr"],
                policy_digest="c" * 64,
                source_planning_sha="e" * 40,
                plan_generation=1,
            ),
        )
        raw += dumps(event).encode() + b"\n"
    files[LOG] = raw
    backend = MemoryBackend(
        files,
        ports=ServicePorts(
            write_authorization=lambda *_: WriteAuthorization(
                allowed=True, origin=AuthorityOrigin.FIXTURE
            )
        ),
    )
    return PlanningContext(
        backend,
        backend.snapshot(),
        OperationOwner(actor=EventActor(kind="tool"), binding="bound", generation=1),
        "c" * 64,
        "operation",
        "2026-12-29T12:00:00Z",
        backend.transact,
        StoryRef(story=16),
    )


def life(c):
    return fold(
        c.backend.read(c.snapshot, (LOG,))[LOG].splitlines(True), core_reducers()
    ).domains["lifecycle"]


@pytest.mark.parametrize("origin", ["draft", "plan-entry"])
@pytest.mark.parametrize("kind", ["story", "defect", "spike", "epic"])
def test_only_exempt_defect_passes_without_own_design(origin, kind):
    c = planning_context(origin, kind=kind)
    call = GuardCall(
        "core.design.accepted-current",
        1,
        "onEnter",
        c.snapshot,
        life(c),
        None,
        {},
        c.policy_digest,
    )
    assert _design(call).status == ("pass" if kind == "defect" else "blocked")


@pytest.mark.parametrize("origin", ["draft", "plan-entry"])
@pytest.mark.parametrize(
    "case,reason",
    [
        ("missing", "design exempt"),
        ("clean", "investigation"),
        ("artifact", "artifact"),
        ("approval", "approval"),
    ],
)
def test_plan_refuses_defect_before_publication(origin, case, reason, policy):
    c = planning_context(origin, case)
    review = ReviewContext(
        c.backend, c.snapshot, c.owner, c.policy_digest, c.operation_id, c.at, c.publish
    )
    coords = dict(role="plan", path=PLAN_PATH)
    r = accept_document(
        "plan",
        (record("sar", "C", **coords),),
        document("C", **coords),
        policy,
        context=review,
        proof_paths=(),
    )
    assert r.command.local == LocalOutcome.REFUSED
    assert reason in r.reason
    assert c.backend.snapshot() == c.snapshot


@pytest.mark.parametrize("origin", ["draft", "plan-entry"])
def test_existing_defect_can_record_once_then_refine(origin):
    c = planning_context(origin, "missing")
    first = c.backend.read(c.snapshot, (LOG,))[LOG]
    result = exempt_design(c)
    assert result.command.local == LocalOutcome.COMPLETED, result.reason
    current = replace(c, snapshot=c.backend.snapshot(), operation_id="retry")
    assert life(current).design_exemption == REASON
    assert c.backend.read(current.snapshot, (LOG,))[LOG].startswith(first)
    assert exempt_design(current).command.local == LocalOutcome.COMPLETED
    assert c.backend.snapshot() == current.snapshot
    answer = run_estimate(
        current,
        Estimate(phase="refine", agent_hours=2, size="S", priority="P1"),
        source="estimate",
        rationale="small",
    )
    assert answer.command.local == LocalOutcome.COMPLETED, answer.reason


@pytest.mark.parametrize("origin", ["draft", "plan-entry"])
@pytest.mark.parametrize(
    "case,reason",
    [
        ("missing", "design exempt"),
        ("clean", "investigation"),
        ("artifact", "artifact"),
        ("approval", "approval"),
    ],
)
def test_activation_stops_before_preparation(context, origin, case, reason):
    c = planning_context(origin, case)
    data = c.backend.read(
        c.snapshot, (LOG, PLAN_PATH, DESIGN_PATH.replace("current", "alternate"))
    )
    first, *rest = data[LOG].splitlines()
    event = loads(first)
    profile = context.profile
    event["data"]["initial_state"].update(
        workflow_id=profile.id,
        revision=profile.source.digest,
        state_id="plan",
        label="Prepare",
    )
    raw = dumps(event).encode() + b"\n"
    for line in rest:
        raw += (
            dumps(loads(line) | dict(prior_log_digest=sha256(raw).hexdigest())).encode()
            + b"\n"
        )
    store = MemoryBackend({k: v for k, v in data.items() if v} | {LOG: raw})
    before = store.snapshot()
    result = transition(replace(context, story=16, backend=store))
    assert result.command.local == LocalOutcome.REFUSED, result
    assert reason in result.reason
    assert store.snapshot() == before


@pytest.mark.parametrize("kind", ["story", "epic", "spike"])
@pytest.mark.parametrize("origin", ["draft", "plan-entry"])
def test_direct_plan_requires_own_design_even_with_applicable_parent(
    policy, kind, origin
):
    from aitm_core.models.operations import ReadExpectation
    from aitm_core.reviews.acceptance import ApplicabilityResult

    c = planning_context(origin, kind=kind)
    review = ReviewContext(
        c.backend, c.snapshot, c.owner, c.policy_digest, c.operation_id, c.at, c.publish
    )
    coords = dict(role="plan", path=PLAN_PATH)
    r = accept_document(
        "plan",
        (record("sar", "C", **coords),),
        document("C", **coords),
        policy,
        context=review,
        proof_paths=(),
        applicability=lambda *_: ApplicabilityResult(
            "current", (ReadExpectation(path=LOG, digest="a" * 64),)
        ),
    )
    assert r.command.local == LocalOutcome.REFUSED and "own design" in r.reason
    assert exempt_design(c).command.local == LocalOutcome.REFUSED
    assert c.backend.snapshot() == c.snapshot


@pytest.mark.parametrize("case", ["artifact", "approval"])
def test_exemption_cannot_cover_conflicting_evidence(case):
    c = planning_context(case=case)
    assert exempt_design(c).command.local == LocalOutcome.REFUSED
    assert c.backend.snapshot() == c.snapshot


def test_closed_defect_cannot_gain_an_exemption():
    c = planning_context(case="missing")
    raw = c.backend.read(c.snapshot, (LOG,))[LOG]
    event = loads(raw)
    source = event["data"]["initial_state"]
    event.update(
        type="core.state.changed",
        id="closed",
        sequence=2,
        prior_log_digest=sha256(raw).hexdigest(),
        data={
            "from": source,
            "to": source | dict(terminal=True, state_id="done", label="Done"),
            "edge": dict(
                id="close",
                workflow_id="core",
                revision="c" * 64,
                source="backlog",
                target="done",
                kind="terminal",
            ),
            "mode": "enforce",
            "disposition": "abandoned",
        },
    )
    store = MemoryBackend({LOG: raw + dumps(event).encode() + b"\n"})
    closed = replace(c, backend=store, snapshot=store.snapshot())
    assert life(closed).workflow_state.terminal
    assert exempt_design(closed).command.local == LocalOutcome.REFUSED
    assert store.snapshot() == closed.snapshot


@pytest.mark.parametrize("origin", ["draft", "plan-entry"])
def test_jit_does_not_activate_a_retained_correction_plan(origin):
    from aitm_core.documents import canonicalize
    from aitm_core.jit import Baseline, Coverage
    from aitm_core.models.attempts import SourceSnapshot
    from aitm_core.models.documents import DocumentSchema
    from aitm_core.planning_evidence import record_jit

    c = planning_context(origin)
    data = c.backend.read(c.snapshot, (LOG, PLAN_PATH))
    identity = canonicalize(data[PLAN_PATH], DocumentSchema())
    accepted = loads(data[LOG]) | dict(
        type="core.doc.accepted",
        id="old-plan",
        sequence=2,
        prior_log_digest=sha256(data[LOG]).hexdigest(),
        data=dict(
            role="plan",
            path=PLAN_PATH,
            canonical_version="aitm.authored-content/v1",
            canonical_digest=identity.canonical_sha256,
            raw_digest=identity.raw_sha256,
            review_refs=["plan-review"],
            levels=["xpr"],
            policy_digest=c.policy_digest,
            source_planning_sha="e" * 40,
            plan_generation=1,
        ),
    )
    store = MemoryBackend(
        {LOG: data[LOG] + dumps(accepted).encode() + b"\n", PLAN_PATH: data[PLAN_PATH]}
    )
    source = SourceSnapshot(commit="1" * 40, tree="2" * 40)
    current = replace(c, backend=store, snapshot=store.snapshot(), source=source)
    coverage = Coverage(
        baseline=Baseline(kind="source", snapshot=source),
        plan_digest=identity.canonical_sha256,
        plan_generation=1,
        attempt="trial",
        attempt_generation=1,
        paths=(PLAN_PATH,),
        complete=True,
    )
    result = record_jit(current, coverage)
    assert (
        result.command.local == LocalOutcome.REFUSED
        and "investigation" in result.reason
    )
    assert store.snapshot() == current.snapshot


@pytest.mark.parametrize("origin", ["draft", "plan-entry"])
def test_plan_admission_still_checks_refinement_and_dependencies(origin):
    from aitm_core.machine.guards import core_guard
    from aitm_core.machine.kinds import evaluate_kind_guard

    c = planning_context(origin)
    story = life(c)

    def admit(candidate):
        call = GuardCall(
            "core.plan.admission-ready",
            1,
            "onEnter",
            c.snapshot,
            candidate,
            None,
            {},
            c.policy_digest,
        )
        return core_guard(
            call,
            leaf_hours=4,
            kind_requirements=lambda check: evaluate_kind_guard(
                check, source=None, aggregate=None
            ),
            story_exit_guards=None,
        )

    assert admit(story).code == "refinement"
    refined = story.model_copy(
        update={
            "estimates": {
                "refine": Estimate(
                    phase="refine", agent_hours=2, size="S", priority="P1"
                )
            }
        }
    )
    assert admit(refined).status == "pass"
    blocked = refined.model_copy(
        update={
            "relationships": story.relationships.model_copy(update={"blocked_by": (8,)})
        }
    )
    assert admit(blocked).code == "dependency-evidence-missing"


def test_stale_own_design_blocks_direct_plan_acceptance(policy):
    from tests.unit.test_c26_acceptance import with_design

    c = planning_context(kind="story")
    coords = dict(role="plan", path=PLAN_PATH)
    plan = document("C", **coords)
    store = MemoryBackend(
        {
            LOG: with_design(graduated(), c.policy_digest),
            PLAN_PATH: plan.raw,
            DESIGN_PATH: document("revised").raw,
        }
    )
    review = ReviewContext(
        store,
        store.snapshot(),
        c.owner,
        c.policy_digest,
        c.operation_id,
        c.at,
        store.transact,
    )
    result = accept_document(
        "plan",
        (record("sar", "C", **coords),),
        plan,
        policy,
        context=review,
        proof_paths=(),
    )
    assert result.command.local == LocalOutcome.REFUSED and "Refresh" in result.reason
    assert store.snapshot() == review.snapshot


def test_bound_cli_records_missing_reason(monkeypatch):
    from types import SimpleNamespace

    from aitm_core.cli import plan
    from aitm_core.models.attempts import BindingPurpose
    from tests.unit.test_cli_failure_routes import (
        _BIND,
        _planning_binding,
        _ready_planning,
    )

    c = planning_context(case="missing")
    _planning_binding(
        plan,
        monkeypatch,
        SimpleNamespace(purpose=BindingPurpose.PLANNING, source=None),
        _ready_planning(),
    )
    monkeypatch.setattr(
        plan,
        "backend",
        lambda *_: SimpleNamespace(
            read_tree=lambda _: c.snapshot,
            read=c.backend.read,
            has_directory=c.backend.has_directory,
        ),
    )

    def publish(installation, operation, expected, *, ports):
        assert ports.write_authorization(operation.owner, operation.change).allowed
        return c.backend.transact(operation, expected)

    monkeypatch.setattr(plan, "mutate", publish)
    result = plan.handle(("design", "exempt"), ("--story", "16", *_BIND))
    assert result.local == LocalOutcome.COMPLETED, result.evidence
    assert life(replace(c, snapshot=c.backend.snapshot())).design_exemption == REASON

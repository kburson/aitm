"""Issued-child pickup joins accepted plans with retained child JIT and live custody."""

import json
from dataclasses import replace
from types import SimpleNamespace as NS

import pytest
import rfc8785

from aitm_core.decomposition import prepare_decomposition, prepare_plan_entry
from aitm_core.documents import canonicalize
from aitm_core.events import core_reducers, fold
from aitm_core.graduation import GraduatedRecord, graduation_path
from aitm_core.jit import Baseline, Coverage
from aitm_core.machine.guards import GuardCall
from aitm_core.models.attempts import SourceSnapshot
from aitm_core.models.binding import Binding, StoryRef
from aitm_core.models.common import StoreAnchor
from aitm_core.models.config import BacklogIssuer, DeliveryTarget
from aitm_core.models.documents import DocumentSchema
from aitm_core.models.events import EventActor
from aitm_core.models.operations import (
    AuthorityOrigin,
    OperationOwner,
    PreflightOutcome,
    PreflightResult,
    WriteAuthorization,
    story_event_path,
)
from aitm_core.planning_evidence import PlanningContext, record_jit
from aitm_core.providers.backlog import GraduationIntent, IssueRef
from aitm_core.services import ServicePorts
from aitm_core.store.memory_backend import MemoryBackend
from tests.unit.test_c71_split import append_events
from tests.unit.test_c72 import DESIGN, FIRST, PARENT, PLAN, POLICY, STAMP, inputs

PP = story_event_path(PARENT)
CP = story_event_path(501)
CD = ".aitm/stories/005/501/design/current.md"
PL = ".aitm/stories/005/501/plan/current.md"
SOURCE = SourceSnapshot(commit="a" * 40, tree="b" * 40)
TARGET = DeliveryTarget(repository="example/work", ref="refs/heads/trunk")
ISSUER = BacklogIssuer(
    backlog="local", backlog_repository="example/work", numbering_namespace="example"
)
OWNER = OperationOwner(
    actor=EventActor(kind="agent", session="writer"), binding="holder", generation=3
)


def life(raw):
    return fold(raw.splitlines(keepends=True), core_reducers()).domains["lifecycle"]


def histories(
    fault="",
    source=SOURCE,
    *,
    policy=POLICY,
    workflow=POLICY,
    name="configured",
    issuer=ISSUER,
    target=TARGET,
):
    parent, digest = inputs(entries={"first": FIRST})
    snapshot = parent.snapshot()
    files = dict(parent.read(snapshot, (DESIGN, PLAN, PP)))
    entry = prepare_plan_entry(
        prepare_decomposition(parent, snapshot, PARENT, digest, POLICY), "first"
    )
    parent_rows = []
    for line in files[PP].splitlines():
        row = json.loads(line)
        data = row["data"]
        if row["type"] == "core.doc.accepted":
            data["policy_digest"] = policy
            if fault == "parent-" + data["role"]:
                data["levels"] = ["sar"]
        else:
            data["initial_state"].update(workflow_id=name, revision=workflow)
        parent_rows.append((row["type"], data))
    files[PP] = append_events(b"", OWNER, PARENT, "parent", parent_rows, policy=policy)
    issuance = GraduatedRecord(
        intent=GraduationIntent(
            operation_id="issue-501",
            issuer=issuer,
            shared=False,
            source=entry,
            parent=PARENT,
            delivery_target=target,
        ),
        issue=IssueRef(issuer=issuer, number=501),
        operation="issue-501",
        workflow_digest=workflow,
    )
    if fault != "issuance":
        files[graduation_path(entry)] = issuance.model_dump_json().encode()
    start = life(files[PP]).workflow_state.model_dump(mode="json")
    empty = dict(parent=None, children=[], blocked_by=[], blocking=[])
    link = dict(before=empty, after=empty | dict(children=[501]))
    change = {
        "from": start,
        "to": start | dict(state_id="dev", label="Dev"),
        "edge": dict(
            id="start",
            workflow_id=name,
            revision=workflow,
            source="plan",
            target="dev",
            kind="normal",
        ),
        "mode": "enforce",
    }
    if fault != "roster":
        files[PP] = append_events(
            files[PP], OWNER, PARENT, "enroll", [("core.link.changed", link)]
        )
    if fault != "parent":
        files[PP] = append_events(
            files[PP], OWNER, PARENT, "start", [("core.state.changed", change)]
        )
    data = dict(
        kind="story",
        source_kind="plan-entry",
        source_id=entry.identity,
        source_digest=entry.entry_digest,
        issue=f"{issuer.backlog}:{issuer.backlog_repository}#501"
        if fault != "wrong-issue"
        else "wrong#501",
        source_intent="issue-501" if fault != "intent" else "wrong",
        parent=PARENT,
        initial_state=start,
        delivery_target=target.model_dump(),
    )
    rows = [("core.story.graduated", data)]
    obj = dict(
        entry=entry.model_dump(mode="json"),
        parent_generation=1,
        coverage=["src"],
        checklist="Verify the obligation",
        proposed=FIRST,
    )
    if fault == "scope":
        obj["proposed"] = FIRST | dict(verification="Different")
    if fault == "generation":
        obj["parent_generation"] = 2
    if fault == "blank":
        obj["checklist"] = " "
    if fault == "paths":
        obj["coverage"] = ["lib"]
    if fault == "entry":
        obj["entry"]["entry_key"] = "other"
    for role, path, body in [
        ("design", CD, b"Child design"),
        ("plan", PL, rfc8785.dumps(obj)),
    ]:
        files[path] = (
            f"---\nschema: aitm.doc/v1\nstory: 501\nrole: {role}\nsource: source:{source.commit}:{source.tree}\n---\n".encode()
            + body
            + b"\n"
        )
        ident = canonicalize(files[path], DocumentSchema())
        rows.append(
            (
                "core.doc.accepted",
                dict(
                    role=role,
                    path=path,
                    canonical_version="aitm.authored-content/v1",
                    canonical_digest=ident.canonical_sha256,
                    raw_digest=ident.raw_sha256,
                    review_refs=["approved"],
                    levels=["sar" if fault == role + "-peer" else "xpr"],
                    policy_digest=policy,
                    source_planning_sha="a" * 40,
                    plan_generation=2 if role == "plan" else 1,
                ),
            )
        )
    files[CP] = append_events(b"", OWNER, 501, "child", rows, policy=policy)
    return files


def reserve(files, source, worktree, authority, policy, paths=()):
    holder = dict(
        session="writer",
        generation=3,
        attempt="a",
        binding="holder",
        purpose="implementation",
        branch="refs/heads/child",
        head=source.commit,
        worktree=worktree,
        allowed_paths=list(paths),
        implementation=dict(authority_store=authority, source=source.model_dump()),
    )
    files[CP] = append_events(
        files[CP],
        OWNER,
        501,
        "reserve",
        [("core.session.started", holder)],
        policy=policy,
    )


def fixture(fault=""):
    files = histories(fault)
    if fault != "no-holder":
        reserve(files, SOURCE, "fixture", "fixture-store", POLICY)
    ports = ServicePorts(
        write_authorization=lambda *_: WriteAuthorization(
            allowed=True, origin=AuthorityOrigin.FIXTURE
        ),
        attempt_preflight=lambda *_: PreflightResult(
            outcome=PreflightOutcome.PASSED, origin=AuthorityOrigin.FIXTURE
        ),
    )
    store = MemoryBackend(files, ports=ports)
    context = PlanningContext(
        store,
        store.snapshot(),
        OWNER,
        POLICY,
        "jit",
        STAMP,
        store.transact,
        StoryRef(story=501),
        SOURCE,
    )
    plan = life(files[CP]).accepted_documents["plan"]
    coverage = Coverage(
        baseline=Baseline(kind="source", snapshot=SOURCE),
        plan_digest=plan.canonical_digest,
        plan_generation=plan.plan_generation,
        attempt="a",
        attempt_generation=7 if fault == "paired" else 3,
        paths=("src",),
        complete=fault != "partial",
    )
    if fault != "missing":
        answer = record_jit(context, coverage)
        assert answer.command.local == "completed", answer.reason
    if fault in ("tampered", "empty-parent"):
        files[CP] = store.read(store.snapshot(), (CP,))[CP]
        if fault == "empty-parent":
            files[PP] = b""
        else:
            files[PL] = files[PL].replace(b"Verify", b"Ignore")
        store = MemoryBackend(files)
    snap = store.snapshot()
    state = life(store.read(snap, (CP,))[CP])
    anchor = StoreAnchor(
        store_uuid="fixture-store",
        code_default_ref=TARGET.ref,
        planning_ref="refs/heads/planning",
        planning_remote="fixture",
        root_commit="a" * 40,
    )
    lease = Binding(
        identity="holder",
        generation=3,
        anchor=anchor,
        scope=context.scope,
        purpose="implementation",
        session="writer",
        worktree="fixture",
        git_directory="fixture",
        planning=SOURCE,
        paths=(),
        attempt="a",
        branch="refs/heads/child",
        source=SOURCE,
    )
    call = GuardCall(
        "core.plan.pickup-basis-current", 1, "onExit", snap, state, None, {}, POLICY
    )
    return (
        call,
        store,
        lease,
        NS(store=anchor, issuer=ISSUER, code_repository=TARGET.repository),
    )


@pytest.mark.parametrize(
    "fault",
    [
        "",
        "no-holder",
        "issuance",
        "wrong-issue",
        "intent",
        "roster",
        "parent",
        "scope",
        "generation",
        "blank",
        "paths",
        "entry",
        "plan-peer",
        "parent-plan",
        "parent-design",
        "design-peer",
        "paired",
        "partial",
        "missing",
        "tampered",
        "empty-parent",
        "source",
        "session",
        "target",
        "policy",
    ],
)
def test_child_evidence(fault):
    call, store, lease, installation = fixture(fault)
    if fault == "source":
        lease = lease.model_copy(
            update={"source": SOURCE.model_copy(update={"commit": "c" * 40})}
        )
    if fault == "session":
        lease = lease.model_copy(update={"session": "other"})
    if fault == "target":
        installation.code_repository = "wrong"
    if fault == "policy":
        call = replace(call, policy_digest="d" * 64)
    from aitm_core.machine.child_pickup import qualify_child

    result = qualify_child(call, store, lease, installation, OWNER, POLICY)
    if fault:
        assert result.status != "pass", fault
    else:
        assert result.status == "pass", result
        assert result.source == SOURCE and result.plan_generation == 2
        assert {PP, CP, PLAN, DESIGN, PL, CD} < {r.path for r in result.reads}
        assert all(r.digest for r in result.reads)

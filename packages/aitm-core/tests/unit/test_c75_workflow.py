"""Exercise installed plan-entry issuance and reconciliation with seeded Git facts."""

from json import loads
from types import SimpleNamespace

import pytest
from typer.testing import CliRunner

from aitm_core.cli.app import build_cli
from aitm_core.decompose import prepare_entry
from aitm_core.decomposition import installed_plan_entry_applicability
from aitm_core.documents import canonicalize
from aitm_core.graduation import ordinary_finalization
from aitm_core.models.config import DeliveryTarget
from aitm_core.models.documents import DocumentSchema
from aitm_core.models.lifecycle import DocumentAcceptance
from aitm_core.models.operations import story_event_path
from aitm_core.providers.identity import IdentityAuthority, IdentityConflict
from aitm_core.relationships import EventContext, read_graph
from aitm_core.reviews.acceptance import DocumentInput
from aitm_core.reviews.turns import ReviewContext
from aitm_core.services import backend
from tests.integration.test_c22 import OWNER, STAMP
from tests.integration.test_c42 import append_fixture
from tests.support.c07 import DEFAULT
from tests.unit.test_c21_workflow import boundary as boundary
from tests.unit.test_c21_workflow import shared_fixture
from tests.unit.test_c72 import ENTRIES, authored


def publish_parent(repo, parent, policy, entries, generation, *, namespace="parent"):
    snapshot = repo.tip()
    graph = read_graph(repo, snapshot)
    context = EventContext(
        f"{namespace}-plan-{generation}", OWNER, STAMP, policy.source.digest
    )
    event_path = story_event_path(parent)
    root = event_path.removesuffix("/events.jsonl")
    writes = {}
    facts = []
    for role in ("design", "plan"):
        path = f"{root}/{role}/{role}.md"
        raw = authored(role, role, entries if role == "plan" else None).replace(
            b"story: 478\n", f"story: {parent}\n".encode()
        )
        digest = canonicalize(raw, DocumentSchema())
        facts.append(
            (
                "core.doc.accepted",
                DocumentAcceptance(
                    role=role,
                    path=path,
                    canonical_version="aitm.authored-content/v1",
                    canonical_digest=digest.canonical_sha256,
                    raw_digest=digest.raw_sha256,
                    review_refs=("qualified-fixture-review",),
                    levels=("xpr",),
                    policy_digest=policy.source.digest,
                    source_planning_sha=snapshot.revision,
                    plan_generation=generation,
                ),
                role,
            )
        )
        writes[path] = raw
    writes[event_path] = append_fixture(context, graph, parent, facts)
    committed = repo.create_commit(snapshot, writes, context.operation)
    repo.current = repo.shared = committed
    return facts[-1][1].canonical_digest


@pytest.fixture
def parent_store(tmp_path, boundary, monkeypatch):
    repo, allocator, (draft,) = shared_fixture(tmp_path, boundary, "epic")
    backlog = allocator(repo)
    target = DeliveryTarget(
        repository=backlog.installation.code_repository, ref=DEFAULT
    )
    intent = backlog.service.prepare_draft(
        draft.identity, "issue-epic", target, kind="epic"
    )
    issued = backlog.graduate(intent, ordinary_finalization())
    assert issued.issue is not None, issued.command
    parent = issued.issue.number
    policy = backlog.service.policy().policy
    expected = publish_parent(repo, parent, policy, ENTRIES, 1)

    other = repo.join_worker(tmp_path / "right")
    boundary.register(other)
    allocator(other)

    def cli(*args, worker=repo):
        from aitm_core.cli import decompose

        monkeypatch.chdir(worker.root)
        monkeypatch.setattr(decompose, "Repository", lambda *_: worker)
        result = CliRunner().invoke(build_cli(), ["--json", "decompose", *args])
        assert result.output.startswith("{"), (result.output, result.exception)
        return loads(result.output)

    return repo, parent, policy, expected, cli, other, backlog.service


def test_decompose_issues_one_child_and_pins_reciprocal_dependencies(parent_store):
    repo, parent, _, expected, cli, other, _service = parent_store
    base = (str(parent), "--expected-plan", expected)
    before = repo.tip()
    refused = cli(*base, "--entry", "second")
    assert refused["local"] == "unavailable"
    assert "first" in " ".join(refused["pending"])
    assert repo.tip() == before
    repo.lose_reply = True
    first = cli(*base, "--entry", "first")
    second = cli(*base, "--entry", "second")
    assert (first["local"], second["local"]) == ("completed", "completed"), (
        first.get("evidence"),
        second.get("evidence"),
    )
    assert first["issue"] != second["issue"]
    issued = repo.tip()
    assert cli(*base, "--entry", "second", worker=other)["issue"] == second["issue"]
    assert repo.tip() == issued
    graph = read_graph(repo, issued)
    life = graph.stories[second["issue"]]
    assert life.workflow_state.state_id == "backlog"
    assert life.graduation.source_id == f"{parent}:second"
    assert life.relationships.parent == parent
    assert life.relationships.blocked_by == (first["issue"],)
    assert graph.stories[first["issue"]].relationships.blocking == (second["issue"],)
    assert life.estimates["decomposition"].agent_hours == 3.5


def test_reconcile_plan_entry_reuses_identity_and_retains_authored_bytes(parent_store):
    repo, parent, policy, expected, cli, _other, service = parent_store
    blocker = cli(str(parent), "--entry", "first", "--expected-plan", expected)
    original = cli(str(parent), "--entry", "second", "--expected-plan", expected)
    assert blocker["local"] == original["local"] == "completed"
    child = original["issue"]
    description = story_event_path(child).replace("events.jsonl", "description.md")
    original_body = repo.read_blobs(repo.tip().tree, (description,))[description]
    assert original_body
    publish_parent(repo, child, policy, None, 1, namespace="child")
    life = read_graph(repo, repo.tip()).stories[child]
    assert set(life.accepted_documents) == {"design", "plan"}
    design = life.accepted_documents["design"]
    plan = life.accepted_documents["plan"]

    def applicability(role, path):
        snapshot = repo.tip()
        store = backend(repo, service.installation.store)
        context = ReviewContext(
            store,
            snapshot,
            OWNER,
            policy.source.digest,
            "fixture",
            STAMP,
            lambda *_: pytest.fail("Applicability inspection must be read-only"),
        )
        doc = DocumentInput(
            child, path, role, repo.read_blobs(snapshot.tree, (path,))[path]
        )
        return installed_plan_entry_applicability(context, life.graduation, doc)

    assert applicability("plan", plan.path).status == "current"
    assert design.path in {read.path for read in applicability("plan", plan.path).reads}

    revised = {
        **ENTRIES,
        "second": {
            **ENTRIES["second"],
            "deliverable": "Revised deliverable",
            "dependencies": [],
            "description": {"title": "Second", "scope": "Revised accepted scope"},
        },
    }
    proposed = publish_parent(repo, parent, policy, revised, 2)
    before = repo.tip()
    stale = cli(str(parent), "--entry", "second", "--expected-plan", proposed)
    assert stale["local"] == "conflict"
    assert applicability("design", design.path).status == "stale"
    assert repo.tip() == before
    wrong = cli(
        "reconcile",
        str(child),
        "--expected-source",
        "0" * 64,
        "--expected-plan",
        proposed,
    )
    assert wrong["local"] == "conflict"
    assert repo.tip() == before
    reconciled = cli(
        "reconcile",
        str(child),
        "--expected-source",
        original["source_pin"],
        "--expected-plan",
        proposed,
    )
    assert reconciled["local"] == "completed" and reconciled["issue"] == child, (
        reconciled["evidence"]
    )
    graph = read_graph(repo, repo.tip())
    latest = graph.stories[child].plan_entry_reconciliations[-1]
    assert (latest.previous.plan_digest, latest.current.plan_digest) == (
        expected,
        proposed,
    )
    assert (
        repo.read_blobs(repo.tip().tree, (description,))[description] == original_body
    )
    assert latest.previous.descriptor.scope != latest.current.descriptor.scope
    assert graph.stories[child].accepted_documents == {}
    assert applicability("design", design.path).status == "current"
    assert applicability("plan", plan.path).status == "unavailable"
    assert graph.stories[child].relationships.blocked_by == ()
    assert graph.stories[blocker["issue"]].relationships.blocking == ()
    assert graph.stories[child].estimates["decomposition"].agent_hours == 3.5
    reconciled_tip = repo.tip()
    assert (
        cli(
            "reconcile",
            str(child),
            "--expected-source",
            original["source_pin"],
            "--expected-plan",
            proposed,
        )["issue"]
        == child
    )
    assert (
        cli(str(parent), "--entry", "second", "--expected-plan", proposed)["issue"]
        == child
    )
    assert repo.tip() == reconciled_tip


def test_identity_source_check_rejects_parent_drift_before_dispatch(parent_store):
    repo, parent, policy, expected, _cli, _other, service = parent_store
    target = DeliveryTarget(
        repository=service.installation.code_repository, ref=DEFAULT
    )
    _, intent, _, _ = prepare_entry(
        service, parent, "first", expected, "prepare-entry", target
    )
    provider = SimpleNamespace(
        issuer=service.installation.issuer,
        dispatch=lambda *_: pytest.fail(
            "Stale parent must be rejected before dispatch"
        ),
    )
    authority = IdentityAuthority(service.installation, provider)
    reservation = authority.reserve_identity(intent)
    changed = {
        **ENTRIES,
        "first": {**ENTRIES["first"], "deliverable": "New reviewed scope"},
    }
    publish_parent(repo, parent, policy, changed, 2)
    before = repo.tip()
    with pytest.raises(IdentityConflict, match="accepted parent plan"):
        authority.dispatch_or_observe(reservation)
    assert repo.tip() == before


def test_plan_entry_acceptance_requires_the_child_story_in_the_pin(parent_store):
    repo, parent, policy, expected, cli, _other, service = parent_store
    issued = cli(str(parent), "--entry", "first", "--expected-plan", expected)
    graph = read_graph(repo, repo.tip())
    child = graph.stories[issued["issue"]]
    store = backend(repo, service.installation.store)
    context = ReviewContext(
        store,
        repo.tip(),
        OWNER,
        policy.source.digest,
        "fixture",
        STAMP,
        lambda *_: pytest.fail("Applicability inspection must be read-only"),
    )
    missing = DocumentInput(987, ".aitm/stories/009/987/plan/plan.md", "plan", b"")
    decision = installed_plan_entry_applicability(context, child.graduation, missing)
    assert decision.status == "unavailable"
    assert decision.reason == "child story is unavailable"

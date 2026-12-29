"""Exercise graduation fences using a pinned repository fake and injected ports."""

from dataclasses import replace
from hashlib import sha256
from types import SimpleNamespace
from unittest.mock import Mock, call

import pytest

from aitm_core import graduation as policy
from aitm_core import relationships
from aitm_core.entities import ENTITY_SCHEMA, BindingDisposition
from aitm_core.models.common import LocalOutcome, PublicationOutcome
from aitm_core.models.identity import DeliveryTarget, FrozenFinalization
from aitm_core.models.operations import (
    EventAppend,
    FinalizationIntent,
    ReadExpectation,
    RelatedWriteSet,
    story_event_path,
)
from aitm_core.providers.backlog import GraduationIntent, IdentityReservation, IssueRef
from aitm_core.store.backend import Snapshot
from aitm_core.store.fetch import Freshness
from tests.unit.test_c20_identity import DRAFT, ENTRY, ISSUER
from tests.unit.test_c28_transitions import NOW, PATH
from tests.unit.test_c28_transitions import context as context

SNAPSHOT = Snapshot("fixture", DRAFT.snapshot.commit, DRAFT.snapshot.tree)
TARGET = DeliveryTarget(repository="owner/code", ref="refs/heads/trunk")
ISSUE = IssueRef(issuer=ISSUER, number=2)
CHILD = story_event_path(ISSUE.number)
SEMANTIC = FinalizationIntent(
    kind="fixture.semantic", version=1, related_preconditions=(), payload=b"{}"
)


@pytest.fixture
def planned(context, monkeypatch):
    raw = context.backend.read(context.backend.snapshot(), (PATH,))[PATH]
    parent = raw.replace(
        b'"kind":"story","source_kind"', b'"kind":"epic","source_kind"'
    ).rstrip(b"\n")
    contents = {PATH: parent}

    def read(revision, paths):
        assert revision == SNAPSHOT.tree
        return {path: contents.get(path) for path in paths}

    repo = SimpleNamespace(
        read_tree=Mock(return_value=SNAPSHOT),
        read_blobs=Mock(side_effect=read),
        _run=Mock(
            return_value=SimpleNamespace(returncode=0, stdout=DRAFT.draft_tree.encode())
        ),
        validate_ref_name=Mock(),
    )
    monkeypatch.setattr(policy, "_entries", lambda observed, snapshot: tuple(contents))
    monkeypatch.setattr(
        relationships, "_entries", lambda observed, snapshot: tuple(contents)
    )
    initial = policy.WorkflowObservation(
        workflow_id=context.profile.id,
        revision=context.profile.source.digest,
        state_id="plan",
        label="Prepare",
    )
    event_context = policy.EventContext(
        "graduate", context.owner, NOW, context.policy_digest
    )
    candidate = policy.CandidateIdentity(ISSUE, SNAPSHOT, repo, event_context, initial)
    intent = GraduationIntent(
        operation_id="graduate",
        issuer=ISSUER,
        shared=False,
        source=ENTRY,
        delivery_target=TARGET,
    )
    return SimpleNamespace(
        intent=intent, candidate=candidate, contents=contents, repo=repo
    )


def _build(planned, finalization=None, registry=None):
    finalization = finalization or policy.ordinary_finalization()
    return policy.build_graduation(
        planned.intent,
        planned.intent.source,
        planned.candidate,
        finalization,
        registry or policy.FinalizerRegistry(),
    )


def _record(planned):
    return policy.GraduatedRecord(
        intent=planned.intent,
        issue=planned.candidate.issue,
        operation=planned.candidate.context.operation,
        workflow_digest=planned.candidate.initial.revision,
    )


@pytest.mark.parametrize(
    ("condition", "message"),
    [
        ("changed-finalizer", "finalization differs"),
        ("unqualified-issuer", "Candidate authority differs"),
        ("terminal-entry", "nonterminal configured entry"),
        ("snapshot-mismatch", "Invalid planning snapshot"),
        ("occupied-number", "candidate number is already occupied"),
        ("existing-identity", "source already has a permanent identity"),
        ("wrong-plan-parent", "parent differs"),
        ("absent-plan-parent", "initialized epic parent"),
    ],
)
def test_graduation_build_refuses_unverified_identity_and_planning_pins(
    planned, condition, message
):
    finalization = policy.ordinary_finalization()
    candidate = planned.candidate
    intent = planned.intent
    if condition == "changed-finalizer":
        finalization = SEMANTIC
    elif condition == "unqualified-issuer":
        wrong = ISSUER.model_copy(update={"numbering_namespace": "other"})
        planned.candidate = replace(
            candidate, issue=ISSUE.model_copy(update={"issuer": wrong})
        )
    elif condition == "terminal-entry":
        planned.candidate = replace(
            candidate, initial=candidate.initial.model_copy(update={"terminal": True})
        )
    elif condition == "snapshot-mismatch":
        planned.repo.read_tree.return_value = replace(SNAPSHOT, tree="d" * 40)
    elif condition == "occupied-number":
        planned.contents[CHILD] = b"existing"
    elif condition == "existing-identity":
        planned.contents[policy.graduation_path(intent.source)] = (
            _record(planned).model_dump_json().encode()
        )
    elif condition == "wrong-plan-parent":
        planned.intent = intent.model_copy(update={"parent": 3})
    elif condition == "absent-plan-parent":
        planned.contents.clear()
    before = planned.contents.copy()
    with pytest.raises(
        (policy.GraduationConflict, policy.GraphConflict), match=message
    ):
        _build(planned, finalization)
    assert planned.contents == before


def test_unstructured_plan_entry_renders_a_description_and_reciprocal_parent(planned):
    before = planned.contents.copy()
    operation = _build(planned)
    assert planned.contents == before
    assert {entry.story for entry in operation.change.events} == {1, ISSUE.number}
    assert len(operation.change.events[0].records) == 1
    body = next(
        write.content
        for write in operation.change.writes
        if write.path == policy.description_path(ISSUE.number)
    )
    assert b"Title" in body and b"Scope" in body
    marker = policy.graduation_path(ENTRY)
    assert (
        next(write.content for write in operation.change.writes if write.path == marker)
        == operation.intent.payload
    )


@pytest.mark.parametrize("condition", ["wrong-path", "wrong-binding"])
def test_retained_identity_record_requires_matching_source_and_binding(
    planned, condition
):
    record = _record(planned)
    path = policy.graduation_path(ENTRY)
    if condition == "wrong-path":
        path = policy.graduation_path(DRAFT)
    else:
        disposition = BindingDisposition(
            source=DRAFT.entity,
            source_digest=DRAFT.document_digest,
            binding="fixture",
            generation=1,
            outcome="graduated",
        )
        record = record.model_copy(update={"binding_disposition": disposition})
    with pytest.raises(
        ValueError, match="declared source or issuer|binding disposition"
    ):
        policy.validate_graduated_record(path, record.model_dump_json().encode())


def _draft(planned):
    document = DRAFT.entity.document
    raw = (
        f'---\nschema: {ENTITY_SCHEMA}\nidentity: "{DRAFT.entity.identity}"\n'
        "title: Fixture draft\n---\nDraft body.\n"
    ).encode()
    source = DRAFT.model_copy(update={"document_digest": sha256(raw).hexdigest()})
    planned.contents[document] = raw
    planned.intent = GraduationIntent(
        operation_id=planned.intent.operation_id,
        issuer=ISSUER,
        shared=False,
        source=source,
        delivery_target=TARGET,
    )
    return source


@pytest.mark.parametrize(
    ("condition", "message"),
    [
        ("valid", None),
        ("number-used", "candidate number is already occupied"),
        ("draft-used", "has already graduated"),
        ("draft-changed", "draft folder differs"),
        ("plan-entry", None),
    ],
)
def test_replayed_graduation_rechecks_original_draft_and_candidate_occupancy(
    planned, monkeypatch, condition, message
):
    source = ENTRY if condition == "plan-entry" else _draft(planned)
    if condition == "number-used":
        planned.contents[CHILD] = b"another story"
    elif condition == "draft-changed":
        planned.contents[source.entity.document] += b"unreviewed"
    admitted = Mock(return_value=condition == "draft-used")
    monkeypatch.setattr(policy, "_graduated", admitted)
    operation = SimpleNamespace(
        intent=SimpleNamespace(payload=_record(planned).model_dump_json().encode())
    )
    reason = policy.graduation_replay_conflict(planned.repo, SNAPSHOT, operation)
    if message is None:
        assert reason is None
    else:
        assert message in reason
    assert admitted.call_count == (condition not in ("draft-changed", "plan-entry"))


@pytest.mark.parametrize(
    ("condition", "message"),
    [
        ("preexisting-graduation", "draft already graduated"),
        ("nonancestor-tree", "outside retained planning history"),
    ],
)
def test_draft_fence_preserves_existing_files_if_history_or_identity_drifted(
    planned, monkeypatch, condition, message
):
    _draft(planned)
    if condition == "preexisting-graduation":
        monkeypatch.setattr(policy, "_graduated", Mock(return_value=True))
    else:
        planned.repo._run.return_value = SimpleNamespace(returncode=1, stdout=b"")
    before = planned.contents.copy()
    with pytest.raises(policy.GraduationConflict, match=message):
        _build(planned)
    assert planned.contents == before


@pytest.mark.parametrize(
    "condition", ["legacy-overlap", "wrong-related-read", "uninitialized-side-effect"]
)
def test_finalizer_cannot_override_base_events_or_commit_against_changed_related_read(
    planned, monkeypatch, condition
):
    planned.intent = planned.intent.model_copy(
        update={"finalization": FrozenFinalization.from_intent(SEMANTIC)}
    )
    if condition == "legacy-overlap":
        planned_read = ReadExpectation(path=CHILD, digest=None)
        handler = Mock(
            return_value=RelatedWriteSet(
                read_set=(planned_read,),
                events=(EventAppend(story=ISSUE.number, records=(b"{}",)),),
            )
        )
        registry = policy.FinalizerRegistry().register_finalizer(
            SEMANTIC.kind, 1, handler
        )
        message = "overlaps the base graduation"
    elif condition == "wrong-related-read":
        handler = Mock(
            return_value=RelatedWriteSet(
                read_set=(ReadExpectation(path=PATH, digest="0" * 64),)
            )
        )
        registry = policy.FinalizerRegistry().register_finalizer(
            SEMANTIC.kind, 1, handler
        )
        message = "related finalization requirements are fenced"
    else:
        side_story = 99
        append = EventAppend(story=side_story, records=(b"{}",))
        handler = Mock(
            return_value=RelatedWriteSet(
                read_set=(ReadExpectation(path=append.path, digest=None),),
                events=(append,),
            )
        )
        registry = policy.FinalizerRegistry().register_candidate_finalizer(
            SEMANTIC.kind, 1, handler
        )
        fold = policy._fold_append

        def state(graph, requested):
            if requested.story == side_story:
                return policy.StoryState()
            return fold(graph, requested)

        monkeypatch.setattr(policy, "_fold_append", state)
        message = "require an initialized story stream"
    before = planned.contents.copy()

    with pytest.raises(policy.GraduationConflict, match=message):
        _build(planned, SEMANTIC, registry)

    handler.assert_called_once()
    assert planned.contents == before


@pytest.fixture
def service(planned):
    config = SimpleNamespace(
        issuer=ISSUER,
        repository=planned.repo,
        code_repository=TARGET.repository,
        code_remote_ref="refs/heads/trunk",
        store=SimpleNamespace(
            code_default_ref="refs/heads/trunk", planning_remote=None
        ),
    )
    return policy.GraduationService(config, planned.candidate.context.owner, stamp=NOW)


def _prepared(snapshot=SNAPSHOT, *, freshness=Freshness.FRESH, policy_value=None):
    return SimpleNamespace(
        outcome=LocalOutcome.COMPLETED,
        policy=policy_value or SimpleNamespace(source=SimpleNamespace(digest="e" * 64)),
        views=SimpleNamespace(
            planning=SimpleNamespace(
                observed_commit=snapshot.revision if snapshot else None
            ),
            code_freshness=freshness,
        ),
        reason=None,
    )


def test_graduation_service_refuses_stale_policy_and_missing_planning_tip(
    service, monkeypatch
):
    stale = next(
        item
        for item in Freshness
        if item not in (Freshness.FRESH, Freshness.LOCAL_ONLY)
    )
    preflight = Mock(return_value=_prepared(freshness=stale))
    monkeypatch.setattr(policy, "preflight_policy", preflight)
    with pytest.raises(
        policy.GraduationConflict, match="committed policy is unavailable"
    ):
        service.policy()
    with pytest.raises(
        policy.GraduationConflict, match="Planning history is unavailable"
    ):
        service.snapshot(_prepared(None))
    service.installation.repository.read_tree.assert_not_called()


@pytest.mark.parametrize(
    "condition", ["wrong-repository", "unbound-branch", "verified-branch"]
)
def test_target_must_match_anchored_repository_and_verified_branch(service, condition):
    target = TARGET.model_copy(
        update={
            "repository": "unrelated/code"
            if condition == "wrong-repository"
            else TARGET.repository,
            "ref": "refs/heads/explicit-target",
        }
    )
    repo = service.installation.repository
    repo._run.return_value = SimpleNamespace(
        returncode=int(condition == "unbound-branch")
    )
    if condition == "verified-branch":
        service.check_target(target)
    else:
        with pytest.raises(
            policy.GraduationConflict, match="outside the anchored|no bound branch"
        ):
            service.check_target(target)
    if condition == "wrong-repository":
        repo.validate_ref_name.assert_not_called()
        repo._run.assert_not_called()
    else:
        repo.validate_ref_name.assert_called_once_with(target.ref)
        repo._run.assert_called_once_with("show-ref", "--verify", "--quiet", target.ref)


@pytest.mark.parametrize("condition", ["wrong-issuer", "missing-target"])
def test_service_build_refuses_unprepared_source_before_repository_reads(
    planned, service, condition
):
    if condition == "wrong-issuer":
        intent = planned.intent.model_copy(
            update={
                "issuer": ISSUER.model_copy(update={"numbering_namespace": "other"})
            }
        )
    else:
        intent = planned.intent.model_copy(update={"delivery_target": None})
    with pytest.raises(
        policy.GraduationConflict, match="anchored issuer|delivery target"
    ):
        service.build(
            intent,
            ISSUE,
            SNAPSHOT,
            _prepared(),
            policy.ordinary_finalization(),
            object(),
            operation="fixture",
        )
    service.installation.repository.read_tree.assert_not_called()


@pytest.mark.parametrize(
    "condition", ["other-installation", "missing-target", "other-identity", "retained"]
)
def test_external_finalization_only_reuses_exact_permanent_identity(
    planned, service, monkeypatch, condition
):
    intent = planned.intent
    if condition == "missing-target":
        intent = intent.model_copy(update={"delivery_target": None})
    authority = SimpleNamespace(
        installation=object()
        if condition == "other-installation"
        else service.installation,
        dispatch_or_observe=Mock(return_value=SimpleNamespace(issue=ISSUE)),
    )
    reservation = IdentityReservation(intent=intent, key="private-correlation")
    monkeypatch.setattr(policy, "preflight_policy", Mock(return_value=_prepared()))
    record = _record(planned)
    if condition == "other-identity":
        record = record.model_copy(
            update={"issue": ISSUE.model_copy(update={"number": 3})}
        )
    planned.contents[policy.graduation_path(ENTRY)] = record.model_dump_json().encode()
    if condition == "retained":
        result = service.finalize_external_identity(
            authority, reservation, policy.ordinary_finalization()
        )
        assert result.command.local == LocalOutcome.COMPLETED
        assert result.command.publication == PublicationOutcome.NOT_APPLICABLE
    else:
        with pytest.raises(
            policy.GraduationConflict,
            match="different installation|delivery target|another identity",
        ):
            service.finalize_external_identity(
                authority, reservation, policy.ordinary_finalization()
            )
    assert authority.dispatch_or_observe.call_args_list == (
        [call(reservation)] if condition in ("other-identity", "retained") else []
    )


def test_existing_reciprocal_link_reports_completed_without_new_operation(
    service, monkeypatch
):
    monkeypatch.setattr(policy, "preflight_policy", Mock(return_value=_prepared()))
    monkeypatch.setattr(policy, "read_graph", Mock(return_value=object()))
    monkeypatch.setattr(policy, "link_changes", Mock(return_value={}))
    mutate = Mock()
    monkeypatch.setattr(policy, "mutate", mutate)
    request = policy.LinkRequest(story=2, other=1, relation="parent")
    result = service.link(request)
    assert result.command.local == LocalOutcome.COMPLETED
    assert result.command.evidence == ("The reciprocal links already match.",)
    mutate.assert_not_called()


@pytest.mark.parametrize("draft", [False, True])
@pytest.mark.parametrize("kind", ["defect", "story"])
def test_graduation_persists_only_the_defect_reason(planned, draft, kind):
    from json import loads

    if draft:
        _draft(planned)
    planned.intent = planned.intent.model_copy(update={"kind": kind})
    op = _build(planned)
    child = next(item for item in op.change.events if item.story == ISSUE.number)
    fact = loads(child.records[0])["data"]
    assert fact["kind"] == kind
    if kind == "defect":
        assert fact["design_exemption"] == "correction follows affected work"
    else:
        assert "design_exemption" not in fact

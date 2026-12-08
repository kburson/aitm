"""Preserve graduation and reciprocal relationships through seeded adapter state."""

from contextlib import nullcontext
from dataclasses import replace
from hashlib import sha256
from json import dumps, loads
from pathlib import PurePosixPath
from types import SimpleNamespace

import pytest

from aitm_core import graduation, services
from aitm_core.config import CommittedFile
from aitm_core.entities import open_entity
from aitm_core.events import FoldIntegrityError
from aitm_core.graduation import (
    FinalizerRegistry,
    GraduationConflict,
    GraduationService,
    completed_record,
    ordinary_finalization,
)
from aitm_core.models.binding import EntityRef
from aitm_core.models.common import CommandResult, LocalOutcome, PublicationOutcome
from aitm_core.models.events import validate_envelope
from aitm_core.models.identity import (
    DeliveryTarget,
    FrozenFinalization,
    PlanEntrySource,
    SourceDescription,
)
from aitm_core.models.lifecycle import LinkChange
from aitm_core.models.operations import (
    BlobWrite,
    EventAppend,
    FinalizationIntent,
    PreflightOutcome,
    ReadExpectation,
    RelatedWriteSet,
    story_event_path,
)
from aitm_core.providers import identity
from aitm_core.providers.backlog import GraduationIntent, IssueRef
from aitm_core.providers.identity import IdentityAuthority
from aitm_core.relationships import GraphConflict, LinkRequest, read_graph
from aitm_core.services import PolicyPreflight
from aitm_core.store import workspace
from aitm_core.store.backend import OperationResult, evaluate_operation
from aitm_core.store.continuity import ContinuityStatus
from aitm_core.store.workspace import Workspace
from tests.integration.test_c22 import (
    OWNER,
    PROFILE,
    STAMP,
    graduation_preflight,
    with_attempt,
)
from tests.support.c07 import DEFAULT, PLANNING, installation
from tests.support.c20 import Issuer
from tests.unit.test_c15 import graduated
from tests.unit.test_c90_profile import snapshot as policy_snapshot
from tests.unit.test_c595 import CustodyStore


class GraduationStore(CustodyStore):
    """Expose pinned planning reads and apply qualified writes as a single revision."""

    def __init__(self, root, files, folder):
        self.root = root
        self.identity = f"{root}:{PLANNING}"
        self.parents = {}
        super().__init__(files, folder)
        self.refs.refs[DEFAULT] = "b" * 40

    def publish(self, files):
        parent = self.snapshot.revision if self.history else None
        result = super().publish(files)
        self.parents[result.revision] = parent
        return result

    def tip(self):
        return self.snapshot

    def parent(self, snapshot):
        return self.parents[snapshot.revision]

    def advance(self, path, data):
        return self.publish({**self.paths[self.snapshot.tree], path: data})

    def worktree_coordinates(self):
        return str(self.root.resolve()), str((self.root / "metadata").resolve())

    def tree_path_names(self, tree):
        return tuple(self.paths[tree])

    def _git(self, command, *args, data=None):
        if command == "rev-parse":
            if args in (
                ("--path-format=absolute", "--git-common-dir"),
                ("--absolute-git-dir",),
            ):
                return str(self.root / "metadata").encode() + b"\n"
            if args == ("--show-toplevel",):
                return str(self.root).encode() + b"\n"
            (coordinate,) = args
            return self._run("rev-parse", "--verify", coordinate).stdout
        if command == "ls-tree" and args[:4] == (
            "-r",
            "--full-tree",
            "--name-only",
            "-z",
        ):
            return b"".join(path.encode() + b"\0" for path in self.paths[args[4]])
        if command == "for-each-ref":
            assert args == ("--format=%(refname)", "refs/heads")
            return b"".join(
                ref.encode() + b"\n"
                for ref in sorted(self.refs.refs)
                if ref.startswith("refs/heads/")
            )
        return super()._git(command, *args, data=data)

    def mutate(self, installation, operation, expected, *, ports, categories=None):
        assert installation.repository is self and expected == self.snapshot
        prepared = services.prepare_mutation(
            installation, operation, expected, ports=ports
        )
        if prepared.outcome != LocalOutcome.COMPLETED:
            return OperationResult(
                CommandResult(
                    operation_id=operation.operation_id,
                    local=prepared.outcome,
                    publication=PublicationOutcome.PENDING,
                    evidence=prepared.evidence,
                ),
                expected,
                prepared.reason,
            )
        paths = tuple(read.path for read in operation.change.read_set)
        decision = evaluate_operation(
            operation,
            expected,
            self.read_blobs(expected.tree, paths),
            ports=ports,
            categories=categories or {},
        )
        if decision.outcome == LocalOutcome.COMPLETED:
            contents = {**self.paths[expected.tree], **decision.writes}
            self.publish(
                {path: raw for path, raw in contents.items() if raw is not None}
            )
        return OperationResult(
            CommandResult(
                operation_id=operation.operation_id,
                local=decision.outcome,
                publication=PublicationOutcome.VERIFIED
                if decision.outcome == LocalOutcome.COMPLETED
                else PublicationOutcome.PENDING,
            ),
            self.snapshot,
            decision.reason,
            decision.guards,
            decision.preflight,
            decision.authorization,
        )


@pytest.fixture
def graduation_boundary(tmp_path, monkeypatch):
    scope = EntityRef(
        identity="fixture-draft", document=".aitm/drafts/2026-11/promote-me/draft.md"
    )
    folder = str(PurePosixPath(scope.document).parent)
    attachment = f"{folder}/attachments/a.txt"
    header = {
        "schema": "aitm.intake/v1",
        "identity": scope.identity,
        "title": "Promote me",
        "slug": "promote-me",
        "created": STAMP,
        "tags": [],
    }
    draft = f"---\n{dumps(header)}\n---\nOriginal draft body\n".encode()
    epic = loads(graduated())
    epic["data"]["kind"] = "epic"
    repo = GraduationStore(
        tmp_path,
        {
            story_event_path(16): (dumps(epic) + "\n").encode(),
            scope.document: draft,
            attachment: b"Attached fixture",
        },
        folder,
    )
    anchor = installation(repo, repo.tip().revision)
    anchor = replace(
        anchor, store=anchor.store.model_copy(update={"planning_remote": "fixture"})
    )
    initial_profile = PROFILE.replace('"plan"', '"backlog"')
    policy = policy_snapshot(initial_profile)
    policy.source = CommittedFile(".aitm.toml", b"unchanged committed route")
    selected = SimpleNamespace(policy=policy)

    def preflight(install, **kwargs):
        assert install is anchor
        views = SimpleNamespace(
            code_freshness="fresh",
            planning=SimpleNamespace(observed_commit=repo.tip().revision),
            shared=SimpleNamespace(
                status=ContinuityStatus.VERIFIED, valid_tip=repo.tip().revision
            ),
        )
        return PolicyPreflight(
            views, selected.policy, LocalOutcome.COMPLETED, PublicationOutcome.VERIFIED
        )

    def verify_entity_worktree(active, binding):
        assert active.repo is repo and active._coordinates() == (
            binding.worktree,
            binding.git_directory,
        )

    for module in (graduation, identity, services, workspace):
        monkeypatch.setattr(module, "preflight_policy", preflight)
    monkeypatch.setattr(identity, "mutate", repo.mutate)
    monkeypatch.setattr(graduation, "mutate", repo.mutate)
    monkeypatch.setattr(workspace, "ref_gate", lambda *_: nullcontext())
    monkeypatch.setattr(
        workspace,
        "validate_history",
        lambda *_args, **_kwargs: SimpleNamespace(outcome=LocalOutcome.COMPLETED),
    )
    monkeypatch.setattr(Workspace, "verify_binding_worktree", verify_entity_worktree)
    service = GraduationService(anchor, OWNER, stamp=STAMP)
    issuer = Issuer(anchor.issuer)
    return SimpleNamespace(
        repo=repo,
        install=anchor,
        service=service,
        scope=scope,
        draft=draft,
        provider=issuer,
        authority=IdentityAuthority(anchor, issuer),
        selected=selected,
        profile=initial_profile,
        target=DeliveryTarget(repository=anchor.code_repository, ref=DEFAULT),
    )


def assert_branch_namespace(repo):
    assert repo._git("for-each-ref", "--format=%(refname)", "refs/heads") == (
        b"refs/heads/records\nrefs/heads/trunk\n"
    )


def test_graduation_and_reciprocal_links_on_pinned_memory(graduation_boundary):
    boundary = graduation_boundary
    repo, install, service = boundary.repo, boundary.install, boundary.service
    draft = boundary.scope
    provider, authority = boundary.provider, boundary.authority
    provider.fenced = True
    intent = service.prepare_draft(
        draft.identity,
        "semantic-op",
        boundary.target,
        parent=16,
    )
    assert intent.parent == 16
    lease = open_entity(Workspace(install), draft, "writer")
    local = repo.root / draft.document
    frozen = local.read_bytes()
    local.write_bytes(frozen + b"Unpublished edit\n")
    before = repo.tip()
    reservation = authority.reserve_identity(intent)
    issued = authority.dispatch_or_observe(reservation)
    assert issued.issue is not None and issued.issue.number == 43
    pre_finalization = repo.tip()
    result = service.finalize_external_identity(
        authority, reservation, ordinary_finalization()
    )
    assert result.command.local == LocalOutcome.COMPLETED
    assert result.command.publication == PublicationOutcome.VERIFIED
    assert repo.parent(repo.tip()) == pre_finalization.revision
    graph = read_graph(repo, repo.tip())
    assert graph.stories[43].relationships.parent == 16
    assert graph.stories[16].relationships.children == (43,)
    assert graph.stories[43].graduation.kind == "story"
    assert graph.stories[43].graduation.delivery_target == intent.delivery_target
    assert graph.stories[43].workflow_state.state_id == "backlog"
    root = ".aitm/stories/000/43"
    actual = repo.read_blobs(
        repo.tip().tree,
        (draft.document, f"{root}/draft.md", f"{root}/attachments/a.txt"),
    )
    assert actual == {
        draft.document: None,
        f"{root}/draft.md": frozen,
        f"{root}/attachments/a.txt": b"Attached fixture",
    }
    assert local.read_bytes() == frozen + b"Unpublished edit\n"
    assert not Workspace(install).lookup(draft).active
    assert lease.scope == draft
    assert before != repo.tip()
    assert lease.active
    marker = completed_record(repo, repo.tip(), intent.source)
    disposition = marker.binding_disposition
    assert disposition.outcome == "graduated" and disposition.binding == lease.identity
    export = (
        Workspace(install).state
        / "sync-recovery"
        / lease.identity
        / disposition.recovery
    )
    assert (export / "local" / draft.document).read_bytes() == local.read_bytes()
    assert (export / "shared" / draft.document).read_bytes() == frozen
    assert_branch_namespace(repo)
    finalized_tip = repo.tip()
    assert (
        service.finalize_external_identity(
            authority, reservation, ordinary_finalization()
        ).command.local
        == LocalOutcome.COMPLETED
    )

    assert repo.tip() == finalized_tip and len(provider.sent) == 1
    assert_branch_namespace(repo)
    assert (
        service.link(
            LinkRequest(story=43, other=16, relation="blocked-by")
        ).command.local
        == LocalOutcome.COMPLETED
    )
    pinned = repo.tip()
    with pytest.raises(GraphConflict, match="cycle"):
        service.link(LinkRequest(story=16, other=43, relation="blocked-by"))
    assert repo.tip() == pinned
    assert len(provider.sent) == 1

    finalization = FinalizationIntent(
        kind="fixture.parent-proof",
        version=1,
        payload=b"typed fixture",
        related_preconditions=(
            ReadExpectation(
                path=".aitm/README.md", digest=sha256(b"Expected").hexdigest()
            ),
        ),
    )
    candidates = []

    def finalize(request, candidate):
        assert request == finalization
        assert candidate.child == 44
        events = []
        reads = []
        for number, key, other in ((43, "blocked_by", 44), (44, "blocking", 43)):
            path = story_event_path(number)
            body = repo.read_blobs(candidate.snapshot.tree, (path,))[path]
            reads.append(
                ReadExpectation(
                    path=path,
                    digest=sha256(body).hexdigest() if body is not None else None,
                )
            )
            tail = candidate.tails[number]
            before = tail.domains["lifecycle"].relationships
            link = LinkChange(
                before=before,
                after=before.model_copy(update={key: (*getattr(before, key), other)}),
            )
            events.append(
                EventAppend(
                    story=number,
                    records=(
                        candidate.events.encode(
                            number, "core.link.changed", tail, link, "related"
                        ),
                    ),
                )
            )
        candidates.append(candidate)
        return RelatedWriteSet(read_set=tuple(reads), events=tuple(events))

    registry = FinalizerRegistry().register_candidate_finalizer(
        finalization.kind, finalization.version, finalize
    )
    pinned_service = replace(service, registry=registry)
    source = PlanEntrySource(
        parent=16,
        entry_key="bounded",
        design_digest="a" * 64,
        plan_digest="b" * 64,
        entry_digest="c" * 64,
        descriptor=SourceDescription(
            title="Plan entry",
            scope="Accepted scope",
            actor="maintainer",
            want="a generated child",
            so_that="it can be tracked",
        ),
    )
    entry_intent = GraduationIntent(
        operation_id="plan-entry",
        issuer=install.issuer,
        shared=True,
        source=source,
        delivery_target=intent.delivery_target,
        finalization=FrozenFinalization.from_intent(finalization),
    )
    provider.fenced = False
    provider.issue = IssueRef(issuer=install.issuer, number=44)
    entry = authority.reserve_identity(entry_intent)
    held = pinned_service.finalize_external_identity(authority, entry, finalization)
    assert held.command.local == LocalOutcome.CONFLICT
    assert held.command.publication == PublicationOutcome.PENDING
    assert authority.dispatch_or_observe(entry).issue == provider.issue
    assert len(provider.sent) == 2
    assert 44 not in read_graph(repo, repo.tip()).stories
    repo.advance(".aitm/README.md", b"Expected")
    origin_path = story_event_path(43)
    origin_bytes = repo.read_blobs(repo.tip().tree, (origin_path,))[origin_path]
    repo.advance(origin_path, with_attempt(origin_bytes, 43))
    before_attempt = pinned_service.snapshot(pinned_service.policy())
    unregistered = replace(
        pinned_service, ports=replace(pinned_service.ports, attempt_preflight=None)
    )
    denied = unregistered.finalize_external_identity(authority, entry, finalization)
    assert denied.command.local == LocalOutcome.UNAVAILABLE
    assert denied.preflight.outcome == PreflightOutcome.UNAVAILABLE
    assert repo.tip() == before_attempt
    assert 44 not in read_graph(repo, repo.tip()).stories

    preflight_calls = []
    pinned_service = replace(
        pinned_service, ports=graduation_preflight(preflight_calls)
    )
    result = pinned_service.finalize_external_identity(authority, entry, finalization)
    assert result.command.local == LocalOutcome.COMPLETED
    assert result.command.publication == PublicationOutcome.VERIFIED
    child = read_graph(repo, repo.tip()).stories[44]
    assert child.graduation.source_kind == "plan-entry"
    assert child.description.title == "Plan entry"
    assert child.relationships.blocking == (43,)
    assert read_graph(repo, repo.tip()).stories[43].relationships.blocked_by == (16, 44)
    assert len(candidates) == 2
    denied_candidate, selected = candidates
    assert denied_candidate.events.operation != selected.events.operation
    assert preflight_calls == [selected.events.operation]
    assert repo.parent(repo.tip()) == selected.snapshot.revision
    child_path = story_event_path(44)
    origin_path = story_event_path(43)
    view_path = child_path.replace("events.jsonl", "story.md")
    published = repo.read_blobs(repo.tip().tree, (origin_path, child_path, view_path))
    for event_path in (origin_path, child_path):
        envelope = validate_envelope(published[event_path].splitlines()[-1])
        assert envelope.operation_id == selected.events.operation
    assert b'"blocking": [\n    43\n  ]' in published[view_path]
    path = ".aitm/stories/000/44/draft.md"
    assert repo.read_blobs(repo.tip().tree, (path,))[path] is None
    assert len(provider.sent) == 2
    assert_branch_namespace(repo)


def test_invalid_finalizer_and_changed_workflow_preserve_tip(graduation_boundary):
    boundary = graduation_boundary
    repo, install, service = boundary.repo, boundary.install, boundary.service
    candidate_intent = service.prepare_draft(
        boundary.scope.identity, "workflow-drift", boundary.target
    )
    pinned_policy = service.policy()
    old_tip = service.snapshot(pinned_policy)
    workspace = Workspace(install)
    with workspace.lock():
        invalid_intent = FinalizationIntent(
            kind="fixture.invalid-candidate",
            version=1,
            related_preconditions=(),
            payload=b"fixture",
        )

        def invalid_output(write_projection):
            def build_related(_intent, proposed):
                number = proposed.child
                event_path = story_event_path(number)
                if write_projection:
                    view_path = event_path.replace("events.jsonl", "story.md")
                    return RelatedWriteSet(
                        read_set=(
                            ReadExpectation(path=event_path, digest=None),
                            ReadExpectation(path=view_path, digest=None),
                        ),
                        writes=(
                            BlobWrite(
                                path=view_path, content=b"overlapping projection"
                            ),
                        ),
                    )
                tail = proposed.tails[number]
                current = tail.domains["lifecycle"].relationships
                row = proposed.events.encode(
                    number,
                    "core.link.changed",
                    replace(tail, next_sequence=1),
                    LinkChange(before=current, after=current),
                    "invalid-sequence",
                )
                return RelatedWriteSet(
                    read_set=(ReadExpectation(path=event_path, digest=None),),
                    events=(EventAppend(story=number, records=(row,)),),
                )

            return build_related

        prepared_invalid = candidate_intent.model_copy(
            update={"finalization": FrozenFinalization.from_intent(invalid_intent)}
        )
        for write_projection, failure in (
            (False, FoldIntegrityError),
            (True, GraduationConflict),
        ):
            invalid_registry = FinalizerRegistry().register_candidate_finalizer(
                invalid_intent.kind, 1, invalid_output(write_projection)
            )
            with pytest.raises(failure):
                replace(service, registry=invalid_registry).build(
                    prepared_invalid,
                    IssueRef(issuer=install.issuer, number=45),
                    old_tip,
                    pinned_policy,
                    invalid_intent,
                    workspace,
                    operation="invalid",
                )
            assert repo.tip() == old_tip

        candidate = service.build(
            candidate_intent,
            IssueRef(issuer=install.issuer, number=45),
            old_tip,
            pinned_policy,
            ordinary_finalization(),
            workspace,
            operation="workflow-drift",
        )
        changed_profile = boundary.profile.replace("Ready to implement", "New Backlog")
        newer = policy_snapshot(changed_profile)
        newer.source = pinned_policy.policy.source
        newer.revision = "d" * 40
        newer.tree = "e" * 40
        assert newer.workflow.digest != pinned_policy.policy.workflow.digest
        boundary.selected.policy = newer
        rejected = service.commit(candidate, old_tip)
    assert rejected.command.local == LocalOutcome.CONFLICT
    assert "workflow changed" in " ".join(rejected.command.evidence)
    assert repo.tip() == old_tip


def test_workspace_coordinates_use_selected_repository(tmp_path):
    coordinates = (str(tmp_path / "worktree"), str(tmp_path / "metadata"))
    workspace = object.__new__(Workspace)
    workspace.repo = SimpleNamespace(worktree_coordinates=lambda: coordinates)

    assert workspace._coordinates() == coordinates

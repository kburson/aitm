"""Prove the narrow installed Plan intake permitted during provisional Develop."""

from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
from json import dumps, loads
from pathlib import Path, PurePosixPath
from typing import TYPE_CHECKING
from urllib.parse import urlencode

from aitm_core.documents import _parse, canonicalize
from aitm_core.events import validate_envelope
from aitm_core.machine.obligations import HOSTED_DELIVERY
from aitm_core.machine.profile import load_profile
from aitm_core.models.attempts import AttemptStarted, BindingPurpose
from aitm_core.models.binding import StoryRef, allows_authored
from aitm_core.models.common import LocalOutcome
from aitm_core.models.documents import DocumentSchema
from aitm_core.models.evidence import DocumentReviewCompleted, DocumentReviewTurn
from aitm_core.models.lifecycle import DocumentAcceptance, StateChange
from aitm_core.models.operations import OperationCategory, story_event_path, story_scope
from aitm_core.store.fetch import Freshness
from aitm_core.store.objects import GitCommandError
from aitm_core.store.remote import read_enumerated_direct_ref
from aitm_core.store.workspace import BindingConflict, digest

if TYPE_CHECKING:
    from aitm_core.models.operations import Operation, OperationOwner
    from aitm_core.relationships import StoryGraph
    from aitm_core.reviews.acceptance import ReviewRecord
    from aitm_core.reviews.importer import ReviewImport
    from aitm_core.reviews.native import ValidatedBundle
    from aitm_core.services import PolicyPreflight
    from aitm_core.store.backend import OperationContext, Snapshot
    from aitm_core.store.workspace import Workspace


def plan_path(path: str) -> bool:
    story = story_scope(path)
    parts = PurePosixPath(path).parts
    return (
        story is not None
        and len(parts) >= 6
        and parts[4] == "plan"
        and path.endswith(".md")
        and allows_authored(StoryRef(story=story), path)
    )


@dataclass(frozen=True, slots=True)
class PlanReview:
    request: ReviewImport
    bundle: ValidatedBundle
    base_digest: str | None


@dataclass(frozen=True, slots=True)
class PlanAcceptance:
    records: tuple[ReviewRecord, ...]
    identity_map: bytes
    legacy_session_namespace: str | None


@dataclass(frozen=True, slots=True)
class ProvisionalPlanIntake:
    workspace: Workspace
    checked: PolicyPreflight
    snapshot: Snapshot
    owner: OperationOwner
    operation: Operation
    path: str
    sync_probe: bool = False
    review: PlanReview | PlanAcceptance | None = None

    def permits(self, context: OperationContext, graph: StoryGraph) -> bool:
        if (
            context.snapshot != self.snapshot
            or context.operation != self.operation
            or self.operation.owner != self.owner
            or self.owner.binding is None
            or self.owner.generation is None
            or self.owner.actor.kind != "tool"
            or self.owner.actor.harness != "aitm-cli"
            or self.owner.actor.session is None
            or self.owner.extension is not None
            or not plan_path(self.path)
            or self.operation.intent.version != 1
            or self.operation.guards
            or self.operation.pending_actions
        ):
            return False
        try:
            return self._observe(graph, context)
        except (BindingConflict, GitCommandError, OSError, ValueError):
            # The qualified exception is withheld. Normal C31 owns the hold.
            return False

    def _observe(self, graph: StoryGraph, context: OperationContext) -> bool:
        from aitm_core.rules.trips import current_attempt

        installation = self.workspace.installation
        repo, anchor = self.workspace.repo, installation.store
        checked = self.checked
        policy, views = checked.policy, checked.views
        if (
            installation.code_remote is not None
            or anchor.planning_remote is not None
            or checked.outcome != LocalOutcome.COMPLETED
            or policy is None
            or policy.writes_fenced
            or policy.config.enforcement.mode != "advisory"
            or views.code_freshness != Freshness.LOCAL_ONLY
            or (views.local.ref, views.local.remote, views.local.observed_commit)
            != (anchor.code_default_ref, None, policy.revision)
            or (
                views.planning.ref,
                views.planning.remote,
                views.planning.observed_commit,
            )
            != (anchor.planning_ref, None, self.snapshot.revision)
            or self.operation.policy_digest != policy.source.digest
            or (repo.ref, repo.identity) != (anchor.planning_ref, self.snapshot.store)
            or read_enumerated_direct_ref(repo, anchor.code_default_ref)
            != policy.revision
            or read_enumerated_direct_ref(repo, anchor.planning_ref)
            != self.snapshot.revision
            or repo.commit_tree_oid(policy.revision) != policy.tree
            or repo.commit_tree_oid(self.snapshot.revision) != self.snapshot.tree
        ):
            return False

        story = story_scope(self.path)
        event_path = story_event_path(story)
        state = graph.states.get(story)
        life = graph.stories.get(story)
        journal = graph.logs.get(event_path)
        attempt = current_attempt(state) if state is not None else None
        if (
            not journal
            or life is None
            or life.kind not in {"story", "defect"}
            or life.graduation.source_kind != "draft"
            or attempt is None
            or context.attempts != (attempt,)
            or attempt.closed
            or attempt.recovery is not None
            or attempt.reconciliation is not None
            or attempt.executions
            or attempt.binding is not None
            or not attempt.started.provisional
            or any(
                (
                    attempt.started.binding,
                    attempt.started.source,
                    attempt.started.plan_generation,
                )
            )
            or len(attempt.clocks) != 1
            or attempt.clock_mode != "active"
            or not self._entry_is_current(life, attempt, journal, load_profile(policy))
        ):
            return False

        lease = self.workspace.require(
            StoryRef(story=story),
            self.owner.binding,
            self.owner.generation,
            self.owner.actor.session,
        )
        if (
            not lease.active
            or lease.anchor != anchor
            or lease.purpose != BindingPurpose.PLANNING
            or lease.scope != StoryRef(story=story)
            or (lease.identity, lease.generation, lease.session)
            != (self.owner.binding, self.owner.generation, self.owner.actor.session)
            or lease.branch is not None
            or lease.attempt is not None
        ):
            return False
        selected = tuple(bound for bound in lease.paths if bound.path == self.path)
        if len(selected) != 1:
            return False
        reads = {item.path: item.digest for item in self.operation.change.read_set}
        if reads.get(event_path) != digest(journal):
            return False
        writes = {item.path: item.content for item in self.operation.change.writes}
        events = self.operation.change.events
        if self.sync_probe:
            return (
                self.operation.intent.kind == "workspace-sync"
                and self.operation.category == OperationCategory.AUTHORED_SYNC
                and reads.keys() == {event_path}
                and not writes
                and not events
                and self.review is None
            )

        before = repo.read_blobs(self.snapshot.tree, (self.path,))[self.path]
        local = self.workspace.filesystem.read(Path(lease.worktree), self.path)
        if self.path not in reads or reads[self.path] != digest(before):
            return False
        if selected[0].digest != digest(before):
            return False
        if self.operation.intent.kind == "workspace-sync":
            return (
                self.operation.category == OperationCategory.AUTHORED_SYNC
                and self.review is None
                and not events
                and reads.keys() == {event_path, self.path}
                and writes.keys() == {self.path}
                and writes[self.path] == local
                and self._plan(local, story)
            )
        if self.operation.category != OperationCategory.NORMAL or local != before:
            return False
        records = tuple(
            validate_envelope(line) for batch in events for line in batch.records
        )
        if any(
            row.story != story
            or row.actor != self.owner.actor
            or row.operation_id != self.operation.operation_id
            or row.policy_digest != self.operation.policy_digest
            for row in records
        ) or any(batch.path != event_path for batch in events):
            return False
        if (
            isinstance(self.review, PlanReview)
            and self.operation.intent.kind == "review.import"
        ):
            return self._import(story, before, reads, writes, records)
        if (
            isinstance(self.review, PlanAcceptance)
            and self.operation.intent.kind == "plan.accept"
        ):
            return self._accept(story, before, reads, writes, records)
        return False

    def _entry_is_current(self, life, attempt, raw, profile) -> bool:
        events = tuple(validate_envelope(line) for line in raw.splitlines())
        last = next(
            (row for row in reversed(events) if row.type == "core.state.changed"), None
        )
        if (
            last is None
            or last.actor != self.owner.actor
            or last.policy_digest != self.operation.policy_digest
        ):
            return False
        change = StateChange.model_validate_json(dumps(last.data))
        return (
            change.mode == "advisory"
            and change.attempt == attempt.started.attempt
            and change.to_state == life.workflow_state
            and (change.to_state.workflow_id, change.to_state.revision)
            == (profile.id, profile.source.digest)
            and change.to_state.state_id == HOSTED_DELIVERY.implementation
            and any(
                edge.kind == "normal"
                and edge.operation == HOSTED_DELIVERY.start
                and (edge.source, edge.target)
                == (change.edge.source, change.edge.target)
                and change.edge.kind == edge.kind
                for edge in profile.ordinary_edges
            )
            and any(
                row.type == "core.attempt.started"
                and row.id == attempt.clocks[0].cause_event_id
                and row.operation_id == last.operation_id
                and row.actor == last.actor
                and row.policy_digest == last.policy_digest
                and AttemptStarted.model_validate_json(dumps(row.data))
                == attempt.started
                for row in events
            )
        )

    def _plan(self, raw: bytes | None, story: int) -> bool:
        if raw is None:
            return False
        header = _parse(raw).header
        policy = self.checked.policy
        return (
            header.get("schema") == "aitm.doc/v1"
            and header.get("story") == story
            and header.get("role") == "plan"
            and header.get("source") == f"source:{policy.revision}:{policy.tree}"
        )

    def _import(self, story, before, reads, writes, records) -> bool:
        from aitm_core.reviews.importer import _capsule, _originals, _revised_document
        from aitm_core.reviews.turns import _existing, _fact, _predecessor_name, _story

        proof = self.review
        request, bundle = proof.request, proof.bundle
        record = bundle.record
        if (
            (request.story, request.path) != (story, self.path)
            or (request.binding_id, request.generation, request.session)
            != (self.owner.binding, self.owner.generation, self.owner.actor.session)
            or not request.project_authored
            or request.context.snapshot != self.snapshot
            or request.context.owner != self.owner
            or request.context.operation_id != self.operation.operation_id
            or proof.base_digest != digest(before)
            or not self._plan(record.final_bytes, story)
        ):
            return False
        originals = _originals(record, bundle)
        level, _ = _capsule(request, record, originals, bundle)
        _, state = _story(level.context, story)
        retained = _existing(level, state)
        expected = {
            f"{level.capsule}/{name}": value for name, value in originals.items()
        }
        if retained.opening is not None:
            expected[f"{level.capsule}/base.md"] = record.base_bytes
        revised = _revised_document(
            story, self.path, before, record.base_bytes, record.final_bytes
        )
        if self.path in writes:
            if revised is None or writes[self.path] != revised:
                return False
        native = {
            (turn.response.round, turn.response.role): turn.anchor
            for turn in (bundle.native.turns if bundle.native is not None else ())
        }
        by_name = {item.name: item for item in record.originals}
        submissions = []
        for round_ in record.rounds:
            for turn in (round_.reviewer, round_.author):
                key = (turn.round, turn.role)
                name = f"{turn.role}-response-{turn.round}.md"
                fact = _fact(
                    level,
                    turn,
                    by_name[name],
                    by_name.get(_predecessor_name(turn)),
                    native.get(key),
                )
                prior = retained.turns.get(key)
                if prior is None:
                    submissions.append(fact)
                elif prior != fact:
                    expected[f"{level.capsule}/timing/{name}.json"] = (
                        fact.model_dump_json().encode()
                    )

        submitted = []
        completion = []
        for row in records:
            if row.type == "core.doc-review.submitted":
                submitted.append(
                    DocumentReviewTurn.model_validate_json(dumps(row.data))
                )
            elif row.type == "core.doc-review.completed":
                completion.append(
                    DocumentReviewCompleted.model_validate_json(dumps(row.data))
                )
            else:
                return False
        if submitted != submissions or len(completion) != int(
            retained.completion is None
        ):
            return False
        if completion:
            (fact,) = completion
            if (
                (
                    fact.record_id,
                    fact.path,
                    fact.level,
                    fact.outcome,
                    fact.rounds,
                    fact.manifest_path,
                )
                != (
                    level.record_id,
                    self.path,
                    level.level,
                    "exhausted",
                    record.manifest.rounds,
                    f"{level.capsule}/review-manifest.md",
                )
                or fact.final_digest
                != canonicalize(record.final_bytes, DocumentSchema()).canonical_sha256
                or fact.base_digest
                != canonicalize(record.base_bytes, DocumentSchema()).canonical_sha256
            ):
                return False
        return all(
            path in expected
            and raw is not None
            and expected[path] == raw
            and path in reads
            and reads[path] is None
            for path, raw in writes.items()
            if path != self.path
        ) and all(
            (writes[path] == raw) if path in writes else reads.get(path) == digest(raw)
            for path, raw in expected.items()
        )

    def _accept(self, story, before, reads, writes, records) -> bool:
        if not self._plan(before, story) or len(records) != 1:
            return False
        (row,) = records
        if row.type != "core.doc.accepted":
            return False
        fact = DocumentAcceptance.model_validate_json(dumps(row.data))
        proof = self.review
        document = canonicalize(before, DocumentSchema())
        if (
            fact.role,
            fact.path,
            fact.raw_digest,
            fact.canonical_digest,
            fact.source_planning_sha,
            fact.policy_digest,
        ) != (
            "plan",
            self.path,
            document.raw_sha256,
            document.canonical_sha256,
            self.snapshot.revision,
            self.operation.policy_digest,
        ):
            return False
        root = PurePosixPath(story_event_path(story)).parent / "evidence"
        identity = sha256(proof.identity_map).hexdigest()
        path = f"{root}/review-identities/{identity}.json"
        mapping = {"path": path, "sha256": identity}
        reference = path
        if proof.legacy_session_namespace is not None:
            metadata = {"legacy_session_namespace": proof.legacy_session_namespace}
            mapping.update(metadata)
            reference = f"{path}#{urlencode(metadata)}"
        reviewed = {
            f"{root}/reviews/{item.record_id}/review-manifest.md"
            for item in proof.records
            if item.review.record.manifest.artifact_path == self.path
        }
        manifests = set(fact.review_refs) - {reference}
        return (
            reference in fact.review_refs
            and bool(manifests)
            and manifests <= reviewed
            and all(reads.get(item) is not None for item in manifests)
            and loads(self.operation.intent.payload) == {"identity_mapping": mapping}
            and (
                (
                    writes == {path: proof.identity_map}
                    and path in reads
                    and reads[path] is None
                )
                or (not writes and reads.get(path) == identity)
            )
        )

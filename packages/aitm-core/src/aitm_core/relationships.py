"""Build reciprocal relationship edits from a pinned planning graph."""

from dataclasses import dataclass
from graphlib import CycleError, TopologicalSorter
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from aitm_core.events import StoryState, core_reducers, fold
from aitm_core.migration.history import PATH, Historical
from aitm_core.models.attempts import AttemptState
from aitm_core.models.events import EventEnvelope
from aitm_core.models.lifecycle import (
    DefectEvidence,
    LifecycleFact,
    LifecycleState,
    LinkChange,
    Relationships,
)
from aitm_core.models.operations import (
    EventAppend,
    OperationOwner,
    Positive,
    story_event_path,
    story_scope,
)
from aitm_core.store.backend import Snapshot
from aitm_core.store.objects import Repository
from aitm_core.store.validation import _entries


class GraphConflict(ValueError):
    """A related-story request conflicts with the pinned graph."""


class LinkRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    story: Positive
    other: Positive
    relation: Literal["parent", "blocked-by", "defect-evidence"]
    remove: bool = False
    evidence: DefectEvidence | None = Field(
        default=None, exclude_if=lambda value: value is None
    )

    @model_validator(mode="after")
    def check_report(self):
        if self.relation == "defect-evidence":
            if (
                self.remove
                or self.evidence is None
                or self.evidence.affected != self.other
            ):
                raise ValueError("Supply a complete defect report without --remove.")
        elif self.evidence is not None:
            raise ValueError("Unexpected defect report.")
        return self


@dataclass(frozen=True, slots=True)
class StoryGraph:
    stories: dict[int, LifecycleState]
    states: dict[int, StoryState]
    logs: dict[str, bytes | None]
    history: Historical | None = None


def read_graph(repo: Repository, snapshot: Snapshot) -> StoryGraph:
    paths = []
    entries = _entries(repo, snapshot)
    for path in entries:
        if path.endswith("/events.jsonl"):
            story = story_scope(path)
            if story is not None and path == story_event_path(story):
                paths.append(path)
    logs = dict(repo.read_blobs(snapshot.tree, tuple(sorted(paths))))
    states = {}
    stories = {}
    for path, raw in logs.items():
        if not raw:
            continue
        state = fold(raw.splitlines(keepends=True), core_reducers())
        assert state.story_id is not None
        life = state.domains.get("lifecycle")
        if isinstance(life, LifecycleState):
            stories[state.story_id] = life
            states[state.story_id] = state
    history = None
    if PATH in entries:
        from aitm_core.store.validation import read_history

        history = read_history(repo, snapshot)
    graph = StoryGraph(stories, states, logs, history)
    if history:
        checked_relations(graph, {})
    return graph


def validate_graph(
    relations: dict[int, Relationships],
    kinds: dict[int, str],
    replacements: dict[int, int],
    historical: tuple[tuple[int, int], ...] = (),
) -> None:
    for child, parent in historical:
        if (
            child not in relations
            or relations[child].parent != parent
            or kinds.get(parent) in (None, "epic")
        ):
            raise GraphConflict("changed historical parent pair")
    parents = {}
    prerequisites = {}
    for number, facts in relations.items():
        associated = (*facts.children, *facts.blocking, *facts.blocked_by)
        report = facts.defect_evidence
        if report:
            associated = (*associated, report.affected, *report.investigations)
        if facts.parent is not None:
            associated = (*associated, facts.parent)
        if number in associated or replacements.get(number) == number:
            raise GraphConflict("A story cannot link to itself.")
        if any(target not in relations for target in associated):
            raise GraphConflict("A related story has no initialized identity.")
        if facts.parent is not None and (
            (kinds[facts.parent] != "epic" and (number, facts.parent) not in historical)
            or number not in relations[facts.parent].children
        ):
            raise GraphConflict("An epic parent requires a reciprocal child link.")
        for child in facts.children:
            if relations[child].parent != number:
                raise GraphConflict("An epic child requires a reciprocal parent link.")
        if any(
            number not in relations[target].blocking for target in facts.blocked_by
        ) or any(
            number not in relations[target].blocked_by for target in facts.blocking
        ):
            raise GraphConflict("A dependency requires its reciprocal link.")
        if report and (
            kinds[number] != "defect"
            or kinds[report.affected] != "story"
            or any(kinds[i] != "spike" for i in report.investigations)
        ):
            raise GraphConflict(
                "A defect requires an affected story and investigation spikes."
            )
        parents[number] = () if facts.parent is None else (facts.parent,)
        replacement = replacements.get(number)
        if replacement is not None and replacement not in relations:
            raise GraphConflict("A replacement must name an initialized story.")
        prerequisites[number] = facts.blocked_by + (
            () if replacement is None else (replacement,)
        )
        if report:
            prerequisites[number] += report.investigations
    for graph, kind in (
        (parents, "parent"),
        (prerequisites, "dependency or replacement"),
    ):
        try:
            tuple(TopologicalSorter(graph).static_order())
        except CycleError as error:
            raise GraphConflict(f"The {kind} graph contains a cycle.") from error


def checked_relations(
    graph: StoryGraph,
    changes: dict[int, Relationships],
    new: tuple[int, str] | None = None,
) -> None:
    relations = {number: life.relationships for number, life in graph.stories.items()}
    kinds = {number: life.kind for number, life in graph.stories.items()}
    replacements = {
        number: last.replacement_story
        for number, life in graph.stories.items()
        if life.transitions
        and (last := life.transitions[-1]).replacement_story is not None
    }
    relations.update(changes)
    if new is not None:
        kinds[new[0]] = new[1]
    if graph.history:
        for row in graph.history.records:
            if (
                row.story in relations
                or row.story in kinds
                or row.story in replacements.values()
            ):
                raise GraphConflict("historical identity is read-only")
            relations[row.story] = row.links
            kinds[row.story] = row.kind
    validate_graph(
        relations, kinds, replacements, graph.history.parents if graph.history else ()
    )


def _active(graph: StoryGraph, number: int) -> bool:
    attempts = graph.states[number].domains.get("attempts")
    if not isinstance(attempts, AttemptState) or attempts.current_attempt is None:
        return False
    current = attempts.attempts.get(attempts.current_attempt)
    return current is not None and not current.closed


def _check_report(graph: StoryGraph, number: int, report: DefectEvidence) -> None:
    defect = graph.stories[number]
    if (
        defect.kind != "defect"
        or defect.workflow_state.terminal
        or "plan" in defect.accepted_documents
        or _active(graph, number)
    ):
        raise GraphConflict(
            "Record evidence on an open defect before plan acceptance and implementation."
        )
    for i in (report.affected, *report.investigations):
        target = graph.stories.get(i)
        if i == number or target is None:
            raise GraphConflict("Specify distinct initialized native targets.")
        if target.workflow_state.terminal:
            if (
                not target.transitions
                or target.transitions[-1].disposition != "delivered"
            ):
                raise GraphConflict(f"Target #{i} was not delivered.")
        elif i == report.affected and not _active(graph, i):
            raise GraphConflict("Affected story requires an open attempt or delivery.")


def link_changes(graph: StoryGraph, request: LinkRequest) -> dict[int, Relationships]:
    number, other = request.story, request.other
    if number == other:
        raise GraphConflict("A story cannot link to itself.")
    if number not in graph.stories or other not in graph.stories:
        raise GraphConflict("Both relationship endpoints must be initialized stories.")
    left = graph.stories[number].relationships
    right = graph.stories[other].relationships
    changes = {}

    def amend(values: tuple[int, ...], member: int, remove: bool) -> tuple[int, ...]:
        return tuple(
            sorted(set(values) - {member} if remove else set(values) | {member})
        )

    if request.evidence is not None:
        if left.defect_evidence == request.evidence:
            return {}
        _check_report(graph, number, request.evidence)
        changes[number] = left.model_copy(update={"defect_evidence": request.evidence})
    elif request.relation == "parent":
        if request.remove and left.parent != other:
            raise GraphConflict("The selected epic is not the current parent.")
        if left.parent is not None and left.parent != other:
            previous = graph.stories[left.parent].relationships
            changes[left.parent] = previous.model_copy(
                update={"children": amend(previous.children, number, True)}
            )
        changes[number] = left.model_copy(
            update={"parent": None if request.remove else other}
        )
        changes[other] = right.model_copy(
            update={"children": amend(right.children, number, request.remove)}
        )
    else:
        changes[number] = left.model_copy(
            update={"blocked_by": amend(left.blocked_by, other, request.remove)}
        )
        changes[other] = right.model_copy(
            update={"blocking": amend(right.blocking, number, request.remove)}
        )
    checked_relations(graph, changes)
    return {
        key: after
        for key, after in changes.items()
        if after != graph.stories[key].relationships
    }


@dataclass(frozen=True, slots=True)
class EventContext:
    operation: str
    owner: OperationOwner
    stamp: str
    policy_digest: str

    def encode(
        self,
        story: int,
        name: str,
        state: StoryState,
        fact: LifecycleFact,
        label: str,
        *,
        include_null_data: bool = False,
    ) -> bytes:
        return (
            EventEnvelope(
                v=1,
                id=f"{self.operation}:{label}:{story}",
                ts=self.stamp,
                type=name,
                story=story,
                actor=self.owner.actor,
                operation_id=self.operation,
                sequence=state.next_sequence,
                prior_log_digest=state.prior_log_digest,
                policy_digest=self.policy_digest,
                data=fact.model_dump(
                    mode="json", by_alias=True, exclude_none=not include_null_data
                ),
            )
            .model_dump_json(exclude_none=True)
            .encode()
        )


def reciprocal_events(
    graph: StoryGraph, changes: dict[int, Relationships], context: EventContext
) -> tuple[EventAppend, ...]:
    return tuple(
        EventAppend(
            story=number,
            records=(
                context.encode(
                    number,
                    "core.link.changed",
                    graph.states[number],
                    LinkChange(before=graph.stories[number].relationships, after=after),
                    "links",
                ),
            ),
        )
        for number, after in sorted(changes.items())
    )

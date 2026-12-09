"""Map legacy v0 occurrences without claiming v1 domain or runtime authority."""

from collections import defaultdict
from collections.abc import Iterable
from datetime import datetime
from hashlib import sha256
from pathlib import PurePosixPath, PureWindowsPath
from typing import cast

from pydantic import JsonValue

from aitm_core.migration.kinds import map_legacy_kind
from aitm_core.models.events import EventActor
from aitm_core.models.lifecycle import StoryKind
from aitm_core.models.migration import (
    LegacyHeader,
    LegacyOccurrence,
    LegacyRecord,
    MappedLegacyDependency,
    MappedLegacyEvent,
    MappedLegacyStory,
    MappedRecords,
    MigrationBlocker,
    MigrationInventory,
)
from aitm_core.models.migration_kind import (
    KindMapping,
    KindProvenance,
    ResolvedKind,
    UnresolvedKind,
)

_RECORDED_CORE_TYPES = frozenset(
    """
    core.aggregate-delivery.recorded core.attempt.started core.delivery-resource.bound
    core.delivery.recorded core.delivery.verified core.design.accepted core.design.inherited
    core.design.review.recorded core.doc-review.completed core.doc-review.submitted
    core.doc.accepted core.draft.created core.epic-supplement.recorded
    core.estimate.corrected core.estimate.recorded core.estimate.set core.evidence.recorded
    core.gate.held core.guard.evaluated core.integration.provisioned core.issue.closed
    core.issue.disposition-set core.jit.recorded core.kind.changed core.lifecycle.transitioned
    core.link.blocked-by-added core.link.blocker-added core.link.blocker-removed
    core.link.blocking-added core.link.changed core.link.child-added core.link.child-removed
    core.link.dependency-added core.link.dependency-reconciled core.link.dependency-removed
    core.link.dependent-added core.link.dependent-removed core.link.parent-recorded
    core.link.parent-set core.link.parentage-reconciled core.link.predecessor-added
    core.link.prerequisite-added core.plan.accepted core.plan.amended core.plan.reconciled
    core.planning-effort.recorded core.qualification.held core.qualification.started
    core.rank.corrected core.rank.set core.resource.observed core.review.recorded
    core.scope.refreshed core.scope.resolved core.session.started core.signoff.recorded
    core.source-delivery.recorded core.source-review.recorded core.spike.acceptance.recorded
    core.state.entered core.story.graduated core.story.signed-off core.test.candidate-updated
    core.test.receipt
    """.split()
)
_LINK_RULES = {
    "core.link.dependency-added": (
        ("blocked_by", "forward", True),
        ("blocks", "reverse", True),
    ),
    "core.link.dependency-removed": (("blocked_by", "forward", False),),
    "core.link.dependent-added": (("blocking", "reverse", True),),
    "core.link.dependent-removed": (("blocking", "reverse", False),),
    "core.link.blocked-by-added": (("prerequisite", "forward", True),),
    "core.link.blocker-added": (("blocked-by", "forward", True),),
    "core.link.blocker-removed": (("blocked-by", "forward", False),),
    "core.link.blocking-added": (
        ("blocks", "reverse", True),
        ("dependent", "reverse", True),
    ),
    "core.link.predecessor-added": (("blocked-by", "forward", True),),
    "core.link.prerequisite-added": (("blocked-by", "forward", True),),
    "core.link.changed": (("blocked_by_added", "forward", True),),
    "core.link.dependency-reconciled": (
        ("added_prerequisite", "forward", True),
        ("removed_prerequisite", "forward", False),
        ("blocked_by", "forward", True),
        ("added_dependent", "reverse", True),
        ("removed_dependent", "reverse", False),
        ("blocks", "reverse", True),
        ("blocking_added", "reverse", True),
        ("blocking_removed", "reverse", False),
        ("removed_blocking", "reverse", False),
    ),
}


def _text(value: JsonValue) -> str | None:
    return value if isinstance(value, str) and value.strip() else None


def _id(value: JsonValue) -> int | None:
    return value if type(value) is int and value > 0 else None


def _actor(value: JsonValue) -> EventActor | None:
    if value is None:
        return None
    if not isinstance(value, dict):
        raise ValueError("unresolved legacy actor")
    actor_kind = value.get("kind")
    if actor_kind not in ("agent", "human", "tool"):
        raise ValueError("unresolved legacy actor kind")
    preferred = _text(value.get("on_behalf_of"))
    alternate = _text(value.get("on-behalf-of"))
    if preferred is not None and alternate is not None and preferred != alternate:
        raise ValueError("conflicting legacy actor aliases")
    return EventActor(
        kind=actor_kind,
        harness=_text(value.get("harness")),
        session=_text(value.get("session")),
        on_behalf_of=preferred or alternate,
    )


def _normalize(record: LegacyRecord) -> MappedLegacyEvent:
    row = record.envelope
    event_type = _text(row.get("type", row.get("event")))
    timestamp = _text(row.get("ts"))
    data = row.get("data")
    if type(row.get("v")) is not int or row["v"] != 0:
        raise ValueError("unsupported legacy version")
    if event_type is None or timestamp is None or not isinstance(data, dict):
        raise ValueError("unresolved legacy envelope")
    if datetime.fromisoformat(timestamp).utcoffset() is None:
        raise ValueError("legacy occurrence has no time zone")
    source_story = row.get("story")
    story = _id(source_story)
    if story != record.file_story and not (
        source_story is None and event_type.startswith("core.draft.")
    ):
        raise ValueError("unresolved legacy story affinity")

    if (
        event_type.startswith("core.estimate.")
        and data.get("phase") == "parent-plan-decomposition"
    ):
        data = {**data, "phase": "decomposition"}
    if event_type == "core.story.graduated":
        raw_origin = _text(data.get("origin_kind"))
        plan_key = _text(data.get("plan_key"))
        if (
            raw_origin in {"parent-plan", "plan-entry", "parent-plan-decomposition"}
            and plan_key
        ):
            data = {**data, "source_kind": "plan-entry", "plan_key": plan_key}

    identity = _text(row.get("id"))
    if identity is None:
        origin = record.origin
        identity = f"{origin.path}:{origin.line}:{origin.raw_digest}"
    return MappedLegacyEvent(
        identity=identity,
        story=story,
        event_type=event_type,
        occurred_at=timestamp,
        actor=_actor(row.get("actor")),
        origin=record.origin,
        data=data,
        provenance=row.get("provenance"),
    )


def _event_blocker(event: MappedLegacyEvent, code: str) -> MigrationBlocker:
    return MigrationBlocker(
        code=code, path=event.origin.path, line=event.origin.line, story=event.story
    )


def _links(
    events: Iterable[MappedLegacyEvent],
    headers: Iterable[LegacyHeader],
    blockers: list[MigrationBlocker],
) -> tuple[MappedLegacyDependency, ...]:
    links: dict[tuple[int, int], dict[str, tuple[bool, LegacyOccurrence]]] = (
        defaultdict(dict)
    )
    for event in events:
        story = event.story
        if story is None:
            continue
        for key, direction, added in _LINK_RULES.get(event.event_type, ()):
            if key not in event.data:
                continue
            value = event.data[key]
            targets = value if isinstance(value, list) else [value]
            for target in targets:
                related = _id(target)
                if related is None or related == story:
                    blockers.append(
                        _event_blocker(event, "invalid-dependency-endpoint")
                    )
                    continue
                pair = (story, related) if direction == "forward" else (related, story)
                links[pair][direction] = (added, event.origin)

    for header in headers:
        evidence = LegacyOccurrence(
            path=header.path, line=1, raw_digest=header.raw_digest
        )
        for field, direction in (("blocked-by", "forward"), ("blocking", "reverse")):
            targets = header.fields.get(field)
            if targets is None:
                continue
            if not isinstance(targets, list):
                blockers.append(
                    MigrationBlocker(
                        code="invalid-header-dependency",
                        path=header.path,
                        story=header.story,
                    )
                )
                continue
            for target in targets:
                related = _id(target)
                if related is None or related == header.story:
                    blockers.append(
                        MigrationBlocker(
                            code="invalid-header-dependency",
                            path=header.path,
                            story=header.story,
                        )
                    )
                    continue
                pair = (
                    (header.story, related)
                    if direction == "forward"
                    else (related, header.story)
                )
                links[pair].setdefault(direction, (True, evidence))

    paired = []
    for (story, prerequisite), sides in sorted(links.items()):
        active = {
            direction: origin for direction, (added, origin) in sides.items() if added
        }
        if not active:
            continue
        if len(active) != 2:
            evidence = next(iter(active.values()))
            blockers.append(
                MigrationBlocker(
                    code="conflicting-dependency"
                    if len(sides) == 2
                    else "unpaired-dependency",
                    path=evidence.path,
                    line=evidence.line,
                    story=story,
                )
            )
            continue
        paired.append(
            MappedLegacyDependency(
                story=story,
                prerequisite=prerequisite,
                forward=active["forward"],
                reverse=active["reverse"],
            )
        )
    _mark_cycles(paired, blockers)
    return tuple(paired)


def _mark_cycles(
    dependencies: Iterable[MappedLegacyDependency], blockers: list[MigrationBlocker]
) -> None:
    # Topological removal handles large chains without recursion.
    successors: dict[int, list[MappedLegacyDependency]] = defaultdict(list)
    remaining: dict[int, int] = defaultdict(int)
    for dependency in dependencies:
        remaining[dependency.story] += 1
        remaining.setdefault(dependency.prerequisite, 0)
        successors[dependency.prerequisite].append(dependency)
    available = [story for story, count in remaining.items() if count == 0]
    while available:
        for dependency in successors[available.pop()]:
            remaining[dependency.story] -= 1
            if remaining[dependency.story] == 0:
                available.append(dependency.story)
    for dependency in dependencies:
        if remaining[dependency.story] and remaining[dependency.prerequisite]:
            blockers.append(
                MigrationBlocker(
                    code="cyclic-dependency",
                    path=dependency.forward.path,
                    line=dependency.forward.line,
                    story=dependency.story,
                )
            )


def _kind_history(
    header: LegacyHeader, events: list[MappedLegacyEvent]
) -> tuple[KindMapping, StoryKind | None]:
    provenance = KindProvenance(header_path=header.path, raw_digest=header.raw_digest)
    original = tuple(
        cast(StoryKind, event.data["kind"])
        for event in events
        if event.event_type == "core.story.graduated" and "kind" in event.data
    )
    splits = [event for event in events if event.event_type == "core.kind.changed"]
    if not splits:
        result = map_legacy_kind(header.fields, original, provenance)
        return result, result.kind if isinstance(result, ResolvedKind) else None

    # A recorded split can explain a difference between graduation and the current
    # header. Historical evidence must identify both sides; no split is inferred.
    split = splits[0].data
    previous = split.get("from")
    destination = split.get("to", split.get("kind"))
    if (
        len(splits) != 1
        or not original
        or previous not in ("story", "defect", "spike")
        or any(kind != previous for kind in original)
        or destination != "epic"
        or ("kind" in split and split["kind"] != destination)
    ):
        return UnresolvedKind(reason="contradictory", provenance=provenance), None

    current = map_legacy_kind(header.fields, ("epic",), provenance)
    if isinstance(current, UnresolvedKind):
        return current, None
    return (
        ResolvedKind(kind=original[0], provenance=provenance, basis="historical-fact"),
        current.kind,
    )


def _map_story(
    header: LegacyHeader,
    events: list[MappedLegacyEvent],
    blockers: list[MigrationBlocker],
) -> MappedLegacyStory:
    fields = header.fields
    kind, current_kind = _kind_history(header, events)
    if isinstance(kind, UnresolvedKind):
        blockers.append(
            MigrationBlocker(
                code=f"legacy-kind-{kind.reason}", path=header.path, story=header.story
            )
        )
    if _id(fields.get("id")) != header.story:
        blockers.append(
            MigrationBlocker(
                code="header-story-mismatch", path=header.path, story=header.story
            )
        )

    states = [
        _text(event.data.get("state", event.data.get("to")))
        for event in events
        if event.event_type in {"core.state.entered", "core.lifecycle.transitioned"}
    ]
    last_worktree = _text(fields.get("last-worktree"))
    worktree_id = None
    if last_worktree and (
        PurePosixPath(last_worktree).is_absolute()
        or PureWindowsPath(last_worktree).is_absolute()
    ):
        worktree_id = sha256(
            f"legacy-worktree-v0\0{last_worktree}".encode()
        ).hexdigest()
    priority = next(
        (
            value
            for event in reversed(events)
            if (value := _text(event.data.get("priority")))
        ),
        _text(fields.get("priority")),
    )
    return MappedLegacyStory(
        story=header.story,
        kind=kind,
        current_kind=current_kind,
        state=next(
            (state for state in reversed(states) if state), _text(fields.get("state"))
        ),
        priority=priority,
        plan_origin=fields.get("plan-origin"),
        legacy_worktree_id=worktree_id,
        legacy_host_association="unresolved" if worktree_id else None,
    )


def _check_issuance(
    events: Iterable[MappedLegacyEvent], blockers: list[MigrationBlocker]
) -> None:
    claimed: dict[str, MappedLegacyEvent] = {}
    for event in events:
        if event.event_type != "core.story.graduated":
            continue
        alias = _text(
            event.data.get("idempotency_key", event.data.get("issuance_alias"))
        )
        if alias is None:
            continue
        prior = claimed.setdefault(alias, event)
        if prior.story != event.story:
            blockers.append(_event_blocker(event, "ambiguous-issuance-alias"))


def map_v0(inventory: MigrationInventory) -> MappedRecords:
    """Project known data and report every unsupported required input."""
    blockers = list(inventory.blockers)
    known = []
    opaque = []
    by_story: dict[int, list[MappedLegacyEvent]] = defaultdict(list)
    headers: dict[int, list[LegacyHeader]] = defaultdict(list)
    for header in inventory.headers:
        headers[header.story].append(header)
    for record in inventory.records:
        try:
            event = _normalize(record)
        except ValueError:
            blockers.append(
                MigrationBlocker(
                    code="unresolved-legacy-envelope",
                    path=record.origin.path,
                    line=record.origin.line,
                    story=record.file_story,
                )
            )
            continue
        if event.event_type not in _RECORDED_CORE_TYPES:
            opaque.append(event)
            if event.event_type.startswith("core."):
                blockers.append(
                    _event_blocker(event, "unsupported-required-legacy-event")
                )
            continue
        known.append(event)

    def occurrence(event: MappedLegacyEvent):
        return (
            datetime.fromisoformat(event.occurred_at),
            event.origin.path,
            event.origin.line,
        )

    known.sort(key=occurrence)
    opaque.sort(key=occurrence)
    for event in known:
        if event.story is not None:
            by_story[event.story].append(event)
    for story in sorted(by_story.keys() - headers.keys()):
        blockers.append(_event_blocker(by_story[story][0], "missing-legacy-header"))

    stories = []
    selected_headers = []
    for story, candidates in sorted(headers.items()):
        header = candidates[0]
        parent = PurePosixPath(header.path).parent
        if len(candidates) > 1 or any(
            PurePosixPath(event.origin.path).parent != parent
            for event in by_story[story]
        ):
            blockers.append(
                MigrationBlocker(
                    code="ambiguous-legacy-story-path", path=header.path, story=story
                )
            )
            continue
        stories.append(_map_story(header, by_story[story], blockers))
        if _id(header.fields.get("id")) == story:
            selected_headers.append(header)
    dependencies = _links(known, selected_headers, blockers)
    _check_issuance(known, blockers)
    return MappedRecords(
        stories=tuple(stories),
        events=tuple(known),
        dependencies=dependencies,
        opaque=tuple(opaque),
        blockers=tuple(blockers),
    )

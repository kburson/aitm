"""Map legacy v0 occurrences without claiming v1 domain or runtime authority."""

import json
import re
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
    MappedLegacyIssuanceAlias,
    MappedLegacyParentage,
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
    core.test.receipt core.story.note core.children.added core.children.reconciled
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
    if (
        event_type in ("manual-planning", "manual-checkpoint")
        and set(row)
        <= {"type", "issue", "from", "to", "at", "parent", "rank", "owner", "evidence"}
        and _id(row.get("issue")) is not None
        and all(_text(row.get(k)) for k in ("from", "to", "at", "evidence"))
    ):
        # Preserve the whole witness as opaque evidence. Never synthesize a transition.
        row = {"v": 0, "story": row["issue"], "ts": row["at"], "data": row}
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
    if event_type == "core.children.reconciled":
        children = data.get("children")
        if (
            set(data) != {"basis", "children"}
            or not _text(data["basis"])
            or not isinstance(children, list)
            or any(_id(child) is None or child == story for child in children)
            or len(set(children)) != len(children)
        ):
            raise ValueError("invalid child membership snapshot")
    if event_type == "core.children.added" and (
        not isinstance(data.get("children"), list) or not data["children"]
    ):
        raise ValueError("unresolved child membership")
    if event_type == "core.story.graduated":
        raw_origin = _text(data.get("origin_kind"))
        plan_key = _text(data.get("plan_key"))
        if (
            raw_origin
            in {
                "accepted-parent-decomposition",
                "parent-plan",
                "plan-entry",
                "parent-plan-decomposition",
            }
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


_PARENT_ROWS = {
    "core.link.parent-set",
    "core.link.parent-recorded",
    "core.link.parentage-reconciled",
}
_CHILD_ROWS = {
    "core.children.added": (("children", True),),
    "core.children.reconciled": (("children", True),),
    "core.link.child-added": (("child", True), ("children", True)),
    "core.link.child-removed": (("child", False),),
    "core.link.dependency-reconciled": (
        ("added_children", True),
        ("children_added", True),
    ),
    "core.link.parentage-reconciled": (
        ("added_children", True),
        ("removed_children", False),
    ),
}


def _parentage(
    events: Iterable[MappedLegacyEvent],
    headers: Iterable[LegacyHeader],
    blockers: list[MigrationBlocker],
) -> tuple[MappedLegacyParentage, ...]:
    declared: dict[int, tuple[int | None, LegacyOccurrence]] = {}
    reconciled: set[int] = set()
    memberships: dict[tuple[int, int], tuple[bool, LegacyOccurrence]] = {}
    for event in events:
        story = event.story
        if story is None:
            continue
        if event.event_type == "core.children.reconciled":
            # Replace only the parent's side. Child claims must still agree.
            reconciled.add(story)
            memberships = {
                pair: fact for pair, fact in memberships.items() if pair[1] != story
            }
        if event.event_type in _PARENT_ROWS:
            parent_field = next(
                (key for key in ("parent", "new_parent") if key in event.data), None
            )
            if parent_field is not None:
                value = event.data[parent_field]
                parent = _id(value)
                if (value is None or parent is not None) and parent != story:
                    declared[story] = (parent, event.origin)
                else:
                    blockers.append(_event_blocker(event, "invalid-parentage"))
        for field, added in _CHILD_ROWS.get(event.event_type, ()):
            if field not in event.data:
                continue
            value = event.data[field]
            children = value if isinstance(value, list) else [value]
            for raw_child in children:
                child = _id(raw_child)
                if child is None or child == story:
                    blockers.append(_event_blocker(event, "invalid-parentage"))
                else:
                    memberships[(child, story)] = (added, event.origin)

    for header in headers:
        origin = LegacyOccurrence(
            path=header.path, line=1, raw_digest=header.raw_digest
        )
        parent = _id(header.fields.get("parent"))
        if parent == header.story:
            blockers.append(
                MigrationBlocker(
                    code="invalid-parentage", path=header.path, story=header.story
                )
            )
        elif "parent" in header.fields and (
            parent is not None or header.fields["parent"] is None
        ):
            declared.setdefault(header.story, (parent, origin))
        if header.story in reconciled:
            continue
        children = header.fields.get("children")
        if isinstance(children, list):
            for raw_child in children:
                child = _id(raw_child)
                if child is None or child == header.story:
                    blockers.append(
                        MigrationBlocker(
                            code="invalid-parentage",
                            path=header.path,
                            story=header.story,
                        )
                    )
                else:
                    memberships.setdefault((child, header.story), (True, origin))

    paired = []
    for (child, parent), (active, origin) in sorted(memberships.items()):
        if not active:
            continue
        claim = declared.get(child)
        if claim is None or claim[0] != parent:
            blockers.append(
                MigrationBlocker(
                    code="unpaired-parentage"
                    if claim is None
                    else "conflicting-parentage",
                    path=origin.path,
                    line=origin.line,
                    story=child,
                )
            )
            continue
        paired.append(
            MappedLegacyParentage(
                child=child, parent=parent, child_fact=claim[1], parent_fact=origin
            )
        )

    for child, (parent, origin) in sorted(declared.items()):
        if (
            parent is not None
            and not memberships.get((child, parent), (False, origin))[0]
        ):
            blockers.append(
                MigrationBlocker(
                    code="unpaired-parentage"
                    if (child, parent) not in memberships
                    else "conflicting-parentage",
                    path=origin.path,
                    line=origin.line,
                    story=child,
                )
            )

    parent_of = {edge.child: edge.parent for edge in paired}
    visited = set()
    for edge in paired:
        path = set()
        current = edge.child
        while current in parent_of and current not in visited and current not in path:
            path.add(current)
            current = parent_of[current]
        if current in path:
            origin = declared[current][1]
            blockers.append(
                MigrationBlocker(
                    code="cyclic-parentage",
                    path=origin.path,
                    line=origin.line,
                    story=current,
                )
            )
        visited.update(path)
    return tuple(paired)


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
    source_details = splits[0].provenance
    evidence = split.get("evidence")
    if (
        not any(e.event_type == "core.story.graduated" for e in events)
        and isinstance(source_details, dict)
        and source_details.get("route") == "manual-bootstrap"
        and source_details.get("runtime_transition") is False
        and isinstance(evidence, list)
        and evidence
        and all(_text(v) for v in evidence)
        and previous in ("story", "defect", "spike")
    ):
        # This explicit before/after observation is the only historical kind fact.
        original = (cast(StoryKind, previous),)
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


_PLAN_PATH = re.compile(r"^\.aitm/stories/[0-9]{3,}/([1-9][0-9]*)/plan/[^\r\n]+\.md$")


def _issuance_blocker(event: MappedLegacyEvent, code: str) -> MigrationBlocker:
    return _event_blocker(event, code).model_copy(
        update={"affected_operation": "issuance"}
    )


def _issuance_aliases(
    events: Iterable[MappedLegacyEvent],
    inventory: MigrationInventory,
    blockers: list[MigrationBlocker],
) -> tuple[MappedLegacyIssuanceAlias, ...]:
    claims: dict[str, MappedLegacyEvent] = {}
    candidates: dict[
        tuple[int, str], dict[tuple[int, str], MappedLegacyIssuanceAlias]
    ] = defaultdict(dict)
    blobs = {file.path: file.blob for file in inventory.files}
    for event in events:
        if event.event_type != "core.story.graduated" or event.story is None:
            continue
        alias = _text(
            event.data.get("idempotency_key", event.data.get("issuance_alias"))
        )
        if alias is not None:
            prior = claims.setdefault(alias, event)
            if prior.story != event.story:
                blockers.append(_issuance_blocker(event, "ambiguous-issuance-alias"))

        if event.data.get("source_kind") != "plan-entry":
            continue
        path = _text(event.data.get("from"))
        key = _text(event.data.get("plan_key"))
        owner = _PLAN_PATH.fullmatch(path) if path else None
        blob = blobs.get(path) if path else None
        if owner is None or blob is None or key is None or path is None:
            blockers.append(_issuance_blocker(event, "unresolved-plan-entry-source"))
            continue
        plan_story = int(owner[1])
        mapped = MappedLegacyIssuanceAlias(
            plan_story=plan_story,
            plan_key=key,
            story=event.story,
            source_path=path,
            source_blob=blob,
            origin=event.origin,
        )
        candidates[(plan_story, key)][(event.story, blob)] = mapped

    resolved = []
    for matches in candidates.values():
        if len(matches) == 1:
            resolved.append(next(iter(matches.values())))
            continue
        for match in matches.values():
            blockers.append(
                MigrationBlocker(
                    code="ambiguous-plan-entry-alias",
                    affected_operation="issuance",
                    path=match.origin.path,
                    line=match.origin.line,
                    story=match.story,
                )
            )
    return tuple(resolved)


# Evidence only. Pin planning 1ceffa1bd4215a40455e4c72bb43c75fa1520b32.
# (path, story, physical line, SHA-256 of raw line, SHA-256 of parsed envelope)
_REVIEWED_UPDATES = frozenset(
    (
        (
            ".aitm/stories/012/1238/events.jsonl",
            1238,
            3,
            "e9b092a7cde2bbf4e1bde62c737c8d262dadb39e44c3ddd80b3bb8a16560f4c5",
            "b2ae769b32c410c0b49ee80415bb5ee6f6d0d97fc4197baf979c2c30d3b27216",
        ),
        (
            ".aitm/stories/014/1402/events.jsonl",
            1402,
            16,
            "1412ddb09c516ce5ce0879c0bd3160e47c80ab0423010c7ced181640e1fea1f0",
            "b25702352583e91f960061b3fde66257ec0a598bcbe3563af281730794d2b56f",
        ),
        (
            ".aitm/stories/014/1438/events.jsonl",
            1438,
            3,
            "bc96637a573f18b52550bc1798125b9f1631f9e00cd1b4242eeb53cabc0c5f9d",
            "ad1d752be8f7f4108ef86ebc72eea01d7098e82f251771ef8e744afe3c629256",
        ),
        (
            ".aitm/stories/014/1439/events.jsonl",
            1439,
            3,
            "59b08ad5c0f997451a2da41f694b2f047e76800d46bfb5181b7e93071b7d22b3",
            "b2a01b55d7c2acc6491d22943fc033ba07f8b82cb8cb87123e6f0df8ed010edf",
        ),
        (
            ".aitm/stories/014/1440/events.jsonl",
            1440,
            3,
            "e558cd5891ecc7674e3ff3795ee23aec5aa82383798d12c37ae582051b55d75a",
            "8cc9b109c24af2fd89f2d9de5e4691a10a59246fb89e242d7a498dbf82ae45c7",
        ),
        (
            ".aitm/stories/014/1440/events.jsonl",
            1440,
            11,
            "8beb0ae606cb7e1d1f007987ddd8496f3d59cff63beb26f66791263d63cb7f72",
            "2e8d508c724b8ab490218bf3014a4925779cdfeaf102686a1592655ee7162794",
        ),
        (
            ".aitm/stories/014/1441/events.jsonl",
            1441,
            3,
            "625e3046cc06218092a0980de90be119ba496ffd5a080d31fd13a746c451321f",
            "e34b8bea9e4324281fbc1237c992a1e484429a5a44d706202f4dc9d2bfb34300",
        ),
        (
            ".aitm/stories/014/1441/events.jsonl",
            1441,
            8,
            "ba32f9ddcbac0e427343ea6628c970b3970d22d85e0186304007da90ff27c8c0",
            "68386477c889c7122496bcde9fd7bc2ff492f1a66948039b8f9f8a873a3e0380",
        ),
        (
            ".aitm/stories/014/1442/events.jsonl",
            1442,
            3,
            "d8e31077ffb684004d07d4af8ca99ddd04e0a0d70c0af15138a3ce2bccb70e5a",
            "6766d44f72675c995f39efacd770735e35bd8980fdb7aab04586a9461c00aae7",
        ),
        (
            ".aitm/stories/014/1442/events.jsonl",
            1442,
            8,
            "0dff68e683fa16fc8391ac23e9ad7dcbd4343e3301ef31792fb53a62f02aa851",
            "023049b6c907ec09bcd2d1ba4bafec8e060f882760023ab53628872b65be65ff",
        ),
    )
)


def _reviewed_update(record: LegacyRecord) -> bool:
    origin = record.origin
    if record.envelope.get("story") != record.file_story:
        return False
    # In-memory envelopes can change independently of their original raw digest.
    try:
        encoded = json.dumps(
            record.envelope,
            sort_keys=True,
            separators=(",", ":"),
            ensure_ascii=True,
            allow_nan=False,
        ).encode("utf-8")
    except (TypeError, ValueError, RecursionError):
        return False
    return (
        origin.path,
        record.file_story,
        origin.line,
        origin.raw_digest,
        sha256(encoded).hexdigest(),
    ) in _REVIEWED_UPDATES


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
        if event.event_type not in _RECORDED_CORE_TYPES and not (
            event.event_type == "core.story.updated" and _reviewed_update(record)
        ):
            opaque.append(event)
            if event.event_type.startswith("core."):
                blockers.append(
                    _event_blocker(event, "unsupported-required-legacy-event")
                )
            continue
        known.append(event)

    # The original order is meaningful even when a legacy record is backdated.
    known.sort(key=lambda event: (event.origin.path, event.origin.line))
    opaque.sort(key=lambda event: (event.origin.path, event.origin.line))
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
    parentage = _parentage(known, selected_headers, blockers)
    issuance_aliases = _issuance_aliases(known, inventory, blockers)
    return MappedRecords(
        stories=tuple(stories),
        events=tuple(known),
        dependencies=dependencies,
        parentage=parentage,
        issuance_aliases=issuance_aliases,
        opaque=tuple(opaque),
        blockers=tuple(blockers),
    )


def entry_reserved(mapped: MappedRecords, parent: int, key: str) -> bool:
    """Historic issue identities cannot be reissued as fresh plan entries."""
    for event in mapped.events:
        if (
            event.event_type != "core.story.graduated"
            or event.data.get("source_kind") != "plan-entry"
        ):
            continue
        observed = _text(event.data.get("plan_key"))
        if observed is not None and observed != key:
            continue
        path = _text(event.data.get("from"))
        owner = _PLAN_PATH.fullmatch(path) if path else None
        # Unknown ownership blocks the same key everywhere, never an inferred alias.
        if owner is None or int(owner[1]) == parent:
            return True
    return False

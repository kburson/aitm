"""Private native lifecycle export. Only the approved projection crosses the boundary."""

import json
import re
from datetime import UTC, datetime
from hashlib import sha256
from typing import Annotated, Literal, TypedDict

from pydantic import BaseModel, ConfigDict, Field

from aitm_core.index.build import _story
from aitm_core.models.lifecycle import Relationships
from aitm_core.models.operations import story_event_path
from aitm_core.store.objects import Repository

StoryId = Annotated[int, Field(gt=0, lt=2**53)]
Digest = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]
Oid = Annotated[str, Field(pattern=r"^[0-9a-f]{40}([0-9a-f]{24})?$")]
Coverage = Literal["complete", "partial", "restricted"]
Link = Annotated[str, Field(pattern=r"^https://[a-zA-Z0-9.-]+/[a-zA-Z0-9._~/-]+$")]


class Unavailable(ValueError):
    """No replacement snapshot may be used."""


class _Record(BaseModel):
    model_config = ConfigDict(
        extra="forbid", strict=True, frozen=True, revalidate_instances="always"
    )


class Permission(_Record):
    id: StoryId
    title: str = Field(min_length=1)
    link: Link | None = None
    required: bool = True
    incomplete: bool = False
    hints_unavailable: bool = False


class Profile(_Record):
    """Trusted scope. Only optional external records can have a scan gap."""

    key: str = Field(pattern=r"^[a-z][a-z0-9-]*-v[1-9][0-9]*$")
    stories: tuple[Permission, ...]
    restricted: bool = False
    include_state: bool = True
    include_blocking: bool = True

    def digest(self) -> str:
        raw = json.dumps(
            self.model_dump(mode="json"), sort_keys=True, separators=(",", ":")
        )
        return sha256(raw.encode()).hexdigest()


class Pin(_Record):
    repository: Digest
    commit: Oid
    tree: Oid
    profile_digest: Digest


class _OptionalFields(TypedDict, total=False):
    state: str | None
    blocking: tuple[StoryId, ...] | None


class Story(_Record):
    id: StoryId
    title: str
    link: Link | None
    parent: StoryId | None
    children: tuple[StoryId, ...]
    blocked_by: tuple[StoryId, ...]
    blockers_incomplete: bool
    incoming: Coverage
    outgoing: Coverage
    state: str | None = None
    blocking: tuple[StoryId, ...] | None = None


class DependencySnapshot(_Record):
    version: Literal["aitm.private-dependencies/v1"]
    pin: Pin
    cutoff: datetime
    lifecycle: Literal["core.native-events/v1"]
    profile_key: str
    stories: tuple[Story, ...]
    unresolved: tuple[StoryId, ...]

    def wire(self) -> str:
        """Distinguish an absent permission from an approved unknown state."""
        return self.model_dump_json(exclude_unset=True)


def repository_digest(identity: str) -> str:
    return sha256(identity.encode()).hexdigest()


def _require(ok: bool) -> None:
    if not ok:
        raise Unavailable("dependency export unavailable")


def _cutoff(raw: bytes) -> datetime:
    header = raw.split(b"\n\n", 1)[0]
    (stamp,) = re.findall(rb"^committer .* (-?[0-9]+) [+-][0-9]{4}$", header, re.M)
    return datetime.fromtimestamp(int(stamp), UTC)


def _filter(rel: Relationships, allowed: set[int], profile: Profile) -> Relationships:
    def admit(ids):
        if not profile.restricted:
            _require(set(ids) <= allowed)
        return tuple(sorted(i for i in ids if i in allowed))

    parents = () if rel.parent is None else admit((rel.parent,))
    return Relationships(
        parent=parents[0] if parents else None,
        children=admit(rel.children),
        blocked_by=admit(rel.blocked_by),
        blocking=admit(rel.blocking),
    )


def _containment(rows: dict[int, Relationships]) -> None:
    # Reciprocal containment on resolved endpoints only. Never synthesize a parent.
    claimed = set()
    done = set()
    for number, row in rows.items():
        if row.parent in rows:
            _require(number in rows[row.parent].children)
        for child in row.children:
            _require(child not in claimed)
            claimed.add(child)
            if child in rows:
                _require(rows[child].parent == number)
        path = set()
        cursor = number
        while cursor in rows and cursor not in done:
            _require(cursor not in path)
            path.add(cursor)
            parent = rows[cursor].parent
            if parent is None:
                break
            cursor = parent
        done.update(path)


def _admit(repo: Repository, pin: Pin, profile: Profile) -> DependencySnapshot:
    tip = repo.tip()
    _require(
        (repository_digest(tip.store), tip.revision, tip.tree, profile.digest())
        == (pin.repository, pin.commit, pin.tree, pin.profile_digest)
    )
    cutoff = _cutoff(repo.read_commit_object(pin.commit))
    grants = {item.id: item for item in profile.stories}
    _require(bool(grants) and len(grants) == len(profile.stories))
    allowed = set(grants)
    paths = {i: story_event_path(i) for i in sorted(grants)}
    if not profile.restricted:
        inventory = {
            p
            for p in repo.tree_path_names_under(pin.tree, ".aitm/stories")
            if p.endswith("/events.jsonl")
        }
        _require(inventory <= set(paths.values()))
    blobs = repo.read_blobs(pin.tree, tuple(paths.values()))
    rows = {}
    states = {}
    for i, path in paths.items():
        item = grants[i]
        _require(item.title.isprintable() and bool(item.title.strip()))
        _require(not (item.required and item.incomplete))
        raw = blobs[path]
        if raw is None:
            _require(not item.required)
            continue
        _require(repo.has_regular_blob(pin.tree, path))
        owner = f"story/{i}"
        row, _ = _story(owner, path, raw)
        if row is None or row.relationships is None:
            raise Unavailable("dependency export unavailable")
        _require(
            (row.kind, row.key, row.story_id, row.path) == ("story", owner, i, path)
        )
        rows[i] = _filter(row.relationships, allowed, profile)
        states[i] = row.state
    _containment(rows)
    unresolved = allowed - rows.keys()
    partial = bool(unresolved) or any(g.incomplete for g in grants.values())

    def coverage(gap: bool) -> Coverage:
        if profile.restricted:
            return "restricted"
        return "partial" if gap else "complete"

    stories = []
    for i, relations in rows.items():
        optional: _OptionalFields = {}
        if profile.include_state:
            optional["state"] = states[i]
        if profile.include_blocking:
            optional["blocking"] = (
                None if grants[i].hints_unavailable else relations.blocking
            )
        stories.append(
            Story(
                id=i,
                title=grants[i].title,
                link=grants[i].link,
                parent=relations.parent,
                children=relations.children,
                blocked_by=relations.blocked_by,
                blockers_incomplete=grants[i].incomplete,
                incoming=coverage(
                    grants[i].incomplete
                    or bool(unresolved.intersection(relations.blocked_by))
                ),
                outgoing=coverage(partial),
                **optional,
            )
        )
    result = DependencySnapshot(
        version="aitm.private-dependencies/v1",
        pin=pin,
        cutoff=cutoff,
        lifecycle="core.native-events/v1",
        profile_key=profile.key,
        stories=tuple(stories),
        unresolved=tuple(sorted(unresolved)),
    )
    _require(repo.tip() == tip)
    return result


def export_dependencies(
    repository: Repository, pin: Pin, profile: Profile
) -> DependencySnapshot:
    """Use a validated native store and an independently approved pin and scope."""
    try:
        return _admit(
            repository, Pin.model_validate(pin), Profile.model_validate(profile)
        )
    except Exception:
        # Adapter and validation exceptions can contain private paths or source bytes.
        pass
    raise Unavailable("dependency export unavailable")

"""Admit one private Core snapshot and project only the operator-approved scope."""

import json
import re
from hashlib import sha256
from importlib.metadata import version
from pathlib import Path
from tempfile import TemporaryDirectory

from aitm_core.cli.read import ReadEvidence
from aitm_core.context import ContextPacket, discuss
from aitm_core.index.build import IndexView
from aitm_core.index.query import Query, query
from aitm_core.index.schema import INDEX_VERSION, IndexRow
from aitm_core.models.common import LocalOutcome, StoreAnchor
from aitm_core.models.operations import story_event_path
from aitm_core.services import load_installation, refresh
from aitm_core.store.continuity import ContinuityStatus
from aitm_core.store.fetch import Freshness
from aitm_core.store.objects import Repository
from aitm_core.store.state_filesystem import STATE_FILESYSTEM
from aitm_core.store.validation import validate_history

STATES = frozenset(
    "backlog refine design ready-for-plan plan ready-for-dev dev test review done".split()
)
SCHEMAS = {
    ReadEvidence: "df66e29b7aff25451899883537dfe3616ccfed1cf3755ee226d0209f7f19e6d5",
    IndexRow: "4c900d164dd20a44f8a986ac83eb8352ab161d1272dc8963e39e2ff8dc75ac48",
}


def check_contract():
    if INDEX_VERSION != 1 or version("aitm-core") != "0.1.0":
        raise ValueError("unsupported Core version")
    for model, digest in SCHEMAS.items():
        raw = json.dumps(model.model_json_schema(), sort_keys=True).encode()
        if sha256(raw).hexdigest() != digest:
            raise ValueError("unsupported Core schema")


def approvals(values: list[str]) -> dict[int, str]:
    scope = {}
    for value in values:
        key, _, name = value.partition("=")
        if (
            not re.fullmatch(r"[1-9][0-9]{0,15}", key)
            or int(key) >= 2**53
            or int(key) in scope
            or not re.fullmatch(r"[\w ,()'&+–-]{1,120}", name)
            or not name.strip()
        ):
            raise ValueError(
                "expected a unique positive story ID and short display name"
            )
        scope[int(key)] = name
    return scope


def suggestion(packet: ContextPacket, story: int, commit: str, tree: str) -> str | None:
    if (packet.story, packet.commit, packet.tree) != (story, commit, tree):
        return None
    if (
        packet.suggested_invocation
        == f"codex 'Discuss AITM story {story} using the exported packet from planning tree {tree}.'"
    ):
        return packet.suggested_invocation
    return None


def project(
    record: ReadEvidence, commit: str, tree: str, scope: dict[int, str]
) -> dict:
    if (
        (record.commit, record.tree) != (commit, tree)
        or len(tree) != len(commit)
        or any(
            not re.fullmatch("[a-f0-9]{40}(?:[a-f0-9]{24})?", oid)
            for oid in (tree, commit)
        )
        or record.source not in {"tree", "index"}
    ):
        raise ValueError("inconsistent snapshot")
    code = Freshness(record.code_freshness)
    shared = ContinuityStatus(record.shared_freshness)
    rows = {}
    for row in record.rows:
        key = row.story_id
        if (
            not key
            or key < 1
            or key in rows
            or row.kind != "story"
            or row.key != f"story/{key}"
            or row.path != story_event_path(key)
        ):
            raise ValueError("bad story identity")
        rows[key] = row
    if scope.keys() - rows.keys():
        raise ValueError("approved story absent")
    links = {i: rows[i].relationships for i in scope}
    stories = []
    for i, title in sorted(scope.items()):
        row = rows[i]
        if row.state not in STATES:
            raise ValueError("unsupported workflow")
        rel = links[i]
        parent = rel.parent if rel else None
        held = rel is None
        if parent is not None and (
            parent == i or not links.get(parent) or i not in links[parent].children
        ):
            held = True
            parent = None
        dependencies = (
            sorted(
                {
                    d
                    for d in rel.blocked_by
                    if d != i and links.get(d) and i in links[d].blocking
                }
            )
            if rel
            else []
        )
        stories.append(
            dict(
                id=i,
                title=title,
                state=row.state,
                parent=parent,
                held=held,
                dependencies=dependencies,
                events=[],
                metrics={},
                evidence=[],
                discuss=None,
            )
        )
    return dict(
        version=1,
        mode="local",
        status="ready",
        commit=commit,
        tree=tree,
        freshness=f"Cached · {record.source} · code {code.value} · shared {shared.value}",
        stories=stories,
    )


def read(view: IndexView, views, scope: dict[int, str]) -> dict:
    pin = view.snapshot
    result = query(view, Query(stories_only=True))
    shared = views.shared
    record = ReadEvidence(
        commit=result.commit,
        tree=result.tree,
        source=result.source,
        rows=result.rows,
        code_freshness=views.code_freshness.value,
        shared_freshness=shared.status.value if shared else "unknown",
        shared_commit=shared.valid_tip if shared else None,
        matches_shared_tip=None,
    )
    data = project(record, pin.revision, pin.tree, scope)
    from .history import events

    blobs = view.repository.read_blobs(pin.tree, [story_event_path(i) for i in scope])
    for story in data["stories"]:
        i = story["id"]
        story["events"] = events(blobs[story_event_path(i)], i, story["state"])
        try:
            story["discuss"] = suggestion(discuss(i, view), i, pin.revision, pin.tree)
        except (ValueError, OSError):
            pass
    return data


def snapshot(
    repository: Path,
    anchor: Path | None,
    installation: Path | None,
    approved: list[str],
    metrics_pin: Path | None = None,
) -> dict:
    try:
        check_contract()
        scope = approvals(approved)
        if anchor is None:
            raise ValueError("missing anchor")
        store = StoreAnchor.model_validate_json(STATE_FILESYSTEM.read(anchor))
        repo = Repository(repository, store.planning_ref)
        views = refresh(load_installation(repo, store, installation), cached=True)
        commit = views.planning.observed_commit
        if (
            not commit
            or validate_history(store, commit, repository=repo).outcome
            != LocalOutcome.COMPLETED
        ):
            raise ValueError("unverified planning history")
        with TemporaryDirectory() as directory:
            view = IndexView(
                repo.read_tree(commit), repo, Path(directory) / "private.sqlite"
            )
            data = read(view, views, scope)
            if metrics_pin is not None:
                from .metrics_read import attach

                attach(data, metrics_pin)
            return data
    except Exception:
        # Core diagnostics can contain private paths, titles and identifiers.
        return dict(
            version=1,
            mode="local",
            status="unavailable",
            commit="",
            tree="",
            freshness="Unavailable",
            stories=[],
        )

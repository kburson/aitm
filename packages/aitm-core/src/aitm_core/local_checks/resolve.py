"""Resolve the installed reader's three verified roles against pinned v0 objects."""

import json
import re
from dataclasses import asdict, dataclass
from hashlib import sha256

from ruamel.yaml import YAML, YAMLError

from aitm_core.cli.read_repository import ReadRepository
from aitm_core.models.operations import story_event_path
from aitm_core.store.objects import GitCommandError, GitRuntimeProfile

from .inputs import Conflict, Issue, Observation, Unavailable


@dataclass(frozen=True)
class Difference:
    reason: str
    fingerprint: str


class ReviewRequired(Conflict):
    def __init__(self, differences: tuple[Difference, ...]):
        self.differences = differences
        super().__init__("review required", *differences)


def _digest(value):
    return sha256(
        json.dumps(value, sort_keys=True, allow_nan=False).encode()
    ).hexdigest()


@dataclass(frozen=True)
class Snapshot:
    project: str
    repository_id: int
    target: Issue
    parent: Issue
    dependent: Issue
    item: int
    fields: tuple[tuple[str, str | float], ...]
    files: tuple[tuple[str, str], ...]
    policy: str
    trunk: str
    candidate: str
    tree: str
    build: tuple[str, str, str]
    planning: str
    differences: tuple[Difference, ...]

    @property
    def fingerprint(self) -> str:
        pins = asdict(self)
        del pins["planning"]  # retain provenance without invalidating unrelated edits
        return _digest(pins)


def _check(ok, reason):
    if not ok:
        raise Conflict(reason)


def _blobs(repo, tree, paths):
    for path in paths:
        _check(repo.has_regular_blob(tree, path), "missing or nonregular record")
    blobs = repo.read_blobs(tree, paths)
    if any(not blobs[p] for p in paths):
        raise Unavailable("missing blob")
    return blobs


def _read(s, issues):
    profile = GitRuntimeProfile(
        environment={
            "GIT_OPTIONAL_LOCKS": "0",
            "GIT_NO_LAZY_FETCH": "1",
            "GIT_ALLOW_PROTOCOL": "",
        }
    )
    repo = ReadRepository(s.root, "refs/heads/planning", profile=profile)
    tree = repo.commit_tree_oid(s.planning)
    numbers = {i.number for i in issues}
    paths = set()
    for n in numbers:
        event = story_event_path(n)
        paths.update((event, event.removesuffix("events.jsonl") + "story.md"))
    found = []
    for path in repo.tree_path_names_under(tree, ".aitm/stories"):
        match = re.fullmatch(
            r".aitm/stories/[^/]+/([0-9]+)/(story\.md|events\.jsonl)", path, re.I
        )
        if match and int(match[1]) in numbers:
            found.append(path)
    _check(sorted(found) == sorted(paths), "missing or ambiguous story paths")
    files = _blobs(repo, tree, sorted(paths))
    policy = "aitm.user.toml"
    return files, sha256(_blobs(repo, s.tree, [policy])[policy]).hexdigest()


def _unique(pairs):
    result = dict(pairs)
    _check(len(result) == len(pairs), "duplicate event key")
    return result


def _record(issue, files, reasons, *, parent=False):
    n = issue.number
    path = story_event_path(n)
    raw = files[path.removesuffix("events.jsonl") + "story.md"].decode()
    header, body = raw.split("\n---\n", 1)
    _check(header.startswith("---\n"), "missing front matter")
    data = YAML(typ="safe").load(header[4:])
    _check(
        data["schema"] == "aitm.story/v0"
        and type(data["id"]) is int
        and data["id"] == n
        and data["issue"] == issue.url == f"https://github.com/kburson/aitm/issues/{n}"
        and data["title"] == issue.title
        and issue.state == "open",
        "story identity",
    )
    for key in ("children", "blocking", "blocked-by"):
        links = data[key]
        _check(
            isinstance(links, list)
            and all(type(i) is int and i > 0 and i != n for i in links)
            and len(set(links)) == len(links),
            "ambiguous graph",
        )
    _check(data["parent"] is None or type(data["parent"]) is int, "invalid parent")
    events = [
        json.loads(line, object_pairs_hook=_unique) for line in files[path].splitlines()
    ]
    for e in events:
        _check(
            type(e["v"]) is int and e["v"] == 0 and isinstance(e["data"], dict),
            "invalid event",
        )
    if parent and events[0]["type"] == "core.draft.created":
        draft = events.pop(0)
        _check(
            draft["story"] is None
            and draft["data"]["draft"]
            and draft["data"]["draft"] == events[0]["data"]["from"],
            "unrelated draft",
        )
        reasons.append(f"#{n} pre-graduation draft with null story")
    graduation = events[0]
    _check(
        graduation["type"] == "core.story.graduated"
        and graduation["data"]["issue"] == issue.url
        and type(graduation["data"].get("parent")) is type(data["parent"])
        and graduation["data"].get("parent") == data["parent"],
        "graduation",
    )
    for i, e in enumerate(events):
        _check(
            type(e["story"]) is int
            and e["story"] == n
            and (
                not i or e["type"] not in ("core.draft.created", "core.story.graduated")
            ),
            "event identity",
        )
    states = [e["data"] for e in events if e["type"] == "core.state.entered"]
    _check(
        states[-1]["state"] == data["state"] and data["state"] in ("backlog", "refine"),
        "planning state",
    )
    return data, body, states


def _scope(h, data, text, states, reasons):
    estimate = data["estimate"]
    fields = dict(
        status="Backlog",
        priority=data["priority"],
        size=estimate["size"],
        rank=data["rank"],
        estimate=estimate["agent-hours"],
    )
    _check(
        data["state"] == "backlog"
        and len(h.fields) == len(fields)
        and dict(h.fields) == fields
        and all(type(fields[k]) in (int, float) for k in ("rank", "estimate")),
        "board mismatch",
    )
    issue = h.target
    prefix = f"\n# {issue.title}\n\n"
    _check(text.startswith(prefix) and text.endswith("\n"), "scope framing")
    body = text[len(prefix) : -1]
    marker = "## Acceptance\n"
    acceptance = body.partition(marker)[2]
    _check(
        body.count(marker) == 1
        and acceptance.strip()
        and sha256(acceptance.encode()).hexdigest() == issue.acceptance_digest,
        "acceptance mismatch",
    )
    current = data["rank"]
    label = f" · Rank {current} · "
    intro = body.partition("\n")[0]
    if " · Rank " in intro:
        _check(intro.count(" · Rank ") == 1 and label in intro, "planning rank")
    if sha256(body.encode()).hexdigest() != issue.body_digest:
        old = states[0]["rank"]
        _check(
            type(old) in (int, float)
            and old != current
            and label in intro
            and sha256(body.replace(label, f" · Rank {old} · ", 1).encode()).hexdigest()
            == issue.body_digest,
            "scope mismatch",
        )
        reasons.append(
            f"#{issue.number} hosted rank {old} vs planning and board {current}"
        )


def _resolve(o, acknowledgements):
    s, h = o.selection, o.hosted
    issues = h.parent, h.target, h.dependent
    _check(
        (s.repository_id, s.trunk, s.planning) == (h.repository_id, h.trunk, h.planning)
        and len({i.identity for i in issues}) == len({i.number for i in issues}) == 3,
        "observation coordinates",
    )
    files, policy = _read(s, issues)
    pins = tuple((p, sha256(b).hexdigest()) for p, b in sorted(files.items()))
    reasons = []
    parent, _, _ = _record(h.parent, files, reasons, parent=True)
    target, text, states = _record(h.target, files, reasons)
    dependent, _, _ = _record(h.dependent, files, reasons)
    p, t, d = (i.number for i in issues)
    _check(
        parent["parent"] is None
        and target["parent"] == dependent["parent"] == p
        and {t, d} <= set(parent["children"])
        and not target["children"]
        and not {p, t}.intersection(dependent["children"]),
        "parent membership",
    )
    _check(
        dependent["blocked-by"] == [t]
        and not target["blocked-by"]
        and not {p, t}.intersection(dependent["blocking"])
        and not {t, d}.intersection(parent["blocking"] + parent["blocked-by"]),
        "dependency direction",
    )
    _check(
        target["blocking"] == [d],
        f"{t} blocks {d}, reverse hint missing or inconsistent",
    )
    _scope(h, target, text, states, reasons)
    # Review follows the exact records, independently of the machine and checkout.
    records = (
        s.project,
        h.repository_id,
        [asdict(i) for i in issues],
        h.item,
        h.fields,
        pins,
    )
    differences = tuple(Difference(r, _digest((r, records))) for r in reasons)
    if len(acknowledgements) != len(differences) or set(acknowledgements) != set(
        differences
    ):
        if differences:
            raise ReviewRequired(differences)
        raise Conflict("unexpected acknowledgement")
    b = s.build
    return Snapshot(
        s.project,
        s.repository_id,
        h.target,
        h.parent,
        h.dependent,
        h.item,
        h.fields,
        pins,
        policy,
        s.trunk,
        s.candidate,
        s.tree,
        (b.manifest_digest, b.python_digest, b.launcher_digest),
        s.planning,
        differences,
    )


def resolve(
    observation: Observation, acknowledgements: tuple[Difference, ...] = ()
) -> Snapshot:
    """Consume only a verified observation. No ref refresh, allocation or writes."""
    try:
        return _resolve(observation, acknowledgements)
    except Conflict:
        raise
    except (GitCommandError, OSError):
        raise Unavailable("cannot read pinned objects") from None
    except (
        ValueError,
        KeyError,
        TypeError,
        IndexError,
        AttributeError,
        YAMLError,
        OverflowError,
        RecursionError,
    ):
        raise Conflict("malformed planning record") from None

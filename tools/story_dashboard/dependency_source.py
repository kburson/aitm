"""Admit a pinned planning snapshot before dependency projection."""

import hashlib
import re
from collections import defaultdict
from dataclasses import dataclass, field, replace
from datetime import datetime
from pathlib import Path

from . import evidence as ev

PRIVATE = "private-local-v1"
_LOCAL = b"private-local-v1: all local stories, no attachment, no links"
_PROFILES = ".aitm/visibility/dependency-map-profiles"
_LIFECYCLE_GAPS = {
    "invalid-state",
    "missing-journal",
    "invalid-journal",
    "invalid-event",
    "future-event",
    "unbound-draft-event",
}
_REQUIRED = {"id", "title", "parent", "children", "blocked-by"}
_FIELDS = _REQUIRED | {"state", "blocking"}
_KEY = re.compile(r"[a-z][a-z0-9-]{0,80}-v[1-9][0-9]*")


@dataclass(frozen=True)
class TrustedApproval:
    """Supplied by the owning project outside the profile, never by CLI input."""

    repo: Path
    commit: str
    reference: str
    digest: str


@dataclass(frozen=True)
class Profile:
    commit: str
    key: str
    digest: str
    destination: str | None
    fields: frozenset[str]
    titles: tuple[tuple[int, str], ...] = ()
    links: tuple[tuple[int, str], ...] = ()
    _approval: TrustedApproval | None = field(default=None, repr=False)

    @property
    def attachment(self):
        return self.destination is not None


@dataclass(frozen=True)
class Record:
    id: int
    title: str
    state: str | None
    state_source: str | None
    blocked_by: tuple[int, ...] | None
    blocking: tuple[int, ...] | None
    link: str | None


@dataclass(frozen=True)
class AdmittedSnapshot:
    """None means unavailable. A damaged list retains known IDs with an invalid gap.

    child_claims maps child to claiming parents. An explicit parent-set (including
    removal) in own_parents overrides stale claims. Use parents for membership.
    A restricted direction makes no assertion about the excluded universe.
    """

    commit: str
    cutoff: datetime
    profile: Profile
    records: dict[int, Record]
    parents: dict[int, int]
    own_parents: dict[int, tuple[int | None, bool]]
    child_claims: dict[int, tuple[int, ...]]
    gaps: dict[int, tuple[str, ...]]
    incoming: dict[int, str]
    outgoing: dict[int, str]


def _reader(repo, commit):
    ev._check(ev._pattern(commit, ev.SHA1), "expected a full lowercase commit")
    git = ev._Git(repo)
    ev._check(
        git.run("rev-parse", "--show-prefix") == b"\n", "expected repository root"
    )
    return git, ev._commit_time(git, commit)


def _strings(values, *, links=False):
    ev._check(isinstance(values, dict), "expected story map")
    result = {}
    for key, value in values.items():
        ev._check(
            re.fullmatch(r"[1-9][0-9]{0,11}", key)
            and isinstance(value, str)
            and value.strip()
            and value.isprintable(),
            "invalid approved story",
        )
        if links:
            ev._check(
                re.fullmatch(r"https://[a-zA-Z0-9.-]+/[a-zA-Z0-9._~/-]+", value),
                "invalid link",
            )
        result[int(key)] = value
    return tuple(sorted(result.items()))


def _profile(git, commit, key, destination, approval):
    if key == PRIVATE:
        ev._check(destination is None and approval is None, "private only")
        return Profile(
            commit, key, hashlib.sha256(_LOCAL).hexdigest(), None, frozenset(_FIELDS)
        )
    ev._check(
        ev._pattern(key, _KEY)
        and isinstance(destination, str)
        and destination.strip()
        and destination.isprintable()
        and isinstance(approval, TrustedApproval)
        and approval.repo == git.repo
        and approval.commit == commit
        and ev._pattern(approval.reference, ev.TOKEN),
        "unapproved destination",
    )
    raw = git.read(git.tree(commit, _PROFILES)[f"{_PROFILES}/{key}.json"])
    digest = hashlib.sha256(raw).hexdigest()
    ev._check(approval.digest == digest, "unapproved bytes")
    data = ev._json(raw)
    ev._fields(
        data,
        (
            "key",
            "destination",
            "approval",
            "source_pin_visible",
            "titles",
            "fields",
            "links",
        ),
    )
    fields = data["fields"]
    ev._check(
        data["key"] == key
        and data["destination"] == destination
        and data["source_pin_visible"] is True
        and data["approval"] == approval.reference
        and isinstance(fields, list)
        and all(isinstance(f, str) for f in fields)
        and _REQUIRED <= set(fields) <= _FIELDS
        and len(fields) == len(set(fields)),
        "invalid approval scope",
    )
    titles = _strings(data["titles"])
    links = _strings(data["links"], links=True)
    ev._check(titles and dict(links).keys() <= dict(titles).keys(), "invalid scope")
    return Profile(
        commit, key, digest, destination, frozenset(fields), titles, links, approval
    )


def load_dependency_profile(
    repo: Path,
    commit: str,
    key: str,
    destination: str | None,
    *,
    approval: TrustedApproval | None = None,
) -> Profile:
    """Without an independent project binding only private-local-v1 is available."""
    git, _ = _reader(repo, commit)
    try:
        return _profile(git, commit, key, destination, approval)
    except (KeyError, ValueError, RecursionError):
        raise ValueError("dependency profile unavailable or unauthorized") from None


def _locations(blobs, allowed, gaps):
    candidates = defaultdict(list)
    journals = set()
    for path in blobs:
        match = ev.ROOT.fullmatch(path)
        if not match:
            continue
        story = int(match[2])
        if allowed is not None and story not in allowed:
            continue
        if match[3] == "story.md":
            candidates[story].append(path)
        elif match[3] == "events.jsonl":
            journals.add(story)
    for story in (journals | set(allowed or ())) - candidates.keys():
        gaps.append(ev.Gap(story, "missing-story", ""))
    locations = {}
    for story, paths in candidates.items():
        if len(paths) == 1:
            locations[story] = paths[0]
        else:
            gaps.append(ev.Gap(story, "conflicting-id", ""))
    return locations


def _references(header, key, allowed, gaps):
    try:
        values = ev._header_value(header, key)
    except (ValueError, RecursionError):
        values = None
    if not isinstance(values, list):
        gaps.add("invalid-" + key)
        return None
    admitted = {
        v for v in values if ev._number(v) and (allowed is None or v in allowed)
    }
    if not all(ev._number(value) for value in values):
        gaps.add("invalid-" + key)
        if not admitted:
            return None
    return tuple(sorted(admitted))


def read_dependency_snapshot(
    repo: Path, commit: str, profile: Profile
) -> AdmittedSnapshot:
    git, cutoff = _reader(repo, commit)
    try:
        bound = _profile(
            git, commit, profile.key, profile.destination, profile._approval
        )
        ev._check(bound == profile, "profile changed")
    except (KeyError, ValueError, RecursionError):
        raise ValueError("dependency profile unavailable or unauthorized") from None
    titles, links = dict(profile.titles), dict(profile.links)
    allowed = titles.keys() if profile.attachment else None
    blobs = git.tree(commit)
    gaps, headers = [], {}
    locations = _locations(blobs, allowed, gaps)
    stories, _, _, own, claims = ev._facts(
        git,
        blobs,
        cutoff,
        gaps,
        locations=locations,
        dependency_headers=headers,
        include_reverse="blocking" in profile.fields,
    )
    if allowed is not None:
        own = {
            child: (parent if parent in allowed else None, explicit)
            for child, (parent, explicit) in own.items()
        }
        claims = defaultdict(
            set, {child: ids for child, ids in claims.items() if child in allowed}
        )
    raw_claims = {child: tuple(sorted(ids)) for child, ids in sorted(claims.items())}
    parents, _ = ev._graph(stories, own, claims, gaps)
    codes = defaultdict(set)
    for gap in gaps:
        if gap.code != "invalid-estimate" and (
            "state" in profile.fields or gap.code not in _LIFECYCLE_GAPS
        ):
            codes[gap.story].add(gap.code)
    records = {}
    for number, story in stories.items():
        header = headers.get(number, {})
        blockers = _references(header, "blocked-by", allowed, codes[number])
        reverse = (
            _references(header, "blocking", allowed, codes[number])
            if "blocking" in profile.fields
            else None
        )
        state = story.state if "state" in profile.fields else None
        source = story.state_source if state else None
        title = story.title if header else "Unknown"
        if profile.attachment:
            title = titles[number]
            if source:
                source = "header" if source == story.path else "journal"
        records[number] = Record(
            number,
            title,
            state,
            source,
            blockers,
            reverse,
            links.get(number),
        )
    referenced = set(raw_claims) | {p for p, _ in own.values() if p is not None}
    for record in records.values():
        referenced.update(record.blocked_by or ())
    for missing in referenced - records.keys():
        if not codes[missing]:
            codes[missing].add("missing-story")
    diagnostics = {i: tuple(sorted(v)) for i, v in sorted(codes.items()) if v}
    baseline = "restricted" if profile.attachment else "complete"
    incomplete = any(
        i not in records or "invalid-blocked-by" in reasons
        for i, reasons in diagnostics.items()
    )
    incoming = {}
    for number, record in records.items():
        unresolved = any(
            p not in headers or "invalid-blocked-by" in diagnostics.get(p, ())
            for p in record.blocked_by or ()
        )
        incoming[number] = (
            "partial"
            if unresolved or "invalid-blocked-by" in codes[number]
            else baseline
        )
    outgoing = dict.fromkeys(records, "partial" if incomplete else baseline)
    return AdmittedSnapshot(
        commit,
        cutoff,
        replace(profile, _approval=None),  # Keep local verification details private.
        records,
        parents,
        own,
        raw_claims,
        diagnostics,
        incoming,
        outgoing,
    )

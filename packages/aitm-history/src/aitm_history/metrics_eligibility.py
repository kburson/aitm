"""Frozen effort selection v1 for #523. This module never assigns a train/test split.

Supply Population from an independently authenticated inventory, never from the
candidate rows. Its estimate digests attest original recording authorities and
its report digests attest the latest verified Close projections at cutoff
(including receipt lineage, attribution proofs and the effective membership).
All times and effort are integer ms and agent-ms respectively. Paths are
root through story inclusive. Contributor, source and shared window pseudonyms
must be stable across the entire inventory. Pass only one evidence snapshot.

Persist the returned selection digest independently. Before evaluation require
an exact digest match on replay, use only selected IDs and never split a group.
A correction, even to an excluded row, requires a new selection and split.
"""

from collections import Counter
from datetime import datetime
from typing import Annotated, Literal

from pydantic import ConfigDict, Field, NonNegativeInt, PositiveInt, field_validator

from . import archive
from .schema import Coverage, Hash, Strict

Ref = Annotated[str, Field(pattern=r"^[a-zA-Z0-9_-]{1,96}$")]
Domain = Literal["synthetic", "production", "historical"]


class Frozen(Strict):
    model_config = ConfigDict(frozen=True, revalidate_instances="always")

    @property
    def digest(self):
        return archive.pin(self.model_dump(mode="json"))


class Scope(Frozen):
    project: Ref
    tree: Hash
    path: Annotated[tuple[PositiveInt, ...], Field(min_length=1)]
    attempt: Ref
    cycles: Hash
    view: Literal["direct", "inclusive", "descendant", "shared"]


class Observation(Frozen):
    sample: Ref
    scope: Scope
    population: Domain
    basis: Ref
    unit: Ref
    value: NonNegativeInt


class Estimate(Observation):
    recorded: NonNegativeInt
    origin: Literal["original", "historical", "imputed"]


class Report(Observation):
    pickup: NonNegativeInt
    closed: NonNegativeInt
    cutoff: NonNegativeInt
    version: Hash
    receipt: Hash
    lineage: Literal["final", "cancelled", "superseded", "pending"]
    coverage: Coverage
    ordered: bool
    allocation: Literal["direct", "shared", "verified", "unknown"]
    actors: tuple[Ref, ...]
    contributions: tuple[Ref, ...]
    window: Ref


class Population(Frozen):
    project: Ref
    population: Literal["synthetic", "production"]
    cutoff: NonNegativeInt
    version: Hash
    members: Annotated[
        tuple[tuple[Ref, Hash | None, Hash | None], ...], Field(min_length=1)
    ]

    @field_validator("members")
    @classmethod
    def canonical(cls, members):
        return tuple(sorted(members, key=lambda member: member[0]))


class Selection(Frozen):
    contract: Literal["aitm.history.selection/v1"] = "aitm.history.selection/v1"
    population: Domain
    cutoff: NonNegativeInt
    membership: Hash
    evidence: Hash
    groups: tuple[tuple[Ref, ...], ...]
    selected: tuple[Ref, ...]
    exclusions: tuple[tuple[Ref, tuple[Ref, ...]], ...]

    def replay(self, trusted_digest: str) -> tuple[str, ...]:
        """Call on a freshly recomputed selection with the original evaluation pin."""
        if self.digest != trusted_digest:
            raise ValueError("selection changed")
        return self.selected


def _index(rows, model, expected):
    indexed = {}
    for raw in rows:
        row = model.model_validate(raw)
        if row.sample in indexed or row.sample not in expected:
            raise ValueError("duplicate or unexpected candidate")
        indexed[row.sample] = row
    return indexed


def _reasons(e, r, pin, expected):
    if e is None:
        yield "missing-estimate"
    elif e.digest != expected[0]:
        yield "unverified-estimate"
    if r is None:
        yield "missing-report"
    elif r.digest != expected[1]:
        yield "unverified-close"
    if e is None or r is None:
        return
    if e.origin != "original":
        yield e.origin
    if e.recorded >= r.pickup:
        yield "late-estimate"
    if not r.ordered or not r.pickup <= r.closed <= pin.cutoff:
        yield "chronology"
    if r.cutoff != pin.cutoff:
        yield "cutoff"
    if r.version != pin.version:
        yield "version"
    if (
        e.scope != r.scope
        or r.scope.project != pin.project
        or len(set(r.scope.path)) != len(r.scope.path)
    ):
        yield "scope"
    if not e.population == r.population == pin.population:
        yield "population"
    if not e.basis == r.basis == "effort":
        yield "basis"
    if not e.unit == r.unit == "agent_ms":
        yield "unit"
    if r.lineage != "final":
        yield r.lineage
    if r.coverage != "complete":
        yield r.coverage
    if r.allocation not in ("direct", "verified"):
        yield r.allocation
    if (
        not r.actors
        or not r.contributions
        or len(set(r.contributions)) != len(r.contributions)
    ):
        yield "attribution"


def _groups(members, estimates, reports):
    """Connected components, including relations through excluded rows."""
    components = {key: {key} for key in members}
    seen = {}
    for row in (*estimates.values(), *reports.values()):
        links = [("story", story) for story in row.scope.path]
        if isinstance(row, Report):
            links.extend(("actor", actor) for actor in row.actors)
            links.extend(("source", source) for source in row.contributions)
            links.append(("receipt", row.receipt))
            links.append(("window", row.window))
        for link in links:
            other = seen.setdefault(link, row.sample)
            a, b = components[row.sample], components[other]
            if a is not b:
                if len(a) < len(b):
                    a, b = b, a
                a.update(b)
                for key in b:
                    components[key] = a
    unique = {id(group): group for group in components.values()}
    return tuple(sorted(tuple(sorted(group)) for group in unique.values()))


def select(estimates, reports, cutoff, population_pin):
    """Hold malformed inventories. Explain missing and incompatible pairs by ID."""
    pin = Population.model_validate(population_pin)
    members = {key: (e, r) for key, e, r in pin.members}
    if (
        type(cutoff) is not int
        or cutoff != pin.cutoff
        or len(members) != len(pin.members)
    ):
        raise ValueError("ambiguous population or cutoff")
    es = _index(estimates, Estimate, members)
    rs = _index(reports, Report, members)
    excluded = {}
    windows = Counter(r.window for r in rs.values())
    for key, expected in members.items():
        r = rs.get(key)
        reasons = set(_reasons(es.get(key), r, pin, expected))
        if r and windows[r.window] > 1 and r.allocation != "verified":
            reasons.add("shared-window")
        if reasons:
            excluded[key] = tuple(sorted(reasons))

    selected = []
    sources = set()
    receipts = set()
    stories = set()
    ancestors = set()
    for key in sorted(
        members.keys() - excluded.keys(), key=lambda k: (len(rs[k].scope.path), k)
    ):
        r = rs[key]
        path = r.scope.path
        if path[-1] in ancestors or stories.intersection(path):
            excluded[key] = ("ancestry",)
        elif r.receipt in receipts:
            excluded[key] = ("receipt",)
        elif sources.intersection(r.contributions):
            excluded[key] = ("contribution",)
        else:
            selected.append(key)
            receipts.add(r.receipt)
            stories.add(path[-1])
            ancestors.update(path)
            sources.update(r.contributions)

    return Selection(
        population=pin.population,
        cutoff=cutoff,
        membership=pin.digest,
        evidence=archive.pin(
            [{key: row.digest for key, row in rows.items()} for rows in (es, rs)]
        ),
        groups=_groups(members, es, rs),
        selected=tuple(sorted(selected)),
        exclusions=tuple(sorted(excluded.items())),
    )


def historical(root, bundle, capture_pin, manifest_pin):
    """Replay the restricted v1 source. Its schema cannot prove a final pair."""
    summary = archive.replay(root, bundle, capture_pin, manifest_pin)
    records = archive.read(root, manifest_pin)
    if not records or summary["counts"]["eligible"]:
        raise ValueError("missing or incompatible historical evidence")
    exclusions = tuple(
        sorted(
            (archive.pin(row), tuple(sorted({"historical", *row["reasons"]})))
            for row in records
        )
    )
    return Selection(
        population="historical",
        cutoff=int(datetime.fromisoformat(summary["cutoff"]).timestamp()) * 1000,
        membership=manifest_pin,
        evidence=summary["records"],
        groups=(),
        selected=(),
        exclusions=exclusions,
    )

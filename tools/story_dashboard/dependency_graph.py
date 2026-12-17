"""Project the admitted, direct-child scope of one epic."""

from collections import defaultdict, deque
from dataclasses import asdict, dataclass
from datetime import datetime
from graphlib import CycleError, TopologicalSorter

from .dependency_source import AdmittedSnapshot

Edge = tuple[int, int]
_ANCESTRY = {
    "invalid-ancestry",
    "ancestry-missing",
    "ancestry-cycle",
    "ancestry-conflict",
}


class DependencyCycle(ValueError):
    def __init__(self, participants):
        super().__init__("dependency cycle")
        self.participants = tuple(sorted(participants))


@dataclass(frozen=True)
class Node:
    id: int
    title: str
    state: str
    link: str | None


@dataclass(frozen=True)
class Coverage:
    id: int
    incoming: str
    outgoing: str


@dataclass(frozen=True)
class DependencyMap:
    commit: str
    cutoff: datetime
    profile_key: str
    profile_digest: str
    destination: str | None
    epic_id: int
    children: tuple[int, ...]
    nodes: tuple[Node, ...]
    declared: tuple[Edge, ...]
    displayed: tuple[Edge, ...]
    boundary: dict[Edge, int | None]
    gates: tuple[Edge, ...]
    omitted: dict[Edge, tuple[int, ...]]
    coverage: tuple[Coverage, ...]
    missing_reverse: tuple[Edge, ...]
    extra_reverse: tuple[Edge, ...]
    unreadable_reverse: tuple[int, ...]

    def as_dict(self):
        """Shared graph contract. Source pin and profile metadata are adapter-specific."""
        return {
            "epic_id": self.epic_id,
            "children": list(self.children),
            "nodes": [asdict(n) for n in self.nodes],
            "declared": [list(e) for e in self.declared],
            "displayed": [list(e) for e in self.displayed],
            "boundary": [
                {"edge": list(e), "containing_child": owner}
                for e, owner in self.boundary.items()
            ],
            "gates": [list(e) for e in self.gates],
            "omitted": [
                {"edge": list(e), "path": list(path)}
                for e, path in self.omitted.items()
            ],
            "coverage": [asdict(c) for c in self.coverage],
            "missing_reverse": [list(e) for e in self.missing_reverse],
            "extra_reverse": [list(e) for e in self.extra_reverse],
            "unreadable_reverse": list(self.unreadable_reverse),
        }


def _children(snapshot, epic):
    children = {i for i, p in snapshot.parents.items() if p == epic}
    expected = {
        i
        for i, claims in snapshot.child_claims.items()
        if epic in claims and not snapshot.own_parents.get(i, (None, False))[1]
    }
    expected.update(i for i, (p, _) in snapshot.own_parents.items() if p == epic)
    required = children | expected | {epic}
    if (
        type(epic) is not int
        or not required <= snapshot.records.keys()
        or any("ineligible-header" in snapshot.gaps.get(i, ()) for i in required)
    ):
        raise ValueError("required story unavailable")
    if not expected <= children or any(
        _ANCESTRY.intersection(snapshot.gaps.get(i, ())) for i in required
    ):
        raise ValueError("invalid containment")
    if any(
        snapshot.records[i].blocked_by is None
        or "invalid-blocked-by" in snapshot.gaps.get(i, ())
        for i in required
    ):
        raise ValueError("invalid blockers")
    return children


def _external(snapshot, endpoint, children):
    """Return the containing child and whether the classification is uncertain."""
    while endpoint not in children:
        if endpoint not in snapshot.records or _ANCESTRY.intersection(
            snapshot.gaps.get(endpoint, ())
        ):
            return None, True
        if endpoint not in snapshot.parents:
            return None, False
        endpoint = snapshot.parents[endpoint]
    return endpoint, False


def _paths(graph, start):
    """BFS with numerically sorted neighbors visits shortest paths in tie order."""
    previous = {start: None}
    queue = deque([start])
    while queue:
        node = queue.popleft()
        for target in graph.get(node, ()):
            if target not in previous:
                previous[target] = node
                queue.append(target)
    return previous


def _validate(edges):
    graph = defaultdict(list)
    sorter = TopologicalSorter()
    for a, b in edges:
        graph[a].append(b)
        sorter.add(b, a)
    try:
        return tuple(sorter.static_order())
    except CycleError:
        # A vertex participates exactly when it can reach one of its predecessors.
        predecessors = defaultdict(set)
        for a, b in edges:
            predecessors[b].add(a)
        raise DependencyCycle(
            i for i in graph if predecessors[i].intersection(_paths(graph, i))
        ) from None


def _reduce(edges, order):
    outgoing = defaultdict(list)
    for a, b in edges:
        outgoing[a].append(b)
    reachable = defaultdict(set)
    final = defaultdict(list)
    removed = defaultdict(list)
    for a in reversed(order):
        for b in outgoing[a]:
            reachable[a].update(reachable[b])
        for b in outgoing[a]:
            (removed if b in reachable[a] else final)[a].append(b)
        reachable[a].update(outgoing[a])

    omitted = {}
    for a in sorted(removed):
        previous = _paths(final, a)
        for b in removed[a]:
            path = [b]
            while path[-1] != a:
                path.append(previous[path[-1]])
            omitted[a, b] = tuple(reversed(path))
    return tuple(e for e in edges if e not in omitted), omitted


def _reverse(snapshot, scope, ids, declared):
    if "blocking" not in snapshot.profile.fields:
        return (), (), ()
    unreadable = {
        i
        for i in ids & snapshot.records.keys()
        if snapshot.records[i].blocking is None
        or "invalid-blocking" in snapshot.gaps.get(i, ())
    }
    reverse = {
        (a, b)
        for a, record in snapshot.records.items()
        for b in record.blocking or ()
        if a in scope or b in scope
    }
    missing = tuple(
        (a, b)
        for a, b in declared
        if a in snapshot.records and a not in unreadable and (a, b) not in reverse
    )
    extra = tuple(
        sorted(
            (a, b)
            for a, b in reverse.difference(declared)
            if b in snapshot.records
            and snapshot.records[b].blocked_by is not None
            and "invalid-blocked-by" not in snapshot.gaps.get(b, ())
        )
    )
    return missing, extra, tuple(sorted(unreadable))


def project_dependencies(snapshot: AdmittedSnapshot, epic_id: int) -> DependencyMap:
    """Validate all incident declarations before reducing only child-to-child edges."""
    children = _children(snapshot, epic_id)
    scope = children | {epic_id}
    declared = tuple(
        sorted(
            (a, b)
            for b, record in snapshot.records.items()
            for a in record.blocked_by or ()
            if a in scope or b in scope
        )
    )
    order = _validate(declared)
    incoming, outgoing = snapshot.incoming.copy(), snapshot.outgoing.copy()
    internal, gates, boundary = [], [], {}
    for a, b in declared:
        if epic_id in (a, b):
            gates.append((a, b))
        elif a in children and b in children:
            internal.append((a, b))
        else:
            endpoint = b if a in children else a
            owner, uncertain = _external(snapshot, endpoint, children)
            boundary[a, b] = owner
            if uncertain:
                if a in children:
                    outgoing[a] = "partial"
                else:
                    incoming[b] = "partial"
    displayed, omitted = _reduce(internal, order)
    ids = scope.union(order)
    missing, extra, unreadable = _reverse(snapshot, scope, ids, declared)
    nodes = []
    for i in sorted(ids):
        record = snapshot.records.get(i)
        nodes.append(
            Node(i, record.title, record.state or "Unknown", record.link)
            if record
            else Node(i, "Unknown", "Unknown", None)
        )
    profile = snapshot.profile
    return DependencyMap(
        snapshot.commit,
        snapshot.cutoff,
        profile.key,
        profile.digest,
        profile.destination,
        epic_id,
        tuple(sorted(children)),
        tuple(nodes),
        declared,
        displayed,
        boundary,
        tuple(gates),
        omitted,
        tuple(Coverage(i, incoming[i], outgoing[i]) for i in sorted(scope)),
        missing,
        extra,
        unreadable,
    )

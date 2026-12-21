import type { DependencySnapshot, Pin } from './core.generated.js';
export type Packet = { pin: Pin; key: string; snapshot: DependencySnapshot };
export type Edge = [number, number];
const num = (a: number, b: number) => a - b;
const order = ([a, b]: Edge, [c, d]: Edge) => a - c || b - d;
function requireField(ok: unknown): asserts ok {
  if (!ok) throw Error('Map unavailable');
}
const id = (n: number) => Number.isSafeInteger(n) && n > 0;
const ids = (ns: number[]) => Array.isArray(ns) && ns.every(id) && new Set(ns).size === ns.length;
const digest = (s: string) => /^[a-f0-9]{64}$/.test(s);
const oid = (s: string) => digest(s) || /^[a-f0-9]{40}$/.test(s);

// The private server obtains pin and key independently of the exported wire.
export function admit({ pin, key, snapshot: s }: Packet) {
  requireField(
    s.version === 'aitm.private-dependencies/v1' &&
      s.lifecycle === 'core.native-events/v1' &&
      s.profile_key === key &&
      /^[a-z][a-z0-9-]*-v[1-9]\d*$/.test(key) &&
      s.cutoff.endsWith('Z') &&
      Number.isFinite(Date.parse(s.cutoff)) &&
      digest(pin.repository) &&
      digest(pin.profile_digest) &&
      oid(pin.commit) &&
      oid(pin.tree) &&
      pin.repository === s.pin.repository &&
      pin.profile_digest === s.pin.profile_digest &&
      pin.commit === s.pin.commit &&
      pin.tree === s.pin.tree,
  );
  const rows = new Map(s.stories.map((r) => [r.id, r]));
  const allowed = [...rows.keys(), ...s.unresolved];
  requireField(rows.size === s.stories.length && ids(allowed) && ids(s.unresolved));
  for (const r of rows.values()) {
    requireField(
      typeof r.title === 'string' &&
        r.title.trim() &&
        (r.state == null || typeof r.state === 'string') &&
        (r.link === null || /^https:\/\/[a-zA-Z0-9.-]+\/[a-zA-Z0-9._~/-]+$/.test(r.link)) &&
        typeof r.blockers_incomplete === 'boolean' &&
        [r.incoming, r.outgoing].every((v) => ['complete', 'partial', 'restricted'].includes(v)) &&
        [r.children, r.blocked_by, r.blocking ?? []].every(
          (ns) => ids(ns) && ns.every((n) => allowed.includes(n)),
        ) &&
        (r.parent === null || allowed.includes(r.parent)) &&
        r.children.every((c) => !rows.has(c) || rows.get(c)?.parent === r.id),
    );
    const seen = new Set<number>();
    let cursor: typeof r | undefined = r;
    while (cursor && cursor.parent !== null) {
      requireField(!seen.has(cursor.id));
      seen.add(cursor.id);
      const parent = rows.get(cursor.parent);
      requireField(!parent || parent.children.includes(cursor.id));
      cursor = parent;
    }
  }
  return { source: s, rows };
}
export type Snapshot = ReturnType<typeof admit>;
export class Cycle extends Error {
  constructor(readonly participants: number[]) {
    super('Dependency cycle ' + participants.join(', '));
  }
}

// Sorted adjacency makes first discovery the numeric tie-break among shortest paths.
export function adjacency(edges: Edge[]) {
  const result = new Map<number, number[]>();
  for (const [a, b] of edges) {
    if (!result.has(a)) result.set(a, []);
    result.get(a)!.push(b);
  }
  for (const targets of result.values()) targets.sort(num);
  return result;
}
export function paths(graph: ReturnType<typeof adjacency>, start: number, skip?: number) {
  const reached = new Map<number, number[]>([[start, [start]]]);
  for (const [a, path] of reached) {
    for (const b of graph.get(a) ?? []) {
      if (!reached.has(b) && !(a === start && b === skip)) reached.set(b, [...path, b]);
    }
  }
  return reached;
}
export function reduce(edges: Edge[]) {
  const graph = adjacency(edges);
  const displayed = edges.filter(([a, b]) => !paths(graph, a, b).has(b));
  const final = adjacency(displayed);
  const omitted = edges
    .filter((e) => !displayed.includes(e))
    .map((edge) => ({ edge, path: paths(final, edge[0]).get(edge[1])! }));
  return { displayed, omitted };
}
export function projectDependencyMap(snapshot: Snapshot, epic_id: number) {
  const { rows } = snapshot;
  const epic = rows.get(epic_id);
  requireField(epic);
  const children = [...epic.children].sort(num);
  const scope = new Set([epic_id, ...children]);
  const coverage = [...scope].sort(num).map((id) => {
    const r = rows.get(id);
    // D2 requires readable epic and direct-child declarations. Only optional
    // external records may have incomplete scans. Keep their known edges.
    requireField(r && !r.blockers_incomplete);
    return { id, incoming: r.incoming, outgoing: r.outgoing };
  });
  const incident = ([a, b]: Edge) => scope.has(a) || scope.has(b);
  const declared = [...rows.values()]
    .flatMap((r) => r.blocked_by.map((a) => [a, r.id] as Edge))
    .filter(incident)
    .sort(order);
  const graph = adjacency(declared);
  const cyclic = [...graph.keys()].filter((a) => {
    const reachable = paths(graph, a);
    return declared.some(([u, v]) => v === a && reachable.has(u));
  });
  if (cyclic.length) throw new Cycle(cyclic.sort(num));
  const internal: Edge[] = [],
    gates: Edge[] = [];
  const boundary: { edge: Edge; containing_child: number | null }[] = [];
  for (const edge of declared) {
    const [a, b] = edge;
    if (edge.includes(epic_id)) gates.push(edge);
    else if (scope.has(a) && scope.has(b)) internal.push(edge);
    else {
      const outgoing = scope.has(a);
      let owner: number | null = outgoing ? b : a;
      while (owner !== null && !children.includes(owner)) {
        const row = rows.get(owner);
        if (!row) {
          const direction = outgoing ? 'outgoing' : 'incoming';
          const c = coverage.find((c) => c.id === (outgoing ? a : b))!;
          if (c[direction] === 'complete') c[direction] = 'partial';
        }
        owner = row?.parent ?? null;
      }
      boundary.push({ edge, containing_child: owner });
    }
  }
  const nodes = [...new Set([...scope, ...declared.flat()])].sort(num).map((id) => {
    const r = rows.get(id);
    return {
      id,
      title: r?.title ?? 'Unknown',
      state: r && !('state' in r) ? 'Withheld' : r?.state || 'Unknown',
      link: r?.link ?? null,
    };
  });
  const missing_reverse = declared.filter(([a, b]) => rows.get(a)?.blocking?.includes(b) === false);
  const extra_reverse = [...rows.values()]
    .flatMap((r) => (r.blocking ?? []).map((b) => [r.id, b] as Edge))
    .filter(incident)
    .filter(([a, b]) => {
      const r = rows.get(b);
      return r && !r.blockers_incomplete && !r.blocked_by.includes(a);
    })
    .sort(order);
  const unreadable_reverse = nodes.map((n) => n.id).filter((id) => rows.get(id)?.blocking === null);
  return {
    snapshot,
    internal,
    audit: {
      epic_id,
      children,
      nodes,
      declared,
      ...reduce(internal),
      boundary,
      gates,
      coverage,
      missing_reverse,
      extra_reverse,
      unreadable_reverse,
    },
  };
}
export type DependencyMap = ReturnType<typeof projectDependencyMap>;

import { adjacency, reduce, type DependencyMap } from './dependency-projection.js';

// Undefined focus means overview. Expanded directions are effective only
// while their owner is still reachable from the focus.
export function buildExploration(
  map: DependencyMap,
  focus: number | undefined,
  expanded: Set<string>,
  hidden: Set<number>,
) {
  const { children } = map.audit;
  const reached = new Set(focus ? [focus] : children.filter((i) => !hidden.has(i)));
  if (focus)
    for (const id of reached) {
      for (const [a, b] of map.internal) {
        if (a === id && expanded.has(id + ':down') && !hidden.has(b)) reached.add(b);
        if (b === id && expanded.has(id + ':up') && !hidden.has(a)) reached.add(a);
      }
    }
  const visible = children.filter((i) => reached.has(i));
  const edges = map.internal.filter(([a, b]) => reached.has(a) && reached.has(b));
  const reduced = reduce(edges);
  const graph = adjacency(map.internal);
  const hiddenPaths: number[][] = [];
  for (const start of visible) {
    const queue = new Map([[start, [start]]]);
    for (const [id, path] of queue)
      for (const next of graph.get(id) ?? []) {
        if (queue.has(next)) continue;
        if (reached.has(next)) {
          if (
            path.length > 1 &&
            !graph.get(start)?.includes(next) &&
            !hiddenPaths.some((p) => p[0] === start && p.at(-1) === next)
          )
            hiddenPaths.push([...path, next]);
        } else queue.set(next, [...path, next]);
      }
  }
  const remaining = new Set(visible);
  const layers: number[][] = [];
  while (remaining.size) {
    const layer = [...remaining].filter(
      (i) => !edges.some(([a, b]) => b === i && remaining.has(a)),
    );
    layers.push(layer);
    layer.forEach((i) => remaining.delete(i));
  }
  return { visible, layers, hiddenPaths, ...reduced };
}

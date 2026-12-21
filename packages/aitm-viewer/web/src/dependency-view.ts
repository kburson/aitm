import './dependency-graph.js';
import type { LayerGraph } from './dependency-graph.js';
import type { DependencyMap } from './dependency-projection.js';
import { buildExploration } from './dependency-exploration.js';
import { el, button, section } from './dom.js';
import { hierarchyPanel } from './hierarchy.js';
const path = (ids: number[]) => ids.map((i) => '#' + i).join(' → ');
export function mapView(
  root: HTMLElement,
  map: DependencyMap,
  selection: number | undefined,
  select: (id: number | undefined) => void,
  open: (epic: number, child?: number) => void,
) {
  const {
    audit: a,
    snapshot: { rows },
  } = map;
  let focus: number | undefined;
  const hidden = new Set<number>(),
    expanded = new Set<string>();
  let text = false;
  function render(target = 'overview') {
    const model = buildExploration(map, focus, expanded, hidden);
    const toolbar = el('div', '', 'map-tools');
    const layout = el('div', '', 'map-layout');
    const graph = el('section');
    layout.append(graph);
    function control(label: string, key: string, action: () => void) {
      const b = button(label, () => {
        action();
        render(key);
      });
      b.dataset.action = key;
      return b;
    }
    function choose(id: number) {
      selection = id;
      select(id);
    }
    toolbar.append(
      control('Overview', 'overview', () => {
        focus = undefined;
        hidden.clear();
        expanded.clear();
      }),
      control(text ? 'Graph view' : 'Text view', 'toggle', () => (text = !text)),
    );
    for (const i of hidden)
      toolbar.append(control('Show #' + i, 'show' + i, () => hidden.delete(i)));
    graph.append(
      el('h2', 'Direct children of #' + a.epic_id + ' · ' + rows.get(a.epic_id)!.title),
      el(
        'p',
        'Prerequisite → dependent · ' +
          model.visible.length +
          ' of ' +
          a.children.length +
          ' children',
      ),
      toolbar,
    );
    const drawing = document.createElement('layer-graph') as LayerGraph;
    drawing.edges = model.displayed;
    const list = el('div');
    const scroll = el('div', '', 'map-scroll');
    scroll.append(drawing);
    graph.append(text ? list : scroll);
    function coverage(id: number) {
      const c = a.coverage.find((c) => c.id === id);
      return c
        ? 'Incoming ' + c.incoming + ' · Outgoing ' + c.outgoing
        : 'Outside direct-child scope';
    }
    for (const layer of model.layers) {
      const group = el('div', '', 'map-layer');
      if (!text) drawing.append(group);
      for (const i of layer) {
        const r = rows.get(i)!;
        const card = el('div', '', 'map-card');
        card.dataset.node = String(i);
        const pick = control('#' + i + ' ' + r.title, 'pick' + i, () => choose(i));
        pick.setAttribute('aria-pressed', String(i === selection));
        card.append(
          pick,
          el('small', ('state' in r ? (r.state ?? 'Unknown') : 'Withheld') + ' · ' + coverage(i)),
        );
        if (r.children.length) card.append(button('Open map #' + i, () => open(i)));
        if (focus !== i)
          card.append(
            control('Focus #' + i, 'focus' + i, () => {
              focus = i;
              expanded.clear();
              choose(i);
            }),
          );
        if (focus) {
          for (const [direction, label] of [
            ['up', 'upstream'],
            ['down', 'downstream'],
          ]) {
            const key = i + ':' + direction;
            card.append(
              control((expanded.has(key) ? 'Collapse ' : 'Expand ') + label + ' #' + i, key, () => {
                if (expanded.has(key)) expanded.delete(key);
                else expanded.add(key);
              }),
            );
          }
        }
        if (i !== focus) card.append(control('Hide #' + i, 'hide' + i, () => hidden.add(i)));
        (text ? list : group).append(card);
      }
    }
    const audit = section('Dependency audit');
    const lines = (title: string, items: string[]) => {
      if (items.length) audit.append(el('h4', title), ...items.map((s) => el('p', s)));
    };
    lines('Displayed declarations', model.displayed.map(path));
    lines(
      'Reduced declarations',
      model.omitted.map((o) => path(o.edge) + ' via ' + path(o.path)),
    );
    lines('Hidden paths', model.hiddenPaths.map(path));
    lines('Epic gates', a.gates.map(path));
    lines(
      'Boundary links',
      a.boundary.map(
        (b) => path(b.edge) + (b.containing_child ? ' in #' + b.containing_child : ''),
      ),
    );
    lines('Missing reverse hints', a.missing_reverse.map(path));
    lines('Extra reverse hints', a.extra_reverse.map(path));
    lines(
      'Unavailable reverse hints',
      a.unreadable_reverse.map((i) => '#' + i),
    );
    audit.append(
      el('p', 'Epic · ' + coverage(a.epic_id)),
      el('p', 'Readiness withheld. Coverage applies to admitted declarations only.'),
    );
    for (const node of a.nodes)
      if (!a.children.includes(node.id))
        audit.append(
          control('#' + node.id + ' ' + node.title, 'pick' + node.id, () => choose(node.id)),
        );
    graph.append(audit);
    if (selection && a.children.includes(selection) && !model.visible.includes(selection)) {
      selection = undefined;
      select(undefined);
    }
    const node = a.nodes.find((n) => n.id === selection);
    if (node) {
      const pane = el('aside', '', 'lane');
      pane.append(
        el('h2', '#' + node.id + ' ' + node.title),
        el('span', node.state, 'tag'),
        el('p', coverage(node.id)),
      );
      const r = rows.get(node.id);
      if (node.link) {
        const link = el('a', 'Approved source');
        link.href = node.link;
        link.rel = 'noreferrer';
        pane.append(link);
      }
      if (r) {
        const parents: (typeof r)[] = [];
        let cursor = r.parent;
        while (cursor !== null) {
          const parent = rows.get(cursor);
          if (!parent) break;
          parents.push(parent);
          cursor = parent.parent;
        }
        const children = r.children.flatMap((i) => rows.get(i) ?? []);
        pane.append(
          hierarchyPanel(
            parents,
            children,
            [],
            cursor !== null,
            (item) => open(parents.includes(item) ? item.id : r.id, item.id),
            () => true,
          ),
        );
        if (r.children.length) pane.append(button('Inspect map #' + r.id, () => open(r.id)));
      }
      for (const incoming of [true, false]) {
        const group = section(incoming ? 'Direct blockers' : 'Directly blocked');
        const others = a.declared
          .filter((e) => e[incoming ? 1 : 0] === node.id)
          .map((e) => e[incoming ? 0 : 1]);
        for (const i of others)
          group.append(
            control('Follow #' + i, 'follow' + i, () => {
              if (!model.visible.includes(i)) {
                focus = undefined;
                hidden.delete(i);
              }
              choose(i);
            }),
          );
        if (!others.length)
          group.append(
            el(
              'p',
              a.coverage.find((c) => c.id === node.id)?.[incoming ? 'incoming' : 'outgoing'] ===
                'complete'
                ? 'None'
                : 'Unknown',
            ),
          );
        pane.append(group);
      }
      for (const p of [...a.omitted.map((o) => o.path), ...model.hiddenPaths])
        if (p.includes(node.id)) pane.append(el('p', 'Admitted path ' + path(p)));
      layout.append(pane);
    }
    root.replaceChildren(layout);
    const current =
      root.querySelector<HTMLButtonElement>('[data-action="' + target + '"]') ??
      root.querySelector<HTMLButtonElement>('[data-action="overview"]')!;
    current.focus();
  }
  render();
}

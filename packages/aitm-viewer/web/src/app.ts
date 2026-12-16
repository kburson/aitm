import { evidencePanel } from "./evidence.js";
import { metricsPanel } from "./metrics.js";
import { discussPanel } from "./discuss.js";
import { flowPanel, pathPanel } from "./flow.js";
import type { Snapshot, Story } from './model.js';
import { ancestry, identity, selectStories } from './board.js';
import { el, button, readable, section } from './dom.js';

const byId = (id: string) => document.getElementById(id)!;
const control = (id: string) => byId(id) as HTMLSelectElement;
const dialog = document.querySelector('dialog')!;
const search = byId('search') as HTMLInputElement;
const scope = control('scope');
const lifecycle = control('state');
const coverage = control('coverage');
const list = byId('board-list');

function mount(snapshot: Snapshot) {
  const { stories, tree, commit, freshness, mode } = snapshot;
  if (snapshot.version !== 1 || snapshot.status !== 'ready' ||
      !['demo', 'local'].includes(mode) || !Array.isArray(stories) ||
      ![tree, commit].every(pin => /^[a-f0-9]{40}(?:[0-9a-f]{24})?$/.test(pin))) throw Error();

  byId('mode').textContent = (mode === 'demo' ? 'Synthetic demo' : 'Local snapshot') + ' · Read only';
  const source = byId('source');
  source.querySelector('summary')!.textContent = freshness + '  ·  ' + commit.slice(0, 10);
  source.append(el('code', 'Commit ' + commit + '\nTree   ' + tree),
    el('p', 'Fixed at launch. Restart the viewer to refresh.'));
  const graph = new Map(stories.map(s => [s.id, s]));
  const parentIds = new Set(stories.map(s => s.parent));
  for (const s of stories) {
    if (parentIds.has(s.id) || (!s.parent && !s.held))
      scope.add(new Option(identity(s), String(s.id)));
  }
  const order = ['backlog', 'refine', 'design', 'ready-for-plan', 'plan', 'ready-for-dev', 'dev', 'test', 'review', 'done'];
  const states = [...new Set(stories.map(s => s.state))].sort((a, b) =>
    order.indexOf(a) - order.indexOf(b) || a.localeCompare(b));
  for (const state of states) lifecycle.add(new Option(readable(state), state));
  const coverages = new Set(stories.flatMap(s => (s.timeline?.measures ?? Object.values(s.metrics)).map(m => m.coverage)));
  for (const level of coverages.add('unknown').add('held'))
    coverage.add(new Option(level === 'held' ? 'Held ancestry' : readable(level), level));

  let showFlow = false;
  let results: Story[] = [];
  function openStory(story: Story) {
    const heading = el('h2', identity(story));
    heading.id = 'story-name';
    const top = el('div', '', 'bar');
    const close = button('Close', () => dialog.close());
    top.append(el('strong', readable(story.state), 'tag'), close);
    const hierarchy = section('Hierarchy');
    const { parents, held } = ancestry(story, graph);
    if (held) hierarchy.append(el('p', 'Ancestry held · Some relationships are unavailable.', 'warn'));
    const related = (name: string, items: Story[]) => {
      if (!items.length) return;
      hierarchy.append(el('h4', name));
      for (const item of items) {
        const link = button(identity(item), () => openStory(item), 'link');
        if (!results.includes(item)) link.append(el('small', 'Outside filters'));
        hierarchy.append(link);
      }
    };
    related('Parent path · nearest first', parents);
    related('Children', stories.filter(s => s.parent === story.id));
    related('Dependencies', stories.filter(s => story.dependencies.includes(s.id)));
    if (hierarchy.childElementCount === 1) hierarchy.append(el('p', 'No visible relationships.'));
    dialog.replaceChildren(top, heading, hierarchy, metricsPanel(story), pathPanel(story),
      evidencePanel(story, mode, commit), discussPanel(story, tree));
    if (!dialog.open) dialog.showModal();
    close.focus();
    dialog.scrollTop = 0;
  }

  function render() {
    results = selectStories(stories, {
      scope: Number(scope.value), query: search.value, state: lifecycle.value, coverage: coverage.value,
    });
    byId('count').textContent = results.length + ' of ' + stories.length + ' stories';
    byId('board').setAttribute('aria-pressed', String(!showFlow));
    byId('flow').setAttribute('aria-pressed', String(showFlow));
    document.querySelector('h1')!.textContent = showFlow ? 'Workflow' : 'Story board';
    list.replaceChildren();
    if (!results.length) {
      list.append(el('p', stories.length ? 'No matches. Try clearing the filters.'
        : 'No stories in this snapshot.', 'empty'));
      return;
    }
    if (showFlow) { list.append(flowPanel(results)); return; }
    for (const state of states) {
      const rows = results.filter(s => state === s.state);
      if (!rows.length) continue;
      const lane = el('section', '', 'lane');
      lane.dataset.state = state;
      const title = el('h2', readable(state));
      title.append(el('span', String(rows.length)));
      lane.append(title);
      for (const s of rows) {
        const card = button('', () => openStory(s), 'card');
        card.setAttribute('aria-label', identity(s));
        const { parents, held } = ancestry(s, graph);
        const meta = el('span', '', 'bar');
        meta.append(el('span', '#' + s.id), el('span', '↗'));
        card.append(meta, el('strong', s.title));
        if (s.timeline) card.append(el("small", "Delivery timeline · v2"));
        if (held) card.append(el('small', 'Ancestry held', 'warn'));
        if (parents[0]) card.append(el('small', '↳ ' + identity(parents[0])));
        if (!parents.length && !held && parentIds.has(s.id)) card.append(el('small', 'Top level'));
        lane.append(card);
      }
      list.append(lane);
    }
  }

  search.oninput = render;
  for (const select of [scope, lifecycle, coverage]) select.onchange = render;
  byId('clear').onclick = () => {
    scope.value = search.value = lifecycle.value = coverage.value = '';
    render();
  };
  byId('board').onclick = () => { showFlow = false; render(); };
  byId('flow').onclick = () => { showFlow = true; render(); };
  render();
  byId('workspace').hidden = false;
  byId('loading').hidden = true;
}

fetch('./data.json', {cache: 'no-store'}).then(response => {
  if (!response.ok) throw Error();
  return response.json();
}).then(mount).catch(() => {
  byId('loading').textContent = 'Snapshot unavailable. Check the source and restart the viewer.';
});

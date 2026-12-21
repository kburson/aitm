import { el, button } from './dom.js';
import {
  admit,
  projectDependencyMap,
  type Packet,
  type DependencyMap,
} from './dependency-projection.js';
import { mapView } from './dependency-view.js';

type Response = Partial<Omit<Packet, 'snapshot'>> & {
  snapshot: Packet['snapshot'] | null;
  epic?: number;
  retain?: boolean;
};
type Load = () => Promise<Response>;
export function refreshController(root: HTMLElement) {
  let generation = 0;
  let approvedEpic: number | undefined;
  let selection: number | undefined;
  let current: DependencyMap | undefined;
  let stale = false;
  let load: Load;
  const retry = button('Refresh', () => void refresh(load));
  function clear(message: string) {
    const status = el('p', message);
    status.setAttribute('role', 'status');
    root.replaceChildren(retry, status);
    retry.focus();
  }
  function render(map: DependencyMap) {
    const { source, rows } = map.snapshot;
    const { commit, tree, repository, profile_digest } = source.pin;
    const content = el('div');
    const info = el('details');
    info.append(
      el(
        'summary',
        (stale ? 'Stale' : 'Pinned') +
          ' · ' +
          source.cutoff +
          ' · ' +
          source.profile_key +
          ' · ' +
          commit.slice(0, 10),
      ),
      el('code', [source.lifecycle, commit, tree, repository, profile_digest].join('\n')),
    );
    const controls = el('div', '', 'map-tools');
    controls.append(retry);
    const open = (id: number, child?: number) => {
      selection = child;
      try {
        render(projectDependencyMap(map.snapshot, id));
      } catch {
        clear('Map unavailable.');
        current = undefined;
        selection = undefined;
      }
    };
    for (const row of rows.values())
      if (row.children.length) {
        const link = button('Map #' + row.id + ' ' + row.title, () => open(row.id));
        link.setAttribute('aria-pressed', String(row.id === map.audit.epic_id));
        controls.append(link);
      }
    if (!map.audit.nodes.some((n) => n.id === selection)) selection = undefined;
    current = map;
    root.replaceChildren(controls, info, content);
    mapView(content, map, selection, (id) => (selection = id), open);
  }
  async function refresh(next: Load) {
    load = next;
    const ticket = ++generation;
    clear('Map unavailable · Checking authorization…');
    try {
      const packet = await next();
      if (ticket !== generation) return;
      const prior = current?.snapshot.source;
      const same =
        prior &&
        approvedEpic === packet.epic &&
        prior.pin.repository === packet.pin?.repository &&
        prior.pin.profile_digest === packet.pin?.profile_digest &&
        prior.profile_key === packet.key;
      if (!same) current = undefined;
      approvedEpic = packet.epic;
      let replacement: DependencyMap | undefined;
      if (packet.snapshot) {
        const snapshot = admit(packet as Packet);
        if (!packet.epic) throw Error();
        const epic = current?.audit.epic_id ?? packet.epic;
        try {
          replacement = projectDependencyMap(snapshot, epic);
        } catch {
          if (!same || packet.retain !== true) throw Error();
        }
      }
      if (!replacement) {
        if (!current || !same || packet.retain !== true) throw Error();
        stale = true;
        render(current);
      } else {
        stale = false;
        render(replacement);
      }
      if (!selection) retry.focus();
    } catch {
      if (ticket !== generation) return;
      current = undefined;
      selection = undefined;
      clear('Map unavailable.');
    }
  }
  return {
    refresh,
    select(id: number) {
      selection = id;
      if (current) render(current);
    },
  };
}

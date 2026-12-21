import { identity } from './board.js';
import { button, el, section } from './dom.js';

export function hierarchyPanel<T extends { id: number; title: string }>(
  parents: T[],
  children: T[],
  dependencies: T[],
  held: boolean,
  open: (item: T) => void,
  visible: (item: T) => boolean,
) {
  const panel = section('Hierarchy');
  if (held) panel.append(el('p', 'Ancestry held · Some relationships are unavailable.', 'warn'));
  function related(name: string, items: T[]) {
    if (!items.length) return;
    panel.append(el('h4', name));
    for (const item of items) {
      const link = button(identity(item), () => open(item), 'link');
      if (!visible(item)) link.append(el('small', 'Outside filters'));
      panel.append(link);
    }
  }
  related('Parent path · nearest first', parents);
  related('Children', children);
  related('Dependencies', dependencies);
  if (panel.childElementCount === 1) panel.append(el('p', 'No visible relationships.'));
  return panel;
}

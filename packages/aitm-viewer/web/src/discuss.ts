import type { Story } from './model.js';
import { button, el, section } from './dom.js';

export function suggestion({ id, discuss }: Story, tree: string) {
  if (!Number.isSafeInteger(id) || id < 1 || !/^[0-9a-f]{40}(?:[0-9a-f]{24})?$/.test(tree)) return null;
  const expected = "codex 'Discuss AITM story " + id +
    " using the exported packet from planning tree " + tree + ".'";
  return discuss === expected ? discuss : null;
}

export function discussPanel(story: Story, tree: string) {
  const panel = section('Discuss');
  const command = suggestion(story, tree);
  if (!command) {
    panel.append(el('p', 'No approved Discuss command for this story and tree.'));
    return panel;
  }
  const feedback = el('p');
  feedback.setAttribute('role', 'status');
  panel.append(
    el('p', 'Copy the Core suggestion for this planning tree. Nothing runs here.'),
    el('code', command),
    button('Copy command', async () => {
      try {
        await navigator.clipboard.writeText(command);
        feedback.textContent = 'Command copied.';
      } catch {
        feedback.textContent = 'Clipboard unavailable. Select and copy the command above.';
      }
    }, 'primary'),
    feedback,
  );
  return panel;
}

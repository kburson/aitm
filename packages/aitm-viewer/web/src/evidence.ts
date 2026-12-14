import type { Evidence, Story, Snapshot } from './model.js';
import { el, readable, section } from './dom.js';

const kinds = ['design','plan','bump','lesson','retrospective','confidence'];

export function approved(source: Evidence) {
  // This profile admits no external document URLs.
  return source.url === null && kinds.includes(source.kind) &&
    typeof source.summary === 'string' && source.summary.trim().length > 0 &&
    /^[a-f0-9]{40}(?:[a-f0-9]{24})?$/.test(source.commit);
}

export function evidencePanel(story: Story, mode: Snapshot["mode"], commit: string) {
  const panel = section('Evidence');
  const sources = story.evidence.filter(approved);
  let fullCount = 0;
  const absent = [];
  for (const kind of kinds) {
    const label = kind === 'confidence' ? 'Advisory confidence' : readable(kind);
    const items = sources.filter(source => source.kind === kind);
    if (!items.length) absent.push(label);
    for (const item of items) {
      const disclosure = el('details');
      const age = item.commit === commit ? 'Current' : 'Historical';
      disclosure.append(el('summary', label + ' · ' + age),
        el('p', item.summary), el('code', 'Source commit ' + item.commit));
      const text = documentText(item, mode, commit);
      if (text) {
        const doc = el("details");
        doc.append(el("summary", "Full " + kind + " · " + commit.slice(0, 10)), el("p", text));
        disclosure.append(doc);
        fullCount++;
      }
      panel.append(disclosure);
    }
  }
  if (absent.length) panel.append(el('p', 'Unavailable or unapproved · ' + absent.join(', ')));
  if (!fullCount) panel.append(el('p', 'Full document links are unavailable in this profile.'));
  return panel;
}

export function documentText(item: Evidence, mode: Snapshot['mode'], commit: string) {
  if (mode !== 'demo' || item.commit !== commit || !approved(item) ||
      !['design', 'plan'].includes(item.kind) || typeof item.document !== 'string') return null;
  return item.document;
}

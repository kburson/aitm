import test from 'node:test';
import assert from 'node:assert/strict';
import { history, cumulative } from '../../src/aitm_viewer/static/flow.js';

const at = day => '2026-10-0' + day + 'T00:00:00Z';
const event = (day, state, kind) => ({at: at(day), state, kind});
const events = [event(1, 'dev', 'initial'), event(2, 'review', 'normal'),
  event(3, 'dev', 'rework'), event(5, 'done', 'terminal')];
test('sums repeated closed visits and preserves the open interval separately', () => {
  const done = history(events);
  assert.equal(done.totals.get('dev'), 259200000);
  assert.equal(done.lead, 345600000);
  assert.equal(done.visits[2].repeat, true);
  const open = history(events.slice(0, 3));
  assert.equal(open.lead, null);
  assert.equal(open.visits[2].duration, null);
  assert.equal(open.totals.get('dev'), 86400000);
});
test('missing initial event, reversed history and empty input have no duration', () => {
  for (const bad of [[], events.slice(1), [events[0], events[2], events[1]]])
    assert.equal(history(bad), null);
});
test('counts occupancy, retaining earlier states and respecting tied emission order', () => {
  const rows = [{events}, {events: [event(1,'ready','initial'),event(1,'dev','normal')]}, {events:[]}];
  const points = cumulative(rows, '2026-10-02', '2026-10-04');
  assert.deepEqual(points.map(p => Object.fromEntries(p.counts)), [{review:1,dev:1},{dev:2}]);
});

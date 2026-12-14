import test from 'node:test';
import assert from 'node:assert/strict';
import { ancestry, selectStories } from '../../src/aitm_viewer/static/board.js';

const item = (id, parent = null, held = false) => ({
  id, parent, title: 'Story ' + id, state: id === 3 ? 'done' : 'ready',
  held, metrics: {}, events: [], dependencies: [],
});
const rows = [item(1), item(2, 1), item(3, 2), item(4), item(5, null, true)];

test('project scope includes indirect children even when lifecycle filters out parents', () => {
  const filter = { scope: 1, state: 'done', query: ' STORY 3 ', coverage: 'unknown' };
  assert.deepEqual(selectStories(rows, filter), [rows[2]]);
  assert.deepEqual(selectStories(rows, {...filter, scope: 4}), []);
  assert.deepEqual(selectStories(rows, {query: '#2'}), [rows[1]]);
  assert.deepEqual(selectStories(rows, {coverage: 'held'}), [rows[4]]);
});

test('ancestry preserves only approved links and stops at gaps or cycles', () => {
  const graph = new Map(rows.map(row => [row.id, row]));
  assert.deepEqual(ancestry(rows[2], graph), {parents: [rows[1], rows[0]], held: false});
  assert.deepEqual(ancestry(item(6, 999), graph), {parents: [], held: true});
  assert.deepEqual(ancestry(item(6, 5), graph), {parents: [rows[4]], held: true});
  graph.set(1, item(1, 2));
  assert.deepEqual(ancestry(rows[1], graph), {parents: [graph.get(1)], held: true});
});

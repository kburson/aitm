import test from 'node:test';
import assert from 'node:assert/strict';
import { suggestion } from '../../src/aitm_viewer/static/discuss.js';

const tree = '1'.repeat(40);
const discuss = "codex 'Discuss AITM story 4 using the exported packet from planning tree " + tree + ".'";
test('preserves the Core command verbatim for this story and pin only', () => {
  assert.equal(suggestion({id: 4, discuss}, tree), discuss);
  assert.equal(suggestion({id: 44, discuss}, tree), null);
  assert.equal(suggestion({id: 4, discuss}, '2'.repeat(40)), null);
});
test('withholds missing and extended commands, including trailing line breaks', () => {
  for (const input of [null, '', discuss + '\n', discuss + ' && echo', ' ' + discuss]) {
    assert.equal(suggestion({id: 4, discuss: input}, tree), null);
  }
});

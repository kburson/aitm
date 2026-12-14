import test from 'node:test';
import assert from 'node:assert/strict';
import { approved, documentText } from '../../src/aitm_viewer/static/evidence.js';

const doc = {kind:'design', summary:'Observed', url:null, commit:'a'.repeat(40)};
test('accepts pinned summaries only and rejects unapproved references', () => {
  assert.equal(approved(doc), true);
  for (const change of [{kind:'notes'}, {url:'https://example.com'}, {commit:'trunk'}, {summary:''}])
    assert.equal(approved({...doc,...change}), false);
});

test('full text must be synthetic design or plan content pinned to this commit', () => {
  const full = {...doc, document:'A fictional design'};
  assert.equal(documentText(full, 'demo', doc.commit), full.document);
  assert.equal(documentText(full, 'local', doc.commit), null);
  assert.equal(documentText(full, 'demo', 'b'.repeat(40)), null);
  assert.equal(documentText({...full, kind:'lesson'}, 'demo', doc.commit), null);
});

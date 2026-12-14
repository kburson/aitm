import test from 'node:test';
import assert from 'node:assert/strict';
import { value } from '../../src/aitm_viewer/static/metrics.js';

const time = {coverage:'complete', value:0, unit:'ms', basis:null};
test('preserves explicit zero and pinned pilot milliseconds, hiding unsupported numbers', () => {
  assert.equal(value(time), '0 ms');
  assert.equal(value({...time, value:1208, coverage:'partial'}), '1208 ms');
  assert.equal(value({...time, coverage:'unknown'}), 'Unknown');
  assert.equal(value({...time, value:null}), 'Unknown');
});
test('Cost needs its own basis and preserves the exact decimal', () => {
  const cost = {...time, value:'0.1200', unit:'USD', basis:'API-equivalent USD'};
  assert.equal(value(cost), '0.1200 USD');
  assert.equal(value({...cost, basis:'other'}), 'Unknown');
});

import { previewMetrics } from '../../src/aitm_viewer/static/metrics.js';
test('rejects incompatible preview versions and mismatched metric keys', () => {
  const fixture = {schema:'aitm.m6-preview/v1', timing_through_utc:null,
    usage_through_utc:null, stories:[{metrics:{}}]};
  assert.throws(() => previewMetrics({...fixture, schema:'v2'}), /version/);
  assert.throws(() => previewMetrics(fixture), /metric/);
});

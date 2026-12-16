import {test} from 'vitest';
import assert from 'node:assert/strict';
import { value } from '../src/metrics.js';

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

import { previewMetrics } from '../src/metrics.js';
test('rejects incompatible preview versions and mismatched metric keys', () => {
  const fixture = {schema:'aitm.m6-preview/v1', timing_through_utc:null,
    usage_through_utc:null, stories:[{metrics:{}}]};
  assert.throws(() => previewMetrics({...fixture, schema:'v2'}), /version/);
  assert.throws(() => previewMetrics(fixture), /metric/);
});

import { metricsPanel } from '../src/metrics.js';
const h = 3600000;
const measure = (basis, verified, unit='ms', extra={}) => ({
  basis, verified, unit, view:'inclusive', coverage:'complete', cutoff_ms:2*h, reasons:[], ...extra
});
const trail = {
  digest:'a'.repeat(64), manifest:'b'.repeat(64), cutoff_ms:2*h,
  intervals:{actual:[[0,2*h]], 'engagement:Actor 1':[[0,h]], ci:[[h,2*h]]},
  measures:[measure('gross',2*h),measure('actual',2*h),measure('engaged_wall',h),
    measure('effort',h,'agent_ms'),measure('concurrency','0.5','ratio')],
  gaps:[]
};
const panel = timeline=>metricsPanel({metrics:{},timeline});
test('unattended CI stays in Actual and every interval has keyboard text',()=>{
  const node=panel(trail);
  assert.match(node.textContent,/2 h/);
  assert.match(node.textContent,/1 agent-hour/);
  assert.match(node.textContent,/0\.5/);
  assert.equal(node.querySelectorAll('svg rect').length,3);
  const controls=node.querySelectorAll('.lane-time summary');
  assert.equal(controls.length,3);
  document.body.replaceChildren(node);
  controls[2].focus();
  assert.equal(document.activeElement,controls[2]);
  assert.match(controls[2].textContent,/CI.*3600000.*7200000/);
});

test('parallel, staged and sequential actors align with shared work counted at its parent',()=>{
  for (const [width,teams] of [[1,6],[2,3],[6,1]]) {
    const intervals={actual:[[0,teams*h]]};
    for(let i=0;i<6;i++) {
      const start=Math.floor(i/width)*h;
      intervals['engagement:Actor '+i]=[[start,start+h]];
    }
    const node=panel({...trail,intervals,estimate_basis:'agent_hours',cutoff_ms:teams*h,
      measures:[measure('effort',6*h,'agent_ms'), measure('actual',teams*h),
        measure('concurrency',String(width),'ratio'),measure('effort',h,'agent_ms',{view:'shared'}),
        measure('effort',h,'agent_ms',{subject:'Actor 1'})].map(m=>({...m,cutoff_ms:teams*h}))});
    assert.equal(new Set(Array.from(node.querySelectorAll('svg rect'),r=>r.getAttribute('x'))).size,teams);
    assert.match(node.textContent,/6 agent-hours/);
    assert.equal(node.querySelector('.totals div:last-child strong').textContent,String(width));
    const select=node.querySelector('select');
    select.value='shared';
    select.dispatchEvent(new Event('change'));
    const selected=node.querySelectorAll('[data-view]:not([hidden])');
    assert.equal(selected.length,1);
    assert.match(selected[0].textContent,/1 agent-hour/);
    select.value='';
    select.dispatchEvent(new Event('change'));
    assert.equal(node.querySelectorAll('[data-view]:not([hidden])').length,5);
  }
});
test('unassigned work, overlapping diagnostics, late pricing and subtotals remain distinct',()=>{
  const node=panel({...trail,predecessor:'previous',pricing:'price-v2',
    intervals:{actual:[[0,2*h]],board:[[0,h]],post_merge:[[h,2*h]],'approval:G1':[[h,2*h]]},
    measures:[...trail.measures, measure('approval',h,'ms',{subject:'G1'}),
      measure('effort',null,'agent_ms',{view:'descendant',coverage:'unknown',reasons:['missing_assignment']}),
      measure('estimated','0.2400','money',{currency:'USD'}),
      measure('reported',null,'money',{currency:'EUR',coverage:'partial',observed:'2.00'}),
      measure('billed',null,'money',{currency:'USD',coverage:'unknown'}),
      measure('new',0,'tokens'),measure('idle',12,'agent_ms')],
    gaps:[{basis:'effort',recovery:'recover_journal',reasons:['missing_assignment']}]
  });
  for(const text of ['Actual · Inclusive · 2 h','G1','Board Dev to close','Post-merge validation',
    'Descendant · Unknown','Missing assignment','Recover journal','0.2400 USD',
    'Verified bill · Inclusive · Unknown','Observed subtotal · 2.00 EUR','price-v2','previous','0 tokens','<0.001'])
    assert.ok(node.textContent.includes(text),text);
});
test('no average for zero, missing, partial or mismatched inputs, including a mismatched actor',()=>{
  const ratio=measure('concurrency','0.5','ratio');
  const work=measure('effort',h,'agent_ms');
  const actual=measure('actual',2*h);
  for(const measures of [[work],[actual],[work,measure('actual',0)],
      [actual,{...work,cutoff_ms:0}],[actual,{...work,subject:'Actor 1'}],
      [actual,{...work,coverage:'partial'}],[actual,{...work,view:'direct'}]]) {
    const node=panel({...trail,measures:[...measures,ratio],intervals:{}});
    assert.doesNotMatch(node.textContent,/0\.5/);
    assert.match(node.textContent,/No bounded intervals/);
  }
  assert.match(panel({...trail,intervals:{actual:[[0,0]]}}).textContent,/\[0, 0\)/);
});
test('legacy offline preview preserves original units and rejects incompatible rows',()=>{
  const names=['actual','direct_actual','descendant_actual','working_wall','owner_wait','direct_owner_wait',
    'all_phase_age','implementation_age','all_phase_elapsed','implementation_elapsed','direct_cost','inclusive_cost'];
  const metrics=Object.fromEntries(names.map(name=>[name,{...time,pending:false,reasons:[],last_verified_at_utc:null,
    evidence_through_utc:null,...(name.endsWith('cost') ? {basis:'API-equivalent USD',unit:'USD',value:'0.20'}:{})}]));
  const preview={schema:'aitm.m6-preview/v1',timing_through_utc:'2026-10-12T00:00:00Z',usage_through_utc:null,stories:[{metrics}]};
  assert.deepEqual(previewMetrics(preview).stories,preview.stories);
  assert.throws(()=>previewMetrics({...preview,usage_through_utc:'bad'}),/watermark/);
  for(const change of [{coverage:'partial'},{coverage:'unknown',value:null,reasons:['gap'],pending:'true'},
      {value:null},{value:-1},{reasons:[0]},{unit:'USD'},{basis:'other'},{last_verified_at_utc:'bad'}])
    assert.throws(()=>previewMetrics({...preview,stories:[{metrics:{...metrics,actual:{...metrics.actual,...change}}}]}));
  const legacy=metricsPanel({metrics:{actual:{...time,reasons:['One','Two'],pending:true}}});
  assert.match(legacy.textContent,/Legacy v1/);
  assert.match(legacy.textContent,/Pending owner response/);
});

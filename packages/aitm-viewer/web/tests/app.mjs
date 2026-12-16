import {expect, test, vi} from 'vitest';
import {readFileSync} from 'node:fs';

const tree = 'a'.repeat(40);
const base = {
  id:1, title:'Coast', state:'done', dependencies:[], parent:null, held:false,
  events:[{state:'dev', at:'2026-11-01T00:00:00Z', kind:'initial'},
    {state:'done', at:'2026-11-02T00:00:00Z', kind:'terminal'}],
  metrics:{direct_cost:{unit:'USD',basis:'API-equivalent USD',value:'0.25',
    coverage:'partial',pending:false,reasons:['Unpriced usage']}},
  evidence:[{kind:'plan',summary:'Phase one',document:'Detail',commit:tree,url:null}],
  discuss:"codex 'Discuss AITM story 1 using the exported packet from planning tree "+tree+".'"
};
async function setup(snapshot){
  vi.resetModules();
  document.documentElement.innerHTML = readFileSync('index.html','utf8');
  vi.stubGlobal('fetch',async ()=>({ok:true,json:async ()=>snapshot}));
  const dialog = document.querySelector('dialog');
  dialog.showModal = ()=>dialog.open=true;
  dialog.close = ()=>dialog.open=false;
  await import('../src/app.ts');
  await vi.waitFor(()=>expect(document.querySelector('#loading').hidden ||
    document.querySelector('#loading').textContent.includes('unavailable')).toBe(true));
  return dialog;
}
test('filters, scoped navigation, evidence, partial Cost and a UTC range', async ()=>{
  const dialog = await setup({version:1,mode:'demo',status:'ready',tree,commit:tree,
    freshness:'Fixed',stories:[base,{...base,id:2,title:'Pier',parent:1,state:'dev',
      dependencies:[1],events:[],metrics:{},evidence:[],discuss:null}]});
  const get = sel=>document.querySelector(sel);
  expect(document.querySelectorAll('.card')).toHaveLength(2);
  get('#search').value='Coast';
  get('#search').dispatchEvent(new Event('input'));
  get('.card').click();
  expect(dialog.textContent).toContain('0.25 USD');
  expect(dialog.textContent).toContain('Detail');
  expect(dialog.textContent).toContain('Outside filters');
  get('dialog .link').click();
  expect(dialog.textContent).toContain('No approved Discuss');
  get('dialog button').click();
  expect(dialog.open).toBe(false);
  get('#clear').click();
  get('#flow').click();
  expect(get('.chart').textContent).toContain('2026-11-02');
  const from=get('.chart input');
  from.value='2026-12-01';
  from.dispatchEvent(new Event('change'));
  expect(get('.chart').textContent).toContain('No verified transitions');
  get('#board').click();
  expect(document.querySelectorAll('.card')).toHaveLength(2);
});
test('unavailable input stays off the board',async ()=>{
  await setup({status:'unavailable'});
  expect(document.querySelector('#workspace').hidden).toBe(true);
});

test('orders every local workflow lane from backlog through done', async ()=>{
  const states = 'backlog refine design ready-for-plan plan ready-for-dev dev test review done'.split(' ');
  await setup({version:1,mode:'local',status:'ready',tree,commit:tree,freshness:'Cached',
    stories:states.map((state,i)=>({...base,id:i+1,state})).reverse()});
  expect(Array.from(document.querySelectorAll('.lane'),lane=>lane.dataset.state)).toEqual(states);
});

test('v2 coverage and card follow the approved snapshot',async ()=>{
  const timeline={digest:tree,manifest:tree,estimate_basis:'unknown',cutoff_ms:20,intervals:{},gaps:[],
    measures:[{basis:'effort',view:'inclusive',coverage:'partial',observed:10,unit:'agent_ms',cutoff_ms:20,reasons:['missing_assignment']}]};
  const dialog=await setup({version:1,mode:'local',status:'ready',tree,commit:tree,freshness:'Cached',
    stories:[{...base,metrics:{},timeline}]});
  const coverage=document.querySelector('#coverage');
  coverage.value='partial';
  coverage.dispatchEvent(new Event('change'));
  const card=document.querySelector('.card');
  expect(card.textContent).toContain('Delivery timeline');
  card.click();
  expect(dialog.textContent).toContain('Missing assignment');
});

import type { Metric, Story, Measure, Timeline } from './model.js';
import { el, readable, section } from './dom.js';

const timing = [
  'actual', 'direct_actual', 'descendant_actual', 'working_wall', 'owner_wait',
  'direct_owner_wait', 'all_phase_age', 'implementation_age',
  'all_phase_elapsed', 'implementation_elapsed',
];
const cost = ['direct_cost', 'inclusive_cost'];

export function value(metric: Metric) {
  if (!['complete','partial'].includes(metric.coverage)) return 'Unknown';
  const {value, unit, basis} = metric;
  if (unit === 'USD' && basis === 'API-equivalent USD' && typeof value === 'string' &&
      /^\d+(?:\.\d+)?$/.test(value)) return value + ' USD';
  if (unit === 'ms' && basis === null && typeof value === 'number' &&
      Number.isSafeInteger(value) && value >= 0) return value + ' ms';
  return 'Unknown';
}

export function metricsPanel(story: Story) {
  if (story.timeline) return timelinePanel(story.timeline);
  const panel = section('Timing and Cost · Legacy v1');
  if (!Object.keys(story.metrics).length) {
    panel.append(el('p', 'Timing and Cost unknown. No approved measurements for this snapshot.'));
    return panel;
  }
  panel.append(el('p', 'Partial and unknown values are excluded from calibration.'));
  for (const name of [...timing, ...cost]) {
    const metric = story.metrics[name];
    if (name === 'direct_cost') panel.append(el('h4', 'Cost'));
    const label = readable(name);
    if (!metric || metric.unit !== (cost.includes(name) ? 'USD' : 'ms')) {
      panel.append(el('p', label + ' · Unavailable'));
      continue;
    }
    const row = el('details');
    const coverage = readable(metric.coverage);
    row.append(el('summary', [label, value(metric), coverage].join(' · ')));
    if (metric.pending) row.append(el('p', 'Pending owner response'));
    if (metric.unit === 'USD') row.append(el('p', 'Pricing basis · ' +
      (metric.basis === 'API-equivalent USD' ? metric.basis : 'Unavailable or unsupported')));
    for (const [index, reason] of metric.reasons.entries())
      row.append(el('p', (index ? 'Also · ' : 'Reason · ') + reason));
    row.append(el('p', 'Evidence through UTC · ' + (metric.evidence_through_utc ?? 'Unknown')),
      el('p', 'Last verified UTC · ' + (metric.last_verified_at_utc ?? 'Unverified')));
    panel.append(row);
  }
  return panel;
}

// Compatibility with verified offline bundles only. Never join on a live story ID.
type Preview = {
  schema: string;
  timing_through_utc: string | null;
  usage_through_utc: string | null;
  stories: Pick<Story, 'metrics'>[];
};

export function previewMetrics(input: Preview) {
  if (input.schema !== 'aitm.m6-preview/v1') throw Error('Unsupported preview version');
  const utc = (v: unknown) => v === null || (typeof v === 'string' &&
    v.endsWith('Z') && Number.isFinite(Date.parse(v)));
  const {timing_through_utc, usage_through_utc} = input;
  if (!utc(timing_through_utc) || !utc(usage_through_utc)) throw Error('Invalid watermark');
  const keys = [...timing, ...cost];
  const stories = input.stories.map(({metrics}) => {
    if (Object.keys(metrics).length !== keys.length) throw Error('Unexpected metrics');
    for (const name of keys) {
      const m = metrics[name];
      if (!m || m.unit !== (cost.includes(name) ? 'USD' : 'ms') ||
          !['complete','partial','unknown'].includes(m.coverage) ||
          !Array.isArray(m.reasons) || !m.reasons.every(r => typeof r === 'string' && r.length) ||
          (m.coverage !== 'complete' && !m.reasons.length) ||
          (m.coverage === 'complete' && m.value === null) ||
          (m.value !== null && value(m) === 'Unknown') ||
          (m.basis !== null && !(m.unit === 'USD' && m.basis === 'API-equivalent USD')) ||
          typeof m.pending !== 'boolean' || !utc(m.evidence_through_utc) || !utc(m.last_verified_at_utc))
        throw Error('Incompatible metric');
    }
    return {metrics: structuredClone(metrics)};
  });
  return {timing_through_utc, usage_through_utc, stories};
}

const names: Record<string,string> = {
  gross:'Gross delivery', actual:'Actual', user_only:'Owner-only wait',
  approval:'Approval to report', board:'Board Dev to close', post_merge:'Post-merge validation',
  effort:'Team effort', concurrency:'Average concurrency', ci:'CI', cached:'Cached input',
  new:'New input', estimated:'Rate-card estimate', billed:'Verified bill', reported:'Provider reported',
};
const label = (key: string) => names[key] ?? readable(key);
const utc = (ms: number) => ms <= 8640000000000000 ? new Date(ms).toISOString() : ms+' ms UTC';

function amount(m: Measure, all: Measure[]) {
  const value = m.verified ?? m.observed;
  if (m.coverage === 'unknown' || value == null) return 'Unknown';
  if (m.unit === 'ratio') {
    const peers = all.filter(p => p.coverage === 'complete' && p.cutoff_ms === m.cutoff_ms &&
      p.view === m.view && p.subject === m.subject && typeof p.verified === 'number');
    const duration = peers.find(p => p.basis === 'actual' && p.unit === 'ms')?.verified;
    if (typeof duration !== 'number' || duration <= 0 || !peers.some(p => p.basis === 'effort' && p.unit === 'agent_ms') ||
        m.coverage !== 'complete') return 'Unknown';
    return String(value);
  }
  const prefix = m.coverage === 'partial' ? 'Observed subtotal · ' : '';
  if (m.unit === 'money') return prefix + value + ' ' + m.currency;
  if (m.unit === 'tokens') return prefix + value + ' tokens';
  const hours = Number(value) / 3600000;
  const unit = m.unit === 'ms' ? ' h' : hours === 1 ? ' agent-hour' : ' agent-hours';
  return prefix + (hours && hours < 0.001 ? '<0.001' : Number(hours.toFixed(3))) + unit;
}

function chart(t: Timeline) {
  const block = el('div', '', 'time-chart');
  const lanes = Object.entries(t.intervals);
  let start = Infinity, end = 0;
  for (const [, spans] of lanes) for (const [a,b] of spans) {
    start = Math.min(start,a);
    end = Math.max(end,b);
  }
  if (!Number.isFinite(start)) return el('p','No bounded intervals.');
  const axis = el('div','','bar');
  axis.append(el('small',utc(start)),el('small',utc(end)));
  block.append(axis);
  const ns = 'http://www.w3.org/2000/svg';
  for (const [key, spans] of lanes) {
    const [kind, subject] = key.split(':');
    const lane = el('div','','lane-time');
    lane.dataset.kind = kind;
    lane.append(el('strong',[label(kind),subject].filter(Boolean).join(' · ')));
    const svg = document.createElementNS(ns,'svg');
    svg.setAttribute('viewBox','0 0 1000 10');
    svg.setAttribute('preserveAspectRatio','none');
    svg.setAttribute('aria-hidden','true');
    lane.append(svg);
    for (const [a,b] of spans) {
      const scale = 1000 / (end - start || 1);
      const rect = document.createElementNS(ns,'rect');
      rect.setAttribute('x',String(Math.min(998,(a-start)*scale)));
      rect.setAttribute('width',String(Math.max(2,(b-a)*scale)));
      rect.setAttribute('height','10');
      svg.append(rect);
      const item = el('details');
      item.append(el('summary',label(kind) + (subject ? ' · '+subject : '') +
        ' · ['+a+', '+b+') ms'),el('p',utc(a)+' → '+utc(b)+' · '+(b-a)+' ms'));
      lane.append(item);
    }
    block.append(lane);
  }
  return block;
}

function timelinePanel(t: Timeline) {
  const panel = section('Delivery and effort · v2');
  panel.className = 'delivery';
  panel.append(el('p','Inclusive scope · Cutoff '+utc(t.cutoff_ms)+' · '+t.cutoff_ms+' ms'));
  const totals = el('div','','totals');
  const rows = el('div');
  const select = el('select');
  const filter = el('label','Contribution scope');
  filter.append(select);
  select.add(new Option('All contributions',''));
  for (const view of new Set(t.measures.map(m => m.view))) select.add(new Option(readable(view),view));
  for (const m of t.measures) {
    const name = label(m.basis);
    const result = amount(m,t.measures);
    if (!m.subject && m.view === 'inclusive' && ['gross','actual','effort','concurrency','billed','engaged_wall'].includes(m.basis)) {
      const tile = el('div');
      tile.append(el('span',name),el('strong',result),el('span',readable(m.coverage)));
      totals.append(tile);
    }
    const row = el('details');
    row.dataset.view = m.view;
    const exact = m.verified ?? m.observed;
    row.append(el('summary',[name,m.subject,readable(m.view),result,readable(m.coverage)].filter(Boolean).join(' · ')));
    if (exact != null && m.unit.endsWith('ms')) row.append(el('p',exact+' '+m.unit));
    if (m.reasons.length) row.append(el('p',m.reasons.map(readable).join(' · '),'warn'));
    row.append(el('p','Through '+utc(m.cutoff_ms)+' · '+m.cutoff_ms+' ms'));
    rows.append(row);
  }
  select.onchange = () => {
    for (const row of rows.querySelectorAll('details'))
      row.hidden = !!select.value && row.dataset.view !== select.value;
  };
  const pins = el('details');
  pins.append(el('summary','Report and pricing revisions'),el('code',[
    'Report '+t.digest, 'Manifest '+t.manifest, 'Previous '+(t.predecessor ?? 'None'),
    'Rate card '+(t.pricing ?? 'Unavailable'),
  ].join('\n')));
  const formula = el('details');
  formula.append(el('summary','How to read these measures'),
    el('p','Gross spans first pickup through final acknowledgment. Actual = gross − closed gaps − parking − owner-only wait. Parking takes priority. Concurrent work, CI, tools and review stay in Actual.'),
    el('p','Effort adds each actor’s merged engagement intervals. Engaged wall counts simultaneous activity once. Overlap = effort − engaged wall. Average concurrency = effort ÷ positive Actual for matching complete measures.'),
    el('p','Shared work is part of direct effort. Inclusive totals count each contribution once. Approval, board and validation diagnostics may overlap and never change Actual. Monetary bases are separate alternatives.'));
  panel.append(totals,el('p','Estimate basis · '+readable(t.estimate_basis ?? 'unknown')),formula,pins,
    el('h4','Timeline · UTC'),el('p','Expand an interval for exact times. Short spans use a minimum visible width.'),chart(t),
    el('h4','Measurements'),filter,rows);
  if (t.gaps.length) {
    const gaps = el('details');
    gaps.append(el('summary','Coverage gaps and recovery ('+t.gaps.length+')'));
    for (const g of t.gaps)
      gaps.append(el('p',[label(g.basis),...g.reasons.map(readable),readable(g.recovery)].join(' · ')));
    panel.append(gaps);
  }
  return panel;
}

import type { Metric, Story } from './model.js';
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
  const panel = section('Timing and Cost');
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

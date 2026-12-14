import type { Story, Transition } from './model.js';
import { el, readable, section } from './dom.js';

export function history(events: Transition[]) {
  if (events[0]?.kind !== 'initial') return null;
  const seen = new Set<string>();
  const totals = new Map<string, number>();
  const visits = [];
  for (const [index, event] of events.entries()) {
    const start = Date.parse(event.at);
    const next = events[index + 1];
    const duration = next ? Date.parse(next.at) - start : null;
    if (!Number.isFinite(start) || (index && event.kind === 'initial') ||
        (duration !== null && duration < 0)) return null;
    visits.push({...event, duration, repeat: seen.has(event.state)});
    seen.add(event.state);
    if (duration !== null) totals.set(event.state, (totals.get(event.state) ?? 0) + duration);
  }
  const last = events[events.length - 1];
  const lead = last.kind === 'terminal' ? Date.parse(last.at) - Date.parse(events[0].at) : null;
  return { visits, totals, lead };
}

function durationText(ms: number) {
  for (const [factor, unit] of [[86400000,'d'], [3600000,'h'], [60000,'min'], [1000,'s']] as const)
    if (ms >= factor && ms % factor === 0) return ms / factor + ' ' + unit;
  return ms + ' ms';
}

export function pathPanel(story: Story) {
  const panel = section('Transition path');
  const path = history(story.events);
  if (!path) {
    panel.append(el('p', 'History unavailable. No verified path.'));
    return panel;
  }
  panel.append(el('strong', 'Lead time · ' + (path.lead === null ? 'Open' : durationText(path.lead))));
  const steps = el('ol');
  for (const visit of path.visits) {
    const time = visit.duration !== null ? durationText(visit.duration)
      : visit.kind === 'terminal' ? 'Complete' : 'Open';
    const row = el('li', readable(visit.state) + ' · ' + time);
    row.append(el('p', visit.at + ' · ' + readable(visit.kind) + (visit.repeat ? ' · Loopback' : '')));
    steps.append(row);
  }
  panel.append(steps, el('h4', 'Cycle time by state · closed intervals'));
  for (const [state, ms] of path.totals) panel.append(el('p', readable(state) + ' · ' + durationText(ms)));
  if (!path.totals.size) panel.append(el('p', 'No closed intervals.'));
  return panel;
}

// Replay earlier entries before the date window so ongoing work is still counted.
export function cumulative(stories: Story[], from: string, to: string) {
  const events = stories.flatMap(({events}, index) =>
    history(events) ? events.map(e => ({...e, index})) : []);
  events.sort((a, b) => Date.parse(a.at) - Date.parse(b.at));
  const positions = new Map<number, string>();
  const points = [];
  for (const [i, event] of events.entries()) {
    const day = event.at.slice(0,10);
    if (to && day > to) break;
    positions.set(event.index, event.state);
    if (day < from || events[i+1]?.at.slice(0,10) === day) continue;
    const counts = new Map<string,number>();
    for (const state of positions.values()) counts.set(state, (counts.get(state) ?? 0) + 1);
    points.push({day, counts});
  }
  return points;
}

const palette = ['#286656','#446aba','#b55b25','#805493','#627587','#936d17'];
function stripe(parts: number[], total: number) {
  const ns = 'http://www.w3.org/2000/svg';
  const svg = document.createElementNS(ns, 'svg');
  svg.setAttribute('aria-hidden', 'true');
  svg.setAttribute('viewBox', '0 0 ' + total + ' 1');
  svg.setAttribute('preserveAspectRatio', 'none');
  let x = 0;
  parts.forEach((value, i) => {
    const rect = document.createElementNS(ns, 'rect');
    rect.setAttribute('width', String(value));
    rect.setAttribute('height', '1');
    rect.setAttribute('x', String(x));
    rect.setAttribute('fill', palette[i % palette.length]);
    svg.append(rect);
    x += value;
  });
  return svg;
}

export function flowPanel(stories: Story[]) {
  const panel = section('Cumulative flow');
  panel.className = 'chart';
  const missing = stories.filter(s => !history(s.events)).length;
  panel.append(el('p', 'State counts at the end of each transition day (UTC). ' +
    missing + ' excluded for missing history. Filters use current story values.'));
  const dates = el('div', '', 'dates');
  const chart = el('div');
  chart.setAttribute('aria-live', 'polite');
  const [from, to] = ['From', 'Through'].map(name => {
    const label = el('label', name);
    const input = el('input');
    input.type = 'date';
    label.append(input);
    dates.append(label);
    input.onchange = draw;
    return input;
  });
  function draw() {
    const points = cumulative(stories, from.value, to.value);
    const states = [...new Set(points.flatMap(p => Array.from(p.counts.keys())))].sort();
    chart.replaceChildren();
    if (!points.length) chart.append(el('p', 'No verified transitions in this period.'));
    for (const {day, counts} of points) {
      const parts = states.map(s => counts.get(s) ?? 0);
      const row = el('div', '', 'point');
      row.append(el('strong', day), stripe(parts, stories.length - missing),
        el('p', states.map((state, i) => readable(state) + ' ' + parts[i]).join('  ·  ')));
      chart.append(row);
    }
  }
  draw();
  panel.append(dates, chart);
  return panel;
}

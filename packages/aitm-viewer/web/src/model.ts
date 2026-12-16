import type { IndexRow } from './core.generated.js';

export interface Snapshot {
  version: 1;
  mode: 'demo' | 'local';
  status: 'ready' | 'unavailable';
  commit: string;
  tree: string;
  freshness: string;
  stories: Story[];
}

export interface Story extends Pick<IndexRow, 'title'> {
  id: number;
  state: string;
  parent: number | null;
  held: boolean;
  dependencies: number[];
  events: Transition[];
  discuss: string | null;
  evidence: Evidence[];
  timeline?: Timeline;
  metrics: Record<string, Metric>;
}

export interface Transition {
  at: string;
  state: string;
  kind: 'initial' | 'normal' | 'rework' | 'reopen' | 'terminal';
}

export interface Evidence {
  kind: 'plan' | 'design' | 'bump' | 'lesson' | 'retrospective' | 'confidence';
  summary: string;
  commit: string;
  url: null;
  document?: string;
}

export interface Metric {
  value: number | string | null;
  unit: 'ms' | 'USD';
  coverage: string;
  reasons: string[];
  basis: string | null;
  pending: boolean;
  evidence_through_utc: string | null;
  last_verified_at_utc: string | null;
}

export interface Measure {
  basis: string;
  view: string;
  unit: 'ms' | 'agent_ms' | 'tokens' | 'money' | 'ratio';
  currency?: string;
  subject?: string;
  verified?: number | string | null;
  observed?: number | string | null;
  coverage: string;
  reasons: string[];
  cutoff_ms: number;
}

export interface Timeline {
  digest: string;
  manifest: string;
  predecessor?: string;
  pricing?: string;
  estimate_basis: string;
  cutoff_ms: number;
  intervals: Record<string, [number, number][]>;
  measures: Measure[];
  gaps: {basis: string; reasons: string[]; recovery: string}[];
}

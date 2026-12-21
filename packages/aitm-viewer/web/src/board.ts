import type { Story } from './model.js';

interface Filters {
  scope?: number;
  query?: string;
  coverage?: string;
  state?: string;
}

export function ancestry(story: Story, graph: Map<number, Story>) {
  const seen = new Set([story.id]);
  const parents: Story[] = [];
  let held = story.held;
  while (story.parent !== null) {
    const parent = graph.get(story.parent);
    if (!parent || seen.has(parent.id)) return { parents, held: true };
    parents.push(parent);
    seen.add(parent.id);
    held ||= parent.held;
    story = parent;
  }
  return { parents, held };
}

export function selectStories(stories: Story[], filter: Filters) {
  const graph = new Map(stories.map(story => [story.id, story]));
  const term = filter.query?.trim().toLowerCase();
  return stories.filter(story => {
    if (filter.state && filter.state !== story.state) return false;
    if (term && !('#' + story.id + ' ' + story.title.toLowerCase()).includes(term)) return false;
    const { parents, held } = ancestry(story, graph);
    if (filter.scope && story.id !== filter.scope && !parents.some(p => p.id === filter.scope))
      return false;
    if (!filter.coverage) return true;
    if (filter.coverage === 'held') return held;
    const metrics = story.timeline?.measures ?? Object.values(story.metrics);
    return metrics.length ? metrics.some(m => m.coverage === filter.coverage)
      : filter.coverage === 'unknown' && !held;
  });
}

export const identity = (story: Pick<Story, 'id' | 'title'>) => '#' + story.id + ' ' + story.title;

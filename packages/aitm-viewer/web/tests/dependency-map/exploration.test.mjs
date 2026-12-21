import { test, expect } from 'vitest';
import { fixture } from './fixtures.mjs';
import { admit, projectDependencyMap } from '../../src/dependency-projection';
import { buildExploration } from '../../src/dependency-exploration';
const map = projectDependencyMap(admit(fixture()), 1);
test('declared hops, sharing, collapse and filter', () => {
  const explore = (expanded, hidden = []) =>
    buildExploration(map, 2, new Set(expanded), new Set(hidden));
  const hop = explore(['2:down']);
  expect(hop.visible).toEqual([2, 3, 4, 10, 20, 21]);
  expect(explore(['2:down', '3:down', '20:up']).visible).toContain(5);
  expect(explore(['2:down', '20:up']).visible).toContain(5);
  expect(explore(['2:down'], [3, 4, 10]).displayed).toContainEqual([2, 20]);
  expect(explore(['2:down'], [2, 20]).visible).toContain(2);
  expect(explore(['2:down'], [20]).hiddenPaths).toContainEqual([4, 20, 21]);
  expect(explore(['2:down'], [20]).displayed).not.toContainEqual([4, 21]);
  expect(buildExploration(map, 21, new Set(['21:up']), new Set()).displayed).toContainEqual([
    2, 20,
  ]);
});

import { test, expect } from 'vitest';
import { cases, fixture } from './fixtures.mjs';
import { admit, projectDependencyMap, Cycle } from '../../src/dependency-projection';
test('shared D2 corpus', () => expect(cases.length).toBeGreaterThanOrEqual(16));
for (const { name, packet, expected, epic_id } of cases)
  test(name, () => {
    const project = () => projectDependencyMap(admit(packet), epic_id);
    if (expected.participants) expect(project).toThrow(new Cycle(expected.participants));
    else if (expected.error) {
      expect(packet).toBeNull();
      expect(project).toThrow();
    } else expect(project().audit).toEqual(expected);
  });
test('hold unsupported, incomplete or mismatched input', () => {
  for (const change of [
    (s) => (s.version = 'v2'),
    (s) => (s.pin.profile_digest = 'a'.repeat(64)),
    (s) => delete s.stories[1].blocked_by,
    (s) => s.stories.pop(),
    (s) => (s.stories[0].link = 'javascript:alert(1)'),
    (s) => (s.stories[1].parent = 2),
  ]) {
    const p = fixture();
    change(p.snapshot);
    expect(() => projectDependencyMap(admit(p), 1)).toThrow();
  }
});
test('optional external gaps keep declarations but required children cannot have gaps', () => {
  const packet = fixture('partial-outgoing-known');
  const snapshot = admit(packet);
  const map = projectDependencyMap(snapshot, 1);
  expect(map.audit.boundary.length).toBeGreaterThan(0);
  expect(map.audit.coverage.find((c) => c.id === 2).outgoing).toBe('partial');
  snapshot.rows.get(2).blockers_incomplete = true;
  expect(() => projectDependencyMap(snapshot, 1)).toThrow();
});
test('omitted lifecycle differs from explicitly unknown', () => {
  const packet = fixture();
  for (const row of packet.snapshot.stories) delete row.state;
  expect(projectDependencyMap(admit(packet), 1).audit.nodes[0].state).toBe('Withheld');
  for (const row of packet.snapshot.stories) row.state = null;
  expect(projectDependencyMap(admit(packet), 1).audit.nodes[0].state).toBe('Unknown');
});

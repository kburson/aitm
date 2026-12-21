import { test, expect } from 'vitest';
import { fixture } from './fixtures.mjs';
import { refreshController } from '../../src/dependency-refresh';
test('latest authorized surfaces, stale and revoked', async () => {
  const root = document.createElement('div');
  document.body.replaceChildren(root);
  const controller = refreshController(root);
  const p = fixture();
  const load = () => controller.refresh(async () => p);
  const pending = Promise.withResolvers();
  const old = controller.refresh(() => pending.promise);
  await load();
  controller.select(2);
  p.snapshot.stories[1].state = 'done';
  await load();
  expect(root.querySelector('aside').textContent).toContain('done');
  pending.resolve(fixture('partial-incoming'));
  await old;
  expect(root.textContent).toContain('Story 21');
  const stale = () => controller.refresh(async () => ({ ...p, snapshot: null, retain: true }));
  await stale();
  expect(root.textContent).toContain('Stale');
  const next = load();
  expect(root.textContent).not.toContain('Story');
  await next;
  p.pin.profile_digest = p.snapshot.pin.profile_digest = 'c'.repeat(64);
  p.snapshot.stories[1].title = 'Changed';
  await load();
  expect(root.querySelector('aside').textContent).toContain('Changed');
  await controller.refresh(async () => fixture('restricted-intermediate'));
  expect(root.querySelector('aside')).toBeNull();
  expect(document.activeElement.textContent).toBe('Refresh');
  await stale();
  expect(root.textContent).not.toContain('Prepare');
  await load();
  await controller.refresh(async () => {
    throw Error();
  });
  expect(root.textContent).not.toContain('Changed');
});
test('new project hides links, labels and audit even if the replacement fails', async () => {
  const root = document.createElement('div');
  document.body.replaceChildren(root);
  const c = refreshController(root);
  const p = fixture();
  p.snapshot.stories[1].link = 'https://example.org/story';
  await c.refresh(async () => p);
  root.querySelector('[data-action=pick2]').click();
  expect(root.querySelector('a')).toBeTruthy();
  const wait = Promise.withResolvers();
  const pending = c.refresh(() => wait.promise);
  expect(root.querySelector('details,aside,a,layer-graph')).toBeNull();
  expect(root.textContent).not.toContain('Dependency audit');
  wait.resolve({
    ...p,
    pin: { ...p.pin, repository: 'a'.repeat(64) },
    snapshot: null,
    retain: true,
  });
  await pending;
  expect(root.textContent).toContain('Map unavailable.');
});
test('authorized stale snapshot survives a cycle with original provenance', async () => {
  const root = document.createElement('div');
  const c = refreshController(root);
  const p = fixture();
  await c.refresh(async () => p);
  const replacement = structuredClone(p);
  replacement.snapshot.stories[1].blocked_by = [3];
  replacement.pin.commit = replacement.snapshot.pin.commit = 'b'.repeat(40);
  await c.refresh(async () => ({ ...replacement, retain: true }));
  expect(root.textContent).toContain('Stale');
  expect(root.textContent).toContain(p.pin.commit);
});
test('a changed approved epic replaces the map and invalidates prior stale access', async () => {
  const root = document.createElement('div');
  const c = refreshController(root);
  const packet = fixture('nested-boundary');
  await c.refresh(async () => ({ ...packet, epic: 1 }));
  await c.refresh(async () => ({ ...packet, epic: 4 }));
  expect(root.textContent).toContain('Direct children of #4');
  root.querySelector('[data-action=pick5]').click();
  expect([...root.querySelectorAll('aside .link')].map((b) => b.textContent)).toEqual([
    '#4 Story 4',
    '#1 Story 1',
    '#6 Story 6',
  ]);
  await c.refresh(async () => ({ ...packet, epic: 1, retain: true, snapshot: null }));
  expect(root.textContent).toContain('Map unavailable.');
});

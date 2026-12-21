import { test, expect } from 'vitest';
import { fixture } from './fixtures.mjs';
import { admit, projectDependencyMap } from '../../src/dependency-projection';
import { mapView } from '../../src/dependency-view';
function show(name) {
  const root = document.createElement('div');
  document.body.replaceChildren(root);
  const map = projectDependencyMap(admit(fixture(name)), 1);
  mapView(
    root,
    map,
    undefined,
    () => {},
    (id) => showNested(id),
  );
  function showNested(id) {
    mapView(
      root,
      projectDependencyMap(map.snapshot, id),
      undefined,
      () => {},
      () => {},
    );
  }
  return root;
}
function click(text) {
  const b = [...document.querySelectorAll('button')].find((b) => b.textContent === text);
  b.focus();
  b.click();
}
test('selection, audit and focus after collapse', () => {
  const root = show('diamond');
  click('#2 Story 2');
  expect(root.querySelector('aside').textContent).toContain('#2 → #4 → #20');
  click('Focus #2');
  click('Expand downstream #2');
  click('Collapse downstream #2');
  expect(document.activeElement.textContent).toBe('Expand downstream #2');
  click('Overview');
  click('Text view');
  expect(root.textContent).toContain('#2 → #3');
  click('Hide #3');
  expect(root.textContent).toContain('Hidden paths');
});
test('nested navigation and gaps', () => {
  const root = show('nested-boundary');
  click('Open map #4');
  expect(root.textContent).toContain('Direct children of #4');
  const partial = show('partial-incoming');
  click('#2 Story 2');
  expect(partial.textContent).toContain('Incoming partial');
  expect(partial.textContent).toContain('Readiness withheld');
  expect(partial.textContent).toContain('#9 → #2');
});
test('draws one arrow per reduced declaration and keeps parallel nodes together', () => {
  const root = show('diamond');
  const drawing = root.querySelector('.map-scroll layer-graph');
  drawing.draw();
  expect(drawing.querySelectorAll('path')).toHaveLength(8);
  expect(drawing.querySelector('[data-node="3"]').parentElement).toBe(
    drawing.querySelector('[data-node="4"]').parentElement,
  );
});

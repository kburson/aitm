import type { Edge } from './dependency-projection.js';

// Only the drawing depends on layout. The same buttons and edge text
// remain usable when SVG or resize observation is unavailable.
export class LayerGraph extends HTMLElement {
  edges: Edge[] = [];
  observer?: ResizeObserver;
  connectedCallback() {
    this.draw();
    if (typeof ResizeObserver === 'undefined') return;
    this.observer = new ResizeObserver(() => this.draw());
    this.observer.observe(this);
    for (const node of this.querySelectorAll('[data-node]')) this.observer.observe(node);
  }
  disconnectedCallback() {
    this.observer?.disconnect();
  }
  draw() {
    const box = this.getBoundingClientRect();
    const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
    svg.setAttribute('aria-hidden', 'true');
    const rect = (i: number) =>
      this.querySelector('[data-node="' + i + '"]')!.getBoundingClientRect();
    for (const [a, b] of this.edges) {
      const start = rect(a),
        end = rect(b);
      const x = start.x + start.width / 2 - box.x,
        y = start.bottom - box.y;
      const u = end.x + end.width / 2 - box.x,
        v = end.top - box.y;
      const path = document.createElementNS(svg.namespaceURI, 'path');
      // Route long declarations past intervening layers in the outer gutter.
      const route =
        v - y > 100
          ? `V${y + 20} H8 V${v - 20} H${u} V${v - 3}`
          : `C${x} ${y + 30} ${u} ${v - 30} ${u} ${v - 3}`;
      path.setAttribute('d', `M${x} ${y} ${route} m-5 -7 l5 7 l5 -7`);
      svg.append(path);
    }
    this.querySelector('svg')?.remove();
    this.prepend(svg);
  }
}
if (!customElements.get('layer-graph')) customElements.define('layer-graph', LayerGraph);

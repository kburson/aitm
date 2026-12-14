export function el<K extends keyof HTMLElementTagNameMap>(
  tag: K, text = '', className = '',
): HTMLElementTagNameMap[K] {
  const node = document.createElement(tag);
  if (text) node.textContent = text;
  if (className) node.className = className;
  return node;
}

export function button(label: string, action: () => void, className = '') {
  const node = el('button', label, className);
  node.type = 'button';
  node.addEventListener('click', action);
  return node;
}

export function section(title: string) {
  const node = el('section');
  node.append(el('h3', title));
  return node;
}

export function readable(value: string) {
  return value.replace(/[_-]/g, ' ').replace(/^./, c => c.toUpperCase());
}

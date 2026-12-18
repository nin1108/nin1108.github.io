// 共通の小物: 行列計算・DOM 生成・トースト・ダイアログ・IndexedDB。

// ---------- 2D アフィン行列 [a, b, c, d, e, f] (x' = a*x + c*y + e, y' = b*x + d*y + f) ----------
export const I = () => [1, 0, 0, 1, 0, 0];
export function mul(m, n) {
  return [
    m[0] * n[0] + m[2] * n[1], m[1] * n[0] + m[3] * n[1],
    m[0] * n[2] + m[2] * n[3], m[1] * n[2] + m[3] * n[3],
    m[0] * n[4] + m[2] * n[5] + m[4], m[1] * n[4] + m[3] * n[5] + m[5],
  ];
}
export const T = (x, y) => [1, 0, 0, 1, x, y];
export const S = (sx, sy = sx) => [sx, 0, 0, sy, 0, 0];
export function R(deg) {
  const r = (deg * Math.PI) / 180, c = Math.cos(r), s = Math.sin(r);
  return [c, s, -s, c, 0, 0];
}
export function rotAbout(deg, x, y) { return mul(T(x, y), mul(R(deg), T(-x, -y))); }
export function apply(m, x, y) { return { x: m[0] * x + m[2] * y + m[4], y: m[1] * x + m[3] * y + m[5] }; }
export function inv(m) {
  const det = m[0] * m[3] - m[1] * m[2] || 1e-12;
  return [m[3] / det, -m[1] / det, -m[2] / det, m[0] / det, (m[2] * m[5] - m[3] * m[4]) / det, (m[1] * m[4] - m[0] * m[5]) / det];
}
export const det = (m) => m[0] * m[3] - m[1] * m[2];
export const angleOf = (dx, dy) => (Math.atan2(dy, dx) * 180) / Math.PI;
export function wrap180(a) { a = ((a + 180) % 360 + 360) % 360 - 180; return a; }
export const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
export const lerp = (a, b, t) => a + (b - a) * t;

// ---------- DOM ----------
export function h(tag, attrs = {}, ...kids) {
  const el = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs || {})) {
    if (v == null || v === false) continue;
    if (k.startsWith('on')) el.addEventListener(k.slice(2), v);
    else if (k === 'html') el.innerHTML = v;
    else if (k === 'class') el.className = v;
    else if (k === 'style' && typeof v === 'object') Object.assign(el.style, v);
    else if (v === true) el.setAttribute(k, '');
    else el.setAttribute(k, v);
  }
  for (const k of kids.flat()) if (k != null && k !== false) el.append(k.nodeType ? k : document.createTextNode(String(k)));
  return el;
}
export const $ = (s, r = document) => r.querySelector(s);

let toastTimer = 0;
export function toast(msg, ms = 2400) {
  const el = $('#toast');
  el.textContent = msg;
  el.classList.add('show');
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => el.classList.remove('show'), ms);
}

/** fields: [{key,label,type:'number'|'text'|'select'|'checkbox'|'color', value, options, min, max, step, unit}] */
export function dialog({ title, fields = [], body = null, okLabel = 'OK', cancelLabel = 'キャンセル', onInput = null }) {
  return new Promise((resolve) => {
    const back = h('div', { class: 'modal-back' });
    const form = h('form', { class: 'modal' }, h('h2', {}, title));
    const inputs = {};
    const grid = h('div', { class: 'fields' });
    for (const f of fields) {
      let input;
      if (f.type === 'select') {
        input = h('select', { name: f.key });
        for (const [v, l] of f.options) input.append(h('option', { value: v, selected: String(v) === String(f.value), disabled: !!(f.disabled && f.disabled.includes(v)) }, l));
      } else if (f.type === 'checkbox') input = h('input', { type: 'checkbox', name: f.key, checked: !!f.value });
      else if (f.type === 'color') input = h('input', { type: 'color', name: f.key, value: f.value });
      else if (f.type === 'number') input = h('input', { type: 'number', name: f.key, value: f.value, min: f.min, max: f.max, step: f.step ?? 'any', inputmode: 'decimal' });
      else input = h('input', { type: 'text', name: f.key, value: f.value ?? '' });
      inputs[f.key] = input;
      const lab = h('label', { class: 'field' + (f.type === 'checkbox' ? ' check' : '') });
      if (f.type === 'checkbox') lab.append(input, h('span', {}, f.label));
      else lab.append(h('span', {}, f.label), input, f.unit ? h('em', {}, f.unit) : '');
      grid.append(lab);
    }
    form.append(grid);
    if (body) form.append(body);
    const read = () => {
      const out = {};
      for (const [k, el] of Object.entries(inputs)) {
        if (el.type === 'checkbox') out[k] = el.checked;
        else if (el.type === 'number') out[k] = parseFloat(el.value);
        else out[k] = el.value;
      }
      return out;
    };
    const btns = h('div', { class: 'modal-buttons' });
    const close = (v) => { back.remove(); resolve(v); };
    if (cancelLabel) btns.append(h('button', { type: 'button', class: 'btn', onclick: () => close(null) }, cancelLabel));
    btns.append(h('button', { type: 'submit', class: 'btn primary' }, okLabel));
    form.append(btns);
    form.addEventListener('submit', (e) => { e.preventDefault(); close(read()); });
    form.addEventListener('keydown', (e) => { e.stopPropagation(); if (e.key === 'Escape') close(null); });
    if (onInput) { form.addEventListener('input', () => onInput(read(), inputs)); onInput(read(), inputs); }
    back.addEventListener('pointerdown', (e) => { if (e.target === back) close(null); });
    back.append(form);
    document.body.append(back);
  });
}
export function confirmDialog(title, message, okLabel = 'OK') {
  return dialog({ title, body: h('p', { class: 'msg' }, message), okLabel }).then((r) => !!r);
}

// ---------- IndexedDB ----------
function openDB(name) {
  return new Promise((res, rej) => {
    const r = indexedDB.open(name, 1);
    r.onupgradeneeded = () => r.result.createObjectStore('kv');
    r.onsuccess = () => res(r.result);
    r.onerror = () => rej(r.error);
  });
}
export async function kvSet(db, key, value) {
  const d = await openDB(db);
  return new Promise((res, rej) => {
    const tx = d.transaction('kv', 'readwrite');
    tx.objectStore('kv').put(value, key);
    tx.oncomplete = () => res();
    tx.onerror = () => rej(tx.error);
  });
}
export async function kvGet(db, key) {
  const d = await openDB(db);
  return new Promise((res, rej) => {
    const q = d.transaction('kv', 'readonly').objectStore('kv').get(key);
    q.onsuccess = () => res(q.result);
    q.onerror = () => rej(q.error);
  });
}
export async function kvDel(db, key) {
  const d = await openDB(db);
  return new Promise((res) => {
    const tx = d.transaction('kv', 'readwrite');
    tx.objectStore('kv').delete(key);
    tx.oncomplete = () => res();
    tx.onerror = () => res();
  });
}

export function download(blob, name) {
  const url = URL.createObjectURL(blob);
  const a = h('a', { href: url, download: name });
  document.body.append(a);
  a.click();
  a.remove();
  setTimeout(() => URL.revokeObjectURL(url), 15000);
}
export function loadImage(src) {
  return new Promise((res, rej) => {
    const img = new Image();
    img.onload = () => res(img);
    img.onerror = () => rej(new Error('画像を読み込めませんでした'));
    img.src = src;
  });
}
export function readDataURL(file) {
  return new Promise((res, rej) => {
    const r = new FileReader();
    r.onload = () => res(r.result);
    r.onerror = () => rej(r.error);
    r.readAsDataURL(file);
  });
}
export function pickFile(accept) {
  return new Promise((resolve) => {
    const inp = h('input', { type: 'file', accept });
    inp.onchange = () => resolve(inp.files[0] || null);
    inp.click();
  });
}

// 共通の状態・イベント・履歴・スタイル変換などの土台。
export const paper = window.paper;
const { Color, Point, Layer, Group, Path, CompoundPath, PointText, Raster } = paper;

const listeners = new Map();
export function on(evt, fn) {
  if (!listeners.has(evt)) listeners.set(evt, new Set());
  listeners.get(evt).add(fn);
  return () => listeners.get(evt).delete(fn);
}
export function emit(evt, arg) {
  const set = listeners.get(evt);
  if (set) for (const fn of [...set]) fn(arg);
}

export const LAYER_COLORS = ['#4f8cff', '#ff4f4f', '#3fc26a', '#3f8cff', '#ff7ad9', '#ffb43f', '#9b6bff', '#3fd2d2'];
export const UNITS = { px: 1, pt: 1, mm: 72 / 25.4, cm: 720 / 25.4, in: 72 };
export const FONT_FAMILIES = [
  'sans-serif', 'serif', 'monospace',
  'Hiragino Sans', 'Hiragino Mincho ProN', 'Yu Gothic', 'Yu Mincho', 'Meiryo',
  'Noto Sans JP', 'Noto Serif JP', 'BIZ UDPGothic', 'BIZ UDPMincho', 'Abashiri Mincho',
  'Arial', 'Helvetica', 'Georgia', 'Times New Roman', 'Courier New', 'Verdana', 'Impact',
];

export const state = {
  tool: 'select',
  selection: [],
  segSel: new Set(),
  isolated: null,
  focus: 'fill',
  style: defaultStyle(),
  text: { fontFamily: 'sans-serif', fontSize: 36, fontWeight: 'normal', leading: 0, justification: 'left' },
  artboard: { x: 0, y: 0, width: 1280, height: 720, background: '#ffffff' },
  units: 'px',
  docName: '名称未設定',
  dirty: false,
  view: { rulers: true, grid: false, snapGrid: false, smartGuides: true, outline: false, gridSize: 20, nudge: 1 },
  hover: null,
  overlay: null,
};

export function defaultStyle() {
  return {
    fill: { type: 'solid', color: '#ffffff', alpha: 1 },
    stroke: { type: 'solid', color: '#000000', alpha: 1 },
    strokeWidth: 1, strokeCap: 'butt', strokeJoin: 'miter', miterLimit: 10, dashArray: [],
  };
}

// ---------- 描画要求 ----------
let renderQueued = false;
export function requestRender() {
  if (renderQueued) return;
  renderQueued = true;
  requestAnimationFrame(() => {
    renderQueued = false;
    emit('render');
  });
}

// ---------- アイテム補助 ----------
export function isLayer(item) { return item instanceof Layer; }
export function itemLocked(item) {
  for (let it = item; it; it = it.parent) if (it.locked) return true;
  return false;
}
export function itemHidden(item) {
  for (let it = item; it; it = it.parent) if (!it.visible) return true;
  return false;
}
export function isEditable(item) { return item && !itemLocked(item) && !itemHidden(item); }
export function isScopeParent(p) { return state.isolated ? p === state.isolated : isLayer(p); }

/** 選択ツールで選ぶ単位 (レイヤー直下 / 分離中グループ直下) まで遡る */
export function topSelectable(item) {
  let it = item;
  while (it && it.parent && !isScopeParent(it.parent)) it = it.parent;
  if (!it || !it.parent) return null;
  return it;
}
export function isDescendantOf(item, ancestor) {
  for (let it = item.parent; it; it = it.parent) if (it === ancestor) return true;
  return false;
}
export function scopeItems() {
  if (state.isolated) return state.isolated.children.slice();
  const out = [];
  for (const l of paper.project.layers) out.push(...l.children);
  return out;
}
export function selectableScopeItems() { return scopeItems().filter(isEditable); }

export function insertTarget() {
  if (state.isolated && state.isolated.parent) return state.isolated;
  let l = paper.project.activeLayer;
  if (!l || !l.parent) l = paper.project.layers[paper.project.layers.length - 1] || newLayer();
  return l;
}
export function addItem(item) {
  const target = insertTarget();
  if (itemLocked(target) || itemHidden(target)) toast('ロックまたは非表示のレイヤーには描画できません');
  target.addChild(item);
  return item;
}

export function newLayer(name) {
  const n = paper.project.layers.length;
  const layer = new Layer({ name: name || `レイヤー ${n + 1}` });
  layer.data.color = LAYER_COLORS[n % LAYER_COLORS.length];
  layer.activate();
  return layer;
}
export function layerOf(item) {
  for (let it = item; it; it = it.parent) if (isLayer(it)) return it;
  return null;
}
export function selColor(item) {
  const l = layerOf(item);
  return (l && l.data.color) || LAYER_COLORS[0];
}

export function leafPaths(item, out = []) {
  if (item instanceof Path) out.push(item);
  else if (item.children) for (const c of item.children) leafPaths(c, out);
  return out;
}
/** パスと複合パスを単位として列挙 (複合パスの中には入らない) */
export function shapeLeaves(item, out = []) {
  if (item instanceof Path || item instanceof CompoundPath) out.push(item);
  else if (item.children) for (const c of item.children) shapeLeaves(c, out);
  return out;
}
export function isShape(item) { return item instanceof Path || item instanceof CompoundPath; }

// ---------- 選択 ----------
export function setSelection(items, { keepSegs = false } = {}) {
  const uniq = [];
  for (const it of items) if (it && it.parent && !uniq.includes(it)) uniq.push(it);
  state.selection = uniq;
  if (!keepSegs) state.segSel = new Set();
  emit('selection');
  requestRender();
}
export function clearSelection() { setSelection([]); }
export function pruneSelection() {
  const before = state.selection.length;
  state.selection = state.selection.filter((it) => it.parent && it.project);
  for (const s of [...state.segSel]) if (!s.path || !s.path.parent) state.segSel.delete(s);
  if (before !== state.selection.length) emit('selection');
}
export function selectionBounds(items = state.selection) {
  let b = null;
  for (const it of items) {
    const ib = it.bounds;
    if (!ib || !isFinite(ib.width)) continue;
    b = b ? b.unite(ib) : ib.clone();
  }
  return b;
}
/** 重ね順 (下→上) に並べた選択アイテム */
export function sortByZ(items) {
  const order = new Map();
  let i = 0;
  const walk = (it) => { order.set(it, i++); if (it.children) it.children.forEach(walk); };
  paper.project.layers.forEach(walk);
  return items.slice().sort((a, b) => (order.get(a) ?? 0) - (order.get(b) ?? 0));
}

// ---------- ヒットテスト ----------
export function hitTest(point, opts = {}) {
  const tol = (opts.tolerance ?? 5) / paper.view.zoom;
  const res = paper.project.hitTest(point, {
    fill: true, stroke: true, segments: !!opts.segments, handles: !!opts.handles, curves: !!opts.curves,
    tolerance: tol,
    match: (h) => isEditable(h.item) && !(opts.exclude && opts.exclude(h.item)) && (!opts.match || opts.match(h)),
  });
  return res;
}
/** 選択ツールでクリックしたときに選ばれるアイテム */
export function pickItem(point) {
  const h = hitTest(point);
  if (!h) return null;
  let it = h.item;
  if (it instanceof Path && it.parent instanceof CompoundPath) it = it.parent;
  return topSelectable(it);
}

// ---------- ペイント (塗り/線) 変換 ----------
export function hexOf(c) {
  const r = Math.round(c.red * 255), g = Math.round(c.green * 255), b = Math.round(c.blue * 255);
  return '#' + [r, g, b].map((v) => v.toString(16).padStart(2, '0')).join('');
}
export function paintFromColor(color, item) {
  if (!color) return { type: 'none' };
  if (color.type === 'gradient') {
    const stops = color.gradient.stops.map((s) => ({ color: hexOf(s.color), alpha: s.color.alpha, offset: s.offset ?? 0 }));
    const radial = !!color.gradient.radial;
    let angle = 0;
    if (color.origin && color.destination) {
      const v = color.destination.subtract(color.origin);
      angle = Math.round(Math.atan2(v.y, v.x) * 180 / Math.PI);
    }
    return { type: radial ? 'radial' : 'linear', stops, angle };
  }
  const rgb = color.type === 'rgb' ? color : color.convert('rgb');
  return { type: 'solid', color: hexOf(rgb), alpha: color.alpha };
}
export function colorFromPaint(paint, item) {
  if (!paint || paint.type === 'none') return null;
  if (paint.type === 'solid') {
    const c = new Color(paint.color);
    c.alpha = paint.alpha ?? 1;
    return c;
  }
  const stops = (paint.stops || []).map((s) => {
    const c = new Color(s.color);
    c.alpha = s.alpha ?? 1;
    return new paper.GradientStop(c, s.offset);
  });
  const b = item && item.bounds && item.bounds.width ? item.bounds : new paper.Rectangle(0, 0, 100, 100);
  const center = b.center;
  if (paint.type === 'radial') {
    const r = Math.max(b.width, b.height) / 2 || 50;
    return new Color({ gradient: { stops, radial: true }, origin: center, destination: center.add([r, 0]) });
  }
  const a = (paint.angle || 0) * Math.PI / 180;
  const dir = new Point(Math.cos(a), Math.sin(a));
  const half = Math.abs(dir.x) * b.width / 2 + Math.abs(dir.y) * b.height / 2 || 50;
  return new Color({ gradient: { stops, radial: false }, origin: center.subtract(dir.multiply(half)), destination: center.add(dir.multiply(half)) });
}
export function paintCss(paint) {
  if (!paint || paint.type === 'none') return 'linear-gradient(transparent, transparent)';
  const rgba = (hex, a) => {
    const n = parseInt(hex.slice(1), 16);
    return `rgba(${(n >> 16) & 255},${(n >> 8) & 255},${n & 255},${a ?? 1})`;
  };
  if (paint.type === 'solid') { const c = rgba(paint.color, paint.alpha); return `linear-gradient(${c}, ${c})`; }
  const st = paint.stops.map((s) => `${rgba(s.color, s.alpha)} ${Math.round(s.offset * 100)}%`).join(',');
  return paint.type === 'radial' ? `radial-gradient(circle, ${st})` : `linear-gradient(${(paint.angle || 0) + 90}deg, ${st})`;
}
export function samePaint(a, b) { return JSON.stringify(a) === JSON.stringify(b); }

/** アイテムの見た目を読み取る (グループは最初の葉) */
export function readStyle(item) {
  let src = item;
  while (src && src.children && src.children.length && !(src instanceof CompoundPath)) {
    src = src.children.find((c) => !c.clipMask) || src.children[0];
  }
  if (!src) return null;
  return {
    fill: paintFromColor(src.fillColor, src),
    stroke: paintFromColor(src.strokeColor, src),
    strokeWidth: src.strokeWidth ?? 0,
    strokeCap: src.strokeCap || 'butt',
    strokeJoin: src.strokeJoin || 'miter',
    miterLimit: src.miterLimit ?? 10,
    dashArray: (src.dashArray || []).slice(),
  };
}
/** 見た目をアイテム (グループなら葉すべて) に適用 */
export function applyStyle(item, patch) {
  if (item instanceof Raster) return;
  if (item instanceof Group || item instanceof Layer) {
    for (const c of item.children) if (!c.clipMask) applyStyle(c, patch);
    return;
  }
  if ('fill' in patch) item.fillColor = colorFromPaint(patch.fill, item);
  if ('stroke' in patch) item.strokeColor = colorFromPaint(patch.stroke, item);
  if ('strokeWidth' in patch) item.strokeWidth = patch.strokeWidth;
  if ('strokeCap' in patch) item.strokeCap = patch.strokeCap;
  if ('strokeJoin' in patch) item.strokeJoin = patch.strokeJoin;
  if ('miterLimit' in patch) item.miterLimit = patch.miterLimit;
  if ('dashArray' in patch) item.dashArray = patch.dashArray;
}
export function styleForNew(kind) {
  const s = state.style;
  const out = {
    fill: kind === 'open' ? { type: 'none' } : s.fill,
    stroke: s.stroke, strokeWidth: s.strokeWidth, strokeCap: s.strokeCap,
    strokeJoin: s.strokeJoin, miterLimit: s.miterLimit, dashArray: s.dashArray,
  };
  return out;
}

// ---------- 履歴 (取り消し/やり直し) ----------
const history = { stack: [], index: -1, limit: 80 };
function indexPath(item) {
  const p = [];
  for (let it = item; it && it.parent; it = it.parent) p.unshift(it.index);
  if (item) {
    let top = item;
    while (top.parent) top = top.parent;
    if (isLayer(top)) p.unshift(top.index);
  }
  return p;
}
function resolvePath(p) {
  let it = paper.project.layers[p[0]];
  for (let i = 1; it && i < p.length; i++) it = it.children && it.children[p[i]];
  return it || null;
}
export function snapshot() {
  return {
    json: paper.project.exportJSON({ asString: true }),
    artboard: { ...state.artboard },
    units: state.units,
    active: paper.project.activeLayer ? paper.project.activeLayer.index : 0,
    sel: state.selection.map(indexPath),
    iso: state.isolated ? indexPath(state.isolated) : null,
  };
}
export function restore(snap, { keepSel = true } = {}) {
  paper.project.clear();
  paper.project.importJSON(snap.json);
  if (!paper.project.layers.length) newLayer();
  paper.project.layers.forEach((l, i) => { if (!l.data.color) l.data.color = LAYER_COLORS[i % LAYER_COLORS.length]; });
  Object.assign(state.artboard, snap.artboard);
  if (snap.units) state.units = snap.units;
  const al = paper.project.layers[snap.active] || paper.project.layers[paper.project.layers.length - 1];
  al.activate();
  state.isolated = snap.iso ? resolvePath(snap.iso) : null;
  state.selection = keepSel ? (snap.sel || []).map(resolvePath).filter(Boolean) : [];
  state.segSel = new Set();
  emit('selection');
  emit('doc');
  requestRender();
}
export function commit(label = '') {
  history.stack.length = history.index + 1;
  history.stack.push({ label, snap: snapshot() });
  if (history.stack.length > history.limit) history.stack.shift();
  history.index = history.stack.length - 1;
  state.dirty = true;
  emit('doc');
  emit('history');
  requestRender();
}
export function resetHistory() {
  history.stack = [{ label: '開始', snap: snapshot() }];
  history.index = 0;
  emit('history');
}
export function canUndo() { return history.index > 0; }
export function canRedo() { return history.index < history.stack.length - 1; }
export function undo() {
  if (!canUndo()) return;
  history.index--;
  restore(history.stack[history.index].snap);
  emit('history');
}
export function redo() {
  if (!canRedo()) return;
  history.index++;
  restore(history.stack[history.index].snap);
  emit('history');
}
export function historyLabel(dir) {
  const e = dir < 0 ? history.stack[history.index] : history.stack[history.index + 1];
  return e ? e.label : '';
}

// ---------- 単位・数値 ----------
export function toUnit(px) { return px / UNITS[state.units]; }
export function fromUnit(v) { return v * UNITS[state.units]; }
export function fmt(n, d = 2) {
  if (!isFinite(n)) return '';
  const s = (Math.round(n * 10 ** d) / 10 ** d).toFixed(d);
  return s.replace(/\.?0+$/, '') || '0';
}
/** "100+20", "50%" (基準値に対する割合) のような入力を数値化 */
export function evalNumber(text, base) {
  const t = String(text).trim().replace(/[０-９]/g, (c) => String.fromCharCode(c.charCodeAt(0) - 0xfee0))
    .replace(/[＋]/g, '+').replace(/[－ー]/g, '-').replace(/[×＊]/g, '*').replace(/[÷／]/g, '/').replace(/[．]/g, '.')
    .replace(/(px|pt|mm|cm|in)$/i, '');
  if (/^-?\d*\.?\d+%$/.test(t) && base != null) return base * parseFloat(t) / 100;
  if (!/^[\d+\-*/().\s]+$/.test(t)) return NaN;
  try {
    const v = Function(`"use strict";return (${t});`)();
    return typeof v === 'number' && isFinite(v) ? v : NaN;
  } catch { return NaN; }
}

// ---------- トースト ----------
let toastTimer = 0;
export function toast(msg, ms = 2200) {
  const el = document.getElementById('toast');
  if (!el) return;
  el.textContent = msg;
  el.classList.add('show');
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => el.classList.remove('show'), ms);
}

export function uid() { return Math.random().toString(36).slice(2, 10); }
export { Color, Point, Layer, Group, Path, CompoundPath, PointText, Raster };

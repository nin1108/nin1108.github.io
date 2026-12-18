// 新規作成・開く・保存・配置・書き出し・自動保存。
import {
  paper, state, emit, commit, resetHistory, setSelection, clearSelection, newLayer, toast, addItem,
  snapshot, restore, LAYER_COLORS, Group, Raster, isLayer,
} from './core.js';
import { fitArtboard } from './render.js';
import * as ops from './ops.js';

const FORMAT = 'vector-studio';

// ---------- ドキュメント ----------
export function newDocument({ width = 1280, height = 720, units = 'px', name = '名称未設定', background = '#ffffff' } = {}) {
  paper.project.clear();
  state.isolated = null;
  state.artboard = { x: 0, y: 0, width, height, background };
  state.units = units;
  state.docName = name;
  fileHandle = null;
  newLayer('レイヤー 1');
  clearSelection();
  resetHistory();
  state.dirty = false;
  fitArtboard();
  emit('doc');
  emit('artboard');
}

export function serialize() {
  const s = snapshot();
  return JSON.stringify({ format: FORMAT, version: 1, name: state.docName, artboard: s.artboard, units: s.units, active: s.active, project: s.json });
}
export function loadSerialized(text, { fit = true } = {}) {
  const data = JSON.parse(text);
  if (data.format !== FORMAT) throw new Error('対応していない形式です');
  state.docName = data.name || '名称未設定';
  restore({ json: data.project, artboard: data.artboard, units: data.units, active: data.active ?? 0, sel: [], iso: null }, { keepSel: false });
  resetHistory();
  state.dirty = false;
  if (fit) fitArtboard();
  emit('artboard');
}

// ---------- 自動保存 (IndexedDB) ----------
function idb() {
  return new Promise((res, rej) => {
    const r = indexedDB.open('vector-studio', 1);
    r.onupgradeneeded = () => r.result.createObjectStore('kv');
    r.onsuccess = () => res(r.result);
    r.onerror = () => rej(r.error);
  });
}
async function kvSet(key, value) {
  const db = await idb();
  return new Promise((res, rej) => {
    const tx = db.transaction('kv', 'readwrite');
    tx.objectStore('kv').put(value, key);
    tx.oncomplete = () => res();
    tx.onerror = () => rej(tx.error);
  });
}
async function kvGet(key) {
  const db = await idb();
  return new Promise((res, rej) => {
    const tx = db.transaction('kv', 'readonly');
    const q = tx.objectStore('kv').get(key);
    q.onsuccess = () => res(q.result);
    q.onerror = () => rej(q.error);
  });
}
let autosaveTimer = 0;
export function scheduleAutosave() {
  clearTimeout(autosaveTimer);
  autosaveTimer = setTimeout(() => {
    try { kvSet('autosave', serialize()).catch(() => {}); } catch { /* noop */ }
  }, 1200);
}
export async function restoreAutosave() {
  try {
    const text = await kvGet('autosave');
    if (!text) return false;
    loadSerialized(text);
    return true;
  } catch (e) {
    console.warn(e);
    return false;
  }
}

// ---------- ファイル選択 ----------
function pickFile(accept, multiple = false) {
  return new Promise((resolve) => {
    const inp = document.createElement('input');
    inp.type = 'file';
    inp.accept = accept;
    inp.multiple = multiple;
    inp.onchange = () => resolve([...inp.files]);
    inp.click();
  });
}
function readText(file) { return file.text(); }
function readDataURL(file) {
  return new Promise((res, rej) => {
    const r = new FileReader();
    r.onload = () => res(r.result);
    r.onerror = () => rej(r.error);
    r.readAsDataURL(file);
  });
}
const baseName = (n) => n.replace(/\.[^.]+$/, '').replace(/\.vsd$/, '');

export async function openFile() {
  const [file] = await pickFile('.json,.svg,image/svg+xml,image/png,image/jpeg,image/webp,image/gif');
  if (!file) return;
  await openFileObject(file);
}
export async function openFileObject(file) {
  try {
    if (/\.json$/i.test(file.name) || file.type === 'application/json') {
      loadSerialized(await readText(file));
      state.docName = baseName(file.name);
      emit('doc');
      toast(`「${file.name}」を開きました`);
    } else if (/\.svg$/i.test(file.name) || file.type === 'image/svg+xml') {
      const text = await readText(file);
      openSVGText(text, baseName(file.name));
    } else if (file.type.startsWith('image/')) {
      const url = await readDataURL(file);
      const img = await loadImage(url);
      newDocument({ width: img.naturalWidth, height: img.naturalHeight, name: baseName(file.name) });
      const r = new Raster({ source: url, insert: false });
      await rasterReady(r);
      r.position = new paper.Point(img.naturalWidth / 2, img.naturalHeight / 2);
      addItem(r);
      resetHistory();
      paper.view.requestUpdate();
    } else toast('対応していないファイルです');
  } catch (e) {
    console.error(e);
    toast('ファイルを開けませんでした: ' + e.message, 4000);
  }
}
function svgSize(text) {
  const doc = new DOMParser().parseFromString(text, 'image/svg+xml');
  const svg = doc.documentElement;
  const vb = (svg.getAttribute('viewBox') || '').split(/[\s,]+/).map(Number);
  const num = (v) => { const n = parseFloat(v); return isFinite(n) ? n : null; };
  let w = num(svg.getAttribute('width')), h = num(svg.getAttribute('height'));
  if (vb.length === 4 && vb.every(isFinite)) { w = vb[2]; h = vb[3]; return { x: vb[0], y: vb[1], w, h }; }
  return { x: 0, y: 0, w, h };
}
export function openSVGText(text, name) {
  const size = svgSize(text);
  const item = paper.project.importSVG(text, { expandShapes: true, insert: false });
  if (!item) throw new Error('SVG を読み込めませんでした');
  const b = item.bounds;
  const w = size.w || Math.ceil(b.right) || 800, h = size.h || Math.ceil(b.bottom) || 600;
  newDocument({ width: Math.round(w), height: Math.round(h), name });
  state.artboard.x = size.x || 0;
  state.artboard.y = size.y || 0;
  const layer = paper.project.activeLayer;
  unwrapInto(item, layer);
  resetHistory();
  fitArtboard();
  emit('doc');
}
function unwrapInto(item, layer) {
  // 最上位の <svg> グループとクリップ用の矩形をほどいてレイヤーへ
  let g = item;
  while (g instanceof Group && !g.clipped && g.children.length === 1 && g.children[0] instanceof Group && !g.children[0].clipped) g = g.children[0];
  if (g instanceof Group && g.clipped && g.children.length >= 2 && g.children[0].bounds) {
    // importSVG が付ける viewBox のクリップを外す
    const kids = g.removeChildren();
    kids.shift();
    if (kids.length === 1 && kids[0] instanceof Group && !kids[0].clipped) layer.addChildren(kids[0].removeChildren());
    else layer.addChildren(kids);
  } else if (g instanceof Group && !g.clipped) layer.addChildren(g.removeChildren());
  else layer.addChild(g);
}

export async function placeFile() {
  const files = await pickFile('.svg,image/svg+xml,image/png,image/jpeg,image/webp,image/gif', true);
  for (const f of files) await placeFileObject(f);
}
export async function placeFileObject(file, at) {
  try {
    if (/\.svg$/i.test(file.name) || file.type === 'image/svg+xml') {
      placeSVGText(await readText(file), at);
    } else if (file.type.startsWith('image/')) {
      await placeImageURL(await readDataURL(file), at);
    } else if (/\.json$/i.test(file.name)) {
      await openFileObject(file);
    } else toast('対応していないファイルです');
  } catch (e) {
    console.error(e);
    toast('配置できませんでした: ' + e.message, 4000);
  }
}
export function placeSVGText(text, at) {
  const item = paper.project.importSVG(text, { expandShapes: true, insert: false });
  if (!item) return;
  let it = item;
  if (it instanceof Group && it.clipped && it.children.length >= 2) {
    const kids = it.removeChildren();
    kids.shift();
    it = new Group({ children: kids, insert: false });
  }
  addItem(it);
  it.position = at || paper.view.center;
  setSelection([it]);
  commit('配置');
}
function loadImage(url) {
  return new Promise((res, rej) => {
    const img = new Image();
    img.onload = () => res(img);
    img.onerror = () => rej(new Error('画像を読み込めませんでした'));
    img.src = url;
  });
}
function rasterReady(r) {
  return new Promise((res) => { if (r.loaded) res(); else r.onLoad = () => res(); });
}
export async function placeImageURL(url, at) {
  await loadImage(url);
  const r = new Raster({ source: url, insert: false });
  await rasterReady(r);
  const a = state.artboard;
  const maxW = a.width * 0.9, maxH = a.height * 0.9;
  const s = Math.min(1, maxW / r.width, maxH / r.height);
  if (s < 1) r.scale(s);
  addItem(r);
  r.position = at || paper.view.center;
  setSelection([r]);
  commit('画像を配置');
}

// ---------- 保存 ----------
let fileHandle = null;
export async function saveDocument(saveAs = false) {
  const text = serialize();
  const name = `${state.docName || '名称未設定'}.json`;
  if (window.showSaveFilePicker && window.isSecureContext) {
    try {
      if (!fileHandle || saveAs) {
        fileHandle = await window.showSaveFilePicker({ suggestedName: name, types: [{ description: 'ベクタースタジオ ドキュメント', accept: { 'application/json': ['.json'] } }] });
        state.docName = baseName(fileHandle.name);
      }
      const w = await fileHandle.createWritable();
      await w.write(text);
      await w.close();
      state.dirty = false;
      emit('doc');
      toast('保存しました');
      return;
    } catch (e) {
      if (e && e.name === 'AbortError') return;
      console.warn(e);
    }
  }
  download(new Blob([text], { type: 'application/json' }), name);
  state.dirty = false;
  emit('doc');
}
export function download(blob, name) {
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = name;
  document.body.appendChild(a);
  a.click();
  a.remove();
  setTimeout(() => URL.revokeObjectURL(url), 10000);
}

// ---------- 書き出し ----------
function exportRect(area) {
  const a = state.artboard;
  if (area === 'selection' && state.selection.length) {
    let b = null;
    for (const it of state.selection) b = b ? b.unite(it.strokeBounds) : it.strokeBounds.clone();
    return b;
  }
  return new paper.Rectangle(a.x, a.y, a.width, a.height);
}
function withOnly(items, fn) {
  // 選択範囲の書き出し時は、ほかのアイテムを一時的に隠す
  if (!items) return fn();
  const hidden = [];
  const keep = new Set();
  for (const it of items) for (let p = it; p; p = p.parent) keep.add(p);
  const walk = (it) => {
    if (items.includes(it)) return;
    if (!keep.has(it)) { if (it.visible) { it.visible = false; hidden.push(it); } return; }
    if (it.children) it.children.forEach(walk);
  };
  paper.project.layers.forEach(walk);
  try { return fn(); } finally { for (const it of hidden) it.visible = true; }
}
export function svgString({ area = 'artboard', background = false } = {}) {
  const r = exportRect(area);
  const items = area === 'selection' && state.selection.length ? state.selection.slice() : null;
  return withOnly(items, () => {
    const svg = paper.project.exportSVG({ asString: false, bounds: r, precision: 3 });
    svg.setAttribute('xmlns', 'http://www.w3.org/2000/svg');
    svg.setAttribute('xmlns:xlink', 'http://www.w3.org/1999/xlink');
    svg.setAttribute('viewBox', `0 0 ${fmtN(r.width)} ${fmtN(r.height)}`);
    svg.setAttribute('width', fmtN(r.width));
    svg.setAttribute('height', fmtN(r.height));
    // 非表示のレイヤー・オブジェクトは書き出さず、編集用の属性も取り除く
    svg.querySelectorAll('[visibility="hidden"]').forEach((n) => n.remove());
    svg.querySelectorAll('[data-paper-data],[data-paper-layer]').forEach((n) => {
      n.removeAttribute('data-paper-data');
      n.removeAttribute('data-paper-layer');
    });
    svg.querySelectorAll('[id]').forEach((n) => n.setAttribute('id', n.getAttribute('id').replace(/\s+/g, '_')));
    if (background && state.artboard.background !== 'transparent') {
      const bg = document.createElementNS('http://www.w3.org/2000/svg', 'rect');
      bg.setAttribute('width', '100%');
      bg.setAttribute('height', '100%');
      bg.setAttribute('fill', state.artboard.background);
      svg.insertBefore(bg, svg.firstChild);
    }
    return '<?xml version="1.0" encoding="UTF-8"?>\n' + new XMLSerializer().serializeToString(svg);
  });
}
function fmtN(n) { return String(Math.round(n * 1000) / 1000); }

export function renderToCanvas({ area = 'artboard', scale = 1, background = true } = {}) {
  const r = exportRect(area);
  const w = Math.max(1, Math.round(r.width * scale)), h = Math.max(1, Math.round(r.height * scale));
  if (w * h > 268e6) throw new Error('画像が大きすぎます。倍率を下げてください');
  const c = document.createElement('canvas');
  c.width = w;
  c.height = h;
  const ctx = c.getContext('2d');
  if (background && state.artboard.background !== 'transparent') {
    ctx.fillStyle = state.artboard.background || '#fff';
    ctx.fillRect(0, 0, w, h);
  }
  const items = area === 'selection' && state.selection.length ? state.selection.slice() : null;
  withOnly(items, () => {
    const m = new paper.Matrix(scale, 0, 0, scale, -r.x * scale, -r.y * scale);
    paper.project.draw(ctx, m, scale, paper.view);
  });
  return c;
}

export async function exportAs({ format, scale = 1, area = 'artboard', background = true, quality = 0.92 }) {
  const name = state.docName || '名称未設定';
  try {
    if (format === 'svg') {
      download(new Blob([svgString({ area, background })], { type: 'image/svg+xml' }), `${name}.svg`);
    } else if (format === 'png' || format === 'jpeg' || format === 'webp') {
      const c = renderToCanvas({ area, scale, background: format === 'jpeg' ? true : background });
      if (format === 'jpeg' && state.artboard.background === 'transparent') {
        const c2 = document.createElement('canvas');
        c2.width = c.width; c2.height = c.height;
        const x = c2.getContext('2d');
        x.fillStyle = '#fff'; x.fillRect(0, 0, c.width, c.height); x.drawImage(c, 0, 0);
        return exportBlob(c2, format, quality, name);
      }
      return exportBlob(c, format, quality, name);
    } else if (format === 'pdf') {
      printPDF({ area, background });
    }
  } catch (e) {
    console.error(e);
    toast('書き出しに失敗しました: ' + e.message, 4000);
  }
}
function exportBlob(c, format, quality, name) {
  return new Promise((res) => c.toBlob((b) => {
    if (b) download(b, `${name}.${format === 'jpeg' ? 'jpg' : format}`);
    else toast('書き出しに失敗しました');
    res();
  }, `image/${format}`, quality));
}
function printPDF({ area, background }) {
  const r = exportRect(area);
  const svg = svgString({ area, background }).replace(/^<\?xml[^>]*>\s*/, '')
    .replace(/<svg([^>]*?)width="[^"]*"([^>]*?)height="[^"]*"/, `<svg$1width="${r.width}pt"$2height="${r.height}pt"`);
  const iframe = document.createElement('iframe');
  iframe.style.cssText = 'position:fixed;right:0;bottom:0;width:0;height:0;border:0;';
  document.body.appendChild(iframe);
  const doc = iframe.contentDocument;
  doc.open();
  doc.write(`<!doctype html><html><head><meta charset="utf-8"><title>${escapeHTML(state.docName)}</title><style>
    @page { size: ${r.width}pt ${r.height}pt; margin: 0; }
    html,body{margin:0;padding:0;} svg{display:block;width:${r.width}pt;height:${r.height}pt;}
    @font-face{font-family:"Abashiri Mincho";src:url("${new URL('../editor/fonts/AbashiriMincho.woff2', location.href.replace(/[^/]*$/, ''))}") format("woff2");}
  </style></head><body>${svg}</body></html>`);
  doc.close();
  toast('印刷画面で「PDF に保存」を選んでください', 4000);
  setTimeout(() => {
    iframe.contentWindow.focus();
    iframe.contentWindow.print();
    setTimeout(() => iframe.remove(), 60000);
  }, 400);
}
function escapeHTML(s) { return String(s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c])); }

// ---------- ピクトアニメへ渡す ----------
/** 選択範囲 (なければアートボード) を透過 PNG にして、ピクトアニメで開く */
export async function sendToAnime() {
  const area = state.selection.length ? 'selection' : 'artboard';
  const r = exportRect(area);
  const scale = Math.min(4, 1000 / Math.max(r.width, r.height, 1));
  try {
    const c = renderToCanvas({ area, scale, background: false });
    await kvSet('handoff', c.toDataURL('image/png'));
    const w = window.open('anime/?from=studio', '_blank');
    if (!w) location.href = 'anime/?from=studio';
  } catch (e) {
    toast('ピクトアニメに送れませんでした: ' + e.message, 4000);
  }
}

// ---------- ドラッグ＆ドロップ・貼り付け ----------
export function initDropAndPaste(stage) {
  stage.addEventListener('dragover', (e) => { e.preventDefault(); stage.classList.add('drop'); });
  stage.addEventListener('dragleave', () => stage.classList.remove('drop'));
  stage.addEventListener('drop', async (e) => {
    e.preventDefault();
    stage.classList.remove('drop');
    const r = stage.getBoundingClientRect();
    const at = paper.view.viewToProject(new paper.Point(e.clientX - r.left, e.clientY - r.top));
    for (const f of e.dataTransfer.files) await placeFileObject(f, at);
  });
  document.addEventListener('paste', async (e) => {
    const t = e.target;
    if (t && (t.tagName === 'INPUT' || t.tagName === 'TEXTAREA' || t.isContentEditable)) return;
    pasteHandled = true;
    const dt = e.clipboardData;
    if (!dt) return ops.paste('center');
    const file = [...dt.files].find((f) => f.type.startsWith('image/'));
    if (file) { e.preventDefault(); return placeFileObject(file); }
    const text = dt.getData('text/plain');
    if (text && /^\s*(<\?xml[^>]*>\s*)?<svg[\s>]/i.test(text) && text !== lastCopiedSVG()) {
      e.preventDefault();
      try { placeSVGText(text); } catch { toast('SVG を貼り付けられませんでした'); }
      return;
    }
    e.preventDefault();
    ops.paste('center');
  });
}
let pasteHandled = false;
export function keyboardPaste() {
  pasteHandled = false;
  setTimeout(() => { if (!pasteHandled) ops.paste('center'); }, 80);
}
function lastCopiedSVG() { return ops.lastSVG ? ops.lastSVG() : null; }

export { LAYER_COLORS, isLayer };

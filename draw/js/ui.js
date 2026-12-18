// メニュー・ショートカット・ツールバー・オプションバー・ステータスバー・ダイアログ。
import {
  paper, state, on, emit, commit, undo, redo, canUndo, canRedo, historyLabel, toast, setSelection,
  requestRender, fmt, toUnit, fromUnit, evalNumber, UNITS, paintCss, selectionBounds, isLayer, readStyle,
  Group, CompoundPath, PointText, Raster, Path,
} from './core.js';
import { setTool, currentTool, allTools, TOOL_ORDER, toolOpts, commitTextEdit, isEditingText, editText } from './tools.js';
import { fitArtboard, setZoom, zoomAt, RULER } from './render.js';
import { setSpaceDown } from './input.js';
import * as ops from './ops.js';
import * as io from './io.js';
import { ICONS } from './icons.js';
import { openPaintEditor, setPanelTab, togglePanels } from './panels.js';

const $ = (sel, root = document) => root.querySelector(sel);
const isMac = /Mac|iPhone|iPad/.test(navigator.platform || navigator.userAgent);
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
export function scLabel(sc) {
  if (!sc) return '';
  return sc.split('+').map((p) => ({ Mod: isMac ? '⌘' : 'Ctrl', Alt: isMac ? '⌥' : 'Alt', Shift: isMac ? '⇧' : 'Shift' }[p] || p)).join(isMac ? '' : '+');
}

// ================= ダイアログ =================
export function dialog({ title, fields = [], okLabel = 'OK', cancelLabel = 'キャンセル', body = null, wide = false, preview = null }) {
  return new Promise((resolve) => {
    commitTextEdit();
    const back = h('div', { class: 'modal-back' });
    const form = h('form', { class: 'modal' + (wide ? ' wide' : '') });
    form.append(h('h2', {}, title));
    const inputs = {};
    const grid = h('div', { class: 'fields' });
    for (const f of fields) {
      if (f.type === 'html') { grid.append(h('div', { class: 'field-html', html: f.html })); continue; }
      if (f.type === 'section') { grid.append(h('div', { class: 'field-section' }, f.label)); continue; }
      let input;
      if (f.type === 'select') {
        input = h('select', { name: f.key });
        for (const [v, l] of f.options) input.append(h('option', { value: v, selected: String(v) === String(f.value) }, l));
      } else if (f.type === 'checkbox') {
        input = h('input', { type: 'checkbox', name: f.key, checked: !!f.value });
      } else if (f.type === 'color') {
        input = h('input', { type: 'color', name: f.key, value: f.value });
      } else if (f.type === 'number') {
        input = h('input', { type: 'text', inputmode: 'decimal', name: f.key, value: f.value != null ? fmt(f.value, f.digits ?? 3) : '', autocomplete: 'off' });
      } else {
        input = h('input', { type: 'text', name: f.key, value: f.value ?? '', autocomplete: 'off' });
      }
      inputs[f.key] = { el: input, f };
      const lab = h('label', { class: 'field' + (f.type === 'checkbox' ? ' check' : '') });
      if (f.type === 'checkbox') lab.append(input, h('span', {}, f.label));
      else lab.append(h('span', {}, f.label), input, f.unit ? h('em', {}, f.unit) : '');
      if (f.hidden) lab.style.display = 'none';
      grid.append(lab);
    }
    form.append(grid);
    if (body) form.append(body);
    const read = () => {
      const out = {};
      for (const [k, { el, f }] of Object.entries(inputs)) {
        if (f.type === 'checkbox') out[k] = el.checked;
        else if (f.type === 'number') {
          let v = evalNumber(el.value, f.base);
          if (!isFinite(v)) v = f.value;
          if (f.min != null) v = Math.max(f.min, v);
          if (f.max != null) v = Math.min(f.max, v);
          out[k] = v;
        } else out[k] = el.value;
      }
      return out;
    };
    const btns = h('div', { class: 'modal-buttons' });
    const cancel = h('button', { type: 'button', class: 'btn' }, cancelLabel);
    const ok = h('button', { type: 'submit', class: 'btn primary' }, okLabel);
    if (cancelLabel) btns.append(cancel);
    btns.append(ok);
    form.append(btns);
    back.append(form);
    document.body.append(back);
    const close = (v) => { back.remove(); document.removeEventListener('keydown', esc, true); resolve(v); };
    const esc = (e) => { if (e.key === 'Escape') { e.stopPropagation(); close(null); } };
    document.addEventListener('keydown', esc, true);
    cancel.addEventListener('click', () => close(null));
    back.addEventListener('pointerdown', (e) => { if (e.target === back) close(null); });
    form.addEventListener('submit', (e) => { e.preventDefault(); close(read()); });
    form.addEventListener('keydown', (e) => e.stopPropagation());
    if (preview) form.addEventListener('input', () => preview(read(), inputs));
    if (preview) form.addEventListener('change', () => preview(read(), inputs));
    if (preview) preview(read(), inputs);
    const first = form.querySelector('input,select');
    setTimeout(() => { if (first) { first.focus(); if (first.select) first.select(); } }, 0);
  });
}
export async function confirmDialog(title, message, okLabel = 'OK') {
  const r = await dialog({ title, fields: [{ type: 'html', html: `<p>${message}</p>` }], okLabel });
  return !!r;
}

export async function shapeDialog(kind) {
  const U = state.units;
  const f = {
    rect: [['width', '幅', 100], ['height', '高さ', 100]],
    roundRect: [['width', '幅', 100], ['height', '高さ', 100], ['radius', '角丸の半径', toolOpts.cornerRadius]],
    ellipse: [['width', '幅', 100], ['height', '高さ', 100]],
    polygon: [['radius', '半径', 50], ['sides', '辺の数', toolOpts.polygonSides, true]],
    star: [['radius1', '第 1 半径', 50], ['radius2', '第 2 半径', 25], ['points', '点の数', toolOpts.starPoints, true]],
    line: [['length', '長さ', 100], ['angle', '角度', 0, true, '°']],
  }[kind];
  const title = { rect: '長方形', roundRect: '角丸長方形', ellipse: '楕円形', polygon: '多角形', star: 'スター', line: '直線' }[kind];
  const v = await dialog({
    title,
    fields: f.map(([key, label, val, raw, unit]) => ({ key, label, type: 'number', value: raw ? val : toUnit(val), unit: unit || (raw ? '' : U), min: raw ? (key === 'angle' ? -360 : 3) : 0 })),
  });
  if (!v) return null;
  for (const [key, , , raw] of f) if (!raw) v[key] = fromUnit(v[key]);
  if (v.sides) v.sides = Math.round(v.sides);
  if (v.points) v.points = Math.round(v.points);
  return v;
}

export async function transformDialog(kind, pivot) {
  if (!state.selection.length) return toast('オブジェクトを選択してください');
  if (kind === 'move') {
    const v = await dialog({
      title: '移動',
      fields: [
        { key: 'dx', label: '水平方向', type: 'number', value: 0, unit: state.units },
        { key: 'dy', label: '垂直方向', type: 'number', value: 0, unit: state.units },
        { key: 'copy', label: 'コピーを作成', type: 'checkbox', value: false },
      ],
    });
    if (v) ops.moveSelection(fromUnit(v.dx), fromUnit(v.dy), { copy: v.copy });
  } else if (kind === 'rotate') {
    const v = await dialog({ title: '回転', fields: [{ key: 'a', label: '角度', type: 'number', value: 0, unit: '°' }, { key: 'copy', label: 'コピーを作成', type: 'checkbox' }] });
    if (v) ops.rotateSelection(-v.a, pivot, { copy: v.copy });
  } else if (kind === 'scale') {
    const v = await dialog({
      title: '拡大・縮小',
      fields: [
        { key: 'sx', label: '水平方向', type: 'number', value: 100, unit: '%' },
        { key: 'sy', label: '垂直方向', type: 'number', value: 100, unit: '%' },
        { key: 'uniform', label: '縦横比を固定', type: 'checkbox', value: true },
        { key: 'strokes', label: '線幅と効果を拡大・縮小', type: 'checkbox', value: toolOpts.scaleStrokes },
        { key: 'copy', label: 'コピーを作成', type: 'checkbox' },
      ],
    });
    if (v) {
      const sy = v.uniform ? v.sx : v.sy;
      ops.scaleSelection(v.sx / 100 || 1e-4, sy / 100 || 1e-4, pivot, { copy: v.copy, strokes: v.strokes });
    }
  } else if (kind === 'reflect') {
    const v = await dialog({ title: 'リフレクト', fields: [{ key: 'axis', label: '軸', type: 'select', value: 'h', options: [['h', '垂直軸で反転 (左右)'], ['v', '水平軸で反転 (上下)']] }, { key: 'copy', label: 'コピーを作成', type: 'checkbox' }] });
    if (v) ops.reflectSelection(v.axis, { copy: v.copy });
  }
}

const PRESETS = [
  ['custom', 'カスタム'],
  ['1920x1080px', 'Web / HD 1920×1080 px'],
  ['1280x720px', 'YouTube サムネイル 1280×720 px'],
  ['1080x1080px', 'SNS 正方形 1080×1080 px'],
  ['1080x1920px', 'ストーリー 1080×1920 px'],
  ['210x297mm', 'A4 210×297 mm'],
  ['297x420mm', 'A3 297×420 mm'],
  ['148x210mm', 'A5 148×210 mm'],
  ['182x257mm', 'B5 182×257 mm'],
  ['100x148mm', 'はがき 100×148 mm'],
  ['91x55mm', '名刺 91×55 mm'],
  ['8.5x11in', 'レター 8.5×11 in'],
  ['512x512px', 'アイコン 512×512 px'],
];
function presetFields(cur) {
  return [
    { key: 'preset', label: 'プリセット', type: 'select', value: 'custom', options: PRESETS },
    { key: 'units', label: '単位', type: 'select', value: cur.units, options: Object.keys(UNITS).map((u) => [u, u]) },
    { key: 'width', label: '幅', type: 'number', value: cur.width / UNITS[cur.units], min: 0.01 },
    { key: 'height', label: '高さ', type: 'number', value: cur.height / UNITS[cur.units], min: 0.01 },
    { key: 'background', label: '背景', type: 'select', value: cur.background === 'transparent' ? 'transparent' : cur.background === '#ffffff' ? '#ffffff' : 'color', options: [['#ffffff', '白'], ['transparent', '透明'], ['color', 'カラー']] },
    { key: 'bgcolor', label: '背景色', type: 'color', value: cur.background && cur.background.startsWith('#') ? cur.background : '#ffffff' },
  ];
}
function presetPreview(v, inputs) {
  const p = v.preset;
  if (p !== 'custom' && inputs.preset.el.dataset.last !== p) {
    inputs.preset.el.dataset.last = p;
    const m = p.match(/^([\d.]+)x([\d.]+)(\w+)$/);
    if (m) {
      inputs.units.el.value = m[3];
      inputs.width.el.value = m[1];
      inputs.height.el.value = m[2];
    }
  }
  inputs.bgcolor.el.closest('label').style.display = inputs.background.el.value === 'color' ? '' : 'none';
}
function bgFrom(v) { return v.background === 'color' ? v.bgcolor : v.background; }

export async function newDocDialog() {
  if (state.dirty && !(await confirmDialog('新規ドキュメント', '現在のドキュメントの変更は自動保存されていますが、新規作成すると置き換わります。続けますか？', '新規作成'))) return;
  const v = await dialog({
    title: '新規ドキュメント',
    fields: [{ key: 'name', label: '名前', type: 'text', value: '名称未設定' }, ...presetFields({ units: 'px', width: 1280, height: 720, background: '#ffffff' })],
    okLabel: '作成',
    preview: presetPreview,
  });
  if (!v) return;
  const k = UNITS[v.units];
  io.newDocument({ width: v.width * k, height: v.height * k, units: v.units, name: v.name || '名称未設定', background: bgFrom(v) });
}
export async function docSetupDialog() {
  const a = state.artboard;
  const v = await dialog({
    title: 'ドキュメント設定',
    fields: [
      ...presetFields({ units: state.units, width: a.width, height: a.height, background: a.background }),
      { key: 'grid', label: 'グリッド間隔', type: 'number', value: state.view.gridSize / UNITS[state.units], min: 0.01 },
      { key: 'nudge', label: 'キー入力の移動量', type: 'number', value: state.view.nudge / UNITS[state.units], min: 0.001 },
    ],
    preview: presetPreview,
  });
  if (!v) return;
  const k = UNITS[v.units];
  state.units = v.units;
  a.width = v.width * k;
  a.height = v.height * k;
  a.background = bgFrom(v);
  state.view.gridSize = v.grid * k;
  state.view.nudge = v.nudge * k;
  commit('ドキュメント設定');
  emit('artboard');
}
export async function exportDialog() {
  const v = await dialog({
    title: '書き出し',
    fields: [
      { key: 'format', label: '形式', type: 'select', value: 'png', options: [['png', 'PNG'], ['jpeg', 'JPEG'], ['webp', 'WebP'], ['svg', 'SVG'], ['pdf', 'PDF (印刷から保存)']] },
      { key: 'area', label: '範囲', type: 'select', value: 'artboard', options: [['artboard', 'アートボード'], ['selection', '選択範囲']] },
      { key: 'scale', label: '倍率', type: 'select', value: '2', options: [['0.5', '0.5x'], ['1', '1x'], ['2', '2x'], ['3', '3x'], ['4', '4x'], ['8', '8x']] },
      { key: 'background', label: '背景を含める', type: 'checkbox', value: state.artboard.background !== 'transparent' },
      { key: 'quality', label: '画質 (JPEG/WebP)', type: 'number', value: 92, min: 1, max: 100, unit: '%' },
    ],
    okLabel: '書き出す',
    preview: (val, inputs) => {
      const raster = ['png', 'jpeg', 'webp'].includes(val.format);
      inputs.scale.el.closest('label').style.display = raster ? '' : 'none';
      inputs.quality.el.closest('label').style.display = val.format === 'jpeg' || val.format === 'webp' ? '' : 'none';
      const r = val.area === 'selection' && state.selection.length ? selectionBounds() : state.artboard;
      const s = raster ? +val.scale : 1;
      inputs.format.el.closest('form').querySelector('.export-size').textContent = raster
        ? `出力サイズ: ${Math.round(r.width * s)} × ${Math.round(r.height * s)} px` : '';
    },
    body: h('p', { class: 'export-size muted' }),
  });
  if (!v) return;
  if (v.area === 'selection' && !state.selection.length) { toast('選択範囲がありません'); return; }
  io.exportAs({ format: v.format, area: v.area, scale: +v.scale, background: v.background, quality: v.quality / 100 });
}
export async function offsetDialog() {
  if (!state.selection.length) return toast('オブジェクトを選択してください');
  const v = await dialog({
    title: 'パスのオフセット',
    fields: [
      { key: 'd', label: 'オフセット', type: 'number', value: toUnit(10), unit: state.units },
      { key: 'join', label: '角の形状', type: 'select', value: 'miter', options: [['miter', 'マイター'], ['round', 'ラウンド'], ['bevel', 'ベベル']] },
      { key: 'limit', label: '比率の制限', type: 'number', value: 4, min: 1 },
    ],
  });
  if (v) ops.offsetSelection(fromUnit(v.d), v.join, v.limit);
}
async function simplifyDialog() {
  if (!state.selection.length) return toast('オブジェクトを選択してください');
  const v = await dialog({ title: '単純化', fields: [{ key: 't', label: '許容値 (大きいほど単純)', type: 'number', value: 2.5, min: 0.01 }] });
  if (v) ops.simplifySelection(v.t);
}
async function rasterizeDialog() {
  if (!state.selection.length) return toast('オブジェクトを選択してください');
  const v = await dialog({ title: 'ラスタライズ', fields: [{ key: 'r', label: '解像度', type: 'select', value: '144', options: [['72', '72 ppi (画面)'], ['144', '144 ppi'], ['300', '300 ppi (高解像度)']] }] });
  if (v) ops.rasterizeSelection(+v.r);
}
async function shadowDialog() {
  if (!state.selection.length) return toast('オブジェクトを選択してください');
  const it = state.selection[0];
  const v = await dialog({
    title: 'ドロップシャドウ',
    fields: [
      { key: 'x', label: 'X 軸オフセット', type: 'number', value: it.shadowOffset ? it.shadowOffset.x : 7, unit: 'px' },
      { key: 'y', label: 'Y 軸オフセット', type: 'number', value: it.shadowOffset ? it.shadowOffset.y : 7, unit: 'px' },
      { key: 'blur', label: 'ぼかし', type: 'number', value: it.shadowBlur || 5, min: 0, unit: 'px' },
      { key: 'color', label: 'カラー', type: 'color', value: '#000000' },
      { key: 'opacity', label: '不透明度', type: 'number', value: 75, min: 0, max: 100, unit: '%' },
    ],
  });
  if (!v) return;
  const c = new paper.Color(v.color);
  c.alpha = v.opacity / 100;
  for (const s of state.selection) { s.shadowColor = c; s.shadowBlur = v.blur; s.shadowOffset = new paper.Point(v.x, v.y); }
  commit('ドロップシャドウ');
}
function removeShadow() {
  for (const s of state.selection) { s.shadowColor = null; s.shadowBlur = 0; s.shadowOffset = new paper.Point(0, 0); }
  commit('ドロップシャドウを削除');
}

function shortcutsHelp() {
  const rows = [];
  for (const t of Object.values(allTools())) if (t.key) rows.push([t.name, scLabel(t.key)]);
  const seen = new Set();
  for (const m of MENUS) for (const it of m.items) collect(it, '');
  function collect(it, prefix) {
    if (it.sub) it.sub.forEach((c) => collect(c, ['クリッピングマスク', '複合パス'].includes(it.label) ? `${it.label}: ` : ''));
    else if (it.sc && !seen.has(it.sc)) {
      seen.add(it.sc);
      rows.push([prefix + (it.help || (typeof it.label === 'function' ? it.label() : it.label)), scLabel(it.sc)]);
    }
  }
  rows.push(['手のひら (一時的)', 'Space + ドラッグ'], ['ズーム', `${scLabel('Mod')} / ${scLabel('Alt')} + ホイール / ピンチ`],
    ['塗りと線の切り替え', 'X'], ['塗りと線を入れ替え', scLabel('Shift+X')], ['初期設定の塗りと線', 'D'], ['なし', '/'],
    ['移動 (1 段階)', '矢印キー'], ['移動 (10 段階)', 'Shift + 矢印キー'], ['パネルの表示/非表示', 'Tab']);
  const table = h('div', { class: 'shortcut-table' }, rows.map(([a, b]) => h('div', { class: 'sc-row' }, h('span', {}, a), h('kbd', {}, b))));
  dialog({ title: 'キーボードショートカット', body: table, cancelLabel: null, okLabel: '閉じる', wide: true });
}
function about() {
  const body = h('div', { class: 'about', html: `
    <p><b>ベクタースタジオ</b> はブラウザだけで動くベクターグラフィック エディターです。データはこの端末の中だけで処理・保存され、外部に送信されません。</p>
    <p>描画エンジン: <a href="https://paperjs.org/" target="_blank" rel="noopener">Paper.js</a> (MIT License)<br>
    パスのオフセット: <a href="https://github.com/glenzli/paperjs-offset" target="_blank" rel="noopener">paperjs-offset</a> (MIT License)<br>
    同梱フォント: 網走明朝 (SIL Open Font License 1.1)</p>
    <p class="muted">ライセンス全文は <a href="vendor/paper-LICENSE.txt" target="_blank">Paper.js</a> / <a href="vendor/paperjs-offset-LICENSE.txt" target="_blank">paperjs-offset</a> / <a href="../editor/fonts/AbashiriMincho-OFL.txt" target="_blank">網走明朝</a></p>` });
  dialog({ title: 'このアプリについて', body, cancelLabel: null, okLabel: '閉じる' });
}

// ================= メニュー =================
const sel = () => state.selection.length > 0;
const toggleView = (k, label) => () => { state.view[k] = !state.view[k]; requestRender(); emit('view'); toast(`${label}: ${state.view[k] ? 'オン' : 'オフ'}`, 1200); };
const MENUS = [
  { label: 'ファイル', items: [
    { label: '新規…', sc: 'Alt+Mod+N', run: newDocDialog },
    { label: '開く…', sc: 'Mod+O', run: () => io.openFile() },
    { sep: true },
    { label: '保存', sc: 'Mod+S', run: () => io.saveDocument(false) },
    { label: '別名で保存…', sc: 'Shift+Mod+S', run: () => io.saveDocument(true) },
    { sep: true },
    { label: '配置…', sc: 'Shift+Mod+P', run: () => io.placeFile() },
    { label: '書き出し…', sc: 'Shift+Mod+E', run: exportDialog },
    { label: 'SVG として書き出し', run: () => io.exportAs({ format: 'svg' }) },
    { label: 'PNG として書き出し (2x)', run: () => io.exportAs({ format: 'png', scale: 2 }) },
    { label: 'PDF として保存 (印刷)', sc: 'Mod+P', run: () => io.exportAs({ format: 'pdf' }) },
    { sep: true },
    { label: 'ドキュメント設定…', sc: 'Alt+Mod+P', run: docSetupDialog },
    { sep: true },
    { label: 'ピクトアニメで動かす (選択範囲)', run: () => io.sendToAnime() },
  ] },
  { label: '編集', items: [
    { label: () => `取り消し${historyLabel(-1) ? ` (${historyLabel(-1)})` : ''}`, help: '取り消し', sc: 'Mod+Z', run: undo, enabled: canUndo },
    { label: () => `やり直し${historyLabel(1) ? ` (${historyLabel(1)})` : ''}`, help: 'やり直し', sc: 'Shift+Mod+Z', run: redo, enabled: canRedo },
    { sep: true },
    { label: 'カット', sc: 'Mod+X', run: ops.cut, enabled: sel },
    { label: 'コピー', sc: 'Mod+C', run: ops.copy, enabled: sel },
    { label: 'ペースト', sc: 'Mod+V', run: () => ops.paste('center'), enabled: ops.hasClipboard, noKey: true },
    { label: '前面へペースト', sc: 'Mod+F', run: () => ops.paste('front'), enabled: ops.hasClipboard },
    { label: '背面へペースト', sc: 'Mod+B', run: () => ops.paste('back'), enabled: ops.hasClipboard },
    { label: '同じ位置にペースト', sc: 'Shift+Mod+V', run: () => ops.paste('inPlace'), enabled: ops.hasClipboard },
    { label: '消去', sc: 'Delete', run: ops.deleteSelection, enabled: sel },
    { sep: true },
    { label: 'スマートガイド', sc: 'Mod+U', run: toggleView('smartGuides', 'スマートガイド'), checked: () => state.view.smartGuides },
    { label: '線幅と効果を拡大・縮小', run: () => { toolOpts.scaleStrokes = !toolOpts.scaleStrokes; emit('toolopts'); }, checked: () => toolOpts.scaleStrokes },
  ] },
  { label: 'オブジェクト', items: [
    { label: '変形', sub: [
      { label: '変形の繰り返し', sc: 'Mod+D', run: ops.transformAgain },
      { sep: true },
      { label: '移動…', sc: 'Shift+Mod+M', run: () => transformDialog('move'), enabled: sel },
      { label: '回転…', run: () => transformDialog('rotate'), enabled: sel },
      { label: 'リフレクト…', run: () => transformDialog('reflect'), enabled: sel },
      { label: '拡大・縮小…', run: () => transformDialog('scale'), enabled: sel },
      { sep: true },
      { label: '左右に反転', run: () => ops.reflectSelection('h'), enabled: sel },
      { label: '上下に反転', run: () => ops.reflectSelection('v'), enabled: sel },
    ] },
    { label: '重ね順', sub: [
      { label: '最前面へ', sc: 'Shift+Mod+]', run: () => ops.arrange('front'), enabled: sel },
      { label: '前面へ', sc: 'Mod+]', run: () => ops.arrange('forward'), enabled: sel },
      { label: '背面へ', sc: 'Mod+[', run: () => ops.arrange('backward'), enabled: sel },
      { label: '最背面へ', sc: 'Shift+Mod+[', run: () => ops.arrange('back'), enabled: sel },
    ] },
    { label: '整列', sub: [
      { label: '左揃え', run: () => ops.align('left') }, { label: '水平方向中央', run: () => ops.align('hcenter') }, { label: '右揃え', run: () => ops.align('right') },
      { label: '上揃え', run: () => ops.align('top') }, { label: '垂直方向中央', run: () => ops.align('vcenter') }, { label: '下揃え', run: () => ops.align('bottom') },
    ] },
    { sep: true },
    { label: 'グループ', sc: 'Mod+G', run: ops.group, enabled: sel },
    { label: 'グループ解除', sc: 'Shift+Mod+G', run: ops.ungroup, enabled: sel },
    { label: 'ロック', sc: 'Mod+2', run: ops.lockSelection, enabled: sel },
    { label: 'すべてをロック解除', sc: 'Alt+Mod+2', run: ops.unlockAll },
    { label: '隠す', sc: 'Mod+3', run: ops.hideSelection, enabled: sel },
    { label: 'すべてを表示', sc: 'Alt+Mod+3', run: ops.showAll },
    { sep: true },
    { label: 'パス', sub: [
      { label: '連結', sc: 'Mod+J', run: ops.joinPaths },
      { label: 'パスのオフセット…', run: offsetDialog },
      { label: 'パスのアウトライン', run: ops.outlineStroke },
      { label: '単純化…', run: simplifyDialog },
      { label: 'スムーズ', run: ops.smoothSelection },
      { label: 'パスの方向反転', run: ops.reversePaths },
    ] },
    { label: 'パスファインダー', sub: [
      { label: '合体', run: () => ops.pathfinder('unite') }, { label: '前面オブジェクトで型抜き', run: () => ops.pathfinder('minusFront') },
      { label: '交差', run: () => ops.pathfinder('intersect') }, { label: '中マド', run: () => ops.pathfinder('exclude') },
      { sep: true },
      { label: '分割', run: () => ops.pathfinder('divide') }, { label: '刈り込み', run: () => ops.pathfinder('trim') },
      { label: '合流', run: () => ops.pathfinder('merge') }, { label: '切り抜き', run: () => ops.pathfinder('crop') },
      { label: '背面オブジェクトで型抜き', run: () => ops.pathfinder('minusBack') },
    ] },
    { label: 'クリッピングマスク', sub: [
      { label: '作成', sc: 'Mod+7', run: ops.makeClip },
      { label: '解除', sc: 'Alt+Mod+7', run: ops.releaseClip },
    ] },
    { label: '複合パス', sub: [
      { label: '作成', sc: 'Mod+8', run: ops.makeCompound },
      { label: '解除', sc: 'Alt+Mod+8', run: ops.releaseCompound },
    ] },
    { sep: true },
    { label: 'ドロップシャドウ…', run: shadowDialog, enabled: sel },
    { label: 'ドロップシャドウを削除', run: removeShadow, enabled: sel },
    { label: 'ラスタライズ…', run: rasterizeDialog, enabled: sel },
  ] },
  { label: '選択', items: [
    { label: 'すべてを選択', sc: 'Mod+A', run: ops.selectAll },
    { label: '選択を解除', sc: 'Shift+Mod+A', run: ops.deselect },
    { label: '選択範囲を反転', run: ops.inverseSelection },
    { sep: true },
    { label: '共通', sub: [
      { label: 'アピアランス', run: () => ops.selectSame('appearance') },
      { label: '塗りカラー', run: () => ops.selectSame('fill') },
      { label: '線カラー', run: () => ops.selectSame('stroke') },
      { label: '線幅', run: () => ops.selectSame('strokeWidth') },
      { label: '不透明度', run: () => ops.selectSame('opacity') },
    ] },
    { sep: true },
    { label: 'グループ編集モード (分離)', run: () => { const g = state.selection[0]; if (g instanceof Group) ops.enterIsolation(g); else toast('グループを選択してください'); } },
    { label: '分離モードを終了', run: ops.exitIsolation, enabled: () => !!state.isolated },
  ] },
  { label: '表示', items: [
    { label: 'ズームイン', sc: 'Mod+=', run: () => zoomCenter(1.25) },
    { label: 'ズームアウト', sc: 'Mod+-', run: () => zoomCenter(0.8) },
    { label: 'アートボードを全体表示', sc: 'Mod+0', run: fitArtboard },
    { label: '100% 表示', sc: 'Mod+1', run: () => setZoom(1) },
    { label: '選択範囲にズーム', run: zoomSelection, enabled: sel },
    { sep: true },
    { label: 'アウトライン表示', sc: 'Mod+Y', run: toggleView('outline', 'アウトライン'), checked: () => state.view.outline },
    { label: '定規', sc: 'Mod+R', run: toggleView('rulers', '定規'), checked: () => state.view.rulers },
    { label: 'グリッド', sc: "Mod+'", run: toggleView('grid', 'グリッド'), checked: () => state.view.grid },
    { label: 'グリッドにスナップ', sc: "Shift+Mod+'", run: toggleView('snapGrid', 'グリッドにスナップ'), checked: () => state.view.snapGrid },
    { label: 'スマートガイド', sc: 'Mod+U', run: toggleView('smartGuides', 'スマートガイド'), checked: () => state.view.smartGuides },
  ] },
  { label: 'ウィンドウ', items: [
    { label: 'プロパティ', run: () => setPanelTab('props', true) },
    { label: 'レイヤー', run: () => setPanelTab('layers', true) },
    { label: 'スウォッチ', run: () => setPanelTab('swatches', true) },
    { sep: true },
    { label: 'パネルの表示/非表示', sc: 'Tab', run: togglePanels },
  ] },
  { label: 'ヘルプ', items: [
    { label: 'キーボードショートカット', sc: 'Mod+/', run: shortcutsHelp },
    { label: 'このアプリについて', run: about },
  ] },
];
function zoomCenter(f) { const vs = paper.view.viewSize; zoomAt(f, new paper.Point(vs.width / 2, vs.height / 2)); emit('view'); }
function zoomSelection() {
  const b = selectionBounds();
  if (!b) return;
  const vs = paper.view.viewSize;
  setZoom(Math.min((vs.width - 80) / Math.max(b.width, 1), (vs.height - 80) / Math.max(b.height, 1)));
  paper.view.center = b.center;
  requestRender();
  emit('view');
}

let openMenu = null;
function buildMenus() {
  const nav = $('#menus');
  nav.innerHTML = '';
  for (const m of MENUS) {
    const btn = h('button', { class: 'menu-btn', type: 'button' }, m.label);
    btn.addEventListener('pointerdown', (e) => { e.preventDefault(); if (openMenu && openMenu.btn === btn) closeMenu(); else showMenu(m, btn); });
    btn.addEventListener('pointerenter', () => { if (openMenu && openMenu.btn !== btn) showMenu(m, btn); });
    nav.append(btn);
  }
  document.addEventListener('pointerdown', (e) => { if (openMenu && !e.target.closest('.menu-pop') && !e.target.closest('.menu-btn')) closeMenu(); });
}
function closeMenu() {
  if (!openMenu) return;
  openMenu.pops.forEach((p) => p.remove());
  openMenu.btn.classList.remove('open');
  openMenu = null;
}
function showMenu(m, btn) {
  closeMenu();
  commitTextEdit();
  const r = btn.getBoundingClientRect();
  openMenu = { btn, pops: [] };
  btn.classList.add('open');
  const pop = menuPop(m.items, r.left, r.bottom, 0);
  openMenu.pops.push(pop);
}
function menuPop(items, x, y, depth) {
  const pop = h('div', { class: 'menu-pop' });
  for (const it of items) {
    if (it.sep) { pop.append(h('div', { class: 'menu-sep' })); continue; }
    const label = typeof it.label === 'function' ? it.label() : it.label;
    const enabled = !it.enabled || it.enabled();
    const checked = it.checked && it.checked();
    const row = h('div', { class: 'menu-item' + (enabled ? '' : ' disabled') + (it.sub ? ' has-sub' : '') },
      h('span', { class: 'mi-check' }, checked ? '✓' : ''), h('span', { class: 'mi-label' }, label),
      h('span', { class: 'mi-sc' }, it.sub ? '▸' : scLabel(it.sc)));
    if (it.sub) {
      const open = () => {
        openMenu.pops.slice(depth + 1).forEach((p) => p.remove());
        openMenu.pops.length = depth + 1;
        const rr = row.getBoundingClientRect();
        const sp = menuPop(it.sub, rr.right - 2, rr.top - 4, depth + 1);
        openMenu.pops.push(sp);
      };
      row.addEventListener('pointerenter', open);
      row.addEventListener('click', open);
    } else {
      row.addEventListener('pointerenter', () => { openMenu.pops.slice(depth + 1).forEach((p) => p.remove()); openMenu.pops.length = depth + 1; });
      if (enabled) row.addEventListener('click', () => { closeMenu(); it.run(); });
    }
    pop.append(row);
  }
  document.body.append(pop);
  const pr = pop.getBoundingClientRect();
  let px = x, py = y;
  if (px + pr.width > innerWidth - 4) px = depth ? x - pr.width - 200 + 4 : innerWidth - pr.width - 4;
  if (px < 4) px = 4;
  if (py + pr.height > innerHeight - 4) py = Math.max(4, innerHeight - pr.height - 4);
  pop.style.left = px + 'px';
  pop.style.top = py + 'px';
  return pop;
}

// ================= ショートカット =================
const CODE_KEY = {
  BracketRight: ']', BracketLeft: '[', Quote: "'", Equal: '=', Minus: '-', Slash: '/', Backslash: '\\', IntlYen: '\\', IntlRo: '\\',
  Semicolon: ';', Comma: ',', Period: '.', NumpadAdd: '+', NumpadSubtract: '-',
};
function keyName(ev) {
  if (/^Key[A-Z]$/.test(ev.code)) return ev.code.slice(3);
  if (/^Digit\d$/.test(ev.code)) return ev.code.slice(5);
  if (/^Numpad\d$/.test(ev.code)) return ev.code.slice(6);
  if (CODE_KEY[ev.code]) return CODE_KEY[ev.code];
  return ev.key;
}
function comboOf(ev, key = keyName(ev)) {
  const parts = [];
  if (ev.shiftKey) parts.push('Shift');
  if (ev.altKey) parts.push('Alt');
  if (ev.ctrlKey || ev.metaKey) parts.push('Mod');
  parts.push(key);
  return parts.join('+');
}
function normalizeSc(sc) {
  const p = sc.split('+');
  const key = p.pop();
  const mods = ['Shift', 'Alt', 'Mod'].filter((m) => p.includes(m));
  return [...mods, key].join('+');
}
const scMap = new Map();
function buildShortcutMap() {
  const add = (it) => { if (it.sub) it.sub.forEach(add); else if (it.sc && !it.noKey) scMap.set(normalizeSc(it.sc), it); };
  for (const m of MENUS) m.items.forEach(add);
  // 日本語配列などで「+」の位置が違う場合の別名
  const zoomIn = scMap.get('Mod+=');
  for (const alt of ['Shift+Mod+=', 'Mod+;', 'Shift+Mod+;', 'Mod++', 'Shift+Mod++']) scMap.set(normalizeSc(alt), zoomIn);
  scMap.set(normalizeSc('Shift+Mod+-'), scMap.get('Mod+-'));
  scMap.set(normalizeSc('Shift+Mod+/'), scMap.get('Mod+/'));
}

function isTyping(t) {
  return t && (t.tagName === 'INPUT' || t.tagName === 'TEXTAREA' || t.tagName === 'SELECT' || t.isContentEditable);
}
function initKeys() {
  document.addEventListener('keydown', (ev) => {
    if (isTyping(ev.target)) {
      if (ev.key === 'Escape') ev.target.blur();
      return;
    }
    if (document.querySelector('.modal-back')) return;
    const tool = currentTool();
    if (tool.onKey && tool.onKey(ev)) { ev.preventDefault(); return; }
    const key = keyName(ev);
    if (key === ' ' || ev.code === 'Space') {
      ev.preventDefault();
      if (!ev.repeat) setSpaceDown(true);
      return;
    }
    const mod = ev.ctrlKey || ev.metaKey;
    if (mod && key === 'V' && !ev.shiftKey && !ev.altKey) { io.keyboardPaste(); return; }
    if (mod && key === 'Z' && !ev.shiftKey) { ev.preventDefault(); undo(); return; }
    const combo = comboOf(ev);
    const item = scMap.get(combo);
    if (item && (ev.ctrlKey || ev.metaKey || ev.altKey || ev.shiftKey || key === 'Tab' || key === 'Delete')) {
      ev.preventDefault();
      if (!item.enabled || item.enabled()) item.run();
      return;
    }
    if (mod || ev.altKey) return;
    if (key === 'Delete' || key === 'Backspace') { ev.preventDefault(); ops.deleteSelection(); return; }
    if (key === 'Escape') {
      if (state.isolated && !state.selection.length) ops.exitIsolation();
      else ops.deselect();
      return;
    }
    if (key === 'Tab') { ev.preventDefault(); togglePanels(); return; }
    if (key.startsWith('Arrow')) {
      ev.preventDefault();
      const n = state.view.nudge * (ev.shiftKey ? 10 : 1);
      const d = { ArrowLeft: [-n, 0], ArrowRight: [n, 0], ArrowUp: [0, -n], ArrowDown: [0, n] }[key];
      if (state.tool === 'direct' && state.segSel.size) {
        for (const s of state.segSel) s.point = s.point.add(d);
        commit('アンカーポイントを移動');
      } else if (state.selection.length) ops.moveSelection(d[0], d[1], { label: '移動' });
      return;
    }
    if (key === 'X' && ev.shiftKey) { ops.swapFillStroke(); return; }
    if (key === 'X') { state.focus = state.focus === 'fill' ? 'stroke' : 'fill'; emit('style'); return; }
    if (key === 'D' && !ev.shiftKey) { ops.defaultFillStroke(); return; }
    if (key === '/' && !ev.shiftKey) { ops.noneForFocus(); return; }
    if (key === 'Enter' && state.selection.length === 1 && state.selection[0] instanceof PointText) { editText(state.selection[0]); ev.preventDefault(); return; }
    if (key === 'Enter' && state.selection.length === 1 && state.selection[0] instanceof Group && state.tool === 'select') { ops.enterIsolation(state.selection[0]); return; }
    // ツール切り替え
    const k = (ev.shiftKey ? 'Shift+' : '') + key;
    let symbol = ev.key;
    for (const t of Object.values(allTools())) {
      if (!t.key) continue;
      if (t.key === k || (t.key.length === 1 && !/[A-Z]/.test(t.key) && t.key === symbol)) { ev.preventDefault(); setTool(t.id); return; }
    }
  });
  document.addEventListener('keyup', (ev) => {
    if (ev.code === 'Space' || ev.key === ' ') setSpaceDown(false);
  });
  window.addEventListener('blur', () => setSpaceDown(false));
}

// ================= ツールバー =================
function buildToolbar() {
  const tb = $('#toolbar');
  tb.innerHTML = '';
  const grid = h('div', { class: 'tool-grid' });
  const tools = allTools();
  for (const group of TOOL_ORDER) {
    for (const id of group) {
      const t = tools[id];
      const b = h('button', { class: 'tool', 'data-tool': id, type: 'button', title: `${t.name}${t.key ? ` (${scLabel(t.key)})` : ''}`, 'aria-label': t.name, html: ICONS[id] || id });
      b.addEventListener('click', () => setTool(id));
      grid.append(b);
    }
  }
  tb.append(grid);
  // 塗りと線
  const fs = h('div', { class: 'fillstroke' },
    h('button', { class: 'fs-stroke', type: 'button', title: '線 (X で切り替え)' }),
    h('button', { class: 'fs-fill', type: 'button', title: '塗り (X で切り替え)' }),
    h('button', { class: 'fs-swap', type: 'button', title: '塗りと線を入れ替え (Shift+X)', html: '⇄' }),
    h('button', { class: 'fs-default', type: 'button', title: '初期設定の塗りと線 (D)' }),
  );
  tb.append(fs);
  const modes = h('div', { class: 'fs-modes' },
    h('button', { type: 'button', title: 'カラー', class: 'm-solid' }),
    h('button', { type: 'button', title: 'グラデーション', class: 'm-grad' }),
    h('button', { type: 'button', title: 'なし (/)', class: 'm-none' }),
  );
  tb.append(modes);
  const fill = fs.querySelector('.fs-fill'), stroke = fs.querySelector('.fs-stroke');
  const openFor = (which, el) => {
    state.focus = which;
    emit('style');
    openPaintEditor(el, which);
  };
  fill.addEventListener('click', () => openFor('fill', fill));
  stroke.addEventListener('click', () => openFor('stroke', stroke));
  fs.querySelector('.fs-swap').addEventListener('click', ops.swapFillStroke);
  fs.querySelector('.fs-default').addEventListener('click', ops.defaultFillStroke);
  modes.querySelector('.m-solid').addEventListener('click', () => {
    const cur = state.style[state.focus];
    const color = cur.type === 'solid' ? cur : { type: 'solid', color: cur.stops ? cur.stops[0].color : '#000000', alpha: 1 };
    ops.setSelectionStyle({ [state.focus]: color });
  });
  modes.querySelector('.m-grad').addEventListener('click', () => {
    const cur = state.style[state.focus];
    const g = cur.type === 'linear' || cur.type === 'radial' ? cur : { type: 'linear', angle: 0, stops: [{ color: '#ffffff', alpha: 1, offset: 0 }, { color: cur.type === 'solid' ? cur.color : '#000000', alpha: 1, offset: 1 }] };
    ops.setSelectionStyle({ [state.focus]: g });
  });
  modes.querySelector('.m-none').addEventListener('click', ops.noneForFocus);
  const update = () => {
    tb.querySelectorAll('.tool').forEach((b) => b.classList.toggle('active', b.dataset.tool === state.tool));
    fill.style.setProperty('--paint', paintCss(state.style.fill));
    stroke.style.setProperty('--paint', paintCss(state.style.stroke));
    fill.classList.toggle('none', state.style.fill.type === 'none');
    stroke.classList.toggle('none', state.style.stroke.type === 'none');
    fs.classList.toggle('focus-stroke', state.focus === 'stroke');
  };
  on('tool', update);
  on('style', update);
  on('selection', () => {
    const it = state.selection[0];
    if (it && !(it instanceof Raster)) {
      const st = readStyle(it);
      if (st) Object.assign(state.style, st);
    }
    update();
  });
  update();
}

// ================= オプションバー =================
function numInput(value, onChange, { min = -Infinity, max = Infinity, step = 1, width = 56, unit = '' } = {}) {
  const inp = h('input', { type: 'text', inputmode: 'decimal', class: 'num', value: fmt(value, 2), style: { width: width + 'px' } });
  const apply = () => {
    let v = evalNumber(inp.value, value);
    if (!isFinite(v)) { inp.value = fmt(value, 2); return; }
    v = Math.min(max, Math.max(min, v));
    inp.value = fmt(v, 2);
    if (v !== value) { value = v; onChange(v); }
  };
  inp.addEventListener('change', apply);
  inp.addEventListener('keydown', (e) => {
    if (e.key === 'Enter') { apply(); inp.blur(); }
    if (e.key === 'ArrowUp' || e.key === 'ArrowDown') {
      e.preventDefault();
      const d = (e.key === 'ArrowUp' ? 1 : -1) * step * (e.shiftKey ? 10 : 1);
      inp.value = fmt(Math.min(max, Math.max(min, (evalNumber(inp.value, value) || 0) + d)), 2);
      apply();
    }
  });
  const wrap = h('span', { class: 'num-wrap' }, inp);
  if (unit) wrap.append(h('em', {}, unit));
  return wrap;
}
export { numInput };
function buildOptionsBar() {
  const bar = $('#optionsbar');
  const render = () => {
    bar.innerHTML = '';
    const t = currentTool();
    bar.append(h('span', { class: 'ob-title' }, t.name));
    const opt = (label, key, o = {}) => bar.append(h('label', { class: 'ob-item' }, h('span', {}, label), numInput(toolOpts[key], (v) => { toolOpts[key] = o.round ? Math.round(v) : v; }, o)));
    const hint = (text) => bar.append(h('span', { class: 'ob-hint' }, text));
    switch (state.tool) {
      case 'select':
        bar.append(h('label', { class: 'ob-item check' }, h('input', { type: 'checkbox', checked: toolOpts.scaleStrokes, onchange: (e) => { toolOpts.scaleStrokes = e.target.checked; } }), h('span', {}, '線幅と効果を拡大・縮小')));
        hint('Shift: 縦横比固定・45°  Alt+ドラッグ: 複製  ダブルクリック: グループ編集');
        break;
      case 'direct': {
        const segs = [...state.segSel];
        if (segs.length) {
          bar.append(h('button', { class: 'btn small', onclick: () => { for (const s of segs) { s.handleIn = new paper.Point(0, 0); s.handleOut = new paper.Point(0, 0); } commit('コーナーに変換'); } }, 'コーナーに変換'));
          bar.append(h('button', { class: 'btn small', onclick: () => { for (const s of segs) s.smooth({ type: 'catmull-rom' }); commit('スムーズに変換'); } }, 'スムーズに変換'));
          if (segs.length === 1) {
            const s = segs[0];
            const gp = s.path.localToGlobal(s.point);
            const a = state.artboard;
            bar.append(h('label', { class: 'ob-item' }, h('span', {}, 'X'), numInput(toUnit(gp.x - a.x), (v) => { s.point = s.path.globalToLocal(new paper.Point(fromUnit(v) + a.x, s.path.localToGlobal(s.point).y)); commit('アンカーポイントを移動'); }, { unit: state.units })));
            bar.append(h('label', { class: 'ob-item' }, h('span', {}, 'Y'), numInput(toUnit(gp.y - a.y), (v) => { s.point = s.path.globalToLocal(new paper.Point(s.path.localToGlobal(s.point).x, fromUnit(v) + a.y)); commit('アンカーポイントを移動'); }, { unit: state.units })));
          }
          bar.append(h('button', { class: 'btn small', onclick: () => ops.deleteSelection() }, '選択したポイントを削除'));
        } else hint('ポイントをクリック/ドラッグで編集。線分をドラッグで曲げる。');
        break;
      }
      case 'pen': hint('クリック: 直線  ドラッグ: 曲線  Alt+ドラッグ: 方向線を分割  始点クリック: 閉じる  Enter/Esc: 終了'); break;
      case 'roundRect': opt('角丸の半径', 'cornerRadius', { min: 0 }); hint('Shift: 正方形  Alt: 中心から  クリック: 数値入力'); break;
      case 'polygon': opt('辺の数', 'polygonSides', { min: 3, max: 100, round: true }); hint('ドラッグ中に ↑↓ で辺の数を変更'); break;
      case 'star': opt('点の数', 'starPoints', { min: 3, max: 100, round: true }); opt('内径の比率', 'starRatio', { min: 0.01, max: 1, step: 0.05 }); break;
      case 'pencil': opt('精度 (滑らかさ)', 'pencilSmooth', { min: 0.1, max: 20, step: 0.5 }); break;
      case 'brush': opt('ブラシサイズ', 'brushSize', { min: 0.1, max: 500 }); opt('滑らかさ', 'pencilSmooth', { min: 0.1, max: 20, step: 0.5 }); break;
      case 'eraser': opt('消しゴムのサイズ (画面上)', 'eraserSize', { min: 1, max: 400 }); hint('選択中のオブジェクト (未選択ならすべて) を消去'); break;
      case 'shapeBuilder': hint('重なった図形を選択 → 領域をドラッグで結合  Alt+クリック: 領域を削除'); break;
      case 'rotate': case 'scale': hint('クリック: 基準点を設定  ドラッグ: 変形  Alt+ドラッグ: コピー  Alt+クリック: 数値入力'); break;
      case 'gradient': hint('選択したオブジェクト上をドラッグして方向と長さを指定。色はプロパティの塗りで編集'); break;
      case 'eyedropper': hint('クリックしたオブジェクトの塗りと線を、選択中のオブジェクトに適用'); break;
      case 'artboard': {
        const a = state.artboard;
        bar.append(h('label', { class: 'ob-item' }, h('span', {}, 'W'), numInput(toUnit(a.width), (v) => { a.width = Math.max(1, fromUnit(v)); commit('アートボード'); emit('artboard'); }, { unit: state.units, min: 0.01 })));
        bar.append(h('label', { class: 'ob-item' }, h('span', {}, 'H'), numInput(toUnit(a.height), (v) => { a.height = Math.max(1, fromUnit(v)); commit('アートボード'); emit('artboard'); }, { unit: state.units, min: 0.01 })));
        bar.append(h('button', { class: 'btn small', onclick: () => { const b = selectionBounds(); if (!b) return toast('オブジェクトを選択してください'); Object.assign(a, { x: b.x, y: b.y, width: b.width, height: b.height }); commit('アートボードを合わせる'); } }, '選択範囲に合わせる'));
        bar.append(h('button', { class: 'btn small', onclick: () => {
          let b = null;
          for (const l of paper.project.layers) if (l.children.length) b = b ? b.unite(l.bounds) : l.bounds.clone();
          if (!b) return;
          Object.assign(a, { x: b.x, y: b.y, width: b.width, height: b.height });
          commit('アートボードを合わせる');
        } }, 'アートワークに合わせる'));
        break;
      }
      case 'type': hint('クリックでテキストを入力。Ctrl+Enter / Esc / 外側クリックで確定。書式はプロパティパネル'); break;
      case 'line': hint('Shift: 45° 単位  クリック: 数値入力'); break;
      case 'rect': case 'ellipse': hint('Shift: 正方形/正円  Alt: 中心から  クリック: 数値入力'); break;
      case 'scissors': hint('パス上をクリックして分割'); break;
      case 'hand': hint('ドラッグでスクロール (Space キーでいつでも)'); break;
      case 'zoom': hint('クリック: 拡大  Alt+クリック: 縮小  ドラッグ: 範囲を拡大'); break;
      default: break;
    }
    if (state.isolated) {
      bar.append(h('span', { class: 'ob-spacer' }));
      bar.append(h('button', { class: 'btn small accent', onclick: ops.exitIsolation }, '◀ 分離モードを終了'));
    }
  };
  on('tool', render);
  on('toolopts', render);
  // 入力中の欄があるときは描き直さない (フォーカスが外れるため)
  let lastIso = null;
  const maybe = () => {
    const iso = !!state.isolated;
    const dynamic = state.tool === 'direct' || state.tool === 'artboard';
    if ((dynamic || iso !== lastIso) && !bar.contains(document.activeElement)) { lastIso = iso; render(); }
  };
  on('selection', maybe);
  on('doc', maybe);
  on('artboard', () => { if (state.tool === 'artboard') render(); });
  render();
}

// ================= ステータスバー・ヘッダー =================
function buildStatus() {
  const bar = $('#statusbar');
  const zoomSel = h('select', { class: 'zoom-sel', title: 'ズーム' });
  const levels = [0.0625, 0.125, 0.25, 0.333, 0.5, 0.667, 1, 1.5, 2, 3, 4, 6, 8, 12, 16, 32, 64];
  const zoomOpt = h('option', { value: 'cur' });
  zoomSel.append(zoomOpt, h('option', { value: 'fit' }, 'アートボード全体'));
  for (const l of levels) zoomSel.append(h('option', { value: l }, `${Math.round(l * 1000) / 10}%`));
  zoomSel.addEventListener('change', () => {
    if (zoomSel.value === 'fit') fitArtboard();
    else if (zoomSel.value !== 'cur') setZoom(+zoomSel.value);
    zoomSel.value = 'cur';
    emit('view');
  });
  const pos = h('span', { class: 'st-pos' });
  const info = h('span', { class: 'st-info' });
  bar.append(zoomSel, pos, info);
  const updZoom = () => { zoomOpt.textContent = `${fmt(paper.view.zoom * 100, 1)}%`; zoomSel.value = 'cur'; };
  on('view', updZoom);
  on('render', updZoom);
  on('cursor', (p) => {
    const a = state.artboard;
    pos.textContent = `X: ${fmt(toUnit(p.x - a.x), 1)}  Y: ${fmt(toUnit(p.y - a.y), 1)} ${state.units}`;
  });
  const updInfo = () => {
    const n = state.selection.length;
    const kind = n === 1 ? kindName(state.selection[0]) : n ? `${n} 個のオブジェクト` : '選択なし';
    info.textContent = `${kind}${state.isolated ? '  ・ 分離モード' : ''}`;
  };
  on('selection', updInfo);
  on('doc', updInfo);
  updInfo();
  updZoom();

  const title = $('#docTitle');
  const updTitle = () => {
    title.textContent = `${state.docName}${state.dirty ? ' *' : ''}`;
    document.title = `${state.docName} - ベクタースタジオ`;
    $('#undoBtn').disabled = !canUndo();
    $('#redoBtn').disabled = !canRedo();
  };
  title.addEventListener('click', async () => {
    const v = await dialog({ title: 'ドキュメント名', fields: [{ key: 'name', label: '名前', type: 'text', value: state.docName }] });
    if (v && v.name.trim()) { state.docName = v.name.trim(); updTitle(); }
  });
  on('doc', updTitle);
  on('history', updTitle);
  $('#undoBtn').innerHTML = ICONS.undo;
  $('#redoBtn').innerHTML = ICONS.redo;
  $('#panelToggle').innerHTML = ICONS.panels;
  $('#undoBtn').addEventListener('click', undo);
  $('#redoBtn').addEventListener('click', redo);
  $('#panelToggle').addEventListener('click', togglePanels);
  updTitle();
}
export function kindName(it) {
  if (!it) return '';
  if (it instanceof PointText) return 'テキスト';
  if (it instanceof Raster) return '画像';
  if (it instanceof CompoundPath) return '複合パス';
  if (it instanceof Group) return it.clipped ? 'クリップグループ' : 'グループ';
  if (it instanceof Path) return it.closed ? 'パス (クローズ)' : 'パス (オープン)';
  if (isLayer(it)) return 'レイヤー';
  return 'オブジェクト';
}

export function initUI() {
  buildMenus();
  buildShortcutMap();
  buildToolbar();
  buildOptionsBar();
  buildStatus();
  initKeys();
  window.addEventListener('beforeunload', () => { io.scheduleAutosave(); });
  void RULER; void isEditingText;
}

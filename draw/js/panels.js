// 右側のパネル (プロパティ・レイヤー・スウォッチ) と、塗り/線のカラーエディター。
import {
  paper, state, on, emit, commit, setSelection, toast, readStyle, applyStyle, paintCss, samePaint, selectionBounds,
  fmt, toUnit, fromUnit, UNITS, FONT_FAMILIES, isLayer, newLayer, LAYER_COLORS, isEditable, requestRender, sortByZ,
  Group, CompoundPath, PointText, Raster, Path,
} from './core.js';
import * as ops from './ops.js';
import { h, numInput, kindName, docSetupDialog, transformDialog, offsetDialog } from './ui.js';
import { ICONS } from './icons.js';
import { fitArtboard } from './render.js';
import { toolOpts } from './tools.js';

const $ = (s, r = document) => r.querySelector(s);

// ================= タブ =================
let tab = 'props';
export function setPanelTab(t, show = false) {
  tab = t;
  document.querySelectorAll('#panels .tabs button').forEach((b) => b.classList.toggle('active', b.dataset.tab === t));
  document.querySelectorAll('#panels .tab-body').forEach((b) => { b.hidden = b.id !== `tab-${t}`; });
  if (show) { document.body.classList.remove('panels-hidden'); if (isNarrow()) document.body.classList.add('panels-shown'); }
  renderActive();
}
const isNarrow = () => window.matchMedia('(max-width: 760px)').matches;
export function togglePanels() {
  if (isNarrow()) document.body.classList.toggle('panels-shown');
  else document.body.classList.toggle('panels-hidden');
  window.dispatchEvent(new Event('resize'));
}
function renderActive() {
  if (tab === 'props') renderProps();
  else if (tab === 'layers') renderLayers();
  else if (tab === 'swatches') renderSwatches();
}
let pending = false;
function schedule() {
  if (pending) return;
  pending = true;
  requestAnimationFrame(() => {
    pending = false;
    const active = document.activeElement;
    const panel = $('#panels');
    if (active && panel.contains(active) && (active.tagName === 'INPUT' || active.tagName === 'SELECT') && active.type !== 'checkbox' && active.type !== 'range') {
      active.addEventListener('blur', () => schedule(), { once: true });
      return;
    }
    renderActive();
  });
}

// ================= 部品 =================
function section(title, ...kids) {
  return h('section', { class: 'psec' }, h('h3', {}, title), ...kids);
}
function row(...kids) { return h('div', { class: 'prow' }, ...kids); }
function field(label, input, cls = '') { return h('label', { class: 'pfield ' + cls }, h('span', {}, label), input); }
function iconBtn(icon, title, onclick, active = false) {
  return h('button', { class: 'ibtn' + (active ? ' active' : ''), type: 'button', title, 'aria-label': title, html: ICONS[icon] || icon, onclick });
}
function selectEl(options, value, onchange) {
  const s = h('select', { onchange: (e) => onchange(e.target.value) });
  for (const [v, l] of options) s.append(h('option', { value: v, selected: String(v) === String(value) }, l));
  return s;
}
function swatchBtn(paint, onclick, title) {
  const b = h('button', { class: 'pswatch' + (paint.type === 'none' ? ' none' : ''), type: 'button', title, onclick });
  b.style.setProperty('--paint', paintCss(paint));
  return b;
}

// ================= プロパティ =================
let refPoint = 'cc';
let linkWH = false;
let alignTo = 'selection';

function selStyle() {
  const it = state.selection[0];
  if (it && !(it instanceof Raster)) return readStyle(it) || state.style;
  return state.style;
}
function textItems() {
  const out = [];
  for (const it of state.selection) {
    if (it instanceof PointText) out.push(it);
    else if (it instanceof Group) out.push(...it.getItems({ class: PointText }));
  }
  return out;
}

function renderProps() {
  const root = $('#tab-props');
  root.innerHTML = '';
  const n = state.selection.length;
  const items = state.selection;
  if (n) root.append(h('div', { class: 'pkind' }, n === 1 ? kindName(items[0]) : `${n} 個のオブジェクト`));

  if (n) root.append(transformSection());
  if (n === 0) root.append(documentSection());
  const texts = textItems();
  if (texts.length || (n === 0 && state.tool === 'type')) root.append(textSection(texts));
  if (!(n === 1 && items[0] instanceof Raster)) root.append(appearanceSection());
  else root.append(opacitySection());
  if (n) root.append(alignSection());
  if (n) root.append(pathfinderSection());
  if (n) root.append(quickActions());
}

function transformSection() {
  const b = selectionBounds();
  const a = state.artboard;
  const fx = refPoint[1] === 'l' ? 0 : refPoint[1] === 'r' ? 1 : 0.5;
  const fy = refPoint[0] === 't' ? 0 : refPoint[0] === 'b' ? 1 : 0.5;
  const rx = b.x + b.width * fx, ry = b.y + b.height * fy;
  const U = state.units;
  const ref = h('div', { class: 'refpoint', title: '基準点' });
  for (const r of ['t', 'c', 'b']) for (const c of ['l', 'c', 'r']) {
    const k = r + c;
    ref.append(h('button', { type: 'button', class: k === refPoint ? 'on' : '', onclick: () => { refPoint = k; renderProps(); } }));
  }
  const set = (patch) => ops.setBounds(patch, refPoint, linkWH);
  // Illustrator と同じく反時計回りを正とする (paper.js は時計回りが正)
  const angle = state.selection.length === 1 ? -(state.selection[0].data.angle || 0) : 0;
  const grid = h('div', { class: 'tgrid' },
    field('X', numInput(toUnit(rx - a.x), (v) => set({ x: fromUnit(v) + a.x }), { unit: U })),
    field('Y', numInput(toUnit(ry - a.y), (v) => set({ y: fromUnit(v) + a.y }), { unit: U })),
    field('W', numInput(toUnit(b.width), (v) => set({ w: Math.max(fromUnit(v), 0.001) }), { unit: U, min: 0 })),
    field('H', numInput(toUnit(b.height), (v) => set({ h: Math.max(fromUnit(v), 0.001) }), { unit: U, min: 0 })),
  );
  const link = iconBtn('link', '縦横比を固定', () => { linkWH = !linkWH; renderProps(); }, linkWH);
  link.classList.add('link-btn');
  const rot = field('回転', numInput(angle, (v) => {
    const cur = state.selection.length === 1 ? -(state.selection[0].data.angle || 0) : 0;
    const bb = selectionBounds();
    const pv = new paper.Point(bb.x + bb.width * fx, bb.y + bb.height * fy);
    ops.rotateSelection(-(v - cur), pv);
  }, { unit: '°', step: 1 }));
  return section('変形',
    h('div', { class: 'trow' }, ref, grid, link),
    row(rot,
      iconBtn('flipH', '左右に反転', () => ops.reflectSelection('h')),
      iconBtn('flipV', '上下に反転', () => ops.reflectSelection('v')),
      h('button', { class: 'btn small', type: 'button', onclick: () => transformDialog('move') }, '移動…')),
  );
}

function documentSection() {
  const a = state.artboard;
  const U = state.units;
  return section('ドキュメント',
    row(field('幅', numInput(toUnit(a.width), (v) => { a.width = Math.max(1e-3, fromUnit(v)); commit('アートボード'); emit('artboard'); }, { unit: U, min: 0.001 })),
      field('高さ', numInput(toUnit(a.height), (v) => { a.height = Math.max(1e-3, fromUnit(v)); commit('アートボード'); emit('artboard'); }, { unit: U, min: 0.001 }))),
    row(field('単位', selectEl(Object.keys(UNITS).map((u) => [u, u]), U, (v) => { state.units = v; commit('単位'); })),
      field('背景', selectEl([['#ffffff', '白'], ['transparent', '透明'], ['#000000', '黒']].concat(['#ffffff', 'transparent', '#000000'].includes(a.background) ? [] : [[a.background, a.background]]), a.background, (v) => { a.background = v; commit('背景'); requestRender(); }))),
    row(h('button', { class: 'btn small', type: 'button', onclick: docSetupDialog }, 'ドキュメント設定…'),
      h('button', { class: 'btn small', type: 'button', onclick: fitArtboard }, '全体表示')),
    row(checkbox('定規', state.view.rulers, (v) => { state.view.rulers = v; requestRender(); }),
      checkbox('グリッド', state.view.grid, (v) => { state.view.grid = v; requestRender(); }),
      checkbox('グリッドにスナップ', state.view.snapGrid, (v) => { state.view.snapGrid = v; })),
    row(checkbox('スマートガイド', state.view.smartGuides, (v) => { state.view.smartGuides = v; }),
      checkbox('アウトライン表示', state.view.outline, (v) => { state.view.outline = v; requestRender(); })),
  );
}
function checkbox(label, checked, onchange) {
  return h('label', { class: 'pcheck' }, h('input', { type: 'checkbox', checked, onchange: (e) => onchange(e.target.checked) }), h('span', {}, label));
}

function appearanceSection() {
  const st = selStyle();
  const has = state.selection.length > 0;
  const fillBtn = swatchBtn(st.fill, (e) => { state.focus = 'fill'; emit('style'); openPaintEditor(e.currentTarget, 'fill'); }, '塗り');
  const strokeBtn = swatchBtn(st.stroke, (e) => { state.focus = 'stroke'; emit('style'); openPaintEditor(e.currentTarget, 'stroke'); }, '線');
  strokeBtn.classList.add('stroke');
  const sw = numInput(st.strokeWidth, (v) => ops.setSelectionStyle({ strokeWidth: v }, '線幅'), { min: 0, max: 1000, step: 1, unit: 'px', width: 46 });
  const strokeOpts = h('details', { class: 'pdetails' },
    h('summary', {}, '線のオプション'),
    row(h('span', { class: 'plabel' }, '線端'),
      iconBtn('capButt', '線端なし', () => ops.setSelectionStyle({ strokeCap: 'butt' }, '線端'), st.strokeCap === 'butt'),
      iconBtn('capRound', '丸型線端', () => ops.setSelectionStyle({ strokeCap: 'round' }, '線端'), st.strokeCap === 'round'),
      iconBtn('capSquare', '突出線端', () => ops.setSelectionStyle({ strokeCap: 'square' }, '線端'), st.strokeCap === 'square')),
    row(h('span', { class: 'plabel' }, '角の形状'),
      iconBtn('joinMiter', 'マイター結合', () => ops.setSelectionStyle({ strokeJoin: 'miter' }, '角の形状'), st.strokeJoin === 'miter'),
      iconBtn('joinRound', 'ラウンド結合', () => ops.setSelectionStyle({ strokeJoin: 'round' }, '角の形状'), st.strokeJoin === 'round'),
      iconBtn('joinBevel', 'ベベル結合', () => ops.setSelectionStyle({ strokeJoin: 'bevel' }, '角の形状'), st.strokeJoin === 'bevel'),
      field('比率', numInput(st.miterLimit, (v) => ops.setSelectionStyle({ miterLimit: v }, '比率'), { min: 1, max: 500, width: 36 }))),
    dashRow(st),
  );
  if (st.stroke.type !== 'none' || st.strokeWidth > 0) strokeOpts.open = !!(st.dashArray && st.dashArray.length) || detailsOpen.stroke;
  strokeOpts.addEventListener('toggle', () => { detailsOpen.stroke = strokeOpts.open; });
  const sec = section('アピアランス',
    h('div', { class: 'aprow' }, h('span', { class: 'plabel' }, '塗り'), fillBtn, paintSummary(st.fill)),
    h('div', { class: 'aprow' }, h('span', { class: 'plabel' }, '線'), strokeBtn, sw),
    strokeOpts,
  );
  if (has) sec.append(opacityRows());
  return sec;
}
const detailsOpen = { stroke: false };
function paintSummary(p) {
  const t = { none: 'なし', solid: p.color, linear: '線形グラデーション', radial: '円形グラデーション' }[p.type] || '';
  return h('span', { class: 'psum' }, t + (p.type === 'solid' && p.alpha < 1 ? ` ${Math.round(p.alpha * 100)}%` : ''));
}
function dashRow(st) {
  const dash = st.dashArray || [];
  const on = dash.length > 0;
  const vals = on ? dash.slice(0, 4) : [12, 6];
  while (vals.length < 4) vals.push(0);
  const apply = () => {
    const arr = inputs.map((i) => parseFloat(i.querySelector('input').value) || 0);
    while (arr.length && arr[arr.length - 1] === 0) arr.pop();
    ops.setSelectionStyle({ dashArray: arr.length % 2 ? arr.concat(arr) : arr }, '破線');
  };
  const inputs = vals.map((v, i) => numInput(v, () => apply(), { min: 0, width: 32 }));
  return h('div', {},
    row(checkbox('破線', on, (v) => ops.setSelectionStyle({ dashArray: v ? [12, 6] : [] }, '破線'))),
    on ? row(h('span', { class: 'plabel small' }, '線分'), inputs[0], h('span', { class: 'plabel small' }, '間隔'), inputs[1], h('span', { class: 'plabel small' }, '線分'), inputs[2], h('span', { class: 'plabel small' }, '間隔'), inputs[3]) : '',
  );
}
function opacityRows() {
  const it = state.selection[0];
  const op = Math.round((it.opacity ?? 1) * 100);
  const modes = [['normal', '通常'], ['multiply', '乗算'], ['screen', 'スクリーン'], ['overlay', 'オーバーレイ'], ['darken', '比較 (暗)'], ['lighten', '比較 (明)'],
    ['color-dodge', '覆い焼きカラー'], ['color-burn', '焼き込みカラー'], ['hard-light', 'ハードライト'], ['soft-light', 'ソフトライト'], ['difference', '差の絶対値'],
    ['exclusion', '除外'], ['hue', '色相'], ['saturation', '彩度'], ['color', 'カラー'], ['luminosity', '輝度']];
  const shadow = !!it.shadowColor;
  return h('div', {},
    h('div', { class: 'aprow' }, h('span', { class: 'plabel' }, '不透明度'),
      numInput(op, (v) => ops.setItemProps({ opacity: v / 100 }, '不透明度'), { min: 0, max: 100, unit: '%', width: 40 }),
      selectEl(modes, it.blendMode || 'normal', (v) => ops.setItemProps({ blendMode: v }, '描画モード'))),
    h('div', { class: 'aprow' }, h('span', { class: 'plabel' }, '効果'),
      checkbox('ドロップシャドウ', shadow, (v) => {
        if (v) { const c = new paper.Color(0, 0, 0, 0.5); for (const s of state.selection) { s.shadowColor = c; s.shadowBlur = 8; s.shadowOffset = new paper.Point(4, 4); } commit('ドロップシャドウ'); }
        else { for (const s of state.selection) { s.shadowColor = null; s.shadowBlur = 0; } commit('ドロップシャドウを削除'); }
      })),
    shadow ? row(
      field('X', numInput(it.shadowOffset ? it.shadowOffset.x : 0, (v) => { for (const s of state.selection) s.shadowOffset = new paper.Point(v, s.shadowOffset ? s.shadowOffset.y : 0); commit('ドロップシャドウ'); }, { width: 34 })),
      field('Y', numInput(it.shadowOffset ? it.shadowOffset.y : 0, (v) => { for (const s of state.selection) s.shadowOffset = new paper.Point(s.shadowOffset ? s.shadowOffset.x : 0, v); commit('ドロップシャドウ'); }, { width: 34 })),
      field('ぼかし', numInput(it.shadowBlur || 0, (v) => { for (const s of state.selection) s.shadowBlur = v; commit('ドロップシャドウ'); }, { min: 0, width: 34 })),
      shadowColorInput(it),
    ) : '',
  );
}
function shadowColorInput(it) {
  const c = it.shadowColor;
  const hex = c ? '#' + [c.red, c.green, c.blue].map((v) => Math.round(v * 255).toString(16).padStart(2, '0')).join('') : '#000000';
  return h('input', { type: 'color', class: 'mini-color', value: hex, title: '影の色', onchange: (e) => {
    for (const s of state.selection) { const nc = new paper.Color(e.target.value); nc.alpha = s.shadowColor ? s.shadowColor.alpha : 0.5; s.shadowColor = nc; }
    commit('ドロップシャドウ');
  } });
}
function opacitySection() { return section('アピアランス', opacityRows()); }

function textSection(texts) {
  const t = texts[0];
  const cur = t ? { fontFamily: t.fontFamily, fontSize: t.fontSize, fontWeight: t.fontWeight, leading: t.leading, justification: t.justification } : state.text;
  const fams = FONT_FAMILIES.includes(cur.fontFamily) ? FONT_FAMILIES : [cur.fontFamily, ...FONT_FAMILIES];
  const famSel = selectEl(fams.map((f) => [f, f === 'Abashiri Mincho' ? '網走明朝 (同梱)' : f]).concat([['__custom', 'その他のフォント名を入力…']]), cur.fontFamily, async (v) => {
    if (v === '__custom') {
      const name = prompt('フォント名 (端末にインストール済みのもの)', '');
      if (name) ops.setTextProps({ fontFamily: name.trim() });
      else renderProps();
      return;
    }
    ops.setTextProps({ fontFamily: v });
    if (v === 'Abashiri Mincho') document.fonts.load('16px "Abashiri Mincho"').then(() => paper.view.update(true));
  });
  famSel.classList.add('wide');
  famSel.style.fontFamily = /^(serif|sans-serif|monospace)$/.test(cur.fontFamily) ? cur.fontFamily : `"${cur.fontFamily}"`;
  return section('文字',
    row(famSel),
    row(field('サイズ', numInput(cur.fontSize, (v) => ops.setTextProps({ fontSize: v }), { min: 0.1, max: 2000, unit: 'px', width: 44 })),
      field('行送り', numInput(cur.leading || cur.fontSize * 1.2, (v) => ops.setTextProps({ leading: v }), { min: 0, unit: 'px', width: 44 }))),
    row(field('太さ', selectEl([['normal', '標準'], ['bold', '太字'], ['100', '100'], ['300', '300'], ['500', '500'], ['600', '600'], ['800', '800'], ['900', '900']], String(cur.fontWeight), (v) => ops.setTextProps({ fontWeight: v }))),
      iconBtn('justLeft', '左揃え', () => ops.setTextProps({ justification: 'left' }), cur.justification === 'left'),
      iconBtn('justCenter', '中央揃え', () => ops.setTextProps({ justification: 'center' }), cur.justification === 'center'),
      iconBtn('justRight', '右揃え', () => ops.setTextProps({ justification: 'right' }), cur.justification === 'right')),
  );
}

function alignSection() {
  const multi = state.selection.length > 1;
  return section('整列',
    row(
      iconBtn('alignLeft', '水平方向左に整列', () => ops.align('left', alignTo)),
      iconBtn('alignHCenter', '水平方向中央に整列', () => ops.align('hcenter', alignTo)),
      iconBtn('alignRight', '水平方向右に整列', () => ops.align('right', alignTo)),
      iconBtn('alignTop', '垂直方向上に整列', () => ops.align('top', alignTo)),
      iconBtn('alignVCenter', '垂直方向中央に整列', () => ops.align('vcenter', alignTo)),
      iconBtn('alignBottom', '垂直方向下に整列', () => ops.align('bottom', alignTo)),
    ),
    multi ? row(
      iconBtn('distTop', '垂直方向上に分布', () => ops.distribute('top')),
      iconBtn('distVCenter', '垂直方向中央に分布', () => ops.distribute('vcenter')),
      iconBtn('distBottom', '垂直方向下に分布', () => ops.distribute('bottom')),
      iconBtn('distLeft', '水平方向左に分布', () => ops.distribute('left')),
      iconBtn('distHCenter', '水平方向中央に分布', () => ops.distribute('hcenter')),
      iconBtn('distRight', '水平方向右に分布', () => ops.distribute('right')),
    ) : '',
    multi ? row(
      iconBtn('distVSpace', '垂直方向等間隔に分布', () => ops.distribute('vspace')),
      iconBtn('distHSpace', '水平方向等間隔に分布', () => ops.distribute('hspace')),
      field('整列', selectEl([['selection', '選択範囲'], ['artboard', 'アートボード']], alignTo, (v) => { alignTo = v; })),
    ) : row(h('span', { class: 'muted small' }, '1 つだけ選択時はアートボードに整列します')),
  );
}

function pathfinderSection() {
  return section('パスファインダー',
    row(
      iconBtn('unite', '合体', () => ops.pathfinder('unite')),
      iconBtn('minusFront', '前面オブジェクトで型抜き', () => ops.pathfinder('minusFront')),
      iconBtn('intersect', '交差', () => ops.pathfinder('intersect')),
      iconBtn('exclude', '中マド', () => ops.pathfinder('exclude')),
    ),
    row(
      iconBtn('divide', '分割', () => ops.pathfinder('divide')),
      iconBtn('trim', '刈り込み', () => ops.pathfinder('trim')),
      iconBtn('merge', '合流', () => ops.pathfinder('merge')),
      iconBtn('crop', '切り抜き', () => ops.pathfinder('crop')),
      iconBtn('minusBack', '背面オブジェクトで型抜き', () => ops.pathfinder('minusBack')),
    ),
  );
}

function quickActions() {
  const items = state.selection;
  const one = items.length === 1 ? items[0] : null;
  const b = (label, fn) => h('button', { class: 'btn small', type: 'button', onclick: fn }, label);
  const list = [];
  if (items.length > 1) list.push(b('グループ', ops.group));
  if (items.some((i) => i instanceof Group && !isLayer(i))) list.push(b('グループ解除', ops.ungroup));
  if (one instanceof Group) list.push(b('グループを編集', () => ops.enterIsolation(one)));
  if (items.length > 1) list.push(b('クリッピングマスク', ops.makeClip));
  if (items.some((i) => i instanceof Group && i.clipped)) list.push(b('マスクを解除', ops.releaseClip));
  if (items.length > 1 && items.every((i) => i instanceof Path || i instanceof CompoundPath)) list.push(b('複合パス', ops.makeCompound));
  if (items.some((i) => i instanceof CompoundPath)) list.push(b('複合パスを解除', ops.releaseCompound));
  if (items.some((i) => !(i instanceof PointText) && !(i instanceof Raster))) {
    list.push(b('パスのオフセット…', offsetDialog));
    list.push(b('線をアウトライン', ops.outlineStroke));
  }
  if (items.some((i) => i instanceof Path && !i.closed)) list.push(b('連結/閉じる', ops.joinPaths));
  const arrange = row(
    b('最前面', () => ops.arrange('front')), b('前面', () => ops.arrange('forward')),
    b('背面', () => ops.arrange('backward')), b('最背面', () => ops.arrange('back')),
  );
  const misc = row(b('複製', () => { const c = ops.duplicate(state.selection, new paper.Point(10, 10)); setSelection(c); commit('複製'); }), b('ロック', ops.lockSelection), b('隠す', ops.hideSelection), b('削除', ops.deleteSelection));
  return section('クイック操作', h('div', { class: 'qa' }, ...list), h('div', { class: 'plabel small' }, '重ね順'), arrange, misc);
}

// ================= カラーエディター =================
let popover = null;
export function closePaintEditor() {
  if (popover) { popover.close(); popover = null; }
}
const DEFAULT_GRADIENT = { type: 'linear', angle: 0, stops: [{ color: '#ffffff', alpha: 1, offset: 0 }, { color: '#000000', alpha: 1, offset: 1 }] };

export function openPaintEditor(anchor, which) {
  closePaintEditor();
  const start = JSON.parse(JSON.stringify(selStyle()[which] || { type: 'none' }));
  let paint = JSON.parse(JSON.stringify(start));
  let stopIdx = 0;
  let changed = false;
  const el = h('div', { class: 'paint-pop' });
  const apply = () => {
    changed = true;
    state.style[which] = JSON.parse(JSON.stringify(paint));
    for (const it of state.selection) applyStyle(it, { [which]: paint });
    emit('style');
    requestRender();
  };
  const close = () => {
    el.remove();
    document.removeEventListener('pointerdown', outside, true);
    document.removeEventListener('keydown', onKey, true);
    if (changed && state.selection.length && !samePaint(start, paint)) commit(which === 'fill' ? '塗り' : '線');
    pushRecent(paint);
    schedule();
  };
  const outside = (e) => { if (!el.contains(e.target) && e.target !== anchor && !anchor.contains(e.target)) { popover = null; close(); } };
  const onKey = (e) => { if (e.key === 'Escape') { e.stopPropagation(); popover = null; close(); } };
  popover = { close };

  let render = () => {
    el.innerHTML = '';
    el.append(h('div', { class: 'pp-head' }, h('b', {}, which === 'fill' ? '塗り' : '線'),
      h('button', { class: 'ibtn close', type: 'button', onclick: () => { popover = null; close(); } }, '×')));
    const types = h('div', { class: 'seg' });
    for (const [t, l] of [['none', 'なし'], ['solid', '単色'], ['linear', '線形'], ['radial', '円形']]) {
      types.append(h('button', { type: 'button', class: paint.type === t ? 'on' : '', onclick: () => {
        if (t === paint.type) return;
        if (t === 'none') paint = { type: 'none' };
        else if (t === 'solid') paint = { type: 'solid', color: paint.stops ? paint.stops[paint.stops.length - 1].color : (paint.color || '#000000'), alpha: 1 };
        else if (paint.type === 'linear' || paint.type === 'radial') paint = { ...paint, type: t };
        else paint = { ...JSON.parse(JSON.stringify(DEFAULT_GRADIENT)), type: t, stops: [{ color: '#ffffff', alpha: 1, offset: 0 }, { color: paint.color || '#000000', alpha: 1, offset: 1 }] };
        stopIdx = 0;
        apply();
        render();
      } }, l));
    }
    el.append(types);
    if (paint.type === 'solid') el.append(colorEditor(paint, () => apply()));
    else if (paint.type === 'linear' || paint.type === 'radial') el.append(gradientEditor());
    el.append(swatchGrid((p) => {
      if (p.type === 'solid' && (paint.type === 'linear' || paint.type === 'radial')) {
        paint.stops[stopIdx].color = p.color; paint.stops[stopIdx].alpha = p.alpha;
      } else paint = JSON.parse(JSON.stringify(p));
      apply();
      render();
    }));
  };
  const gradientEditor = () => {
    const wrap = h('div', { class: 'grad-ed' });
    const bar = h('div', { class: 'grad-bar' });
    const sorted = () => paint.stops;
    bar.style.background = paintCss({ ...paint, type: 'linear', angle: 0 });
    const markers = h('div', { class: 'grad-markers' });
    sorted().forEach((s, i) => {
      const m = h('div', { class: 'grad-stop' + (i === stopIdx ? ' on' : ''), style: { left: `${s.offset * 100}%` } });
      m.style.setProperty('--c', s.color);
      m.addEventListener('pointerdown', (e) => {
        e.preventDefault();
        stopIdx = i;
        const r = markers.getBoundingClientRect();
        m.setPointerCapture(e.pointerId);
        const mv = (ev) => {
          paint.stops[i].offset = Math.min(1, Math.max(0, (ev.clientX - r.left) / r.width));
          m.style.left = `${paint.stops[i].offset * 100}%`;
          bar.style.background = paintCss({ ...paint, type: 'linear', angle: 0, stops: paint.stops.slice().sort((a, b) => a.offset - b.offset) });
          apply();
        };
        const up = () => {
          m.removeEventListener('pointermove', mv);
          m.removeEventListener('pointerup', up);
          const cur = paint.stops[i];
          paint.stops.sort((a, b) => a.offset - b.offset);
          stopIdx = paint.stops.indexOf(cur);
          apply();
          render();
        };
        m.addEventListener('pointermove', mv);
        m.addEventListener('pointerup', up);
      });
      markers.append(m);
    });
    bar.addEventListener('click', (e) => {
      const r = bar.getBoundingClientRect();
      const off = Math.min(1, Math.max(0, (e.clientX - r.left) / r.width));
      const near = paint.stops.slice().sort((a, b) => Math.abs(a.offset - off) - Math.abs(b.offset - off))[0];
      paint.stops.push({ color: near.color, alpha: near.alpha, offset: off });
      paint.stops.sort((a, b) => a.offset - b.offset);
      stopIdx = paint.stops.findIndex((s) => s.offset === off);
      apply();
      render();
    });
    wrap.append(h('div', { class: 'plabel small' }, 'バーをクリックで分岐点を追加、マーカーをドラッグで移動'), bar, markers);
    const s = paint.stops[stopIdx] || paint.stops[0];
    wrap.append(colorEditor(s, () => { bar.style.background = paintCss({ ...paint, type: 'linear', angle: 0 }); apply(); markers.children[stopIdx] && markers.children[stopIdx].style.setProperty('--c', s.color); }));
    wrap.append(row(
      field('位置', numInput(Math.round(s.offset * 100), (v) => { s.offset = v / 100; paint.stops.sort((a, b) => a.offset - b.offset); stopIdx = paint.stops.indexOf(s); apply(); render(); }, { min: 0, max: 100, unit: '%', width: 36 })),
      paint.type === 'linear' ? field('角度', numInput(paint.angle || 0, (v) => { paint.angle = v; apply(); }, { unit: '°', width: 36 })) : '',
      h('button', { class: 'btn small', type: 'button', disabled: paint.stops.length <= 2, onclick: () => { paint.stops.splice(stopIdx, 1); stopIdx = 0; apply(); render(); } }, '分岐点を削除'),
      h('button', { class: 'btn small', type: 'button', title: '反転', onclick: () => { paint.stops = paint.stops.map((x) => ({ ...x, offset: 1 - x.offset })).reverse(); apply(); render(); } }, '⇄'),
    ));
    return wrap;
  };
  const place = () => {
    const r = anchor.isConnected ? anchor.getBoundingClientRect() : lastAnchorRect;
    lastAnchorRect = r;
    const pr = el.getBoundingClientRect();
    let x = r.right + 8, y = r.top;
    if (x + pr.width > innerWidth - 8) x = Math.max(8, r.left - pr.width - 8);
    if (y + pr.height > innerHeight - 8) y = Math.max(8, innerHeight - pr.height - 8);
    if (innerWidth < 700) { x = Math.max(8, (innerWidth - pr.width) / 2); y = Math.max(8, innerHeight - pr.height - 8); }
    el.style.left = x + 'px';
    el.style.top = y + 'px';
  };
  let lastAnchorRect = anchor.getBoundingClientRect();
  const render0 = render;
  render = () => { render0(); if (el.isConnected) place(); };
  render();
  document.body.append(el);
  place();
  setTimeout(() => {
    document.addEventListener('pointerdown', outside, true);
    document.addEventListener('keydown', onKey, true);
  }, 0);
}

function hexToRgb(hex) { const n = parseInt(hex.slice(1), 16); return [(n >> 16) & 255, (n >> 8) & 255, n & 255]; }
function rgbToHex(r, g, b) { return '#' + [r, g, b].map((v) => Math.max(0, Math.min(255, Math.round(v))).toString(16).padStart(2, '0')).join(''); }
function rgbToHsb(r, g, b) {
  r /= 255; g /= 255; b /= 255;
  const max = Math.max(r, g, b), min = Math.min(r, g, b), d = max - min;
  let hh = 0;
  if (d) {
    if (max === r) hh = ((g - b) / d) % 6;
    else if (max === g) hh = (b - r) / d + 2;
    else hh = (r - g) / d + 4;
    hh *= 60;
    if (hh < 0) hh += 360;
  }
  return [hh, max ? d / max * 100 : 0, max * 100];
}
function hsbToRgb(hh, s, v) {
  s /= 100; v /= 100;
  const c = v * s, x = c * (1 - Math.abs(((hh / 60) % 2) - 1)), m = v - c;
  let r = 0, g = 0, b = 0;
  if (hh < 60) [r, g, b] = [c, x, 0]; else if (hh < 120) [r, g, b] = [x, c, 0]; else if (hh < 180) [r, g, b] = [0, c, x];
  else if (hh < 240) [r, g, b] = [0, x, c]; else if (hh < 300) [r, g, b] = [x, 0, c]; else [r, g, b] = [c, 0, x];
  return [(r + m) * 255, (g + m) * 255, (b + m) * 255];
}

/** 色 (obj.color, obj.alpha を編集) */
function colorEditor(obj, onChange) {
  const wrap = h('div', { class: 'color-ed' });
  let [hh, ss, vv] = rgbToHsb(...hexToRgb(obj.color));
  const sv = h('div', { class: 'sv' });
  const svKnob = h('div', { class: 'sv-knob' });
  sv.append(svKnob);
  const hue = h('input', { type: 'range', min: 0, max: 360, step: 1, value: hh, class: 'hue' });
  const alpha = h('input', { type: 'range', min: 0, max: 100, step: 1, value: Math.round((obj.alpha ?? 1) * 100), class: 'alpha' });
  const hex = h('input', { type: 'text', class: 'hex', value: obj.color, maxlength: 7, spellcheck: false });
  const native = h('input', { type: 'color', value: obj.color, class: 'native', title: 'システムのカラーピッカー' });
  const rgbIn = hexToRgb(obj.color).map((v, i) => h('input', { type: 'text', inputmode: 'numeric', class: 'rgb', value: v, title: 'RGB'[i] }));
  const aTxt = h('span', { class: 'a-txt' }, `${Math.round((obj.alpha ?? 1) * 100)}%`);
  const sync = (from) => {
    const rgb = hsbToRgb(hh, ss, vv);
    obj.color = rgbToHex(...rgb);
    sv.style.setProperty('--hue', `hsl(${hh},100%,50%)`);
    svKnob.style.left = `${ss}%`;
    svKnob.style.top = `${100 - vv}%`;
    if (from !== 'hex') hex.value = obj.color;
    if (from !== 'native') native.value = obj.color;
    if (from !== 'rgb') hexToRgb(obj.color).forEach((v, i) => { rgbIn[i].value = v; });
    if (from !== 'hue') hue.value = hh;
    alpha.style.setProperty('--c', obj.color);
    onChange();
  };
  const svDrag = (e) => {
    const r = sv.getBoundingClientRect();
    ss = Math.min(100, Math.max(0, (e.clientX - r.left) / r.width * 100));
    vv = Math.min(100, Math.max(0, 100 - (e.clientY - r.top) / r.height * 100));
    sync('sv');
  };
  sv.addEventListener('pointerdown', (e) => {
    sv.setPointerCapture(e.pointerId);
    svDrag(e);
    const mv = (ev) => svDrag(ev);
    const up = () => { sv.removeEventListener('pointermove', mv); sv.removeEventListener('pointerup', up); };
    sv.addEventListener('pointermove', mv);
    sv.addEventListener('pointerup', up);
  });
  hue.addEventListener('input', () => { hh = +hue.value; sync('hue'); });
  alpha.addEventListener('input', () => { obj.alpha = +alpha.value / 100; aTxt.textContent = `${alpha.value}%`; onChange(); });
  const fromHex = (v, from) => {
    if (!/^#?[0-9a-f]{6}$/i.test(v.trim()) && !/^#?[0-9a-f]{3}$/i.test(v.trim())) return;
    let x = v.trim().replace('#', '');
    if (x.length === 3) x = x.split('').map((c) => c + c).join('');
    [hh, ss, vv] = rgbToHsb(...hexToRgb('#' + x));
    sync(from);
  };
  hex.addEventListener('change', () => fromHex(hex.value, 'hex'));
  hex.addEventListener('keydown', (e) => { if (e.key === 'Enter') fromHex(hex.value, 'hex'); });
  native.addEventListener('input', () => fromHex(native.value, 'native'));
  rgbIn.forEach((inp) => inp.addEventListener('change', () => {
    const v = rgbIn.map((i) => Math.max(0, Math.min(255, parseInt(i.value, 10) || 0)));
    [hh, ss, vv] = rgbToHsb(...v);
    sync('rgb');
  }));
  wrap.append(sv, h('div', { class: 'sliders' }, hue, h('div', { class: 'alpha-wrap' }, alpha, aTxt)),
    h('div', { class: 'color-fields' }, native, hex, ...rgbIn));
  sv.style.setProperty('--hue', `hsl(${hh},100%,50%)`);
  svKnob.style.left = `${ss}%`;
  svKnob.style.top = `${100 - vv}%`;
  alpha.style.setProperty('--c', obj.color);
  return wrap;
}

// ================= スウォッチ =================
const BASE_SWATCHES = [
  '#ffffff', '#000000', '#e6e6e6', '#cccccc', '#999999', '#666666', '#333333', '#1a1a1a',
  '#ff0000', '#ff6600', '#ffcc00', '#ffff00', '#99cc00', '#00b050', '#00a99d', '#00ccff',
  '#0070c0', '#002060', '#7030a0', '#cc00cc', '#ff3399', '#ff99cc', '#ffcc99', '#c69c6d',
  '#8b5a2b', '#603813', '#f15a24', '#fbb03b', '#8cc63f', '#29abe2', '#2e3192', '#662d91',
  '#ed1e79', '#c1272d', '#d9e021', '#22b573', '#1b1464', '#93278f', '#ffe5e5', '#e5f4ff',
].map((c) => ({ type: 'solid', color: c, alpha: 1 }));
const BASE_GRADIENTS = [
  { type: 'linear', angle: 0, stops: [{ color: '#ffffff', alpha: 1, offset: 0 }, { color: '#000000', alpha: 1, offset: 1 }] },
  { type: 'radial', angle: 0, stops: [{ color: '#ffffff', alpha: 1, offset: 0 }, { color: '#000000', alpha: 1, offset: 1 }] },
  { type: 'linear', angle: 0, stops: [{ color: '#f9d423', alpha: 1, offset: 0 }, { color: '#ff4e50', alpha: 1, offset: 1 }] },
  { type: 'linear', angle: 0, stops: [{ color: '#00c6ff', alpha: 1, offset: 0 }, { color: '#0072ff', alpha: 1, offset: 1 }] },
  { type: 'linear', angle: 0, stops: [{ color: '#a8e063', alpha: 1, offset: 0 }, { color: '#56ab2f', alpha: 1, offset: 1 }] },
  { type: 'linear', angle: 0, stops: [{ color: '#ff0000', alpha: 1, offset: 0 }, { color: '#ffff00', alpha: 1, offset: 0.2 }, { color: '#00ff00', alpha: 1, offset: 0.4 }, { color: '#00ffff', alpha: 1, offset: 0.6 }, { color: '#0000ff', alpha: 1, offset: 0.8 }, { color: '#ff00ff', alpha: 1, offset: 1 }] },
  { type: 'linear', angle: 0, stops: [{ color: '#000000', alpha: 0, offset: 0 }, { color: '#000000', alpha: 1, offset: 1 }] },
  { type: 'radial', angle: 0, stops: [{ color: '#fff6b7', alpha: 1, offset: 0 }, { color: '#f6416c', alpha: 1, offset: 1 }] },
];
function loadUserSwatches() { try { return JSON.parse(localStorage.getItem('vs-swatches') || '[]'); } catch { return []; } }
function saveUserSwatches(list) { try { localStorage.setItem('vs-swatches', JSON.stringify(list)); } catch { /* noop */ } }
function loadRecent() { try { return JSON.parse(localStorage.getItem('vs-recent') || '[]'); } catch { return []; } }
function pushRecent(p) {
  if (!p || p.type === 'none') return;
  const list = loadRecent().filter((x) => !samePaint(x, p));
  list.unshift(p);
  try { localStorage.setItem('vs-recent', JSON.stringify(list.slice(0, 10))); } catch { /* noop */ }
}

function swatchGrid(onPick) {
  const wrap = h('div', { class: 'sw-wrap' });
  const recent = loadRecent();
  const mk = (list) => {
    const g = h('div', { class: 'sw-grid' });
    for (const p of list) {
      const b = h('button', { class: 'sw' + (p.type === 'none' ? ' none' : ''), type: 'button', title: p.type === 'solid' ? p.color : 'グラデーション' });
      b.style.setProperty('--paint', paintCss(p));
      b.addEventListener('click', () => onPick(p));
      g.append(b);
    }
    return g;
  };
  if (recent.length) wrap.append(h('div', { class: 'plabel small' }, '最近使用したカラー'), mk(recent));
  wrap.append(h('div', { class: 'plabel small' }, 'スウォッチ'), mk([{ type: 'none' }, ...BASE_SWATCHES.slice(0, 23), ...loadUserSwatches()]));
  return wrap;
}

function renderSwatches() {
  const root = $('#tab-swatches');
  root.innerHTML = '';
  const user = loadUserSwatches();
  const apply = (p) => ops.setSelectionStyle({ [state.focus]: JSON.parse(JSON.stringify(p)) }, 'スウォッチ');
  const grid = (list, removable) => {
    const g = h('div', { class: 'sw-grid big' });
    list.forEach((p, i) => {
      const b = h('button', { class: 'sw' + (p.type === 'none' ? ' none' : ''), type: 'button', title: p.type === 'solid' ? p.color : p.type === 'none' ? 'なし' : 'グラデーション' + (removable ? '（右クリックで削除）' : '') });
      b.style.setProperty('--paint', paintCss(p));
      b.addEventListener('click', () => apply(p));
      if (removable) b.addEventListener('contextmenu', (e) => { e.preventDefault(); user.splice(i, 1); saveUserSwatches(user); renderSwatches(); });
      g.append(b);
    });
    return g;
  };
  root.append(
    h('div', { class: 'sw-head' }, h('span', {}, `適用先: ${state.focus === 'fill' ? '塗り' : '線'}`),
      h('button', { class: 'btn small', type: 'button', onclick: () => { state.focus = state.focus === 'fill' ? 'stroke' : 'fill'; emit('style'); renderSwatches(); } }, '塗り/線 切替 (X)')),
    section('カラー', grid([{ type: 'none' }, ...BASE_SWATCHES], false)),
    section('グラデーション', grid(BASE_GRADIENTS, false)),
    section('マイスウォッチ',
      user.length ? grid(user, true) : h('p', { class: 'muted small' }, '現在の色を追加して保存できます (右クリックで削除)'),
      row(h('button', { class: 'btn small', type: 'button', onclick: () => {
        const p = selStyle()[state.focus];
        if (!p || p.type === 'none') return toast('追加する色がありません');
        if (user.some((x) => samePaint(x, p))) return toast('すでに登録されています');
        user.push(p);
        saveUserSwatches(user);
        renderSwatches();
      } }, '＋ 現在の色を追加'))),
  );
}

// ================= レイヤー =================
const expanded = new Set();
let dragInfo = null;
function itemLabel(it) {
  if (it.name) return it.name;
  if (it instanceof PointText) return `<テキスト> ${it.content.slice(0, 16)}`;
  if (it instanceof Raster) return '<画像>';
  if (it instanceof CompoundPath) return '<複合パス>';
  if (it instanceof Group) return it.clipped ? '<クリップグループ>' : '<グループ>';
  if (it instanceof Path) return it.clipMask ? '<クリッピングパス>' : '<パス>';
  return '<オブジェクト>';
}
function renderLayers() {
  const root = $('#tab-layers');
  root.innerHTML = '';
  const tools = h('div', { class: 'layer-tools' },
    iconBtn('plus', '新規レイヤー', () => { newLayer(); commit('新規レイヤー'); }),
    iconBtn('trash', 'レイヤー/選択を削除', () => {
      if (state.selection.length) return ops.deleteSelection();
      const l = paper.project.activeLayer;
      if (paper.project.layers.length <= 1) return toast('最後のレイヤーは削除できません');
      l.remove();
      paper.project.layers[paper.project.layers.length - 1].activate();
      commit('レイヤーを削除');
    }),
    h('button', { class: 'btn small', type: 'button', title: '選択中のオブジェクトをアクティブレイヤーへ移動', onclick: () => ops.sendToLayer(paper.project.activeLayer) }, '選択をこのレイヤーへ'),
  );
  root.append(tools);
  const list = h('div', { class: 'layer-list' });
  let count = 0;
  const selSet = new Set(state.selection);
  const addRow = (it, depth) => {
    if (count++ > 600) return;
    const layer = isLayer(it);
    const hasKids = it.children && it.children.length && !(it instanceof CompoundPath);
    const open = expanded.has(it.id) || (layer && !expanded.has(-it.id));
    const selected = selSet.has(it);
    const containsSel = !selected && state.selection.some((s) => s.isDescendant && s.isDescendant(it));
    const r = h('div', {
      class: 'lrow' + (layer ? ' layer' : '') + (selected ? ' sel' : '') + (layer && it === paper.project.activeLayer ? ' active' : ''),
      draggable: 'true', style: { paddingLeft: `${4 + depth * 14}px` },
    });
    const color = layer ? it.data.color : (it.parent && (function f(x) { while (x && !isLayer(x)) x = x.parent; return x ? x.data.color : '#888'; })(it));
    r.append(
      h('button', { class: 'lb eye', type: 'button', title: '表示/非表示', html: it.visible ? ICONS.eye : ICONS.eyeOff, onclick: (e) => { e.stopPropagation(); it.visible = !it.visible; if (!it.visible) setSelection(state.selection.filter((s) => s !== it && !s.isDescendant(it))); commit(it.visible ? '表示' : '隠す'); } }),
      h('button', { class: 'lb lock' + (it.locked ? ' on' : ''), type: 'button', title: 'ロック/ロック解除', html: it.locked ? ICONS.lock : '', onclick: (e) => { e.stopPropagation(); it.locked = !it.locked; if (it.locked) setSelection(state.selection.filter((s) => s !== it && !s.isDescendant(it))); commit(it.locked ? 'ロック' : 'ロック解除'); } }),
      h('button', { class: 'lb twist' + (open ? ' open' : ''), type: 'button', html: hasKids ? ICONS.chevron : '', onclick: (e) => {
        e.stopPropagation();
        if (layer) { if (open) expanded.add(-it.id); else expanded.delete(-it.id); } else if (open) expanded.delete(it.id); else expanded.add(it.id);
        renderLayers();
      } }),
      h('span', { class: 'lcolor', style: { background: color } }),
      h('span', { class: 'lname' }, layer ? (it.name || 'レイヤー') : itemLabel(it)),
      h('span', { class: 'ltarget' + (selected ? ' on' : containsSel ? ' part' : ''), style: { '--c': color } }),
    );
    r.addEventListener('click', (e) => {
      if (layer) { it.activate(); if (e.shiftKey || e.altKey) setSelection(it.children.filter(isEditable)); emit('doc'); schedule(); return; }
      if (!isEditable(it)) return toast('ロックまたは非表示です');
      let target = it;
      if (state.isolated && !(it.isDescendant(state.isolated))) ops.exitIsolation();
      // 階層の深いアイテムは、その親グループを分離して選択
      if (!isLayer(it.parent) && it.parent !== state.isolated && !(it.parent instanceof CompoundPath)) {
        state.isolated = it.parent;
      } else if (isLayer(it.parent) && state.isolated) state.isolated = null;
      if (it.parent instanceof CompoundPath) target = it.parent;
      const l = (function f(x) { while (x && !isLayer(x)) x = x.parent; return x; })(it);
      if (l) l.activate();
      if (e.shiftKey || e.metaKey || e.ctrlKey) setSelection(selSet.has(target) ? state.selection.filter((s) => s !== target) : [...state.selection, target]);
      else setSelection([target]);
      emit('doc');
    });
    r.addEventListener('dblclick', (e) => {
      e.stopPropagation();
      const nameEl = r.querySelector('.lname');
      const inp = h('input', { type: 'text', class: 'lrename', value: it.name || (layer ? '' : '') });
      nameEl.replaceWith(inp);
      inp.focus();
      inp.select();
      const done = (save) => { if (save) { it.name = inp.value.trim() || (layer ? it.name : null); commit('名前を変更'); } else renderLayers(); };
      inp.addEventListener('keydown', (ev) => { ev.stopPropagation(); if (ev.key === 'Enter') inp.blur(); if (ev.key === 'Escape') { inp.dataset.cancel = '1'; inp.blur(); } });
      inp.addEventListener('blur', () => done(!inp.dataset.cancel));
    });
    r.addEventListener('dragstart', (e) => { dragInfo = { item: it }; e.dataTransfer.effectAllowed = 'move'; e.dataTransfer.setData('text/plain', 'layer'); });
    r.addEventListener('dragover', (e) => {
      if (!dragInfo || dragInfo.item === it || it.isDescendant(dragInfo.item)) return;
      if (isLayer(dragInfo.item) && !layer) return;
      e.preventDefault();
      const rr = r.getBoundingClientRect();
      const y = (e.clientY - rr.top) / rr.height;
      const zone = (layer || it instanceof Group) && !isLayer(dragInfo.item) && y > 0.3 && y < 0.7 ? 'into' : y < 0.5 ? 'above' : 'below';
      r.dataset.drop = zone;
    });
    r.addEventListener('dragleave', () => { delete r.dataset.drop; });
    r.addEventListener('drop', (e) => {
      e.preventDefault();
      const zone = r.dataset.drop;
      delete r.dataset.drop;
      if (!dragInfo || !zone) return;
      const src = dragInfo.item;
      dragInfo = null;
      if (zone === 'into') it.addChild(src);
      else if (zone === 'above') src.insertAbove(it);
      else src.insertBelow(it);
      if (state.isolated && !src.isDescendant(state.isolated)) state.isolated = null;
      commit('重ね順');
    });
    list.append(r);
    if (hasKids && open) for (const c of it.children.slice().reverse()) addRow(c, depth + 1);
  };
  for (const l of paper.project.layers.slice().reverse()) addRow(l, 0);
  if (count > 600) list.append(h('div', { class: 'muted small' }, '表示件数の上限に達しました'));
  root.append(list);
}

export function initPanels() {
  document.querySelectorAll('#panels .tabs button').forEach((b) => b.addEventListener('click', () => setPanelTab(b.dataset.tab)));
  on('selection', schedule);
  on('doc', schedule);
  on('style', () => { if (tab !== 'layers') schedule(); });
  on('tool', () => { if (tab === 'props') schedule(); });
  on('artboard', schedule);
  setPanelTab('props');
  void sortByZ; void LAYER_COLORS; void toolOpts; void fmt;
}

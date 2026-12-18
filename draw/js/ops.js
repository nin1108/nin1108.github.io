// 選択オブジェクトに対するコマンド群 (編集・重ね順・変形・整列・パスファインダーなど)。
import {
  paper, state, emit, commit, setSelection, clearSelection, selectionBounds, sortByZ, toast, addItem,
  applyStyle, readStyle, leafPaths, shapeLeaves, isShape, selectableScopeItems, isLayer, insertTarget, samePaint,
  Path, CompoundPath, Group, PointText, Raster, requestRender,
} from './core.js';

const sel = () => state.selection.filter((it) => it.parent);
function needSel(n = 1) {
  if (sel().length < n) { toast(n > 1 ? `${n} つ以上のオブジェクトを選択してください` : 'オブジェクトを選択してください'); return false; }
  return true;
}

// ---------- 削除・クリップボード ----------
export function deleteSelection() {
  if (state.segSel.size && state.tool === 'direct') return deleteSegments();
  const items = sel();
  if (!items.length) return;
  for (const it of items) it.remove();
  clearSelection();
  commit('消去');
}
function deleteSegments() {
  const byPath = new Map();
  for (const s of state.segSel) {
    if (!s.path) continue;
    if (!byPath.has(s.path)) byPath.set(s.path, []);
    byPath.get(s.path).push(s);
  }
  for (const [path, segs] of byPath) {
    if (segs.length >= path.segments.length) { removeLeaf(path); continue; }
    if (path.closed) {
      // 閉じたパスから点を消すと Illustrator 同様に開いたパスになる
      const idx = new Set(segs.map((s) => s.index));
      const n = path.segments.length;
      let start = 0;
      while (start < n && !idx.has(start)) start++;
      const pieces = [];
      let cur = [];
      for (let k = 1; k <= n; k++) {
        const i = (start + k) % n;
        if (idx.has(i)) { if (cur.length) pieces.push(cur); cur = []; } else cur.push(path.segments[i].clone());
      }
      if (cur.length) pieces.push(cur);
      makePieces(path, pieces);
    } else {
      const pieces = [];
      let cur = [];
      const idx = new Set(segs.map((s) => s.index));
      path.segments.forEach((s, i) => { if (idx.has(i)) { if (cur.length) pieces.push(cur); cur = []; } else cur.push(s.clone()); });
      if (cur.length) pieces.push(cur);
      makePieces(path, pieces);
    }
  }
  state.segSel = new Set();
  setSelection(sel().filter((it) => it.parent));
  commit('アンカーポイントを削除');
}
function makePieces(path, pieces) {
  const good = pieces.filter((p) => p.length >= 2);
  if (!good.length) { removeLeaf(path); return; }
  path.segments = good[0];
  path.closed = false;
  let prev = path;
  for (let i = 1; i < good.length; i++) {
    const np = path.clone({ insert: false });
    np.segments = good[i];
    np.closed = false;
    np.insertAbove(prev);
    prev = np;
  }
}
function removeLeaf(path) {
  const parent = path.parent;
  path.remove();
  if (parent instanceof CompoundPath && !parent.children.length) parent.remove();
  else if (parent instanceof Group && !parent.children.length) parent.remove();
}

let clipboard = null;
export function copy() {
  const items = sortByZ(sel());
  if (!items.length) return false;
  clipboard = { json: items.map((it) => it.exportJSON({ asString: true })), bounds: selectionBounds(items) };
  try {
    const svg = itemsToSVGString(items);
    lastSvgText = svg;
    if (navigator.clipboard && window.isSecureContext) navigator.clipboard.writeText(svg).catch(() => {});
  } catch { /* noop */ }
  return true;
}
let lastSvgText = null;
export function lastSVG() { return lastSvgText; }
export function cut() {
  if (!copy()) return;
  for (const it of sel()) it.remove();
  clearSelection();
  commit('カット');
}
export function hasClipboard() { return !!clipboard; }
export function paste(mode = 'center') {
  if (!clipboard) return false;
  const created = [];
  const target = insertTarget();
  let anchor = null;
  if ((mode === 'front' || mode === 'back') && sel().length) {
    const s = sortByZ(sel());
    anchor = mode === 'front' ? s[s.length - 1] : s[0];
  }
  for (const j of clipboard.json) {
    const it = paper.project.importJSON(j);
    if (anchor && mode === 'front') { it.insertAbove(anchor); anchor = it; }
    else if (anchor && mode === 'back') it.insertBelow(anchor);
    else if (mode === 'back') target.insertChild(created.length, it);
    else target.addChild(it);
    created.push(it);
  }
  if (mode === 'center') {
    const b = selectionBounds(created);
    if (b) {
      const c = paper.view.center;
      const d = c.subtract(b.center);
      for (const it of created) it.translate(d);
    }
  }
  setSelection(created);
  commit('ペースト');
  return true;
}
export function itemsToSVGString(items) {
  const b = selectionBounds(items);
  const g = new Group({ insert: false });
  for (const it of items) g.addChild(it.clone({ insert: false }));
  const svg = g.exportSVG({ asString: true, bounds: 'content' });
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="${b.x} ${b.y} ${b.width} ${b.height}" width="${b.width}" height="${b.height}">${svg}</svg>`;
}
export function duplicate(items = sel(), offset = new paper.Point(0, 0)) {
  const out = [];
  for (const it of sortByZ(items)) {
    const c = it.clone();
    c.insertAbove(it);
    c.translate(offset);
    out.push(c);
  }
  return out;
}

// ---------- 選択 ----------
export function selectAll() {
  setSelection(selectableScopeItems());
}
export function deselect() {
  if (state.isolated && !state.selection.length) exitIsolation();
  clearSelection();
}
export function inverseSelection() {
  const cur = new Set(sel());
  setSelection(selectableScopeItems().filter((it) => !cur.has(it)));
}
export function selectSame(prop) {
  const base = sel()[0];
  if (!base) return needSel();
  const bs = readStyle(base);
  const items = selectableScopeItems().filter((it) => {
    const s = readStyle(it);
    if (!s || !bs) return false;
    if (prop === 'fill') return samePaint(s.fill, bs.fill);
    if (prop === 'stroke') return samePaint(s.stroke, bs.stroke);
    if (prop === 'strokeWidth') return Math.abs(s.strokeWidth - bs.strokeWidth) < 1e-6;
    if (prop === 'opacity') return Math.abs(it.opacity - base.opacity) < 1e-6;
    if (prop === 'appearance') return samePaint(s.fill, bs.fill) && samePaint(s.stroke, bs.stroke) && s.strokeWidth === bs.strokeWidth;
    return false;
  });
  setSelection(items);
}
export function enterIsolation(group) {
  if (!(group instanceof Group) || isLayer(group)) return;
  state.isolated = group;
  setSelection([]);
  emit('doc');
}
export function exitIsolation() {
  if (!state.isolated) return;
  const g = state.isolated;
  state.isolated = null;
  setSelection(g.parent ? [g] : []);
  emit('doc');
}

// ---------- グループ・重ね順・ロック ----------
export function group() {
  if (!needSel()) return;
  const items = sortByZ(sel());
  const top = items[items.length - 1];
  const g = new Group();
  g.insertAbove(top);
  g.addChildren(items);
  setSelection([g]);
  commit('グループ');
}
export function ungroup() {
  const out = [];
  let changed = false;
  for (const it of sel()) {
    if (it instanceof Group && !isLayer(it)) {
      const kids = it.removeChildren();
      for (const k of kids) {
        if (k.clipMask) { k.clipMask = false; k.fillColor = null; k.strokeColor = null; }
        k.insertBelow(it);
        out.push(k);
      }
      it.remove();
      changed = true;
    } else out.push(it);
  }
  if (!changed) return toast('グループが選択されていません');
  setSelection(out);
  commit('グループ解除');
}
export function arrange(op) {
  if (!needSel()) return;
  let items = sortByZ(sel());
  if (op === 'front') items.forEach((it) => it.bringToFront());
  else if (op === 'back') items.reverse().forEach((it) => it.sendToBack());
  else if (op === 'forward') {
    for (const it of items.reverse()) {
      const n = it.nextSibling;
      if (n && !state.selection.includes(n)) it.insertAbove(n);
    }
  } else if (op === 'backward') {
    for (const it of items) {
      const p = it.previousSibling;
      if (p && !state.selection.includes(p)) it.insertBelow(p);
    }
  }
  emit('selection');
  commit('重ね順');
}
export function sendToLayer(layer) {
  if (!needSel()) return;
  for (const it of sortByZ(sel())) layer.addChild(it);
  commit('レイヤーへ移動');
}
export function lockSelection() {
  if (!needSel()) return;
  for (const it of sel()) it.locked = true;
  clearSelection();
  commit('ロック');
}
export function unlockAll() {
  const out = [];
  const walk = (it) => {
    if (!isLayer(it) && it.locked) { it.locked = false; out.push(it); }
    if (it.children) it.children.forEach(walk);
  };
  paper.project.layers.forEach((l) => l.children.forEach(walk));
  setSelection(out.filter((it) => isLayer(it.parent)));
  commit('すべてをロック解除');
}
export function hideSelection() {
  if (!needSel()) return;
  for (const it of sel()) it.visible = false;
  clearSelection();
  commit('隠す');
}
export function showAll() {
  const out = [];
  const walk = (it) => {
    if (!isLayer(it) && !it.visible) { it.visible = true; out.push(it); }
    if (it.children) it.children.forEach(walk);
  };
  paper.project.layers.forEach((l) => l.children.forEach(walk));
  setSelection(out.filter((it) => isLayer(it.parent)));
  commit('すべてを表示');
}

// ---------- 変形 ----------
let lastTransform = null;
export function recordTransform(t) { lastTransform = t; }
function pivotOf(items, pivot) { return pivot || selectionBounds(items).center; }
export function moveSelection(dx, dy, { copy: cp = false, record = true, label = '移動' } = {}) {
  if (!needSel()) return;
  let items = sel();
  if (cp) { items = duplicate(items); setSelection(items); }
  for (const it of items) it.translate(new paper.Point(dx, dy));
  if (record) lastTransform = { kind: 'move', dx, dy, copy: cp };
  commit(label);
}
export function rotateSelection(angle, pivot, { copy: cp = false, record = true } = {}) {
  if (!needSel()) return;
  let items = sel();
  const pv = pivotOf(items, pivot);
  if (cp) { items = duplicate(items); setSelection(items); }
  for (const it of items) { it.rotate(angle, pv); it.data.angle = normAngle((it.data.angle || 0) + angle); }
  if (record) lastTransform = { kind: 'rotate', angle, copy: cp, pivot: pivot ? pv : null };
  commit('回転');
}
export function scaleSelection(sx, sy, pivot, { copy: cp = false, record = true, strokes = false } = {}) {
  if (!needSel()) return;
  let items = sel();
  const pv = pivotOf(items, pivot);
  if (cp) { items = duplicate(items); setSelection(items); }
  for (const it of items) {
    it.scale(sx, sy, pv);
    if (strokes) for (const p of leafPaths(it)) p.strokeWidth *= Math.sqrt(Math.abs(sx * sy));
  }
  if (record) lastTransform = { kind: 'scale', sx, sy, copy: cp, pivot: pivot ? pv : null };
  commit('拡大・縮小');
}
export function reflectSelection(axis, { copy: cp = false } = {}) {
  if (!needSel()) return;
  scaleSelection(axis === 'h' ? -1 : 1, axis === 'v' ? -1 : 1, null, { copy: cp });
}
export function transformAgain() {
  const t = lastTransform;
  if (!t) return toast('繰り返す変形がありません');
  if (t.kind === 'move') moveSelection(t.dx, t.dy, { copy: t.copy, label: '変形の繰り返し' });
  else if (t.kind === 'rotate') rotateSelection(t.angle, t.pivot, { copy: t.copy });
  else if (t.kind === 'scale') scaleSelection(t.sx, t.sy, t.pivot, { copy: t.copy });
}
export function normAngle(a) {
  a = ((a % 360) + 360) % 360;
  return a > 180 ? a - 360 : a;
}
/** 変形パネルから X/Y/W/H を指定 (基準点 ref: 'tl','tc',...,'cc') */
export function setBounds({ x, y, w, h }, ref = 'cc', keepRatio = false) {
  const items = sel();
  if (!items.length) return;
  const b = selectionBounds(items);
  const fx = ref[1] === 'l' ? 0 : ref[1] === 'r' ? 1 : 0.5;
  const fy = ref[0] === 't' ? 0 : ref[0] === 'b' ? 1 : 0.5;
  const pivot = new paper.Point(b.x + b.width * fx, b.y + b.height * fy);
  let sx = 1, sy = 1;
  if (w != null && b.width > 1e-9) sx = w / b.width;
  if (h != null && b.height > 1e-9) sy = h / b.height;
  if (keepRatio) { if (w != null && h == null) sy = sx; else if (h != null && w == null) sx = sy; }
  if (sx !== 1 || sy !== 1) for (const it of items) it.scale(sx || 1e-6, sy || 1e-6, pivot);
  const nb = selectionBounds(items);
  const np = new paper.Point(nb.x + nb.width * fx, nb.y + nb.height * fy);
  const tx = x != null ? x - np.x : 0, ty = y != null ? y - np.y : 0;
  if (tx || ty) for (const it of items) it.translate(new paper.Point(tx, ty));
  commit('変形');
}

// ---------- 整列・分布 ----------
export function align(kind, to = 'selection') {
  const items = sel();
  if (!items.length) return needSel();
  if (to === 'selection' && items.length < 2) to = 'artboard';
  const a = state.artboard;
  const ref = to === 'artboard' ? new paper.Rectangle(a.x, a.y, a.width, a.height) : selectionBounds(items);
  for (const it of items) {
    const b = it.bounds;
    let dx = 0, dy = 0;
    if (kind === 'left') dx = ref.left - b.left;
    if (kind === 'hcenter') dx = ref.center.x - b.center.x;
    if (kind === 'right') dx = ref.right - b.right;
    if (kind === 'top') dy = ref.top - b.top;
    if (kind === 'vcenter') dy = ref.center.y - b.center.y;
    if (kind === 'bottom') dy = ref.bottom - b.bottom;
    it.translate(new paper.Point(dx, dy));
  }
  commit('整列');
}
export function distribute(kind) {
  const items = sel();
  if (items.length < 3 && !kind.endsWith('space')) return toast('3 つ以上のオブジェクトを選択してください');
  if (items.length < 3) return toast('3 つ以上のオブジェクトを選択してください');
  const key = {
    left: (b) => b.left, hcenter: (b) => b.center.x, right: (b) => b.right,
    top: (b) => b.top, vcenter: (b) => b.center.y, bottom: (b) => b.bottom,
  };
  if (key[kind]) {
    const f = key[kind];
    const s = items.slice().sort((p, q) => f(p.bounds) - f(q.bounds));
    const v0 = f(s[0].bounds), v1 = f(s[s.length - 1].bounds);
    s.forEach((it, i) => {
      const t = v0 + ((v1 - v0) * i) / (s.length - 1);
      const d = t - f(it.bounds);
      it.translate(['left', 'hcenter', 'right'].includes(kind) ? new paper.Point(d, 0) : new paper.Point(0, d));
    });
  } else if (kind === 'hspace' || kind === 'vspace') {
    const h = kind === 'hspace';
    const s = items.slice().sort((p, q) => (h ? p.bounds.left - q.bounds.left : p.bounds.top - q.bounds.top));
    const total = s.reduce((acc, it) => acc + (h ? it.bounds.width : it.bounds.height), 0);
    const first = s[0].bounds, last = s[s.length - 1].bounds;
    const span = h ? last.right - first.left : last.bottom - first.top;
    const gap = (span - total) / (s.length - 1);
    let cur = h ? first.left : first.top;
    for (const it of s) {
      const b = it.bounds;
      const d = cur - (h ? b.left : b.top);
      it.translate(h ? new paper.Point(d, 0) : new paper.Point(0, d));
      cur += (h ? b.width : b.height) + gap;
    }
  }
  commit('分布');
}

// ---------- パスファインダー ----------
function toShape(item) {
  if (item instanceof Path || item instanceof CompoundPath) {
    const c = item.clone({ insert: false });
    if (c instanceof Path && !c.closed) c.closed = true;
    return c;
  }
  if (item instanceof Group) {
    let acc = null;
    for (const ch of item.children) {
      if (ch.clipMask) continue;
      const s = toShape(ch);
      if (!s) continue;
      acc = acc ? acc.unite(s, { insert: false }) : s;
    }
    if (acc && item.children.length) {
      const st = readStyle(item);
      if (st) applyStyle(acc, st);
    }
    return acc;
  }
  return null;
}
function area(s) { return s ? Math.abs(s.area || 0) : 0; }
function isEmpty(s) { return !s || area(s) < 0.01 || (s instanceof CompoundPath && !s.children.length) || (s instanceof Path && s.segments.length < 2); }
function copyLook(dst, src) {
  dst.fillColor = src.fillColor ? src.fillColor.clone() : null;
  dst.strokeColor = src.strokeColor ? src.strokeColor.clone() : null;
  dst.strokeWidth = src.strokeWidth;
  dst.strokeCap = src.strokeCap;
  dst.strokeJoin = src.strokeJoin;
  dst.dashArray = src.dashArray;
  dst.miterLimit = src.miterLimit;
  return dst;
}
/** 重なりで分割した最小領域の一覧 (shapes は下→上順) */
export function atomicRegions(shapes) {
  let regions = [];
  for (const s of shapes) {
    const next = [];
    let rest = s.clone({ insert: false });
    for (const r of regions) {
      const inter = r.shape.intersect(s, { insert: false });
      const diff = r.shape.subtract(s, { insert: false });
      if (!isEmpty(inter)) next.push({ shape: inter, owner: s });
      if (!isEmpty(diff)) next.push({ shape: diff, owner: r.owner });
      rest = rest.subtract(r.shape, { insert: false });
    }
    if (!isEmpty(rest)) next.push({ shape: rest, owner: s });
    regions = next;
  }
  const out = [];
  for (const r of regions) for (const piece of splitPieces(r.shape)) out.push({ shape: piece, owner: r.owner });
  return out;
}
/** 複合パスを、穴を保ったまま離れた塊ごとに分ける */
export function splitPieces(shape) {
  if (!(shape instanceof CompoundPath) || shape.children.length < 2) return [shape];
  const kids = shape.children.slice();
  const depth = kids.map((c) => {
    const p = c.interiorPoint || c.firstSegment.point;
    return kids.filter((o) => o !== c && o.contains(p)).length;
  });
  const outers = kids.filter((c, i) => depth[i] % 2 === 0);
  if (outers.length < 2) return [shape];
  const groups = outers.map((o) => ({ o, holes: [] }));
  kids.forEach((c, i) => {
    if (depth[i] % 2 === 0) return;
    const p = c.interiorPoint || c.firstSegment.point;
    let best = null;
    for (const g of groups) if (g.o.contains(p) && (!best || area(g.o) < area(best.o))) best = g;
    if (best) best.holes.push(c);
  });
  return groups.map((g) => {
    if (!g.holes.length) { const p = g.o.clone({ insert: false }); copyLook(p, shape); return p; }
    const cp = new CompoundPath({ children: [g.o.clone({ insert: false }), ...g.holes.map((h) => h.clone({ insert: false }))], insert: false });
    cp.fillRule = shape.fillRule;
    copyLook(cp, shape);
    return cp;
  });
}

export function pathfinder(op) {
  const items = sortByZ(sel());
  const min = ['unite', 'divide', 'trim', 'merge'].includes(op) ? 1 : 2;
  if (items.length < min) return toast(`${min} つ以上のオブジェクトを選択してください`);
  const shapes = [];
  for (const it of items) {
    const s = toShape(it);
    if (!s) return toast('テキストや画像はパスファインダーで扱えません');
    shapes.push(s);
  }
  const top = items[items.length - 1];
  const bottom = items[0];
  let results = [];
  const opts = { insert: false };
  if (op === 'unite') {
    let acc = shapes[0];
    for (let i = 1; i < shapes.length; i++) acc = acc.unite(shapes[i], opts);
    results = [copyLook(acc, shapes[shapes.length - 1])];
  } else if (op === 'minusFront') {
    let acc = shapes[0];
    for (let i = 1; i < shapes.length; i++) acc = acc.subtract(shapes[i], opts);
    results = [copyLook(acc, shapes[0])];
  } else if (op === 'intersect') {
    let acc = shapes[0];
    for (let i = 1; i < shapes.length; i++) acc = acc.intersect(shapes[i], opts);
    results = [copyLook(acc, shapes[shapes.length - 1])];
  } else if (op === 'exclude') {
    let acc = shapes[0];
    for (let i = 1; i < shapes.length; i++) acc = acc.exclude(shapes[i], opts);
    results = [copyLook(acc, shapes[shapes.length - 1])];
  } else if (op === 'minusBack') {
    const t = shapes[shapes.length - 1];
    let acc = t;
    for (let i = 0; i < shapes.length - 1; i++) acc = acc.subtract(shapes[i], opts);
    results = [copyLook(acc, t)];
  } else if (op === 'divide') {
    results = atomicRegions(shapes).map((r) => copyLook(r.shape, r.owner));
  } else if (op === 'trim' || op === 'merge') {
    const pieces = [];
    for (let i = 0; i < shapes.length; i++) {
      let p = shapes[i].clone({ insert: false });
      for (let j = i + 1; j < shapes.length; j++) p = p.subtract(shapes[j], opts);
      if (isEmpty(p)) continue;
      copyLook(p, shapes[i]);
      p.strokeColor = null;
      pieces.push(...splitPieces(p));
    }
    if (op === 'merge') {
      const byColor = new Map();
      for (const p of pieces) {
        const k = p.fillColor ? p.fillColor.toCSS(true) + (p.fillColor.alpha ?? 1) : 'none';
        if (!byColor.has(k)) byColor.set(k, []);
        byColor.get(k).push(p);
      }
      const merged = [];
      for (const list of byColor.values()) {
        let acc = list[0];
        for (let i = 1; i < list.length; i++) acc = copyLook(acc.unite(list[i], opts), list[0]);
        merged.push(...splitPieces(acc));
      }
      results = merged;
    } else results = pieces;
  } else if (op === 'crop') {
    const t = shapes[shapes.length - 1];
    for (let i = 0; i < shapes.length - 1; i++) {
      const p = shapes[i].intersect(t, opts);
      if (isEmpty(p)) continue;
      copyLook(p, shapes[i]);
      p.strokeColor = null;
      results.push(p);
    }
  }
  results = results.filter((r) => !isEmpty(r));
  if (!results.length) {
    toast('結果が空になりました');
  }
  let out;
  if (results.length > 1) {
    out = new Group({ children: results, insert: false });
    out.insertAbove(top);
  } else if (results.length === 1) {
    out = results[0];
    out.insertAbove(top);
  }
  void bottom;
  for (const it of items) it.remove();
  setSelection(out ? [out] : []);
  commit('パスファインダー');
}

// ---------- マスク・複合パス ----------
export function makeClip() {
  const items = sortByZ(sel());
  if (items.length < 2) return toast('マスクにするパスと、その下のオブジェクトを選択してください');
  const mask = items[items.length - 1];
  if (!isShape(mask) && !(mask instanceof Group)) return toast('最前面のオブジェクトがパスではありません');
  const g = new Group();
  g.insertAbove(mask);
  g.addChild(mask);
  g.addChildren(items.slice(0, -1));
  g.clipped = true;
  setSelection([g]);
  commit('クリッピングマスクを作成');
}
export function releaseClip() {
  const out = [];
  for (const it of sel()) {
    if (it instanceof Group && it.clipped) {
      const m = it.children[0];
      it.clipped = false;
      if (m) { m.clipMask = false; m.fillColor = null; m.strokeColor = null; }
      out.push(it);
    }
  }
  if (!out.length) return toast('クリップグループが選択されていません');
  setSelection(out);
  commit('クリッピングマスクを解除');
}
export function makeCompound() {
  const items = sortByZ(sel());
  const paths = [];
  for (const it of items) {
    if (it instanceof Path) paths.push(it);
    else if (it instanceof CompoundPath) paths.push(...it.children.slice());
    else if (it instanceof Group) paths.push(...leafPaths(it));
    else return toast('パス以外は複合パスにできません');
  }
  if (paths.length < 1) return needSel();
  const base = items[0];
  const cp = new CompoundPath({ insert: false });
  copyLook(cp, base instanceof Group ? leafPaths(base)[0] || base : base);
  cp.fillRule = 'evenodd';
  cp.insertAbove(items[items.length - 1]);
  for (const p of paths) cp.addChild(p);
  for (const it of items) if (it.parent && it !== cp) it.remove();
  setSelection([cp]);
  commit('複合パスを作成');
}
export function releaseCompound() {
  const out = [];
  for (const it of sel()) {
    if (it instanceof CompoundPath) {
      const kids = it.removeChildren();
      for (const k of kids) { copyLook(k, it); k.insertBelow(it); out.push(k); }
      it.remove();
    }
  }
  if (!out.length) return toast('複合パスが選択されていません');
  setSelection(out);
  commit('複合パスを解除');
}

// ---------- パス操作 ----------
function selPaths() {
  const out = [];
  for (const it of sel()) out.push(...leafPaths(it));
  return out;
}
export function joinPaths() {
  // ダイレクト選択で端点が 2 つ選ばれている場合はその 2 点を連結
  const ends = [...state.segSel].filter((s) => s.path && !s.path.closed && (s.isFirst() || s.isLast()));
  let a, b;
  if (ends.length === 2) {
    [a, b] = ends;
    if (a.path === b.path) {
      a.path.closed = true;
      state.segSel = new Set();
      commit('連結');
      return;
    }
    const pa = a.path, pb = b.path;
    if (a.isFirst()) pa.reverse();
    if (!b.isFirst()) pb.reverse();
    pa.join(pb);
    setSelection([topOfPath(pa)]);
    commit('連結');
    return;
  }
  const open = selPaths().filter((p) => !p.closed && p.segments.length > 1);
  if (open.length === 1) { open[0].closed = true; commit('パスを閉じる'); return; }
  if (open.length < 2) return toast('開いたパスを選択してください');
  let base = open[0];
  const rest = open.slice(1);
  while (rest.length) {
    let bi = 0, best = Infinity, mode = 0;
    rest.forEach((p, i) => {
      const combos = [
        [base.lastSegment.point, p.firstSegment.point, 0],
        [base.lastSegment.point, p.lastSegment.point, 1],
        [base.firstSegment.point, p.firstSegment.point, 2],
        [base.firstSegment.point, p.lastSegment.point, 3],
      ];
      for (const [x, y, m] of combos) { const d = x.getDistance(y); if (d < best) { best = d; bi = i; mode = m; } }
    });
    const p = rest.splice(bi, 1)[0];
    if (mode === 1) p.reverse();
    if (mode === 2) base.reverse();
    if (mode === 3) { base.reverse(); p.reverse(); }
    if (p.parent !== base.parent) p.insertAbove(base);
    base.join(p, 0.01);
  }
  setSelection([topOfPath(base)]);
  commit('連結');
}
function topOfPath(p) {
  let it = p;
  while (it.parent && !isLayer(it.parent) && it.parent !== state.isolated) it = it.parent;
  return it;
}
export function simplifySelection(tol = 2.5) {
  const ps = selPaths();
  if (!ps.length) return needSel();
  for (const p of ps) p.simplify(tol);
  commit('単純化');
}
export function smoothSelection() {
  const ps = selPaths();
  if (!ps.length) return needSel();
  for (const p of ps) p.smooth({ type: 'continuous' });
  commit('スムーズ');
}
export function reversePaths() {
  const ps = selPaths();
  if (!ps.length) return needSel();
  for (const p of ps) p.reverse();
  commit('パスの方向反転');
}
export function offsetSelection(distance, join = 'miter', limit = 4) {
  const PO = window.PaperOffset;
  if (!PO) return toast('オフセット機能を読み込めませんでした');
  const out = [];
  for (const it of sortByZ(sel())) {
    const s = toShape(it);
    if (!s) continue;
    try {
      const r = PO.offset(s, distance, { join, limit, insert: false });
      copyLook(r, s);
      r.insertBelow(it);
      out.push(r);
    } catch (e) { console.warn(e); }
  }
  if (!out.length) return toast('パスのオフセットに失敗しました');
  setSelection(out);
  commit('パスのオフセット');
}
export function outlineStroke() {
  const PO = window.PaperOffset;
  if (!PO) return toast('アウトライン機能を読み込めませんでした');
  const out = [];
  for (const it of sel()) {
    const paths = shapeLeaves(it).filter((p) => p.strokeColor && p.strokeWidth > 0 && !p.clipMask);
    if (!paths.length) continue;
    for (const p of paths) {
      try {
        const r = PO.offsetStroke(p, p.strokeWidth / 2, { cap: p.strokeCap === 'square' ? 'butt' : p.strokeCap, join: p.strokeJoin, limit: p.miterLimit, insert: false });
        r.fillColor = p.strokeColor.clone();
        r.strokeColor = null;
        if (p.fillColor) {
          const g = new Group({ insert: false });
          const f = p.clone({ insert: false });
          f.strokeColor = null;
          g.addChildren([f, r]);
          g.insertAbove(p);
        } else r.insertAbove(p);
        if (p === it) out.push(p.fillColor ? r.parent : r);
        p.remove();
      } catch (e) { console.warn(e); }
    }
    if (it.parent) out.push(it);
  }
  if (!out.length) return toast('線のあるパスを選択してください');
  setSelection(out.filter((i) => i.parent));
  commit('パスのアウトライン');
}
export function rasterizeSelection(resolution = 144) {
  const items = sortByZ(sel());
  if (!items.length) return needSel();
  const out = [];
  for (const it of items) {
    const r = it.rasterize({ resolution, insert: false });
    r.insertAbove(it);
    it.remove();
    out.push(r);
  }
  setSelection(out);
  commit('ラスタライズ');
}

// ---------- 見た目 ----------
export function setSelectionStyle(patch, label = 'アピアランス') {
  Object.assign(state.style, patch);
  const items = sel();
  if (!items.length) { emit('style'); return; }
  for (const it of items) applyStyle(it, patch);
  emit('style');
  commit(label);
}
export function setItemProps(patch, label = 'アピアランス') {
  const items = sel();
  if (!items.length) return;
  for (const it of items) for (const [k, v] of Object.entries(patch)) it[k] = v;
  commit(label);
}
export function setTextProps(patch) {
  Object.assign(state.text, patch);
  const texts = [];
  for (const it of sel()) {
    if (it instanceof PointText) texts.push(it);
    else if (it.children) texts.push(...it.getItems({ class: PointText }));
  }
  for (const t of texts) for (const [k, v] of Object.entries(patch)) {
    if (k === 'leading') t.leading = v || t.fontSize * 1.2;
    else t[k] = v;
  }
  if (texts.length) commit('文字');
  else emit('style');
}
export function swapFillStroke() {
  const items = sel();
  if (items.length) {
    for (const it of items) {
      const s = readStyle(it);
      if (s) applyStyle(it, { fill: s.stroke, stroke: s.fill });
    }
    commit('塗りと線を入れ替え');
  }
  const { fill, stroke } = state.style;
  state.style.fill = stroke;
  state.style.stroke = fill;
  emit('style');
}
export function defaultFillStroke() {
  setSelectionStyle({ fill: { type: 'solid', color: '#ffffff', alpha: 1 }, stroke: { type: 'solid', color: '#000000', alpha: 1 }, strokeWidth: 1 }, '初期設定の塗りと線');
}
export function noneForFocus() {
  setSelectionStyle({ [state.focus]: { type: 'none' } });
}

export function addPlacedItem(item) {
  addItem(item);
  setSelection([item]);
  requestRender();
}

export { Path, PointText, Raster };

// 背景 (ペーストボード・アートボード・グリッド) とオーバーレイ (選択枠・ハンドル・ガイド・定規) の描画。
import { paper, state, on, requestRender, selColor, selectionBounds, leafPaths, toUnit, UNITS, Path, CompoundPath, PointText, Raster } from './core.js';

export const RULER = 20;
export const HANDLE = 7;
let bg, ov, bgx, ovx, docCanvas, stageEl;
let dpr = 1;
export const toolOverlay = { draw: null };

export function initRender(stage) {
  stageEl = stage;
  bg = stage.querySelector('#bg');
  docCanvas = stage.querySelector('#doc');
  ov = stage.querySelector('#ov');
  bgx = bg.getContext('2d');
  ovx = ov.getContext('2d');
  paper.setup(docCanvas);
  paper.view.autoUpdate = true;
  const ro = new ResizeObserver(() => resize());
  ro.observe(stage);
  resize();
  on('render', draw);
}

function resize() {
  const r = stageEl.getBoundingClientRect();
  const w = Math.max(1, Math.round(r.width)), h = Math.max(1, Math.round(r.height));
  dpr = window.devicePixelRatio || 1;
  for (const c of [bg, ov]) {
    c.width = Math.round(w * dpr);
    c.height = Math.round(h * dpr);
    c.style.width = w + 'px';
    c.style.height = h + 'px';
  }
  const center = paper.view.center;
  paper.view.viewSize = new paper.Size(w, h);
  paper.view.center = center;
  requestRender();
}

export function viewSize() { return paper.view.viewSize; }
export function toScreen(p) { return paper.view.projectToView(p); }
export function toProject(p) { return paper.view.viewToProject(p); }

export function fitArtboard() {
  const a = state.artboard;
  const vs = paper.view.viewSize;
  const pad = 60 + (state.view.rulers ? RULER : 0);
  const z = Math.min((vs.width - pad) / a.width, (vs.height - pad) / a.height);
  paper.view.zoom = clampZoom(z);
  paper.view.center = new paper.Point(a.x + a.width / 2, a.y + a.height / 2);
  requestRender();
}
export function clampZoom(z) { return Math.min(64, Math.max(0.02, z)); }
export function zoomAt(factor, viewPt) {
  const v = paper.view;
  const before = v.viewToProject(viewPt);
  v.zoom = clampZoom(v.zoom * factor);
  const after = v.viewToProject(viewPt);
  v.center = v.center.add(before.subtract(after));
  requestRender();
}
export function setZoom(z, viewPt) {
  const vs = paper.view.viewSize;
  zoomAt(clampZoom(z) / paper.view.zoom, viewPt || new paper.Point(vs.width / 2, vs.height / 2));
}
export function panBy(dx, dy) {
  const v = paper.view;
  v.center = v.center.subtract(new paper.Point(dx, dy).divide(v.zoom));
  requestRender();
}

function domMatrix(item) {
  const m = item ? paper.view.matrix.appended(item.globalMatrix) : paper.view.matrix;
  return new DOMMatrix([m.a, m.b, m.c, m.d, m.tx, m.ty]);
}
export function screenPath(item) {
  const p = new Path2D();
  try {
    const d = item.pathData;
    if (d) p.addPath(new Path2D(d), domMatrix(item));
  } catch { /* noop */ }
  return p;
}
function quadOf(item) {
  const b = item.internalBounds;
  const m = paper.view.matrix.appended(item.globalMatrix);
  return [b.topLeft, b.topRight, b.bottomRight, b.bottomLeft].map((p) => m.transform(p));
}
function strokeQuad(ctx, q) {
  ctx.beginPath();
  q.forEach((p, i) => (i ? ctx.lineTo(p.x, p.y) : ctx.moveTo(p.x, p.y)));
  ctx.closePath();
  ctx.stroke();
}
export function outlineItem(ctx, item, color, width = 1) {
  ctx.strokeStyle = color;
  ctx.lineWidth = width;
  if (item instanceof Path || item instanceof CompoundPath) ctx.stroke(screenPath(item));
  else if (item instanceof PointText || item instanceof Raster) strokeQuad(ctx, quadOf(item));
  else if (item.children) for (const c of item.children) outlineItem(ctx, c, color, width);
}

function draw() {
  drawBackground();
  drawOverlay();
}

function drawBackground() {
  const ctx = bgx;
  const vs = paper.view.viewSize;
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  const css = getComputedStyle(document.documentElement);
  ctx.fillStyle = css.getPropertyValue('--pasteboard').trim() || '#4a4a4a';
  ctx.fillRect(0, 0, vs.width, vs.height);
  const a = state.artboard;
  const tl = toScreen(new paper.Point(a.x, a.y));
  const br = toScreen(new paper.Point(a.x + a.width, a.y + a.height));
  ctx.save();
  ctx.shadowColor = 'rgba(0,0,0,.35)';
  ctx.shadowBlur = 12;
  ctx.shadowOffsetY = 2;
  ctx.fillStyle = state.view.outline ? '#ffffff' : (a.background || '#ffffff');
  if (a.background === 'transparent' && !state.view.outline) {
    ctx.fillStyle = '#fff';
    ctx.fillRect(tl.x, tl.y, br.x - tl.x, br.y - tl.y);
    ctx.shadowColor = 'transparent';
    ctx.beginPath();
    ctx.rect(tl.x, tl.y, br.x - tl.x, br.y - tl.y);
    ctx.clip();
    ctx.fillStyle = '#e6e6e6';
    const s = 8;
    for (let y = Math.floor(tl.y); y < br.y; y += s) for (let x = Math.floor(tl.x) + (((y - Math.floor(tl.y)) / s) % 2) * s; x < br.x; x += s * 2) ctx.fillRect(x, y, s, s);
  } else {
    ctx.fillRect(tl.x, tl.y, br.x - tl.x, br.y - tl.y);
  }
  ctx.restore();
  ctx.strokeStyle = 'rgba(0,0,0,.5)';
  ctx.lineWidth = 1;
  ctx.strokeRect(Math.round(tl.x) - 0.5, Math.round(tl.y) - 0.5, Math.round(br.x - tl.x) + 1, Math.round(br.y - tl.y) + 1);

  if (state.view.grid) {
    const g = state.view.gridSize;
    const z = paper.view.zoom;
    let step = g;
    while (step * z < 6) step *= 2;
    const b = paper.view.bounds;
    ctx.lineWidth = 1;
    const x0 = Math.floor((b.left - a.x) / step) * step + a.x;
    const y0 = Math.floor((b.top - a.y) / step) * step + a.y;
    let i = Math.round((x0 - a.x) / step);
    for (let x = x0; x <= b.right; x += step, i++) {
      ctx.strokeStyle = i % 8 === 0 ? 'rgba(80,120,200,.45)' : 'rgba(80,120,200,.18)';
      const sx = Math.round(toScreen(new paper.Point(x, 0)).x) + 0.5;
      ctx.beginPath(); ctx.moveTo(sx, 0); ctx.lineTo(sx, vs.height); ctx.stroke();
    }
    i = Math.round((y0 - a.y) / step);
    for (let y = y0; y <= b.bottom; y += step, i++) {
      ctx.strokeStyle = i % 8 === 0 ? 'rgba(80,120,200,.45)' : 'rgba(80,120,200,.18)';
      const sy = Math.round(toScreen(new paper.Point(0, y)).y) + 0.5;
      ctx.beginPath(); ctx.moveTo(0, sy); ctx.lineTo(vs.width, sy); ctx.stroke();
    }
  }
  docCanvas.style.visibility = state.view.outline ? 'hidden' : 'visible';
}

export function drawSquare(ctx, p, size, fill, stroke) {
  const h = size / 2;
  ctx.fillStyle = fill;
  ctx.fillRect(Math.round(p.x - h) + 0.5, Math.round(p.y - h) + 0.5, size - 1, size - 1);
  ctx.strokeStyle = stroke;
  ctx.lineWidth = 1;
  ctx.strokeRect(Math.round(p.x - h) + 0.5, Math.round(p.y - h) + 0.5, size - 1, size - 1);
}
export function drawCircle(ctx, p, r, fill, stroke) {
  ctx.beginPath();
  ctx.arc(p.x, p.y, r, 0, Math.PI * 2);
  ctx.fillStyle = fill;
  ctx.fill();
  ctx.strokeStyle = stroke;
  ctx.lineWidth = 1;
  ctx.stroke();
}

/** 選択枠のハンドル位置 (スクリーン座標) */
export function boxHandles(b) {
  if (!b) return [];
  const pts = {
    tl: b.topLeft, tc: b.topCenter, tr: b.topRight, rc: b.rightCenter,
    br: b.bottomRight, bc: b.bottomCenter, bl: b.bottomLeft, lc: b.leftCenter,
  };
  return Object.entries(pts).map(([k, p]) => ({ key: k, p: toScreen(p), pp: p }));
}

function drawOverlay() {
  const ctx = ovx;
  const vs = paper.view.viewSize;
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  ctx.clearRect(0, 0, vs.width, vs.height);

  if (state.view.outline) {
    for (const l of paper.project.layers) if (l.visible) drawOutlineTree(ctx, l);
  }

  // ホバー
  if (state.hover && state.hover.parent && !state.selection.includes(state.hover)) {
    outlineItem(ctx, state.hover, selColor(state.hover), 1.5);
  }

  // 分離モード
  if (state.isolated && state.isolated.parent) {
    ctx.save();
    ctx.setLineDash([4, 3]);
    const b = state.isolated.bounds;
    const tl = toScreen(b.topLeft), br = toScreen(b.bottomRight);
    ctx.strokeStyle = 'rgba(120,120,120,.8)';
    ctx.strokeRect(tl.x - 4, tl.y - 4, br.x - tl.x + 8, br.y - tl.y + 8);
    ctx.restore();
  }

  const direct = ['direct', 'pen', 'addAnchor', 'deleteAnchor', 'convertAnchor', 'scissors'].includes(state.tool);
  // 選択
  for (const it of state.selection) {
    if (!it.parent) continue;
    const col = selColor(it);
    outlineItem(ctx, it, col, 1);
    if (!direct) {
      const paths = leafPaths(it);
      let n = 0;
      for (const p of paths) n += p.segments.length;
      if (n < 3000) for (const p of paths) {
        const m = paper.view.matrix.appended(p.globalMatrix);
        for (const s of p.segments) drawSquare(ctx, m.transform(s.point), 4, col, col);
      }
    }
  }
  if (direct) drawDirect(ctx);

  const showBox = ['select', 'rotate', 'scale'].includes(state.tool) && state.selection.length && !(state.overlay && state.overlay.hideBox);
  if (showBox) {
    const b = selectionBounds();
    if (b) {
      const col = selColor(state.selection[0]);
      const tl = toScreen(b.topLeft), br = toScreen(b.bottomRight);
      ctx.strokeStyle = col;
      ctx.lineWidth = 1;
      ctx.strokeRect(Math.round(tl.x) + 0.5, Math.round(tl.y) + 0.5, Math.round(br.x - tl.x), Math.round(br.y - tl.y));
      if (state.tool === 'select') for (const h of boxHandles(b)) drawSquare(ctx, h.p, HANDLE, '#fff', col);
    }
  }

  if (toolOverlay.draw) {
    ctx.save();
    try { toolOverlay.draw(ctx); } finally { ctx.restore(); }
  }

  const ovs = state.overlay;
  if (ovs && ovs.guides && ovs.guides.length) {
    ctx.save();
    ctx.strokeStyle = '#ff2fa8';
    ctx.lineWidth = 1;
    for (const g of ovs.guides) {
      ctx.beginPath();
      if (g.x != null) {
        const sx = Math.round(toScreen(new paper.Point(g.x, 0)).x) + 0.5;
        const y1 = toScreen(new paper.Point(0, g.y1)).y, y2 = toScreen(new paper.Point(0, g.y2)).y;
        ctx.moveTo(sx, Math.min(y1, y2) - 6); ctx.lineTo(sx, Math.max(y1, y2) + 6);
      } else {
        const sy = Math.round(toScreen(new paper.Point(0, g.y)).y) + 0.5;
        const x1 = toScreen(new paper.Point(g.x1, 0)).x, x2 = toScreen(new paper.Point(g.x2, 0)).x;
        ctx.moveTo(Math.min(x1, x2) - 6, sy); ctx.lineTo(Math.max(x1, x2) + 6, sy);
      }
      ctx.stroke();
    }
    if (ovs.label) {
      ctx.font = '11px system-ui, sans-serif';
      const sp = ovs.labelAt || { x: 0, y: 0 };
      const w = ctx.measureText(ovs.label).width + 10;
      ctx.fillStyle = '#ff2fa8';
      ctx.fillRect(sp.x + 14, sp.y + 14, w, 18);
      ctx.fillStyle = '#fff';
      ctx.fillText(ovs.label, sp.x + 19, sp.y + 27);
    }
    ctx.restore();
  } else if (ovs && ovs.label) {
    ctx.save();
    ctx.font = '11px system-ui, sans-serif';
    const sp = ovs.labelAt || { x: 0, y: 0 };
    const w = ctx.measureText(ovs.label).width + 10;
    ctx.fillStyle = 'rgba(40,40,40,.9)';
    ctx.fillRect(sp.x + 14, sp.y + 14, w, 18);
    ctx.fillStyle = '#fff';
    ctx.fillText(ovs.label, sp.x + 19, sp.y + 27);
    ctx.restore();
  }
  if (ovs && ovs.marquee) {
    const r = ovs.marquee;
    const a = toScreen(r.topLeft), b = toScreen(r.bottomRight);
    ctx.save();
    ctx.fillStyle = 'rgba(79,140,255,.08)';
    ctx.fillRect(a.x, a.y, b.x - a.x, b.y - a.y);
    ctx.setLineDash([3, 3]);
    ctx.strokeStyle = '#4f8cff';
    ctx.strokeRect(Math.round(a.x) + 0.5, Math.round(a.y) + 0.5, Math.round(b.x - a.x), Math.round(b.y - a.y));
    ctx.restore();
  }
  if (state.view.rulers) drawRulers(ctx);
}

function drawOutlineTree(ctx, item) {
  if (!item.visible) return;
  if (item instanceof Path || item instanceof CompoundPath) {
    ctx.strokeStyle = '#000';
    ctx.lineWidth = 1;
    ctx.stroke(screenPath(item));
  } else if (item instanceof PointText) {
    ctx.save();
    const m = paper.view.matrix.appended(item.globalMatrix);
    ctx.setTransform(dpr * m.a, dpr * m.b, dpr * m.c, dpr * m.d, dpr * m.tx, dpr * m.ty);
    ctx.font = `${item.fontWeight || 'normal'} ${item.fontSize}px ${JSON.stringify(item.fontFamily)}`;
    ctx.fillStyle = '#000';
    ctx.textAlign = item.justification;
    const lines = item.content.split(/\r?\n/);
    lines.forEach((ln, i) => ctx.fillText(ln, 0, i * item.leading));
    ctx.restore();
  } else if (item instanceof Raster) {
    ctx.strokeStyle = '#000';
    const q = quadOf(item);
    strokeQuad(ctx, q);
    ctx.beginPath(); ctx.moveTo(q[0].x, q[0].y); ctx.lineTo(q[2].x, q[2].y); ctx.moveTo(q[1].x, q[1].y); ctx.lineTo(q[3].x, q[3].y); ctx.stroke();
  } else if (item.children) {
    for (const c of item.children) drawOutlineTree(ctx, c);
  }
}

function drawDirect(ctx) {
  for (const it of state.selection) {
    if (!it.parent) continue;
    const col = selColor(it);
    for (const p of leafPaths(it)) {
      const m = paper.view.matrix.appended(p.globalMatrix);
      const segs = p.segments;
      for (const s of segs) {
        const sel = state.segSel.has(s);
        const neighborSel = sel || state.segSel.has(s.previous) || state.segSel.has(s.next);
        const sp = m.transform(s.point);
        if (neighborSel) {
          for (const h of [s.handleIn, s.handleOut]) {
            if (h.isZero()) continue;
            const hp = m.transform(s.point.add(h));
            ctx.strokeStyle = col;
            ctx.lineWidth = 1;
            ctx.beginPath(); ctx.moveTo(sp.x, sp.y); ctx.lineTo(hp.x, hp.y); ctx.stroke();
            drawCircle(ctx, hp, 3, col, col);
          }
        }
        drawSquare(ctx, sp, 6, sel ? col : '#fff', col);
      }
    }
  }
}

function niceStep(minPx) {
  const z = paper.view.zoom;
  const unit = UNITS[state.units];
  const pxPerUnit = z * unit;
  const raw = minPx / pxPerUnit;
  const p10 = 10 ** Math.floor(Math.log10(raw));
  for (const m of [1, 2, 5, 10]) if (m * p10 >= raw) return m * p10;
  return 10 * p10;
}
function drawRulers(ctx) {
  const vs = paper.view.viewSize;
  const a = state.artboard;
  const unit = UNITS[state.units];
  const css = getComputedStyle(document.documentElement);
  const bgc = css.getPropertyValue('--ruler').trim() || '#2b2b2b';
  const fg = css.getPropertyValue('--ruler-fg').trim() || '#aaa';
  ctx.fillStyle = bgc;
  ctx.fillRect(0, 0, vs.width, RULER);
  ctx.fillRect(0, 0, RULER, vs.height);
  ctx.strokeStyle = fg;
  ctx.fillStyle = fg;
  ctx.lineWidth = 1;
  ctx.font = '9px system-ui, sans-serif';
  const step = niceStep(60);
  const b = paper.view.bounds;
  // 横
  let v0 = Math.floor((b.left - a.x) / unit / step) * step;
  for (let v = v0; a.x + v * unit <= b.right; v += step / 10) {
    const x = Math.round(toScreen(new paper.Point(a.x + v * unit, 0)).x) + 0.5;
    if (x < RULER) continue;
    const major = Math.abs(v / step - Math.round(v / step)) < 1e-6;
    const half = Math.abs((v * 2) / step - Math.round((v * 2) / step)) < 1e-6;
    const len = major ? RULER : half ? 7 : 4;
    ctx.beginPath(); ctx.moveTo(x, RULER - len); ctx.lineTo(x, RULER); ctx.stroke();
    if (major) ctx.fillText(String(+v.toFixed(4)), x + 2, 9);
  }
  v0 = Math.floor((b.top - a.y) / unit / step) * step;
  for (let v = v0; a.y + v * unit <= b.bottom; v += step / 10) {
    const y = Math.round(toScreen(new paper.Point(0, a.y + v * unit)).y) + 0.5;
    if (y < RULER) continue;
    const major = Math.abs(v / step - Math.round(v / step)) < 1e-6;
    const half = Math.abs((v * 2) / step - Math.round((v * 2) / step)) < 1e-6;
    const len = major ? RULER : half ? 7 : 4;
    ctx.beginPath(); ctx.moveTo(RULER - len, y); ctx.lineTo(RULER, y); ctx.stroke();
    if (major) {
      ctx.save();
      ctx.translate(9, y + 2);
      ctx.rotate(-Math.PI / 2);
      ctx.textAlign = 'right';
      ctx.fillText(String(+v.toFixed(4)), 0, 0);
      ctx.restore();
    }
  }
  if (state.cursor) {
    const c = toScreen(state.cursor);
    ctx.strokeStyle = '#4f8cff';
    ctx.beginPath(); ctx.moveTo(Math.round(c.x) + 0.5, 0); ctx.lineTo(Math.round(c.x) + 0.5, RULER); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(0, Math.round(c.y) + 0.5); ctx.lineTo(RULER, Math.round(c.y) + 0.5); ctx.stroke();
  }
  ctx.fillStyle = bgc;
  ctx.fillRect(0, 0, RULER, RULER);
  ctx.strokeStyle = 'rgba(0,0,0,.4)';
  ctx.beginPath(); ctx.moveTo(0, RULER + 0.5); ctx.lineTo(vs.width, RULER + 0.5); ctx.moveTo(RULER + 0.5, 0); ctx.lineTo(RULER + 0.5, vs.height); ctx.stroke();
  void toUnit;
}

// スマートガイド・グリッドへのスナップ。
import { paper, state, leafPaths, isDescendantOf, itemHidden } from './core.js';

let cache = null;

function excluded(item, exclude) {
  for (const e of exclude) if (item === e || isDescendantOf(item, e)) return true;
  return false;
}

export function buildSnapCache(exclude = [], { anchors = true } = {}) {
  const xs = [], ys = [], pts = [];
  const add = (r) => {
    xs.push({ v: r.left, r }, { v: r.center.x, r }, { v: r.right, r });
    ys.push({ v: r.top, r }, { v: r.center.y, r }, { v: r.bottom, r });
  };
  const a = state.artboard;
  const ar = new paper.Rectangle(a.x, a.y, a.width, a.height);
  add(ar);
  pts.push(ar.topLeft, ar.topRight, ar.bottomLeft, ar.bottomRight, ar.center);
  let count = 0;
  for (const l of paper.project.layers) {
    if (!l.visible) continue;
    for (const it of l.children) {
      if (excluded(it, exclude) || itemHidden(it)) continue;
      const b = it.bounds;
      if (!b || !isFinite(b.width)) continue;
      add(b);
      pts.push(b.center);
      if (anchors && count < 4000) {
        for (const p of leafPaths(it)) {
          if (excluded(p, exclude)) continue;
          const m = p.globalMatrix;
          for (const s of p.segments) { pts.push(m.transform(s.point)); count++; }
        }
      }
    }
  }
  cache = { xs, ys, pts, exclude };
  return cache;
}
export function clearSnapCache() { cache = null; }

function gridSnap(v, origin) {
  const g = state.view.gridSize;
  return Math.round((v - origin) / g) * g + origin;
}

/** 点をスナップ。戻り値 { point, guides } */
export function snapPoint(pt, { exclude = [], noAnchors = false } = {}) {
  const a = state.artboard;
  if (state.view.snapGrid) {
    return { point: new paper.Point(gridSnap(pt.x, a.x), gridSnap(pt.y, a.y)), guides: [] };
  }
  if (!state.view.smartGuides) return { point: pt, guides: [] };
  if (!cache) buildSnapCache(exclude);
  const tol = 6 / paper.view.zoom;
  if (!noAnchors) {
    let best = null, bd = tol;
    for (const p of cache.pts) {
      const d = p.getDistance(pt);
      if (d < bd) { bd = d; best = p; }
    }
    if (best) return { point: best.clone(), guides: [], anchor: true };
  }
  let x = pt.x, y = pt.y;
  const guides = [];
  let bx = null, by = null, dx = tol, dy = tol;
  for (const c of cache.xs) { const d = Math.abs(c.v - pt.x); if (d < dx) { dx = d; bx = c; } }
  for (const c of cache.ys) { const d = Math.abs(c.v - pt.y); if (d < dy) { dy = d; by = c; } }
  if (bx) { x = bx.v; guides.push({ x, y1: Math.min(pt.y, bx.r.top), y2: Math.max(pt.y, bx.r.bottom) }); }
  if (by) { y = by.v; guides.push({ y, x1: Math.min(pt.x, by.r.left), x2: Math.max(pt.x, by.r.right) }); }
  return { point: new paper.Point(x, y), guides };
}

/** 移動中の矩形をスナップ。戻り値 { delta, guides } */
export function snapRect(rect, delta, exclude) {
  const a = state.artboard;
  if (state.view.snapGrid) {
    const moved = rect.translate ? rect.clone().translate(delta) : rect;
    const nx = gridSnap(moved.left, a.x), ny = gridSnap(moved.top, a.y);
    return { delta: delta.add([nx - moved.left, ny - moved.top]), guides: [] };
  }
  if (!state.view.smartGuides) return { delta, guides: [] };
  if (!cache) buildSnapCache(exclude, { anchors: false });
  const tol = 6 / paper.view.zoom;
  const r = new paper.Rectangle(rect.x + delta.x, rect.y + delta.y, rect.width, rect.height);
  const xs = [r.left, r.center.x, r.right];
  const ys = [r.top, r.center.y, r.bottom];
  let bestX = null, bestY = null, dX = tol, dY = tol;
  for (const c of cache.xs) for (const v of xs) { const d = Math.abs(c.v - v); if (d < dX) { dX = d; bestX = { adj: c.v - v, c }; } }
  for (const c of cache.ys) for (const v of ys) { const d = Math.abs(c.v - v); if (d < dY) { dY = d; bestY = { adj: c.v - v, c }; } }
  const nd = delta.add([bestX ? bestX.adj : 0, bestY ? bestY.adj : 0]);
  const fr = new paper.Rectangle(rect.x + nd.x, rect.y + nd.y, rect.width, rect.height);
  const guides = [];
  if (bestX) {
    const x = bestX.c.v;
    guides.push({ x, y1: Math.min(fr.top, bestX.c.r.top), y2: Math.max(fr.bottom, bestX.c.r.bottom) });
  }
  if (bestY) {
    const y = bestY.c.v;
    guides.push({ y, x1: Math.min(fr.left, bestY.c.r.left), x2: Math.max(fr.right, bestY.c.r.right) });
  }
  return { delta: nd, guides };
}

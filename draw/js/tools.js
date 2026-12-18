// 各ツールの操作。入力 (input.js) から down / drag / up / move / dblclick / key が呼ばれる。
import {
  paper, state, emit, commit, setSelection, clearSelection, selectionBounds, pickItem, hitTest, toast, addItem,
  applyStyle, readStyle, styleForNew, leafPaths, shapeLeaves, isEditable, topSelectable, selColor, colorFromPaint, paintFromColor,
  requestRender, isLayer, fmt, toUnit, sortByZ, Path, CompoundPath, Group, PointText, Raster,
} from './core.js';
import { toScreen, boxHandles, HANDLE, drawSquare, drawCircle, outlineItem, panBy, zoomAt, setZoom, screenPath, toolOverlay } from './render.js';
import { snapPoint, snapRect, buildSnapCache, clearSnapCache } from './snap.js';
import * as ops from './ops.js';

export const toolOpts = {
  polygonSides: 6, starPoints: 5, starRatio: 0.5, cornerRadius: 12,
  pencilSmooth: 2.5, brushSize: 6, eraserSize: 20, scaleStrokes: false,
};

const tools = {};
function def(id, t) { tools[id] = { id, ...t }; }
export function getTool(id) { return tools[id]; }
export function currentTool() { return tools[state.tool]; }

let ovEl = null;
export function setOverlayElement(el) { ovEl = el; }
function cursor(c) { if (ovEl) ovEl.style.cursor = c; }

export function setTool(id) {
  if (!tools[id] || state.tool === id) { if (tools[id]) emit('tool'); return; }
  const prev = tools[state.tool];
  if (prev && prev.deactivate) prev.deactivate();
  const wasDirect = isDirectLike(state.tool);
  state.tool = id;
  state.overlay = null;
  state.hover = null;
  toolOverlay.draw = tools[id].overlay || null;
  if (wasDirect && !isDirectLike(id)) {
    // ダイレクト選択の葉パス選択を、選択ツール用の単位に戻す
    const tops = [];
    for (const it of state.selection) { const t = topSelectable(it) || it; if (!tops.includes(t)) tops.push(t); }
    setSelection(tops);
  }
  if (tools[id].activate) tools[id].activate();
  cursor(tools[id].cursor || 'default');
  emit('tool');
  requestRender();
}
function isDirectLike(id) { return ['direct', 'pen', 'addAnchor', 'deleteAnchor', 'convertAnchor', 'scissors'].includes(id); }

const zoomTol = (px) => px / paper.view.zoom;
function label(text, e) { state.overlay = { ...(state.overlay || {}), label: text, labelAt: e.view }; }
function setGuides(g) { state.overlay = { ...(state.overlay || {}), guides: g }; }
function u(v) { return fmt(toUnit(v), 1); }

// ============ 選択ツール ============
function handleAt(view) {
  if (!state.selection.length) return null;
  const b = selectionBounds();
  if (!b) return null;
  for (const h of boxHandles(b)) if (Math.abs(h.p.x - view.x) <= HANDLE && Math.abs(h.p.y - view.y) <= HANDLE) return h;
  return null;
}
function rotateZone(view) {
  if (!state.selection.length) return null;
  const b = selectionBounds();
  if (!b) return null;
  for (const h of boxHandles(b)) {
    if (!['tl', 'tr', 'bl', 'br'].includes(h.key)) continue;
    const d = Math.hypot(h.p.x - view.x, h.p.y - view.y);
    if (d > HANDLE && d < 22) {
      const c = toScreen(b.center);
      const outside = (view.x - c.x) * (h.p.x - c.x) >= 0 && (view.y - c.y) * (h.p.y - c.y) >= 0;
      if (outside) return h;
    }
  }
  return null;
}
const HANDLE_CURSOR = { tl: 'nwse-resize', br: 'nwse-resize', tr: 'nesw-resize', bl: 'nesw-resize', tc: 'ns-resize', bc: 'ns-resize', lc: 'ew-resize', rc: 'ew-resize' };
const OPP = { tl: 'br', tc: 'bc', tr: 'bl', rc: 'lc', br: 'tl', bc: 'tc', bl: 'tr', lc: 'rc' };

function selectDrag() {
  let d = null;
  return {
    cursor: 'default',
    move(e) {
      const h = handleAt(e.view);
      if (h) { cursor(HANDLE_CURSOR[h.key]); state.hover = null; return; }
      if (rotateZone(e.view)) { cursor('alias'); state.hover = null; return; }
      cursor('default');
      const it = pickItem(e.point);
      if (state.hover !== it) { state.hover = it; requestRender(); }
    },
    down(e) {
      d = { moved: false };
      clearSnapCache();
      const h = handleAt(e.view);
      if (h) {
        const b = selectionBounds();
        d.mode = 'scale';
        d.key = h.key;
        d.bounds = b;
        d.sx = 1; d.sy = 1;
        return;
      }
      const rz = rotateZone(e.view);
      if (rz) {
        const b = selectionBounds();
        d.mode = 'rotate';
        d.center = b.center;
        d.a0 = e.point.subtract(b.center).angle;
        d.applied = 0;
        return;
      }
      const it = pickItem(e.point);
      if (it) {
        if (e.shift) {
          if (state.selection.includes(it)) setSelection(state.selection.filter((x) => x !== it));
          else setSelection([...state.selection, it]);
          d.mode = state.selection.includes(it) ? 'move' : 'none';
        } else {
          if (!state.selection.includes(it)) setSelection([it]);
          d.mode = 'move';
        }
        d.applied = new paper.Point(0, 0);
        d.bounds = selectionBounds();
        return;
      }
      if (!e.shift) clearSelection();
      d.mode = 'marquee';
    },
    drag(e) {
      if (!d) return;
      d.moved = true;
      if (d.mode === 'move') {
        if (e.alt && !d.copied) {
          // 元のオブジェクトは元の位置に戻し、複製を動かす
          const originals = state.selection.slice();
          const clones = ops.duplicate(originals);
          for (const o of originals) o.translate(d.applied.negate());
          setSelection(clones);
          d.copied = true;
        }
        let total = e.point.subtract(e.down);
        if (e.shift) total = constrain45(total);
        if (!d.cacheBuilt) { buildSnapCache(state.selection, { anchors: false }); d.cacheBuilt = true; }
        const s = e.shift ? { delta: total, guides: [] } : snapRect(d.bounds, total, state.selection);
        const step = s.delta.subtract(d.applied);
        for (const it of state.selection) it.translate(step);
        d.applied = s.delta;
        state.overlay = { guides: s.guides };
        label(`X: ${u(s.delta.x)}  Y: ${u(s.delta.y)}`, e);
        state.hover = null;
      } else if (d.mode === 'scale') {
        const b = d.bounds;
        const handles = Object.fromEntries(boxHandles(b).map((h) => [h.key, h.pp]));
        const anchor = e.alt ? b.center : handles[OPP[d.key]];
        const hp = handles[d.key];
        let p = e.point;
        if (!e.shift) p = snapPoint(p, { exclude: state.selection, noAnchors: false }).point;
        let sx = 1, sy = 1;
        const dxh = hp.x - anchor.x, dyh = hp.y - anchor.y;
        if (!['tc', 'bc'].includes(d.key) && Math.abs(dxh) > 1e-9) sx = (p.x - anchor.x) / dxh;
        if (!['lc', 'rc'].includes(d.key) && Math.abs(dyh) > 1e-9) sy = (p.y - anchor.y) / dyh;
        if (e.shift) {
          if (['tc', 'bc'].includes(d.key)) sx = Math.abs(sy) * Math.sign(sx || 1);
          else if (['lc', 'rc'].includes(d.key)) sy = Math.abs(sx) * Math.sign(sy || 1);
          else { const m = Math.max(Math.abs(sx), Math.abs(sy)); sx = m * Math.sign(sx || 1); sy = m * Math.sign(sy || 1); }
        }
        if (Math.abs(sx) < 1e-4) sx = 1e-4 * (sx < 0 ? -1 : 1);
        if (Math.abs(sy) < 1e-4) sy = 1e-4 * (sy < 0 ? -1 : 1);
        const fx = sx / d.sx, fy = sy / d.sy;
        for (const it of state.selection) {
          it.scale(fx, fy, anchor);
          if (toolOpts.scaleStrokes) for (const lp of leafPaths(it)) lp.strokeWidth *= Math.sqrt(Math.abs(fx * fy));
        }
        d.sx = sx; d.sy = sy;
        label(`W: ${u(Math.abs(b.width * sx))}  H: ${u(Math.abs(b.height * sy))}`, e);
      } else if (d.mode === 'rotate') {
        let ang = e.point.subtract(d.center).angle - d.a0;
        if (e.shift) ang = Math.round(ang / 45) * 45;
        const step = ang - d.applied;
        for (const it of state.selection) { it.rotate(step, d.center); it.data.angle = ops.normAngle((it.data.angle || 0) + step); }
        d.applied = ang;
        label(`${fmt(ops.normAngle(ang), 1)}°`, e);
      } else if (d.mode === 'marquee') {
        state.overlay = { marquee: new paper.Rectangle(e.down, e.point) };
      }
      requestRender();
    },
    up(e) {
      if (!d) return;
      const m = d.mode;
      if (m === 'move' && d.moved) {
        ops.recordTransform({ kind: 'move', dx: d.applied.x, dy: d.applied.y, copy: !!d.copied });
        commit(d.copied ? '複製' : '移動');
      } else if (m === 'scale' && d.moved) {
        commit('拡大・縮小');
      } else if (m === 'rotate' && d.moved) {
        ops.recordTransform({ kind: 'rotate', angle: d.applied, copy: false, pivot: null });
        commit('回転');
      } else if (m === 'marquee' && d.moved) {
        const r = new paper.Rectangle(e.down, e.point);
        const hits = marqueeItems(r);
        setSelection(e.shift ? [...state.selection, ...hits] : hits);
      }
      state.overlay = null;
      d = null;
      requestRender();
    },
    dblclick(e) {
      const h = hitTest(e.point);
      const it = pickItem(e.point);
      if (it instanceof PointText) return editText(it);
      if (it instanceof Group && !it.clipped) return ops.enterIsolation(it);
      if (it instanceof Group && it.clipped) return ops.enterIsolation(it);
      if (!h && state.isolated) return ops.exitIsolation();
      if (h && h.item instanceof PointText) return editText(h.item);
    },
  };
}
function constrain45(v) {
  if (v.isZero()) return v;
  const a = Math.round(v.angle / 45) * 45;
  const len = v.length * Math.cos((v.angle - a) * Math.PI / 180);
  return new paper.Point({ angle: a, length: len });
}
function marqueeItems(r) {
  const rp = new Path.Rectangle({ rectangle: r, insert: false });
  const out = [];
  const scope = state.isolated ? state.isolated.children : paper.project.layers.flatMap((l) => l.children);
  for (const it of scope) {
    if (!isEditable(it)) continue;
    const b = it.bounds;
    if (!b.intersects(r) && !r.contains(b)) continue;
    if (r.contains(b)) { out.push(it); continue; }
    const paths = leafPaths(it);
    if (!paths.length) { out.push(it); continue; }
    let ok = false;
    for (const p of paths) {
      if (p.segments.some((s) => r.contains(p.localToGlobal ? p.localToGlobal(s.point) : s.point))) { ok = true; break; }
      if (p.intersects(rp)) { ok = true; break; }
      if (p.fillColor && p.closed && p.contains(r.center)) { ok = true; break; }
    }
    if (ok) out.push(it);
  }
  return out;
}
def('select', { name: '選択ツール', key: 'V', ...selectDrag() });

// ============ ダイレクト選択ツール ============
function allEditablePaths() {
  const out = [];
  const scope = state.isolated ? [state.isolated] : paper.project.layers;
  for (const l of scope) for (const p of leafPaths(l)) if (isEditable(p)) out.push(p);
  return out;
}
function handleHit(view) {
  for (const it of state.selection) for (const p of leafPaths(it)) {
    const m = paper.view.matrix.appended(p.globalMatrix);
    for (const s of p.segments) {
      const show = state.segSel.has(s) || state.segSel.has(s.previous) || state.segSel.has(s.next);
      if (!show) continue;
      for (const which of ['handleIn', 'handleOut']) {
        const h = s[which];
        if (h.isZero()) continue;
        const hp = m.transform(s.point.add(h));
        if (Math.hypot(hp.x - view.x, hp.y - view.y) <= 6) return { seg: s, which };
      }
    }
  }
  return null;
}
function anchorHit(view, paths) {
  let best = null, bd = 7;
  for (const p of paths) {
    const m = paper.view.matrix.appended(p.globalMatrix);
    for (const s of p.segments) {
      const sp = m.transform(s.point);
      const dd = Math.hypot(sp.x - view.x, sp.y - view.y);
      if (dd < bd) { bd = dd; best = s; }
    }
  }
  return best;
}
function pathHit(point) {
  const h = hitTest(point, { match: (r) => r.item instanceof Path });
  if (!h || !(h.item instanceof Path)) return null;
  return h;
}
function bendCurve(s1, s2, t, delta) {
  const b1 = 3 * (1 - t) * (1 - t) * t, b2 = 3 * (1 - t) * t * t;
  const den = b1 * b1 + b2 * b2;
  if (den < 1e-9) return;
  s1.handleOut = s1.handleOut.add(delta.multiply(b1 / den));
  s2.handleIn = s2.handleIn.add(delta.multiply(b2 / den));
}
function isSmooth(seg) {
  const a = seg.handleIn, b = seg.handleOut;
  if (a.isZero() || b.isZero()) return false;
  return Math.abs(a.normalize().dot(b.normalize()) + 1) < 0.02;
}
function directTool() {
  let d = null;
  return {
    cursor: 'default',
    move(e) {
      const paths = allEditablePaths();
      const a = handleHit(e.view) || anchorHit(e.view, paths);
      if (a) { cursor('pointer'); state.hover = null; requestRender(); return; }
      cursor('default');
      const h = pathHit(e.point);
      const it = h ? h.item : null;
      if (state.hover !== it) { state.hover = it; requestRender(); }
    },
    down(e) {
      d = { moved: false, applied: new paper.Point(0, 0) };
      clearSnapCache();
      const hh = handleHit(e.view);
      if (hh) { d.mode = 'handle'; d.seg = hh.seg; d.which = hh.which; d.smooth = isSmooth(hh.seg); return; }
      const seg = anchorHit(e.view, allEditablePaths());
      if (seg) {
        const path = seg.path;
        if (e.shift) {
          if (state.segSel.has(seg)) state.segSel.delete(seg); else state.segSel.add(seg);
        } else if (!state.segSel.has(seg)) state.segSel = new Set([seg]);
        if (!state.selection.includes(path)) setSelection(e.shift ? [...state.selection, path] : [path], { keepSegs: true });
        d.mode = 'points';
        d.grab = seg;
        d.start = seg.point.clone();
        emit('selection');
        requestRender();
        return;
      }
      const h = pathHit(e.point);
      if (h) {
        const path = h.item;
        if (h.type === 'stroke' || h.type === 'curve') {
          const loc = path.getNearestLocation(e.point);
          if (!state.selection.includes(path)) setSelection(e.shift ? [...state.selection, path] : [path]);
          if (!e.shift) state.segSel = new Set();
          d.mode = 'bend';
          // 曲線を変形すると CurveLocation は無効になるので、セグメントと位置を保持する
          d.s1 = loc.curve.segment1;
          d.s2 = loc.curve.segment2;
          d.t = Math.min(0.95, Math.max(0.05, loc.time));
          d.last = e.point;
          return;
        }
        if (e.shift) setSelection([...state.selection, path], { keepSegs: true });
        else setSelection([path]);
        for (const s of path.segments) state.segSel.add(s);
        d.mode = 'points';
        d.grab = path.segments[0];
        d.start = d.grab.point.clone();
        requestRender();
        return;
      }
      if (!e.shift) { clearSelection(); }
      d.mode = 'marquee';
    },
    drag(e) {
      if (!d) return;
      d.moved = true;
      if (d.mode === 'points') {
        let target = d.start.add(e.point.subtract(e.down));
        if (e.shift) target = d.start.add(constrain45(e.point.subtract(e.down)));
        else {
          if (!d.cache) { const ex = [...state.segSel].map((s) => s.path); buildSnapCache(ex); d.cache = true; }
          const s = snapPoint(target);
          target = s.point;
          setGuides(s.guides);
        }
        const step = target.subtract(d.start).subtract(d.applied);
        for (const s of state.segSel) s.point = s.point.add(step);
        d.applied = d.applied.add(step);
        label(`X: ${u(d.applied.x)}  Y: ${u(d.applied.y)}`, e);
      } else if (d.mode === 'handle') {
        const s = d.seg;
        const rel = e.point.subtract(s.point);
        s[d.which] = rel;
        if (d.smooth && !e.alt) {
          const other = d.which === 'handleIn' ? 'handleOut' : 'handleIn';
          const len = s[other].length;
          s[other] = rel.normalize(len).negate();
        }
      } else if (d.mode === 'bend') {
        const delta = e.point.subtract(d.last);
        bendCurve(d.s1, d.s2, d.t, delta);
        d.last = e.point;
      } else if (d.mode === 'marquee') {
        state.overlay = { marquee: new paper.Rectangle(e.down, e.point) };
      }
      requestRender();
    },
    up(e) {
      if (!d) return;
      if (d.mode === 'marquee' && d.moved) {
        const r = new paper.Rectangle(e.down, e.point);
        const segs = e.shift ? new Set(state.segSel) : new Set();
        const paths = new Set(e.shift ? state.selection : []);
        for (const p of allEditablePaths()) {
          const m = p.globalMatrix;
          for (const s of p.segments) if (r.contains(m.transform(s.point))) { segs.add(s); paths.add(p); }
          if (!p.segments.some((s) => segs.has(s)) && p.bounds.intersects(r)) {
            const rp = new Path.Rectangle({ rectangle: r, insert: false });
            if (p.intersects(rp)) paths.add(p);
          }
        }
        setSelection([...paths], { keepSegs: true });
        state.segSel = segs;
        emit('selection');
      } else if (d.moved && d.mode !== 'marquee') {
        commit(d.mode === 'points' ? 'アンカーポイントを移動' : 'パスを変形');
      }
      state.overlay = null;
      d = null;
      requestRender();
    },
    dblclick(e) {
      const h = hitTest(e.point);
      if (h && h.item instanceof PointText) editText(h.item);
    },
  };
}
def('direct', { name: 'ダイレクト選択ツール', key: 'A', ...directTool() });

// ============ ペンツール ============
function penTool() {
  let path = null;
  let d = null;
  let hoverInfo = null;
  function finish() {
    if (path) {
      if (path.segments.length < 2) path.remove();
      else { setSelection([path]); commit('ペン'); }
    }
    path = null;
    d = null;
    requestRender();
  }
  return {
    cursor: 'crosshair',
    deactivate() { finish(); },
    onKey(ev) {
      if (ev.key === 'Enter' || ev.key === 'Escape') { if (path) { finish(); return true; } }
      return false;
    },
    move(e) {
      hoverInfo = null;
      if (!path) {
        const sel = state.selection.filter((p) => p instanceof Path);
        const seg = anchorHit(e.view, allEditablePaths().filter((p) => !p.closed));
        if (seg && (seg.isFirst() || seg.isLast())) hoverInfo = { type: 'continue', seg };
        else {
          const a = anchorHit(e.view, sel);
          if (a) hoverInfo = { type: 'delete', seg: a };
          else {
            for (const p of sel) {
              const loc = p.getNearestLocation(e.point);
              if (loc && loc.point.getDistance(e.point) < zoomTol(5)) { hoverInfo = { type: 'add', loc }; break; }
            }
          }
        }
      } else if (path.segments.length > 1) {
        const f = toScreen(path.firstSegment.point);
        if (Math.hypot(f.x - e.view.x, f.y - e.view.y) < 8) hoverInfo = { type: 'close' };
      }
      state.cursor = e.point;
      this.mouse = e.shift && path ? path.lastSegment.point.add(constrain45(e.point.subtract(path.lastSegment.point))) : e.point;
      requestRender();
    },
    down(e) {
      d = { moved: false };
      if (!path) {
        if (hoverInfo && hoverInfo.type === 'continue') {
          path = hoverInfo.seg.path;
          if (hoverInfo.seg.isFirst()) path.reverse();
          setSelection([path]);
          state.segSel = new Set([path.lastSegment]);
          d.seg = path.lastSegment;
          d.continuing = true;
          return;
        }
        if (hoverInfo && hoverInfo.type === 'delete') {
          const p = hoverInfo.seg.path;
          hoverInfo.seg.remove();
          if (p.segments.length < 2) { p.remove(); clearSelection(); }
          commit('アンカーポイントを削除');
          hoverInfo = null;
          d = null;
          return;
        }
        if (hoverInfo && hoverInfo.type === 'add') {
          const loc = hoverInfo.loc;
          loc.path.divideAt(loc);
          commit('アンカーポイントを追加');
          hoverInfo = null;
          d = null;
          return;
        }
        let pt = snapPoint(e.point).point;
        path = new Path({ segments: [pt] });
        applyStyle(path, styleForNew('open'));
        if (state.style.fill.type !== 'none') path.fillColor = colorFromPaint(state.style.fill, path);
        addItem(path);
        setSelection([path]);
        d.seg = path.lastSegment;
        state.segSel = new Set([d.seg]);
        return;
      }
      // 始点クリックで閉じる
      if (path.segments.length > 1) {
        const f = toScreen(path.firstSegment.point);
        if (Math.hypot(f.x - e.view.x, f.y - e.view.y) < 8) {
          path.closed = true;
          d.seg = path.firstSegment;
          d.closing = true;
          return;
        }
      }
      // 最後の点クリックで方向線を消す
      const l = toScreen(path.lastSegment.point);
      if (Math.hypot(l.x - e.view.x, l.y - e.view.y) < 6) {
        path.lastSegment.handleOut = new paper.Point(0, 0);
        d.seg = path.lastSegment;
        d.cusp = true;
        requestRender();
        return;
      }
      let pt = e.shift ? path.lastSegment.point.add(constrain45(e.point.subtract(path.lastSegment.point))) : snapPoint(e.point, { exclude: [path] }).point;
      path.add(pt);
      d.seg = path.lastSegment;
      state.segSel = new Set([d.seg]);
      requestRender();
    },
    drag(e) {
      if (!d || !d.seg) return;
      d.moved = true;
      let v = e.point.subtract(d.seg.point);
      if (e.shift) v = constrain45(v);
      if (d.closing) {
        d.seg.handleIn = v.negate();
        if (!e.alt) d.seg.handleOut = v;
      } else if (d.cusp || e.alt) {
        d.seg.handleOut = v;
      } else {
        d.seg.handleOut = v;
        d.seg.handleIn = v.negate();
      }
      this.mouse = e.point;
      requestRender();
    },
    up() {
      if (d && d.closing) finish();
      d = null;
      requestRender();
    },
    overlay(ctx) {
      const t = tools.pen;
      if (path && path.parent && t.mouse && !d) {
        const last = path.lastSegment;
        const m = paper.view.matrix;
        const p0 = m.transform(last.point), c1 = m.transform(last.point.add(last.handleOut));
        const p1 = m.transform(t.mouse);
        ctx.strokeStyle = selColor(path);
        ctx.lineWidth = 1;
        ctx.beginPath();
        ctx.moveTo(p0.x, p0.y);
        ctx.bezierCurveTo(c1.x, c1.y, p1.x, p1.y, p1.x, p1.y);
        ctx.stroke();
      }
      if (hoverInfo) {
        const mp = toScreen(state.cursor || new paper.Point(0, 0));
        const sym = { close: '○', add: '+', delete: '−', continue: '/' }[hoverInfo.type];
        ctx.font = 'bold 12px system-ui';
        ctx.fillStyle = '#000';
        ctx.strokeStyle = '#fff';
        ctx.lineWidth = 3;
        ctx.strokeText(sym, mp.x + 9, mp.y + 16);
        ctx.fillText(sym, mp.x + 9, mp.y + 16);
      }
    },
  };
}
def('pen', { name: 'ペンツール', key: 'P', ...penTool() });

// ============ アンカーポイント追加・削除・切り替え ============
def('addAnchor', {
  name: 'アンカーポイントの追加ツール', key: '+', cursor: 'crosshair',
  down(e) {
    const h = pathHit(e.point);
    if (!h) return;
    const loc = h.item.getNearestLocation(e.point);
    if (!loc) return;
    h.item.divideAt(loc);
    setSelection([h.item]);
    commit('アンカーポイントを追加');
  },
});
def('deleteAnchor', {
  name: 'アンカーポイントの削除ツール', key: '-', cursor: 'crosshair',
  down(e) {
    const seg = anchorHit(e.view, allEditablePaths());
    if (!seg) return;
    const p = seg.path;
    seg.remove();
    if (p.segments.length < 2) p.remove();
    setSelection(p.parent ? [p] : []);
    commit('アンカーポイントを削除');
  },
});
function convertTool() {
  let d = null;
  return {
    name: 'アンカーポイントツール', key: 'Shift+C', cursor: 'crosshair',
    down(e) {
      d = null;
      const hh = handleHit(e.view);
      if (hh) { d = { mode: 'handle', seg: hh.seg, which: hh.which }; return; }
      const seg = anchorHit(e.view, allEditablePaths());
      if (!seg) return;
      if (!state.selection.includes(seg.path)) setSelection([seg.path]);
      state.segSel = new Set([seg]);
      d = { mode: 'anchor', seg, moved: false };
    },
    drag(e) {
      if (!d) return;
      d.moved = true;
      if (d.mode === 'handle') d.seg[d.which] = e.point.subtract(d.seg.point);
      else {
        const v = e.point.subtract(d.seg.point);
        d.seg.handleOut = v;
        d.seg.handleIn = v.negate();
      }
      requestRender();
    },
    up() {
      if (!d) return;
      if (d.mode === 'anchor' && !d.moved) {
        const s = d.seg;
        if (!s.handleIn.isZero() || !s.handleOut.isZero()) { s.handleIn = new paper.Point(0, 0); s.handleOut = new paper.Point(0, 0); }
        else s.smooth({ type: 'catmull-rom' });
      }
      commit('アンカーポイントを切り替え');
      d = null;
    },
  };
}
def('convertAnchor', convertTool());

// ============ はさみ ============
def('scissors', {
  name: 'はさみツール', key: 'C', cursor: 'crosshair',
  down(e) {
    const h = pathHit(e.point);
    if (!h) return;
    const p = h.item;
    const loc = p.getNearestLocation(e.point);
    if (!loc) return;
    const wasClosed = p.closed;
    const np = p.splitAt(loc);
    setSelection(np && np !== p ? [p, np] : [p]);
    commit(wasClosed ? 'パスを開く' : 'パスを分割');
  },
});

// ============ 図形ツール ============
function shapeTool(kind) {
  let d = null;
  let sides = null;
  function build(e) {
    const a = e.down;
    let b = e.point;
    if (kind === 'line') {
      if (!d.snapCache) { buildSnapCache([]); d.snapCache = true; }
      if (e.shift) b = a.add(constrain45(b.subtract(a)));
      else { const s = snapPoint(b); b = s.point; setGuides(s.guides); }
      const p = new Path.Line({ from: a, to: b, insert: false });
      return { item: p, info: `長さ: ${u(a.getDistance(b))}  角度: ${fmt(-b.subtract(a).angle, 1)}°` };
    }
    if (kind === 'polygon' || kind === 'star') {
      let v = b.subtract(a);
      const r = v.length;
      if (e.shift) v = new paper.Point({ angle: Math.round((v.angle + 90) / 45) * 45 - 90, length: r });
      let item;
      if (kind === 'polygon') {
        const n = sides || toolOpts.polygonSides;
        item = new Path.RegularPolygon({ center: a, sides: n, radius: Math.max(r, 0.01), insert: false });
      } else {
        const n = sides || toolOpts.starPoints;
        item = new Path.Star({ center: a, points: n, radius1: Math.max(r, 0.01), radius2: Math.max(r * toolOpts.starRatio, 0.01), insert: false });
      }
      item.rotate(v.angle + 90, a);
      return { item, info: `半径: ${u(r)}` };
    }
    if (!d.snapCache) { buildSnapCache([]); d.snapCache = true; }
    if (!e.shift) { const s = snapPoint(b); b = s.point; setGuides(s.guides); }
    let w = b.x - a.x, h = b.y - a.y;
    if (e.shift) { const m = Math.max(Math.abs(w), Math.abs(h)); w = m * Math.sign(w || 1); h = m * Math.sign(h || 1); }
    let rect = e.alt ? new paper.Rectangle(a.subtract([w, h]), a.add([w, h])) : new paper.Rectangle(a, a.add([w, h]));
    let item;
    if (kind === 'ellipse') item = new Path.Ellipse({ rectangle: rect, insert: false });
    else if (kind === 'roundRect') item = new Path.Rectangle({ rectangle: rect, radius: Math.min(toolOpts.cornerRadius, rect.width / 2, rect.height / 2), insert: false });
    else item = new Path.Rectangle({ rectangle: rect, insert: false });
    return { item, info: `W: ${u(rect.width)}  H: ${u(rect.height)}` };
  }
  return {
    cursor: 'crosshair',
    down(e) { d = { preview: null, moved: false }; sides = null; clearSnapCache(); },
    drag(e) {
      if (!d) return;
      d.moved = true;
      if (d.preview) d.preview.remove();
      const { item, info } = build(e);
      applyStyle(item, styleForNew(kind === 'line' ? 'open' : 'closed'));
      addItem(item);
      d.preview = item;
      d.last = e;
      label(info, e);
      requestRender();
    },
    onKey(ev) {
      if (!d || !d.preview || !(kind === 'polygon' || kind === 'star')) return false;
      if (ev.key === 'ArrowUp' || ev.key === 'ArrowDown') {
        const cur = sides || (kind === 'polygon' ? toolOpts.polygonSides : toolOpts.starPoints);
        sides = Math.max(3, Math.min(100, cur + (ev.key === 'ArrowUp' ? 1 : -1)));
        if (kind === 'polygon') toolOpts.polygonSides = sides; else toolOpts.starPoints = sides;
        this.drag(d.last);
        emit('toolopts');
        return true;
      }
      return false;
    },
    async up(e) {
      if (!d) return;
      state.overlay = null;
      const pv = d.preview;
      d = null;
      if (pv && pv.bounds.width + pv.bounds.height > zoomTol(1)) {
        setSelection([pv]);
        commit({ rect: '長方形', roundRect: '角丸長方形', ellipse: '楕円形', polygon: '多角形', star: 'スター', line: '直線' }[kind]);
        return;
      }
      if (pv) pv.remove();
      // クリックのみ: 数値で作成
      const { shapeDialog } = await import('./ui.js');
      const v = await shapeDialog(kind);
      if (!v) return;
      const a = e.down;
      let item;
      if (kind === 'line') item = new Path.Line({ from: a, to: a.add(new paper.Point({ angle: -v.angle, length: v.length })), insert: false });
      else if (kind === 'polygon') item = new Path.RegularPolygon({ center: a, sides: v.sides, radius: v.radius, insert: false });
      else if (kind === 'star') item = new Path.Star({ center: a, points: v.points, radius1: v.radius1, radius2: v.radius2, insert: false });
      else {
        const rect = new paper.Rectangle(a, new paper.Size(v.width, v.height));
        if (kind === 'ellipse') item = new Path.Ellipse({ rectangle: rect, insert: false });
        else if (kind === 'roundRect') item = new Path.Rectangle({ rectangle: rect, radius: v.radius, insert: false });
        else item = new Path.Rectangle({ rectangle: rect, insert: false });
      }
      applyStyle(item, styleForNew(kind === 'line' ? 'open' : 'closed'));
      addItem(item);
      setSelection([item]);
      commit('図形');
    },
  };
}
def('rect', { name: '長方形ツール', key: 'M', ...shapeTool('rect') });
def('roundRect', { name: '角丸長方形ツール', key: '', ...shapeTool('roundRect') });
def('ellipse', { name: '楕円形ツール', key: 'L', ...shapeTool('ellipse') });
def('polygon', { name: '多角形ツール', key: '', ...shapeTool('polygon') });
def('star', { name: 'スターツール', key: '', ...shapeTool('star') });
def('line', { name: '直線ツール', key: '\\', ...shapeTool('line') });

// ============ 鉛筆・ブラシ ============
function freehand(kind) {
  let path = null;
  return {
    cursor: 'crosshair',
    down(e) {
      path = new Path({ segments: [e.point] });
      const st = styleForNew('open');
      if (kind === 'brush') { st.strokeWidth = toolOpts.brushSize; st.strokeCap = 'round'; st.strokeJoin = 'round'; st.dashArray = []; }
      if (st.stroke.type === 'none') st.stroke = state.style.fill.type !== 'none' ? state.style.fill : { type: 'solid', color: '#000000', alpha: 1 };
      applyStyle(path, st);
      addItem(path);
    },
    drag(e) {
      if (!path) return;
      path.add(e.point);
      requestRender();
    },
    up() {
      if (!path) return;
      if (path.segments.length < 2) { path.remove(); path = null; return; }
      const close = path.firstSegment.point.getDistance(path.lastSegment.point) < zoomTol(8) && path.length > zoomTol(40);
      path.simplify(toolOpts.pencilSmooth / Math.max(paper.view.zoom, 0.1) * 1.5);
      if (close) { path.lastSegment.remove(); path.closed = true; }
      setSelection([path]);
      commit(kind === 'brush' ? 'ブラシ' : '鉛筆');
      path = null;
    },
  };
}
def('pencil', { name: '鉛筆ツール', key: 'N', ...freehand('pencil') });
def('brush', { name: 'ブラシツール', key: 'B', ...freehand('brush') });

// ============ 消しゴム ============
function eraserTool() {
  let pts = null;
  let mouse = null;
  return {
    name: '消しゴムツール', key: 'Shift+E', cursor: 'none',
    move(e) { mouse = e.point; requestRender(); },
    down(e) { pts = [e.point]; mouse = e.point; },
    drag(e) { if (pts) pts.push(e.point); mouse = e.point; requestRender(); },
    up() {
      if (!pts) return;
      const r = toolOpts.eraserSize / 2 / paper.view.zoom;
      const line = new Path({ segments: pts, insert: false });
      if (pts.length === 1) line.add(pts[0].add([0.01, 0]));
      line.simplify(1 / paper.view.zoom);
      let eraser;
      try {
        if (!window.PaperOffset) throw new Error('no offset');
        eraser = window.PaperOffset.offsetStroke(line, r, { cap: 'round', join: 'round', insert: false });
      } catch {
        eraser = null;
        for (const p of pts) {
          const c = new Path.Circle({ center: p, radius: r, insert: false });
          eraser = eraser ? eraser.unite(c, { insert: false }) : c;
        }
      }
      pts = null;
      const eb = eraser.bounds;
      const scope = state.selection.length ? state.selection : (state.isolated ? state.isolated.children : paper.project.layers.flatMap((l) => l.children));
      const targets = [];
      for (const it of scope) if (isEditable(it) && it.bounds.intersects(eb)) targets.push(it);
      let changed = false;
      for (const it of targets) {
        const leaves = shapeLeaves(it);
        for (const p of leaves) {
          if (!p.parent || !p.bounds.intersects(eb) || p.clipMask) continue;
          const open = p instanceof Path && !p.closed;
          let res;
          try { res = p.subtract(eraser, { insert: false, trace: !open }); } catch { continue; }
          if (!res) continue;
          res.style = p.style;
          if (Math.abs(res.area || 0) < 0.01 && (!open || !(res.length > 0.01))) { p.remove(); changed = true; continue; }
          // 離れた断片は別々のパスにする
          const pieces = open ? [res] : ops.splitPieces(res);
          let prev = p;
          for (const piece of pieces) {
            if (piece !== res) piece.style = p.style;
            piece.insertAbove(prev);
            prev = piece;
          }
          if (state.selection.includes(p)) state.selection.push(...pieces);
          p.remove();
          changed = true;
        }
      }
      if (changed) {
        state.selection = state.selection.filter((it) => it.parent);
        const ns = state.selection;
        setSelection(ns);
        commit('消しゴム');
      }
      requestRender();
    },
    overlay(ctx) {
      if (!mouse) return;
      const p = toScreen(mouse);
      ctx.strokeStyle = '#000';
      ctx.lineWidth = 1;
      ctx.beginPath(); ctx.arc(p.x, p.y, toolOpts.eraserSize / 2, 0, Math.PI * 2); ctx.stroke();
      ctx.strokeStyle = '#fff';
      ctx.beginPath(); ctx.arc(p.x, p.y, toolOpts.eraserSize / 2 + 1, 0, Math.PI * 2); ctx.stroke();
      if (pts && pts.length > 1) {
        ctx.strokeStyle = 'rgba(255,60,60,.35)';
        ctx.lineWidth = toolOpts.eraserSize;
        ctx.lineCap = 'round'; ctx.lineJoin = 'round';
        ctx.beginPath();
        pts.forEach((q, i) => { const s = toScreen(q); i ? ctx.lineTo(s.x, s.y) : ctx.moveTo(s.x, s.y); });
        ctx.stroke();
      }
    },
  };
}
def('eraser', eraserTool());

// ============ 文字ツール ============
def('type', {
  name: '文字ツール', key: 'T', cursor: 'text',
  down(e) {
    const h = hitTest(e.point);
    if (h && h.item instanceof PointText) return editText(h.item);
    const t = new PointText({ point: e.point, content: '' });
    t.fontFamily = state.text.fontFamily;
    t.fontSize = state.text.fontSize;
    t.fontWeight = state.text.fontWeight;
    t.justification = state.text.justification;
    t.leading = state.text.leading || state.text.fontSize * 1.2;
    const fill = state.style.fill.type !== 'none' && !(state.style.fill.type === 'solid' && state.style.fill.color.toLowerCase() === '#ffffff') ? state.style.fill : (state.style.stroke.type !== 'none' ? state.style.stroke : { type: 'solid', color: '#000000', alpha: 1 });
    t.fillColor = colorFromPaint(fill.type === 'solid' ? fill : { type: 'solid', color: '#000000', alpha: 1 }, t);
    addItem(t);
    editText(t, true);
  },
});

let textEditor = null;
export function editText(item, isNew = false) {
  if (textEditor) textEditor.commit();
  const stage = document.getElementById('stage');
  const ta = document.createElement('textarea');
  ta.className = 'text-editor';
  ta.value = item.content;
  ta.spellcheck = false;
  const z = paper.view.zoom * Math.sqrt(Math.abs(item.globalMatrix.a * item.globalMatrix.d - item.globalMatrix.b * item.globalMatrix.c));
  ta.style.font = `${item.fontWeight || 'normal'} ${item.fontSize * z}px ${quoteFont(item.fontFamily)}`;
  ta.style.lineHeight = `${item.leading * z}px`;
  ta.style.color = item.fillColor ? item.fillColor.toCSS(true) : '#000';
  ta.style.textAlign = item.justification;
  const base = toScreen(item.globalMatrix.transform(item.point));
  const asc = item.fontSize * z * 0.88;
  const place = () => {
    const lines = ta.value.split('\n');
    const ctx = document.createElement('canvas').getContext('2d');
    ctx.font = ta.style.font;
    const w = Math.max(20, ...lines.map((l) => ctx.measureText(l).width)) + item.fontSize * z * 0.6;
    ta.style.width = w + 'px';
    ta.style.height = lines.length * item.leading * z + 6 + 'px';
    let left = base.x;
    if (item.justification === 'center') left -= w / 2;
    if (item.justification === 'right') left -= w;
    ta.style.left = left + 'px';
    ta.style.top = base.y - asc - 2 + 'px';
  };
  place();
  stage.appendChild(ta);
  item.visible = false;
  requestRender();
  ta.addEventListener('input', place);
  let done = false;
  const commitEdit = (cancel = false) => {
    if (done) return;
    done = true;
    textEditor = null;
    item.visible = true;
    const v = ta.value;
    ta.remove();
    if (!cancel) item.content = v;
    if (!item.content.trim()) { item.remove(); clearSelection(); if (!isNew) commit('テキストを削除'); }
    else { setSelection([item]); commit(isNew ? 'テキスト' : 'テキストを編集'); }
    requestRender();
  };
  ta.addEventListener('keydown', (ev) => {
    ev.stopPropagation();
    if (ev.key === 'Escape') { ev.preventDefault(); commitEdit(isNew ? false : false); setTool('select'); }
    if (ev.key === 'Enter' && (ev.ctrlKey || ev.metaKey)) { ev.preventDefault(); commitEdit(); }
  });
  ta.addEventListener('blur', () => commitEdit());
  textEditor = { commit: () => commitEdit(), item };
  setTimeout(() => { ta.focus(); ta.select(); }, 0);
}
export function commitTextEdit() { if (textEditor) textEditor.commit(); }
export function isEditingText() { return !!textEditor; }
function quoteFont(f) { return /^(serif|sans-serif|monospace)$/.test(f) ? f : `"${f}", sans-serif`; }

// ============ スポイト ============
def('eyedropper', {
  name: 'スポイトツール', key: 'I', cursor: 'copy',
  down(e) {
    const h = hitTest(e.point, { exclude: (it) => state.selection.some((s) => s === it || it.isDescendant(s)) });
    if (!h) return;
    const src = h.item;
    const st = readStyle(src);
    if (!st) return;
    Object.assign(state.style, st);
    const targets = state.selection.filter((it) => it !== src);
    for (const it of targets) {
      applyStyle(it, st);
      if (src instanceof PointText) for (const t of (it instanceof PointText ? [it] : it.getItems ? it.getItems({ class: PointText }) : [])) {
        t.fontFamily = src.fontFamily; t.fontSize = src.fontSize; t.fontWeight = src.fontWeight; t.leading = src.leading;
      }
    }
    if (targets.length) commit('スポイト');
    emit('style');
  },
});

// ============ 手のひら・ズーム ============
def('hand', {
  name: '手のひらツール', key: 'H', cursor: 'grab',
  down() { cursor('grabbing'); },
  drag(e) { panBy(e.viewDelta.x, e.viewDelta.y); },
  up() { cursor('grab'); },
});
def('zoom', (() => {
  let moved = false;
  return {
    name: 'ズームツール', key: 'Z', cursor: 'zoom-in',
    down() { moved = false; },
    drag(e) { moved = true; state.overlay = { marquee: new paper.Rectangle(e.down, e.point) }; requestRender(); },
    up(e) {
      state.overlay = null;
      if (moved) {
        const r = new paper.Rectangle(e.down, e.point);
        if (r.width > 2 / paper.view.zoom && r.height > 2 / paper.view.zoom) {
          const vs = paper.view.viewSize;
          setZoom(Math.min(vs.width / r.width, vs.height / r.height) * 0.95);
          paper.view.center = r.center;
          requestRender();
          return;
        }
      }
      zoomAt(e.alt ? 0.5 : 2, e.view);
    },
  };
})());

// ============ 回転・拡大縮小ツール ============
function pivotTool(kind) {
  let pivot = null;
  let d = null;
  return {
    cursor: 'crosshair',
    activate() { pivot = null; },
    down(e) {
      if (!state.selection.length) { toast('オブジェクトを選択してください'); return; }
      d = { moved: false, applied: kind === 'rotate' ? 0 : { sx: 1, sy: 1 } };
      d.pv = pivot || selectionBounds().center;
      d.copy = e.alt;
    },
    drag(e) {
      if (!d) return;
      if (!d.moved && d.copy) { const c = ops.duplicate(state.selection); setSelection(c); }
      d.moved = true;
      const pv = d.pv;
      if (kind === 'rotate') {
        let ang = e.point.subtract(pv).angle - e.down.subtract(pv).angle;
        if (e.shift) ang = Math.round(ang / 45) * 45;
        const step = ang - d.applied;
        for (const it of state.selection) { it.rotate(step, pv); it.data.angle = ops.normAngle((it.data.angle || 0) + step); }
        d.applied = ang;
        label(`${fmt(ops.normAngle(ang), 1)}°`, e);
      } else {
        const a = e.down.subtract(pv), b = e.point.subtract(pv);
        let sx = Math.abs(a.x) > 1e-6 ? b.x / a.x : 1;
        let sy = Math.abs(a.y) > 1e-6 ? b.y / a.y : 1;
        if (e.shift) { const s = b.length / Math.max(a.length, 1e-6); sx = sy = s; }
        if (Math.abs(sx) < 1e-4) sx = 1e-4;
        if (Math.abs(sy) < 1e-4) sy = 1e-4;
        for (const it of state.selection) it.scale(sx / d.applied.sx, sy / d.applied.sy, pv);
        d.applied = { sx, sy };
        label(`${fmt(sx * 100, 1)}% × ${fmt(sy * 100, 1)}%`, e);
      }
      requestRender();
    },
    async up(e) {
      if (!d) return;
      state.overlay = null;
      const wasMoved = d.moved;
      const applied = d.applied;
      const copied = d.copy;
      d = null;
      if (wasMoved) {
        if (kind === 'rotate') ops.recordTransform({ kind: 'rotate', angle: applied, copy: copied, pivot: pivot });
        else ops.recordTransform({ kind: 'scale', sx: applied.sx, sy: applied.sy, copy: copied, pivot });
        commit(kind === 'rotate' ? '回転' : '拡大・縮小');
      } else {
        if (e.alt) {
          const { transformDialog } = await import('./ui.js');
          pivot = e.down;
          transformDialog(kind, pivot);
        } else pivot = e.down;
        requestRender();
      }
    },
    overlay(ctx) {
      if (!state.selection.length) return;
      const pv = pivot || (selectionBounds() && selectionBounds().center);
      if (!pv) return;
      const p = toScreen(pv);
      ctx.strokeStyle = '#4f8cff';
      ctx.lineWidth = 1.5;
      ctx.beginPath(); ctx.arc(p.x, p.y, 6, 0, Math.PI * 2); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(p.x - 10, p.y); ctx.lineTo(p.x + 10, p.y); ctx.moveTo(p.x, p.y - 10); ctx.lineTo(p.x, p.y + 10); ctx.stroke();
    },
  };
}
def('rotate', { name: '回転ツール', key: 'R', ...pivotTool('rotate') });
def('scale', { name: '拡大・縮小ツール', key: 'S', ...pivotTool('scale') });

// ============ グラデーションツール ============
def('gradient', (() => {
  let d = null;
  function targets() {
    const out = [];
    for (const it of state.selection) out.push(...shapeLeaves(it));
    return out;
  }
  return {
    name: 'グラデーションツール', key: 'G', cursor: 'crosshair',
    down(e) {
      const ts = targets();
      if (!ts.length) {
        const it = pickItem(e.point);
        if (it) setSelection([it]);
        d = null;
        return;
      }
      d = { ts };
      for (const p of ts) {
        if (!p.fillColor || p.fillColor.type !== 'gradient') {
          const base = state.style.fill.type === 'linear' || state.style.fill.type === 'radial' ? state.style.fill
            : { type: 'linear', angle: 0, stops: [{ color: '#ffffff', alpha: 1, offset: 0 }, { color: '#000000', alpha: 1, offset: 1 }] };
          p.fillColor = colorFromPaint(base, p);
        }
      }
    },
    drag(e) {
      if (!d) return;
      let to = e.point;
      if (e.shift) to = e.down.add(constrain45(e.point.subtract(e.down)));
      for (const p of d.ts) {
        const c = p.fillColor.clone();
        c.origin = e.down;
        c.destination = to;
        p.fillColor = c;
      }
      d.moved = true;
      requestRender();
    },
    up() {
      if (d && d.moved) { emit('style'); commit('グラデーション'); }
      d = null;
    },
    overlay(ctx) {
      const ts = targets();
      const p = ts.find((x) => x.fillColor && x.fillColor.type === 'gradient');
      if (!p) return;
      const c = p.fillColor;
      const m = paper.view.matrix.appended(p.globalMatrix);
      const a = m.transform(c.origin), b = m.transform(c.destination);
      ctx.strokeStyle = '#000'; ctx.lineWidth = 3;
      ctx.beginPath(); ctx.moveTo(a.x, a.y); ctx.lineTo(b.x, b.y); ctx.stroke();
      ctx.strokeStyle = '#fff'; ctx.lineWidth = 1.5;
      ctx.beginPath(); ctx.moveTo(a.x, a.y); ctx.lineTo(b.x, b.y); ctx.stroke();
      for (const s of c.gradient.stops) {
        const q = a.add(b.subtract(a).multiply(s.offset ?? 0));
        drawCircle(ctx, q, 5, s.color.toCSS(true), '#000');
      }
      drawSquare(ctx, a, 8, '#fff', '#000');
    },
  };
})());

// ============ シェイプ形成ツール ============
def('shapeBuilder', (() => {
  let regions = null;
  let sources = null;
  let hoverR = null;
  let picked = null;
  let alt = false;
  function prepare() {
    sources = sortByZ(state.selection).filter((it) => it instanceof Path || it instanceof CompoundPath);
    if (sources.length < 1) { regions = null; return; }
    const shapes = sources.map((s) => { const c = s.clone({ insert: false }); if (c instanceof Path) c.closed = true; return c; });
    try { regions = ops.atomicRegions(shapes); } catch (err) { console.warn(err); regions = null; }
    regions && regions.forEach((r) => { r.ownerIndex = shapes.indexOf(r.owner); });
  }
  function regionAt(pt) {
    if (!regions) return null;
    for (const r of regions) if (r.shape.contains(pt)) return r;
    return null;
  }
  return {
    name: 'シェイプ形成ツール', key: 'Shift+M', cursor: 'crosshair',
    activate() {
      regions = null;
      if (state.selection.length) prepare();
      if (!state.selection.length) toast('重なった図形を選択してから使います');
    },
    deactivate() { regions = null; hoverR = null; },
    move(e) {
      if (!regions && state.selection.length) prepare();
      const r = regionAt(e.point);
      if (r !== hoverR) { hoverR = r; requestRender(); }
      alt = e.alt;
    },
    down(e) {
      if (!regions) prepare();
      if (!regions) return;
      alt = e.alt;
      picked = new Set();
      const r = regionAt(e.point);
      if (r) picked.add(r);
      requestRender();
    },
    drag(e) {
      if (!picked) return;
      const r = regionAt(e.point);
      if (r) picked.add(r);
      hoverR = r;
      requestRender();
    },
    up() {
      if (!picked || !picked.size) { picked = null; return; }
      const chosen = [...picked];
      picked = null;
      const parentAnchor = sources[sources.length - 1];
      const remaining = regions.filter((r) => !chosen.includes(r));
      const results = [];
      // 選ばなかった領域は元の図形ごとにまとめ直す
      const byOwner = new Map();
      for (const r of remaining) {
        if (!byOwner.has(r.ownerIndex)) byOwner.set(r.ownerIndex, []);
        byOwner.get(r.ownerIndex).push(r);
      }
      const ordered = [...byOwner.entries()].sort((a, b) => a[0] - b[0]);
      for (const [idx, list] of ordered) {
        let acc = list[0].shape;
        for (let i = 1; i < list.length; i++) acc = acc.unite(list[i].shape, { insert: false });
        const src = sources[idx];
        acc.style = src.style;
        results.push({ z: idx, item: acc });
      }
      if (!alt) {
        let acc = chosen[0].shape;
        for (let i = 1; i < chosen.length; i++) acc = acc.unite(chosen[i].shape, { insert: false });
        const top = chosen.reduce((m, r) => (r.ownerIndex > m.ownerIndex ? r : m), chosen[0]);
        const first = chosen[0];
        acc.style = sources[first.ownerIndex].style;
        results.push({ z: top.ownerIndex + 0.5, item: acc });
      }
      results.sort((a, b) => a.z - b.z);
      let prev = null;
      const created = [];
      for (const r of results) {
        if (prev) r.item.insertAbove(prev); else r.item.insertAbove(parentAnchor);
        prev = r.item;
        created.push(r.item);
      }
      for (const s of sources) s.remove();
      setSelection(created);
      commit('シェイプ形成');
      prepare();
      hoverR = null;
      requestRender();
    },
    overlay(ctx) {
      if (!regions) return;
      for (const r of regions) {
        ctx.strokeStyle = 'rgba(79,140,255,.5)';
        ctx.lineWidth = 1;
        ctx.setLineDash([3, 3]);
        ctx.stroke(screenPath(r.shape));
      }
      ctx.setLineDash([]);
      const hl = new Set(picked ? picked : []);
      if (hoverR) hl.add(hoverR);
      for (const r of hl) {
        const p = screenPath(r.shape);
        ctx.fillStyle = alt ? 'rgba(255,60,60,.35)' : 'rgba(120,120,120,.45)';
        ctx.fill(p, 'evenodd');
        ctx.strokeStyle = alt ? '#ff3c3c' : '#4f8cff';
        ctx.lineWidth = 2;
        ctx.stroke(p);
      }
    },
  };
})());

// ============ アートボードツール ============
def('artboard', (() => {
  let d = null;
  const rect = () => { const a = state.artboard; return new paper.Rectangle(a.x, a.y, a.width, a.height); };
  function handle(view) {
    for (const h of boxHandles(rect())) if (Math.abs(h.p.x - view.x) <= HANDLE && Math.abs(h.p.y - view.y) <= HANDLE) return h;
    return null;
  }
  return {
    name: 'アートボードツール', key: 'Shift+O', cursor: 'default',
    move(e) {
      const h = handle(e.view);
      cursor(h ? HANDLE_CURSOR[h.key] : rect().contains(e.point) ? 'move' : 'crosshair');
    },
    down(e) {
      const h = handle(e.view);
      d = { start: { ...state.artboard }, key: h ? h.key : null, mode: h ? 'resize' : rect().contains(e.point) ? 'move' : 'new' };
    },
    drag(e) {
      if (!d) return;
      const a = state.artboard, s = d.start;
      const dv = e.point.subtract(e.down);
      if (d.mode === 'move') { a.x = Math.round(s.x + dv.x); a.y = Math.round(s.y + dv.y); }
      else if (d.mode === 'new') {
        const r = new paper.Rectangle(e.down, e.point);
        Object.assign(a, { x: Math.round(r.x), y: Math.round(r.y), width: Math.max(1, Math.round(r.width)), height: Math.max(1, Math.round(r.height)) });
      } else {
        let { x, y, width, height } = s;
        const k = d.key;
        if (k.includes('l')) { x = s.x + dv.x; width = s.width - dv.x; }
        if (k.includes('r')) width = s.width + dv.x;
        if (k[0] === 't') { y = s.y + dv.y; height = s.height - dv.y; }
        if (k[0] === 'b') height = s.height + dv.y;
        if (width < 1) width = 1;
        if (height < 1) height = 1;
        Object.assign(a, { x: Math.round(x), y: Math.round(y), width: Math.round(width), height: Math.round(height) });
      }
      label(`W: ${u(a.width)}  H: ${u(a.height)}`, e);
      emit('artboard');
      requestRender();
    },
    up() {
      if (d) { state.overlay = null; commit('アートボード'); }
      d = null;
    },
    overlay(ctx) {
      const r = rect();
      const tl = toScreen(r.topLeft), br = toScreen(r.bottomRight);
      ctx.strokeStyle = '#4f8cff';
      ctx.lineWidth = 2;
      ctx.strokeRect(tl.x, tl.y, br.x - tl.x, br.y - tl.y);
      for (const h of boxHandles(r)) drawSquare(ctx, h.p, HANDLE + 1, '#fff', '#4f8cff');
      ctx.fillStyle = '#ddd';
      ctx.font = '11px system-ui';
      ctx.fillText(`アートボード  ${u(r.width)} × ${u(r.height)} ${state.units}`, tl.x, tl.y - 6);
    },
  };
})());

export const TOOL_ORDER = [
  ['select', 'direct'], ['pen', 'addAnchor', 'deleteAnchor', 'convertAnchor'], ['type'], ['line'],
  ['rect', 'roundRect', 'ellipse', 'polygon', 'star'], ['pencil', 'brush'], ['eraser', 'scissors'],
  ['rotate', 'scale'], ['shapeBuilder'], ['gradient'], ['eyedropper'], ['artboard'], ['hand', 'zoom'],
];
export function allTools() { return tools; }
void outlineItem; void isLayer; void paintFromColor; void Raster;

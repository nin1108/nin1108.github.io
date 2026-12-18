// キャンバス上のポインター・ホイール・タッチ操作をツールへ振り分ける。
import { paper, state, requestRender, emit } from './core.js';
import { currentTool, setOverlayElement, getTool } from './tools.js';
import { zoomAt, panBy } from './render.js';

let spaceDown = false;
export function isSpaceDown() { return spaceDown; }
export function setSpaceDown(v) {
  spaceDown = v;
  const ov = document.getElementById('ov');
  if (ov) ov.style.cursor = v ? 'grab' : (currentTool().cursor || 'default');
}

export function initInput(ov) {
  setOverlayElement(ov);
  const pointers = new Map();
  let drag = null;
  let pinch = null;
  let lastTap = { t: 0, x: 0, y: 0 };

  const viewPt = (ev) => {
    const r = ov.getBoundingClientRect();
    return new paper.Point(ev.clientX - r.left, ev.clientY - r.top);
  };
  const mk = (ev, extra = {}) => {
    const view = viewPt(ev);
    return {
      view, point: paper.view.viewToProject(view),
      shift: ev.shiftKey, alt: ev.altKey, mod: ev.ctrlKey || ev.metaKey,
      pointerType: ev.pointerType, button: ev.button, original: ev, ...extra,
    };
  };

  ov.addEventListener('pointerdown', (ev) => {
    ov.setPointerCapture(ev.pointerId);
    pointers.set(ev.pointerId, viewPt(ev));
    if (pointers.size === 2) {
      // 2 本指: ピンチズームと移動に切り替え。タッチの操作はまだツールに渡していないので捨てるだけ
      if (drag && drag.tool && drag.started && !drag.panning) {
        if (drag.tool.cancel) drag.tool.cancel();
        else if (drag.tool.up) { try { drag.tool.up({ ...drag.last, down: drag.downEv.point, downView: drag.downEv.view, delta: new paper.Point(0, 0), viewDelta: new paper.Point(0, 0) }); } catch { /* noop */ } }
      }
      drag = null;
      const [a, b] = [...pointers.values()];
      pinch = { dist: a.getDistance(b), mid: a.add(b).divide(2) };
      return;
    }
    if (pointers.size > 2) return;
    ev.preventDefault();
    const e = mk(ev);
    const panning = spaceDown || ev.button === 1 || state.tool === 'hand';
    const now = performance.now();
    const isDbl = now - lastTap.t < 350 && Math.hypot(e.view.x - lastTap.x, e.view.y - lastTap.y) < 8;
    lastTap = { t: isDbl ? 0 : now, x: e.view.x, y: e.view.y };
    if (ev.button === 2) return;
    const tool = panning ? getTool('hand') : currentTool();
    drag = { tool, downEv: e, last: e, started: false, panning, moved: false };
    if (isDbl && tool.dblclick && !panning) {
      drag = null;
      tool.dblclick(e);
      requestRender();
      return;
    }
    if (panning) { ov.style.cursor = 'grabbing'; return; }
    drag.deferred = e.pointerType === 'touch';
    if (!drag.deferred) startTool(drag);
    requestRender();
  });
  // タッチは 2 本目の指 (ピンチ) の可能性があるので、動き始めるか指を離すまでツールに渡さない
  function startTool(d) {
    if (d.started) return;
    const e = d.downEv;
    d.started = true;
    if (d.tool.down) d.tool.down({ ...e, down: e.point, downView: e.view, delta: new paper.Point(0, 0), viewDelta: new paper.Point(0, 0) });
  }

  ov.addEventListener('pointermove', (ev) => {
    if (pointers.has(ev.pointerId)) pointers.set(ev.pointerId, viewPt(ev));
    if (pinch && pointers.size >= 2) {
      const [a, b] = [...pointers.values()];
      const dist = a.getDistance(b);
      const mid = a.add(b).divide(2);
      panBy(mid.x - pinch.mid.x, mid.y - pinch.mid.y);
      if (pinch.dist > 0) zoomAt(dist / pinch.dist, mid);
      pinch = { dist, mid };
      emit('view');
      return;
    }
    const e = mk(ev);
    state.cursor = e.point;
    emit('cursor', e.point);
    if (!drag) {
      const tool = currentTool();
      if (!spaceDown && tool.move) tool.move(e);
      if (state.view.rulers) requestRender();
      return;
    }
    const last = drag.last;
    const de = {
      ...e, down: drag.downEv.point, downView: drag.downEv.view,
      delta: e.point.subtract(last.point), viewDelta: e.view.subtract(last.view),
    };
    if (!drag.moved && e.view.getDistance(drag.downEv.view) < (e.pointerType === 'touch' ? 6 : 3)) return;
    drag.moved = true;
    if (!drag.panning) startTool(drag);
    drag.last = e;
    if (drag.panning) { panBy(de.viewDelta.x, de.viewDelta.y); emit('view'); return; }
    if (drag.tool.drag) drag.tool.drag(de);
    if (drag.tool.id === 'hand') emit('view');
  });

  const end = (ev) => {
    pointers.delete(ev.pointerId);
    if (pinch) { if (pointers.size < 2) pinch = null; return; }
    if (!drag) return;
    const d = drag;
    drag = null;
    if (d.panning) { ov.style.cursor = spaceDown ? 'grab' : (currentTool().cursor || 'default'); return; }
    const e = mk(ev);
    startTool(d);
    const de = { ...e, point: d.moved ? e.point : d.downEv.point, down: d.downEv.point, downView: d.downEv.view, delta: new paper.Point(0, 0), viewDelta: new paper.Point(0, 0), moved: d.moved };
    if (d.started && d.tool.up) d.tool.up(de);
    requestRender();
  };
  ov.addEventListener('pointerup', end);
  ov.addEventListener('pointercancel', end);
  ov.addEventListener('contextmenu', (ev) => ev.preventDefault());
  ov.addEventListener('pointerleave', () => { if (!drag) { state.cursor = null; state.hover = null; requestRender(); } });

  ov.addEventListener('wheel', (ev) => {
    ev.preventDefault();
    const v = viewPt(ev);
    if (ev.ctrlKey || ev.metaKey || ev.altKey) {
      const f = Math.exp(-ev.deltaY * (ev.deltaMode === 1 ? 0.05 : 0.0025));
      zoomAt(f, v);
    } else {
      const k = ev.deltaMode === 1 ? 16 : 1;
      if (ev.shiftKey) panBy(-(ev.deltaY || ev.deltaX) * k, 0);
      else panBy(-ev.deltaX * k, -ev.deltaY * k);
    }
    emit('view');
  }, { passive: false });
}

// 画面中央のキャンバス: 描画と、関節・ポーズ・塗り分けの操作。
import { project, ui, sel, on, emit, commit, poseAt, editableKey, worldMatrices, worldJoints, rootOf, byId, childrenOf, resegment, keyAt } from './model.js';
import { mul, inv, apply, angleOf, wrap180, clamp } from './util.js';
import { overlayCanvas, partColor, bonesOf } from './imageproc.js';

let canvas, ctx, wrapEl, dpr = 1;
const view = { scale: 1, ox: 0, oy: 0, fitKey: '' };
let queued = false;
export function requestRender() {
  if (queued) return;
  queued = true;
  requestAnimationFrame(() => { queued = false; render(); });
}

export function initView(el) {
  wrapEl = el;
  canvas = el.querySelector('canvas');
  ctx = canvas.getContext('2d');
  new ResizeObserver(() => { resize(); }).observe(el);
  resize();
  initPointer();
  on('change', () => { refit(); requestRender(); });
  on('mode', () => { refit(true); requestRender(); });
  on('frame', requestRender);
}
function resize() {
  const r = wrapEl.getBoundingClientRect();
  dpr = window.devicePixelRatio || 1;
  canvas.width = Math.max(1, Math.round(r.width * dpr));
  canvas.height = Math.max(1, Math.round(r.height * dpr));
  canvas.style.width = r.width + 'px';
  canvas.style.height = r.height + 'px';
  refit(true);
  render();
}
function contentSize() {
  const ch = sel();
  if (ui.mode === 'setup') return ch ? { w: ch.src.width, h: ch.src.height, key: 's' + ch.id } : null;
  return { w: project.width, h: project.height, key: `a${project.width}x${project.height}` };
}
export function refit(force = false) {
  const c = contentSize();
  if (!c) return;
  if (!force && view.fitKey === c.key) return;
  view.fitKey = c.key;
  const W = canvas.width / dpr, H = canvas.height / dpr;
  const pad = 24;
  view.scale = Math.min((W - pad * 2) / c.w, (H - pad * 2) / c.h);
  view.ox = (W - c.w * view.scale) / 2;
  view.oy = (H - c.h * view.scale) / 2;
}
const toScreen = (x, y) => ({ x: view.ox + x * view.scale, y: view.oy + y * view.scale });
const toContent = (x, y) => ({ x: (x - view.ox) / view.scale, y: (y - view.oy) / view.scale });
const screenBase = () => [dpr * view.scale, 0, 0, dpr * view.scale, dpr * view.ox, dpr * view.oy];
function zoomAt(f, sx, sy) {
  const p = toContent(sx, sy);
  view.scale = clamp(view.scale * f, 0.02, 40);
  view.ox = sx - p.x * view.scale;
  view.oy = sy - p.y * view.scale;
  requestRender();
}

// ---------- 描画 ----------
function checker(x, y, w, h) {
  ctx.save();
  ctx.beginPath(); ctx.rect(x, y, w, h); ctx.clip();
  ctx.fillStyle = '#fff'; ctx.fillRect(x, y, w, h);
  ctx.fillStyle = '#e3e3e3';
  const s = 10 * dpr;
  for (let yy = Math.floor(y / s) * s; yy < y + h; yy += s) for (let xx = Math.floor(x / s) * s + ((yy / s) % 2) * s; xx < x + w; xx += s * 2) ctx.fillRect(xx, yy, s, s);
  ctx.restore();
}
export function zOrderOf(ch) {
  const ids = bonesOf(ch.joints).map((b) => b.id);
  const order = ch.zOrder.filter((id) => ids.includes(id));
  for (const id of ids) if (!order.includes(id)) order.push(id);
  return order;
}
/** キャラクターを描く。base は「舞台座標 → 出力ピクセル」の行列 */
export function drawCharacter(c2d, ch, pose, base) {
  if (!ch.sprites) return;
  const M = worldMatrices(ch, pose);
  for (const id of zOrderOf(ch)) {
    const sp = ch.sprites.get(id);
    if (!sp) continue;
    const m = mul(base, M.get(id));
    c2d.setTransform(m[0], m[1], m[2], m[3], m[4], m[5]);
    c2d.drawImage(sp.canvas, sp.ox, sp.oy);
  }
  c2d.setTransform(1, 0, 0, 1, 0, 0);
}
let onionCanvas = null;
function drawGhost(ch, pose, color) {
  if (!onionCanvas || onionCanvas.width !== canvas.width || onionCanvas.height !== canvas.height) {
    onionCanvas = document.createElement('canvas');
    onionCanvas.width = canvas.width; onionCanvas.height = canvas.height;
  }
  const o = onionCanvas.getContext('2d');
  o.setTransform(1, 0, 0, 1, 0, 0);
  o.clearRect(0, 0, onionCanvas.width, onionCanvas.height);
  drawCharacter(o, ch, pose, screenBase());
  o.globalCompositeOperation = 'source-in';
  o.fillStyle = color;
  o.fillRect(0, 0, onionCanvas.width, onionCanvas.height);
  o.globalCompositeOperation = 'source-over';
  ctx.save();
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.globalAlpha = 0.28;
  ctx.drawImage(onionCanvas, 0, 0);
  ctx.restore();
}

function render() {
  if (!ctx) return;
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.fillStyle = '#4b4b4b';
  ctx.fillRect(0, 0, canvas.width, canvas.height);
  if (ui.mode === 'setup') renderSetup(); else renderAnim();
}

function renderSetup() {
  const ch = sel();
  if (!ch || !ch.proc) return;
  const { w, h } = ch.proc;
  const a = toScreen(0, 0), b = toScreen(w, h);
  checker(a.x * dpr, a.y * dpr, (b.x - a.x) * dpr, (b.y - a.y) * dpr);
  if (!ch.procCanvas || ch.procCanvas.ver !== ch.proc) {
    const c = document.createElement('canvas');
    c.width = w; c.height = h;
    c.getContext('2d').putImageData(ch.proc.rgba, 0, 0);
    c.ver = ch.proc;
    ch.procCanvas = c;
  }
  const base = screenBase();
  ctx.setTransform(...base);
  ctx.imageSmoothingEnabled = view.scale < 2;
  ctx.drawImage(ch.procCanvas, 0, 0);
  if (ui.showParts && ch.labels) {
    if (!ch.overlay) ch.overlay = overlayCanvas(ch.proc, ch.labels);
    ctx.drawImage(ch.overlay, 0, 0);
  }
  ctx.imageSmoothingEnabled = true;
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  drawRig(ch, (j) => toScreen(j.x, j.y), true);
  if (ui.tool === 'brush' && pointerPos) {
    ctx.strokeStyle = '#fff';
    ctx.lineWidth = 1.5 * dpr;
    ctx.beginPath();
    ctx.arc(pointerPos.x * dpr, pointerPos.y * dpr, ui.brushSize * view.scale * dpr, 0, Math.PI * 2);
    ctx.stroke();
    ctx.strokeStyle = '#000';
    ctx.lineWidth = 1 * dpr;
    ctx.stroke();
  }
}

function drawRig(ch, pos, setup) {
  const sel = ui.selJoint;
  const r = rootOf(ch);
  ctx.lineCap = 'round';
  for (const j of ch.joints) {
    if (j.parent == null) continue;
    const p = byId(ch, j.parent);
    if (!p) continue;
    const a = pos(p), b = pos(j);
    ctx.strokeStyle = 'rgba(0,0,0,.55)';
    ctx.lineWidth = 6 * dpr;
    ctx.beginPath(); ctx.moveTo(a.x * dpr, a.y * dpr); ctx.lineTo(b.x * dpr, b.y * dpr); ctx.stroke();
    ctx.strokeStyle = setup ? partColor(j.id) : 'rgba(255,255,255,.9)';
    ctx.lineWidth = 3 * dpr;
    ctx.stroke();
  }
  const R = (pointerType === 'touch' ? 9 : 7) * dpr;
  for (const j of ch.joints) {
    const p = pos(j);
    ctx.beginPath();
    if (j === r) ctx.rect(p.x * dpr - R, p.y * dpr - R, R * 2, R * 2);
    else ctx.arc(p.x * dpr, p.y * dpr, R, 0, Math.PI * 2);
    ctx.fillStyle = j.id === sel ? '#ff9a2e' : j === r ? '#3d8bff' : '#fff';
    ctx.fill();
    ctx.lineWidth = 2 * dpr;
    ctx.strokeStyle = '#111';
    ctx.stroke();
  }
  const sj = byId(ch, sel);
  if (sj) {
    const p = pos(sj);
    ctx.font = `${12 * dpr}px system-ui, sans-serif`;
    const t = sj.name;
    const tw = ctx.measureText(t).width;
    ctx.fillStyle = 'rgba(20,20,20,.85)';
    ctx.fillRect(p.x * dpr + 12 * dpr, p.y * dpr - 22 * dpr, tw + 10 * dpr, 18 * dpr);
    ctx.fillStyle = '#fff';
    ctx.fillText(t, p.x * dpr + 17 * dpr, p.y * dpr - 9 * dpr);
  }
}

function rotateHandlePos(ch, pose) {
  const W = worldJoints(ch, pose);
  let minY = Infinity;
  for (const p of W.values()) minY = Math.min(minY, p.y);
  const r = rootOf(ch);
  const rw = W.get(r.id);
  const s = toScreen(rw.x, minY);
  return { x: s.x, y: s.y - 36, cx: toScreen(rw.x, rw.y).x, cy: toScreen(rw.x, rw.y).y };
}

function renderAnim() {
  const W = project.width, H = project.height;
  const a = toScreen(0, 0), b = toScreen(W, H);
  if (project.background === 'transparent') checker(a.x * dpr, a.y * dpr, (b.x - a.x) * dpr, (b.y - a.y) * dpr);
  else { ctx.fillStyle = project.background; ctx.fillRect(a.x * dpr, a.y * dpr, (b.x - a.x) * dpr, (b.y - a.y) * dpr); }
  const ch = sel();
  const f = Math.round(ui.frame);
  if (ch && ui.onion && !ui.playing && ch.keys.length) {
    const prev = [...ch.keys].reverse().find((k) => k.f < f);
    const next = ch.keys.find((k) => k.f > f);
    if (prev) drawGhost(ch, prev.pose, '#ff3b5c');
    if (next) drawGhost(ch, next.pose, '#2f8cff');
  }
  const base = screenBase();
  for (const c of project.characters) {
    if (!c.visible) continue;
    drawCharacter(ctx, c, poseAt(c, ui.frame), base);
  }
  // 舞台の外を暗く
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.fillStyle = 'rgba(40,40,40,.55)';
  ctx.beginPath();
  ctx.rect(0, 0, canvas.width, canvas.height);
  ctx.rect(a.x * dpr, a.y * dpr, (b.x - a.x) * dpr, (b.y - a.y) * dpr);
  ctx.fill('evenodd');
  ctx.strokeStyle = 'rgba(0,0,0,.6)';
  ctx.lineWidth = 1;
  ctx.strokeRect(a.x * dpr, a.y * dpr, (b.x - a.x) * dpr, (b.y - a.y) * dpr);
  if (ch && ch.visible && !ui.playing) {
    const pose = poseAt(ch, ui.frame);
    const Wj = worldJoints(ch, pose);
    drawRig(ch, (j) => { const p = Wj.get(j.id); return toScreen(p.x, p.y); }, false);
    const hp = rotateHandlePos(ch, pose);
    ctx.strokeStyle = 'rgba(255,255,255,.7)';
    ctx.lineWidth = 1.5 * dpr;
    ctx.setLineDash([4 * dpr, 4 * dpr]);
    ctx.beginPath(); ctx.moveTo(hp.cx * dpr, hp.cy * dpr); ctx.lineTo(hp.x * dpr, hp.y * dpr); ctx.stroke();
    ctx.setLineDash([]);
    ctx.beginPath(); ctx.arc(hp.x * dpr, hp.y * dpr, 9 * dpr, 0, Math.PI * 2);
    ctx.fillStyle = '#3d8bff'; ctx.fill(); ctx.strokeStyle = '#fff'; ctx.stroke();
    ctx.fillStyle = '#fff';
    ctx.font = `bold ${11 * dpr}px system-ui`;
    ctx.textAlign = 'center';
    ctx.fillText('↻', hp.x * dpr, hp.y * dpr + 4 * dpr);
    ctx.textAlign = 'left';
    if (keyAt(ch, f)) {
      ctx.fillStyle = '#ffcc33';
      ctx.font = `${12 * dpr}px system-ui`;
      ctx.fillText('◆ キーフレーム', 10 * dpr, 20 * dpr);
    }
  }
}

// ---------- 操作 ----------
let pointerPos = null;
let pointerType = 'mouse';
function hitJoint(ch, sx, sy, pos) {
  const R = pointerType === 'touch' ? 22 : 14;
  let best = null, bd = R;
  for (const j of ch.joints) {
    const p = pos(j);
    const d = Math.hypot(p.x - sx, p.y - sy);
    if (d <= bd) { bd = d; best = j; }
  }
  return best;
}
function hitCharacter(px, py) {
  for (let ci = project.characters.length - 1; ci >= 0; ci--) {
    const ch = project.characters[ci];
    if (!ch.visible || !ch.sprites) continue;
    const M = worldMatrices(ch, poseAt(ch, ui.frame));
    const order = zOrderOf(ch);
    for (let k = order.length - 1; k >= 0; k--) {
      const sp = ch.sprites.get(order[k]);
      if (!sp) continue;
      const q = apply(inv(M.get(order[k])), px, py);
      const x = Math.floor(q.x - sp.ox), y = Math.floor(q.y - sp.oy);
      if (x < 0 || y < 0 || x >= sp.w || y >= sp.h) continue;
      if (sp.data[(y * sp.w + x) * 4 + 3] > 60) return ch;
    }
  }
  return null;
}

function poseJointDrag(ch, key, joint, target) {
  const pose = key.pose;
  const sgn = pose.flip ? -1 : 1;
  const W = worldJoints(ch, pose);
  const p = byId(ch, joint.parent);
  const g = p && p.parent != null ? byId(ch, p.parent) : null;
  const useIK = ui.ik && g && !childrenOf(ch, joint.id).length && childrenOf(ch, p.id).length === 1;
  if (!useIK) {
    const pw = W.get(p.id), jw = W.get(joint.id);
    const d = wrap180(angleOf(target.x - pw.x, target.y - pw.y) - angleOf(jw.x - pw.x, jw.y - pw.y));
    pose.a[joint.id] = (pose.a[joint.id] || 0) + d * sgn;
    return;
  }
  // 2 本の骨の IK (肩・ひじ・手 / 骨盤・ひざ・足)
  const G = W.get(g.id), P = W.get(p.id), J = W.get(joint.id);
  const L1 = Math.hypot(P.x - G.x, P.y - G.y), L2 = Math.hypot(J.x - P.x, J.y - P.y);
  if (L1 < 1e-6 || L2 < 1e-6) return;
  let dx = target.x - G.x, dy = target.y - G.y;
  let d = Math.hypot(dx, dy) || 1e-6;
  const dc = clamp(d, Math.abs(L1 - L2) + 1e-3, L1 + L2 - 1e-3);
  const th = angleOf(dx, dy);
  const A = (Math.acos(clamp((L1 * L1 + dc * dc - L2 * L2) / (2 * L1 * dc), -1, 1)) * 180) / Math.PI;
  const cross = (P.x - G.x) * (J.y - P.y) - (P.y - G.y) * (J.x - P.x);
  const up = cross < 0 ? th + A : th - A;
  const cur1 = angleOf(P.x - G.x, P.y - G.y);
  pose.a[p.id] = (pose.a[p.id] || 0) + wrap180(up - cur1) * sgn;
  const W2 = worldJoints(ch, pose);
  const P2 = W2.get(p.id), J2 = W2.get(joint.id);
  const tx = G.x + (dx / d) * dc, ty = G.y + (dy / d) * dc;
  const cur2 = angleOf(J2.x - P2.x, J2.y - P2.y);
  pose.a[joint.id] = (pose.a[joint.id] || 0) + wrap180(angleOf(tx - P2.x, ty - P2.y) - cur2) * sgn;
}

function paintAt(ch, cx, cy) {
  const { w, h, alpha } = ch.proc;
  const r = ui.brushSize;
  const val = ui.brush === 'erase' ? -2 : ui.brush === 'auto' ? -1 : ui.selJoint;
  const x0 = Math.max(0, Math.floor(cx - r)), x1 = Math.min(w - 1, Math.ceil(cx + r));
  const y0 = Math.max(0, Math.floor(cy - r)), y1 = Math.min(h - 1, Math.ceil(cy + r));
  for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) {
    if ((x - cx) ** 2 + (y - cy) ** 2 > r * r) continue;
    const i = y * w + x;
    if (!alpha[i]) continue;
    ch.overrides[i] = val;
    if (val !== -1) ch.labels[i] = val;
  }
  ch.overlay = null;
}

function initPointer() {
  const pts = new Map();
  let drag = null;
  let pinch = null;
  const local = (e) => { const r = canvas.getBoundingClientRect(); return { x: e.clientX - r.left, y: e.clientY - r.top }; };
  canvas.addEventListener('pointerdown', (e) => {
    canvas.setPointerCapture(e.pointerId);
    pointerType = e.pointerType;
    const p = local(e);
    pts.set(e.pointerId, p);
    if (pts.size === 2) {
      if (drag && drag.cancel) drag.cancel();
      drag = null;
      const [a, b] = [...pts.values()];
      pinch = { d: Math.hypot(a.x - b.x, a.y - b.y), mx: (a.x + b.x) / 2, my: (a.y + b.y) / 2 };
      return;
    }
    if (pts.size > 2) return;
    e.preventDefault();
    if (e.button === 1 || e.button === 2) { drag = { kind: 'pan', last: p }; return; }
    drag = startDrag(p, e);
  });
  canvas.addEventListener('pointermove', (e) => {
    const p = local(e);
    pointerPos = p;
    if (pts.has(e.pointerId)) pts.set(e.pointerId, p);
    if (pinch && pts.size >= 2) {
      const [a, b] = [...pts.values()];
      const d = Math.hypot(a.x - b.x, a.y - b.y), mx = (a.x + b.x) / 2, my = (a.y + b.y) / 2;
      view.ox += mx - pinch.mx; view.oy += my - pinch.my;
      if (pinch.d > 0) zoomAt(d / pinch.d, mx, my);
      pinch = { d, mx, my };
      requestRender();
      return;
    }
    if (!drag) { if (ui.mode === 'setup' && ui.tool === 'brush') requestRender(); return; }
    if (!drag.moved && Math.hypot(p.x - drag.start.x, p.y - drag.start.y) < (e.pointerType === 'touch' ? 5 : 2)) return;
    drag.moved = true;
    if (drag.kind === 'pan') { view.ox += p.x - drag.last.x; view.oy += p.y - drag.last.y; drag.last = p; requestRender(); return; }
    if (drag.move) drag.move(p, e);
    requestRender();
  });
  const end = (e) => {
    pts.delete(e.pointerId);
    if (pinch) { if (pts.size < 2) pinch = null; return; }
    if (!drag) return;
    const d = drag;
    drag = null;
    if (d.end) d.end(d.moved);
    requestRender();
  };
  canvas.addEventListener('pointerup', end);
  canvas.addEventListener('pointercancel', end);
  canvas.addEventListener('pointerleave', () => { pointerPos = null; requestRender(); });
  canvas.addEventListener('contextmenu', (e) => e.preventDefault());
  canvas.addEventListener('wheel', (e) => {
    e.preventDefault();
    const p = local(e);
    if (e.ctrlKey || e.metaKey || e.altKey) zoomAt(Math.exp(-e.deltaY * 0.0025), p.x, p.y);
    else { view.ox -= e.deltaX; view.oy -= e.deltaY; requestRender(); }
  }, { passive: false });
}

function startDrag(p, e) {
  const base = { start: p, last: p, moved: false };
  const ch = sel();
  if (ui.mode === 'setup') {
    if (!ch) return { ...base, kind: 'pan' };
    const c = toContent(p.x, p.y);
    if (ui.tool === 'brush') {
      if (ui.brush === 'part' && (!byId(ch, ui.selJoint) || byId(ch, ui.selJoint).parent == null)) {
        emit('notice', '塗るパーツ (関節) を先に選んでください');
        return { ...base, kind: 'pan' };
      }
      const N = ch.proc.w * ch.proc.h;
      const prevOv = ch.overrides;
      ch.overrides = prevOv ? prevOv.slice() : new Int16Array(N).fill(-1);
      ch.labels = ch.labels.slice();
      paintAt(ch, c.x, c.y);
      return {
        ...base, kind: 'brush',
        move(q) { const cc = toContent(q.x, q.y); paintAt(ch, cc.x, cc.y); },
        end() { resegment(ch); commit('塗り分け'); },
        cancel() { ch.overrides = prevOv; resegment(ch); },
      };
    }
    if (ui.tool === 'add') {
      const parent = byId(ch, ui.selJoint) || rootOf(ch);
      const j = { id: ch.nextId++, name: `関節 ${ch.nextId - 1}`, parent: parent ? parent.id : null, x: c.x, y: c.y };
      ch.joints.push(j);
      if (j.parent != null) ch.zOrder.push(j.id);
      ui.selJoint = j.id;
      resegment(ch);
      commit('関節を追加');
      emit('select');
      return { ...base, kind: 'none' };
    }
    const j = hitJoint(ch, p.x, p.y, (jj) => toScreen(jj.x, jj.y));
    if (j) {
      ui.selJoint = j.id;
      emit('select');
      const ox = j.x, oy = j.y;
      return {
        ...base, kind: 'joint',
        move(q) { const cc = toContent(q.x, q.y); j.x = cc.x; j.y = cc.y; },
        end(moved) { if (moved) { resegment(ch); commit('関節を移動'); } },
        cancel() { j.x = ox; j.y = oy; },
      };
    }
    if (ui.selJoint != null) { ui.selJoint = null; emit('select'); }
    return { ...base, kind: 'pan' };
  }
  // アニメーション
  const c = toContent(p.x, p.y);
  if (ui.playing) { emit('stop'); }
  if (ch && ch.visible) {
    const f = Math.round(ui.frame);
    const pose = poseAt(ch, f);
    const hp = rotateHandlePos(ch, pose);
    const W = worldJoints(ch, pose);
    const root = rootOf(ch);
    const rotHit = Math.hypot(hp.x - p.x, hp.y - p.y) < (pointerType === 'touch' ? 20 : 13);
    const j = rotHit ? null : hitJoint(ch, p.x, p.y, (jj) => { const w = W.get(jj.id); return toScreen(w.x, w.y); });
    if (rotHit || j) {
      if (j) { ui.selJoint = j.id; emit('select'); }
      let key = null;
      const getKey = () => { if (!key) { key = editableKey(ch, f); ui.selKey = f; } return key; };
      if (rotHit) {
        const rw = W.get(root.id);
        let lastA = angleOf(c.x - rw.x, c.y - rw.y);
        return {
          ...base, kind: 'rotate',
          move(q) { const cc = toContent(q.x, q.y); const a = angleOf(cc.x - rw.x, cc.y - rw.y); getKey().pose.rot += wrap180(a - lastA); lastA = a; emit('pose'); },
          end(moved) { if (moved) commit('回転'); },
        };
      }
      if (j === root) {
        const start = { x: pose.x, y: pose.y };
        return {
          ...base, kind: 'move',
          move(q) { const cc = toContent(q.x, q.y); const k = getKey(); k.pose.x = start.x + cc.x - c.x; k.pose.y = start.y + cc.y - c.y; emit('pose'); },
          end(moved) { if (moved) commit('移動'); },
        };
      }
      return {
        ...base, kind: 'pose',
        move(q) { const cc = toContent(q.x, q.y); poseJointDrag(ch, getKey(), j, cc); emit('pose'); },
        end(moved) { if (moved) commit('ポーズ'); },
      };
    }
  }
  const hit = hitCharacter(c.x, c.y);
  if (hit) {
    if (ui.selected !== hit.id) { ui.selected = hit.id; ui.selJoint = null; emit('select'); }
    const f = Math.round(ui.frame);
    const pose = poseAt(hit, f);
    const start = { x: pose.x, y: pose.y };
    let key = null;
    return {
      ...base, kind: 'move',
      move(q) { const cc = toContent(q.x, q.y); if (!key) { key = editableKey(hit, f); ui.selKey = f; } key.pose.x = start.x + cc.x - c.x; key.pose.y = start.y + cc.y - c.y; emit('pose'); },
      end(moved) { if (moved) commit('移動'); },
    };
  }
  return { ...base, kind: 'pan' };
}

export function fitView() { refit(true); requestRender(); }
export function viewInfo() { return { ...view }; }

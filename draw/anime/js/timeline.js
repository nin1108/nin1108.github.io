// 画面下のタイムライン: 再生・コマ送り・キーフレーム。
import { project, ui, sel, on, emit, commit, frames, keyAt, editableKey, sortKeys, clonePose, poseAt } from './model.js';
import { h, $, toast, clamp } from './util.js';
import { requestRender } from './view.js';

let canvas, ctx, dpr = 1;
let raf = 0;
let poseClip = null;

export function setFrame(f) {
  ui.frame = clamp(f, 0, frames() - 1);
  emit('frame');
}
export function play() {
  if (ui.playing) return stop();
  if (!project.characters.length) return;
  ui.playing = true;
  if (Math.round(ui.frame) >= frames() - 1) ui.frame = 0;
  let last = performance.now();
  const step = (now) => {
    if (!ui.playing) return;
    ui.frame += ((now - last) / 1000) * project.fps;
    last = now;
    if (ui.frame >= frames() - 1) {
      if (ui.loop) ui.frame = ui.frame % Math.max(1, frames() - 1);
      else { ui.frame = frames() - 1; stop(); }
    }
    emit('frame');
    raf = requestAnimationFrame(step);
  };
  raf = requestAnimationFrame(step);
  emit('play');
}
export function stop() {
  ui.playing = false;
  cancelAnimationFrame(raf);
  ui.frame = Math.round(ui.frame);
  emit('play');
  emit('frame');
}
export function jumpKey(dir) {
  const ch = sel();
  if (!ch || !ch.keys.length) return;
  const f = Math.round(ui.frame);
  const k = dir > 0 ? ch.keys.find((x) => x.f > f) : [...ch.keys].reverse().find((x) => x.f < f);
  if (k) { ui.selKey = k.f; setFrame(k.f); }
}
export function addKey() {
  const ch = sel();
  if (!ch) return;
  const f = Math.round(ui.frame);
  editableKey(ch, f);
  ui.selKey = f;
  commit('キーフレームを追加');
}
export function deleteKey() {
  const ch = sel();
  if (!ch) return;
  const f = ui.selKey != null && keyAt(ch, ui.selKey) ? ui.selKey : Math.round(ui.frame);
  const k = keyAt(ch, f);
  if (!k) return toast('このフレームにキーフレームはありません');
  if (ch.keys.length === 1) ch.basePose = clonePose(k.pose);
  ch.keys = ch.keys.filter((x) => x !== k);
  ui.selKey = null;
  commit('キーフレームを削除');
}
export function copyPose() {
  const ch = sel();
  if (!ch) return;
  poseClip = clonePose(poseAt(ch, Math.round(ui.frame)));
  toast('ポーズをコピーしました');
}
export function pastePose() {
  const ch = sel();
  if (!ch || !poseClip) return toast('コピーしたポーズがありません');
  const k = editableKey(ch, Math.round(ui.frame));
  const keepPos = { x: k.pose.x, y: k.pose.y };
  k.pose = clonePose(poseClip);
  Object.assign(k.pose, keepPos);
  ui.selKey = k.f;
  commit('ポーズを貼り付け');
}
/** 左右の手足のポーズを入れ替える (歩き・走りの後半を作るときに便利) */
export function mirrorPose() {
  const ch = sel();
  if (!ch) return;
  const k = editableKey(ch, Math.round(ui.frame));
  const a = k.pose.a;
  const J = new Map(ch.joints.map((j) => [j.id, j]));
  const restDir = (j) => { const p = J.get(j.parent); return p ? Math.atan2(j.y - p.y, j.x - p.x) * 180 / Math.PI : 0; };
  const parentDir = (j) => { const p = J.get(j.parent); return p && p.parent != null ? restDir(p) : 0; };
  const local = (j) => restDir(j) - parentDir(j) + (a[j.id] || 0);
  const twinOf = (j) => {
    const m = j.name.match(/^(左|右)(.*)$/);
    if (!m) return null;
    return ch.joints.find((x) => x.name === (m[1] === '左' ? '右' : '左') + m[2]) || null;
  };
  const out = { ...a };
  let swapped = 0;
  for (const j of ch.joints) {
    const t = twinOf(j);
    if (!t || j.parent == null) continue;
    out[j.id] = local(t) - restDir(j) + parentDir(j);
    swapped++;
  }
  if (!swapped) return toast('「左〜」「右〜」という名前の関節がありません');
  k.pose.a = out;
  ui.selKey = k.f;
  commit('左右の手足を入れ替え');
}

function fx(f) { const W = canvas.width / dpr; return 16 + (f / Math.max(1, frames() - 1)) * (W - 32); }
function xf(x) { const W = canvas.width / dpr; return ((x - 16) / (W - 32)) * Math.max(1, frames() - 1); }

function render() {
  if (!canvas) return;
  const W = canvas.width, H = canvas.height;
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.fillStyle = '#262626';
  ctx.fillRect(0, 0, W, H);
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  const w = W / dpr, hh = H / dpr;
  const n = frames();
  const fps = project.fps;
  // 目盛り
  const pxPerFrame = (w - 32) / Math.max(1, n - 1);
  ctx.font = '10px system-ui, sans-serif';
  for (let f = 0; f < n; f++) {
    const isSec = f % fps === 0;
    if (!isSec && pxPerFrame < 4) continue;
    const x = Math.round(fx(f)) + 0.5;
    ctx.strokeStyle = isSec ? '#777' : '#444';
    ctx.beginPath(); ctx.moveTo(x, isSec ? 2 : 10); ctx.lineTo(x, isSec ? 18 : 16); ctx.stroke();
    if (isSec) { ctx.fillStyle = '#aaa'; ctx.fillText(`${f / fps}s`, x + 3, 11); }
  }
  ctx.strokeStyle = '#3a3a3a';
  ctx.beginPath(); ctx.moveTo(16, hh / 2 + 8); ctx.lineTo(w - 16, hh / 2 + 8); ctx.stroke();
  const ch = sel();
  // ほかのキャラクターのキー
  for (const c of project.characters) {
    if (c === ch) continue;
    ctx.fillStyle = '#666';
    for (const k of c.keys) ctx.fillRect(fx(k.f) - 1.5, hh / 2 + 18, 3, 3);
  }
  if (ch) {
    for (const k of ch.keys) {
      const x = fx(k.f), y = hh / 2 + 8;
      ctx.beginPath();
      ctx.moveTo(x, y - 7); ctx.lineTo(x + 7, y); ctx.lineTo(x, y + 7); ctx.lineTo(x - 7, y); ctx.closePath();
      ctx.fillStyle = k.f === ui.selKey ? '#ff9a2e' : '#ffcc33';
      ctx.fill();
      ctx.strokeStyle = '#111';
      ctx.stroke();
    }
  }
  const px = fx(ui.frame);
  ctx.strokeStyle = '#3d8bff';
  ctx.lineWidth = 2;
  ctx.beginPath(); ctx.moveTo(px, 0); ctx.lineTo(px, hh); ctx.stroke();
  ctx.lineWidth = 1;
  ctx.fillStyle = '#3d8bff';
  ctx.beginPath(); ctx.moveTo(px - 6, 0); ctx.lineTo(px + 6, 0); ctx.lineTo(px, 8); ctx.fill();
  updateLabels();
}
function updateLabels() {
  const f = Math.round(ui.frame);
  const t = $('#tl-time');
  if (t) t.textContent = `${(f / project.fps).toFixed(2)}s  (${f + 1}/${frames()})`;
  const pb = $('#tl-play');
  if (pb) { pb.textContent = ui.playing ? '❚❚' : '▶'; pb.title = ui.playing ? '一時停止 (Space)' : '再生 (Space)'; }
  const ch = sel();
  const k = ch ? keyAt(ch, ui.selKey != null ? ui.selKey : f) : null;
  const es = $('#tl-ease');
  if (es) { es.disabled = !k; es.value = k ? k.ease : 'ease'; }
  for (const [id, v] of [['#tl-loop', ui.loop], ['#tl-onion', ui.onion], ['#tl-ik', ui.ik]]) { const b = $(id); if (b) b.classList.toggle('on', v); }
}

export function initTimeline(el) {
  const bar = h('div', { class: 'tl-controls' },
    h('button', { class: 'tbtn', id: 'tl-start', title: '最初へ (Home)', onclick: () => setFrame(0) }, '⏮'),
    h('button', { class: 'tbtn', title: '前のキーへ (,)', onclick: () => jumpKey(-1) }, '◀◆'),
    h('button', { class: 'tbtn play', id: 'tl-play', onclick: play }, '▶'),
    h('button', { class: 'tbtn', title: '次のキーへ (.)', onclick: () => jumpKey(1) }, '◆▶'),
    h('span', { id: 'tl-time', class: 'tl-time' }),
    h('span', { class: 'tl-sep' }),
    h('button', { class: 'tbtn', title: 'キーフレームを追加 (K)', onclick: addKey }, '＋◆'),
    h('button', { class: 'tbtn', title: 'キーフレームを削除 (Delete)', onclick: deleteKey }, '−◆'),
    h('select', { id: 'tl-ease', title: 'このキーから次のキーまでの動き方', onchange: (e) => {
      const ch = sel();
      const k = ch && keyAt(ch, ui.selKey != null ? ui.selKey : Math.round(ui.frame));
      if (k) { k.ease = e.target.value; commit('動き方'); }
    } }, ...[['ease', 'なめらか'], ['linear', '一定'], ['in', 'だんだん速く'], ['out', 'だんだん遅く'], ['step', '止める (パッ)']].map(([v, l]) => h('option', { value: v }, l))),
    h('span', { class: 'tl-sep' }),
    h('button', { class: 'tbtn', title: 'ポーズをコピー', onclick: copyPose }, 'コピー'),
    h('button', { class: 'tbtn', title: 'ポーズを貼り付け', onclick: pastePose }, '貼付'),
    h('button', { class: 'tbtn', title: '左右の手足のポーズを入れ替え (歩き・走りの後半づくりに)', onclick: mirrorPose }, '左右入替'),
    h('span', { class: 'tl-sep' }),
    h('button', { class: 'tbtn toggle', id: 'tl-loop', title: 'ループ再生', onclick: () => { ui.loop = !ui.loop; updateLabels(); } }, 'ループ'),
    h('button', { class: 'tbtn toggle', id: 'tl-onion', title: '前後のキーを薄く表示 (オニオンスキン)', onclick: () => { ui.onion = !ui.onion; updateLabels(); requestRender(); } }, '前後'),
    h('button', { class: 'tbtn toggle', id: 'tl-ik', title: '手足の先をドラッグしたとき、ひじ・ひざも一緒に曲げる (IK)', onclick: () => { ui.ik = !ui.ik; updateLabels(); } }, 'IK'),
  );
  const wrap = h('div', { class: 'tl-track' });
  canvas = h('canvas');
  wrap.append(canvas);
  el.append(bar, wrap);
  ctx = canvas.getContext('2d');
  new ResizeObserver(() => {
    const r = wrap.getBoundingClientRect();
    dpr = window.devicePixelRatio || 1;
    canvas.width = Math.max(1, Math.round(r.width * dpr));
    canvas.height = Math.max(1, Math.round(r.height * dpr));
    canvas.style.width = r.width + 'px';
    canvas.style.height = r.height + 'px';
    render();
  }).observe(wrap);
  let drag = null;
  canvas.addEventListener('pointerdown', (e) => {
    canvas.setPointerCapture(e.pointerId);
    if (ui.playing) stop();
    const r = canvas.getBoundingClientRect();
    const x = e.clientX - r.left;
    const ch = sel();
    const k = ch && ch.keys.find((kk) => Math.abs(fx(kk.f) - x) < (e.pointerType === 'touch' ? 12 : 8));
    if (k) {
      ui.selKey = k.f;
      setFrame(k.f);
      drag = { key: k, ch, from: k.f, moved: false };
    } else {
      ui.selKey = null;
      setFrame(Math.round(xf(x)));
      drag = { scrub: true };
    }
  });
  canvas.addEventListener('pointermove', (e) => {
    if (!drag) return;
    const r = canvas.getBoundingClientRect();
    const f = clamp(Math.round(xf(e.clientX - r.left)), 0, frames() - 1);
    if (drag.scrub) { setFrame(f); return; }
    if (f !== drag.key.f && !keyAt(drag.ch, f)) {
      drag.key.f = f;
      drag.moved = true;
      sortKeys(drag.ch);
      ui.selKey = f;
      setFrame(f);
    }
  });
  const end = () => {
    if (drag && drag.moved) commit('キーフレームを移動');
    drag = null;
  };
  canvas.addEventListener('pointerup', end);
  canvas.addEventListener('pointercancel', end);
  on('frame', render);
  on('change', render);
  on('select', render);
  on('play', updateLabels);
  render();
}

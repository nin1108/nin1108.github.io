// プロジェクト・キャラクター・ポーズ・キーフレーム・履歴・保存。
import { mul, T, R, S, rotAbout, apply, lerp, kvSet, kvGet, loadImage } from './util.js';
import { processSource, segment, buildSprites, importImage, autoRig, templateRig } from './imageproc.js';

const listeners = new Map();
export function on(evt, fn) { if (!listeners.has(evt)) listeners.set(evt, new Set()); listeners.get(evt).add(fn); }
export function emit(evt, arg) { const s = listeners.get(evt); if (s) for (const fn of [...s]) fn(arg); }

export const project = {
  name: 'ピクトアニメ', width: 1920, height: 1080, fps: 30, duration: 4, background: '#ffffff',
  characters: [],
};
export const ui = {
  mode: 'setup', selected: null, frame: 0, playing: false, loop: true, onion: true, ik: true,
  selJoint: null, selKey: null, tool: 'move', brush: 'part', brushSize: 18, showParts: true,
};

export const frames = () => Math.max(1, Math.round(project.duration * project.fps));
export const sel = () => project.characters.find((c) => c.id === ui.selected) || null;
export function byId(ch, id) { return ch.joints.find((j) => j.id === id) || null; }
export function rootOf(ch) { return ch.joints.find((j) => j.parent == null) || null; }
export function childrenOf(ch, id) { return ch.joints.filter((j) => j.parent === id); }

let charSeq = 1;

// ---------- キャラクター ----------
export async function createCharacter(source, { name, rig = 'auto' } = {}) {
  const img = source instanceof HTMLCanvasElement ? source : await loadImage(source);
  const src = importImage(img);
  const ch = {
    id: `c${Date.now().toString(36)}${charSeq++}`,
    name: name || `キャラクター ${project.characters.length + 1}`,
    visible: true, threshold: 60, bgMode: 'auto', roundJoints: true,
    src, srcURL: src.toDataURL('image/png'),
    joints: [], nextId: 1, zOrder: [], overrides: null, keys: [], basePose: null,
  };
  prepare(ch);
  applyRig(ch, rig);
  ch.basePose = defaultPose(ch);
  return ch;
}
export function applyRig(ch, kind) {
  let r = null;
  if (kind === 'auto') r = autoRig(ch.proc);
  const used = r ? 'auto' : 'template';
  if (!r) r = templateRig(ch.proc);
  ch.joints = r.joints;
  ch.zOrder = r.zOrder;
  ch.nextId = r.nextId;
  ch.overrides = null;
  for (const k of ch.keys) k.pose.a = {};
  resegment(ch);
  return used;
}
export function prepare(ch) {
  ch.proc = processSource(ch.src, ch.threshold, ch.bgMode);
  resegment(ch);
}
export function resegment(ch) {
  if (!ch.proc) return;
  ch.labels = segment(ch.proc, ch.joints, ch.overrides);
  ch.sprites = buildSprites(ch.proc, ch.joints, ch.labels, ch.roundJoints);
  ch.overlay = null;
  ch.version = (ch.version || 0) + 1;
}

export function defaultPose(ch) {
  const r = rootOf(ch);
  const w = ch.src.width, h = ch.src.height;
  const s = Math.min((project.height * 0.78) / h, (project.width * 0.6) / w);
  return {
    x: project.width / 2 + ((r ? r.x : w / 2) - w / 2) * s,
    y: project.height / 2 + ((r ? r.y : h / 2) - h / 2) * s,
    rot: 0, scale: s, flip: false, a: {},
  };
}
export function clonePose(p) { return { x: p.x, y: p.y, rot: p.rot, scale: p.scale, flip: !!p.flip, a: { ...p.a } }; }

// ---------- ポーズの補間 ----------
function ease(kind, t) {
  if (kind === 'linear') return t;
  if (kind === 'step') return 0;
  if (kind === 'in') return t * t * t;
  if (kind === 'out') return 1 - (1 - t) ** 3;
  return t < 0.5 ? 4 * t * t * t : 1 - (-2 * t + 2) ** 3 / 2;
}
export function sortKeys(ch) { ch.keys.sort((a, b) => a.f - b.f); }
export function poseAt(ch, f) {
  const ks = ch.keys;
  if (!ks.length) return ch.basePose;
  if (f <= ks[0].f) return ks[0].pose;
  if (f >= ks[ks.length - 1].f) return ks[ks.length - 1].pose;
  let i = 0;
  while (i < ks.length - 1 && ks[i + 1].f <= f) i++;
  const k0 = ks[i], k1 = ks[i + 1];
  if (k0.f === f) return k0.pose;
  const t = ease(k0.ease, (f - k0.f) / (k1.f - k0.f));
  const a = {};
  const ids = new Set([...Object.keys(k0.pose.a), ...Object.keys(k1.pose.a)]);
  for (const id of ids) a[id] = lerp(k0.pose.a[id] || 0, k1.pose.a[id] || 0, t);
  return {
    x: lerp(k0.pose.x, k1.pose.x, t), y: lerp(k0.pose.y, k1.pose.y, t),
    rot: lerp(k0.pose.rot, k1.pose.rot, t), scale: lerp(k0.pose.scale, k1.pose.scale, t),
    flip: t < 1 ? k0.pose.flip : k1.pose.flip, a,
  };
}
export function keyAt(ch, f) { return ch.keys.find((k) => k.f === f) || null; }
/** 現在のフレームのポーズを編集するためのキー (なければ作る) */
export function editableKey(ch, f) {
  let k = keyAt(ch, f);
  if (!k) {
    k = { f, pose: clonePose(poseAt(ch, f)), ease: 'ease' };
    ch.keys.push(k);
    sortKeys(ch);
  }
  return k;
}

// ---------- 関節の位置計算 ----------
/** 各関節の行列 (元画像の座標 → 舞台の座標) */
export function worldMatrices(ch, pose) {
  const M = new Map();
  const byIdMap = new Map(ch.joints.map((j) => [j.id, j]));
  const s = pose.scale;
  const root = rootOf(ch);
  const base = mul(T(pose.x, pose.y), mul(R(pose.rot), mul(S(pose.flip ? -s : s, s), T(-(root ? root.x : 0), -(root ? root.y : 0)))));
  const get = (j, depth = 0) => {
    if (M.has(j.id)) return M.get(j.id);
    const p = j.parent != null ? byIdMap.get(j.parent) : null;
    const m = !p || depth > 64 ? base : mul(get(p, depth + 1), rotAbout(pose.a[j.id] || 0, p.x, p.y));
    M.set(j.id, m);
    return m;
  };
  for (const j of ch.joints) get(j);
  return M;
}
export function worldJoints(ch, pose, M = worldMatrices(ch, pose)) {
  const out = new Map();
  for (const j of ch.joints) out.set(j.id, apply(M.get(j.id), j.x, j.y));
  return out;
}

// ---------- 履歴 ----------
const hist = { stack: [], idx: -1 };
const META_KEYS = ['id', 'name', 'visible', 'threshold', 'bgMode', 'roundJoints', 'joints', 'nextId', 'zOrder', 'keys', 'basePose'];
function snapshot() {
  return {
    meta: JSON.stringify({
      name: project.name, width: project.width, height: project.height, fps: project.fps, duration: project.duration, background: project.background,
      characters: project.characters.map((c) => Object.fromEntries(META_KEYS.map((k) => [k, c[k]]))),
    }),
    refs: new Map(project.characters.map((c) => [c.id, { src: c.src, srcURL: c.srcURL, overrides: c.overrides }])),
    selected: ui.selected,
  };
}
function restoreSnap(sn) {
  const meta = JSON.parse(sn.meta);
  const old = new Map(project.characters.map((c) => [c.id, c]));
  Object.assign(project, { name: meta.name, width: meta.width, height: meta.height, fps: meta.fps, duration: meta.duration, background: meta.background });
  project.characters = meta.characters.map((m) => {
    const ref = sn.refs.get(m.id);
    const prev = old.get(m.id);
    const ch = prev && prev.src === ref.src ? prev : { proc: null };
    const procChanged = !ch.proc || ch.threshold !== m.threshold || ch.bgMode !== m.bgMode;
    const segChanged = procChanged || JSON.stringify(ch.joints) !== JSON.stringify(m.joints) || ch.overrides !== ref.overrides || ch.roundJoints !== m.roundJoints;
    Object.assign(ch, m, { src: ref.src, srcURL: ref.srcURL, overrides: ref.overrides });
    if (procChanged) prepare(ch);
    else if (segChanged) resegment(ch);
    return ch;
  });
  ui.selected = project.characters.some((c) => c.id === sn.selected) ? sn.selected : (project.characters[0] || {}).id || null;
  ui.selJoint = null;
  emit('change');
}
export function commit(label = '') {
  hist.stack.length = hist.idx + 1;
  hist.stack.push({ label, snap: snapshot() });
  if (hist.stack.length > 100) hist.stack.shift();
  hist.idx = hist.stack.length - 1;
  emit('change');
  emit('history');
  scheduleSave();
}
export function resetHistory() { hist.stack = [{ label: '', snap: snapshot() }]; hist.idx = 0; emit('history'); }
export const canUndo = () => hist.idx > 0;
export const canRedo = () => hist.idx < hist.stack.length - 1;
export function undo() { if (!canUndo()) return; hist.idx--; restoreSnap(hist.stack[hist.idx].snap); emit('history'); scheduleSave(); }
export function redo() { if (!canRedo()) return; hist.idx++; restoreSnap(hist.stack[hist.idx].snap); emit('history'); scheduleSave(); }

// ---------- 保存・読み込み ----------
function rle(arr) {
  if (!arr) return null;
  const out = [];
  let v = arr[0], n = 0;
  for (let i = 0; i < arr.length; i++) {
    if (arr[i] === v) n++;
    else { out.push(v, n); v = arr[i]; n = 1; }
  }
  out.push(v, n);
  return out;
}
function unrle(list, len) {
  if (!list) return null;
  const a = new Int16Array(len).fill(-1);
  let p = 0;
  for (let i = 0; i < list.length; i += 2) { a.fill(list[i], p, p + list[i + 1]); p += list[i + 1]; }
  return a;
}
export function serialize() {
  return JSON.stringify({
    format: 'picto-anime', version: 1,
    project: { name: project.name, width: project.width, height: project.height, fps: project.fps, duration: project.duration, background: project.background },
    characters: project.characters.map((c) => ({ ...Object.fromEntries(META_KEYS.map((k) => [k, c[k]])), src: c.srcURL, overrides: rle(c.overrides) })),
  });
}
export async function deserialize(text) {
  const data = JSON.parse(text);
  if (data.format !== 'picto-anime') throw new Error('ピクトアニメのファイルではありません');
  const chars = [];
  for (const m of data.characters) {
    const img = await loadImage(m.src);
    const src = document.createElement('canvas');
    src.width = img.naturalWidth; src.height = img.naturalHeight;
    src.getContext('2d').drawImage(img, 0, 0);
    const ch = { ...m, src, srcURL: m.src, overrides: unrle(m.overrides, src.width * src.height) };
    prepare(ch);
    chars.push(ch);
  }
  Object.assign(project, data.project);
  project.characters = chars;
  ui.selected = chars[0] ? chars[0].id : null;
  ui.frame = 0;
  ui.selJoint = null;
  ui.mode = chars.length ? 'anim' : 'setup';
  resetHistory();
  emit('change');
  emit('mode');
}
let saveTimer = 0;
export function scheduleSave() {
  clearTimeout(saveTimer);
  saveTimer = setTimeout(() => { kvSet('picto-anime', 'autosave', serialize()).catch(() => {}); }, 1500);
}
export async function restoreAutosave() {
  try {
    const t = await kvGet('picto-anime', 'autosave');
    if (!t) return false;
    await deserialize(t);
    return project.characters.length > 0;
  } catch (e) { console.warn(e); return false; }
}

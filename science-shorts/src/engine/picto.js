// ピクトグラム人形エンジン (2D Canvas・決定論的)
//   fig()  : 骨格つきの人型を 1 体描く。関節の画面座標を返すので小道具を持たせられる
//   seq()  : ポーズのキーフレーム。「止める → 一気に動く」を基本に補間する
//   mark() : 「!?」などの漫画記号、burst / dust / splash : 効果
// 角度の約束: 0 = 真下, 90 = 前 (向いている方向), 180 = 真上, 負 = 後ろ
import { clamp, lerp, ease, invLerp, hash, noise1 } from './util.js';

const D = Math.PI / 180;
export const COL = {
  bg: '#F4F5F2', g1: '#CDCFCC', g2: '#E4E6E2', g3: '#B4B7B3', ink: '#1E1E1E', white: '#FFFFFF',
  W: '#1C9E45',   // 西日本
  E: '#2A6BDB',   // 東日本
  C: '#6A7079',   // 大陸
  K: '#1E1E1E',   // 海のプレート
  Z: '#EE5F2A',   // 伊豆
  T: '#EBA21C',   // 丹沢
  sea: '#5DB7E8', seaD: '#2F86BF', red: '#E23B2E', yel: '#FFC928',
};

// ---------------- ポーズ ----------------
// ln: 上体の傾き, hd: 頭の傾き(上体基準), w: 0=横向き 1=正面, aF/aB: 前腕側/奥腕, lF/lB: 前脚/奥脚 [上, 下], rot: 全身回転
const P = (o) => ({ ln: 0, hd: 0, w: 0, aF: [12, 18], aB: [-14, -4], lF: [8, 2], lB: [-9, -9], rot: 0, ...o });
export const POSE = {
  stand: P({}),
  front: P({ w: 1, aF: [16, 10], aB: [-16, -10], lF: [9, 6], lB: [-9, -6] }),
  proud: P({ w: 1, aF: [55, -50], aB: [-55, 50], lF: [16, 12], lB: [-16, -12], ln: 0 }),
  shock: P({ ln: -14, hd: -6, aF: [98, 78], aB: [-62, -40], lF: [42, 58], lB: [-12, -8] }),
  hop: P({ w: .7, ln: -4, aF: [120, 150], aB: [-120, -150], lF: [40, -10], lB: [-40, 10] }),
  panic: P({ w: 1, aF: [128, 222], aB: [-128, -222], lF: [16, 12], lB: [-16, -12] }),
  banzai: P({ w: 1, aF: [150, 166], aB: [-150, -166], lF: [14, 8], lB: [-14, -8] }),
  think: P({ ln: 6, hd: 14, aF: [52, 158], aB: [36, 88], lF: [8, 4], lB: [-10, -10] }),
  point: P({ ln: 4, aF: [96, 96], aB: [-24, -8], lF: [16, 10], lB: [-16, -18] }),
  pointUp: P({ ln: -4, aF: [132, 136], aB: [-24, 10], lF: [12, 8], lB: [-12, -12] }),
  push: P({ ln: 42, hd: -8, aF: [92, 88], aB: [80, 92], lF: [46, 2], lB: [-38, -48] }),
  push2: P({ ln: 46, hd: -4, aF: [92, 88], aB: [80, 92], lF: [18, -30], lB: [-18, -56] }),
  brace: P({ w: 1, aF: [96, 92], aB: [-96, -92], lF: [58, 6], lB: [-58, -6] }),
  crouch: P({ ln: 34, hd: 6, aF: [30, 70], aB: [10, 60], lF: [78, -34], lB: [40, -58] }),
  cower: P({ ln: 52, hd: 22, aF: [104, 196], aB: [86, 190], lF: [92, -36], lB: [58, -52] }),
  sit: P({ ln: -4, aF: [40, 76], aB: [20, 60], lF: [88, 4], lB: [84, -4] }),
  floor: P({ ln: -30, aF: [-22, -20], aB: [-40, -30], lF: [104, 40], lB: [92, 72] }),
  lie: P({ rot: -88, ln: 0, aF: [12, 8], aB: [-10, -6], lF: [6, 2], lB: [-4, -6] }),
  prone: P({ rot: 86, ln: 0, aF: [150, 165], aB: [170, 176], lF: [4, 6], lB: [-6, -4] }),
  splat: P({ rot: 90, w: 1, aF: [120, 150], aB: [-120, -150], lF: [26, 18], lB: [-26, -18] }),
  fall: P({ w: .8, rot: 24, ln: 10, aF: [140, 120], aB: [-120, -150], lF: [62, 18], lB: [-40, -76] }),
  fly: P({ rot: -58, ln: 14, aF: [120, 96], aB: [-100, -60], lF: [58, 26], lB: [-18, -52] }),
  slip: P({ rot: -34, ln: -18, aF: [120, 150], aB: [-110, -80], lF: [92, 84], lB: [50, 30] }),
  carry: P({ ln: 2, aF: [96, 96], aB: [88, 96], lF: [8, 2], lB: [-10, -10] }),
  lift: P({ w: 1, aF: [158, 176], aB: [-158, -176], lF: [14, 6], lB: [-14, -6] }),
  shiver: P({ ln: 12, hd: 10, aF: [30, 118], aB: [22, 108], lF: [10, -8], lB: [2, -14] }),
  bow: P({ ln: 74, hd: 8, aF: [40, 34], aB: [30, 26], lF: [2, 0], lB: [-4, -4] }),
  dig0: P({ ln: 18, aF: [120, 104], aB: [70, 84], lF: [24, -4], lB: [-20, -26] }),
  dig1: P({ ln: 48, aF: [54, 40], aB: [28, 34], lF: [38, -8], lB: [-22, -34] }),
  climb: P({ ln: 24, aF: [140, 118], aB: [96, 80], lF: [84, -8], lB: [-16, -22] }),
  hang: P({ aF: [176, 178], aB: [170, 176], lF: [8, -6], lB: [-6, -16] }),
  swimA: P({ rot: 78, aF: [172, 176], aB: [-30, -10], lF: [14, 4], lB: [-14, -24] }),
  float: P({ w: .6, ln: -2, aF: [84, 100], aB: [-84, -100], lF: [18, -14], lB: [-10, -34] }),
  split: P({ w: 1, aF: [104, 96], aB: [-104, -96], lF: [40, 40], lB: [-40, -40] }),
  hug: P({ ln: 10, aF: [84, 60], aB: [104, 124], lF: [14, 6], lB: [-14, -20] }),
  highfive: P({ ln: 8, aF: [146, 128], aB: [-30, -10], lF: [22, 8], lB: [-16, -28] }),
  tired: P({ ln: 58, hd: 20, aF: [16, -14], aB: [6, -20], lF: [20, -14], lB: [-8, -28] }),
  peek: P({ ln: 36, hd: -10, aF: [40, 100], aB: [30, 90], lF: [6, 0], lB: [-8, -10] }),
  seiza: P({ ln: 0, aF: [22, 54], aB: [16, 46], lF: [82, -88], lB: [78, -90] }),
  tea: P({ ln: -2, hd: 0, aF: [36, 118], aB: [30, 108], lF: [82, -88], lB: [78, -90] }),
  tele: P({ ln: 6, hd: 4, aF: [96, 132], aB: [104, 128], lF: [12, 6], lB: [-14, -16] }),
  row0: P({ ln: 26, aF: [78, 70], aB: [66, 72], lF: [96, 40], lB: [90, 36] }),
  row1: P({ ln: -22, aF: [66, 110], aB: [54, 104], lF: [92, 50], lB: [88, 46] }),
  ram: P({ ln: 66, hd: 8, aF: [-30, -20], aB: [-46, -40], lF: [52, -20], lB: [-34, -62] }),
};
const KEYS2 = ['aF', 'aB', 'lF', 'lB'], KEYS1 = ['ln', 'hd', 'w', 'rot'];
export function mixPose(a, b, k) {
  const o = {};
  for (const q of KEYS1) o[q] = lerp(a[q], b[q], k);
  for (const q of KEYS2) o[q] = [lerp(a[q][0], b[q][0], k), lerp(a[q][1], b[q][1], k)];
  return o;
}
const get = p => (typeof p === 'string' ? POSE[p] : p);
// 歩き・走り: ph は歩数 (1 = 1 歩), 走りは体を前傾
export function walk(ph, run = 0) {
  const s = Math.sin(ph * Math.PI), c = Math.cos(ph * Math.PI);
  const A = lerp(28, 52, run), B = lerp(26, 62, run);
  const leg = (s, c) => { const hip = A * s + 6 * run; return [hip, hip - Math.max(4, B * (0.45 + 0.55 * c) * (s > -0.95 ? 1 : 0.6))]; };
  const arm = s => { const a = lerp(30, 58, run) * s; return [a, a + lerp(16, 84, run)]; };
  return { ln: lerp(3, 18, run), hd: 0, w: 0, rot: 0, lF: leg(s, c), lB: leg(-s, -c), aF: arm(-s), aB: arm(s) };
}
// ポーズ列: [[時刻, ポーズ, 所要秒, イージング], ...] 各ポーズへ「時刻から所要秒で」移る
export function seq(t, keys) {
  let p = get(keys[0][1]);
  for (let i = 1; i < keys.length; i++) {
    const [t0, q, d = 0.14, e = 'outBack'] = keys[i];
    if (t <= t0) break;
    p = mixPose(p, get(typeof q === 'function' ? q(t) : q), ease[e](clamp((t - t0) / d)));
  }
  return p;
}
export const swap = (t, a, b, hz = 3) => (Math.floor(t * hz) % 2 ? get(a) : get(b));   // 2 枚アニメ
export const wob = (t, a, b, hz = 1) => mixPose(get(a), get(b), 0.5 - 0.5 * Math.cos(t * hz * 2 * Math.PI));

// ---------------- 人型 ----------------
const LEN = { torso: 33, neck: 16.5, head: 9.6, ua: 18, la: 18, ul: 22, ll: 22.5 };
function capsule(ctx, a, b, ra, rb) { // 2 円の凸包
  const dx = b[0] - a[0], dy = b[1] - a[1], d = Math.hypot(dx, dy);
  ctx.beginPath();
  if (d < 1e-3) { ctx.arc(a[0], a[1], Math.max(ra, rb), 0, 7); ctx.fill(); return; }
  const th = Math.atan2(dy, dx), al = Math.acos(clamp((ra - rb) / d, -1, 1));
  ctx.arc(a[0], a[1], ra, th + al, th - al + Math.PI * 2);
  ctx.arc(b[0], b[1], rb, th - al, th + al);
  ctx.closePath(); ctx.fill();
}
const V = (p, a, L) => [p[0] + Math.sin(a * D) * L, p[1] + Math.cos(a * D) * L];
export function joints(pose) {
  const p = get(pose), w = p.w;
  const up = 180 - p.ln;                                         // 腰 → 肩 の向き (前傾で前へ)
  const hip = [0, 0], sh = V(hip, up, LEN.torso);
  const sx = Math.cos(p.ln * D), sy = Math.sin(p.ln * D);         // 上体の左右方向
  const so = lerp(1.5, 8.5, w), ho = lerp(0.8, 5, w);
  const shF = [sh[0] + sx * so, sh[1] + sy * so], shB = [sh[0] - sx * so, sh[1] - sy * so];
  const hF = [hip[0] + ho, hip[1]], hB = [hip[0] - ho, hip[1]];
  const J = { hip, sh, shF, shB, hF, hB };
  J.head = V(sh, up - p.hd, LEN.neck + 1.5);
  J.eF = V(shF, p.aF[0], LEN.ua); J.nF = V(J.eF, p.aF[1], LEN.la);
  J.eB = V(shB, p.aB[0], LEN.ua); J.nB = V(J.eB, p.aB[1], LEN.la);
  J.kF = V(hF, p.lF[0], LEN.ul); J.fF = V(J.kF, p.lF[1], LEN.ll);
  J.kB = V(hB, p.lB[0], LEN.ul); J.fB = V(J.kB, p.lB[1], LEN.ll);
  if (p.rot) { const c = Math.cos(p.rot * D), s = Math.sin(p.rot * D); for (const k in J) { const [x, y] = J[k]; J[k] = [x * c - y * s, x * s + y * c]; } }
  return J;
}
const RAD = { sh: 6.2, hp: 5.8, ua: 4.3, la: 3.5, ul: 5.9, ll: 4.5 };
// o: {x, y(足元), s(身長px), c, f(向き: 1/-1, 途中値で振り向き), pose, air(浮き上がりpx), sq(縦つぶれ), out(白フチpx), pin('hip' なら腰を x,y に固定), thin}
export function fig(ctx, o) {
  const k = (o.s || 300) / 100, J = joints(o.pose || 'stand');
  let low = -1e9;
  if (o.pin === 'hip') low = 0;
  else if (o.pin === 'hand') low = J.nF[1];
  else for (const [q, r] of [['fF', RAD.ll], ['fB', RAD.ll], ['kF', RAD.ul], ['kB', RAD.ul], ['hip', RAD.hp], ['sh', RAD.sh], ['nF', RAD.la], ['nB', RAD.la], ['head', LEN.head]]) low = Math.max(low, J[q][1] + r * 0.9);
  const f = o.f ?? 1, sq = o.sq ?? 1, sx = f * k / Math.sqrt(sq), sy = k * sq;
  const ox = o.pin === 'hand' ? J.nF[0] : 0;
  ctx.save();
  if (o.alpha != null) ctx.globalAlpha *= o.alpha;
  ctx.translate(o.x, o.y - (o.air || 0));
  if (o.tilt) ctx.rotate(o.tilt * D);
  ctx.scale(sx, sy); ctx.translate(-ox, -low);
  const paint = (e, col, haloCol) => {
    ctx.fillStyle = col;
    const cap = (a, b, ra, rb) => capsule(ctx, a, b, ra + e, rb + e);
    cap(J.shB, J.eB, RAD.ua, RAD.ua * .92); cap(J.eB, J.nB, RAD.ua * .92, RAD.la);
    cap(J.hB, J.kB, RAD.ul, RAD.ll * 1.08); cap(J.kB, J.fB, RAD.ll * 1.08, RAD.ll);
    cap(J.hF, J.kF, RAD.ul, RAD.ll * 1.08); cap(J.kF, J.fF, RAD.ll * 1.08, RAD.ll);
    // 胴
    ctx.beginPath(); ctx.moveTo(...J.shF); ctx.lineTo(...J.hF); ctx.lineTo(...J.hB); ctx.lineTo(...J.shB); ctx.closePath(); ctx.fill();
    cap(J.shF, J.hF, RAD.sh, RAD.hp); cap(J.shB, J.hB, RAD.sh, RAD.hp); cap(J.shB, J.shF, RAD.sh, RAD.sh);
    ctx.beginPath(); ctx.arc(J.head[0], J.head[1], LEN.head + e, 0, 7); ctx.fill();
    if (haloCol) { // 胴に重なる手前の腕を白線で見せる
      ctx.fillStyle = haloCol; const h = 1.3;
      cap(J.eF, J.nF, RAD.ua * .92 + h, RAD.la + h); ctx.fillStyle = col;
      cap(J.shF, J.eF, RAD.ua, RAD.ua * .92);
    }
    cap(J.shF, J.eF, RAD.ua, RAD.ua * .92); cap(J.eF, J.nF, RAD.ua * .92, RAD.la);
  };
  if (o.out) paint(o.out / k, o.outCol || '#fff');
  paint(0, o.c || COL.W, o.halo ? (o.haloCol || COL.bg) : null);
  // 画面座標の関節
  const m = ctx.getTransform(), base = o._base || null;
  ctx.restore();
  const inv = ctx.getTransform().inverse(), W = {};
  for (const q in J) { const p = inv.transformPoint(m.transformPoint(new DOMPoint(J[q][0], J[q][1]))); W[q] = [p.x, p.y]; }
  W.r = LEN.head * k; W.k = k; W.f = f;
  return W;
}
// 頭の上の名札
export function tag(ctx, x, y, text, col, size = 30) {
  ctx.save(); ctx.font = `900 ${size}px "Noto Sans JP"`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  const w = ctx.measureText(text).width + size * 0.9, h = size * 1.5;
  ctx.fillStyle = col; ctx.beginPath(); ctx.roundRect(x - w / 2, y - h / 2, w, h, size * 0.28); ctx.fill();
  ctx.beginPath(); ctx.moveTo(x - size * .32, y + h / 2 - 1); ctx.lineTo(x + size * .32, y + h / 2 - 1); ctx.lineTo(x, y + h / 2 + size * .38); ctx.fill();
  ctx.fillStyle = '#fff'; ctx.fillText(text, x, y + size * 0.04); ctx.restore();
}

// ---------------- 漫画記号 ----------------
export const popIn = (t, t0, d = 0.16) => { const u = clamp((t - t0) / d); return u <= 0 ? 0 : Math.max(0, ease.outBack(u)); };
function glyph(ctx, ch, col) { // 太い幾何学の ! ? (高さ 100 を基準、原点=下端中央)
  ctx.fillStyle = col; ctx.strokeStyle = col;
  if (ch === '!') { ctx.beginPath(); ctx.moveTo(-13, -100); ctx.lineTo(13, -100); ctx.lineTo(8, -34); ctx.lineTo(-8, -34); ctx.closePath(); ctx.fill(); ctx.fillRect(-9, -22, 18, 20); return 30; }
  if (ch === '?') { ctx.lineWidth = 19; ctx.lineCap = 'butt'; ctx.beginPath(); ctx.arc(0, -72, 21, Math.PI * 1.02, Math.PI * 2.32); ctx.quadraticCurveTo(0, -48, 0, -30); ctx.stroke(); ctx.fillRect(-9.5, -20, 19, 18); return 58; }
  return 0;
}
// text: '!', '?', '!?', '!!' / x,y は足元 (頭のすぐ上)
export function mark(ctx, t, t0, t1, text, x, y, size = 90, col = COL.ink, o = {}) {
  if (t < t0 || t > t1) return;
  const k = popIn(t, t0, 0.13) * (1 - ease.inBack(clamp((t - t1 + 0.12) / 0.12))) * size / 100;
  if (k <= 0) return;
  const jit = t - t0 < 0.35 ? noise1(t * 40, 3) * 5 : 0;
  ctx.save(); ctx.translate(x + jit, y); ctx.rotate((o.rot ?? 8) * D); ctx.scale(k, k * (1 + 0.25 * Math.max(0, 1 - (t - t0) / 0.2)));
  const W = { '!': 30, '?': 58 }; const tot = [...text].reduce((a, c) => a + W[c], 0); let cx = -tot / 2;
  if (o.out !== 0) { ctx.save(); ctx.lineJoin = 'round'; for (const c of text) { ctx.save(); ctx.translate(cx + W[c] / 2, 0); ctx.shadowColor = o.outCol || COL.bg; ctx.shadowBlur = 0; for (const [a, b] of [[-5, 0], [5, 0], [0, -5], [0, 5], [4, 4], [-4, -4], [4, -4], [-4, 4]]) { ctx.save(); ctx.translate(a, b); glyph(ctx, c, o.outCol || COL.bg); ctx.restore(); } ctx.restore(); cx += W[c]; } ctx.restore(); }
  cx = -tot / 2; for (const c of text) { ctx.save(); ctx.translate(cx + W[c] / 2, 0); glyph(ctx, c, col); ctx.restore(); cx += W[c]; }
  ctx.restore();
}
// 汗: 頭の横から飛ぶ
export function sweat(ctx, t, x, y, k = 1, col = '#4FB4E6', side = 1) {
  for (let i = 0; i < 3; i++) {
    const u = ((t * 1.5 + i / 3) % 1), a = (-60 + i * 26) * D, r = (22 + 46 * ease.outCubic(u)) * k;
    ctx.save(); ctx.globalAlpha *= 1 - u * u; ctx.translate(x + side * Math.cos(a) * r, y + Math.sin(a) * r + 26 * u * u * k); ctx.rotate(side * (a + Math.PI / 2)); drop(ctx, 7 * k, col); ctx.restore();
  }
}
export function drop(ctx, r, col) { ctx.fillStyle = col; ctx.beginPath(); ctx.moveTo(0, -r * 1.9); ctx.quadraticCurveTo(r, -r * 0.4, r, r * .1); ctx.arc(0, r * .1, r, 0, Math.PI); ctx.quadraticCurveTo(-r, -r * .4, 0, -r * 1.9); ctx.fill(); }
// 衝突の星形
export function burst(ctx, t, t0, x, y, R = 120, col = COL.yel, d = 0.3, n = 11) {
  const u = (t - t0) / d; if (u < 0 || u > 1) return;
  const r = R * ease.outExpo(clamp(u * 1.6)), h = r * clamp((u - 0.35) / 0.65);
  ctx.save(); ctx.translate(x, y); ctx.rotate(0.2); ctx.fillStyle = col; ctx.beginPath();
  for (let i = 0; i < n * 2; i++) { const a = i * Math.PI / n, q = (i % 2 ? 0.52 : 1) * r * (0.85 + 0.3 * hash(i + 5)); ctx.lineTo(Math.cos(a) * q, Math.sin(a) * q); }
  ctx.closePath(); if (h > 1) { ctx.moveTo(h, 0); ctx.arc(0, 0, h * 0.82, 0, Math.PI * 2, true); } ctx.fill('evenodd'); ctx.restore();
}
export function dust(ctx, t, t0, x, y, o = {}) { // 足元の土煙
  const d = o.d || 0.5, u = (t - t0) / d; if (u < 0 || u > 1) return;
  const n = o.n || 7, R = o.R || 110; ctx.save(); ctx.fillStyle = o.c || COL.g1;
  for (let i = 0; i < n; i++) { const s = i % 2 ? 1 : -1, h = hash(i + (o.seed || 1)), a = (6 + 40 * h) * D, r = R * (0.4 + h) * ease.outCubic(u); ctx.beginPath(); ctx.arc(x + (o.dir ? o.dir : s) * Math.cos(a) * r, y - Math.sin(a) * r - 6, (o.r || 17) * (0.5 + hash(i + 9)) * (1 - u), 0, 7); ctx.fill(); }
  ctx.restore();
}
export function splash(ctx, t, t0, x, y, o = {}) { // 水しぶき
  const d = o.d || 0.8, tt = t - t0; if (tt < 0 || tt > d) return;
  const n = o.n || 16, V0 = o.v || 640; ctx.save();
  for (let i = 0; i < n; i++) { const a = (90 + (i / (n - 1) - .5) * 116) * D, v = V0 * (0.55 + 0.6 * hash(i + 31)); const px = x + Math.cos(a) * v * tt, py = y - Math.sin(a) * v * tt + 1500 * tt * tt; if (py > y + 30) continue; ctx.save(); ctx.translate(px, py); drop(ctx, (o.r || 13) * (0.6 + hash(i + 77)) * (1 - tt / d * .5), o.c || COL.sea); ctx.restore(); }
  ctx.restore();
}
export function shards(ctx, t, t0, x, y, o = {}) { // 飛び散る四角
  const d = o.d || 0.9, tt = t - t0; if (tt < 0 || tt > d) return; ctx.save(); ctx.fillStyle = o.c || COL.g1;
  for (let i = 0; i < (o.n || 10); i++) { const a = (o.a0 ?? 20) + ((o.a1 ?? 160) - (o.a0 ?? 20)) * hash(i * 3 + 1), v = (o.v || 700) * (0.5 + 0.7 * hash(i * 5 + 2)), q = (o.r || 18) * (0.5 + hash(i + 8)); ctx.save(); ctx.translate(x + Math.cos(a * D) * v * tt, y - Math.sin(a * D) * v * tt + 1300 * tt * tt); ctx.rotate(tt * 9 * (hash(i) - .5) * 2); ctx.fillRect(-q, -q, 2 * q, 2 * q); ctx.restore(); }
  ctx.restore();
}
export function speed(ctx, t, x, y, w, h, dir = 1, col = COL.g1, n = 7) { // 流れる速度線
  ctx.save(); ctx.fillStyle = col; const k = Math.floor(t * 20);
  for (let i = 0; i < n; i++) { const L = w * (0.3 + 0.7 * hash(k + i * 7)); ctx.fillRect(x - dir * (dir > 0 ? L : 0) + (dir < 0 ? 0 : 0), y + h * (i + 0.5 * hash(k + i)) / n, L, 5); } ctx.restore();
}
export function stars(ctx, t, x, y, R = 46, col = COL.yel) { // 目を回す星
  for (let i = 0; i < 4; i++) { const a = t * 5 + i * Math.PI / 2; ctx.save(); ctx.translate(x + Math.cos(a) * R, y + Math.sin(a) * R * .32); star(ctx, 10, col); ctx.restore(); }
}
export function star(ctx, r, col) { ctx.fillStyle = col; ctx.beginPath(); for (let i = 0; i < 10; i++) { const a = -Math.PI / 2 + i * Math.PI / 5, q = i % 2 ? r * .45 : r; ctx.lineTo(Math.cos(a) * q, Math.sin(a) * q); } ctx.closePath(); ctx.fill(); }
export function bang(ctx, t, t0, t1, text, x, y, size = 130, col = COL.ink, rot = -8) { // 擬音の描き文字
  if (t < t0 || t > t1) return; const k = popIn(t, t0, 0.12) * (1 - clamp((t - t1 + .12) / .12)); const j = Math.max(0, 1 - (t - t0) / .3);
  ctx.save(); ctx.translate(x + noise1(t * 45, 1) * 9 * j, y + noise1(t * 45, 2) * 9 * j); ctx.rotate(rot * D); ctx.scale(k, k);
  ctx.font = `900 ${size}px "Noto Sans JP"`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.lineJoin = 'round'; ctx.lineWidth = size * .2; ctx.strokeStyle = '#fff'; ctx.strokeText(text, 0, 0); ctx.fillStyle = col; ctx.fillText(text, 0, 0); ctx.restore();
}
export function angry(ctx, x, y, r = 22, col = COL.red) { ctx.save(); ctx.translate(x, y); ctx.strokeStyle = col; ctx.lineWidth = r * .3; ctx.lineCap = 'round'; for (let i = 0; i < 4; i++) { ctx.rotate(Math.PI / 2); ctx.beginPath(); ctx.arc(r * .95, r * .95, r * .62, Math.PI * 1.02, Math.PI * 1.48); ctx.stroke(); } ctx.restore(); }

// ---------------- 舞台 ----------------
export function rr(ctx, x, y, w, h, r, col) { ctx.fillStyle = col; ctx.beginPath(); ctx.roundRect(x, y, w, h, r); ctx.fill(); }
export function box(ctx, x, y, w, h, col) { ctx.fillStyle = col; ctx.fillRect(x, y, w, h); }
export function poly(ctx, pts, col) { ctx.fillStyle = col; ctx.beginPath(); for (const p of pts) ctx.lineTo(p[0], p[1]); ctx.closePath(); ctx.fill(); }
export function cloudP(ctx, x, y, s, col = COL.g2) { ctx.fillStyle = col; ctx.beginPath(); ctx.arc(x - 60 * s, y, 34 * s, 0, 7); ctx.arc(x - 16 * s, y - 24 * s, 46 * s, 0, 7); ctx.arc(x + 42 * s, y - 6 * s, 38 * s, 0, 7); ctx.fill(); ctx.beginPath(); ctx.roundRect(x - 94 * s, y, 174 * s, 34 * s, 17 * s); ctx.fill(); }
export function wave(ctx, t, x0, x1, y, bottom, col, amp = 9, len = 150, sp = 1) {
  ctx.fillStyle = col; ctx.beginPath(); ctx.moveTo(x0, bottom); for (let x = x0; x <= x1; x += 12) ctx.lineTo(x, y + Math.sin(x / len * 6.283 + t * 3 * sp) * amp); ctx.lineTo(x1, y); ctx.lineTo(x1, bottom); ctx.closePath(); ctx.fill();
}
// 地層の断面でできた床。th = {top, dark, seam}
export function strata(ctx, x, y, w, h, th, seed = 1, off = 0) {
  ctx.save(); ctx.beginPath(); ctx.rect(x, y, w, h); ctx.clip();
  ctx.fillStyle = th.dark; ctx.fillRect(x, y, w, h); ctx.fillStyle = th.top;
  const RH = 74;
  for (let r = 0; r * RH < h + RH; r++) { // 互い違いのブロック目地 (地層らしく長さが不揃い)
    ctx.fillRect(x, y + r * RH + (r ? 0 : 0), w, r ? 11 : 22);
    let px = x - 300 + ((off + r * 137 + seed * 61) % 300) , i = 0;
    while (px < x + w + 300) { ctx.fillRect(px, y + r * RH, 11, RH); px += 270 + 120 * hash(r * 17 + (i++ % 9) + seed); }
  }
  ctx.restore();
}
export const eio = u => ease.inOutCubic(clamp(u));
export { clamp, lerp, ease, invLerp, hash, noise1 };

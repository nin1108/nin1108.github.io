// 「アラームで起きるピクトグラム」 1920x1080。draw(ctx, t) は時刻 t だけで絵が決まる。
export const W = 1920, H = 1080, FPS = 60, DURATION = 5.4;

const C = {
  main: '#259e45', dark: '#12501f', mid: '#8ecb9d', pale: '#dcf0e1', line: '#7fc192',
  black: '#222222', wall: '#f7f7f7', g1: '#efefef', g2: '#e6e6e6', g3: '#d3d3d3', white: '#ffffff',
};
const FLOOR = 880, BED = 690;
// 出来事の時刻 (音の生成 sound.py と共通)
export const T = { tick: 0.86, ring: 1.0, jolt: 1.09, land1: 1.72, slam: 2.5, leap: 3.14, land2: 3.68, sun: 3.95 };

// ---------- 数学 ----------
const { sin, cos, PI, abs, min, max, hypot, atan2, acos, exp, floor } = Math;
const rad = (d) => d * PI / 180, deg = (r) => r * 180 / PI;
const clamp = (v, a = 0, b = 1) => min(b, max(a, v));
const mix = (a, b, t) => a + (b - a) * t;
const prog = (t, a, b) => clamp((t - a) / (b - a));
const EASE = {
  lin: (t) => t,
  io: (t) => t * t * (3 - 2 * t),
  io3: (t) => (t < 0.5 ? 4 * t ** 3 : 1 - (-2 * t + 2) ** 3 / 2),
  in: (t) => t * t, in3: (t) => t ** 3,
  out: (t) => 1 - (1 - t) ** 2, out3: (t) => 1 - (1 - t) ** 3, out5: (t) => 1 - (1 - t) ** 5,
  back: (t) => 1 + 2.7 * (t - 1) ** 3 + 1.7 * (t - 1) ** 2,
  hold: (t) => (t >= 1 ? 1 : 0),
};
const spring = (t, t0, freq, damp) => (t < t0 ? 0 : exp(-(t - t0) * damp) * sin((t - t0) * freq * 2 * PI));
const rnd = (n) => { const s = sin(n * 127.1 + 11.7) * 43758.5453; return s - floor(s); };

/** [[t, {ch: v}, ease], …] をチャンネルごとのトラックにする */
function tracks(keys) {
  const tr = {};
  for (const [t, vals, ease = 'io'] of keys) for (const k in vals) (tr[k] ||= []).push([t, vals[k], ease]);
  return (k, t) => {
    const a = tr[k];
    if (t <= a[0][0]) return a[0][1];
    for (let i = 1; i < a.length; i++) if (t < a[i][0]) {
      const [t0, v0] = a[i - 1], [t1, v1, e] = a[i];
      return mix(v0, v1, EASE[e]((t - t0) / (t1 - t0)));
    }
    return a[a.length - 1][1];
  };
}

// ---------- 人物 ----------
// 腕・脚の角度: 0=下 90=右 180=上 -90=左。胴: 0=直立 90=頭が右。
const TORSO = 150, UA = 84, FA = 84, TH = 108, SH = 108, RA = 19.5, RL = 22.5, RH = 42, NECK = 73;
const ldir = (a) => [sin(rad(a)), cos(rad(a))];
const add = (p, d, l) => [p[0] + d[0] * l, p[1] + d[1] * l];
function ik(ax, ay, bx, by, l1, l2, bend) {
  const dx = bx - ax, dy = by - ay, d = clamp(hypot(dx, dy), 12, l1 + l2 - 0.4);
  const base = deg(atan2(dx, dy));
  const a1 = deg(acos(clamp((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1)));
  const a2 = deg(acos(clamp((l2 * l2 + d * d - l1 * l1) / (2 * l2 * d), -1, 1)));
  return [base + bend * a1, base - bend * a2];
}
/** 肩から見た手の位置で腕を決める */
const hand = (s, dx, dy, bend) => {
  let [u, f] = ik(0, 0, dx, dy, UA, FA, bend);
  const base = deg(atan2(dx, dy)), k = s === 'R' && base < -90 ? 360 : s === 'L' && base > 90 ? -360 : 0; // 真上をまたいでも連続に
  u += k; f += k;
  return { ['a' + s + 'u']: u, ['a' + s + 'f']: f };
};

const FB = BED - RL, FF = FLOOR - RL;
const BL = 1345, BR = 1462, GL = 505, GR = 615;
const pose = tracks([
  // 眠り
  [0.00, { x: 1205, y: 656, t: 90, b: 0, h: 88, sw: 9, hw: 5, rot: 0, aLu: -92, aLf: -92, aRu: -88, aRf: -88, lLu: -90, lLf: -90, lRu: -90, lRf: -90, pL: 0, pR: 0, pLx: BL, pLy: FB, pRx: BR, pRy: FB, tip: 0 }],
  [1.02, { x: 1205, y: 656, t: 90, b: 0, h: 88, sw: 9, hw: 5, aLu: -92, aLf: -92, aRu: -88, aRf: -88, lLu: -90, lLf: -90, lRu: -90, lRf: -90 }],
  // びくっと縮む
  [T.jolt, { y: 664, t: 92, h: 84, x: 1208, b: 5 }, 'out'],
  // 棒のように跳ね上がる
  [1.17, { y: 520, x: 1222, t: 78, b: -20, h: 60, aLu: -120, aLf: -150, aRu: -60, aRf: -30, lLu: -98, lLf: -104, lRu: -74, lRf: -66, sw: 14, hw: 8 }, 'out'],
  // 空中で大の字
  [1.33, { y: 378, x: 1296, t: 8, b: -6, h: 6, sw: 41, hw: 25, aLu: -118, aLf: -158, aRu: 118, aRf: 158, lLu: -46, lLf: -30, lRu: 46, lRf: 30 }, 'out'],
  [1.45, { y: 364, x: 1348, t: -4, b: 4, h: -4, aLu: -132, aLf: -118, aRu: 132, aRf: 118, lLu: -40, lLf: -58, lRu: 40, lRf: 58 }, 'io'],
  [1.56, { aLu: -152, aLf: -166, aRu: 152, aRf: 166, lLu: -34, lLf: -12, lRu: 34, lRf: 12 }],
  [T.land1, { y: 480, x: 1403, t: 0, b: 0, h: 0, aLu: -160, aLf: -172, aRu: 160, aRf: 172, lLu: -26, lLf: -4, lRu: 26, lRf: 4, pL: 0, pR: 0 }, 'in'],
  [T.land1 + 0.001, { pL: 1, pR: 1 }, 'hold'],
  // しゃがんで着地 → 耳をふさぐ
  [1.80, { y: 598, t: 5, h: 10, b: 6, sw: 42, hw: 27, ...hand('L', -84, 48, -1), ...hand('R', 84, 48, 1) }, 'out'],
  [1.93, { y: 560, t: -3, h: 0, b: 0, ...hand('L', -10, -76, 1), ...hand('R', 10, -76, -1) }, 'back'],
  [2.20, { y: 572, x: 1398, t: -7, h: -10, b: -4, ...hand('L', -10, -72, 1), ...hand('R', 10, -72, -1) }],
  // 振りかぶり
  [2.37, { y: 556, x: 1392, t: -24, b: -14, h: -16, sw: 34, hw: 24, ...hand('R', -30, -148, -1), ...hand('L', -118, 66, -1) }, 'io'],
  [2.44, { y: 552, x: 1390, t: -27, b: -16, h: -18, ...hand('R', -56, -142, -1) }, 'io'],
  // 叩く
  [T.slam, { y: 580, x: 1440, t: 47, b: 14, h: 58, sw: 26, hw: 20, aRu: 74, aRf: 40, ...hand('L', -126, -86, -1) }, 'in'],
  [T.slam + 0.10, { y: 580, x: 1440, t: 47, b: 14, h: 58, aRu: 74, aRf: 40, ...hand('L', -126, -86, -1) }],
  [2.68, { y: 578, x: 1438, t: 44, h: 52, b: 12, ...hand('L', -138, -34, -1), aRu: 72, aRf: 38 }, 'io'],
  [2.80, { y: 578, x: 1438, t: 43, h: 55, b: 14, sw: 27, aRu: 72, aRf: 38, ...hand('L', -134, 40, -1) }],
  // 立ち直って、ためる
  [2.96, { y: 520, x: 1404, t: 6, h: 2, b: 4, sw: 38, hw: 25, ...hand('L', -44, 142, -1), ...hand('R', 58, 134, 1) }, 'io'],
  [3.07, { y: 592, x: 1410, t: -26, h: -30, b: -14, sw: 30, hw: 22, ...hand('L', 70, 112, -1), ...hand('R', 112, 70, 1), rot: 0, pL: 1, pR: 1 }, 'io'],
  // 踏み切り
  [T.leap, { y: 478, x: 1338, t: -34, h: -36, b: 8, sw: 26, hw: 14, aLu: -118, aLf: -128, aRu: -136, aRf: -142, lLu: 12, lLf: 26, lRu: 34, lRf: 40, pL: 0, pR: 0, rot: 0 }, 'in'],
  // 抱え込み宙返り (左回り)
  [3.26, { y: 330, x: 1165, t: 6, h: 30, b: 22, sw: 18, hw: 10, aLu: -46, aLf: 10, aRu: -36, aRf: 26, lLu: -112, lLf: 6, lRu: -96, lRf: 22, rot: -78 }, 'out'],
  [3.38, { y: 292, x: 960, t: 10, h: 34, b: 24, rot: -205 }, 'lin'],
  [3.50, { y: 356, x: 760, t: 6, h: 24, b: 18, aLu: -50, aLf: 4, aRu: -30, aRf: 26, lLu: -108, lLf: 4, lRu: -92, lRf: 20, rot: -318 }, 'lin'],
  [T.land2, { y: 676, x: 570, t: 5, h: 0, b: 0, sw: 40, hw: 26, aLu: -138, aLf: -128, aRu: 138, aRf: 128, lLu: -20, lLf: -6, lRu: 16, lRf: 2, rot: -360, pL: 0, pR: 0, pLx: BL, pLy: FB, pRx: BR, pRy: FB }, 'in'],
  [T.land2 + 0.001, { pL: 1, pR: 1, pLx: GL, pLy: FF, pRx: GR, pRy: FF }, 'hold'],
  [3.77, { y: 774, x: 560, t: 8, b: 16, h: 16, ...hand('L', -76, 76, -1), ...hand('R', 76, 76, 1) }, 'out'],
  [3.90, { y: 756, x: 560, t: 5, b: 14, h: 14, sw: 36, ...hand('L', -46, 108, -1), ...hand('R', 46, 108, 1) }],
  // 伸び
  [4.16, { y: 646, x: 560, t: 0, b: -3, h: 0, sw: 42, hw: 27, aLu: -164, aLf: -150, aRu: 164, aRf: 150, tip: 0 }, 'io3'],
  [4.28, { y: 628, t: -2, h: -2, b: -4, aLu: -152, aLf: -160, aRu: 152, aRf: 160, tip: 16 }, 'out'],
  [4.48, { y: 630, t: -7, h: -9, b: -9, aLu: -157, aLf: -166, aRu: 145, aRf: 153, tip: 15 }],
  [4.70, { y: 628, t: 5, h: 6, b: 7, aLu: -146, aLf: -154, aRu: 155, aRf: 164, tip: 16 }],
  [4.80, { y: 632, t: 1, h: 0, b: 1, aLu: -150, aLf: -158, aRu: 150, aRf: 158, tip: 12 }],
  // 腰に手を当てて、よし
  [4.98, { y: 660, t: 0, h: 0, b: 0, tip: 0, ...hand('L', -12, 106, -1), ...hand('R', 12, 106, 1) }, 'io'],
  [5.12, { y: 643, ...hand('L', -10, 112, -1), ...hand('R', 10, 112, 1) }, 'back'],
  [DURATION, { y: 644 }],
]);

/** 空中にいる間の腰の位置 (放物線)。地上なら null */
function flight(t) {
  for (const [t0, t1, x0, y0, x1, y1, top] of [[T.jolt, T.land1, 1208, 664, 1403, 480, 352], [T.leap, T.land2, 1338, 478, 570, 676, 306]]) {
    if (t <= t0 || t >= t1) continue;
    const up = Math.sqrt(y0 - top), dn = Math.sqrt(y1 - top), k = (t - t0) / (t1 - t0) * (up + dn) - up;
    return [mix(x0, x1, (t - t0) / (t1 - t0)), top + k * k];
  }
  return null;
}
function solve(t) {
  // 先端ほど少し遅れて動く
  const g = (k, lag = 0) => pose(k, t - lag);
  const p = { t: g('t'), b: g('b'), sw: g('sw'), hw: g('hw'), rot: g('rot') };
  let [x, y] = flight(t) || [g('x'), g('y')];
  if (t > T.leap && t < T.land2) { const u = prog(t, T.leap, T.land2 - 0.06); p.rot = -360 * mix(u, EASE.out(u), 0.4); }
  // 眠っているときの呼吸
  const asleep = 1 - prog(t, 0.95, 1.05);
  y -= breath(t) * 5 * asleep;
  // うるさくて震える
  const shiver = prog(t, 1.88, 1.96) * (1 - prog(t, 2.2, 2.32));
  x += sin(t * 2 * PI * 15) * 5 * shiver;
  // 叩いた瞬間のびりびり
  if (t > T.slam) x += spring(t, T.slam, 16, 16) * 7;
  // 伸びのぷるぷる
  const tremble = prog(t, 4.26, 4.36) * (1 - prog(t, 4.72, 4.8));
  const q = sin(t * 2 * PI * 13) * tremble;

  const pel = [x, y];
  const ta = rad(p.t), tb = rad(p.t + p.b);
  const mid = [x + sin(ta) * TORSO * 0.45, y - cos(ta) * TORSO * 0.45];
  const chest = [mid[0] + sin(tb) * TORSO * 0.55, mid[1] - cos(tb) * TORSO * 0.55];
  const nx = cos(tb), ny = sin(tb), px = cos(ta), py = sin(ta);
  const sL = [chest[0] - nx * p.sw, chest[1] - ny * p.sw], sR = [chest[0] + nx * p.sw, chest[1] + ny * p.sw];
  const hL = [x - px * p.hw, y - py * p.hw], hR = [x + px * p.hw, y + py * p.hw];
  const na = rad(g('h', 0.017));
  const head = [chest[0] + sin(na) * NECK, chest[1] - cos(na) * NECK];
  const flail = prog(t, 1.18, 1.3) * (1 - prog(t, 1.64, 1.72)) * sin(t * 2 * PI * 8) * 13;
  const aLag = t > T.slam - 0.14 && t < T.slam + 0.14 ? 0 : 0.012;
  const arm = (s, k, w) => {
    const e = add(s, ldir(g(`a${k}u`, aLag) + w * 0.6), UA);
    return [s, e, add(e, ldir(g(`a${k}f`, aLag * 2) + w), FA)];
  };
  const aR = arm(sR, 'R', -flail - q * 2.2);
  const press = prog(t, T.slam - 0.03, T.slam) * (1 - EASE.io(prog(t, 2.84, 2.94)));
  if (press > 0) { // 叩いている間は手を時計の上に固定
    const [u, f] = ik(...sR, KX - 6, KY + standBounce(t) - 166 * clockState(t).sy - 10, UA, FA, 1);
    const e = add(sR, ldir(mix(g('aRu', aLag), u, press)), UA);
    aR[1] = e; aR[2] = add(e, ldir(mix(g('aRf', aLag * 2), f, press)), FA);
  }
  const sg = { L: -1, R: 1 };
  const leg = (h, k) => {
    const w = g('p' + k);
    let u = g(`l${k}u`), f = g(`l${k}f`);
    if (w > 0.5) {
      const sink = g('p' + k + 'x') > 900 ? bedDip(g('p' + k + 'x'), t) : 0;
      [u, f] = ik(h[0], h[1], g('p' + k + 'x'), g('p' + k + 'y') - g('tip') + sink, TH, SH, sg[k]);
    }
    const kn = add(h, ldir(u), TH);
    return [h, kn, add(kn, ldir(f), SH)];
  };
  return {
    pel, mid, chest, head, sL, sR, hL, hR, rot: p.rot, pivot: [mix(x, chest[0], 0.35), mix(y, chest[1], 0.35)],
    aL: arm(sL, 'L', flail + q * 2.2), aR, lL: leg(hL, 'L'), lR: leg(hR, 'R'),
    sq: p.sw, tip: g('tip'), hw: p.hw,
  };
}
function hull(ctx, pts) { // [x, y, r] の円の凸包
  const P = [];
  for (const [x, y, r] of pts) for (let i = 0; i < 40; i++) P.push([x + cos(i / 20 * PI) * r, y + sin(i / 20 * PI) * r]);
  P.sort((a, b) => a[0] - b[0] || a[1] - b[1]);
  const cr = (o, a, b) => (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]);
  const half = (L) => { const h = []; for (const q of L) { while (h.length > 1 && cr(h[h.length - 2], h[h.length - 1], q) <= 0) h.pop(); h.push(q); } h.pop(); return h; };
  const h = half(P).concat(half([...P].reverse()));
  ctx.beginPath(); h.forEach((q, i) => (i ? ctx.lineTo(...q) : ctx.moveTo(...q))); ctx.closePath(); ctx.fill();
}
function limb(ctx, p, r0, r1) { // 関節の外側は丸く、内側は角になる、先細りの手足
  const m = (r0 + r1) / 2;
  hull(ctx, [[...p[0], r0], [...p[1], m]]);
  hull(ctx, [[...p[1], m], [...p[2], r1]]);
}
let layer = null;
function drawMan(ctx, t) {
  const s = solve(t);
  layer ||= Object.assign(document.createElement('canvas'), { width: W, height: H });
  const c = layer.getContext('2d');
  c.setTransform(1, 0, 0, 1, 0, 0); c.clearRect(0, 0, W, H); c.setTransform(ctx.getTransform());
  c.fillStyle = C.main;
  c.translate(...s.pivot); c.rotate(rad(s.rot)); c.translate(-s.pivot[0], -s.pivot[1]);
  limb(c, s.lL, 24, 21); limb(c, s.lR, 24, 21);
  if (s.tip > 1) for (const l of [s.lL, s.lR]) hull(c, [[...l[2], 21], [l[2][0], FLOOR - 15, 15]]); // つま先立ち
  const w = mix(s.sq, s.hw, 0.5) * 0.92, tn = [s.sR[0] - s.sL[0], s.sR[1] - s.sL[1]], l = hypot(...tn) || 1;
  const mL = [s.mid[0] - tn[0] / l * w, s.mid[1] - tn[1] / l * w], mR = [s.mid[0] + tn[0] / l * w, s.mid[1] + tn[1] / l * w];
  hull(c, [[...s.hL, 24], [...s.hR, 24], [...mL, 21], [...mR, 21]]);
  hull(c, [[...mL, 21], [...mR, 21], [...s.sL, 20], [...s.sR, 20]]);
  // 体と重なる腕の輪郭を抜いて、シルエットを読みやすくする
  const gap = max(prog(t, 3.2, 3.26) * (1 - prog(t, 3.52, 3.6)), prog(t, 2.96, 3.02) * (1 - prog(t, 3.1, 3.14)));
  const cut = (p, u0) => {
    if (gap <= 0) return;
    c.save(); c.globalCompositeOperation = 'destination-out'; c.lineCap = 'butt'; c.lineJoin = 'round'; c.lineWidth = 38 + 11 * gap;
    c.beginPath(); c.moveTo(mix(p[0][0], p[1][0], u0), mix(p[0][1], p[1][1], u0)); c.lineTo(...p[1]); c.lineTo(...p[2]); c.stroke(); c.restore();
  };
  limb(c, s.aL, 20, 18.5); if (t > 3.15) cut(s.aR, 0.7); else { cut(s.aL, 0.45); limb(c, s.aL, 20, 18.5); }
  limb(c, s.aR, 20, 18.5);
  // 頭 (肩とのすき間を常に確保)
  c.save(); c.globalCompositeOperation = 'destination-out'; c.beginPath(); c.arc(...s.head, RH + 8, 0, 2 * PI);
  if (t < 1.88 || t > 2.3) c.fill(); c.restore();
  c.beginPath(); c.arc(...s.head, RH, 0, 2 * PI); c.fill();
  if (t >= 1.88 && t <= 2.3) for (const a of [s.aL, s.aR]) { // 耳をふさぐ手を頭の上に
    c.save(); c.globalCompositeOperation = 'destination-out'; c.beginPath(); c.lineCap = 'round'; c.lineJoin = 'round'; c.lineWidth = 50; c.beginPath(); c.moveTo(...a[1]); c.lineTo(...a[2]); c.stroke(); c.restore();
    limb(c, a, 20, 18.5);
  }
  ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.drawImage(layer, 0, 0); ctx.restore();
  return s;
}

// ---------- ベッドと毛布 ----------
function breath(t) { return 0.5 - 0.5 * cos(t * 2 * PI / 1.0); }
function bedDip(x, t) {
  const g = (c, w) => exp(-(((x - c) / w) ** 2));
  let d = 5 * g(1200, 210) * (1 - prog(t, T.jolt, 1.14));
  if (t > T.land1) { // 着地で沈み、はね返る
    const on = 1 - prog(t, T.leap - 0.02, T.leap + 0.01);
    d += (g(BL, 60) + g(BR, 60)) * (13 * prog(t, T.land1, T.land1 + 0.05) + 26 * spring(t, T.land1, 5, 10)) * on;
  }
  if (t > T.leap) d += -(g(BL, 80) + g(BR, 80)) * 16 * spring(t, T.leap, 6, 9);
  return d;
}
const N = 24, CX0 = 908, CX1 = 1322;
function blanketRest(i, t) {
  const u = i / (N - 1), x = mix(CX0, CX1, u);
  const toes = 24 * exp(-(((x - 1000) / 34) ** 2));
  const body = 50 * EASE.io(prog(x, 925, 985)), chest = 9 * EASE.io(prog(x, 1130, 1220));
  const y = BED - 12 - body - toes - chest - breath(t) * 12 * exp(-(((x - 1275) / 105) ** 2));
  return [[x, y], [x + sin(i * 1.3) * 2, 752 + sin(i * 0.9) * 4]];
}
const DT = 1 / 240;
let cloth = null;
function simulate() { // 毛布は布の物理計算 (ベルレ法)
  const P = [], Q = [];
  for (let i = 0; i < N; i++) { const [a, b] = blanketRest(i, T.jolt); P.push([...a], [...b]); }
  for (let i = 0; i < N; i++) {
    const u = i / (N - 1);
    const v = [-90 - 130 * u, -300 - 300 * u];
    for (const k of [0, 1]) Q.push([P[i * 2 + k][0] - v[0] * DT * (k ? 0.75 : 1), P[i * 2 + k][1] - v[1] * DT * (k ? 0.8 : 1)]);
  }
  const cons = [];
  const link = (a, b, s) => cons.push([a, b, hypot(P[a][0] - P[b][0], P[a][1] - P[b][1]), s]);
  for (let i = 0; i < N; i++) {
    link(i * 2, i * 2 + 1, 0.8);
    if (i < N - 1) { link(i * 2, i * 2 + 2, 1); link(i * 2 + 1, i * 2 + 3, 1); link(i * 2, i * 2 + 3, 0.06); link(i * 2 + 1, i * 2 + 2, 0.06); }
    if (i < N - 2) { link(i * 2, i * 2 + 4, 0.012); }
  }
  cloth = [P.map((p) => [...p])];
  for (let s = 0; s < (DURATION + 0.2 - T.jolt) / DT; s++) {
    const t = T.jolt + s * DT;
    P.forEach((p, i) => {
      const drag = 0.9965, vx = (p[0] - Q[i][0]) * drag, vy = (p[1] - Q[i][1]) * drag;
      Q[i] = [p[0], p[1]];
      p[0] += vx; p[1] += vy + 3300 * DT * DT;
    });
    const slip = EASE.io(prog(t, 1.2, 1.75)); // 体が抜けたぶん、たるみが縮む
    if (t < 1.18) { // 体に押し上げられる
      const m = solve(t);
      for (let i = 0; i < N; i++) for (const lg of [m.lL, m.lR]) {
        const p = P[i * 2], a = lg[2], b = m.pel, k = (p[0] - a[0]) / (b[0] - a[0] || 1);
        if (k < -0.15 || k > 1.25) continue;
        const y = mix(a[1], b[1], clamp(k)) - 38;
        if (p[1] > y && p[1] < y + 130) { const o = p[1]; p[1] = mix(o, y, 0.55); Q[i * 2][1] = max(Q[i * 2][1], 0) + (p[1] - o) * (0.42 + 0.1 * i / N); }
      }
      P.forEach((p, i) => { // 上がりすぎないよう、中央がふくらむ速さに抑える
        const u = (i >> 1) / (N - 1), v = (760 + 520 * sin(PI * clamp(u * 0.9 + 0.12))) * (i % 2 ? 0.82 : 1) * DT;
        Q[i][1] = min(Q[i][1], p[1] + v);
      });
    }
    for (let k = 0; k < 14; k++) {
      for (const [a, b, l0, st] of cons) {
        const l = b === a + 1 && a % 2 === 0 ? mix(l0, 74, slip) : l0;
        const A = P[a], B = P[b], dx = B[0] - A[0], dy = B[1] - A[1], d = hypot(dx, dy) || 1, f = (d - l) / d * 0.5 * st;
        A[0] += dx * f; A[1] += dy * f; B[0] -= dx * f; B[1] -= dy * f;
      }
      P.forEach((p, i) => {
        const top = i % 2 === 0, onBed = p[0] > 872 && p[0] < 1520;
        const fl = onBed ? (top ? BED - 12 + bedDip(p[0], t) : 768) : FLOOR - (top ? 26 : 6);
        if (p[1] > fl && !(p[1] > fl + 60)) { p[1] = fl; Q[i][0] = mix(Q[i][0], p[0], 0.25); }
        if (p[1] > FLOOR - 6) p[1] = FLOOR - 6;
        if (p[1] > 640 && p[0] < 916) p[0] = 916; // 足もとの板で止まる
      });
    }
    cloth.push(P.map((p) => [...p]));
  }
}
function curve(ctx, pts, start) {
  if (start) ctx.moveTo(...pts[0]); else ctx.lineTo(...pts[0]);
  for (let i = 1; i < pts.length - 1; i++) ctx.quadraticCurveTo(...pts[i], (pts[i][0] + pts[i + 1][0]) / 2, (pts[i][1] + pts[i + 1][1]) / 2);
  ctx.lineTo(...pts[pts.length - 1]);
}
function blanketPoints(t) {
  let P;
  if (t <= T.jolt) P = [...Array(N).keys()].flatMap((i) => blanketRest(i, t));
  else {
    if (!cloth) simulate();
    const f = (t - T.jolt) / DT, i = min(cloth.length - 2, floor(f)), r = clamp(f - i);
    P = cloth[i].map((p, k) => [mix(p[0], cloth[i + 1][k][0], r), mix(p[1], cloth[i + 1][k][1], r)]);
  }
  const top = [], bot = [];
  for (let i = 0; i < N; i++) { top.push(P[i * 2]); bot.push(P[i * 2 + 1]); }
  return [top, bot];
}
function drawBlanket(ctx, t) {
  const [top, bot] = blanketPoints(t);
  const band = (a, b, col, lw) => {
    ctx.beginPath(); curve(ctx, top.slice(a, b), true); curve(ctx, bot.slice(a, b).reverse(), false); ctx.closePath();
    ctx.fillStyle = col; ctx.strokeStyle = col; ctx.lineWidth = lw; ctx.lineJoin = 'round'; ctx.fill(); ctx.stroke();
  };
  band(0, N, C.mid, 18);
  ctx.save(); ctx.lineCap = 'round'; ctx.strokeStyle = C.line; ctx.lineWidth = 5;
  for (const i of [4, 8, 12, 16]) { ctx.beginPath(); ctx.moveTo(mix(top[i][0], bot[i][0], 0.12), mix(top[i][1], bot[i][1], 0.12)); ctx.lineTo(mix(top[i][0], bot[i][0], 0.88), mix(top[i][1], bot[i][1], 0.88)); ctx.stroke(); }
  ctx.restore();
  band(N - 4, N, C.pale, 18);
}
function rr(ctx, x, y, w, h, r) { ctx.beginPath(); ctx.roundRect(x, y, w, h, r); }
function drawBed(ctx, t) {
  ctx.fillStyle = C.dark;
  rr(ctx, 1508, 556, 34, FLOOR - 556, [16, 16, 0, 0]); ctx.fill();
  // マットレス (踏むと沈む)
  ctx.beginPath(); ctx.moveTo(892, 784); ctx.lineTo(892, BED + 18); ctx.quadraticCurveTo(892, BED, 910, BED);
  for (let x = 916; x <= 1500; x += 8) ctx.lineTo(x, BED + bedDip(x, t));
  ctx.quadraticCurveTo(1512, BED, 1512, BED + 18); ctx.lineTo(1512, 784); ctx.closePath();
  ctx.fillStyle = C.white; ctx.fill(); ctx.lineWidth = 5; ctx.strokeStyle = C.line; ctx.lineJoin = 'round'; ctx.stroke();
  ctx.beginPath(); ctx.lineWidth = 4; for (let x = 910; x <= 1494; x += 8) ctx.lineTo(x, 734 + bedDip(x, t) * 0.45); ctx.stroke();
  ctx.fillStyle = C.main; ctx.fillRect(885, 780, 640, 46);
  ctx.fillStyle = C.dark; rr(ctx, 868, 646, 32, FLOOR - 646, [16, 16, 0, 0]); ctx.fill();
  // 枕 (飛び起きたはずみで跳ねる)
  const k = t > T.jolt ? prog(t, T.jolt, T.land1) : 0, hop = 4 * k * (1 - k) * 70;
  const push = 14 * EASE.io(prog(t, T.jolt, T.land1)), sq = 1 - 0.14 * spring(t, T.land1, 5, 9) - 0.18 * (1 - prog(t, T.jolt, 1.16));
  ctx.save(); ctx.translate(1436 + push * 1.4, BED - 2 - hop); ctx.rotate(rad(-4 + 26 * sin(k * PI) - 6 * prog(t, T.jolt, T.land1))); ctx.scale(2 - sq, sq);
  ctx.beginPath(); ctx.moveTo(-58, -4); ctx.bezierCurveTo(-78, -30, -62, -54, -40, -46); ctx.quadraticCurveTo(0, -56, 42, -48); ctx.bezierCurveTo(66, -54, 78, -26, 58, -4); ctx.quadraticCurveTo(0, 4, -58, -4); ctx.closePath();
  ctx.fillStyle = C.pale; ctx.fill(); ctx.strokeStyle = C.line; ctx.lineWidth = 5; ctx.stroke(); ctx.restore();
}

// ---------- 目覚まし時計 ----------
const KX = 1652, KY = 700, KR = 60;
const ringing = (t) => t >= T.ring && t < T.slam;
function clockState(t) {
  let x = KX, hop = 0, rot = 0, sx = 1, sy = 1;
  if (t > T.ring - 0.1 && t < T.ring) { const a = EASE.io(prog(t, T.ring - 0.1, T.ring - 0.02)); sy = 1 - 0.2 * a; sx = 1 + 0.14 * a; }
  if (ringing(t)) {
    const k = t - T.ring, open = exp(-k * 14);
    rot = sin(k * 2 * PI * 14.5) * 10; x += sin(k * 2 * PI * 7.25) * 7;
    hop = abs(sin(k * PI * 6.2)) * (16 + 30 * exp(-k * 5));
    sy = 1 + 0.32 * open + 0.05 * sin(k * 2 * PI * 12); sx = 1 / sy;
    const near = prog(t, 2.4, 2.48); rot *= 1 - near * 0.6; hop *= 1 - near;
  }
  if (t >= T.slam) {
    const held = 1 - prog(t, 2.84, 2.87);
    if (held > 0) { sy = 0.62 - 0.17 * (1 - prog(t, T.slam + 0.07, T.slam + 0.2)); sx = 1.24 + 0.14 * (1 - prog(t, T.slam + 0.07, T.slam + 0.2)); sy = mix(1, sy, held); sx = mix(1, sx, held); }
    const s = spring(t, 2.86, 6, 7); sy += s * 0.3; sx -= s * 0.2; rot = -spring(t, 2.86, 3, 5) * 9;
  }
  return { x, hop, rot, sx, sy };
}
function drawClock(ctx, t) {
  const s = clockState(t), table = standBounce(t);
  ctx.save(); ctx.translate(s.x, KY + table - s.hop); ctx.rotate(rad(s.rot)); ctx.scale(s.sx, s.sy);
  const cy = -KR - 12;
  ctx.strokeStyle = C.black; ctx.fillStyle = C.black; ctx.lineCap = 'round';
  ctx.lineWidth = 13; for (const d of [-1, 1]) { ctx.beginPath(); ctx.moveTo(d * 30, cy + 44); ctx.lineTo(d * 43, -7); ctx.stroke(); }
  ctx.lineWidth = 9; ctx.beginPath(); ctx.moveTo(0, cy - 50); ctx.lineTo(0, cy - 78); ctx.stroke();
  const on = ringing(t);
  for (const d of [-1, 1]) { // ベル
    ctx.save(); ctx.translate(d * 38, cy - 50); ctx.rotate(rad(d * 36 + (on ? sin(t * 180 + d) * 5 : 0)));
    ctx.beginPath(); ctx.arc(0, 0, 27, PI, 0); ctx.closePath(); ctx.fill(); ctx.lineWidth = 5; ctx.lineJoin = 'round'; ctx.stroke();
    ctx.beginPath(); ctx.arc(0, -29, 6, 0, 2 * PI); ctx.fill(); ctx.restore();
  }
  ctx.save(); ctx.translate(0, cy - 56); ctx.rotate(rad(on ? sin((t - T.ring) * 2 * PI * 14.5) * 24 : 0)); // ハンマー
  ctx.lineWidth = 7; ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(0, -28); ctx.stroke(); rr(ctx, -13, -40, 26, 15, 6); ctx.fill(); ctx.restore();
  ctx.beginPath(); ctx.arc(0, cy, KR, 0, 2 * PI); ctx.fill();
  ctx.fillStyle = C.white; ctx.beginPath(); ctx.arc(0, cy, KR - 13, 0, 2 * PI); ctx.fill();
  ctx.fillStyle = C.black; ctx.strokeStyle = C.black;
  for (let i = 0; i < 12; i++) { ctx.save(); ctx.translate(0, cy); ctx.rotate(i * PI / 6); const b = i % 3 === 0; ctx.fillRect(b ? -2.5 : -1.5, -42, b ? 5 : 3, b ? 9 : 5); ctx.restore(); }
  // 6:59 → 7:00
  const tk = EASE.back(prog(t, T.tick, T.tick + 0.07));
  const needle = (a, l, w, col) => { ctx.save(); ctx.translate(0, cy); ctx.rotate(rad(a)); ctx.strokeStyle = col; ctx.lineWidth = w; ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(0, -l); ctx.stroke(); ctx.restore(); };
  needle(207 + 3 * tk, 22, 7, C.black); needle(-12 + 12 * tk, 33, 5.5, C.black);
  const sec = -24 + 12 * EASE.back(prog(t, 0.36, 0.42)) + 12 * tk; needle(sec, 36, 3, C.main);
  ctx.fillStyle = C.main; ctx.beginPath(); ctx.arc(0, cy, 6, 0, 2 * PI); ctx.fill();
  ctx.restore();
}
function standBounce(t) { return 12 * exp(-max(0, t - T.slam) * 16) * (t >= T.slam ? 1 : 0) + (ringing(t) ? sin(t * 2 * PI * 14.5) * 1.6 : 0); }
function drawStand(ctx, t) {
  const b = standBounce(t);
  ctx.fillStyle = C.dark; for (const x of [1580, 1706]) ctx.fillRect(x, 850, 18, FLOOR - 850);
  ctx.fillStyle = C.main; rr(ctx, 1570, KY + b + 12, 164, 854 - KY - b - 12, 8); ctx.fill();
  ctx.fillStyle = C.dark; rr(ctx, 1556, KY + b, 192, 20, 10); ctx.fill();
  const j = ringing(t) ? 3 + 3 * sin(t * 2 * PI * 14.5) : 0;
  ctx.strokeStyle = C.white; ctx.lineWidth = 5; ctx.lineJoin = 'round';
  rr(ctx, 1586, 738 + b * 0.7 + j * 0.3, 132, 46, 7); ctx.stroke(); rr(ctx, 1586, 795 + b * 0.4, 132, 46, 7); ctx.stroke();
  ctx.fillStyle = C.white; for (const y of [761 + b * 0.7 + j * 0.3, 818 + b * 0.4]) { ctx.beginPath(); ctx.arc(1652, y, 7, 0, 2 * PI); ctx.fill(); }
}

// ---------- 部屋 ----------
const WX = 560, WY = 420, WW = 500, WH = 440;
function cloud(ctx, x, y, s) {
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.beginPath();
  ctx.moveTo(-82, 0); ctx.arc(-82, -20, 20, PI / 2, PI * 1.45); ctx.arc(-34, -46, 30, PI * 1.05, PI * 1.72); ctx.arc(20, -56, 40, PI * 1.12, PI * 1.9); ctx.arc(76, -24, 24, PI * 1.45, PI * 0.5); ctx.closePath();
  ctx.lineWidth = 5 / s; ctx.strokeStyle = C.line; ctx.lineJoin = 'round'; ctx.fillStyle = C.white; ctx.fill(); ctx.stroke(); ctx.restore();
}
function drawWindow(ctx, t) {
  const day = EASE.io(prog(t, 3.5, 4.25)), up = EASE.back(prog(t, T.sun - 0.15, T.sun + 0.38));
  ctx.save(); rr(ctx, WX - WW / 2, WY - WH / 2, WW, WH, 18); ctx.save(); ctx.clip();
  ctx.fillStyle = '#dfe9e2'; ctx.fillRect(WX - 300, WY - 300, 600, 600);
  ctx.globalAlpha = day; ctx.fillStyle = C.white; ctx.fillRect(WX - 300, WY - 300, 600, 600); ctx.globalAlpha = 1;
  const sy = mix(700, 392, up) - 6 * prog(t, 4.3, DURATION);
  ctx.save(); ctx.translate(WX, sy); ctx.fillStyle = '#e6f4e9';
  const rays = EASE.out3(prog(t, T.sun, T.sun + 0.5));
  ctx.rotate((t - T.sun) * 0.28);
  for (let i = 0; i < 16; i++) { ctx.rotate(PI / 8); ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(-66 * rays, -620 * rays); ctx.lineTo(66 * rays, -620 * rays); ctx.fill(); }
  ctx.fillStyle = '#b9dfc3'; ctx.beginPath(); ctx.arc(0, 0, 132, 0, 2 * PI); ctx.fill(); ctx.restore();
  const d = t * 9;
  cloud(ctx, WX - 158 + d, WY - 92, 0.86); cloud(ctx, WX + 158 + d * 0.6, WY - 128, 0.62); cloud(ctx, WX + 196 - d * 0.5, WY + 40, 0.9);
  // 遠くの街
  ctx.fillStyle = C.g2; for (const [x, y, w] of [[-250, 122, 74], [-176, 84, 56], [-120, 140, 88], [-32, 110, 60], [28, 150, 72], [100, 74, 52], [152, 126, 100]]) ctx.fillRect(WX + x, WY + y, w + 1, 200);
  // 小鳥
  const b = prog(t, 4.0, DURATION);
  if (b > 0) for (let i = 0; i < 3; i++) {
    const bx = WX - 300 + b * 560 - i * 52, by = WY - 40 - b * 120 + (i % 2) * 34, f = sin(t * 2 * PI * 4 + i) * 9;
    ctx.strokeStyle = C.main; ctx.lineWidth = 6; ctx.lineCap = 'round'; ctx.lineJoin = 'round'; ctx.beginPath(); ctx.moveTo(bx - 17, by - f); ctx.quadraticCurveTo(bx - 7, by - 7, bx, by + 3); ctx.quadraticCurveTo(bx + 7, by - 7, bx + 17, by - f); ctx.stroke();
  }
  ctx.restore();
  rr(ctx, WX - WW / 2, WY - WH / 2, WW, WH, 18); ctx.lineWidth = 16; ctx.strokeStyle = C.g3; ctx.stroke();
  ctx.lineWidth = 9; ctx.beginPath(); ctx.moveTo(WX, WY - WH / 2); ctx.lineTo(WX, WY + WH / 2); ctx.moveTo(WX - WW / 2, WY + 12); ctx.lineTo(WX + WW / 2, WY + 12); ctx.stroke();
  ctx.fillStyle = C.g3; rr(ctx, WX - WW / 2 - 34, WY + WH / 2 + 2, WW + 68, 24, 10); ctx.fill();
  // カーテン (朝日で開く)
  ctx.fillStyle = '#dedede'; rr(ctx, WX - WW / 2 - 70, WY - WH / 2 - 44, WW + 140, 14, 7); ctx.fill();
  const open = EASE.io3(prog(t, 3.62, 4.08)) , cw = mix(236, 74, open) + spring(t, 4.05, 2.2, 5) * 8;
  for (const s of [-1, 1]) {
    const x0 = WX + s * (WW / 2 + 52), top = WY - WH / 2 - 34, bot = WY + WH / 2 + 52, n = 5;
    ctx.beginPath(); ctx.moveTo(x0, top); ctx.lineTo(x0, bot);
    const sway = -s * 16 * sin(open * PI);
    for (let i = 0; i < n; i++) { const a = x0 - s * cw * (i / n) , e = x0 - s * cw * ((i + 1) / n); ctx.quadraticCurveTo((a + e) / 2 + sway, bot + 15, e + sway, bot); }
    ctx.lineTo(x0 - s * cw, top); ctx.closePath(); ctx.fillStyle = '#e9efea'; ctx.fill();
    ctx.strokeStyle = '#d5ded7'; ctx.lineWidth = 5; ctx.lineCap = 'round';
    for (let i = 1; i < n; i++) { const a = x0 - s * cw * (i / n); ctx.beginPath(); ctx.moveTo(a, top + 26); ctx.lineTo(a + sway * 0.8, bot - 14); ctx.stroke(); }
  }
  ctx.restore();
}
function drawRoom(ctx, t) {
  ctx.fillStyle = C.wall; ctx.fillRect(-1200, -800, 4600, 2400);
  // 壁の面分け
  ctx.fillStyle = '#f1f1f1'; for (let x = -1160; x < 3200; x += 160) ctx.fillRect(x, -800, 80, 2400);
  // アラームの波紋が壁を走る
  if (t > T.ring && t < T.slam + 0.4) {
    ctx.save(); ctx.lineWidth = 26;
    for (let i = 0; i < 9; i++) {
      const t0 = T.ring + i * 0.18; if (t0 > T.slam) break;
      const k = (t - t0) / 0.75; if (k <= 0 || k >= 1) continue;
      ctx.globalAlpha = (1 - k) * 0.75; ctx.strokeStyle = '#cfe6d5'; ctx.beginPath(); ctx.arc(KX, 620, 90 + EASE.out(k) * 980, 0, 2 * PI); ctx.stroke();
    }
    ctx.restore();
  }
  const jit = (ringing(t) ? abs(sin(t * 2 * PI * 7)) * 5 : 0) + (t > T.slam ? abs(spring(t, T.slam, 5, 8)) * 16 : 0) + (t > T.land1 ? abs(spring(t, T.land1, 5, 9)) * 12 : 0);
  // 棚と小物
  ctx.fillStyle = C.g2;
  rr(ctx, 1010, 392, 330, 16, 6); ctx.fill(); ctx.fillRect(1050, 408, 12, 26); ctx.fillRect(1288, 408, 12, 26);
  const books = [[1034, 26, 92], [1064, 20, 78], [1088, 30, 100], [1122, 22, 84]];
  books.forEach(([x, w, h], i) => { rr(ctx, x, 392 - h - jit * (0.4 + 0.6 * rnd(i)), w, h, 4); ctx.fill(); });
  ctx.beginPath(); ctx.arc(1240, 344 - jit * 0.8, 38, 0, 2 * PI); ctx.fill(); ctx.fillRect(1214, 380 - jit * 0.8, 52, 12);
  // 額縁の山
  ctx.save(); ctx.translate(1652, 250); ctx.rotate(rad((ringing(t) ? sin(t * 2 * PI * 7) * 1.8 : 0) + spring(t, T.slam, 2.4, 3) * 7));
  ctx.lineWidth = 14; ctx.strokeStyle = C.g2; rr(ctx, -110, 0, 220, 160, 8); ctx.stroke();
  ctx.fillStyle = C.g2; ctx.beginPath(); ctx.moveTo(-92, 146); ctx.lineTo(-30, 56); ctx.lineTo(8, 108); ctx.lineTo(36, 76); ctx.lineTo(92, 146); ctx.fill(); ctx.beginPath(); ctx.arc(54, 42, 14, 0, 2 * PI); ctx.fill();
  ctx.lineWidth = 5; ctx.beginPath(); ctx.moveTo(-50, -6); ctx.lineTo(0, -44); ctx.lineTo(50, -6); ctx.stroke(); ctx.restore();
  drawWindow(ctx, t);
  // ドア・本棚・観葉植物
  ctx.fillStyle = C.g2; rr(ctx, 1900, 290, 290, FLOOR - 290, [12, 12, 0, 0]); ctx.fill();
  ctx.fillStyle = C.wall; rr(ctx, 1932, 326, 226, 220, 8); ctx.fill(); rr(ctx, 1932, 578, 226, 262, 8); ctx.fill(); ctx.fillStyle = C.g3; ctx.beginPath(); ctx.arc(1920, 600, 11, 0, 2 * PI); ctx.fill();
  ctx.fillStyle = C.g2; rr(ctx, -330, 330, 340, FLOOR - 330, [10, 10, 0, 0]); ctx.fill();
  ctx.fillStyle = C.wall; for (const y of [360, 520, 680]) ctx.fillRect(-304, y, 288, 134);
  ctx.fillStyle = C.g2; for (let r = 0; r < 3; r++) for (let i = 0; i < 9; i++) { const h = 74 + rnd(r * 9 + i) * 44; if (rnd(i * 3 + r) > 0.16) ctx.fillRect(-298 + i * 31, 494 + r * 160 - h, 26, h); }
  // 灰色の腰壁 (手前の帯)
  ctx.fillStyle = C.g3; ctx.fillRect(-1200, 800, 4600, 90);
  ctx.save(); ctx.translate(140, FLOOR); ctx.fillStyle = '#c3c3c3';
  for (const [a, l] of [[-58, 150], [-30, 200], [-4, 224], [24, 196], [54, 148]]) { ctx.save(); ctx.translate(0, -96); ctx.rotate(rad(a + sin(t * 2 + a) * 1.5)); ctx.beginPath(); ctx.moveTo(0, 0); ctx.bezierCurveTo(-46, -l * 0.45, -26, -l * 0.8, 0, -l); ctx.bezierCurveTo(26, -l * 0.8, 46, -l * 0.45, 0, 0); ctx.fill(); ctx.restore(); }
  ctx.beginPath(); ctx.moveTo(-56, -108); ctx.lineTo(56, -108); ctx.lineTo(40, 0); ctx.lineTo(-40, 0); ctx.closePath(); ctx.fillStyle = '#b5b5b5'; ctx.fill(); ctx.restore();
}
function drawGround(ctx) {
  ctx.fillStyle = C.main; ctx.fillRect(-1200, FLOOR, 4600, 70);
  ctx.fillStyle = C.dark; ctx.fillRect(-1200, FLOOR + 66, 4600, 900);
  for (let x = -1200; x < 3400; x += 104) { ctx.beginPath(); ctx.arc(x, FLOOR + 68, 31, PI, 0); ctx.fill(); }
}

// ---------- 効果 ----------
function star(ctx, n, r1, r2, seed) { ctx.beginPath(); for (let i = 0; i < n * 2; i++) { const a = i * PI / n - PI / 2, r = (i % 2 ? r2 : r1) * (i % 2 ? 1 : 0.78 + 0.4 * rnd(i + seed)); ctx.lineTo(cos(a) * r, sin(a) * r); } ctx.closePath(); }
function drop(ctx, x, y, a, s) { ctx.save(); ctx.translate(x, y); ctx.rotate(a); ctx.scale(s, s); ctx.beginPath(); ctx.moveTo(0, 30); ctx.bezierCurveTo(-5, 10, -15, 2, -15, -12); ctx.arc(0, -12, 15, PI, 0); ctx.bezierCurveTo(15, 2, 5, 10, 0, 30); ctx.fill(); ctx.restore(); }
function backFx(ctx, t) {
  // 腕の残像
  const a1 = mix(-150, 22, EASE.in(prog(t, T.slam - 0.04, T.slam))), a0 = mix(-150, 22, EASE.out(prog(t, T.slam - 0.01, T.slam + 0.09)));
  if (a1 - a0 > 2) {
    const cx = 1546, cy = 505, R = 186; ctx.fillStyle = C.mid; ctx.beginPath();
    for (let i = 0; i <= 30; i++) { const a = rad(mix(a0, a1, i / 30)); ctx.lineTo(cx + cos(a) * R, cy + sin(a) * R); }
    for (let i = 30; i >= 0; i--) { const a = rad(mix(a0, a1, i / 30)), q = R - 58 * i / 30; ctx.lineTo(cx + cos(a) * q, cy + sin(a) * q); }
    ctx.fill();
  }
  // 宙返りの軌跡
  const k = prog(t, T.leap, T.land2 + 0.16);
  if (k > 0 && k < 1) {
    ctx.save(); ctx.strokeStyle = C.mid; ctx.lineCap = 'round'; ctx.lineJoin = 'round';
    const at = (u) => { const f = flight(mix(T.leap + 0.002, T.land2 - 0.002, clamp(u))); return [f[0], f[1] - 40]; };
    const head = prog(t, T.leap + 0.05, T.land2 - 0.02), tail = EASE.in(prog(t, T.leap + 0.16, T.land2 + 0.16));
    for (const [o, w, d] of [[-46, 7, 0.10], [0, 13, 0], [46, 7, 0.06]]) {
      const a = min(0.97, tail + d), b = min(0.97, head - 0.05); if (b - a < 0.03) continue;
      const L = [], M = []; // 後ろほど細い
      for (let i = 0; i <= 26; i++) { const u = mix(a, b, i / 26), p = at(u), n = at(u + 0.01), tx = n[0] - p[0], ty = n[1] - p[1], l = hypot(tx, ty) || 1, h = w * i / 26; L.push([p[0] - ty / l * (o + h), p[1] + tx / l * (o + h)]); M.push([p[0] - ty / l * (o - h), p[1] + tx / l * (o - h)]); }
      ctx.fillStyle = C.mid; ctx.beginPath(); for (const p of L.concat(M.reverse())) ctx.lineTo(...p); ctx.fill();
    }
    ctx.restore();
  }
}
function frontFx(ctx, t, man) {
  // Z
  ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  for (let i = -2; i < 3; i++) {
    const t0 = i * 0.42 + 0.1, k = (t - t0) / 1.25; if (k <= 0 || k >= 1) continue;
    const pop = prog(t, T.ring, T.ring + 0.13); if (pop >= 1) continue;
    const s = EASE.out(min(1, k * 1.6)) * (0.55 + k * 0.9) * (1 + pop * 0.9), x = 1470 + k * 82 + sin(k * 6 + i) * 16, y = 600 - k * 235;
    ctx.save(); ctx.translate(x, y); ctx.rotate(rad(-10 + sin(k * 5) * 10)); ctx.scale(s, s);
    ctx.globalAlpha = min(1, (1 - k) * 4) * (1 - pop); ctx.strokeStyle = C.main; ctx.lineWidth = 11; ctx.beginPath(); ctx.moveTo(-19, -21); ctx.lineTo(19, -21); ctx.lineTo(-19, 21); ctx.lineTo(19, 21); ctx.stroke(); ctx.restore();
  }
  // ベルの音 (稲妻形の線)
  if (ringing(t)) {
    const k = t - T.ring, st = floor(k * 14.5);
    ctx.save(); ctx.translate(KX, 610); ctx.strokeStyle = C.black;
    for (let i = 0; i < 7; i++) {
      const a = rad(-78 + i * 26 + (rnd(st + i) - 0.5) * 8), p = (k * 4.2 + rnd(i) * 0.4) % 1, r = 112 + p * 58, l = 46 * sin(PI * clamp(p * 0.9 + 0.1));
      ctx.save(); ctx.rotate(a); ctx.lineWidth = 9 * (1 - p * 0.5); ctx.beginPath(); ctx.moveTo(0, -r); ctx.lineTo(8, -r - l * 0.36); ctx.lineTo(-8, -r - l * 0.62); ctx.lineTo(0, -r - l); ctx.stroke(); ctx.restore();
    }
    ctx.restore();
  }
  // 飛び起きた瞬間の集中線と汗
  const j = prog(t, T.jolt, T.jolt + 0.3);
  if (j > 0 && j < 1) {
    ctx.save(); ctx.translate(1250, 640); ctx.strokeStyle = C.main;
    for (let i = 0; i < 9; i++) { const a = rad(-72 + i * 18), r0 = 130 + EASE.out3(j) * 230, l = 90 * (1 - j) * (0.6 + rnd(i) * 0.7); ctx.lineWidth = 12 * (1 - j); ctx.beginPath(); ctx.moveTo(sin(a) * r0 * 1.35, -cos(a) * r0); ctx.lineTo(sin(a) * (r0 + l) * 1.35, -cos(a) * (r0 + l)); ctx.stroke(); }
    ctx.restore();
  }
  ctx.fillStyle = C.main;
  for (const i of [0, 1, 3, 4]) {
    const k = prog(t, 1.26 + (i % 3) * 0.03, 1.74 + (i % 3) * 0.03); if (k <= 0 || k >= 1) continue;
    const s = i < 3 ? -1 : 1, a = rad(s * (20 + (i % 3) * 26)), r = 62 + EASE.out3(k) * (48 + 20 * (i % 2)), sc = sin(PI * min(1, k * 1.25 + 0.12)) * 0.95;
    if (sc > 0) drop(ctx, man.head[0] + sin(a) * r, man.head[1] - cos(a) * r + k * k * 40, a, sc);
  }
  // うるさい! (いらいらの線)
  const irk = prog(t, 1.94, 2.0) * (1 - prog(t, 2.26, 2.33));
  if (irk > 0) { ctx.save(); ctx.translate(man.head[0], man.head[1]); ctx.strokeStyle = C.main; ctx.lineWidth = 9; const f = floor(t * 12) % 2; for (let i = -1; i <= 1; i++) { ctx.save(); ctx.rotate(rad(i * 27 + f * 7 - 3)); ctx.beginPath(); ctx.moveTo(0, -66); ctx.lineTo(0, -66 - 32 * irk); ctx.stroke(); ctx.restore(); } ctx.restore(); }
  // 着地の土ぼこり
  const puff = (t0, cx, cy, col, amp) => { const k = prog(t, t0, t0 + 0.42); if (k <= 0 || k >= 1) return; ctx.fillStyle = col; for (let i = 0; i < 10; i++) { const s = i % 2 ? 1 : -1, e = EASE.out3(k), x = cx + s * (56 + e * amp * (0.45 + rnd(i) * 0.8)), y = cy - 12 - e * 52 * rnd(i + 5), r = (15 + 13 * rnd(i + 9)) * (1 - EASE.in(k)); ctx.beginPath(); ctx.arc(x, y, r, 0, 2 * PI); ctx.fill(); } };
  puff(T.land2, 560, FLOOR, C.mid, 190); puff(T.land1, 1403, BED, C.mid, 130); puff(T.leap - 0.02, 1403, BED, C.mid, 90);
  // 朝のきらめき
  for (let i = 0; i < 5; i++) {
    const t0 = 4.2 + i * 0.09, k = prog(t, t0, t0 + 0.5); if (k <= 0 || k >= 1) continue;
    const [x, y] = [[318, 560], [806, 516], [842, 300], [286, 330], [758, 700]][i], r = 34 * sin(PI * k);
    ctx.save(); ctx.translate(x, y); ctx.rotate(k * 0.6); ctx.fillStyle = C.main; ctx.beginPath(); for (let q = 0; q < 4; q++) { const a = q * PI / 2; ctx.lineTo(cos(a) * r, sin(a) * r); ctx.quadraticCurveTo(0, 0, cos(a + PI / 2) * r, sin(a + PI / 2) * r); } ctx.fill(); ctx.restore();
  }
}
function impactFx(ctx, t) {
  const k = prog(t, T.slam, T.slam + 0.3); if (t < T.slam || k >= 1) return;
  const y = 632;
  ctx.save(); ctx.translate(KX, y);
  if (t < T.slam + 4.99 / FPS) { const f = t < T.slam + 1.99 / FPS; const s = 1 + (t - T.slam) * 3; ctx.scale(s, s); ctx.fillStyle = C.black; star(ctx, 13, 270, 128, f ? 1 : 9); ctx.fill(); ctx.fillStyle = C.white; star(ctx, 13, 226, 104, f ? 1 : 9); ctx.fill(); }
  ctx.restore();
}
function impactLines(ctx, t) {
  const k = prog(t, T.slam + 0.03, T.slam + 0.24); if (k <= 0 || k >= 1) return;
  ctx.save(); ctx.translate(KX, 632); ctx.strokeStyle = C.black; ctx.lineCap = 'round';
  for (let i = 0; i < 12; i++) { const a = rad(-105 + i * 19), r = 150 + EASE.out3(k) * 150, l = 70 * (1 - k) * (0.6 + 0.8 * rnd(i)); ctx.lineWidth = 12 * (1 - k); ctx.beginPath(); ctx.moveTo(sin(a) * r, -cos(a) * r); ctx.lineTo(sin(a) * (r + l), -cos(a) * (r + l)); ctx.stroke(); }
  ctx.restore();
}

// ---------- カメラ ----------
const cam = tracks([
  [0, { x: 1392, y: 612, z: 1.34 }], [0.98, { x: 1400, y: 612, z: 1.4 }, 'lin'],
  [1.06, { x: 1420, y: 610, z: 1.46 }, 'out'], [1.32, { x: 1400, y: 478, z: 1.09 }, 'out3'], [1.55, { x: 1412, y: 482, z: 1.1 }],
  [1.8, { x: 1440, y: 566, z: 1.26 }], [2.36, { x: 1462, y: 560, z: 1.33 }], [T.slam, { x: 1500, y: 570, z: 1.4 }, 'in'], [2.82, { x: 1500, y: 572, z: 1.42 }, 'lin'],
  [3.08, { x: 1370, y: 560, z: 1.24 }], [3.4, { x: 960, y: 520, z: 1.09 }, 'io'], [3.7, { x: 690, y: 566, z: 1.16 }, 'out'],
  [4.2, { x: 616, y: 574, z: 1.2 }], [DURATION, { x: 606, y: 580, z: 1.27 }, 'out'],
]);
function shake(t) {
  let x = 0, y = 0;
  if (ringing(t)) { const a = 2 + 9 * exp(-(t - T.ring) * 7); x += sin(t * 2 * PI * 14) * a; y += cos(t * 2 * PI * 11.3) * a * 0.7; }
  y += spring(t, T.land1, 7, 11) * 14 + spring(t, T.slam, 11, 11) * 26 + spring(t, T.land2, 7, 11) * 18;
  x += spring(t, T.slam, 13, 12) * 14;
  return [x, y];
}

export function draw(ctx, t) {
  t = clamp(t, 0, DURATION);
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1;
  const z = cam('z', t), [sx, sy] = shake(t);
  ctx.translate(W / 2 + sx, H / 2 + sy); ctx.scale(z, z); ctx.translate(-cam('x', t), -cam('y', t));
  drawRoom(ctx, t);
  backFx(ctx, t);
  drawGround(ctx);
  drawBed(ctx, t);
  drawStand(ctx, t);
  impactFx(ctx, t);
  drawClock(ctx, t);
  const man = drawMan(ctx, t);
  drawBlanket(ctx, t);
  frontFx(ctx, t, man);
  impactLines(ctx, t);
  // 朝日が昇ると部屋が明るくなる
  const day = EASE.io(prog(t, 3.66, 4.25));
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  const dim = 1 - 0.74 * EASE.out(prog(t, T.ring, T.ring + 0.1)) - 0.26 * day;
  if (dim > 0) { ctx.save(); ctx.globalCompositeOperation = 'multiply'; ctx.globalAlpha = dim; ctx.fillStyle = '#b9cdbf'; ctx.fillRect(0, 0, W, H); ctx.restore(); }
  const v = ctx.createRadialGradient(W / 2, H * 0.48, H * 0.5, W / 2, H * 0.5, W * 0.64); v.addColorStop(0, 'rgba(10,40,20,0)'); v.addColorStop(1, `rgba(10,40,20,${0.2 + 0.12 * dim})`);
  ctx.fillStyle = v; ctx.fillRect(0, 0, W, H);
}

// YMM4 への書き出し (ymm4/) で使う部品
export const parts = {
  C, FLOOR, BED, KX, KY, KR, WX, WY, WW, WH, EASE, mix, prog, rad, clamp, spring, rnd,
  cam, shake, solve, flight, blanketPoints, bedDip, clockState, standBounce, ringing, cloud, drop, rr,
};

// scene.js のアニメを YMM4 のアイテム (図形) の一覧に分解する。座標は scene.js のワールド座標。
import { parts as p, T, FPS, DURATION } from '../scene.js';
import { vectorize, chain, capsule, ribbon } from '../../lib/shapes.js';
const { C, FLOOR, BED, KX, KY, KR, WX, WY, WW, WH, EASE, mix, prog, rad, clamp, spring, rnd, solve, flight, blanketPoints, bedDip, clockState, standBounce, ringing, cloud, drop, rr } = p;
const { sin, cos, PI, abs, min, max, hypot, floor } = Math;
export const END = Math.round(DURATION * FPS);
const JOLT = Math.ceil(T.jolt * FPS), LAND1 = Math.ceil(T.land1 * FPS), SLAM = T.slam * FPS, LEAP = Math.ceil(T.leap * FPS), LAND2 = Math.ceil(T.land2 * FPS), RING = T.ring * FPS;
const BG = '#f4f5f4';

export const images = {}; // 名前 → { box:[x,y,w,h], s:倍率, draw }
export const tracks = []; // 奥 → 手前。{ name, items:[…] }
const img = (name, box, draw, s = 2) => { images[name] = { box, s, draw }; };
const track = (name, ...items) => tracks.push({ name, items: items.flat(), free: /^(Z|音の波紋|小鳥|雲|汗|ほこり|きらめき)\d|^(ベルの音|飛び起きる線|いらいら|衝撃の線)/.test(name) });
const span = (a, b, o) => ({ start: Math.max(0, Math.round(a)), end: Math.min(END, Math.round(b)), ...o });
/** 場面ごとに分けて同じ部品を並べる */
const scenes = (cuts, f) => cuts.map(([n, a, b]) => span(a, b, { label: n, ...f(n, a, b) }));
const image = (file, at) => ({ kind: 'image', file, at: at || (() => ({})) });
const line = (color, at, o = {}) => ({ kind: 'line', color, at, ...o });
const q = (a, c, b, n) => Array.from({ length: n }, (_, i) => { const t = (i + 1) / n, u = 1 - t; return [u * u * a[0] + 2 * u * t * c[0] + t * t * b[0], u * u * a[1] + 2 * u * t * c[1] + t * t * b[1]]; });

// ---------- 窓の外 (壁の穴から見える) ----------
track('空 (夜明け前)', span(0, END, { kind: 'rect', color: '#dfe9e2', at: () => ({ x: WX, y: WY, w: WW + 20, h: WH + 20 }) }));
track('空 (朝)', span(210, END, { kind: 'rect', color: C.white, at: (t) => ({ x: WX, y: WY, w: WW + 20, h: WH + 20, o: 100 * EASE.io(prog(t, 3.5, 4.25)) }) }));
const sunY = (t) => mix(700, 392, EASE.back(prog(t, T.sun - 0.15, T.sun + 0.38))) - 6 * prog(t, 4.3, DURATION);
img('sunrays', [-620, -620, 1240, 1240], (c) => { c.fillStyle = '#e6f4e9'; for (let i = 0; i < 16; i++) { c.rotate(PI / 8); c.beginPath(); c.moveTo(0, 0); c.lineTo(-66, -620); c.lineTo(66, -620); c.fill(); } }, 1.5);
track('朝日の光', span(T.sun * FPS, END, image('sunrays', (t) => ({ x: WX, y: sunY(t), z: 100 * EASE.out3(prog(t, T.sun, T.sun + 0.5)), r: (t - T.sun) * 0.28 * 180 / PI }))));
track('朝日', span(228, END, { kind: 'circle', color: '#b9dfc3', at: (t) => ({ x: WX, y: sunY(t), d: 264 }) }));
[[-158, -92, 0.86, 9], [158, -128, 0.62, 5.4], [196, 40, 0.9, -4.5]].forEach(([x, y, s, v], i) => {
  img('cloud' + (i + 1), [-115 * s, -115 * s, 230 * s, 230 * s], (c) => cloud(c, 0, 50 * s, s));
  track('雲' + (i + 1), span(0, END, image('cloud' + (i + 1), (t) => ({ x: WX + x + v * t, y: WY + y - 50 * s }))));
});
img('city', [WX - 256, WY + 70, 512, 160], (c) => { c.fillStyle = C.g2; for (const [x, y, w] of [[-250, 122, 74], [-176, 84, 56], [-120, 140, 88], [-32, 110, 60], [28, 150, 72], [100, 74, 52], [152, 126, 100]]) c.fillRect(WX + x, WY + y, w + 1, 200); });
track('遠くの街', span(0, END, image('city')));
for (let i = 0; i < 3; i++) track('小鳥' + (i + 1), span(240, END, line(C.main, (t) => {
  const b = prog(t, 4, DURATION), f = sin(t * 2 * PI * 4 + i) * 9;
  return { x: WX - 300 + b * 560 - i * 52, y: WY - 40 - b * 120 + (i % 2) * 34, pts: [[-17, -f], ...q([-17, -f], [-7, -7], [0, 3], 4), ...q([0, 3], [7, -7], [17, -f], 4)], w: 6 };
})));

// ---------- 部屋 ----------
const X0 = -330, X1 = 2560, Y0 = -60;
const wl = WX - WW / 2, wr = WX + WW / 2, wt = WY - WH / 2, wb = WY + WH / 2, still = (color, pts) => span(0, END, line(color, () => ({ pts, w: 1 }), { fill: true, stroke: 'none' }));
track('壁 (窓の部分は穴)', still(C.wall, chain([[[X0, Y0], [X1, Y0], [X1, 900], [X0, 900]], [[wl, wt], [wl, wb], [wr, wb], [wr, wt]]])));
{ // 壁の縞。腰壁に隠れる下端 (窓の上は画面外の上端) でつないで 1 つの図形にする
  const low = [[X0, 890]], up = [[wl, Y0 - 10]];
  const tooth = (L, a, b, y, base) => L.push([a, base], [a, y], [b, y], [b, base]);
  for (let x = -360; x < X1; x += 160) {
    const cut = [max(x, X0), ...[wl, wr].filter((v) => v > x && v < x + 80), x + 80];
    for (let i = 0; i + 1 < cut.length; i++) { const [a, b] = [cut[i], cut[i + 1]], inWin = a >= wl && b <= wr; tooth(low, a, b, inWin ? wb : Y0, 880); if (inWin) tooth(up, a, b, wt, Y0); }
  }
  track('壁の縞', still('#f1f1f1', [...low, [X1, 890]])); track('壁の縞 (窓の上)', still('#f1f1f1', [...up, [wr, Y0 - 10]]));
}
for (let k = 0; k < 5; k++) track('音の波紋' + (k + 1), [k, k + 5].filter((i) => i < 9).map((i) => {
  const t0 = T.ring + i * 0.18, g = (t) => (t - t0) / 0.75;
  return span(t0 * FPS, (t0 + 0.75) * FPS, { kind: 'circle', color: '#cfe6d5', stroke: 26, at: (t) => ({ x: KX, y: 620, d: 2 * (103 + EASE.out(clamp(g(t))) * 980), o: 75 * (1 - clamp(g(t))) }) });
}));
const jit = (t) => (ringing(t) ? abs(sin(t * 2 * PI * 7)) * 5 : 0) + (t > T.slam ? abs(spring(t, T.slam, 5, 8)) * 16 : 0) + (t > T.land1 ? abs(spring(t, T.land1, 5, 9)) * 12 : 0);
img('shelf', [1000, 380, 350, 64], (c) => { c.fillStyle = C.g2; rr(c, 1010, 392, 330, 16, 6); c.fill(); c.fillRect(1050, 408, 12, 26); c.fillRect(1288, 408, 12, 26); });
img('books', [1026, 284, 126, 116], (c) => { c.fillStyle = C.g2; for (const [x, w, h] of [[1034, 26, 92], [1064, 20, 78], [1088, 30, 100], [1122, 22, 84]]) { rr(c, x, 392 - h, w, h, 4); c.fill(); } });
img('globe', [1196, 300, 88, 98], (c) => { c.fillStyle = C.g2; c.beginPath(); c.arc(1240, 344, 38, 0, 2 * PI); c.fill(); c.fillRect(1214, 380, 52, 12); });
const calm = [['眠り', 0, RING], ['アラーム', RING, SLAM], ['叩いた後', SLAM, END]];
track('棚', span(0, END, image('shelf')));
track('本', scenes(calm, () => image('books', (t) => ({ dy: -jit(t) * 0.7 }))));
track('置物', scenes(calm, () => image('globe', (t) => ({ dy: -jit(t) * 0.8 }))));
img('picture', [-125, -180, 250, 360], (c) => {
  c.lineWidth = 14; c.strokeStyle = C.g2; rr(c, -110, 0, 220, 160, 8); c.stroke();
  c.fillStyle = C.g2; c.beginPath(); c.moveTo(-92, 146); c.lineTo(-30, 56); c.lineTo(8, 108); c.lineTo(36, 76); c.lineTo(92, 146); c.fill(); c.beginPath(); c.arc(54, 42, 14, 0, 2 * PI); c.fill();
  c.lineWidth = 5; c.beginPath(); c.moveTo(-50, -6); c.lineTo(0, -44); c.lineTo(50, -6); c.stroke();
});
track('額縁', scenes(calm, () => image('picture', (t) => ({ x: 1652, y: 250, r: (ringing(t) ? sin(t * 2 * PI * 7) * 1.8 : 0) + spring(t, T.slam, 2.4, 3) * 7 }))));
img('window', [WX - 330, WY - WH / 2 - 52, 660, WH + 86], (c) => {
  c.strokeStyle = C.g3; rr(c, WX - WW / 2, WY - WH / 2, WW, WH, 18); c.lineWidth = 16; c.stroke();
  c.lineWidth = 9; c.beginPath(); c.moveTo(WX, WY - WH / 2); c.lineTo(WX, WY + WH / 2); c.moveTo(WX - WW / 2, WY + 12); c.lineTo(WX + WW / 2, WY + 12); c.stroke();
  c.fillStyle = C.g3; rr(c, WX - WW / 2 - 34, WY + WH / 2 + 2, WW + 68, 24, 10); c.fill();
  c.fillStyle = '#dedede'; rr(c, WX - WW / 2 - 70, WY - WH / 2 - 44, WW + 140, 14, 7); c.fill();
});
track('窓枠', span(0, END, image('window')));
const curtainW = (t) => mix(236, 74, EASE.io3(prog(t, 3.62, 4.08))) + spring(t, 4.05, 2.2, 5) * 8;
for (const s of [-1, 1]) {
  const x0 = WX + s * (WW / 2 + 52), top = WY - WH / 2 - 34, bot = WY + WH / 2 + 52, name = s < 0 ? 'curtain_left' : 'curtain_right';
  img(name, [min(x0, x0 - s * 236), top, 236, bot - top + 16], (c) => {
    c.beginPath(); c.moveTo(x0, top); c.lineTo(x0, bot);
    for (let i = 0; i < 5; i++) { const a = x0 - s * 236 * i / 5, e = x0 - s * 236 * (i + 1) / 5; c.quadraticCurveTo((a + e) / 2, bot + 15, e, bot); }
    c.lineTo(x0 - s * 236, top); c.closePath(); c.fillStyle = '#e9efea'; c.fill(); c.strokeStyle = '#d5ded7'; c.lineWidth = 5; c.lineCap = 'round';
    for (let i = 1; i < 5; i++) { const a = x0 - s * 236 * i / 5; c.beginPath(); c.moveTo(a, top + 26); c.lineTo(a, bot - 14); c.stroke(); }
  });
  track(s < 0 ? 'カーテン左' : 'カーテン右', span(0, 217, { label: '閉', ...image(name) }), span(217, END, { label: '開く', ...image(name, (t) => ({ dx: s * (236 - curtainW(t)) / 2, zx: 100 * curtainW(t) / 236 })) }));
}
img('furniture', [X0, 280, X1 - X0, 610], (c) => {
  c.fillStyle = C.g2; rr(c, 1900, 290, 290, FLOOR - 290, [12, 12, 0, 0]); c.fill(); rr(c, -330, 330, 340, FLOOR - 330, [10, 10, 0, 0]); c.fill();
  c.fillStyle = C.wall; rr(c, 1932, 326, 226, 220, 8); c.fill(); rr(c, 1932, 578, 226, 262, 8); c.fill(); for (const y of [360, 520, 680]) c.fillRect(-304, y, 288, 134);
  c.fillStyle = C.g2; for (let r = 0; r < 3; r++) for (let i = 0; i < 9; i++) { const h = 74 + rnd(r * 9 + i) * 44; if (rnd(i * 3 + r) > 0.16) c.fillRect(-298 + i * 31, 494 + r * 160 - h, 26, h); }
});
img('plant', [0, 540, 280, 350], (c) => {
  c.translate(140, FLOOR); c.fillStyle = '#c3c3c3';
  for (const [a, l] of [[-58, 150], [-30, 200], [-4, 224], [24, 196], [54, 148]]) { c.save(); c.translate(0, -96); c.rotate(rad(a)); c.beginPath(); c.moveTo(0, 0); c.bezierCurveTo(-46, -l * 0.45, -26, -l * 0.8, 0, -l); c.bezierCurveTo(26, -l * 0.8, 46, -l * 0.45, 0, 0); c.fill(); c.restore(); }
  c.beginPath(); c.moveTo(-56, -108); c.lineTo(56, -108); c.lineTo(40, 0); c.lineTo(-40, 0); c.closePath(); c.fillStyle = '#b5b5b5'; c.fill();
});
img('waist', [X0, 580, X1 - X0, 310], (c) => { c.fillStyle = C.g3; c.beginPath(); c.arc(1920, 600, 11, 0, 2 * PI); c.fill(); c.fillRect(X0, 800, X1 - X0, 90); });
track('ドアと本棚', span(0, END, image('furniture'))); track('腰壁とドアノブ', span(0, END, image('waist')));
track('観葉植物', span(0, END, image('plant')));

// ---------- 残像 ----------
track('腕の残像', span(147, 156, line(C.mid, (t) => {
  const a1 = mix(-150, 22, EASE.in(prog(t, T.slam - 0.04, T.slam))), a0 = min(a1, mix(-150, 22, EASE.out(prog(t, T.slam - 0.01, T.slam + 0.09)))), P = [];
  for (let i = 0; i <= 14; i++) { const a = rad(mix(a0, a1, i / 14)); P.push([1546 + cos(a) * 186, 505 + sin(a) * 186]); }
  for (let i = 14; i >= 0; i--) { const a = rad(mix(a0, a1, i / 14)), r = 186 - 58 * i / 14; P.push([1546 + cos(a) * r, 505 + sin(a) * r]); }
  return { pts: P, w: 1, o: a1 - a0 > 1 ? 100 : 0 };
}, { fill: true })));
[[-46, 7, 0.10], [0, 13, 0], [46, 7, 0.06]].forEach(([o, w, d], k) => track('宙返りの軌跡' + (k + 1), span(194, 230, line(C.mid, (t) => {
  const at = (u) => { const f = flight(mix(T.leap + 0.002, T.land2 - 0.002, clamp(u))); return [f[0], f[1] - 40]; };
  const a = min(0.97, EASE.in(prog(t, T.leap + 0.16, T.land2 + 0.16)) + d), b = max(a, min(0.97, prog(t, T.leap + 0.05, T.land2 - 0.02) - 0.05)), L = [], M = [], n = 12;
  for (let i = 0; i <= n; i++) { const u = mix(a, b, i / n), z = at(u), m = at(u + 0.01), tx = m[0] - z[0], ty = m[1] - z[1], l = hypot(tx, ty) || 1, h = w * i / n; L.push([z[0] - ty / l * (o + h), z[1] + tx / l * (o + h)]); M.push([z[0] - ty / l * (o - h), z[1] + tx / l * (o - h)]); }
  return { pts: L.concat(M.reverse()), w: 1, o: b - a > 0.03 ? 100 : 0 };
}, { fill: true }))));

// ---------- 床・ベッド ----------
img('floor', [X0, FLOOR, X1 - X0, 330], (c) => {
  c.fillStyle = C.main; c.fillRect(X0, FLOOR, X1 - X0, 70); c.fillStyle = C.dark; c.fillRect(X0, FLOOR + 66, X1 - X0, 300);
  for (let x = -1200; x < 3400; x += 104) { c.beginPath(); c.arc(x, FLOOR + 68, 31, PI, 0); c.fill(); }
}, 1.5);
track('床', span(0, END, image('floor')));
img('bed_head', [1500, 548, 50, 336], (c) => { c.fillStyle = C.dark; rr(c, 1508, 556, 34, FLOOR - 556, [16, 16, 0, 0]); c.fill(); });
track('ベッド (頭側)', span(0, END, image('bed_head')));
const bedCuts = [['眠り', 0, JOLT], ['着地まで', JOLT, LAND1], ['沈む', LAND1, LEAP], ['飛び出した後', LEAP, END]];
const mx = Array.from({ length: 25 }, (_, i) => 910 + i * 24.4);
track('マットレス', scenes(bedCuts, () => line(C.white, (t) => ({ pts: [[892, 784], [892, BED + 16], [897, BED + 5], [908, BED], ...mx.map((x) => [x, BED + bedDip(x, t)]), [1507, BED + 5], [1512, BED + 16], [1512, 784]], w: 5 }), { fill: true, stroke: C.line })));
track('マットレスの線', scenes(bedCuts, () => line(C.line, (t) => ({ pts: mx.map((x) => [x, 734 + bedDip(x, t) * 0.45]), w: 4 }))));
img('bed_frame', [860, 638, 672, 246], (c) => { c.fillStyle = C.main; c.fillRect(885, 780, 640, 46); c.fillStyle = C.dark; rr(c, 868, 646, 32, FLOOR - 646, [16, 16, 0, 0]); c.fill(); });
track('ベッドの枠', span(0, END, image('bed_frame')));
img('pillow', [-85, -65, 170, 130], (c) => { c.beginPath(); c.moveTo(-58, -4); c.bezierCurveTo(-78, -30, -62, -54, -40, -46); c.quadraticCurveTo(0, -56, 42, -48); c.bezierCurveTo(66, -54, 78, -26, 58, -4); c.quadraticCurveTo(0, 4, -58, -4); c.closePath(); c.fillStyle = C.pale; c.fill(); c.strokeStyle = C.line; c.lineWidth = 5; c.stroke(); });
track('枕', scenes(bedCuts, () => image('pillow', (t) => {
  const k = t > T.jolt ? prog(t, T.jolt, T.land1) : 0, s = 1 - 0.14 * spring(t, T.land1, 5, 9) - 0.18 * (1 - prog(t, T.jolt, 1.16));
  return { x: 1436 + 19.6 * EASE.io(prog(t, T.jolt, T.land1)), y: BED - 2 - 280 * k * (1 - k), r: -4 + 26 * sin(k * PI) - 6 * prog(t, T.jolt, T.land1), zx: 100 * (2 - s), zy: 100 * s };
})));

// ---------- 棚 (ナイトテーブル)・目覚まし時計 ----------
img('nightstand', [1546, 690, 212, 380], (c) => {
  c.fillStyle = C.main; rr(c, 1570, 712, 164, 142, 8); c.fill(); c.fillStyle = C.dark; for (const x of [1580, 1706]) c.fillRect(x, 850, 18, 30); rr(c, 1556, 700, 192, 20, 10); c.fill();
  c.strokeStyle = C.white; c.lineWidth = 5; for (const y of [738, 795]) { rr(c, 1586, y, 132, 46, 7); c.stroke(); } c.fillStyle = C.white; for (const y of [761, 818]) { c.beginPath(); c.arc(1652, y, 7, 0, 2 * PI); c.fill(); }
});
track('ナイトテーブル', scenes(calm, () => image('nightstand', (t) => ({ zy: 100 * (180 - standBounce(t)) / 180 }))));
const starPts = (r1, r2, seed) => Array.from({ length: 26 }, (_, i) => { const a = i * PI / 13 - PI / 2, r = (i % 2 ? r2 : r1) * (i % 2 ? 1 : 0.78 + 0.4 * rnd(i + seed)); return [cos(a) * r, sin(a) * r]; });
for (const [n, col, r1, r2] of [['黒', C.black, 270, 128], ['白', C.white, 226, 104]]) track(`衝撃 (${n})`, [[SLAM, SLAM + 2, 1], [SLAM + 2, SLAM + 5, 9]].map(([a, b, seed]) => span(a, b, line(col, (t) => ({ x: KX, y: 632, z: 100 * (1 + (t - T.slam) * 3), pts: starPts(r1, r2, seed), w: 1 }), { fill: true }))));
const cy = -KR - 12;
const onClock = (t, x, y) => { const s = clockState(t), a = rad(s.rot), X = x * s.sx, Y = y * s.sy; return [s.x + X * cos(a) - Y * sin(a), KY + standBounce(t) - s.hop + X * sin(a) + Y * cos(a)]; };
const clockCuts = [['眠り', 0, RING], ['鳴る', RING, SLAM], ['叩かれる', SLAM, 172], ['止まった後', 172, END]];
const clockImg = (file, x, y, spin = () => 0) => scenes(clockCuts, () => image(file, (t) => { const s = clockState(t), o = onClock(t, x, y); return { x: o[0], y: o[1], r: s.rot + spin(t), zx: 100 * s.sx, zy: 100 * s.sy }; }));
img('clock', [-95, -190, 190, 380], (c) => {
  c.strokeStyle = C.black; c.fillStyle = C.black; c.lineCap = 'round'; c.lineJoin = 'round';
  c.lineWidth = 13; for (const d of [-1, 1]) { c.beginPath(); c.moveTo(d * 30, cy + 44); c.lineTo(d * 43, -7); c.stroke(); }
  c.lineWidth = 9; c.beginPath(); c.moveTo(0, cy - 50); c.lineTo(0, cy - 60); c.stroke();
  for (const d of [-1, 1]) { c.save(); c.translate(d * 38, cy - 50); c.rotate(rad(d * 36)); c.beginPath(); c.arc(0, 0, 27, PI, 0); c.closePath(); c.fill(); c.lineWidth = 5; c.stroke(); c.beginPath(); c.arc(0, -29, 6, 0, 2 * PI); c.fill(); c.restore(); }
  c.beginPath(); c.arc(0, cy, KR, 0, 2 * PI); c.fill(); c.fillStyle = C.white; c.beginPath(); c.arc(0, cy, KR - 13, 0, 2 * PI); c.fill(); c.fillStyle = C.black;
  for (let i = 0; i < 12; i++) { c.save(); c.translate(0, cy); c.rotate(i * PI / 6); const b = i % 3 === 0; c.fillRect(b ? -2.5 : -1.5, -42, b ? 5 : 3, b ? 9 : 5); c.restore(); }
}, 3);
img('clock_hammer', [-25, -50, 50, 100], (c) => { c.strokeStyle = C.black; c.fillStyle = C.black; c.lineCap = 'round'; c.lineWidth = 7; c.beginPath(); c.moveTo(0, 6); c.lineTo(0, -28); c.stroke(); rr(c, -13, -40, 26, 15, 6); c.fill(); }, 3);
track('時計のハンマー', clockImg('clock_hammer', 0, cy - 56, (t) => (ringing(t) ? sin((t - T.ring) * 2 * PI * 14.5) * 24 : 0)));
track('時計', clockImg('clock', 0, 0));
const tk = (t) => EASE.back(prog(t, T.tick, T.tick + 0.07));
for (const [n, ang, l, w, col] of [['短針', (t) => 207 + 3 * tk(t), 22, 7, C.black], ['長針', (t) => -12 + 12 * tk(t), 33, 5.5, C.black], ['秒針', (t) => -24 + 12 * EASE.back(prog(t, 0.36, 0.42)) + 12 * tk(t), 36, 3, C.main]])
  track('時計の' + n, scenes(clockCuts, () => line(col, (t) => ({ pts: [onClock(t, 0, cy), onClock(t, sin(rad(ang(t))) * l, cy - cos(rad(ang(t))) * l)], w }))));
track('時計の中心', scenes(clockCuts, () => ({ kind: 'circle', color: C.main, at: (t) => { const o = onClock(t, 0, cy); return { x: o[0], y: o[1], d: 12 }; } })));

// ---------- 人物 ----------
function man(t) {
  const s = solve(t), a = rad(s.rot), [px, py] = s.pivot;
  const R = ([x, y]) => [px + (x - px) * cos(a) - (y - py) * sin(a), py + (x - px) * sin(a) + (y - py) * cos(a)];
  const w = mix(s.sq, s.hw, 0.5) * 0.92, tn = [s.sR[0] - s.sL[0], s.sR[1] - s.sL[1]], l = hypot(...tn) || 1;
  const mL = [s.mid[0] - tn[0] / l * w, s.mid[1] - tn[1] / l * w], mR = [s.mid[0] + tn[0] / l * w, s.mid[1] + tn[1] / l * w];
  return { tip: s.tip, head: R(s.head), torso: [s.hL, mL, s.sL, s.sR, mR, s.hR].map(R), aL: s.aL.map(R), aR: s.aR.map(R), lL: s.lL.map(R), lR: s.lR.map(R) };
}
const EAR = [113, 138];
const manCuts = [['眠り', 0, JOLT], ['飛び起きる', JOLT, LAND1], ['着地', LAND1, EAR[0]], ['耳をふさぐ', ...EAR], ['時計を叩く', EAR[1], 172], ['踏み切り', 172, LEAP], ['宙返り', LEAP, LAND2], ['着地2', LAND2, 234], ['伸び', 234, 288], ['よし', 288, END]];
const notEar = manCuts.filter((c) => c[0] !== '耳をふさぐ'), ear = manCuts.filter((c) => c[0] === '耳をふさぐ');
const body = (k, w, cuts = manCuts) => scenes(cuts, () => line(C.main, (t) => ({ pts: man(t)[k], w })));
for (const k of ['lL', 'lR']) track(k === 'lL' ? '人物 左脚' : '人物 右脚', body(k, 45));
for (const k of ['lL', 'lR']) track(k === 'lL' ? '人物 左つま先' : '人物 右つま先', span(246, 299, line(C.main, (t) => { const [x, y] = man(t)[k][2]; const u = min(y, FLOOR - 16); return { pts: [[x - 5.5, u], [x + 5.5, u], [x + 4, FLOOR - 16], [x - 4, FLOOR - 16]], w: 32 }; }, { fill: true })));
track('人物 胴', scenes(manCuts, () => line(C.main, (t) => ({ pts: man(t).torso, w: 42 }), { fill: true })));
track('人物 左腕', body('aL', 38.5, notEar));
track('人物 右腕のすき間', span(LEAP + 3, 213, line(BG, (t) => { const a = man(t).aR; return { pts: [[mix(a[0][0], a[1][0], 0.8), mix(a[0][1], a[1][1], 0.8)], a[1], a[2]], w: 48 }; })));
track('人物 右腕', body('aR', 38.5, notEar));
track('頭のすき間', [['眠り', 0, JOLT], ['飛び起きる', JOLT, LAND1], ['着地', LAND1, EAR[0]], ['叩く', EAR[1], 172], ['踏み切り', 172, LEAP]].slice(1).map(([n, a, b]) => span(a, b, { label: n, kind: 'circle', color: BG, at: (t) => { const h = man(t).head; return { x: h[0], y: h[1], d: 100 }; } })));
track('人物 頭', scenes(manCuts, () => ({ kind: 'circle', color: C.main, at: (t) => { const h = man(t).head; return { x: h[0], y: h[1], d: 84 }; } })));
for (const k of ['aL', 'aR']) {
  track((k === 'aL' ? '左' : '右') + '手のすき間 (耳)', scenes(ear, () => line(BG, (t) => { const a = man(t)[k]; return { pts: [[mix(a[1][0], a[2][0], 0.25), mix(a[1][1], a[2][1], 0.25)], a[2]], w: 50 }; })));
  track((k === 'aL' ? '人物 左' : '人物 右') + '腕 (耳)', body(k, 38.5, ear));
}

// ---------- 毛布 ----------
const blCuts = [['眠り', 0, JOLT], ['舞い上がる', JOLT, 110], ['ベッドに落ちる', 110, LEAP], ['落ち着く', LEAP, END]];
track('毛布', scenes(blCuts, () => line(C.mid, (t) => { const [a, b] = blanketPoints(t); return { pts: a.concat([...b].reverse()), w: 18 }; }, { fill: true })));
const many = (color, f) => line(color, (t) => ({ w: 1, ...f(t), pts: chain(f(t).pts) }), { fill: true, stroke: 'none' }); // 離れた線をまとめて 1 つの図形に
track('毛布の縫い目', scenes(blCuts, () => many(C.line, (t) => { const [a, b] = blanketPoints(t); return { pts: [4, 8, 12, 16].map((i) => { const f = (k) => [mix(a[i][0], b[i][0], k), mix(a[i][1], b[i][1], k)]; return capsule(f(0.12), f(0.88), 5); }) }; })));
track('毛布の折り返し', scenes(blCuts, () => line(C.pale, (t) => { const [a, b] = blanketPoints(t); return { pts: a.slice(-4).concat(b.slice(-4).reverse()), w: 18 }; }, { fill: true })));

// ---------- 手前の効果 ----------
for (let g = 0; g < 3; g++) track('Z' + (g + 1), [-2, -1, 0, 1, 2].filter((i) => (i + 3) % 3 === g).map((i) => {
  const t0 = i * 0.42 + 0.1, k = (t) => clamp((t - t0) / 1.25), pop = (t) => prog(t, T.ring, T.ring + 0.13);
  return span(max(0, Math.ceil(t0 * FPS)), min(68, (t0 + 1.25) * FPS), line(C.main, (t) => { const u = k(t); return { x: 1470 + u * 82 + sin(u * 6 + i) * 16, y: 600 - u * 235, r: -10 + sin(u * 5) * 10, z: 100 * EASE.out(min(1, u * 1.6)) * (0.55 + u * 0.9) * (1 + pop(t) * 0.9), o: 100 * min(1, (1 - u) * 4) * (1 - pop(t)), pts: [[-19, -21], [19, -21], [-19, 21], [19, 21]], w: 11 }; }));
}));
track('ベルの音', span(RING, SLAM, many(C.black, (t) => ({ pts: Array.from({ length: 7 }, (_, i) => {
  const k = t - T.ring, st = floor(k * 14.5 + 1e-6), a = rad(-78 + i * 26 + (rnd(st + i) - 0.5) * 8), v = (k * 4.2 + rnd(i) * 0.4) % 1, r = 112 + v * 58, l = 46 * sin(PI * clamp(v * 0.9 + 0.1));
  return ribbon([[0, -r], [8, -r - l * 0.36], [-8, -r - l * 0.62], [0, -r - l]].map(([x, y]) => [KX + x * cos(a) - y * sin(a), 610 + x * sin(a) + y * cos(a)]), 9 * (1 - v * 0.5));
}) }))));
track('飛び起きる線', span(JOLT, 84, many(C.main, (t) => ({ pts: Array.from({ length: 9 }, (_, i) => {
  const j = prog(t, T.jolt, T.jolt + 0.3), a = rad(-72 + i * 18), r0 = 130 + EASE.out3(j) * 230, l = 90 * (1 - j) * (0.6 + rnd(i) * 0.7);
  return capsule(...[r0, r0 + l].map((r) => [1250 + sin(a) * r * 1.35, 640 - cos(a) * r]), 12 * (1 - j));
}) }))));
img('sweat', [-20, -35, 40, 70], (c) => { c.fillStyle = C.main; drop(c, 0, 0, 0, 1); });
[0, 1, 3, 4].forEach((i, n) => track('汗' + (n + 1), span((1.26 + (i % 3) * 0.03) * FPS, (1.74 + (i % 3) * 0.03) * FPS, image('sweat', (t) => {
  const k = prog(t, 1.26 + (i % 3) * 0.03, 1.74 + (i % 3) * 0.03), a = rad((i < 3 ? -1 : 1) * (20 + (i % 3) * 26)), r = 62 + EASE.out3(k) * (48 + 20 * (i % 2)), h = man(t).head;
  return { x: h[0] + sin(a) * r, y: h[1] - cos(a) * r + k * k * 40, r: a * 180 / PI, z: 100 * max(0, sin(PI * min(1, k * 1.25 + 0.12)) * 0.95) };
}))));
track('いらいら', span(117, 140, many(C.main, (t) => {
  const v = prog(t, 1.94, 2.0) * (1 - prog(t, 2.26, 2.33)), h = man(t).head;
  return { o: v > 0.02 ? 100 : 0, pts: [-1, 0, 1].map((i) => { const a = rad(i * 27 + (floor(t * 12 + 1e-6) % 2) * 7 - 3); return capsule(...[66, 66 + 32 * v].map((r) => [h[0] + sin(a) * r, h[1] - cos(a) * r]), 9); }) };
})));
for (let i = 0; i < 10; i++) track('ほこり' + (i + 1), [['着地', T.land1, 1403, BED, 130], ['踏み切り', T.leap - 0.02, 1403, BED, 90], ['着地2', T.land2, 560, FLOOR, 190]].map(([n, t0, cx, y0, amp]) => span(Math.ceil(t0 * FPS), (t0 + 0.42) * FPS, {
  label: n, kind: 'circle', color: C.mid, at: (t) => { const k = prog(t, t0, t0 + 0.42), e = EASE.out3(k), s = i % 2 ? 1 : -1; return { x: cx + s * (56 + e * amp * (0.45 + rnd(i) * 0.8)), y: y0 - 12 - e * 52 * rnd(i + 5), d: 2 * (15 + 13 * rnd(i + 9)) * (1 - EASE.in(k)) }; },
})));
img('sparkle', [-36, -36, 72, 72], (c) => { c.fillStyle = C.main; c.beginPath(); for (let k = 0; k < 4; k++) { const a = k * PI / 2; c.lineTo(cos(a) * 34, sin(a) * 34); c.quadraticCurveTo(0, 0, cos(a + PI / 2) * 34, sin(a + PI / 2) * 34); } c.fill(); }, 3);
[[318, 560], [806, 516], [842, 300], [286, 330], [758, 700]].forEach(([x, y], i) => track('きらめき' + (i + 1), span((4.2 + i * 0.09) * FPS, (4.7 + i * 0.09) * FPS, image('sparkle', (t) => { const k = prog(t, 4.2 + i * 0.09, 4.7 + i * 0.09); return { x, y, r: k * 0.6 * 180 / PI, z: 100 * sin(PI * k) }; }))));
track('衝撃の線', span(152, 164, many(C.black, (t) => ({ pts: Array.from({ length: 12 }, (_, i) => {
  const k = prog(t, T.slam + 0.03, T.slam + 0.24), a = rad(-105 + i * 19), r = 150 + EASE.out3(k) * 150, l = 70 * (1 - k) * (0.6 + 0.8 * rnd(i));
  return capsule(...[r, r + l].map((v) => [KX + sin(a) * v, 632 - cos(a) * v]), 12 * (1 - k));
}) }))));

// ---------- 部品の絵を図形に置き換える (画像ファイルに頼らない) ----------
const label = { [C.main]: '緑', [C.dark]: '濃い緑', [C.black]: '黒', [C.white]: '白', [C.g2]: '灰', [C.g3]: '濃い灰', [C.wall]: '抜き' };
tracks.splice(0, tracks.length, ...tracks.flatMap((tr) => {
  if (tr.items[0].kind !== 'image') return [tr];
  const { box: b, draw } = images[tr.items[0].file], ctr = [b[0] + b[2] / 2, b[1] + b[3] / 2], shapes = vectorize(draw, ctr);
  return shapes.map((sh, i) => ({ ...tr, name: tr.name + (shapes.length > 1 ? ` ${i + 1}${label[sh.color] ? ' ' + label[sh.color] : ''}` : ''), items: tr.items.map((it) => ({
    ...it, kind: 'line', file: undefined, color: sh.color, fill: true, stroke: sh.stroke,
    at: (t) => {
      const v = it.at(t), x = v.x ?? ctr[0] + (v.dx || 0), y = v.y ?? ctr[1] + (v.dy || 0);
      if (v.zx == null && v.zy == null) return { x, y, r: v.r, z: v.z, o: v.o, pts: sh.pts, w: sh.w };
      const p = (v.zx ?? 100) / 100, q2 = (v.zy ?? 100) / 100; // 縦横で違う伸び縮みは点の座標に入れる
      return { x, y, r: v.r, pts: sh.pts.map(([m, n]) => [m * p, n * q2]), w: sh.w * Math.sqrt(p * q2) };
    },
  })) }));
}));

// ---------- カメラと画面全体 ----------
export const camera = (t) => { const z = p.cam('z', t), [sx, sy] = p.shake(t); return { z, x: z * (960 - p.cam('x', t)) + sx, y: z * (540 - p.cam('y', t)) + sy }; };
export const cameraCuts = [['眠り', 0, RING], ['アラーム', RING, SLAM], ['叩く', SLAM, 184], ['宙返り', 184, 222], ['朝', 222, END]].map(([n, a, b]) => span(a, b, { label: n }));
export const overlays = [];
overlays.push({ name: '部屋の暗さ', items: [['夜明け前', 0, RING], ['鳴って明るく', RING, 67], ['うす暗い', 67, 219], ['朝日で明るく', 219, 256]].map(([n, a, b]) => span(a, b, { label: n, kind: 'rect', color: '#0a4a22', at: (t) => ({ x: 960, y: 540, w: 1940, h: 1100, o: 28 * max(0, 1 - 0.74 * EASE.out(prog(t, T.ring, T.ring + 0.1)) - 0.26 * EASE.io(prog(t, 3.66, 4.25))) }) })) });
img('vignette', [0, 0, 1920, 1080], (c) => { const v = c.createRadialGradient(960, 518, 540, 960, 540, 1229); v.addColorStop(0, 'rgba(10,40,20,0)'); v.addColorStop(1, 'rgba(10,40,20,.22)'); c.fillStyle = v; c.fillRect(0, 0, 1920, 1080); }, 1);
overlays.push({ name: '周辺の影', items: [span(0, END, image('vignette'))] });
export function renderImage(name) {
  const { box: [x, y, w, h], s, draw } = images[name], c = document.createElement('canvas');
  c.width = Math.ceil(w * s / 2) * 2; c.height = Math.ceil(h * s / 2) * 2; const g = c.getContext('2d');
  g.setTransform(s, 0, 0, s, c.width / 2 - (x + w / 2) * s, c.height / 2 - (y + h / 2) * s); draw(g); return c;
}

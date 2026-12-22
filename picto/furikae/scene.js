// 「振替納税」 くつろいでいる間に、振替日に銀行の口座から自動で納税が完了する。1920x1080
import { board, keyed, letters, toward, ik, EASE, mix, prog, clamp, rad, sin, cos, PI, min, max, hypot } from '../lib/kit.js';
import { capsule, chain } from '../lib/shapes.js';
import { GLYPHS } from './glyphs.js';
export const FPS = 60, END = 300; // 5 秒
const LAST = END / FPS;
// 出来事の時刻 (秒)。sound.py と共通
export const T = { day: 0.95, bank: 1.05, coin: 1.3, fly: 0.7, check: 2.0, up: 2.35, cheer: 3.2, out: 4.3 };
const C = { main: '#2f8069', dark: '#1f4f45', mid: '#a3cdbf', pale: '#dfeee8', line: '#8fbfae', bg: '#f4f8f6', hill: '#e6f0eb', white: '#ffffff', gold: '#e3b451', gold2: '#99701f', glow: '#f8e7b8' };
const JP = { [C.main]: '緑', [C.dark]: '濃い緑', [C.mid]: '薄緑', [C.pale]: '淡い緑', [C.white]: '白', [C.gold]: '金', [C.gold2]: '濃い金', [C.line]: '線' };
const G = 880; // 地面
const { tracks, span, track, line, area, disc, drawing } = board(FPS, END);
export { tracks };
const all = (at) => span(0, LAST, { at });
const rr = (c, x, y, w, h, r) => { c.beginPath(); c.roundRect(x, y, w, h, r); };
const seg = (c, w, col, ...p) => { c.lineWidth = w; c.strokeStyle = col; c.beginPath(); p.forEach((q, i) => (i ? c.lineTo(...q) : c.moveTo(...q))); c.stroke(); };
const dot = (c, x, y, r, col) => { c.fillStyle = col; c.beginPath(); c.arc(x, y, r, 0, 2 * PI); c.fill(); };

// ---------- 全体のスライド (YMM4 ではグループ制御) ----------
export const camera = (t) => ({ z: 1, y: 0, x: 1960 * (1 - EASE.out3(prog(t, 0, 0.8))) - 2000 * EASE.in(prog(t, T.out, LAST - 0.02)) });
export const cameraCuts = [['右から入る', 0, 0.8], ['静止', 0.8, T.out], ['左へ出る', T.out, LAST]].map(([label, a, b]) => span(a, b, { label }));
export const groupName = 'スライド';
// 入るときは家が先、銀行が少し遅れて着く
const lag = (t, k) => k * (1 - EASE.out3(prog(t, 0.05, 1.0)));
const far = (t) => lag(t, 160);

export const under = [{ name: '背景', items: [span(0, LAST, { kind: 'rect', color: C.bg, at: () => ({ x: 960, y: 540, w: 1930, h: 1090 }) })] }];

// ---------- 遠景 ----------
drawing('丘', [960, 780], (c) => { c.fillStyle = C.hill; c.beginPath(); c.moveTo(40, G); c.bezierCurveTo(200, 600, 520, 560, 760, 760); c.bezierCurveTo(980, 560, 1280, 540, 1480, 740); c.bezierCurveTo(1640, 640, 1800, 700, 1890, G); c.closePath(); c.fill(); }, all((t) => ({ dx: lag(t, 60) })));
drawing('地面', [960, G + 8], (c) => { c.fillStyle = C.dark; rr(c, 40, G, 1850, 16, 8); c.fill(); }, all());

// ---------- 家 ----------
drawing('家の中', [490, 540], (c) => { c.fillStyle = C.white; c.beginPath(); for (const p of [[140, G], [140, 430], [490, 180], [840, 430], [840, G]]) c.lineTo(...p); c.closePath(); c.fill(); c.fillStyle = C.pale; c.beginPath(); for (const p of [[140, 440], [490, 180], [840, 440]]) c.lineTo(...p); c.closePath(); c.fill(); }, all(), JP);
drawing('家の屋根と壁', [490, 520], (c) => {
  seg(c, 34, C.dark, [66, 452], [490, 150], [914, 452]); seg(c, 20, C.dark, [140, 430], [140, G - 4]); seg(c, 20, C.dark, [840, 430], [840, G - 4]); seg(c, 12, C.dark, [140, 446], [840, 446]);
}, all());
// 人物とソファは元の寸法で描き、家の中に大きく置く
const K = 1.18, inRoom = ([x, y]) => [500 + (x - 412) * K, G + (y - G) * K];
drawing('ソファ', [410, 780], (c) => {
  seg(c, 9, C.dark, [285, 850], [279, 868]); seg(c, 9, C.dark, [560, 850], [566, 868]);
  c.fillStyle = C.mid; seg(c, 50, C.mid, [262, 800], [232, 680]); rr(c, 238, 784, 352, 68, 24); c.fill(); seg(c, 5, C.line, [300, 818], [566, 818]);
}, all(() => { const [x, y] = inRoom([410, 780]); return { dx: x - 410, dy: y - 780, z: 100 * K }; }), JP);

// ---------- 人物 ----------
const TOR = 98, LEG = 69, ARM = 54, HR = 27, NK = 47;
const hands = (s, dx, dy, bend) => { let [u, f] = ik([0, 0], [dx, dy], ARM, ARM, bend); if (s === 'L' && u > 100) { u -= 360; f -= 360; } return { [s + 'u']: u, [s + 'f']: f }; };
const cheer = { Lu: -50, Lf: -174, Ru: 50, Rf: 174 };
const lounge = { x: 365, y: 768, t: -30, h: -16, b: 4, sw: 11, hw: 6, ...hands('L', -20, -50, 1), ...hands('R', 74, 22, 1), lx: 466, ly: 769, rx: 484, ry: 701 };
const pose = keyed([
  [0, lounge], [T.up - 0.12, lounge],
  // 完了に気づいて起き上がる
  [T.up, { h: 0, t: -27, x: 365, y: 768, lx: 466, ly: 769, rx: 484, ry: 701 }],
  [2.68, { x: 440, y: 762, t: 14, b: 5, h: 14, ...hands('L', -30, 62, -1), ...hands('R', 44, 56, 1), lx: 490, ly: 864, rx: 530, ry: 864, sw: 17, hw: 10 }],
  // ガッツポーズ
  [T.cheer - 0.18, { x: 505, y: 751, t: 8, b: 7, h: 13, Lu: -34, Lf: 8, Ru: 34, Rf: -8, sw: 25, hw: 15, lx: 486, rx: 532, ly: 865, ry: 865 }],
  [T.cheer + 0.08, { x: 510, y: 730, t: -4, b: -3, h: -7, ...cheer, sw: 27, lx: 484, rx: 536 }, 'back'],
  [T.cheer + 0.36, { y: 731, t: -2, h: -4, b: -2 }], [T.cheer + 0.52, { y: 740, t: 2, h: 5, b: 2, Lu: -40, Lf: -166, Ru: 40, Rf: 166 }], [T.cheer + 0.68, { y: 730, t: -4, h: -7, b: -3, ...cheer }, 'back'],
  [LAST, { y: 731, t: -3, h: -5, b: -2 }],
]);
export function man(t) {
  const g = (k, l = 0) => pose(k, t - l), rest = 1 - prog(t, T.up - 0.12, T.up), br = sin(t * 2 * PI / 2.6);
  const p = [g('x'), g('y')], a = rad(g('t')), b = rad(g('t') + g('b')), up = (q, r, l) => [q[0] + sin(r) * l, q[1] - cos(r) * l];
  const m = up(p, a, TOR * 0.45), c = up(m, b, TOR * 0.55 + br * 1.1 * (0.4 + rest)), n = [cos(b), sin(b)], o = [cos(a), sin(a)], sw = g('sw'), hw = g('hw');
  const side = (q, v, k) => [q[0] + v[0] * k, q[1] + v[1] * k], sL = side(c, n, -sw), sR = side(c, n, sw), hL = side(p, o, -hw), hR = side(p, o, hw), w = (sw + hw) / 2 * 0.94;
  const arm = (s, k) => { const e = toward(s, g(k + 'u', 0.02), ARM); return [s, e, toward(e, g(k + 'f', 0.05), ARM)]; };
  const bob = rest * (1 - EASE.io(prog(t, T.up - 0.4, T.up - 0.12))) * sin(t * 2 * PI / 1.1) * 6;
  const leg = (h, x, y) => { const [u, f] = ik(h, [x, y], LEG, LEG, 1), k = toward(h, u, LEG); return [h, k, toward(k, f, LEG)]; };
  return { head: inRoom(up(c, rad(g('h', 0.03)), NK)), torso: [hL, side(m, n, -w), sL, sR, side(m, n, w), hR].map(inRoom), aL: arm(sL, 'L').map(inRoom), aR: arm(sR, 'R').map(inRoom), lL: leg(hL, g('lx'), g('ly')).map(inRoom), lR: leg(hR, g('rx'), g('ry') + bob).map(inRoom) };
}
const UP = T.up - 0.1, cuts = [['くつろぐ', 0, UP], ['起き上がる', UP, T.cheer - 0.2], ['ガッツポーズ', T.cheer - 0.2, LAST]];
const scenes = (f, list = cuts) => list.map(([label, a, b]) => span(a, b, { label, ...f(label) }));
const drawArm = (k) => scenes(() => line(C.main, (t) => ({ pts: man(t)[k], w: 25 * K })));
track('人物 左脚', scenes(() => line(C.main, (t) => ({ pts: man(t).lL, w: 29 * K }))));
track('人物 右脚', scenes(() => line(C.main, (t) => ({ pts: man(t).lR, w: 29 * K }))));
track('人物 左腕', drawArm('aL'));
track('人物 胴', scenes(() => line(C.main, (t) => ({ pts: man(t).torso, w: 27 * K }), { fill: true })));
track('頭のすき間', scenes(() => disc(C.white, (t) => { const h = man(t).head; return { x: h[0], y: h[1], d: (HR * 2 + 11) * K }; }), [['くつろぐ', 0, UP], ['起き上がる', UP, 2.65]]));
track('人物 頭', scenes(() => disc(C.main, (t) => { const h = man(t).head; return { x: h[0], y: h[1], d: HR * 2 * K }; })));
track('人物 右腕', drawArm('aR'));
const fists = span(T.cheer - 0.1, LAST, {}); for (const k of ['aL', 'aR']) track(k === 'aL' ? '人物 左こぶし' : '人物 右こぶし', { ...fists, ...disc(C.main, (t) => { const h = man(t)[k][2]; return { x: h[0], y: h[1], d: K * mix(25, 35, EASE.out(prog(t, T.cheer - 0.1, T.cheer + 0.15))) }; }) });
track('喜びの線', span(T.cheer + 0.05, T.cheer + 0.95, area(C.gold, (t) => { const k = EASE.out3(prog(t, T.cheer + 0.05, T.cheer + 0.7)), f = 1 - EASE.in(prog(t, T.cheer + 0.4, T.cheer + 0.95)), h = man(t).head; return { pts: chain([-80, -60, -40, 40, 60, 80].map((d) => { const a = rad(d), r = 64 + 30 * k; return capsule([h[0] + sin(a) * r * 1.35, h[1] + 14 - cos(a) * r], [h[0] + sin(a) * (r + 20 * f) * 1.35, h[1] + 14 - cos(a) * (r + 20 * f)], 7 * f + 0.2); })) }; })));

// ---------- 銀行 ----------
const BX = 1560, bank = (o) => all((t) => ({ dx: far(t), ...(o ? o(t) : {}) }));
drawing('銀行の奥', [BX, 690], (c) => { c.fillStyle = C.pale; c.fillRect(BX - 214, 570, 428, 270); }, bank());
const lit = (t) => EASE.io(prog(t, T.bank, T.bank + 0.35)) * (1 - 0.75 * EASE.io(prog(t, T.check + 0.3, T.check + 0.9)));
track('銀行の明かり', span(T.bank, LAST, area(C.glow, (t) => ({ x: BX + far(t), y: 705, pts: [[-212, -135], [212, -135], [212, 135], [-212, 135]], o: 100 * lit(t) }))));
drawing('銀行', [BX, 640], (c) => {
  c.fillStyle = C.dark; c.beginPath(); for (const p of [[BX - 272, 520], [BX, 392], [BX + 272, 520]]) c.lineTo(...p); c.closePath(); c.fill(); seg(c, 14, C.dark, [BX - 266, 516], [BX, 392], [BX + 266, 516], [BX - 266, 516]);
  rr(c, BX - 250, 516, 500, 62, 5); c.fill(); for (const x of [-190, -66, 66, 190]) { rr(c, BX + x - 25, 578, 50, 244, 3); c.fill(); rr(c, BX + x - 34, 578, 68, 16, 4); c.fill(); rr(c, BX + x - 34, 806, 68, 16, 4); c.fill(); }
  rr(c, BX - 250, 820, 500, 32, 4); c.fill(); rr(c, BX - 286, 850, 572, 30, 4); c.fill();
}, bank());
const bankText = letters(GLYPHS, '銀行', 46, 12);
track('銀行の文字', span(0, LAST, area(C.white, (t) => ({ x: BX + far(t), y: 548, pts: bankText }))));
const yen = (c, x, y, s, col) => { const w = s * 0.19; seg(c, w, col, [x - s * 0.4, y - s * 0.5], [x, y], [x + s * 0.4, y - s * 0.5]); seg(c, w, col, [x, y], [x, y + s * 0.52]); seg(c, w * 0.86, col, [x - s * 0.34, y + s * 0.06], [x + s * 0.34, y + s * 0.06]); seg(c, w * 0.86, col, [x - s * 0.34, y + s * 0.3], [x + s * 0.34, y + s * 0.3]); };
drawing('銀行の¥マーク', [BX, 466], (c) => { dot(c, BX, 466, 34, C.gold); yen(c, BX, 466, 34, C.dark); }, bank(), JP);

// ---------- 書類 (税) ----------
const DX = BX, DY = 232, HIT = T.coin + T.fly, bump = (t) => (t > HIT ? Math.exp(-(t - HIT) * 9) * sin((t - HIT) * 17) : 0);
const doc = () => all((t) => ({ dx: far(t), dy: -6 * bump(t) }));
drawing('納付書', [DX, DY], (c) => { c.beginPath(); c.roundRect(DX - 104, DY - 132, 208, 252, 14); c.fillStyle = C.white; c.fill(); c.strokeStyle = C.main; c.lineWidth = 8; c.stroke(); }, doc(), JP);
const taxText = letters(GLYPHS, '税', 150);
track('納付書の文字', span(0, LAST, area(C.main, (t) => { const v = doc().at(t); return { x: DX + v.dx, y: DY - 14 + v.dy, pts: taxText }; })));
drawing('硬貨', [BX, 700], (c) => { dot(c, BX, 700, 46, C.gold2); dot(c, BX, 700, 39, C.gold); yen(c, BX, 700, 41, C.gold2); }, span(T.coin - 0.3, HIT + 0.06, { at: (t) => {
  const k = EASE.io(prog(t, T.coin, HIT)), e = prog(t, HIT - 0.16, HIT + 0.05);
  return { dy: mix(0, DY - 700, k), z: 100 * EASE.back(prog(t, T.coin - 0.3, T.coin)) * (1 - 0.5 * EASE.in(e)), o: 100 * (1 - EASE.in(prog(e, 0.5, 1))) };
} }), JP);

// ---------- カレンダー ----------
const KX = 1086, KY = 470, cal = () => all((t) => ({ dx: lag(t, 90), dy: 0 }));
const cell = (i, j) => [KX - 72 + i * 36, KY + 2 + j * 36];
drawing('カレンダー', [KX, KY], (c) => { c.beginPath(); c.roundRect(KX - 112, KY - 118, 224, 236, 16); c.fillStyle = C.white; c.fill(); c.strokeStyle = C.main; c.lineWidth = 8; c.stroke(); }, cal(), JP);
drawing('カレンダーの見出し', [KX, KY], (c) => { c.fillStyle = C.main; rr(c, KX - 112, KY - 118, 224, 78, [14, 14, 0, 0]); c.fill(); for (const x of [-58, 58]) seg(c, 13, C.dark, [KX + x, KY - 134], [KX + x, KY - 106]); c.fillStyle = C.mid; for (let j = 0; j < 3; j++) for (let i = 0; i < 5; i++) if (!(j === 2 && i > 2)) { const [x, y] = cell(i, j); rr(c, x - 10, y - 10, 20, 20, 5); c.fill(); } }, cal(), JP);
const dayText = letters(GLYPHS, '振替日', 50, 6);
track('カレンダーの文字', span(0, LAST, area(C.white, (t) => { const v = cal().at(t); return { x: KX + v.dx, y: KY - 74 + v.dy, o: v.o, pts: dayText }; })));
const DAY = cell(3, 1);
track('振替日の印', span(T.day, LAST, disc(C.gold, (t) => ({ x: DAY[0] + cal().at(t).dx, y: DAY[1], d: 42 * EASE.back(prog(t, T.day, T.day + 0.25)) }))));
const ripple = (name, t0, x, y, r0, r1, dx, dur = 0.9, w = 7) => track(name, span(t0, t0 + dur, disc(C.gold, (t) => { const k = prog(t, t0, t0 + dur); return { x: x + dx(t), y, d: 2 * mix(r0, r1, EASE.out3(k)), o: 90 * (1 - EASE.io(k)) }; }, { stroke: w })));
ripple('振替日の波紋', T.day + 0.08, ...DAY, 20, 74, () => 0, 0.6);

// ---------- 納税完了 ----------
const OX = DX + 98, OY = DY - 122;
ripple('完了の波紋1', T.check, OX, OY, 40, 150, () => 0, 0.7, 9); ripple('完了の波紋2', T.check + 0.12, OX, OY, 40, 200, () => 0, 0.8, 6);
track('完了の丸', span(T.check - 0.1, LAST, disc(C.main, (t) => ({ x: OX, y: OY, d: 104 * EASE.back(prog(t, T.check - 0.1, T.check + 0.18)) }))));
const tick = (t, t0, s) => { const k = EASE.io(prog(t, t0, t0 + 0.24)) * 1.0, A = [-23 * s, 1 * s], B = [-6 * s, 18 * s], D = [25 * s, -17 * s], l1 = hypot(B[0] - A[0], B[1] - A[1]), l2 = hypot(D[0] - B[0], D[1] - B[1]), d = k * (l1 + l2), u = min(1, d / l1), v = max(0, (d - l1) / l2), M = [mix(A[0], B[0], u), mix(A[1], B[1], u)]; return [A, M, [mix(M[0], D[0], v), mix(M[1], D[1], v)]]; };
track('完了のチェック', span(T.check + 0.06, LAST, line(C.white, (t) => ({ x: OX, y: OY, pts: tick(t, T.check + 0.06, 1), w: 13 }))));
const PY = DY + 114, pillIn = (t) => EASE.io(prog(t, T.check + 0.12, T.check + 0.42));
track('「納税完了」の帯', span(T.check + 0.12, LAST, line(C.gold, (t) => { const k = pillIn(t); return { x: DX, y: PY, pts: [[-112 * k, 0], [112 * k, 0]], w: 62 * EASE.out(prog(k, 0, 0.35)) }; })));
const doneText = letters(GLYPHS, '納税完了', 50, 6);
track('「納税完了」の文字', span(T.check + 0.26, LAST, area(C.dark, (t) => ({ x: DX, y: PY, pts: doneText, o: 100 * EASE.io(prog(t, T.check + 0.26, T.check + 0.46)) }))));

export const def = { name: 'furikae', dir: 'C:\\picto_furikae\\', FPS, END, under, tracks, camera, cameraCuts, groupName };

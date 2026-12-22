// 「振替納税」 くつろいでいる間に、振替日に銀行の口座から自動で納税が完了する。1920x1080
import { board, keyed, letters, toward, ik, EASE, mix, prog, clamp, rad, sin, cos, PI, min, max, hypot } from '../lib/kit.js';
import { capsule, chain } from '../lib/shapes.js';
import { GLYPHS } from './glyphs.js';
export const FPS = 60, END = 942; // 15.7 秒
const LAST = END / FPS;
// 出来事の時刻 (秒)。sound.py と共通
export const T = { cal: 2.3, day: [3.2, 3.75, 4.3], bank: 4.8, doc: 5.0, coin: [5.7, 6.35, 7.0], fly: 1.0, check: 8.2, msg: 9.1, arrive: 10.0, sit: 10.2, mug: 11.35, cheer: 12.35, out: 14.1 };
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
export const camera = (t) => ({ z: 1, y: 0, x: 1960 * (1 - EASE.out3(prog(t, 0, 1.6))) - 2360 * EASE.in3(prog(t, T.out, LAST)) });
export const cameraCuts = [['右から入る', 0, 1.6], ['静止', 1.6, T.out], ['左へ出る', T.out, LAST]].map(([label, a, b]) => span(a, b, { label }));
export const groupName = 'スライド';
// 入るときは家が先、銀行が少し遅れて着く
const lag = (t, k) => k * (1 - EASE.out3(prog(t, 0.1, 2.1)));
const far = (t) => lag(t, 240);

export const under = [{ name: '背景', items: [span(0, LAST, { kind: 'rect', color: C.bg, at: () => ({ x: 960, y: 540, w: 1930, h: 1090 }) })] }];

// ---------- 遠景 ----------
drawing('丘', [960, 780], (c) => { c.fillStyle = C.hill; c.beginPath(); c.moveTo(40, G); c.bezierCurveTo(200, 600, 520, 560, 760, 760); c.bezierCurveTo(980, 560, 1280, 540, 1480, 740); c.bezierCurveTo(1640, 640, 1800, 700, 1890, G); c.closePath(); c.fill(); }, all((t) => ({ dx: -lag(t, -60) })));
for (const [i, x, y, s, v] of [[1, 1085, 190, 0.9, -5], [2, 1290, 120, 0.6, -3], [3, 130, 130, 0.7, 4]]) drawing('雲' + i, [x, y], (c) => {
  c.translate(x, y); c.scale(s, s); c.beginPath(); c.moveTo(-82, 24); c.arc(-82, 4, 20, PI / 2, PI * 1.45); c.arc(-34, -22, 30, PI * 1.05, PI * 1.72); c.arc(20, -32, 40, PI * 1.12, PI * 1.9); c.arc(76, 0, 24, PI * 1.45, PI * 0.5); c.closePath(); c.fillStyle = C.white; c.fill(); c.lineWidth = 5 / s; c.strokeStyle = C.mid; c.stroke();
}, all((t) => ({ dx: v * t + lag(t, 180) })));
drawing('地面', [960, G + 8], (c) => { c.fillStyle = C.dark; rr(c, 40, G, 1850, 16, 8); c.fill(); }, all());

// ---------- 家 ----------
drawing('家の中', [490, 540], (c) => { c.fillStyle = C.white; c.beginPath(); for (const p of [[140, G], [140, 430], [490, 180], [840, 430], [840, G]]) c.lineTo(...p); c.closePath(); c.fill(); c.fillStyle = C.pale; c.beginPath(); for (const p of [[140, 440], [490, 180], [840, 440]]) c.lineTo(...p); c.closePath(); c.fill(); }, all(), JP);
drawing('家の屋根と壁', [490, 520], (c) => {
  c.fillStyle = C.dark; c.fillRect(690, 200, 52, 130); rr(c, 680, 186, 72, 22, 6); c.fill();
  seg(c, 34, C.dark, [66, 452], [490, 150], [914, 452]); seg(c, 20, C.dark, [140, 430], [140, G - 4]); seg(c, 20, C.dark, [840, 430], [840, G - 4]); seg(c, 12, C.dark, [140, 446], [840, 446]);
}, all());
drawing('屋根の丸窓', [490, 330], (c) => { dot(c, 490, 330, 40, C.dark); dot(c, 490, 330, 30, C.white); seg(c, 7, C.dark, [490, 300], [490, 360]); seg(c, 7, C.dark, [460, 330], [520, 330]); }, all(), JP);
drawing('窓', [692, 580], (c) => {
  c.fillStyle = C.pale; c.fillRect(612, 505, 160, 150); for (const [x, y, q] of [[660, 612, 20], [690, 600, 28], [720, 612, 20]]) dot(c, x, y, q, C.white); c.fillRect(660, 612, 60, 20);
  c.strokeStyle = C.main; c.lineWidth = 10; rr(c, 612, 505, 160, 150, 6); c.stroke(); seg(c, 6, C.main, [692, 505], [692, 655]); seg(c, 12, C.main, [600, 664], [784, 664]);
}, all(), JP);
drawing('額縁', [312, 528], (c) => { c.translate(-118, -12); c.strokeStyle = C.mid; c.lineWidth = 8; rr(c, 382, 502, 96, 76, 5); c.stroke(); c.fillStyle = C.mid; c.beginPath(); for (const p of [[392, 568], [416, 536], [430, 552], [446, 530], [468, 568]]) c.lineTo(...p); c.closePath(); c.fill(); }, all());
drawing('フロアランプ', [195, 700], (c) => { seg(c, 7, C.main, [195, 600], [195, 868]); c.fillStyle = C.main; rr(c, 168, 866, 54, 10, 5); c.fill(); c.fillStyle = C.gold; c.beginPath(); for (const p of [[176, 548], [214, 548], [234, 606], [156, 606]]) c.lineTo(...p); c.closePath(); c.fill(); }, all(), JP);
drawing('ラグ', [500, 876], (c) => { c.fillStyle = C.mid; rr(c, 240, 871, 560, 10, 5); c.fill(); }, all());
drawing('観葉植物', [798, 820], (c) => {
  c.fillStyle = C.main; for (const [a, l] of [[-44, 74], [-16, 96], [14, 92], [42, 70]]) { c.save(); c.translate(798, 838); c.rotate(rad(a)); c.beginPath(); c.moveTo(0, 0); c.bezierCurveTo(-18, -l * 0.45, -12, -l * 0.8, 0, -l); c.bezierCurveTo(12, -l * 0.8, 18, -l * 0.45, 0, 0); c.closePath(); c.fill(); c.restore(); }
  c.fillStyle = C.gold; c.beginPath(); for (const p of [[774, 830], [822, 830], [815, 872], [781, 872]]) c.lineTo(...p); c.closePath(); c.fill();
}, all(), JP);
drawing('ソファ', [410, 780], (c) => {
  seg(c, 9, C.dark, [285, 850], [279, 868]); seg(c, 9, C.dark, [560, 850], [566, 868]);
  c.fillStyle = C.mid; seg(c, 50, C.mid, [262, 800], [232, 680]); rr(c, 238, 784, 352, 68, 24); c.fill(); seg(c, 5, C.line, [300, 818], [566, 818]);
}, all(), JP);
drawing('サイドテーブル', [648, 826], (c) => { c.fillStyle = C.dark; rr(c, 604, 780, 88, 11, 5); c.fill(); seg(c, 8, C.dark, [648, 786], [648, 866]); rr(c, 622, 864, 52, 9, 4); c.fill(); }, all());

// ---------- 猫 ----------
const purr = (t) => 1 + 0.035 * sin(t * 2 * PI / 2.6), joy = (t) => EASE.io(prog(t, T.cheer - 0.05, T.cheer + 0.35));
track('猫 しっぽ', span(0, LAST, line(C.dark, (t) => { const w = sin(t * 2 * PI / 3.2) * 5, j = joy(t); return { pts: [[752, 867], [764, 867 - 8 * j], [770 + w * 0.2, 862 - 22 * j], [769 + w * 0.5 + 4 * j, 853 - 32 * j], [762 + w + 10 * j, 847 - 42 * j]], w: 9 }; })));
drawing('猫 からだ', [728, 872], (c) => { c.fillStyle = C.dark; c.beginPath(); c.moveTo(696, 872); c.bezierCurveTo(692, 834, 716, 826, 734, 830); c.bezierCurveTo(758, 834, 764, 854, 760, 872); c.closePath(); c.fill(); }, all((t) => ({ zy: purr(t) })));
drawing('猫 あたま', [704, 853], (c) => { c.fillStyle = C.dark; c.beginPath(); c.arc(704, 855, 17, 0, 2 * PI); c.fill(); for (const s of [-1, 1]) { c.beginPath(); for (const p of [[704 + s * 15, 836], [704 + s * 3, 843], [704 + s * 16, 853]]) c.lineTo(...p); c.closePath(); c.fill(); } }, all((t) => ({ dy: -1.2 * sin(t * 2 * PI / 2.6) - 13 * joy(t), r: -4 * joy(t) })));

// ---------- 人物 ----------
const TOR = 98, LEG = 69, ARM = 54, HR = 27, NK = 47;
const hands = (s, dx, dy, bend) => { let [u, f] = ik([0, 0], [dx, dy], ARM, ARM, bend); if (s === 'L' && u > 100) { u -= 360; f -= 360; } return { [s + 'u']: u, [s + 'f']: f }; };
const cheer = { Lu: -50, Lf: -174, Ru: 50, Rf: 174 };
const pose = keyed([
  [0, { x: 365, y: 768, t: -30, h: -16, b: 4, sw: 11, hw: 6, ...hands('L', -20, -50, 1), ...hands('R', 56, 24, -1), lx: 466, ly: 769, rx: 484, ry: 701 }],
  // ひと口飲む
  [1.9, { ...hands('R', 56, 24, -1), h: -16 }], [2.5, { ...hands('R', 30, -34, -1), h: -20 }], [2.9, { ...hands('R', 30, -35, -1), h: -21 }], [3.5, { ...hands('R', 56, 24, -1), h: -16 }],
  [6.2, { ...hands('R', 56, 24, -1), h: -16 }], [6.8, { ...hands('R', 30, -34, -1), h: -20 }], [7.2, { ...hands('R', 30, -35, -1), h: -21 }], [7.8, { ...hands('R', 56, 24, -1), h: -16 }],
  // お知らせに気づく
  [T.arrive, { h: -16, t: -30, x: 365, b: 4, ...hands('L', -20, -50, 1), ...hands('R', 56, 24, -1), rx: 484, ry: 701, lx: 466, ly: 769, sw: 11, hw: 6 }], [T.sit, { h: 2, t: -26 }],
  // 起き上がって足を下ろす
  [10.8, { x: 432, y: 766, t: 12, b: 4, h: 10, ...hands('L', -14, 74, 1), ...hands('R', 60, 18, -1), lx: 492, ly: 864, rx: 530, ry: 864, sw: 15, hw: 9 }],
  // カップを置く
  [T.mug, { x: 512, y: 744, t: 36, b: 8, h: 40, ...hands('L', -30, 70, 1), ...hands('R', 66, 62, -1) }], [T.mug + 0.12, { x: 513, t: 36, h: 40, ...hands('R', 66, 62, -1) }],
  [11.85, { x: 510, y: 732, t: 0, b: 0, h: 0, sw: 24, hw: 15, ...hands('L', -16, 96, -1), ...hands('R', 16, 96, 1), ly: 865, ry: 865 }],
  // ガッツポーズ
  [T.cheer - 0.2, { y: 750, t: 7, b: 7, h: 13, Lu: -34, Lf: 8, Ru: 34, Rf: -8, x: 510, sw: 25, hw: 15, lx: 486, rx: 530 }],
  [T.cheer + 0.08, { y: 730, t: -4, b: -3, h: -7, ...cheer, sw: 27, lx: 484, rx: 536 }, 'back'],
  [T.cheer + 0.42, { y: 731, t: -2, h: -4, b: -2 }], [T.cheer + 0.62, { y: 740, t: 2, h: 5, b: 2, Lu: -40, Lf: -166, Ru: 40, Rf: 166 }], [T.cheer + 0.8, { y: 730, t: -4, h: -7, b: -3, ...cheer }, 'back'],
  [LAST, { y: 731, t: -3, h: -5, b: -2 }],
]);
export function man(t) {
  const g = (k, l = 0) => pose(k, t - l), rest = 1 - prog(t, T.arrive, T.sit), br = sin(t * 2 * PI / 3.4);
  const p = [g('x'), g('y')], a = rad(g('t')), b = rad(g('t') + g('b')), up = (q, r, l) => [q[0] + sin(r) * l, q[1] - cos(r) * l];
  const m = up(p, a, TOR * 0.45), c = up(m, b, TOR * 0.55 + br * 1.1 * (0.4 + rest)), n = [cos(b), sin(b)], o = [cos(a), sin(a)], sw = g('sw'), hw = g('hw');
  const side = (q, v, k) => [q[0] + v[0] * k, q[1] + v[1] * k], sL = side(c, n, -sw), sR = side(c, n, sw), hL = side(p, o, -hw), hR = side(p, o, hw), w = (sw + hw) / 2 * 0.94;
  const MG = [637, 769], put = EASE.io(prog(t, T.mug - 0.35, T.mug)) * (1 - EASE.io(prog(t, T.mug + 0.1, T.mug + 0.4)));
  const arm = (s, k) => { const e = toward(s, g(k + 'u', 0.02), ARM); const h = toward(e, g(k + 'f', 0.05), ARM); if (k === 'L' || !put) return [s, e, h];
    const q = [mix(h[0], MG[0], put), mix(h[1], MG[1], put)], [u, f] = ik(s, q, ARM, ARM, -1), n2 = toward(s, u, ARM); return [s, n2, toward(n2, f, ARM)]; }; // カップを机に置く
  const bob = rest * (1 - prog(t, 9.7, T.arrive)) * EASE.io(prog(t, 0, 1)) * sin(t * 2 * PI / 1.7) * 5;
  const leg = (h, x, y) => { const [u, f] = ik(h, [x, y], LEG, LEG, 1), k = toward(h, u, LEG); return [h, k, toward(k, f, LEG)]; };
  return { head: up(c, rad(g('h', 0.03)), NK), torso: [hL, side(m, n, -w), sL, sR, side(m, n, w), hR], aL: arm(sL, 'L'), aR: arm(sR, 'R'), lL: leg(hL, g('lx'), g('ly')), lR: leg(hR, g('rx'), g('ry') + bob) };
}
const cuts = [['くつろぐ', 0, T.arrive], ['起き上がる', T.arrive, T.mug], ['立つ', T.mug, T.cheer - 0.2], ['ガッツポーズ', T.cheer - 0.2, LAST]];
const scenes = (f, list = cuts) => list.map(([label, a, b]) => span(a, b, { label, ...f(label) }));
const mugAt = (t) => { const k = prog(t, T.mug, T.mug + 0.01), h = man(min(t, T.mug)).aR[2], sip = (a) => EASE.io(prog(t, a, a + 0.6)) * (1 - EASE.io(prog(t, a + 1, a + 1.6))); return { x: h[0] + 13, y: h[1] - 6, r: -26 * (sip(1.9) + sip(6.2)), k }; };
const drawArm = (k) => scenes(() => line(C.main, (t) => ({ pts: man(t)[k], w: 25 })));
track('人物 左脚', scenes(() => line(C.main, (t) => ({ pts: man(t).lL, w: 29 }))));
track('人物 右脚', scenes(() => line(C.main, (t) => ({ pts: man(t).lR, w: 29 }))));
track('人物 左腕', drawArm('aL'));
track('人物 胴', scenes(() => line(C.main, (t) => ({ pts: man(t).torso, w: 27 }), { fill: true })));
track('頭のすき間', scenes(() => disc(C.white, (t) => { const h = man(t).head; return { x: h[0], y: h[1], d: HR * 2 + 11 }; }), [['くつろぐ', 0, T.arrive], ['起き上がる', T.arrive, 10.65]]));
track('人物 頭', scenes(() => disc(C.main, (t) => { const h = man(t).head; return { x: h[0], y: h[1], d: HR * 2 }; })));
const mugSpans = [span(0, T.mug, { label: '手に持つ', at: (t) => { const m = mugAt(t); return { dx: m.x, dy: m.y, r: m.r }; } }), span(T.mug, LAST, { label: '机の上', at: () => { const m = mugAt(T.mug); return { dx: m.x, dy: m.y }; } })];
drawing('マグカップ', [0, 0], (c) => { c.strokeStyle = C.gold; c.lineWidth = 6; c.beginPath(); c.arc(15, 1, 9, 0, 2 * PI); c.stroke(); c.fillStyle = C.gold; rr(c, -14, -15, 28, 31, [3, 3, 8, 8]); c.fill(); }, mugSpans);
for (const i of [0, 1]) track('湯気' + (i + 1), mugSpans.map((s) => ({ ...s, ...line(C.mid, (t) => { const m = mugAt(t), ph = t * 2.6 + i * 2.2; return { pts: Array.from({ length: 7 }, (_, j) => [m.x - 6 + i * 13 + sin(ph - j * 0.95) * 3.2 * (0.4 + j / 7), m.y - 24 - j * 5.5]), w: 4.5, o: 78 + 20 * sin(t * 1.9 + i * 2) }; }) })));
track('人物 右腕のすき間', scenes(() => line(C.white, (t) => { const a = man(t).aR; return { pts: [[mix(a[0][0], a[1][0], 0.85), mix(a[0][1], a[1][1], 0.85)], a[1], a[2]], w: 33 * (1 - EASE.io(prog(t, 10.2, 10.45))) }; }), [['くつろぐ', 0, T.arrive], ['起き上がる', T.arrive, 10.45]]));
track('人物 右腕', drawArm('aR'));
const fists = span(T.cheer - 0.1, LAST, {}); for (const k of ['aL', 'aR']) track(k === 'aL' ? '人物 左こぶし' : '人物 右こぶし', { ...fists, ...disc(C.main, (t) => { const h = man(t)[k][2]; return { x: h[0], y: h[1], d: mix(25, 35, EASE.out(prog(t, T.cheer - 0.1, T.cheer + 0.15))) }; }) });
track('喜びの線', span(T.cheer + 0.05, T.cheer + 0.95, area(C.gold, (t) => { const k = EASE.out3(prog(t, T.cheer + 0.05, T.cheer + 0.7)), f = 1 - EASE.in(prog(t, T.cheer + 0.4, T.cheer + 0.95)), h = man(t).head; return { pts: chain([-64, -40, -15, 15, 40, 64].map((d) => { const a = rad(d), r = 58 + 34 * k; return capsule([h[0] + sin(a) * r * 1.35, h[1] + 14 - cos(a) * r], [h[0] + sin(a) * (r + 20 * f) * 1.35, h[1] + 14 - cos(a) * (r + 20 * f)], 7 * f + 0.2); })) }; })));

// ---------- 銀行 ----------
const BX = 1560, bank = (o) => all((t) => ({ dx: far(t), ...(o ? o(t) : {}) }));
drawing('銀行の奥', [BX, 690], (c) => { c.fillStyle = C.pale; c.fillRect(BX - 214, 570, 428, 270); }, bank());
const lit = (t) => EASE.io(prog(t, T.bank, T.bank + 0.6)) * (1 - 0.75 * EASE.io(prog(t, T.check + 0.6, T.check + 1.6)));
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
const DX = BX, DY = 232, docIn = (t) => EASE.out3(prog(t, T.doc, T.doc + 0.6));
const hits = T.coin.map((c) => c + T.fly), bump = (t) => hits.reduce((s, h) => s + (t > h ? Math.exp(-(t - h) * 9) * sin((t - h) * 17) : 0), 0);
const doc = (o) => span(T.doc, LAST, { at: (t) => ({ dx: 0, dy: 34 * (1 - docIn(t)) - 5 * bump(t), o: 100 * docIn(t), ...(o ? o(t) : {}) }) });
drawing('納付書', [DX, DY], (c) => { c.beginPath(); c.roundRect(DX - 104, DY - 132, 208, 252, 14); c.fillStyle = C.white; c.fill(); c.strokeStyle = C.main; c.lineWidth = 8; c.stroke(); }, doc(), JP);
const taxText = letters(GLYPHS, '税', 124);
track('納付書の文字', span(T.doc, LAST, area(C.main, (t) => { const v = doc().at(t); return { x: DX + v.dx, y: DY - 46 + v.dy, o: v.o, pts: taxText }; })));
track('納付ゲージの枠', span(T.doc, LAST, line(C.pale, (t) => { const v = doc().at(t); return { x: DX + v.dx, y: DY + 58 + v.dy, o: v.o, pts: [[-66, 0], [66, 0]], w: 24 }; })));
const paid = (t) => hits.reduce((s, h) => s + EASE.io(prog(t, h - 0.03, h + 0.4)) / 3, 0);
track('納付ゲージ', span(hits[0] - 0.05, LAST, line(C.gold, (t) => { const v = doc().at(t), k = paid(t); return { x: DX + v.dx, y: DY + 58 + v.dy, pts: [[-66, 0], [-66 + 132 * k, 0]], w: 24 * EASE.out(prog(k, 0, 0.12)) }; })));
T.coin.forEach((t0, i) => drawing('硬貨' + (i + 1), [BX, 700], (c) => { dot(c, BX, 700, 37, C.gold2); dot(c, BX, 700, 31, C.gold); yen(c, BX, 700, 32, C.gold2); }, span(t0 - 0.35, t0 + T.fly + 0.06, { at: (t) => {
  const k = EASE.io5(prog(t, t0, t0 + T.fly)), s = EASE.out3(prog(t, t0 - 0.35, t0)), e = prog(t, t0 + T.fly - 0.22, t0 + T.fly + 0.05);
  return { dx: sin(k * PI) * [-26, 26, -26][i], dy: mix(0, DY + 58 - 700, k), z: 100 * s * (1 - 0.55 * EASE.in(e)), o: 100 * (1 - EASE.in(prog(e, 0.6, 1))), r: sin(k * PI * 2) * 12 };
} }), JP));

// ---------- カレンダー ----------
const KX = 1086, KY = 470, calIn = (t) => EASE.out3(prog(t, T.cal, T.cal + 0.7)), cal = () => span(T.cal, LAST, { at: (t) => ({ dx: 0, dy: 40 * (1 - calIn(t)), o: 100 * calIn(t) }) });
const cell = (i, j) => [KX - 72 + i * 36, KY + 2 + j * 36];
drawing('カレンダー', [KX, KY], (c) => { c.beginPath(); c.roundRect(KX - 112, KY - 118, 224, 236, 16); c.fillStyle = C.white; c.fill(); c.strokeStyle = C.main; c.lineWidth = 8; c.stroke(); }, cal(), JP);
drawing('カレンダーの見出し', [KX, KY], (c) => { c.fillStyle = C.main; rr(c, KX - 112, KY - 118, 224, 78, [14, 14, 0, 0]); c.fill(); for (const x of [-58, 58]) seg(c, 13, C.dark, [KX + x, KY - 134], [KX + x, KY - 106]); c.fillStyle = C.mid; for (let j = 0; j < 3; j++) for (let i = 0; i < 5; i++) if (!(j === 2 && i > 2)) { const [x, y] = cell(i, j); rr(c, x - 10, y - 10, 20, 20, 5); c.fill(); } }, cal(), JP);
const dayText = letters(GLYPHS, '振替日', 50, 6);
track('カレンダーの文字', span(T.cal, LAST, area(C.white, (t) => { const v = cal().at(t); return { x: KX + v.dx, y: KY - 74 + v.dy, o: v.o, pts: dayText }; })));
const K = [cell(0, 1), cell(1, 1), cell(2, 1), cell(3, 1)];
track('今日の印', span(T.cal + 0.4, LAST, disc(C.gold, (t) => {
  const v = cal().at(t); let p = K[0]; T.day.forEach((d, i) => { const k = EASE.io(prog(t, d - 0.18, d + 0.18)); p = [mix(p[0], K[i + 1][0], k), mix(p[1], K[i + 1][1], k)]; });
  const e = prog(t, T.day[2] + 0.1, T.day[2] + 0.5); return { x: p[0] + v.dx, y: p[1] + v.dy, d: 30 + 10 * EASE.back(e) * (e > 0 ? 1 : 0), o: 100 * EASE.io(prog(t, T.cal + 0.4, T.cal + 0.8)) };
})));
const ripple = (name, t0, x, y, r0, r1, dx, dur = 0.9, w = 7) => track(name, span(t0, t0 + dur, disc(C.gold, (t) => { const k = prog(t, t0, t0 + dur); return { x: x + dx(t), y, d: 2 * mix(r0, r1, EASE.out3(k)), o: 90 * (1 - EASE.io(k)) }; }, { stroke: w })));
ripple('振替日の波紋', T.day[2] + 0.12, ...K[3], 20, 74, () => 0);

// ---------- 納税完了 ----------
const OX = DX + 98, OY = DY - 122;
ripple('完了の波紋1', T.check, OX, OY, 40, 150, () => 0, 1.1, 9); ripple('完了の波紋2', T.check + 0.18, OX, OY, 40, 200, () => 0, 1.2, 6);
track('完了の丸', span(T.check - 0.1, LAST, disc(C.main, (t) => ({ x: OX, y: OY, d: 104 * EASE.back(prog(t, T.check - 0.1, T.check + 0.3)) }))));
const tick = (t, t0, s) => { const k = EASE.io(prog(t, t0, t0 + 0.38)) * 1.0, A = [-23 * s, 1 * s], B = [-6 * s, 18 * s], D = [25 * s, -17 * s], l1 = hypot(B[0] - A[0], B[1] - A[1]), l2 = hypot(D[0] - B[0], D[1] - B[1]), d = k * (l1 + l2), u = min(1, d / l1), v = max(0, (d - l1) / l2), M = [mix(A[0], B[0], u), mix(A[1], B[1], u)]; return [A, M, [mix(M[0], D[0], v), mix(M[1], D[1], v)]]; };
track('完了のチェック', span(T.check + 0.12, LAST, line(C.white, (t) => ({ x: OX, y: OY, pts: tick(t, T.check + 0.12, 1), w: 13 }))));
const PY = DY + 114, pillIn = (t) => EASE.io(prog(t, T.check + 0.35, T.check + 0.9));
track('「納税完了」の帯', span(T.check + 0.35, LAST, line(C.gold, (t) => { const k = pillIn(t); return { x: DX, y: PY, pts: [[-112 * k, 0], [112 * k, 0]], w: 62 * EASE.out(prog(k, 0, 0.35)) }; })));
const doneText = letters(GLYPHS, '納税完了', 50, 6);
track('「納税完了」の文字', span(T.check + 0.6, LAST, area(C.dark, (t) => ({ x: DX, y: PY, pts: doneText, o: 100 * EASE.io(prog(t, T.check + 0.6, T.check + 1.0)) }))));

// ---------- 家へ届くお知らせ ----------
const A = [OX, OY], B = [448, 540], fly = (k) => { const m = [980, -40], u = 1 - k; return [u * u * A[0] + 2 * u * k * m[0] + k * k * B[0], u * u * A[1] + 2 * u * k * m[1] + k * k * B[1]]; };
const trip = (t) => EASE.io(prog(t, T.msg, T.arrive));
for (let i = 5; i >= 1; i--) track('お知らせの軌跡' + i, span(T.msg + 0.02 * i, T.arrive + 0.05 * i + 0.1, disc(C.gold, (t) => { const k = trip(t - 0.055 * i), p = fly(k); return { x: p[0], y: p[1], d: 20 - 2.4 * i, o: 90 * EASE.io(prog(k, 0, 0.1)) * (1 - EASE.io(prog(k, 0.86, 1))) }; })));
const msgO = (t) => 100 * (1 - EASE.io(prog(t, T.cheer - 0.75, T.cheer - 0.35))), msgZ = (t) => 100 * mix(0.55, 1, EASE.back(prog(t, T.arrive - 0.1, T.arrive + 0.35))) * EASE.out(prog(t, T.msg, T.msg + 0.25));
drawing('お知らせの吹き出し', [0, 0], (c) => { c.fillStyle = C.gold; c.beginPath(); c.arc(0, 0, 36, 0, 2 * PI); c.fill(); c.beginPath(); for (const p of [[-30, 18], [-44, 46], [-8, 34]]) c.lineTo(...p); c.closePath(); c.fill(); }, span(T.msg, T.cheer - 0.35, { at: (t) => { const p = fly(trip(t)); return { dx: p[0], dy: p[1], z: msgZ(t), o: msgO(t) }; } }));
track('お知らせのチェック', span(T.msg, T.cheer - 0.35, line(C.white, (t) => { const p = fly(trip(t)); return { x: p[0], y: p[1], z: msgZ(t), o: msgO(t), pts: tick(9, 0, 0.72), w: 10 }; })));

export const def = { name: 'furikae', dir: 'C:\\picto_furikae\\', FPS, END, under, tracks, camera, cameraCuts, groupName };

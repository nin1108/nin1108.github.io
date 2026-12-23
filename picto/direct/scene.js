// 「ダイレクト納付」 会社のパソコンで「今すぐ納付」を押すと、届け出た口座からすぐに納税が完了する。1920x1080
import { keyed, letters, EASE, mix, prog, sin, PI, min, max } from '../lib/kit.js';
import { stage, C, JP, GLYPHS, rr, seg, hands, cheer } from '../lib/nozei.js';
export const FPS = 60, END = 300; // 5 秒
// 出来事の時刻 (秒)。sound.py と共通
export const T = { click: 1.15, bank: 1.38, coin: 1.55, fly: 0.6, check: 2.15, up: 2.45, cheer: 3.2, out: 4.3 };
const ROOM = 359;
const { def, LAST, span, track, line, area, disc, drawing, all, lag, ripple, inRoom, furniture, person, bank, papers, finish } = stage({
  name: 'direct', FPS, END, T, roomCenter: ROOM, building: 'office',
  // パソコンの画面が大きく映し出されている様子
  behindFrame: ({ track, span, area, LAST, lag }) => track('画面の光', span(0, LAST, area('#cfe5dc', (t) => { const x = 956 + lag(t, 90); return { pts: [[713, 716], [741, 648], [x, 368], [x, 584]], o: 60 }; }))),
});
export { def };

// ---------- 椅子・机・パソコン ----------
const back = (t) => -26 * EASE.io(prog(t, T.up + 0.12, T.up + 0.5)); // 立つときに椅子が下がる
furniture('椅子', [350, 790], (c) => {
  seg(c, 9, C.dark, [364, 812], [364, 862]); seg(c, 10, C.dark, [332, 871], [396, 871]);
  c.fillStyle = C.mid; rr(c, 318, 799, 92, 16, 7); c.fill(); seg(c, 17, C.mid, [324, 800], [310, 706]);
}, back);
furniture('机', [534, 812], (c) => { seg(c, 9, C.dark, [476, 752], [476, 870]); seg(c, 9, C.dark, [600, 752], [600, 870]); c.fillStyle = C.dark; rr(c, 446, 742, 172, 13, 6); c.fill(); });
furniture('パソコン', [510, 706], (c) => { seg(c, 7, C.main, [462, 737], [530, 737]); seg(c, 9, C.main, [531, 735], [552, 678]); });

// ---------- 人物 ----------
const desk = { x: 364, y: 784, t: 9, h: 14, b: 4, sw: 14, hw: 8, ...hands('L', 86, 41, -1), ...hands('R', 82, 43, -1), lx: 424, ly: 865, rx: 440, ry: 865 };
const pose = keyed([
  [0, desk], [T.up - 0.12, desk],
  // 完了に気づいて立ち上がる
  [T.up, { h: 2, t: 4, ...hands('L', 84, 38, -1), ...hands('R', 80, 40, -1), x: 364, y: 784, lx: 424, rx: 440 }],
  [2.78, { x: 372, y: 764, t: 26, b: 6, h: 24, ...hands('L', 44, 70, -1), ...hands('R', 56, 60, -1), lx: 372, ly: 865, rx: 412, ry: 865, sw: 18, hw: 11 }],
  // ガッツポーズ
  [T.cheer - 0.18, { x: 384, y: 751, t: 8, b: 7, h: 13, Lu: -34, Lf: 8, Ru: 34, Rf: -8, sw: 25, hw: 15, lx: 362, rx: 408 }],
  [T.cheer + 0.08, { x: 392, y: 730, t: -4, b: -3, h: -7, ...cheer, sw: 27, lx: 366, rx: 418 }, 'back'],
  [T.cheer + 0.36, { y: 731, t: -2, h: -4, b: -2 }], [T.cheer + 0.52, { y: 740, t: 2, h: 5, b: 2, Lu: -40, Lf: -166, Ru: 40, Rf: 166 }], [T.cheer + 0.68, { y: 730, t: -4, h: -7, b: -3, ...cheer }, 'back'],
  [LAST, { y: 731, t: -3, h: -5, b: -2 }],
]);
const UP = T.up - 0.1, tap = (t, a) => (t > a - 0.14 && t < a + 0.12 ? sin(prog(t, a - 0.14, a + 0.12) * PI) : 0);
person({
  who: '担当者', suit: true, rays: [34, 48, 62], pose, cuts: [['パソコンを操作', 0, UP], ['立ち上がる', UP, T.cheer - 0.2], ['ガッツポーズ', T.cheer - 0.2, LAST]],
  // キーを打つ手。クリックの瞬間だけ右手を大きく上げて下ろす
  wiggle: (t, k) => (t > T.click + 0.2 ? 0 : (t < T.click - 0.25 ? 1 : 0) * sin(t * 2 * PI * 3.2 + (k === 'L' ? PI : 0)) * 5 + (k === 'R' ? 30 * tap(t, T.click - 0.11) : 0)),
});

// 後ろで見守る同僚
const stand = { x: 177, y: 731, t: 5, h: 12, b: 3, sw: 19, hw: 13, ...hands('L', -14, 92, -1), ...hands('R', 14, -22, -1), lx: 159, ly: 865, rx: 199, ry: 865 }, J = T.cheer + 0.07;
person({
  who: '同僚', suit: true, rays: [-62, -48, -34], cuts: [['見守る', 0, UP], ['気づく', UP, T.cheer - 0.2], ['ガッツポーズ', T.cheer - 0.2, LAST]],
  pose: keyed([
    [0, stand], [T.click, { ...stand, h: 16, t: 7 }], [T.check, { ...stand, h: 14 }], [T.up + 0.1, { ...stand, h: 4, t: 1 }],
    [J - 0.18, { x: 177, y: 750, t: 7, b: 7, h: 13, Lu: -34, Lf: 8, Ru: 34, Rf: -8, sw: 25, hw: 15, lx: 155, rx: 201 }],
    [J + 0.08, { y: 730, t: 3, b: 1, h: 3, ...cheer, sw: 27, lx: 153, rx: 203 }, 'back'],
    [J + 0.36, { y: 731, t: 2, h: 1 }], [J + 0.52, { y: 740, t: 5, h: 8, Lu: -40, Lf: -166, Ru: 40, Rf: 166 }], [J + 0.68, { y: 730, t: 3, h: 3, ...cheer }, 'back'], [LAST, { y: 731, t: 2, h: 2 }],
  ]),
});

bank();
papers();

// ---------- パソコンの画面 ----------
const PX = 1086, PY = 472, panel = (t) => lag(t, 90), BY = PY + 52;
const press = (t) => 1 - 0.1 * (EASE.out(prog(t, T.click - 0.05, T.click)) - EASE.out(prog(t, T.click + 0.06, T.click + 0.22)));
drawing('画面', [PX, PY], (c) => { c.beginPath(); c.roundRect(PX - 134, PY - 108, 268, 224, 16); c.fillStyle = C.white; c.fill(); c.strokeStyle = C.main; c.lineWidth = 8; c.stroke(); }, all((t) => ({ dx: panel(t) })), JP);
drawing('画面の見出し', [PX, PY], (c) => { c.fillStyle = C.main; rr(c, PX - 134, PY - 108, 268, 68, [14, 14, 0, 0]); c.fill(); c.fillStyle = C.mid; rr(c, PX - 100, PY - 18, 200, 12, 6); c.fill(); }, all((t) => ({ dx: panel(t) })), JP);
const etax = letters(GLYPHS, 'e-Tax', 54, 2), now = letters(GLYPHS, '今すぐ納付', 40, 2);
track('画面の文字', span(0, LAST, area(C.white, (t) => ({ x: PX + panel(t), y: PY - 74, pts: etax }))));
const dim = '#d3a03c', parts = [['押す前', 0, T.click, C.gold], ['押した後', T.click, LAST, dim]];
track('納付ボタン', parts.map(([label, a, b, col]) => span(a, b, { label, ...line(col, (t) => ({ x: PX + panel(t), y: BY, z: 100 * press(t), pts: [[-80, 0], [80, 0]], w: 72 })) })));
track('納付ボタンの文字', span(0, LAST, area(C.dark, (t) => ({ x: PX + panel(t), y: BY, z: 100 * press(t), pts: now }))));
ripple('クリックの波紋', T.click, PX + 84, BY + 18, 14, 88, () => 0, 0.55);
const arrow = [[0, 0], [0, 46], [11, 36], [19, 54], [28, 50], [20, 33], [35, 32]];
track('カーソル', span(0.55, LAST, line(C.dark, (t) => {
  const k = EASE.io(prog(t, 0.62, T.click - 0.12)), v = tap(t, T.click + 0.01);
  return { x: mix(PX + 140, PX + 84, k) + panel(t), y: mix(PY + 176, BY + 18, k), z: 100 - 12 * v, o: 100 * EASE.io(prog(t, 0.55, 0.75)), pts: arrow, w: 6 };
}, { fill: true, stroke: C.white })));

// ---------- 画面から銀行への合図 ----------
const A = [PX + 134, BY], B = [1560, 700], way = (k) => { const m = [1330, 560], u = 1 - k; return [u * u * A[0] + 2 * u * k * m[0] + k * k * B[0], u * u * A[1] + 2 * u * k * m[1] + k * k * B[1]]; };
for (let i = 3; i >= 0; i--) track('合図' + (i + 1), span(T.click + 0.06, T.bank + 0.16, disc(C.gold, (t) => { const k = EASE.io(prog(t - 0.035 * i, T.click + 0.06, T.bank + 0.04)), p = way(k); return { x: p[0], y: p[1], d: 30 - 5 * i, o: 100 * min(1, k * 9) * (1 - EASE.in(prog(k, 0.85, 1))) }; })));

finish();

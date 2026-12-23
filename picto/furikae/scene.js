// 「振替納税」 くつろいでいる間に、振替日に銀行の口座から自動で納税が完了する。1920x1080
import { keyed, letters, EASE, prog, sin, PI } from '../lib/kit.js';
import { stage, C, JP, GLYPHS, rr, seg, hands, cheer } from '../lib/nozei.js';
export const FPS = 60, END = 300; // 5 秒
// 出来事の時刻 (秒)。sound.py と共通
export const T = { day: 0.95, bank: 1.05, coin: 1.3, fly: 0.7, check: 2.0, up: 2.35, cheer: 3.2, out: 4.3 };
const { def, LAST, span, track, area, disc, drawing, all, lag, ripple, furniture, person, bank, papers, finish } = stage({ name: 'furikae', FPS, END, T, roomCenter: 412 });
export { def };

furniture('ソファ', [410, 780], (c) => {
  seg(c, 9, C.dark, [285, 850], [279, 868]); seg(c, 9, C.dark, [560, 850], [566, 868]);
  c.fillStyle = C.mid; seg(c, 50, C.mid, [262, 800], [232, 680]); rr(c, 238, 784, 352, 68, 24); c.fill(); seg(c, 5, C.line, [300, 818], [566, 818]);
});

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
const UP = T.up - 0.1;
person({
  pose, cuts: [['くつろぐ', 0, UP], ['起き上がる', UP, T.cheer - 0.2], ['ガッツポーズ', T.cheer - 0.2, LAST]], headGap: [['くつろぐ', 0, UP], ['起き上がる', UP, 2.65]],
  bob: (t, rest) => rest * (1 - EASE.io(prog(t, T.up - 0.4, T.up - 0.12))) * sin(t * 2 * PI / 1.1) * 6, // 組んだ足をゆらす
});
bank();
papers();

// ---------- カレンダー ----------
const KX = 1086, KY = 470, cal = () => all((t) => ({ dx: lag(t, 90), dy: 0 }));
const cell = (i, j) => [KX - 72 + i * 36, KY + 2 + j * 36];
drawing('カレンダー', [KX, KY], (c) => { c.beginPath(); c.roundRect(KX - 112, KY - 118, 224, 236, 16); c.fillStyle = C.white; c.fill(); c.strokeStyle = C.main; c.lineWidth = 8; c.stroke(); }, cal(), JP);
drawing('カレンダーの見出し', [KX, KY], (c) => { c.fillStyle = C.main; rr(c, KX - 112, KY - 118, 224, 78, [14, 14, 0, 0]); c.fill(); for (const x of [-58, 58]) seg(c, 13, C.dark, [KX + x, KY - 134], [KX + x, KY - 106]); c.fillStyle = C.mid; for (let j = 0; j < 3; j++) for (let i = 0; i < 5; i++) if (!(j === 2 && i > 2)) { const [x, y] = cell(i, j); rr(c, x - 10, y - 10, 20, 20, 5); c.fill(); } }, cal(), JP);
const dayText = letters(GLYPHS, '振替日', 50, 6);
track('カレンダーの文字', span(0, LAST, area(C.white, (t) => { const v = cal().at(t); return { x: KX + v.dx, y: KY - 74 + v.dy, o: v.o, pts: dayText }; })));
const DAY = cell(3, 1);
track('振替日の印', span(T.day, LAST, disc(C.gold, (t) => ({ x: DAY[0] + cal().at(t).dx, y: DAY[1], d: 42 * EASE.back(prog(t, T.day, T.day + 0.25)) }))));
ripple('振替日の波紋', T.day + 0.08, ...DAY, 20, 74, () => 0, 0.6);

finish();

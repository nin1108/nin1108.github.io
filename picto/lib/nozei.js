// 納税シリーズ共通の舞台: 左に家、右に銀行と「税」の書類。右から入り、納税が終わると人物がガッツポーズをして左へ出る。
import { board, letters, toward, ik, EASE, mix, prog, clamp, rad, sin, cos, PI, min, max, hypot } from './kit.js';
import { capsule, chain } from './shapes.js';
import { GLYPHS } from './glyphs.js';
export const C = { main: '#2f8069', dark: '#1f4f45', mid: '#a3cdbf', pale: '#dfeee8', line: '#8fbfae', bg: '#88ce25', white: '#ffffff', gold: '#e3b451', gold2: '#99701f', glow: '#f8e7b8' };
export const JP = { [C.main]: '緑', [C.dark]: '濃い緑', [C.mid]: '薄緑', [C.pale]: '淡い緑', [C.white]: '白', [C.gold]: '金', [C.gold2]: '濃い金', [C.line]: '線' };
export const G = 880; // 地面
export const rr = (c, x, y, w, h, r) => { c.beginPath(); c.roundRect(x, y, w, h, r); };
export const seg = (c, w, col, ...p) => { c.lineWidth = w; c.strokeStyle = col; c.beginPath(); p.forEach((q, i) => (i ? c.lineTo(...q) : c.moveTo(...q))); c.stroke(); };
export const dot = (c, x, y, r, col) => { c.fillStyle = col; c.beginPath(); c.arc(x, y, r, 0, 2 * PI); c.fill(); };
export const yen = (c, x, y, s, col) => { const w = s * 0.19; seg(c, w, col, [x - s * 0.4, y - s * 0.5], [x, y], [x + s * 0.4, y - s * 0.5]); seg(c, w, col, [x, y], [x, y + s * 0.52]); seg(c, w * 0.86, col, [x - s * 0.34, y + s * 0.06], [x + s * 0.34, y + s * 0.06]); seg(c, w * 0.86, col, [x - s * 0.34, y + s * 0.3], [x + s * 0.34, y + s * 0.3]); };
// 人物の寸法 (部屋に置く前の大きさ)
export const TOR = 98, LEG = 69, ARM = 54, HR = 27, NK = 47;
export const hands = (s, dx, dy, bend) => { let [u, f] = ik([0, 0], [dx, dy], ARM, ARM, bend); if (s === 'L' && u > 100) { u -= 360; f -= 360; } return { [s + 'u']: u, [s + 'f']: f }; };
export const cheer = { Lu: -50, Lf: -174, Ru: 50, Rf: 174 };

/** T = { bank, coin, fly, check, up, cheer, out } (秒)。roomCenter は部屋の中央に来る x 座標 (人物の元の寸法で)、building は 'home' か 'office' */
export function stage({ name, FPS, END, T, roomCenter, behindFrame, building = 'home' }) {
  const LAST = END / FPS, DX = 1560, DY = 232;
  const { tracks, span, track, line, area, disc, drawing } = board(FPS, END);
  const all = (at) => span(0, LAST, { at });
  const ripple = (name, t0, x, y, r0, r1, dx, dur = 0.9, w = 7, color = C.main) => track(name, span(t0, t0 + dur, disc(color, (t) => { const k = prog(t, t0, t0 + dur); return { x: x + dx(t), y, d: 2 * mix(r0, r1, EASE.out3(k)), o: 90 * (1 - EASE.io(k)) }; }, { stroke: w })));

  // ---------- 全体のスライド (YMM4 ではグループ制御) ----------
  const camera = (t) => ({ z: 1, y: 0, x: 1960 * (1 - EASE.out3(prog(t, 0, 0.8))) - 2000 * EASE.in(prog(t, T.out, LAST - 0.02)) });
  const cameraCuts = [['右から入る', 0, 0.8], ['静止', 0.8, T.out], ['左へ出る', T.out, LAST]].map(([label, a, b]) => span(a, b, { label }));
  const groupName = 'スライド';
  // 入るときは家が先、銀行が少し遅れて着く
  const lag = (t, k) => k * (1 - EASE.out3(prog(t, 0.05, 1.0)));
  const far = (t) => lag(t, 160);

  const under = [{ name: '背景', items: [span(0, LAST, { kind: 'rect', color: C.bg, at: () => ({ x: 960, y: 540, w: 1930, h: 1090 }) })] }];

  // ---------- 地面 ----------
  drawing('地面', [960, G + 8], (c) => { c.fillStyle = C.dark; rr(c, 40, G, 1850, 16, 8); c.fill(); }, all());

  // ---------- 建物 (家 / 会社) ----------
  const home = {
    inside() {
      drawing('家の中', [490, 540], (c) => { c.fillStyle = C.white; c.beginPath(); for (const p of [[140, G], [140, 402], [490, 154], [840, 402], [840, G]]) c.lineTo(...p); c.closePath(); c.fill(); c.fillStyle = C.pale; c.beginPath(); for (const p of [[140, 446], [140, 402], [490, 154], [840, 402], [840, 446]]) c.lineTo(...p); c.closePath(); c.fill(); }, all(), JP);
    },
    frame() {
      drawing('家の屋根と壁', [490, 520], (c) => {
        seg(c, 34, C.dark, [66, 452], [490, 150], [914, 452]); seg(c, 20, C.dark, [140, 430], [140, G - 4]); seg(c, 20, C.dark, [840, 430], [840, G - 4]); seg(c, 12, C.dark, [140, 446], [840, 446]);
      }, all());

    },
  };
  const office = {
    inside() {
      drawing('会社の中', [490, 510], (c) => { c.fillStyle = C.white; c.fillRect(140, 440, 700, G - 440); c.fillStyle = C.pale; c.fillRect(140, 140, 700, 306); }, all(), JP);
    },
    frame() {
      drawing('会社の壁と窓', [490, 500], (c) => {
        c.fillStyle = C.mid; for (let i = 0; i < 6; i++) { rr(c, 184 + i * 106, 186, 82, 84, 5); c.fill(); if (i < 1 || i > 4) { rr(c, 184 + i * 106, 316, 82, 84, 5); c.fill(); } }
        seg(c, 20, C.dark, [140, 140], [140, G - 4]); seg(c, 20, C.dark, [840, 140], [840, G - 4]); seg(c, 12, C.dark, [140, 446], [840, 446]);
        c.fillStyle = C.dark; rr(c, 108, 116, 764, 30, 6); c.fill(); rr(c, 290, 316, 400, 84, 10); c.fill();
      }, all(), JP);
      const sign = letters(GLYPHS, '株式会社', 66, 16); track('会社の看板', span(0, LAST, area(C.white, () => ({ x: 490, y: 358, pts: sign }))));
    },
  };
  const place = building === 'office' ? office : home;
  place.inside();
  if (behindFrame) behindFrame({ track, span, area, line, LAST, lag });
  place.frame();
  // 人物と家具は元の寸法で描き、家の中に大きく置く
  const K = 1.18, inRoom = ([x, y]) => [500 + (x - roomCenter) * K, G + (y - G) * K];
  const furniture = (name, center, draw, move = () => 0) => drawing(name, center, draw, all((t) => { const [x, y] = inRoom([center[0] + move(t), center[1]]); return { dx: x - center[0], dy: y - center[1], z: 100 * K }; }), JP);

  /** pose: keyed() のポーズ、cuts: 場面の区切り、bob: 右足の上下、wiggle: 前腕の細かい動き (度)、headGap: 頭の後ろのすき間を出す場面、
      who: 備考に出す名前、suit: スーツとネクタイ、rays: 喜びの線の角度 */
  function person({ pose, cuts, bob = () => 0, wiggle = () => 0, headGap, who = '人物', suit = false, rays = [-80, -60, -40, 40, 60, 80] }) {
    function man(t) {
      const g = (k, l = 0) => pose(k, t - l), rest = 1 - prog(t, T.up - 0.12, T.up), br = sin(t * 2 * PI / 2.6);
      const p = [g('x'), g('y')], a = rad(g('t')), b = rad(g('t') + g('b')), up = (q, r, l) => [q[0] + sin(r) * l, q[1] - cos(r) * l];
      const m = up(p, a, TOR * 0.45), c = up(m, b, TOR * 0.55 + br * 1.1 * (0.4 + rest)), n = [cos(b), sin(b)], o = [cos(a), sin(a)], sw = g('sw'), hw = g('hw');
      const side = (q, v, k) => [q[0] + v[0] * k, q[1] + v[1] * k], sL = side(c, n, -sw), sR = side(c, n, sw), hL = side(p, o, -hw), hR = side(p, o, hw), w = (sw + hw) / 2 * 0.94;
      const arm = (s, k) => { const e = toward(s, g(k + 'u', 0.02), ARM); return [s, e, toward(e, g(k + 'f', 0.05) + wiggle(t, k), ARM)]; };
        const leg = (h, x, y) => { const [u, f] = ik(h, [x, y], LEG, LEG, 1), k = toward(h, u, LEG); return [h, k, toward(k, f, LEG)]; };
      return { head: inRoom(up(c, rad(g('h', 0.03)), NK)), torso: [hL, side(m, n, -w), sL, sR, side(m, n, w), hR].map(inRoom), aL: arm(sL, 'L').map(inRoom), aR: arm(sR, 'R').map(inRoom), lL: leg(hL, g('lx'), g('ly')).map(inRoom), lR: leg(hR, g('rx'), g('ry') + bob(t, rest)).map(inRoom) };
    }
    const scenes = (f, list = cuts) => list.map(([label, a, b]) => span(a, b, { label, ...f(label) }));
    const drawArm = (k) => scenes(() => line(C.main, (t) => ({ pts: man(t)[k], w: 25 * K })));
    track(who + ' 左脚', scenes(() => line(C.main, (t) => ({ pts: man(t).lL, w: 29 * K }))));
    track(who + ' 右脚', scenes(() => line(C.main, (t) => ({ pts: man(t).lR, w: 29 * K }))));
    track(who + ' 左腕', drawArm('aL'));
    track(who + ' 胴', scenes(() => line(C.main, (t) => ({ pts: man(t).torso, w: 27 * K }), { fill: true })));
    if (suit) { // 襟もと (白いシャツ) とネクタイ。横を向いているときは前側に寄せる
      const chest = (t) => {
        const [, mL, sL, sR, mR] = man(t).torso, c = [(sL[0] + sR[0]) / 2, (sL[1] + sR[1]) / 2], m = [(mL[0] + mR[0]) / 2, (mL[1] + mR[1]) / 2], w = hypot(sR[0] - sL[0], sR[1] - sL[1]), l = hypot(m[0] - c[0], m[1] - c[1]);
        const n = [(sR[0] - sL[0]) / w, (sR[1] - sL[1]) / w], d = [(m[0] - c[0]) / l, (m[1] - c[1]) / l], turn = 1 - prog(w, 34, 56), f = -2 * turn;
        return { at: (x, y) => [c[0] + n[0] * (x + f) + d[0] * y, c[1] + n[1] * (x + f) + d[1] * y], h: mix(17, 9, turn) };
      };
      track(who + ' シャツ', scenes(() => area(C.white, (t) => { const { at, h } = chest(t); return { pts: [at(-h, -17), at(h, -17), at(0, 40)] }; })));
      track(who + ' ネクタイ', scenes(() => area(C.dark, (t) => { const { at } = chest(t); return { pts: [at(-5, -17), at(5, -17), at(3, -8), at(7, 30), at(0, 40), at(-7, 30), at(-3, -8)] }; })));
    }
    if (headGap) track('頭のすき間', scenes(() => disc(C.white, (t) => { const h = man(t).head; return { x: h[0], y: h[1], d: (HR * 2 + 11) * K }; }), headGap));
    track(who + ' 頭', scenes(() => disc(C.main, (t) => { const h = man(t).head; return { x: h[0], y: h[1], d: HR * 2 * K }; })));
    track(who + ' 右腕', drawArm('aR'));
    const fists = span(T.cheer - 0.1, LAST, {}); for (const k of ['aL', 'aR']) track(k === 'aL' ? who + ' 左こぶし' : who + ' 右こぶし', { ...fists, ...disc(C.main, (t) => { const h = man(t)[k][2]; return { x: h[0], y: h[1], d: K * mix(25, 35, EASE.out(prog(t, T.cheer - 0.1, T.cheer + 0.15))) }; }) });
    track(who === '人物' ? '喜びの線' : who + ' 喜びの線', span(T.cheer + 0.05, T.cheer + 0.95, area(C.gold, (t) => { const k = EASE.out3(prog(t, T.cheer + 0.05, T.cheer + 0.7)), f = 1 - EASE.in(prog(t, T.cheer + 0.4, T.cheer + 0.95)), h = man(t).head; return { pts: chain(rays.map((d) => { const a = rad(d), r = 64 + 30 * k; return capsule([h[0] + sin(a) * r * 1.35, h[1] + 14 - cos(a) * r], [h[0] + sin(a) * (r + 20 * f) * 1.35, h[1] + 14 - cos(a) * (r + 20 * f)], 7 * f + 0.2); })) }; })));

    return man;
  }
  function bank() {
    // ---------- 銀行 ----------
    const BX = DX, at = (o) => all((t) => ({ dx: far(t), ...(o ? o(t) : {}) }));
    drawing('銀行の奥', [BX, 690], (c) => { c.fillStyle = C.pale; c.fillRect(BX - 214, 570, 428, 270); }, at());
    const lit = (t) => EASE.io(prog(t, T.bank, T.bank + 0.35)) * (1 - 0.75 * EASE.io(prog(t, T.check + 0.3, T.check + 0.9)));
    track('銀行の明かり', span(T.bank, LAST, area(C.glow, (t) => ({ x: BX + far(t), y: 705, pts: [[-212, -135], [212, -135], [212, 135], [-212, 135]], o: 100 * lit(t) }))));
    drawing('銀行', [BX, 640], (c) => {
      c.fillStyle = C.dark; c.beginPath(); for (const p of [[BX - 272, 520], [BX, 392], [BX + 272, 520]]) c.lineTo(...p); c.closePath(); c.fill(); seg(c, 14, C.dark, [BX - 266, 516], [BX, 392], [BX + 266, 516], [BX - 266, 516]);
      rr(c, BX - 250, 516, 500, 62, 5); c.fill(); for (const x of [-190, -66, 66, 190]) { rr(c, BX + x - 25, 578, 50, 244, 3); c.fill(); rr(c, BX + x - 34, 578, 68, 16, 4); c.fill(); rr(c, BX + x - 34, 806, 68, 16, 4); c.fill(); }
      rr(c, BX - 250, 820, 500, 32, 4); c.fill(); rr(c, BX - 286, 850, 572, 30, 4); c.fill();
    }, at());
    const bankText = letters(GLYPHS, '銀行', 46, 12);
    track('銀行の文字', span(0, LAST, area(C.white, (t) => ({ x: BX + far(t), y: 548, pts: bankText }))));
    drawing('銀行の¥マーク', [BX, 466], (c) => { dot(c, BX, 466, 34, C.gold); yen(c, BX, 466, 34, C.dark); }, at(), JP);

  }
  function papers() {
    // ---------- 書類 (税) ----------
    const BX = DX, HIT = T.coin + T.fly, bump = (t) => (t > HIT ? Math.exp(-(t - HIT) * 9) * sin((t - HIT) * 17) : 0);
    const doc = () => all((t) => ({ dx: far(t), dy: -6 * bump(t) }));
    ripple('完了の波紋1', T.check, DX + 98, DY - 122, 40, 150, () => 0, 0.7, 10, C.white); ripple('完了の波紋2', T.check + 0.12, DX + 98, DY - 122, 40, 200, () => 0, 0.8, 7, C.white); // 書類の後ろで広がる
    drawing('納付書', [DX, DY], (c) => { c.beginPath(); c.roundRect(DX - 104, DY - 132, 208, 252, 14); c.fillStyle = C.white; c.fill(); c.strokeStyle = C.main; c.lineWidth = 8; c.stroke(); }, doc(), JP);
    const taxText = letters(GLYPHS, '税', 150);
    track('納付書の文字', span(0, LAST, area(C.main, (t) => { const v = doc().at(t); return { x: DX + v.dx, y: DY - 14 + v.dy, pts: taxText }; })));
    drawing('硬貨', [BX, 700], (c) => { dot(c, BX, 700, 46, C.gold2); dot(c, BX, 700, 39, C.gold); yen(c, BX, 700, 41, C.gold2); }, span(T.coin - 0.3, HIT + 0.06, { at: (t) => {
      const k = EASE.io(prog(t, T.coin, HIT)), e = prog(t, HIT - 0.16, HIT + 0.05);
      return { dy: mix(0, DY - 700, k), z: 100 * EASE.back(prog(t, T.coin - 0.3, T.coin)) * (1 - 0.5 * EASE.in(e)), o: 100 * (1 - EASE.in(prog(e, 0.5, 1))) };
    } }), JP);

  }
  function finish() {
    // ---------- 納税完了 ----------
    const OX = DX + 98, OY = DY - 122;
    track('完了の丸のふち', span(T.check - 0.1, LAST, disc(C.white, (t) => ({ x: OX, y: OY, d: 122 * EASE.back(prog(t, T.check - 0.1, T.check + 0.18)) }))));
    track('完了の丸', span(T.check - 0.1, LAST, disc(C.main, (t) => ({ x: OX, y: OY, d: 104 * EASE.back(prog(t, T.check - 0.1, T.check + 0.18)) }))));
    const tick = (t, t0, s) => { const k = EASE.io(prog(t, t0, t0 + 0.24)) * 1.0, A = [-23 * s, 1 * s], B = [-6 * s, 18 * s], D = [25 * s, -17 * s], l1 = hypot(B[0] - A[0], B[1] - A[1]), l2 = hypot(D[0] - B[0], D[1] - B[1]), d = k * (l1 + l2), u = min(1, d / l1), v = max(0, (d - l1) / l2), M = [mix(A[0], B[0], u), mix(A[1], B[1], u)]; return [A, M, [mix(M[0], D[0], v), mix(M[1], D[1], v)]]; };
    track('完了のチェック', span(T.check + 0.06, LAST, line(C.white, (t) => ({ x: OX, y: OY, pts: tick(t, T.check + 0.06, 1), w: 13 }))));
    const PY = DY + 114, pillIn = (t) => EASE.io(prog(t, T.check + 0.12, T.check + 0.42));
    track('「納税完了」の帯のふち', span(T.check + 0.12, LAST, line(C.white, (t) => { const k = pillIn(t); return { x: DX, y: PY, pts: [[-112 * k, 0], [112 * k, 0]], w: 78 * EASE.out(prog(k, 0, 0.35)) }; })));
    track('「納税完了」の帯', span(T.check + 0.12, LAST, line(C.gold, (t) => { const k = pillIn(t); return { x: DX, y: PY, pts: [[-112 * k, 0], [112 * k, 0]], w: 62 * EASE.out(prog(k, 0, 0.35)) }; })));
    const doneText = letters(GLYPHS, '納税完了', 50, 6);
    track('「納税完了」の文字', span(T.check + 0.26, LAST, area(C.dark, (t) => ({ x: DX, y: PY, pts: doneText, o: 100 * EASE.io(prog(t, T.check + 0.26, T.check + 0.46)) }))));

  }
  const def = { name, dir: `C:\\picto_${name}\\`, FPS, END, under, tracks, camera, cameraCuts, groupName };
  return { def, LAST, tracks, span, track, line, area, disc, drawing, all, lag, far, ripple, K, inRoom, furniture, person, bank, papers, finish };
}
export { GLYPHS };

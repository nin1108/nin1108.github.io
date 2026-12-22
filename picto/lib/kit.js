// ピクトグラムアニメ共通の道具: 動きの補間・手足の計算・YMM4 と同じ考え方の部品一覧とその描画。
import { vectorize, loopsOf, chain } from './shapes.js';
import { values } from './convert.js';
export const { sin, cos, PI, abs, min, max, hypot, floor, round, atan2, acos } = Math;
export const rad = (d) => d * PI / 180, deg = (r) => r * 180 / PI, clamp = (v, a = 0, b = 1) => min(b, max(a, v)), mix = (a, b, t) => a + (b - a) * t, prog = (t, a, b) => clamp((t - a) / (b - a));
export const EASE = { lin: (t) => t, io: (t) => t * t * (3 - 2 * t), io5: (t) => t ** 3 * (t * (6 * t - 15) + 10), in: (t) => t * t, in3: (t) => t ** 3, out: (t) => 1 - (1 - t) ** 2, out3: (t) => 1 - (1 - t) ** 3, back: (t) => 1 + 2.1 * (t - 1) ** 3 + 1.1 * (t - 1) ** 2 };
/** [[秒, {値の名前: 値}, 動き方], …] */
export function keyed(keys) {
  const tr = {}; for (const [t, v, e = 'io'] of keys) for (const k in v) (tr[k] ||= []).push([t, v[k], e]);
  return (k, t) => { const a = tr[k]; if (t <= a[0][0]) return a[0][1]; for (let i = 1; i < a.length; i++) if (t < a[i][0]) return mix(a[i - 1][1], a[i][1], EASE[a[i][2]]((t - a[i - 1][0]) / (a[i][0] - a[i - 1][0]))); return a[a.length - 1][1]; };
}
// 角度: 0=下 90=右 180=上 -90=左
export const toward = (p, a, l) => [p[0] + sin(rad(a)) * l, p[1] + cos(rad(a)) * l];
export function ik(a, b, l1, l2, bend) {
  const dx = b[0] - a[0], dy = b[1] - a[1], d = clamp(hypot(dx, dy), 6, l1 + l2 - 0.3), base = deg(atan2(dx, dy));
  return [base + bend * deg(acos(clamp((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1))), base - bend * deg(acos(clamp((l2 * l2 + d * d - l1 * l1) / (2 * l2 * d), -1, 1)))];
}

/** 部品の一覧を組み立てる */
export function board(FPS, END) {
  const tracks = [], span = (a, b, o) => ({ start: max(0, round(a * FPS)), end: min(END, round(b * FPS)), ...o });
  const track = (name, items, o = {}) => tracks.push({ name, items: [items].flat(), ...o });
  const line = (color, at, o = {}) => ({ kind: 'line', color, at, ...o });
  const area = (color, at, o = {}) => line(color, (t) => { const v = at(t); return { w: 1, ...v }; }, { fill: true, stroke: 'none', ...o });
  const disc = (color, at, o = {}) => ({ kind: 'circle', color, at, ...o });
  /** canvas で描いた絵を色ごとの図形にして置く。at(t) は dx, dy, z, r, o と、縦横の伸び zx, zy */
  const drawing = (name, center, draw, spans, names = {}, o = {}) => {
    const shapes = vectorize(draw, center);
    shapes.forEach((sh, i) => track(name + (shapes.length > 1 ? ` ${i + 1}${names[sh.color] ? ' ' + names[sh.color] : ''}` : ''), [spans].flat().map((it) => ({ ...it, kind: 'line', color: sh.color, stroke: sh.stroke, fill: true, at: (t) => {
      const v = it.at ? it.at(t) : {}, zx = v.zx ?? 1, zy = v.zy ?? 1;
      return { x: center[0] + (v.dx || 0), y: center[1] + (v.dy || 0), z: v.z, r: v.r, o: v.o, pts: zx === 1 && zy === 1 ? sh.pts : sh.pts.map(([a, b]) => [a * zx, b * zy]), w: sh.w };
    } })), o));
  };
  return { tracks, span, track, line, area, disc, drawing };
}
/** 文字列を 1 つの図形にする (中心が原点) */
export function letters(GLYPHS, str, size, gap = 0) {
  const paper = window.paper, w = [...str].reduce((s, c) => s + GLYPHS[c].w * 100 + gap, -gap), g = new paper.CompoundPath({ insert: false }); let x = -w / 2;
  for (const c of str) { const p = new paper.CompoundPath({ pathData: GLYPHS[c].d, insert: false }); p.fillRule = 'nonzero'; const u = p.unite(undefined, { insert: false }); u.translate(new paper.Point(x, 37)); for (const k of (u.children ? [...u.children] : [u])) g.addChild(k.clone({ insert: false })); x += GLYPHS[c].w * 100 + gap; }
  g.flatten(0.6); return chain(loopsOf(g)).map(([a, b]) => [a * size / 100, b * size / 100]);
}

/** YMM4 と同じ規則で 1 コマ描く (見本動画用) */
export function paint(ctx, def, t) {
  const f = t * def.FPS + 1e-6, act = (tr) => tr.items.find((i) => i.start <= f && f < i.end), cam = def.camera(t);
  const put = (tr, c) => {
    const it = act(tr); if (!it) return; const v = values(it, t); if (v.o <= 0) return;
    ctx.setTransform(c.z, 0, 0, c.z, 960 + c.x, 540 + c.y); ctx.translate(v.X, v.Y); ctx.rotate(rad(v.r)); ctx.scale(v.z / 100, v.z / 100); ctx.globalAlpha = clamp(v.o / 100);
    ctx.fillStyle = it.color; ctx.strokeStyle = it.stroke && typeof it.stroke === 'string' ? it.stroke : it.color; ctx.lineCap = ctx.lineJoin = 'round'; ctx.beginPath();
    if (it.kind === 'circle') { const R = v.d / 2; if (it.stroke) { if (R > 0) { ctx.lineWidth = min(it.stroke, R); ctx.arc(0, 0, max(0, R - ctx.lineWidth / 2), 0, 7); ctx.stroke(); } } else { ctx.arc(0, 0, R, 0, 7); ctx.fill(); } return; }
    if (it.kind === 'rect') { ctx.fillRect(-v.w / 2, -v.h / 2, v.w, v.h); return; }
    for (let i = 0; v['x' + i] !== undefined; i++) ctx.lineTo(v['x' + i], v['y' + i]);
    if (it.fill) { ctx.closePath(); ctx.fill('evenodd'); } if (it.stroke !== 'none' && v.w > 0) { ctx.lineWidth = v.w; ctx.stroke(); }
  };
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1; ctx.fillStyle = '#000'; ctx.fillRect(0, 0, 1920, 1080);
  const still = { z: 1, x: 0, y: 0 }; for (const tr of def.under || []) put(tr, still); for (const tr of def.tracks) put(tr, cam); for (const tr of def.overlays || []) put(tr, still);
}

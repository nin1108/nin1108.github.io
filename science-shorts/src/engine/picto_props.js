// ピクトグラム世界の小道具 (すべて図形で描画)
import { COL, box, rr, poly, clamp, lerp, ease, hash, noise1, fig, drop, tag } from './picto.js';
const D = Math.PI / 180;

export function text(g, s, x, y, size, col = COL.ink, o = {}) {
  g.save(); g.translate(x, y); if (o.rot) g.rotate(o.rot * D); if (o.sx || o.sy) g.scale(o.sx || 1, o.sy || 1);
  g.font = `${o.w || 900} ${size}px "Noto Sans JP"`; g.textAlign = o.al || 'center'; g.textBaseline = 'middle';
  if (o.out) { g.lineJoin = 'round'; g.lineWidth = o.out; g.strokeStyle = o.outCol || '#fff'; g.strokeText(s, 0, 0); }
  g.fillStyle = col; g.fillText(s, 0, 0); const w = g.measureText(s).width; g.restore(); return w;
}
// 誘導標識風の看板: 左の白い欄に章番号, 右に題名。cx,cy は中心
export function signSize(g, title, size = 78) { g.save(); g.font = `900 ${size}px "Noto Sans JP"`; const w = g.measureText(title).width; g.restore(); return w; }
export function sign(g, cx, cy, num, title, col, o = {}) {
  const size = o.size || 78, tw = signSize(g, title, size), nw = num ? 190 : 0, w = tw + 90 + nw, h = o.h || 170;
  g.save(); g.translate(cx, cy); if (o.rot) g.rotate(o.rot * D); g.scale(o.sx ?? 1, o.sy ?? 1);
  if (o.ropes !== 0) { g.fillStyle = COL.g3; for (const s of [-1, 1]) if (o.ropes !== s) g.fillRect(s * w * .36 - 4, -1200, 8, 1200 - h / 2); }
  rr(g, -w / 2 - 10, -h / 2 - 10, w + 20, h + 20, 26, '#fff'); rr(g, -w / 2, -h / 2, w, h, 18, col);
  if (num) { rr(g, -w / 2 + 14, -h / 2 + 14, nw - 14, h - 28, 10, '#fff'); text(g, num, -w / 2 + 7 + nw / 2, 3, 48, col); }
  text(g, title, nw / 2, 3, size, '#fff');
  g.restore(); return { w, h };
}
export function board(g, x, y, s, col = COL.ink, size = 64, o = {}) { // 立て看板 (足元 x,y)
  g.save(); g.translate(x, y); if (o.rot) g.rotate(o.rot * D); g.scale(o.sx ?? 1, 1);
  g.font = `900 ${size}px "Noto Sans JP"`; const w = g.measureText(s).width + size, h = size * 1.7;
  box(g, -6, -h - 90, 12, h + 90, COL.g3); rr(g, -w / 2, -h - 120, w, h, 12, col); text(g, s, 0, -h / 2 - 118, size, '#fff'); g.restore();
}
export function flag(g, x, y, h, col, t = 0, dir = 1, label) {
  box(g, x - 3, y - h, 6, h, COL.ink); const w = h * .55, q = h * .36; g.fillStyle = col; g.beginPath(); g.moveTo(x, y - h);
  for (let i = 0; i <= 10; i++) g.lineTo(x + dir * w * i / 10, y - h + Math.sin(i * .7 - t * 7) * h * .022 * i / 4);
  for (let i = 10; i >= 0; i--) g.lineTo(x + dir * w * i / 10, y - h + q + Math.sin(i * .7 - t * 7) * h * .022 * i / 4); g.fill();
  if (label) text(g, label, x + dir * w / 2, y - h + q / 2, q * .6, '#fff');
}
export function ring(g, x, y, r, front = true, c1 = COL.red) { // 浮き輪 (奥/手前に分けて描く)
  g.save(); g.lineWidth = r * .42; g.strokeStyle = '#fff'; g.beginPath(); g.ellipse(x, y, r, r * .3, 0, front ? 0 : Math.PI, front ? Math.PI : Math.PI * 2); g.stroke();
  g.strokeStyle = c1; for (let i = 0; i < 3; i++) { const a = (front ? 0 : Math.PI) + (i + .2) * Math.PI / 3; g.beginPath(); g.ellipse(x, y, r, r * .3, 0, a, a + .5); g.stroke(); } g.restore();
}
export function fish(g, x, y, s, dir = 1, col = COL.sea, t = 0) {
  g.save(); g.translate(x, y); g.scale(dir * s, s); g.fillStyle = col; g.beginPath(); g.ellipse(0, 0, 34, 17, 0, 0, 7); g.fill();
  const w = Math.sin(t * 14) * 5; poly(g, [[-28, 0], [-52, -17 + w], [-46, 0], [-52, 17 + w]], col); g.fillStyle = '#fff'; g.beginPath(); g.arc(18, -4, 4, 0, 7); g.fill(); g.restore();
}
export function bubbles(g, t, x, y, h, col = 'rgba(255,255,255,.75)', n = 5, seed = 1) {
  g.fillStyle = col; for (let i = 0; i < n; i++) { const u = (t * .5 + hash(i + seed)) % 1; g.beginPath(); g.arc(x + Math.sin(t * 4 + i * 2) * 10 + (hash(i + 3) - .5) * 30, y - u * h, 5 + 8 * hash(i + 7), 0, 7); g.fill(); }
}
export function mammoth(g, x, y, s, col = '#7A6A5C', ph = 0, dir = 1, out = 0) { // 足元 x,y / s = 肩高 px
  const k = s / 200;
  const body = (e, c, tusk) => {
    g.fillStyle = c;
    const leg = (lx, a) => { g.save(); g.translate(lx, -70); g.rotate(a); g.beginPath(); g.roundRect(-16 - e, -20, 32 + 2 * e, 90 + e, 10); g.fill(); g.restore(); };
    const a = Math.sin(ph * Math.PI) * .22; leg(-78, a); leg(-44, -a); leg(34, -a); leg(66, a);
    g.beginPath(); g.moveTo(-112 - e, -50 + e); g.quadraticCurveTo(-122 - e, -140 - e, -50, -158 - e); g.quadraticCurveTo(10, -200 - e, 52, -190 - e); g.quadraticCurveTo(70, -222 - e, 104, -210 - e); g.quadraticCurveTo(150 + e, -196, 146 + e, -140);
    g.quadraticCurveTo(140, -96 + e, 100, -92 + e); g.lineTo(86, -42 + e); g.quadraticCurveTo(-10, -22 + e, -112 - e, -50 + e); g.fill();
    g.lineCap = 'round'; g.strokeStyle = c; g.lineWidth = 24 + 2 * e; g.beginPath(); g.moveTo(132, -140); g.quadraticCurveTo(160, -70, 146 + Math.sin(ph * 3) * 6, -34); g.stroke();
    g.lineWidth = 9 + 2 * e; g.beginPath(); g.moveTo(-108, -110); g.lineTo(-126, -66); g.stroke();
    if (tusk) { g.strokeStyle = '#fff'; g.lineWidth = 13; g.beginPath(); g.moveTo(122, -112); g.quadraticCurveTo(150, -52, 204, -70); g.quadraticCurveTo(222, -80, 220, -100); g.stroke(); g.strokeStyle = COL.g3; g.lineWidth = 3; g.stroke(); g.lineWidth = 9; g.strokeStyle = '#fff'; g.stroke();
      g.fillStyle = 'rgba(0,0,0,.16)'; g.beginPath(); g.ellipse(74, -150, 20, 30, .2, 0, 7); g.fill(); g.fillStyle = '#fff'; g.beginPath(); g.arc(116, -168, 5, 0, 7); g.fill(); }
  };
  g.save(); g.translate(x, y); g.scale(dir * k, k); if (out) body(out / k, '#fff', false); body(0, col, true); g.restore();
}
export function rex(g, x, y, s, col, ph = 0, dir = 1) { // 恐竜の影絵
  const k = s / 260; g.save(); g.translate(x, y); g.scale(dir * k, k); g.fillStyle = col;
  g.beginPath(); g.moveTo(-190, -120); g.quadraticCurveTo(-90, -170, 0, -178); g.quadraticCurveTo(50, -186, 58, -230); g.quadraticCurveTo(66, -262, 110, -260); g.lineTo(166, -248); g.lineTo(170, -226); g.lineTo(118, -222); g.lineTo(164, -210); g.lineTo(158, -198); g.lineTo(104, -196); g.quadraticCurveTo(96, -130, 40, -98); g.quadraticCurveTo(-10, -70, -60, -96); g.quadraticCurveTo(-120, -120, -190, -120); g.fill();
  g.strokeStyle = col; g.lineCap = 'round'; g.lineJoin = 'round'; const a = Math.sin(ph * Math.PI) * 22; g.lineWidth = 26; for (const [q, b] of [[-16, a], [10, -a]]) { g.beginPath(); g.moveTo(q, -100); g.lineTo(q + 18 + b * .6, -50); g.lineTo(q - 6 + b, -8); g.lineTo(q + 22 + b, -8); g.stroke(); }
  g.lineWidth = 9; g.beginPath(); g.moveTo(76, -146); g.lineTo(104, -136); g.lineTo(108, -120); g.stroke(); g.fillStyle = COL.bg; g.beginPath(); g.arc(104, -244, 4, 0, 7); g.fill(); g.restore();
}
export function ammonite(g, x, y, r, col) {
  g.save(); g.translate(x, y); g.fillStyle = col; g.beginPath(); g.arc(0, -r, r, 0, 7); g.fill(); g.strokeStyle = COL.bg; g.lineWidth = r * .09; g.beginPath(); for (let a = 0; a < 15; a += .2) { const q = r * .92 * a / 15; g.lineTo(Math.cos(a) * q, -r + Math.sin(a) * q); } g.stroke();
  g.strokeStyle = col; g.lineWidth = r * .13; g.lineCap = 'round'; for (let i = 0; i < 4; i++) { g.beginPath(); g.moveTo(r * .8, -r * .4 + i * r * .09); g.quadraticCurveTo(r * 1.4, -r * .5 + i * r * .2, r * 1.7, -r * .7 + i * r * .3); g.stroke(); } g.restore();
}
export function castle(g, x, y, s, col) { const k = s / 200; g.save(); g.translate(x, y); g.scale(k, k); poly(g, [[-100, 0], [100, 0], [82, -50], [-82, -50]], col); let w = 150, yy = -50; for (let i = 0; i < 3; i++) { box(g, -w / 2 + 14, yy - 40, w - 28, 40, col); poly(g, [[-w / 2 - 8, yy - 36], [w / 2 + 8, yy - 36], [w / 2 - 26, yy - 60], [-w / 2 + 26, yy - 60]], col); yy -= 52; w -= 34; } poly(g, [[-34, yy], [34, yy], [0, yy - 30]], col); g.restore(); }
export function tower(g, x, y, w, h, col, win = COL.bg) { box(g, x - w / 2, y - h, w, h, col); for (let r = 0; r * 44 < h - 60; r++) for (let c = 0; c < 3; c++) box(g, x - w / 2 + w * (.14 + c * .27), y - h + 24 + r * 44, w * .16, 22, win); }
export function volcano(g, x, y, w, h, col, lava, t = 0, puff = true) { // 火山島 (断面なし)
  if (puff) for (let i = 0; i < 4; i++) { const u = (t * .45 + i / 4) % 1; g.save(); g.globalAlpha *= (1 - u) * .9; g.fillStyle = COL.g1; g.beginPath(); g.arc(x + u * 60 + Math.sin(i * 3) * 12, y - h - 20 - u * 150, 14 + u * 36, 0, 7); g.fill(); g.restore(); }
  poly(g, [[x - w / 2, y], [x - w * .1, y - h], [x + w * .1, y - h], [x + w / 2, y]], col);
  poly(g, [[x - w * .1, y - h], [x + w * .1, y - h], [x + w * .15, y - h * .8], [x + w * .07, y - h * .68], [x + w * .02, y - h * .82], [x - w * .05, y - h * .6], [x - w * .15, y - h * .8]], lava);
}
export function palm(g, x, y, s, t = 0) { g.save(); g.translate(x, y); g.rotate(Math.sin(t * 5) * .06); g.strokeStyle = '#9A7B55'; g.lineWidth = s * .09; g.lineCap = 'round'; g.beginPath(); g.moveTo(0, 0); g.quadraticCurveTo(s * .12, -s * .5, 0, -s); g.stroke(); g.strokeStyle = '#3DA85B'; g.lineWidth = s * .08; for (const a of [-160, -125, -55, -20]) { g.beginPath(); g.moveTo(0, -s); g.quadraticCurveTo(Math.cos(a * D) * s * .35, -s + Math.sin(a * D) * s * .4, Math.cos(a * D) * s * .55, -s + Math.sin(a * D) * s * .12 + s * .12); g.stroke(); } g.restore(); }
// 動くベルト: 折れ線 pts に沿ってブロックが流れる (プレートの断面)
export function belt(g, pts, th, off, col, seam, gap = 120) {
  const L = [0]; for (let i = 1; i < pts.length; i++) L.push(L[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]));
  const at = d => { let i = 1; while (i < pts.length - 1 && L[i] < d) i++; const u = (d - L[i - 1]) / (L[i] - L[i - 1]), a = pts[i - 1], b = pts[i], n = Math.hypot(b[0] - a[0], b[1] - a[1]); return { x: a[0] + (b[0] - a[0]) * u, y: a[1] + (b[1] - a[1]) * u, nx: -(b[1] - a[1]) / n, ny: (b[0] - a[0]) / n, a: Math.atan2(b[1] - a[1], b[0] - a[0]) }; };
  const T = L[L.length - 1]; g.save(); g.lineJoin = 'round'; g.lineCap = 'butt';
  const up = [], dn = []; for (let d = 0; d <= T; d += 14) { const p = at(d), s = p.ny > 0 ? 1 : -1; up.push([p.x, p.y]); dn.push([p.x + p.nx * th * s, p.y + p.ny * th * s]); }
  poly(g, [...up, ...dn.reverse()], col); g.strokeStyle = seam; g.lineWidth = 9;
  for (let d = ((off % gap) + gap) % gap; d < T; d += gap) { const p = at(d), s = p.ny > 0 ? 1 : -1; g.beginPath(); g.moveTo(p.x, p.y); g.lineTo(p.x + p.nx * th * s, p.y + p.ny * th * s); g.stroke(); }
  g.lineWidth = 14; g.beginPath(); up.forEach(p => g.lineTo(...p)); g.stroke(); g.restore(); return { at, T };
}
export function rock(g, x, y, r, col, rot = 0, kind = 0) { g.save(); g.translate(x, y); g.rotate(rot); if (kind === 2) { poly(g, [[-r * 1.3, r * .7], [-r * .3, -r], [r * .3, -r], [r * 1.3, r * .7]], col); poly(g, [[-r * .3, -r], [r * .3, -r], [r * .52, -r * .62], [0, -r * .4], [-r * .52, -r * .62]], '#fff'); } else if (kind === 1) { g.fillStyle = col; g.beginPath(); g.roundRect(-r, -r * .7, 2 * r, 1.4 * r, r * .5); g.fill(); g.fillStyle = 'rgba(255,255,255,.35)'; for (let i = 0; i < 6; i++) { g.beginPath(); g.arc((hash(i + 1) - .5) * r * 1.4, (hash(i + 5) - .5) * r, r * .08, 0, 7); g.fill(); } } else poly(g, [[-r, -r * .3], [-r * .3, -r * .8], [r * .7, -r * .65], [r, r * .2], [r * .4, r * .75], [-r * .8, r * .6]], col); g.restore(); }
export function snow(g, t, n = 60, col = '#fff', W = 1920, H = 1080, v = 1) { g.fillStyle = col; for (let i = 0; i < n; i++) { const sp = (90 + 120 * hash(i + 3)) * v; const y = (hash(i) * H + t * sp) % (H + 40) - 20, x = ((hash(i + 40) * W - t * 60 * v + Math.sin(t * 1.5 + i) * 24) % W + W) % W; g.beginPath(); g.arc(x, y, 4 + 6 * hash(i + 90), 0, 7); g.fill(); } }
export function fire(g, t, x, y, s) { for (let i = 0; i < 2; i++) { g.save(); g.translate(x, y); g.rotate((i ? 1 : -1) * 1.3); g.fillStyle = '#7A5A3C'; g.fillRect(-9, -s * .6, 18, s * 1.1); g.restore(); } const f = Math.floor(t * 9); for (const [c, q] of [[COL.red, 1], ['#FF8A2A', .7], [COL.yel, .42]]) { const j = (hash(f + q * 10) - .5) * s * .2; g.fillStyle = c; g.beginPath(); g.moveTo(x - s * .42 * q, y); g.quadraticCurveTo(x - s * .5 * q, y - s * .5 * q, x + j, y - s * 1.2 * q); g.quadraticCurveTo(x + s * .55 * q, y - s * .5 * q, x + s * .42 * q, y); g.fill(); } }
export function earth(g, x, y, r, t = 0) { // 地球の胴体
  g.save(); g.beginPath(); g.arc(x, y, r, 0, 7); g.fillStyle = COL.E; g.fill(); g.clip(); g.fillStyle = '#4CB56B'; for (const [a, b, c, d] of [[-.5, -.4, .42, .3], [-.1, .2, .3, .42], [.5, -.3, .4, .34], [.55, .45, .25, .16]]) { g.beginPath(); g.ellipse(x + a * r, y + b * r, c * r, d * r, .4, 0, 7); g.fill(); } g.fillStyle = '#fff'; g.beginPath(); g.ellipse(x, y - r, r * .62, r * .26, 0, 0, 7); g.fill(); g.beginPath(); g.ellipse(x, y + r, r * .55, r * .2, 0, 0, 7); g.fill(); g.restore();
}
export function note(g, t, x, y, col = COL.ink) { for (let i = 0; i < 2; i++) { const u = (t * .8 + i * .5) % 1; g.save(); g.globalAlpha *= 1 - u; g.translate(x + u * 60 + Math.sin(u * 9) * 14, y - u * 90); g.fillStyle = col; g.beginPath(); g.ellipse(0, 0, 13, 9, -.4, 0, 7); g.fill(); g.fillRect(8, -46, 6, 46); poly(g, [[8, -46], [30, -34], [30, -22], [14, -32]], col); g.restore(); } }
export function binoc(g, J, col = COL.ink) { const [x, y] = J.head, f = Math.sign(J.f) || 1; rr(g, x + (f > 0 ? 10 : -10 - 40 * J.k / 3), y - 12, 40 * J.k / 3, 24, 5, col); }
export function rod(g, J, len, bend, tipCb) { const [x, y] = J.nF, f = Math.sign(J.f) || 1; g.strokeStyle = '#8B6B45'; g.lineWidth = 7; g.lineCap = 'round'; g.beginPath(); g.moveTo(x - f * 20, y + 12); const tx = x + f * len, ty = y - len * .62 + bend; g.quadraticCurveTo(x + f * len * .5, y - len * .55, tx, ty); g.stroke(); return [tx, ty]; }
export function shovel(g, a, b, col = COL.g3) { const dx = b[0] - a[0], dy = b[1] - a[1], n = Math.hypot(dx, dy) || 1, ux = dx / n, uy = dy / n; g.save(); g.lineCap = 'round'; g.strokeStyle = '#8B6B45'; g.lineWidth = 9; const ex = b[0] + ux * 90, ey = b[1] + uy * 90; g.beginPath(); g.moveTo(a[0] - ux * 40, a[1] - uy * 40); g.lineTo(ex, ey); g.stroke(); g.translate(ex, ey); g.rotate(Math.atan2(uy, ux)); rr(g, -6, -22, 58, 44, 12, col); g.restore(); }
export function sun(g, x, y, r, t, col = COL.yel) { g.save(); g.translate(x, y); g.fillStyle = col; g.beginPath(); g.arc(0, 0, r, 0, 7); g.fill(); for (let i = 0; i < 10; i++) { g.save(); g.rotate(i * Math.PI / 5 + t * .3); g.beginPath(); g.roundRect(r * 1.25, -r * .09, r * .42, r * .18, r * .09); g.fill(); g.restore(); } g.restore(); }

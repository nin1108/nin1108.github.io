// canvas の描画命令を記録し、色ごとに 1 つの多角形 (YMM4 の「線」図形で塗れる形) にまとめる。
const paper = window.paper; paper.setup(new paper.Size(10, 10));
const { sin, cos, PI, hypot, ceil, max, abs, sqrt } = Math;
class Recorder {
  constructor() { this.ops = []; this.m = new DOMMatrix(); this.st = []; this.subs = []; this.lineWidth = 1; }
  save() { this.st.push([DOMMatrix.fromMatrix(this.m), this.fillStyle, this.strokeStyle, this.lineWidth]); }
  restore() { [this.m, this.fillStyle, this.strokeStyle, this.lineWidth] = this.st.pop(); }
  translate(x, y) { this.m.translateSelf(x, y); } rotate(a) { this.m.rotateSelf(a * 180 / PI); } scale(x, y = x) { this.m.scaleSelf(x, y); }
  P(x, y) { const p = this.m.transformPoint({ x, y }); return [p.x, p.y]; }
  beginPath() { this.subs = []; }
  get cur() { if (!this.subs.length) this.subs.push({ pts: [] }); return this.subs[this.subs.length - 1]; }
  moveTo(x, y) { this.subs.push({ pts: [this.P(x, y)] }); this.at = [x, y]; }
  lineTo(x, y) { this.cur.pts.push(this.P(x, y)); this.at = [x, y]; }
  curve(f, n) { for (let i = 1; i <= n; i++) this.lineTo(...f(i / n)); }
  quadraticCurveTo(a, b, x, y) { const [p, q] = this.at; this.curve((t) => { const u = 1 - t; return [u * u * p + 2 * u * t * a + t * t * x, u * u * q + 2 * u * t * b + t * t * y]; }, 6); }
  bezierCurveTo(a, b, c, d, x, y) { const [p, q] = this.at; this.curve((t) => { const u = 1 - t; return [u ** 3 * p + 3 * u * u * t * a + 3 * u * t * t * c + t ** 3 * x, u ** 3 * q + 3 * u * u * t * b + 3 * u * t * t * d + t ** 3 * y]; }, hypot(x - p, y - q) > 230 ? 28 : 8); }
  arc(x, y, r, a, b) { while (b < a) b += 2 * PI; b = Math.min(b, a + 2 * PI); const n = max(3, ceil((b - a) / (2 * Math.acos(max(0, 1 - 0.3 / max(r, 0.2)))))); for (let i = 0; i <= n; i++) { const t = a + (b - a) * i / n; this.lineTo(x + cos(t) * r, y + sin(t) * r); } }
  closePath() { this.cur.closed = true; }
  rect(x, y, w, h) { this.moveTo(x, y); this.lineTo(x + w, y); this.lineTo(x + w, y + h); this.lineTo(x, y + h); this.closePath(); }
  roundRect(x, y, w, h, r) {
    const [a, b, c, d] = Array.isArray(r) ? r : [r, r, r, r]; this.subs.push({ pts: [] });
    const k = (cx, cy, q, s) => (q ? this.arc(cx, cy, q, s, s + PI / 2) : this.lineTo(cx, cy));
    k(x + a, y + a, a, PI); k(x + w - b, y + b, b, 1.5 * PI); k(x + w - c, y + h - c, c, 0); k(x + d, y + h - d, d, 0.5 * PI); this.closePath();
  }
  fillRect(x, y, w, h) { const s = this.subs; this.beginPath(); this.rect(x, y, w, h); this.fill(); this.subs = s; }
  fill() { this.ops.push({ fill: true, color: this.fillStyle, subs: this.subs.map((s) => ({ ...s })) }); }
  stroke() { this.ops.push({ color: this.strokeStyle, w: this.lineWidth * sqrt(abs(this.m.a * this.m.d - this.m.b * this.m.c)), subs: this.subs.map((s) => ({ ...s })) }); }
}
const poly = (pts) => new paper.Path({ segments: pts, closed: true, insert: false });
const circle = (p, r) => { const n = max(10, ceil(PI / Math.acos(max(0, 1 - 0.3 / max(r, 0.2))))); return poly(Array.from({ length: n }, (_, i) => [p[0] + cos(i / n * 2 * PI) * r, p[1] + sin(i / n * 2 * PI) * r])); };
const join = (list) => list.reduce((a, b) => a.unite(b, { insert: false }));
function area(op) {
  if (op.fill) return join(op.subs.filter((s) => s.pts.length > 2).map((s) => poly(s.pts)));
  const out = [], r = op.w / 2;
  for (const s of op.subs) { const P = s.closed ? [...s.pts, s.pts[0]] : s.pts; P.forEach((p, i) => { out.push(circle(p, r)); if (!i) return; const q = P[i - 1], l = hypot(p[0] - q[0], p[1] - q[1]); if (l < 0.01) return; const x = -(p[1] - q[1]) / l * r, y = (p[0] - q[0]) / l * r; out.push(poly([[q[0] + x, q[1] + y], [p[0] + x, p[1] + y], [p[0] - x, p[1] - y], [q[0] - x, q[1] - y]])); }); }
  return join(out);
}
/** 離れた形や穴を、幅のない切れ目でつないで 1 本の輪郭にする */
export function chain(loops) { const o = loops[0][0]; return loops.flatMap((l, i) => (i ? [...l, l[0], o] : [...l, l[0]])); }
/** 形のずれが 0.15 以内に収まる範囲で点を減らす */
function tidy(P) {
  const n = P.length, far = P.reduce((m, p, i) => (hypot(p[0] - P[0][0], p[1] - P[0][1]) > hypot(P[m][0] - P[0][0], P[m][1] - P[0][1]) ? i : m), 0), Q = [...P, P[0]], keep = new Set([0, far]);
  const go = (a, b) => {
    const [x, y] = Q[a], dx = Q[b][0] - x, dy = Q[b][1] - y, l = hypot(dx, dy); let w = 0.15, at = -1;
    for (let i = a + 1; i < b; i++) { const e = l < 1e-6 ? hypot(Q[i][0] - x, Q[i][1] - y) : abs(dx * (Q[i][1] - y) - dy * (Q[i][0] - x)) / l; if (e > w) { w = e; at = i; } }
    if (at > 0) { keep.add(at); go(a, at); go(at, b); }
  };
  go(0, far); go(far, n); return [...keep].filter((i) => i < n).sort((a, b) => a - b).map((i) => P[i]);
}
export const loopsOf = (u) => (u.children || [u]).map((c) => c.segments.map((s) => [s.point.x, s.point.y])).map(tidy).filter((l) => l.length > 2);
/** 描画関数 → [{ color, stroke, w, pts }] (奥 → 手前) */
export function vectorize(draw, center) {
  const g = new Recorder(); draw(g);
  const at = (P) => P.map(([x, y]) => [x - center[0], y - center[1]]), key = (o) => JSON.stringify(o.subs);
  if (g.ops.length === 2 && g.ops[0].fill && !g.ops[1].fill && key(g.ops[0]) === key(g.ops[1])) return [{ color: g.ops[0].color, stroke: g.ops[1].color, w: g.ops[1].w, pts: at(tidy(g.ops[0].subs[0].pts)) }];
  const runs = [];
  for (const o of g.ops) { const l = runs[runs.length - 1]; if (l && l.color === o.color) l.a.push(area(o)); else runs.push({ color: o.color, a: [area(o)] }); }
  return runs.map((r) => { const loops = loopsOf(join(r.a)); return { color: r.color, stroke: 'none', w: 1, pts: at(chain(loops)) }; });
}
/** 丸い端の線分を多角形に */
export function capsule([x0, y0], [x1, y1], w) {
  const a = Math.atan2(y1 - y0, x1 - x0), r = max(0.05, w / 2), o = [];
  for (const [x, y, s] of [[x1, y1, -PI / 2], [x0, y0, PI / 2]]) for (let i = 0; i <= 3; i++) { const t = a + s + i * PI / 3; o.push([x + cos(t) * r, y + sin(t) * r]); }
  return o;
}
/** 太さのある折れ線の輪郭 */
export function ribbon(P, w) {
  const L = [], R = [], d = (a, b) => { const l = hypot(b[0] - a[0], b[1] - a[1]) || 1; return [(b[0] - a[0]) / l, (b[1] - a[1]) / l]; };
  P.forEach((p, i) => { const a = d(P[max(0, i - 1)], P[i] === P[0] ? P[1] : p), b = i < P.length - 1 ? d(p, P[i + 1]) : a; let x = -(a[1] + b[1]), y = a[0] + b[0]; const l = hypot(x, y) || 1; x /= l; y /= l; const k = w / 2 / max(0.45, x * -b[1] + y * b[0]); L.push([p[0] + x * k, p[1] + y * k]); R.unshift([p[0] - x * k, p[1] - y * k]); });
  return [...L, ...R];
}

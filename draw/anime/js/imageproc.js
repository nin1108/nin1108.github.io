// 画像処理: 背景除去・距離変換・細線化による関節の自動推定・パーツの塗り分け・パーツ画像の生成。

export const MAX_SIDE = 1200;

// ---------- 読み込み ----------
/** 画像を最大 MAX_SIDE に縮小し、絵のある範囲で切り抜いたキャンバス (元の色のまま) を返す */
export function importImage(img, opts = {}) {
  const s = Math.min(1, MAX_SIDE / Math.max(img.naturalWidth || img.width, img.naturalHeight || img.height));
  const w = Math.max(1, Math.round((img.naturalWidth || img.width) * s));
  const h = Math.max(1, Math.round((img.naturalHeight || img.height) * s));
  const c = document.createElement('canvas');
  c.width = w; c.height = h;
  const ctx = c.getContext('2d', { willReadFrequently: true });
  ctx.drawImage(img, 0, 0, w, h);
  const id = ctx.getImageData(0, 0, w, h);
  const { alpha } = computeAlpha(id, w, h, opts.threshold ?? 60, opts.bgMode ?? 'auto');
  let x0 = w, y0 = h, x1 = -1, y1 = -1;
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    if (alpha[y * w + x] > 24) { if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; }
  }
  if (x1 < 0) return c;
  const m = 12;
  x0 = Math.max(0, x0 - m); y0 = Math.max(0, y0 - m); x1 = Math.min(w - 1, x1 + m); y1 = Math.min(h - 1, y1 + m);
  const out = document.createElement('canvas');
  out.width = x1 - x0 + 1; out.height = y1 - y0 + 1;
  out.getContext('2d').drawImage(c, x0, y0, out.width, out.height, 0, 0, out.width, out.height);
  return out;
}

/** 背景の色から透明度を求める。bgMode: 'auto' | 'alpha' | 'color' | 'outside' */
export function computeAlpha(id, w, h, threshold, bgMode = 'auto') {
  const d = id.data;
  const N = w * h;
  const alpha = new Uint8Array(N);
  // 縁の画素で判定
  const border = [];
  for (let x = 0; x < w; x++) { border.push(x, (h - 1) * w + x); }
  for (let y = 0; y < h; y++) { border.push(y * w, y * w + w - 1); }
  let transparent = 0;
  for (const i of border) if (d[i * 4 + 3] < 200) transparent++;
  let mode = bgMode;
  if (mode === 'auto') mode = transparent / border.length > 0.3 ? 'alpha' : 'color';
  if (mode === 'alpha') {
    for (let i = 0; i < N; i++) alpha[i] = d[i * 4 + 3];
    return { alpha, mode, bg: null };
  }
  const med = (k) => { const a = border.map((i) => d[i * 4 + k]).sort((p, q) => p - q); return a[a.length >> 1]; };
  const bg = [med(0), med(1), med(2)];
  const t0 = threshold * 0.5, t1 = threshold * 1.5;
  // 背景色からの距離
  const D = new Float32Array(N);
  for (let i = 0; i < N; i++) {
    const r = d[i * 4] - bg[0], g = d[i * 4 + 1] - bg[1], b = d[i * 4 + 2] - bg[2];
    D[i] = Math.sqrt(r * r + g * g + b * b);
  }
  // 近くのはっきりした色 (5x5 の最大) と、内側かどうか (3x3 の最小)
  const filt = (src, rad, useMax) => {
    const tmp = new Float32Array(N), out = new Float32Array(N);
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
      let v = src[y * w + x];
      for (let k = -rad; k <= rad; k++) { const xx = x + k; if (xx < 0 || xx >= w) continue; const u = src[y * w + xx]; v = useMax ? Math.max(v, u) : Math.min(v, u); }
      tmp[y * w + x] = v;
    }
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
      let v = tmp[y * w + x];
      for (let k = -rad; k <= rad; k++) { const yy = y + k; if (yy < 0 || yy >= h) continue; const u = tmp[yy * w + x]; v = useMax ? Math.max(v, u) : Math.min(v, u); }
      out[y * w + x] = v;
    }
    return out;
  };
  const near = filt(D, 2, true);
  const inner = filt(D, 1, false);
  const dist = (i) => D[i];
  // 縁の画素は「近くの色に対してどれだけ混ざっているか」を透明度にする (白っぽいフチが出ないように)
  const ramp = (i) => {
    const v = D[i];
    let a;
    if (v < t0) a = 0;
    else if (inner[i] >= t1) a = 1;
    else a = Math.min(1, v / Math.max(near[i], t1));
    return Math.round(a * (d[i * 4 + 3] / 255) * 255);
  };
  if (mode === 'outside') {
    // 外側とつながった背景だけを透明にする
    for (let i = 0; i < N; i++) alpha[i] = d[i * 4 + 3];
    const seen = new Uint8Array(N);
    const stack = [];
    for (const i of border) if (dist(i) < t1 && !seen[i]) { seen[i] = 1; stack.push(i); }
    while (stack.length) {
      const i = stack.pop();
      alpha[i] = ramp(i);
      const x = i % w, y = (i / w) | 0;
      const nb = [x > 0 ? i - 1 : -1, x < w - 1 ? i + 1 : -1, y > 0 ? i - w : -1, y < h - 1 ? i + w : -1];
      for (const j of nb) if (j >= 0 && !seen[j] && dist(j) < t1) { seen[j] = 1; stack.push(j); }
    }
  } else {
    for (let i = 0; i < N; i++) alpha[i] = ramp(i);
  }
  return { alpha, mode, bg };
}

/** 透明度つきの画像データ・マスク・距離変換を作る */
export function processSource(srcCanvas, threshold, bgMode) {
  const w = srcCanvas.width, h = srcCanvas.height;
  const ctx = srcCanvas.getContext('2d', { willReadFrequently: true });
  const id = ctx.getImageData(0, 0, w, h);
  const { alpha, mode, bg } = computeAlpha(id, w, h, threshold, bgMode);
  const N = w * h;
  const rgba = new ImageData(w, h);
  const o = rgba.data, s = id.data;
  const mask = new Uint8Array(N);
  for (let i = 0; i < N; i++) {
    const a = alpha[i];
    mask[i] = a >= 128 ? 1 : 0;
    if (!a) continue;
    let r = s[i * 4], g = s[i * 4 + 1], b = s[i * 4 + 2];
    if (bg && a < 255) {
      // 背景色のにじみを取り除く
      const f = a / 255;
      r = (r - (1 - f) * bg[0]) / f; g = (g - (1 - f) * bg[1]) / f; b = (b - (1 - f) * bg[2]) / f;
    }
    o[i * 4] = r; o[i * 4 + 1] = g; o[i * 4 + 2] = b; o[i * 4 + 3] = a;
  }
  return { w, h, rgba, alpha, mask, dt: distanceTransform(mask, w, h), mode };
}

// ---------- 距離変換 (Felzenszwalb) ----------
const INF = 1e20;
function edt1d(f, n, d, v, z) {
  let k = 0;
  v[0] = 0; z[0] = -INF; z[1] = INF;
  for (let q = 1; q < n; q++) {
    let s = ((f[q] + q * q) - (f[v[k]] + v[k] * v[k])) / (2 * q - 2 * v[k]);
    while (s <= z[k]) { k--; s = ((f[q] + q * q) - (f[v[k]] + v[k] * v[k])) / (2 * q - 2 * v[k]); }
    k++; v[k] = q; z[k] = s; z[k + 1] = INF;
  }
  k = 0;
  for (let q = 0; q < n; q++) { while (z[k + 1] < q) k++; d[q] = (q - v[k]) * (q - v[k]) + f[v[k]]; }
}
export function distanceTransform(mask, w, h) {
  const g = new Float64Array(w * h);
  for (let i = 0; i < g.length; i++) g[i] = mask[i] ? INF : 0;
  const n = Math.max(w, h);
  const f = new Float64Array(n), d = new Float64Array(n), v = new Int32Array(n), z = new Float64Array(n + 1);
  for (let x = 0; x < w; x++) {
    for (let y = 0; y < h; y++) f[y] = g[y * w + x];
    edt1d(f, h, d, v, z);
    for (let y = 0; y < h; y++) g[y * w + x] = d[y];
  }
  for (let y = 0; y < h; y++) {
    for (let x = 0; x < w; x++) f[x] = g[y * w + x];
    edt1d(f, w, d, v, z);
    for (let x = 0; x < w; x++) g[y * w + x] = d[x];
  }
  const out = new Float32Array(w * h);
  for (let i = 0; i < out.length; i++) out[i] = Math.sqrt(g[i]);
  return out;
}

// ---------- 関節の自動推定 ----------
const N8 = [[-1, -1], [0, -1], [1, -1], [1, 0], [1, 1], [0, 1], [-1, 1], [-1, 0]];

function components(m, w, h) {
  const comp = new Int32Array(w * h).fill(-1);
  const list = [];
  for (let i = 0; i < w * h; i++) {
    if (!m[i] || comp[i] >= 0) continue;
    const id = list.length;
    const c = { id, area: 0, minx: w, miny: h, maxx: 0, maxy: 0, sx: 0, sy: 0 };
    const st = [i];
    comp[i] = id;
    while (st.length) {
      const k = st.pop();
      const x = k % w, y = (k / w) | 0;
      c.area++; c.sx += x; c.sy += y;
      if (x < c.minx) c.minx = x; if (x > c.maxx) c.maxx = x; if (y < c.miny) c.miny = y; if (y > c.maxy) c.maxy = y;
      for (const [dx, dy] of N8) {
        const nx = x + dx, ny = y + dy;
        if (nx < 0 || ny < 0 || nx >= w || ny >= h) continue;
        const j = ny * w + nx;
        if (m[j] && comp[j] < 0) { comp[j] = id; st.push(j); }
      }
    }
    c.cx = c.sx / c.area; c.cy = c.sy / c.area;
    list.push(c);
  }
  return { comp, list };
}

/** Zhang-Suen 細線化 */
function thin(m, w, h) {
  const img = Uint8Array.from(m);
  const at = (x, y) => (x < 0 || y < 0 || x >= w || y >= h ? 0 : img[y * w + x]);
  let changed = true;
  const del = [];
  while (changed) {
    changed = false;
    for (let pass = 0; pass < 2; pass++) {
      del.length = 0;
      for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
        if (!img[y * w + x]) continue;
        const p = [at(x, y - 1), at(x + 1, y - 1), at(x + 1, y), at(x + 1, y + 1), at(x, y + 1), at(x - 1, y + 1), at(x - 1, y), at(x - 1, y - 1)];
        const B = p.reduce((a, b) => a + b, 0);
        if (B < 2 || B > 6) continue;
        let A = 0;
        for (let k = 0; k < 8; k++) if (!p[k] && p[(k + 1) % 8]) A++;
        if (A !== 1) continue;
        if (pass === 0) { if (p[0] * p[2] * p[4] || p[2] * p[4] * p[6]) continue; }
        else if (p[0] * p[2] * p[6] || p[0] * p[4] * p[6]) continue;
        del.push(y * w + x);
      }
      if (del.length) { changed = true; for (const i of del) img[i] = 0; }
    }
  }
  return img;
}

/** 骨格線の各画素を分類する。deg = 周囲 8 画素を一周したときの 0→1 の回数 (1: 端点, 2: 線の途中, 3 以上: 分岐) */
function skelGraph(sk, w, h) {
  const deg = new Uint8Array(w * h);
  const pts = [];
  const ring = [[0, -1], [1, -1], [1, 0], [1, 1], [0, 1], [-1, 1], [-1, 0], [-1, -1]];
  for (let i = 0; i < w * h; i++) {
    if (!sk[i]) continue;
    pts.push(i);
    const x = i % w, y = (i / w) | 0;
    const v = ring.map(([dx, dy]) => { const nx = x + dx, ny = y + dy; return nx >= 0 && ny >= 0 && nx < w && ny < h && sk[ny * w + nx] ? 1 : 0; });
    let cn = 0;
    for (let k = 0; k < 8; k++) if (!v[k] && v[(k + 1) % 8]) cn++;
    const n = v.reduce((a, b) => a + b, 0);
    deg[i] = n === 0 ? 0 : cn === 0 ? 2 : cn;
  }
  return { deg, pts };
}
function neighbors(sk, w, h, i) {
  const x = i % w, y = (i / w) | 0;
  const out = [];
  for (const [dx, dy] of N8) {
    const nx = x + dx, ny = y + dy;
    if (nx >= 0 && ny >= 0 && nx < w && ny < h && sk[ny * w + nx]) out.push(ny * w + nx);
  }
  return out;
}
/** 骨格線上の最短経路 (ダイクストラ風の BFS) */
function bfs(sk, w, h, src) {
  const dist = new Float32Array(w * h).fill(Infinity);
  const prev = new Int32Array(w * h).fill(-1);
  dist[src] = 0;
  let frontier = [src];
  while (frontier.length) {
    const next = [];
    for (const i of frontier) {
      for (const j of neighbors(sk, w, h, i)) {
        const dx = (j % w) - (i % w), dy = ((j / w) | 0) - ((i / w) | 0);
        const nd = dist[i] + (dx && dy ? 1.414 : 1);
        if (nd < dist[j] - 1e-6) { dist[j] = nd; prev[j] = i; next.push(j); }
      }
    }
    frontier = next;
  }
  return { dist, prev };
}
function pathFrom(prev, target) {
  const p = [];
  for (let i = target; i >= 0; i = prev[i]) p.push(i);
  return p.reverse();
}
function prune(sk, w, h, minLen) {
  for (let round = 0; round < 3; round++) {
    const { deg, pts } = skelGraph(sk, w, h);
    let removed = false;
    for (const e of pts) {
      if (deg[e] !== 1 || !sk[e]) continue;
      const branch = [e];
      const inB = new Set(branch);
      let cur = e, hitJunction = false;
      while (branch.length <= minLen) {
        const nb = neighbors(sk, w, h, cur).filter((j) => !inB.has(j));
        if (!nb.length) break;
        if (nb.some((j) => deg[j] >= 3)) { hitJunction = true; break; }
        // 4 近傍を優先して進む
        const cx = cur % w, cy = (cur / w) | 0;
        nb.sort((a, b) => (Math.abs((a % w) - cx) + Math.abs(((a / w) | 0) - cy)) - (Math.abs((b % w) - cx) + Math.abs(((b / w) | 0) - cy)));
        for (const j of nb) inB.add(j);
        cur = nb[0];
        branch.push(...nb);
      }
      if (hitJunction && branch.length <= minLen) {
        for (const i of branch) sk[i] = 0;
        removed = true;
      }
    }
    if (!removed) break;
  }
}

export function templateRig(proc) {
  const b = maskBounds(proc);
  const cx = (b.x0 + b.x1) / 2, w = b.x1 - b.x0, hh = b.y1 - b.y0;
  const P = (fx, fy) => ({ x: cx + fx * w, y: b.y0 + fy * hh });
  return buildHumanoid({
    head: P(0, 0.02), neck: P(0, 0.22), pelvis: P(0, 0.56),
    shoulderL: P(-0.12, 0.26), elbowL: P(-0.28, 0.4), handL: P(-0.36, 0.54),
    shoulderR: P(0.12, 0.26), elbowR: P(0.28, 0.4), handR: P(0.36, 0.54),
    kneeL: P(-0.1, 0.77), footL: P(-0.14, 0.97), kneeR: P(0.1, 0.77), footR: P(0.14, 0.97),
  });
}
function maskBounds(proc) {
  const { w, h, mask } = proc;
  let x0 = w, y0 = h, x1 = 0, y1 = 0;
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) if (mask[y * w + x]) { if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; }
  if (x1 < x0) return { x0: 0, y0: 0, x1: w, y1: h };
  return { x0, y0, x1, y1 };
}
function buildHumanoid(p) {
  const J = [];
  let id = 1;
  const add = (name, parent, pt) => { const j = { id: id++, name, parent, x: pt.x, y: pt.y }; J.push(j); return j.id; };
  const pelvis = add('骨盤', null, p.pelvis);
  const neck = add('首', pelvis, p.neck);
  const head = add('頭', neck, p.head);
  const arm = (side, s) => {
    const sh = p['shoulder' + s] ? add(`${side}肩`, neck, p['shoulder' + s]) : neck;
    const el = add(`${side}ひじ`, sh, p['elbow' + s]);
    const ha = add(`${side}手`, el, p['hand' + s]);
    return [sh !== neck ? sh : null, el, ha];
  };
  const leg = (side, s) => {
    const kn = add(`${side}ひざ`, pelvis, p['knee' + s]);
    const fo = add(`${side}足`, kn, p['foot' + s]);
    return [kn, fo];
  };
  const [shL, elL, haL] = arm('左', 'L');
  const [shR, elR, haR] = arm('右', 'R');
  const [knL, foL] = leg('左', 'L');
  const [knR, foR] = leg('右', 'R');
  // 画面右側の手足を体の後ろに、左側を前に置く
  const zOrder = [foR, knR, haR, elR, shR, neck, head, foL, knL, shL, elL, haL].filter(Boolean);
  return { joints: J, zOrder, nextId: id };
}

/** 画像から人型の関節を推定。失敗したら null */
export function autoRig(proc, dbg = null) {
  const fail = (why) => { if (dbg) dbg.why = why; return null; };
  const { w, h, mask } = proc;
  const sc = Math.min(1, 160 / Math.max(w, h));
  const sw = Math.max(1, Math.round(w * sc)), sh = Math.max(1, Math.round(h * sc));
  const m = new Uint8Array(sw * sh);
  for (let y = 0; y < sh; y++) for (let x = 0; x < sw; x++) {
    const ox = Math.min(w - 1, Math.floor((x + 0.5) / sc)), oy = Math.min(h - 1, Math.floor((y + 0.5) / sc));
    m[y * sw + x] = mask[oy * w + ox];
  }
  const { comp, list } = components(m, sw, sh);
  if (!list.length) return fail('no comp');
  const total = list.reduce((a, c) => a + c.area, 0);
  const main = list.reduce((a, c) => (c.area > a.area ? c : a), list[0]);
  const mainH = main.maxy - main.miny + 1;
  // 離れた丸い頭
  let headComp = null;
  for (const c of list) {
    if (c === main) continue;
    const bw = c.maxx - c.minx + 1, bh = c.maxy - c.miny + 1;
    const round = c.area / (bw * bh) > 0.5 && bw / bh > 0.55 && bw / bh < 1.8;
    if (c.area > total * 0.012 && c.area < total * 0.45 && round && c.cy < main.miny + mainH * 0.45) {
      if (!headComp || c.area > headComp.area) headComp = c;
    }
  }
  const mm = new Uint8Array(sw * sh);
  for (let i = 0; i < mm.length; i++) mm[i] = comp[i] === main.id ? 1 : 0;
  const sk = thin(mm, sw, sh);
  prune(sk, sw, sh, Math.max(3, Math.round(mainH * 0.07)));
  const { deg, pts } = skelGraph(sk, sw, sh);
  if (dbg) dbg.skel = { sk, sw, sh, sc };
  if (dbg) Object.assign(dbg, { comps: list.length, head: !!headComp, sk: pts.length, ends: pts.filter((i) => deg[i] === 1).length });
  if (pts.length < 10) return fail('short skel');
  const XY = (i) => ({ x: i % sw, y: (i / sw) | 0 });
  let ends = pts.filter((i) => deg[i] === 1);
  let headPt = null, neckIdx = -1;
  if (headComp) {
    headPt = { x: headComp.cx, y: headComp.cy };
    const bottom = { x: headComp.cx, y: headComp.maxy };
    let best = Infinity;
    for (const i of pts) {
      const p = XY(i);
      const dd = (p.x - bottom.x) ** 2 + (p.y - bottom.y) ** 2;
      if (dd < best) { best = dd; neckIdx = i; }
    }
    // 近くに分岐点 (肩の線と胴体の線が交わる所) があれば、そこを首にする
    const lim = Math.sqrt(best) + mainH * 0.12;
    let bj = Infinity;
    for (const i of pts) {
      if (deg[i] < 3) continue;
      const p = XY(i);
      const dd = Math.hypot(p.x - bottom.x, p.y - bottom.y);
      if (dd < lim && dd < bj) { bj = dd; neckIdx = i; }
    }
    // 首の近くの端点は頭とみなさない
    ends = ends.filter((i) => { const p = XY(i); return Math.hypot(p.x - XY(neckIdx).x, p.y - XY(neckIdx).y) > mainH * 0.08; });
  } else {
    if (ends.length < 5) return fail('ends<5 nohead ' + ends.length);
    const top = ends.reduce((a, i) => (XY(i).y < XY(a).y ? i : a), ends[0]);
    headPt = XY(top);
    ends = ends.filter((i) => i !== top);
    // 頭の端点から最初の分岐点が首
    let prev = -1, cur = top, guard = 0;
    while (deg[cur] < 3 && guard++ < sw * sh) {
      const nb = neighbors(sk, sw, sh, cur).filter((j) => j !== prev);
      if (!nb.length) break;
      prev = cur; cur = nb[0];
    }
    neckIdx = cur;
  }
  if (ends.length < 4) return fail('ends<4 ' + ends.length);
  const fromNeck = bfs(sk, sw, sh, neckIdx);
  ends = ends.filter((i) => isFinite(fromNeck.dist[i]));
  if (ends.length < 4) return fail('reach<4');
  // 足 = いちばん下の 2 点、手 = 残りのうち首から遠い 2 点
  const byY = ends.slice().sort((a, b) => XY(b).y - XY(a).y);
  const feet = byY.slice(0, 2);
  const rest = byY.slice(2).sort((a, b) => fromNeck.dist[b] - fromNeck.dist[a]);
  const hands = rest.slice(0, 2);
  // 骨盤 = 両足を結ぶ経路のうち首にいちばん近い点
  const f0 = bfs(sk, sw, sh, feet[0]);
  const legPath = pathFrom(f0.prev, feet[1]);
  if (legPath.length < 3) return fail('legpath');
  let pelvisIdx = legPath.reduce((a, i) => (fromNeck.dist[i] < fromNeck.dist[a] ? i : a), legPath[0]);
  const torso = pathFrom(fromNeck.prev, pelvisIdx);
  const torsoSet = new Set(torso);
  const nearTorso = (i) => {
    const p = XY(i);
    for (const t of torso) { const q = XY(t); if (Math.abs(p.x - q.x) <= 1.5 && Math.abs(p.y - q.y) <= 1.5) return true; }
    return false;
  };
  const bend = (path) => {
    const a = XY(path[0]), b = XY(path[path.length - 1]);
    const L = Math.hypot(b.x - a.x, b.y - a.y) || 1;
    let best = -1, bi = path[path.length >> 1];
    for (const i of path) {
      const p = XY(i);
      const dd = Math.abs((b.x - a.x) * (a.y - p.y) - (a.x - p.x) * (b.y - a.y)) / L;
      if (dd > best) { best = dd; bi = i; }
    }
    if (best > L * 0.12) return XY(bi);
    // ほぼまっすぐなら弧長の中点
    let len = 0;
    const seg = [];
    for (let k = 1; k < path.length; k++) { const p = XY(path[k - 1]), q = XY(path[k]); len += Math.hypot(q.x - p.x, q.y - p.y); seg.push(len); }
    const half = len / 2;
    const k = seg.findIndex((v) => v >= half);
    return XY(path[Math.max(0, k)]);
  };
  // 経路上でいちばん鋭く曲がる点 (範囲 from..to)
  const corner = (path, from, to) => {
    const k = Math.max(2, Math.round(mainH * 0.03));
    let best = 0, bi = -1;
    for (let i = Math.max(k, from); i < Math.min(path.length - k, to); i++) {
      const a = XY(path[i - k]), b = XY(path[i]), c = XY(path[i + k]);
      const v1x = b.x - a.x, v1y = b.y - a.y, v2x = c.x - b.x, v2y = c.y - b.y;
      const l = Math.hypot(v1x, v1y) * Math.hypot(v2x, v2y);
      if (!l) continue;
      const ang = Math.acos(Math.max(-1, Math.min(1, (v1x * v2x + v1y * v2y) / l)));
      if (ang > best) { best = ang; bi = i; }
    }
    return best > 1.0 ? bi : -1;
  };
  const armInfo = hands.map((hd) => {
    const p = pathFrom(fromNeck.prev, hd).reverse(); // 手 → 首
    let shIdx = neckIdx;
    for (const i of p) { if (torsoSet.has(i) || nearTorso(i)) { shIdx = i; break; } }
    let toSh = p.slice(0, p.indexOf(shIdx) + 1);
    // 首から横に出てから下に曲がる腕は、その曲がり角を肩にする
    const fromNeckSide = toSh.slice().reverse();
    const c = corner(fromNeckSide, 1, Math.round(fromNeckSide.length * 0.35));
    if (c > 0) {
      shIdx = fromNeckSide[c];
      toSh = fromNeckSide.slice(c).reverse();
    }
    const elbow = bend(toSh.length > 2 ? toSh : p);
    return { hand: XY(hd), shoulder: XY(shIdx), elbow };
  });
  const fromPelvis = bfs(sk, sw, sh, pelvisIdx);
  const legInfo = feet.map((ft) => {
    const p = pathFrom(fromPelvis.prev, ft).reverse();
    return { foot: XY(ft), knee: bend(p) };
  });
  const up = (p) => ({ x: (p.x + 0.5) / sc, y: (p.y + 0.5) / sc });
  let neck = XY(neckIdx);
  if (headComp) {
    // 離れた頭なら、首の回転の中心を胴体の上の縁まで上げる
    let y = neck.y;
    while (y - 1 >= 0 && m[(y - 1) * sw + neck.x]) y--;
    const top = y + Math.max(1, Math.round(mainH * 0.03));
    if (top < neck.y) neck = { x: neck.x, y: top };
  }
  const pelvis = XY(pelvisIdx);
  // 頭: 首から頭の中心へ伸ばし、頭のてっぺんまで
  let head = headPt;
  {
    const dx = head.x - neck.x, dy = head.y - neck.y, L = Math.hypot(dx, dy) || 1;
    let x = head.x, y = head.y;
    for (let k = 0; k < sh; k++) {
      const nx = x + dx / L, ny = y + dy / L;
      const ix = Math.round(nx), iy = Math.round(ny);
      if (ix < 0 || iy < 0 || ix >= sw || iy >= sh || !m[iy * sw + ix]) break;
      x = nx; y = ny;
    }
    head = { x, y };
  }
  const arms = armInfo.sort((a, b) => a.hand.x - b.hand.x);
  const legs = legInfo.sort((a, b) => a.foot.x - b.foot.x);
  const sep = (p) => Math.hypot(p.x - neck.x, p.y - neck.y) > mainH * 0.06;
  return buildHumanoid({
    head: up(head), neck: up(neck), pelvis: up(pelvis),
    shoulderL: sep(arms[0].shoulder) ? up(arms[0].shoulder) : null, elbowL: up(arms[0].elbow), handL: up(arms[0].hand),
    shoulderR: sep(arms[1].shoulder) ? up(arms[1].shoulder) : null, elbowR: up(arms[1].elbow), handR: up(arms[1].hand),
    kneeL: up(legs[0].knee), footL: up(legs[0].foot), kneeR: up(legs[1].knee), footR: up(legs[1].foot),
  });
}

// ---------- 塗り分け ----------
function segDist(px, py, ax, ay, bx, by) {
  const vx = bx - ax, vy = by - ay;
  const L = vx * vx + vy * vy;
  let t = L ? ((px - ax) * vx + (py - ay) * vy) / L : 0;
  t = t < 0 ? 0 : t > 1 ? 1 : t;
  const dx = ax + vx * t - px, dy = ay + vy * t - py;
  return dx * dx + dy * dy;
}
export function bonesOf(joints) {
  const byId = new Map(joints.map((j) => [j.id, j]));
  const out = [];
  for (const j of joints) {
    if (j.parent == null) continue;
    const p = byId.get(j.parent);
    if (p) out.push({ id: j.id, ax: p.x, ay: p.y, bx: j.x, by: j.y, parent: p });
  }
  return out;
}

/** パーツごとに一番大きな塊だけを残し、小さな飛び地はまわりのパーツへ移す */
function cleanIslands(lab, w, h) {
  const N = w * h;
  const comp = new Int32Array(N).fill(-1);
  const comps = [];
  const stack = [];
  for (let i = 0; i < N; i++) {
    if (lab[i] <= 0 || comp[i] >= 0) continue;
    const l = lab[i], id = comps.length;
    const pix = [];
    comp[i] = id; stack.push(i);
    while (stack.length) {
      const k = stack.pop();
      pix.push(k);
      const x = k % w, y = (k / w) | 0;
      if (x > 0 && comp[k - 1] < 0 && lab[k - 1] === l) { comp[k - 1] = id; stack.push(k - 1); }
      if (x < w - 1 && comp[k + 1] < 0 && lab[k + 1] === l) { comp[k + 1] = id; stack.push(k + 1); }
      if (y > 0 && comp[k - w] < 0 && lab[k - w] === l) { comp[k - w] = id; stack.push(k - w); }
      if (y < h - 1 && comp[k + w] < 0 && lab[k + w] === l) { comp[k + w] = id; stack.push(k + w); }
    }
    comps.push({ l, pix });
  }
  const biggest = new Map();
  for (const c of comps) if (!biggest.has(c.l) || c.pix.length > biggest.get(c.l)) biggest.set(c.l, c.pix.length);
  for (const c of comps) {
    if (c.pix.length >= biggest.get(c.l) * 0.25) continue;
    // まわりで一番多いパーツへ
    const count = new Map();
    for (const k of c.pix) {
      const x = k % w, y = (k / w) | 0;
      for (const j of [x > 0 ? k - 1 : -1, x < w - 1 ? k + 1 : -1, y > 0 ? k - w : -1, y < h - 1 ? k + w : -1]) {
        if (j < 0) continue;
        const v = lab[j];
        if (v > 0 && v !== c.l) count.set(v, (count.get(v) || 0) + 1);
      }
    }
    let best = -1, bn = 0;
    for (const [v, n] of count) if (n > bn) { bn = n; best = v; }
    if (best > 0) for (const k of c.pix) lab[k] = best;
  }
}

/** 骨ごとの太さ (骨の線上の距離変換の中央値) と、優先する親の骨 */
export function boneInfo(proc, bones) {
  const { w, h, dt } = proc;
  const thick = new Map();
  for (const b of bones) {
    const L = Math.hypot(b.bx - b.ax, b.by - b.ay);
    const steps = Math.max(2, Math.ceil(L));
    const vals = [];
    // 両端 (ほかのパーツとの境目) を除いた中ほどの太さ
    for (let k = Math.floor(steps * 0.15); k <= Math.ceil(steps * 0.85); k++) {
      const x = Math.round(b.ax + ((b.bx - b.ax) * k) / steps), y = Math.round(b.ay + ((b.by - b.ay) * k) / steps);
      if (x < 0 || y < 0 || x >= w || y >= h) continue;
      const v = dt[y * w + x];
      if (v > 0) vals.push(v);
    }
    vals.sort((p, q) => p - q);
    thick.set(b.id, vals.length ? vals[Math.floor(vals.length * 0.75)] : 0);
  }
  const byJoint = new Map(bones.map((b) => [b.id, b]));
  const anchor = new Map();
  // 中心 (根元) から出る骨のうち、いちばん太いものを胴体とみなす
  const rootKids = bones.filter((b) => !byJoint.has(b.parent.id));
  const trunk = rootKids.reduce((m, b) => (!m || thick.get(b.id) > thick.get(m.id) ? b : m), null);
  for (const b of bones) {
    const pb = byJoint.get(b.parent.id);
    const a = pb || (trunk && trunk !== b && thick.get(trunk.id) > thick.get(b.id) ? trunk : null);
    if (a && thick.get(a.id) > 0) anchor.set(b.id, a);
  }
  return { thick, anchor, trunk };
}

/** 各画素を骨に割り当てる。形の内側を伝う距離 (測地距離) で近い骨を選ぶ */
export function segment(proc, joints, overrides) {
  const { w, h, mask } = proc;
  const N = w * h;
  const lab = new Int16Array(N).fill(-1);
  const bones = bonesOf(joints);
  if (!bones.length) return lab;
  const MAX = 0x7fffffff;
  const dist = new Int32Array(N).fill(MAX);
  const B = 15;
  const buckets = Array.from({ length: B }, () => []);
  let pending = 0;
  for (const b of bones) {
    const L = Math.hypot(b.bx - b.ax, b.by - b.ay);
    const steps = Math.max(1, Math.ceil(L * 2));
    for (let k = 0; k <= steps; k++) {
      const x = Math.round(b.ax + ((b.bx - b.ax) * k) / steps), y = Math.round(b.ay + ((b.by - b.ay) * k) / steps);
      if (x < 0 || y < 0 || x >= w || y >= h) continue;
      const i = y * w + x;
      if (!mask[i] || dist[i] === 0) continue;
      dist[i] = 0; lab[i] = b.id; buckets[0].push(i); pending++;
    }
  }
  let cur = 0;
  while (pending > 0) {
    const bucket = buckets[cur % B];
    while (bucket.length) {
      const i = bucket.pop();
      pending--;
      if (dist[i] !== cur) continue;
      const x = i % w, y = (i / w) | 0;
      for (let k = 0; k < 8; k++) {
        const nx = x + N8[k][0], ny = y + N8[k][1];
        if (nx < 0 || ny < 0 || nx >= w || ny >= h) continue;
        const j = ny * w + nx;
        if (!mask[j]) continue;
        const nd = cur + (k % 2 === 0 ? 14 : 10);
        if (nd < dist[j]) { dist[j] = nd; lab[j] = lab[i]; buckets[nd % B].push(j); pending++; }
      }
    }
    cur++;
  }
  // 骨から届かなかった部分 (離れた頭など) は直線距離で
  for (let i = 0; i < N; i++) {
    if (!mask[i] || lab[i] >= 0) continue;
    const x = i % w, y = (i / w) | 0;
    let best = Infinity, bid = -1;
    for (const b of bones) { const d = segDist(x, y, b.ax, b.ay, b.bx, b.by); if (d < best) { best = d; bid = b.id; } }
    lab[i] = bid;
  }
  // 親 (または胴体) の体の内側にある画素は親のものにする。
  // 子のパーツを回しても、親の形に欠けが出ないようにするため
  // 「親の体」= 親の骨に沿って形の内側に収まる最大の円を並べた範囲
  const info = boneInfo(proc, bones);
  const cover = new Map();
  const coverOf = (a) => {
    if (cover.has(a.id)) return cover.get(a.id);
    const m = new Uint8Array(N);
    const L = Math.hypot(a.bx - a.ax, a.by - a.ay);
    const steps = Math.max(1, Math.ceil(L));
    const dt = proc.dt;
    // 胴体は骨の両端の先 (肩・腰の丸み) まで、太さが続く限り含める
    const isTrunk = a === info.trunk;
    const th = info.thick.get(a.id);
    const ext = isTrunk ? Math.ceil(th) : 0;
    const stopped = { lo: false, hi: false };
    const order = [];
    for (let k = 0; k <= steps; k++) order.push(k);
    for (let k = 1; k <= ext; k++) order.push(steps + k, -k);
    for (const k of order) {
      const side = k > steps ? 'hi' : k < 0 ? 'lo' : null;
      if (side && stopped[side]) continue;
      let cx = a.ax + ((a.bx - a.ax) * k) / steps, cy = a.ay + ((a.by - a.ay) * k) / steps;
      const ix = Math.round(cx), iy = Math.round(cy);
      if (ix < 0 || iy < 0 || ix >= w || iy >= h) { if (side) stopped[side] = true; continue; }
      let r = dt[iy * w + ix];
      if (side && r < th * 0.5) { stopped[side] = true; continue; }
      if (r < 1) continue;
      // 骨が形の中心からずれていても、骨と直角の方向にずらして「いちばん太い所」に円を合わせる
      const nx = -(a.by - a.ay) / (L || 1), ny = (a.bx - a.ax) / (L || 1);
      const r0 = r;
      for (let t = -Math.ceil(r0); t <= Math.ceil(r0); t++) {
        const x = Math.round(cx + nx * t), y = Math.round(cy + ny * t);
        if (x < 0 || y < 0 || x >= w || y >= h) continue;
        const v = dt[y * w + x];
        if (v > r) { r = v; cx = x; cy = y; }
      }
      const r2 = r * r;
      for (let y = Math.max(0, Math.floor(cy - r)); y <= Math.min(h - 1, Math.ceil(cy + r)); y++) {
        for (let x = Math.max(0, Math.floor(cx - r)); x <= Math.min(w - 1, Math.ceil(cx + r)); x++) {
          if ((x - cx) ** 2 + (y - cy) ** 2 <= r2) m[y * w + x] = 1;
        }
      }
    }
    cover.set(a.id, m);
    return m;
  };
  for (let i = 0; i < N; i++) {
    const l = lab[i];
    if (l <= 0) continue;
    const a = info.anchor.get(l);
    if (a && coverOf(a)[i]) lab[i] = a.id;
  }
  cleanIslands(lab, w, h);
  if (overrides) {
    const ids = new Set(bones.map((b) => b.id));
    for (let i = 0; i < N; i++) {
      const o = overrides[i];
      if (o === -2) lab[i] = -2;
      else if (o > 0 && ids.has(o)) lab[i] = o;
    }
  }
  return lab;
}

/** 骨ごとのパーツ画像を作る。境目は 2px 重ね、関節には丸い継ぎ目を足す */
export function buildSprites(proc, joints, lab, roundJoints = true) {
  const { w, h, alpha, rgba, dt } = proc;
  const bones = bonesOf(joints);
  const sprites = new Map();
  const N = w * h;
  const bbox = new Map(bones.map((b) => [b.id, { x0: w, y0: h, x1: -1, y1: -1 }]));
  for (let i = 0; i < N; i++) {
    const l = lab[i];
    if (l <= 0) continue;
    const bb = bbox.get(l);
    if (!bb) continue;
    const x = i % w, y = (i / w) | 0;
    if (x < bb.x0) bb.x0 = x; if (x > bb.x1) bb.x1 = x; if (y < bb.y0) bb.y0 = y; if (y > bb.y1) bb.y1 = y;
  }
  const PAD = 2;
  const info = boneInfo(proc, bones);
  for (const b of bones) {
    const bb = bbox.get(b.id);
    let disc = null;
    if (roundJoints) {
      // 関節のまわりに、このパーツの太さの丸い継ぎ目を付ける (回しても形が変わらない)
      // 関節が形の縁にあるときは、はみ出さない大きさまで小さくする
      const px = Math.round(b.ax), py = Math.round(b.ay);
      const inside = px >= 0 && py >= 0 && px < w && py < h ? dt[py * w + px] : 0;
      const r = Math.min(info.thick.get(b.id), inside);
      const a = info.anchor.get(b.id);
      if (r > 1.5) disc = { x: b.ax, y: b.ay, r, ok: new Set([b.id, a ? a.id : b.id]) };
    }
    if (bb.x1 < 0 && !disc) continue;
    let x0 = bb.x1 < 0 ? w : bb.x0 - PAD, y0 = bb.x1 < 0 ? h : bb.y0 - PAD, x1 = bb.x1 < 0 ? -1 : bb.x1 + PAD, y1 = bb.x1 < 0 ? -1 : bb.y1 + PAD;
    if (disc) {
      x0 = Math.min(x0, Math.floor(disc.x - disc.r)); y0 = Math.min(y0, Math.floor(disc.y - disc.r));
      x1 = Math.max(x1, Math.ceil(disc.x + disc.r)); y1 = Math.max(y1, Math.ceil(disc.y + disc.r));
    }
    x0 = Math.max(0, x0); y0 = Math.max(0, y0); x1 = Math.min(w - 1, x1); y1 = Math.min(h - 1, y1);
    const sw = x1 - x0 + 1, sh = y1 - y0 + 1;
    if (sw <= 0 || sh <= 0) continue;
    // 自分のパーツを 2px 膨らませた範囲
    const core = new Uint8Array(sw * sh);
    for (let y = 0; y < sh; y++) for (let x = 0; x < sw; x++) if (lab[(y + y0) * w + x + x0] === b.id) core[y * sw + x] = 1;
    const tmp = new Uint8Array(sw * sh);
    for (let y = 0; y < sh; y++) for (let x = 0; x < sw; x++) {
      let v = 0;
      for (let k = -PAD; k <= PAD && !v; k++) { const xx = x + k; if (xx >= 0 && xx < sw && core[y * sw + xx]) v = 1; }
      tmp[y * sw + x] = v;
    }
    const dil = new Uint8Array(sw * sh);
    for (let y = 0; y < sh; y++) for (let x = 0; x < sw; x++) {
      let v = 0;
      for (let k = -PAD; k <= PAD && !v; k++) { const yy = y + k; if (yy >= 0 && yy < sh && tmp[yy * sw + x]) v = 1; }
      dil[y * sw + x] = v;
    }
    const img = new ImageData(sw, sh);
    const o = img.data, s = rgba.data;
    let any = false;
    for (let y = 0; y < sh; y++) for (let x = 0; x < sw; x++) {
      const gi = (y + y0) * w + x + x0;
      const l = lab[gi];
      if (l === -2 || !alpha[gi]) continue;
      let inc = core[y * sw + x] || dil[y * sw + x];
      if (!inc && disc && disc.ok.has(l)) { const dx = x + x0 + 0.5 - disc.x, dy = y + y0 + 0.5 - disc.y; inc = dx * dx + dy * dy <= disc.r * disc.r; }
      if (!inc) continue;
      const li = (y * sw + x) * 4;
      o[li] = s[gi * 4]; o[li + 1] = s[gi * 4 + 1]; o[li + 2] = s[gi * 4 + 2]; o[li + 3] = s[gi * 4 + 3];
      any = true;
    }
    if (!any) continue;
    const c = document.createElement('canvas');
    c.width = sw; c.height = sh;
    c.getContext('2d').putImageData(img, 0, 0);
    sprites.set(b.id, { canvas: c, ox: x0, oy: y0, w: sw, h: sh, data: img.data });
  }
  return sprites;
}

export function partColor(id, alpha = 1) {
  const hue = (id * 137.508) % 360;
  return `hsla(${hue}, 85%, 55%, ${alpha})`;
}
/** 設定画面で使うパーツ色の重ね表示 */
export function overlayCanvas(proc, lab, canvas) {
  const { w, h, alpha } = proc;
  const c = canvas || document.createElement('canvas');
  c.width = w; c.height = h;
  const img = new ImageData(w, h);
  const o = img.data;
  const cache = new Map();
  const rgb = (id) => {
    if (!cache.has(id)) {
      const hue = (id * 137.508) % 360 / 60, s = 0.85, l = 0.55;
      const cc = (1 - Math.abs(2 * l - 1)) * s, x = cc * (1 - Math.abs((hue % 2) - 1)), m = l - cc / 2;
      const [r, g, b] = hue < 1 ? [cc, x, 0] : hue < 2 ? [x, cc, 0] : hue < 3 ? [0, cc, x] : hue < 4 ? [0, x, cc] : hue < 5 ? [x, 0, cc] : [cc, 0, x];
      cache.set(id, [(r + m) * 255, (g + m) * 255, (b + m) * 255]);
    }
    return cache.get(id);
  };
  for (let i = 0; i < w * h; i++) {
    const l = lab[i];
    if (!alpha[i] && l !== -2) continue;
    if (l === -2) { if (!alpha[i]) continue; o[i * 4] = 40; o[i * 4 + 1] = 40; o[i * 4 + 2] = 40; o[i * 4 + 3] = 200; continue; }
    if (l <= 0) continue;
    const [r, g, b] = rgb(l);
    o[i * 4] = r; o[i * 4 + 1] = g; o[i * 4 + 2] = b; o[i * 4 + 3] = Math.min(255, alpha[i]) * 0.55;
  }
  c.getContext('2d').putImageData(img, 0, 0);
  return c;
}

// ---------- サンプル ----------
/** 走っている人のピクトグラムを描く */
export function samplePictogram() {
  const c = document.createElement('canvas');
  c.width = 420; c.height = 560;
  const x = c.getContext('2d');
  x.fillStyle = '#ffffff';
  x.fillRect(0, 0, c.width, c.height);
  x.fillStyle = x.strokeStyle = '#1d3f8f';
  x.lineCap = 'round';
  x.lineJoin = 'round';
  const line = (pts, w) => { x.lineWidth = w; x.beginPath(); pts.forEach(([a, b], i) => (i ? x.lineTo(a, b) : x.moveTo(a, b))); x.stroke(); };
  x.beginPath(); x.arc(222, 70, 42, 0, Math.PI * 2); x.fill();
  line([[210, 150], [196, 300]], 64);
  line([[200, 150], [120, 200], [70, 160]], 32);
  line([[222, 150], [300, 210], [350, 260]], 32);
  line([[190, 300], [130, 390], [90, 500]], 40);
  line([[205, 300], [280, 380], [330, 470]], 40);
  return c;
}

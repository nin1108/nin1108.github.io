// 共通ユーティリティ: イージング / 乱数 / キーフレーム補間 / 地図座標
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const lerp = (a, b, t) => a + (b - a) * t;
export const invLerp = (a, b, x) => clamp((x - a) / (b - a));
export const smooth = (a, b, x) => { const t = invLerp(a, b, x); return t * t * (3 - 2 * t); };

// cubic-bezier(x1,y1,x2,y2) を数値的に解く (CSS と同じ定義)
export function cubicBezier(x1, y1, x2, y2) {
  const A = (a, b) => 1 - 3 * b + 3 * a, B = (a, b) => 3 * b - 6 * a, C = a => 3 * a;
  const calc = (t, a, b) => ((A(a, b) * t + B(a, b)) * t + C(a)) * t;
  const slope = (t, a, b) => 3 * A(a, b) * t * t + 2 * B(a, b) * t + C(a);
  return x => {
    if (x <= 0) return 0; if (x >= 1) return 1;
    let t = x;
    for (let i = 0; i < 8; i++) { const s = slope(t, x1, x2); if (Math.abs(s) < 1e-6) break; t -= (calc(t, x1, x2) - x) / s; }
    t = clamp(t);
    return calc(t, y1, y2);
  };
}

export const ease = {
  linear: t => t,
  inOutSine: t => -(Math.cos(Math.PI * t) - 1) / 2,
  outCubic: t => 1 - Math.pow(1 - t, 3),
  inCubic: t => t * t * t,
  inOutCubic: t => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2),
  outExpo: t => (t >= 1 ? 1 : 1 - Math.pow(2, -10 * t)),
  inOutExpo: t => t <= 0 ? 0 : t >= 1 ? 1 : t < 0.5 ? Math.pow(2, 20 * t - 10) / 2 : (2 - Math.pow(2, -20 * t + 10)) / 2,
  premium: cubicBezier(0.22, 1, 0.36, 1),
  outBack: t => { const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(t - 1, 3) + c1 * Math.pow(t - 1, 2); },
  inBack: t => { const c1 = 1.70158, c3 = c1 + 1; return c3 * t * t * t - c1 * t * t; },
};

// 0% → 108% → 100% のオーバーシュート付きポップ (dur 秒)
export function popScale(t, t0, dur = 0.32) {
  const u = (t - t0) / dur;
  if (u <= 0) return 0;
  if (u >= 1) return 1;
  if (u < 0.6) return 1.08 * ease.outCubic(u / 0.6);
  return lerp(1.08, 1.0, ease.inOutSine((u - 0.6) / 0.4));
}

// 決定論的乱数 (mulberry32)
export function rng(seed) {
  let a = seed >>> 0;
  return () => {
    a |= 0; a = (a + 0x6D2B79F5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
export const hash = (n) => { const r = rng(n * 9301 + 49297); r(); return r(); };
// 1D バリューノイズ (滑らか)
export function noise1(x, seed = 0) {
  const i = Math.floor(x), f = x - i, u = f * f * (3 - 2 * f);
  return lerp(hash(i + seed * 1013), hash(i + 1 + seed * 1013), u) * 2 - 1;
}

// キーフレームトラック: [{t, v:{...}, ease:'name'}] — ease は「その区間へ入る」補間
// logKeys に含まれるキーは対数空間で補間 (ズームの体感速度を一定にする)
export function track(keys, t, logKeys = []) {
  if (t <= keys[0].t) return { ...keys[0].v };
  for (let i = 1; i < keys.length; i++) {
    const k0 = keys[i - 1], k1 = keys[i];
    if (t <= k1.t) {
      const e = (ease[k1.ease] || ease.inOutCubic)(invLerp(k0.t, k1.t, t));
      const out = {};
      for (const key of Object.keys(k1.v)) {
        const a = k0.v[key] ?? k1.v[key], b = k1.v[key];
        out[key] = logKeys.includes(key) ? Math.exp(lerp(Math.log(a), Math.log(b), e)) : lerp(a, b, e);
      }
      return out;
    }
  }
  return { ...keys[keys.length - 1].v };
}

// スカラーのエンベロープ: [[t, v, ease], ...]
export function env(points, t) {
  if (t <= points[0][0]) return points[0][1];
  for (let i = 1; i < points.length; i++) {
    const [t0, v0] = points[i - 1], [t1, v1, e] = points[i];
    if (t <= t1) return lerp(v0, v1, (ease[e] || ease.inOutSine)(invLerp(t0, t1, t)));
  }
  return points[points.length - 1][1];
}

// 地図座標: x = 経度 (-330..30 に展開), y = メルカトル Y (度単位)。Three.js では (x, h, -y)
export const mercY = lat => (180 / Math.PI) * Math.log(Math.tan(Math.PI / 4 + (lat * Math.PI) / 360));
export const lonX = lon => (lon >= 30 ? lon - 360 : lon);
export function geo(lon, lat, h = 0) { return [lonX(lon), h, -mercY(lat)]; }

// 2D オーバーレイ (Canvas): 風の流線 / 電流 / 火花 / 煙 / 手書き楕円 / 地図ラベル / 雨 / 陽炎
// すべて「ワールド座標 → スクリーン」投影で描くので、カメラ移動に正確に追従する。
import { rng, clamp, lerp, smooth, ease, noise1, invLerp } from './util.js';

// ---------- 風の流線 ----------
// 各流線は地図上のポリライン。先頭が path に沿って進み、両端がフェードする。
export function makeStreams(spec) {
  const r = rng(spec.seed || 7);
  const lines = [];
  for (let i = 0; i < spec.count; i++) {
    const y0 = spec.y0 + (r() - 0.5) * spec.spreadY;
    const x0 = spec.x0 + (r() - 0.5) * (spec.spreadX || 2);
    const len = spec.length * (0.75 + r() * 0.5);
    const amp = (spec.wave || 1.5) * (0.5 + r());
    const ph = r() * Math.PI * 2;
    const freq = 0.035 + r() * 0.03;
    const conv = spec.converge ?? 0.25;
    const pts = [];
    const N = 48;
    for (let k = 0; k <= N; k++) {
      const u = k / N;
      const x = x0 + spec.dir * len * u;
      const env = Math.sin(Math.min(1, u * 1.6) * Math.PI / 2);
      const y = lerp(y0, spec.y0 + (y0 - spec.y0) * (1 - conv), u) + Math.sin(u * len * freq * 6.283 / 6 + ph) * amp * env;
      pts.push([x, y]);
    }
    if (spec.angle) { // 始点まわりに回転 (地図の北向き = +y, 反時計回り)
      const ca = Math.cos(spec.angle), sa = Math.sin(spec.angle);
      for (const p of pts) { const dx = p[0] - x0, dy = p[1] - y0; p[0] = x0 + dx * ca - dy * sa; p[1] = y0 + dx * sa + dy * ca; }
    }
    lines.push({
      pts, speed: (spec.speed || 0.55) * (0.8 + r() * 0.4), off: r(), seg: 0.18 + r() * 0.22,
      width: 1 + r() * 3, alpha: 0.3 + r() * 0.6, delay: r() * (spec.stagger || 0.5),
    });
  }
  return { spec, lines };
}

export function drawStreams(ctx, glow, S, proj, t, strength, h = 0.6) {
  if (strength <= 0.001) return;
  const { spec } = S;
  const col = spec.color || [235, 246, 255];
  for (const L of S.lines) {
    const ta = t - spec.t0 - L.delay;
    if (ta < 0) continue;
    // 先頭位置 (0..1+seg)。流速は strength に比例
    const head = ((ta * L.speed * (0.35 + 0.65 * strength) + L.off) % (1 + L.seg));
    const tail = head - L.seg;
    const n = L.pts.length - 1;
    let prev = null;
    const steps = 22;
    for (let s = 0; s <= steps; s++) {
      const u = lerp(tail, head, s / steps);
      if (u < 0 || u > 1) { prev = null; continue; }
      const f = u * n, i = Math.min(n - 1, Math.floor(f)), fr = f - i;
      const x = lerp(L.pts[i][0], L.pts[i + 1][0], fr), y = lerp(L.pts[i][1], L.pts[i + 1][1], fr);
      const p = proj(x, h, -y);
      if (prev && p.ok) {
        const v = s / steps; // 0 = 尾, 1 = 頭
        const fade = Math.sin(v * Math.PI) * Math.min(1, u * 8) * Math.min(1, (1 - u) * 5);
        const a = L.alpha * fade * strength;
        if (a > 0.01) {
          const w = L.width * (0.6 + 0.4 * Math.sin(v * Math.PI)) * (spec.widthScale || 1);
          for (const c of [ctx, glow]) {
            c.strokeStyle = `rgba(${col[0]},${col[1]},${col[2]},${a})`;
            c.lineWidth = c === glow ? w * 2.2 : w;
            c.beginPath(); c.moveTo(prev.x, prev.y); c.lineTo(p.x, p.y); c.stroke();
          }
        }
      }
      prev = p.ok ? p : null;
    }
  }
  // 微細な粒子
  const pr = rng(spec.seed * 31 + 5);
  const pc = spec.particleColor || [190, 225, 255];
  for (let i = 0; i < (spec.particles || 0); i++) {
    const L = S.lines[i % S.lines.length];
    const ta = t - spec.t0 - L.delay; if (ta < 0) { pr(); pr(); continue; }
    const u = (ta * L.speed * 1.1 * (0.35 + 0.65 * strength) + pr()) % 1;
    const jy = (pr() - 0.5) * 3;
    const f = u * (L.pts.length - 1), k = Math.min(L.pts.length - 2, Math.floor(f)), fr = f - k;
    const p = proj(lerp(L.pts[k][0], L.pts[k + 1][0], fr), h, -(lerp(L.pts[k][1], L.pts[k + 1][1], fr) + jy));
    if (!p.ok) continue;
    const a = 0.55 * strength * Math.sin(u * Math.PI);
    glow.fillStyle = ctx.fillStyle = `rgba(${pc[0]},${pc[1]},${pc[2]},${a})`;
    ctx.beginPath(); ctx.arc(p.x, p.y, 1.6, 0, 6.283); ctx.fill();
    glow.beginPath(); glow.arc(p.x, p.y, 3.5, 0, 6.283); glow.fill();
  }
}

// ---------- 電流 (枝分かれする稲妻) ----------
function bolt(c, x0, y0, x1, y1, r, depth, width) {
  const segs = [[x0, y0, x1, y1]];
  let disp = Math.hypot(x1 - x0, y1 - y0) * 0.28;
  let cur = segs;
  for (let d = 0; d < 5; d++) {
    const nx = [];
    for (const [a, b, c2, d2] of cur) {
      const mx = (a + c2) / 2 + (r() - 0.5) * disp, my = (b + d2) / 2 + (r() - 0.5) * disp;
      nx.push([a, b, mx, my], [mx, my, c2, d2]);
      if (depth > 0 && r() < 0.12) {
        const ang = Math.atan2(d2 - b, c2 - a) + (r() - 0.5) * 1.6, l = Math.hypot(c2 - a, d2 - b) * (1.5 + r());
        bolt(c, mx, my, mx + Math.cos(ang) * l, my + Math.sin(ang) * l, r, depth - 1, width * 0.55);
      }
    }
    cur = nx; disp *= 0.55;
  }
  c.lineWidth = width; c.beginPath(); c.moveTo(cur[0][0], cur[0][1]);
  for (const s of cur) c.lineTo(s[2], s[3]);
  c.stroke();
}

export function drawElectric(ctx, glow, p, t, ev, scale) {
  // ev: {t0, dur, seed}
  const u = (t - ev.t0) / ev.dur;
  if (u < 0 || u > 1 || !p.ok) return 0;
  const frameSeed = Math.floor(t * 30); // 2 フレームごとに形状が変化
  const r = rng(ev.seed * 1000 + frameSeed);
  const flick = r() < 0.82 ? 1 : 0.25;
  const inten = (1 - ease.inCubic(u)) * flick;
  const n = 3 + Math.floor(r() * 3);
  for (let i = 0; i < n; i++) {
    const ang = r() * Math.PI * 2, len = (90 + r() * 170) * scale;
    const x1 = p.x + Math.cos(ang) * len, y1 = p.y + Math.sin(ang) * len * 0.8;
    glow.strokeStyle = `rgba(80,170,255,${0.9 * inten})`; bolt(glow, p.x, p.y, x1, y1, rng(ev.seed + i * 17 + frameSeed * 3), 2, 9 * scale);
    ctx.strokeStyle = `rgba(235,248,255,${inten})`; bolt(ctx, p.x, p.y, x1, y1, rng(ev.seed + i * 17 + frameSeed * 3), 2, 2.4 * scale);
  }
  // 閃光 + アナモルフィックな横ストリーク (短いレンズフレア)
  const fl = Math.exp(-u * 7) * flick;
  const g = ctx.createRadialGradient(p.x, p.y, 0, p.x, p.y, 260 * scale);
  g.addColorStop(0, `rgba(255,255,255,${0.95 * fl})`); g.addColorStop(0.15, `rgba(140,205,255,${0.55 * fl})`); g.addColorStop(1, 'rgba(37,99,255,0)');
  ctx.fillStyle = g; ctx.fillRect(p.x - 300 * scale, p.y - 300 * scale, 600 * scale, 600 * scale);
  const sg = ctx.createLinearGradient(p.x - 520, p.y, p.x + 520, p.y);
  sg.addColorStop(0, 'rgba(56,189,248,0)'); sg.addColorStop(0.5, `rgba(200,235,255,${0.7 * fl})`); sg.addColorStop(1, 'rgba(56,189,248,0)');
  ctx.fillStyle = sg; ctx.fillRect(p.x - 520, p.y - 3 * scale, 1040, 6 * scale);
  return fl;
}

// ---------- 火花 (放射状 + 重力 + 残像) ----------
export function drawSparks(ctx, glow, p, t, ev, scale) {
  const r = rng(ev.seed);
  for (let i = 0; i < ev.count; i++) {
    const t0 = ev.t0 + r() * 0.08, life = 0.3 + r() * 0.45;
    const ang = r() * Math.PI * 2, sp = (320 + r() * 900) * scale, hue = r();
    const u = t - t0;
    if (u < 0 || u > life || !p.ok) continue;
    const vx = Math.cos(ang) * sp, vy = Math.sin(ang) * sp - 260 * scale;
    const gy = 1500 * scale;
    const x = p.x + vx * u, y = p.y + vy * u + 0.5 * gy * u * u;
    const tvx = vx, tvy = vy + gy * u;
    const k = 1 - u / life;
    const col = hue < 0.5 ? `255,${200 + hue * 100 | 0},120` : `200,235,255`;
    ctx.strokeStyle = `rgba(${col},${k})`; ctx.lineWidth = 2.2 * scale;
    ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x - tvx * 0.028, y - tvy * 0.028); ctx.stroke();
    glow.strokeStyle = `rgba(255,170,80,${0.8 * k})`; glow.lineWidth = 6 * scale;
    glow.beginPath(); glow.moveTo(x, y); glow.lineTo(x - tvx * 0.02, y - tvy * 0.02); glow.stroke();
  }
}

// ---------- 煙 ----------
export function drawSmoke(ctx, p, t, ev, scale) {
  if (!p.ok) return;
  const r = rng(ev.seed);
  for (let i = 0; i < ev.count; i++) {
    const t0 = ev.t0 + (i / ev.count) * ev.dur, life = 1.2 + r() * 0.6;
    const dx = (r() - 0.5) * 40, rise = 120 + r() * 80, rad0 = 14 + r() * 10;
    const u = (t - t0) / life;
    if (u < 0 || u > 1) continue;
    const x = p.x + dx * scale + Math.sin(u * 3 + i) * 18 * scale, y = p.y - rise * scale * ease.outCubic(u);
    const rad = (rad0 + 70 * u) * scale;
    const a = 0.22 * Math.sin(u * Math.PI) * ev.alpha;
    const g = ctx.createRadialGradient(x, y, 0, x, y, rad);
    g.addColorStop(0, `rgba(80,86,95,${a})`); g.addColorStop(1, 'rgba(80,86,95,0)');
    ctx.fillStyle = g; ctx.beginPath(); ctx.arc(x, y, rad, 0, 6.283); ctx.fill();
  }
}

// ---------- 手書き風の楕円 ----------
export function drawEllipse(ctx, proj, t, E) {
  const u = invLerp(E.t0, E.t0 + E.draw, t);
  if (t < E.t0) return;
  const fadeOut = E.t1 ? 1 - invLerp(E.t1, E.t1 + 0.35, t) : 1;
  if (fadeOut <= 0) return;
  const prog = ease.outCubic(u);
  const N = 120, turns = 1.08; // 少し重ねて描き終える (手書き感)
  const r = rng(E.seed || 3);
  const pts = [];
  const c = Math.cos(E.rot || 0), s = Math.sin(E.rot || 0);
  for (let i = 0; i <= N; i++) {
    const a = E.start + (i / N) * Math.PI * 2 * turns;
    const k = 1 + 0.035 * Math.sin(a * 2 + 1.3) + 0.02 * Math.sin(a * 5 + 0.4) + (i / N) * 0.06; // 揺らぎ + 描き終わりのズレ
    const ex = Math.cos(a) * E.rx * k, ey = Math.sin(a) * E.ry * k;
    const x = E.cx + ex * c - ey * s, y = E.cy + ex * s + ey * c;
    const wob = noise1(t * 2 + i * 0.05, 4) * 0.25; // ごく僅かな揺らぎ
    pts.push(proj(x + wob, 0.8, -(y + wob)));
  }
  const upto = Math.floor(prog * N);
  if (upto < 1) return;
  ctx.save();
  ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  for (const pass of [0, 1]) {
    ctx.strokeStyle = pass === 0 ? `rgba(0,0,0,${0.35 * fadeOut})` : `rgba(255,255,255,${0.96 * fadeOut})`;
    for (let i = 1; i <= upto; i++) {
      const v = i / N;
      const w = (E.width || 7) * (0.55 + 0.45 * Math.sin(Math.min(1, v * 1.2) * Math.PI)) + (pass === 0 ? 3 : 0);
      ctx.lineWidth = w;
      ctx.beginPath();
      const a = pts[i - 1], b = pts[i];
      const o = pass === 0 ? 4 : 0;
      ctx.moveTo(a.x + o * 0.4, a.y + o); ctx.lineTo(b.x + o * 0.4, b.y + o); ctx.stroke();
    }
  }
  ctx.restore();
}

// ---------- 地図ラベル (水色・半透明・発光) ----------
export function drawLabel(ctx, p, t, L) {
  if (!p.ok) return;
  const a = smooth(L.t0, L.t0 + 0.25, t) * (L.t1 ? 1 - smooth(L.t1, L.t1 + 0.3, t) : 1);
  if (a <= 0) return;
  const s = lerp(0.85, 1, ease.outBack(clamp((t - L.t0) / 0.35)));
  ctx.save();
  ctx.translate(p.x + (L.dx || 0), p.y + (L.dy || 0)); ctx.scale(s, s);
  ctx.font = `700 ${L.size || 40}px "Noto Sans JP"`;
  ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  ctx.letterSpacing = '2px';
  ctx.shadowColor = `rgba(0,30,60,${0.55 * a})`; ctx.shadowBlur = 10; ctx.shadowOffsetY = 2;
  ctx.fillStyle = `rgba(0,20,40,${0.0})`;
  ctx.fillText(L.text, 0, 0);
  ctx.shadowColor = `rgba(56,189,248,${0.85 * a})`; ctx.shadowBlur = 18; ctx.shadowOffsetY = 0;
  ctx.fillStyle = L.color ? L.color(a) : `rgba(150,222,255,${0.9 * a})`;
  ctx.fillText(L.text, 0, 0);
  ctx.restore();
}

// ---------- 雨 (雲から地表へ) ----------
export function drawRain(ctx, proj, t, R) {
  const k = smooth(R.t0, R.t0 + 0.4, t);
  if (k <= 0) return;
  const r = rng(R.seed);
  ctx.lineCap = 'round';
  for (let i = 0; i < R.count; i++) {
    const ox = (r() - 0.5) * R.w, oz = (r() - 0.5) * R.d * 0.6, ph = r(), sp = 0.9 + r() * 0.5;
    const u = ((t - R.t0) * sp * 1.6 + ph) % 1;
    const h = lerp(R.top, 0.3, u), h2 = h + 1.4;
    const a = proj(R.x + ox, h, R.z + oz), b = proj(R.x + ox, h2, R.z + oz);
    if (!a.ok || !b.ok) continue;
    ctx.strokeStyle = `rgba(190,228,255,${0.75 * k * Math.sin(u * Math.PI)})`;
    ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(a.x, a.y); ctx.lineTo(b.x, b.y); ctx.stroke();
  }
}

// ---------- 陽炎 (乾燥) ----------
export function drawHeat(ctx, glow, proj, t, H) {
  const k = smooth(H.t0, H.t0 + 0.4, t);
  if (k <= 0) return;
  const r = rng(H.seed);
  for (let i = 0; i < H.count; i++) {
    const ox = (r() - 0.5) * H.w, oz = (r() - 0.5) * H.d * 0.5, ph = r();
    const u = ((t - H.t0) * 0.7 + ph) % 1;
    ctx.beginPath(); glow.beginPath();
    for (let j = 0; j <= 10; j++) {
      const v = j / 10;
      const hgt = lerp(0.5, H.height, u * 0.6 + v * 0.4);
      const p = proj(H.x + ox + Math.sin(v * 6 + t * 5 + i) * 0.6, hgt, H.z + oz);
      if (!p.ok) continue;
      if (j === 0) { ctx.moveTo(p.x, p.y); glow.moveTo(p.x, p.y); } else { ctx.lineTo(p.x, p.y); glow.lineTo(p.x, p.y); }
    }
    const a = 0.85 * k * Math.sin(u * Math.PI);
    ctx.strokeStyle = `rgba(255,224,160,${a})`; ctx.lineWidth = 3.5; ctx.stroke();
    glow.strokeStyle = `rgba(255,110,30,${a})`; glow.lineWidth = 10; glow.stroke();
  }
}

// ---------- 湧昇 (冷たい海水が湧き上がる: 広がる輪) ----------
export function drawUpwelling(ctx, glow, proj, t, U) {
  const k = smooth(U.t0, U.t0 + 0.4, t) * (1 - smooth(U.t1, U.t1 + 0.4, t));
  if (k <= 0) return;
  for (let i = 0; i < U.rings; i++) {
    const u = ((t - U.t0) * 0.8 + i / U.rings) % 1;
    for (const [px, pz] of U.points) {
      ctx.beginPath(); glow.beginPath();
      for (let j = 0; j <= 40; j++) {
        const a = (j / 40) * Math.PI * 2;
        const rr = 0.5 + u * U.radius;
        const p = proj(px + Math.cos(a) * rr, 0.3, pz + Math.sin(a) * rr);
        if (j === 0) { ctx.moveTo(p.x, p.y); glow.moveTo(p.x, p.y); } else { ctx.lineTo(p.x, p.y); glow.lineTo(p.x, p.y); }
      }
      const al = k * (1 - u) * 0.8;
      ctx.strokeStyle = `rgba(160,225,255,${al})`; ctx.lineWidth = 2; ctx.stroke();
      glow.strokeStyle = `rgba(56,189,248,${al})`; glow.lineWidth = 6; glow.stroke();
    }
  }
}

// ---------- プレート境界 (線が描かれていく + 発光) ----------
// B: {t0, draw, t1, width, color:[r,g,b], glow, filter(name)}  lines: [{pts:[[x,y]...], type}]
export function drawBoundaries(ctx, glow, proj, t, B, lines) {
  const prog = ease.outCubic(invLerp(B.t0, B.t0 + B.draw, t));
  const fade = B.t1 ? 1 - smooth(B.t1, B.t1 + 0.4, t) : 1;
  if (prog <= 0 || fade <= 0) return;
  const col = B.color || [255, 90, 50];
  ctx.lineCap = glow.lineCap = 'round'; ctx.lineJoin = glow.lineJoin = 'round';
  for (const L of lines) {
    const n = L.pts.length, upto = prog * (n - 1);
    ctx.beginPath(); glow.beginPath();
    let started = false;
    for (let i = 0; i <= Math.ceil(upto) && i < n; i++) {
      let [x, y] = L.pts[i];
      if (i > upto) { const f = upto - (i - 1); x = lerp(L.pts[i - 1][0], x, f); y = lerp(L.pts[i - 1][1], y, f); }
      const p = proj(x, 0.6, -y);
      if (!started) { ctx.moveTo(p.x, p.y); glow.moveTo(p.x, p.y); started = true; } else { ctx.lineTo(p.x, p.y); glow.lineTo(p.x, p.y); }
    }
    const pulse = B.pulse ? 0.85 + 0.15 * Math.sin(t * 6 + n) : 1;
    ctx.strokeStyle = `rgba(${col[0]},${col[1]},${col[2]},${(B.alpha ?? 0.95) * fade})`; ctx.lineWidth = B.width || 3; ctx.stroke();
    if (B.glow !== 0) { glow.strokeStyle = `rgba(${col[0]},${col[1]},${col[2]},${0.9 * fade * pulse})`; glow.lineWidth = (B.width || 3) * 3.5; glow.stroke(); }
  }
}

// ---------- 地震波 (震央から広がる輪) ----------
export function drawShock(ctx, glow, proj, t, S) {
  for (let k = 0; k < S.rings; k++) {
    const u = (t - S.t0 - k * S.gap) / S.dur;
    if (u < 0 || u > 1) continue;
    const r = ease.outCubic(u) * S.radius;
    ctx.beginPath(); glow.beginPath();
    for (let j = 0; j <= 64; j++) {
      const a = (j / 64) * Math.PI * 2;
      const p = proj(S.x + Math.cos(a) * r, 0.7, S.z + Math.sin(a) * r);
      if (j === 0) { ctx.moveTo(p.x, p.y); glow.moveTo(p.x, p.y); } else { ctx.lineTo(p.x, p.y); glow.lineTo(p.x, p.y); }
    }
    const a = (1 - u) * (1 - u);
    ctx.strokeStyle = `rgba(255,240,220,${0.9 * a})`; ctx.lineWidth = 3 + 5 * (1 - u); ctx.stroke();
    glow.strokeStyle = `rgba(255,110,40,${a})`; glow.lineWidth = 14 * (1 - u) + 4; glow.stroke();
  }
}

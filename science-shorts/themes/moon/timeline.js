// テーマ: もしも月がなくなったら？ (20 秒)
// 小道具 (月・メスシリンダー・コマ) と 2D 描画 (潮位グラフ・傾きの角度) はこのファイルの関数で制御する。
import { mercY, lonX } from '../../src/engine/util.js';

// 気象庁の潮位推算値 (大浦) と、調和解析で求めた「太陽による潮のみ」の推定 (scripts/build_tide.py)
const TIDE = await (await fetch(new URL('../../assets/build/tide_OU.json', import.meta.url))).json();

export function buildTimeline(narr) {
  const sub = txt => { for (const l of narr.lines) for (const s of l.subs) if (s.text === txt) return s.start; throw new Error('sub not found: ' + txt); };
  const vanish = sub('月が消えたら？') + 0.5;            // 月が消える瞬間
  const sunAt = sub('今の半分以下に') + 0.1;              // 「月がない場合」の曲線を描き始める
  const goneAt = sub('月がないと');                         // コマの周りの月が消える
  const wobbleAt = sub('傾きが大きく揺らぎ');
  const climateAt = sub('気候が激変する');
  const backAt = sub('月は') - 0.15;                         // 月が戻る
  const kw = sub('静かに支えているのです');

  // ---- 潮位: 表示する 24 時間 (大潮の日) ----
  const H0 = 12, HN = 24;
  const real = TIDE.real.slice(H0, H0 + HN + 1), sunc = TIDE.sun.slice(H0, H0 + HN + 1);
  const at = (arr, h) => { const i = Math.max(0, Math.min(arr.length - 2, Math.floor(h))), f = h - i; return arr[i] + (arr[i + 1] - arr[i]) * f; };
  // 3 次補間 (Catmull-Rom) で滑らかに
  const cr = (arr, h) => { const i = Math.max(1, Math.min(arr.length - 3, Math.floor(h))), f = h - i;
    const p0 = arr[i - 1], p1 = arr[i], p2 = arr[i + 1], p3 = arr[i + 2];
    return 0.5 * ((2 * p1) + (-p0 + p2) * f + (2 * p0 - 5 * p1 + 4 * p2 - p3) * f * f + (-p0 + 3 * p1 - 3 * p2 + p3) * f * f * f); };
  const rangeReal = Math.max(...real) - Math.min(...real), rangeSun = Math.max(...sunc) - Math.min(...sunc);
  const T0r = 3.45, T1r = sunAt - 0.15;                     // 実際の潮位を再生する区間
  const T0s = sunAt, T1s = 7.0;                              // 太陽の潮のみを再生する区間
  const tideNow = t => {
    if (t <= T1r) return { v: cr(real, Math.max(0, Math.min(HN, (t - T0r) / (T1r - T0r) * HN))), mode: 0 };
    return { v: cr(sunc, Math.max(0, Math.min(HN, (t - T0s) / (T1s - T0s) * HN))), mode: 1 };
  };

  const moonHome = [133.2, 44.5], ariake = [130.24, 33.0], topAt = [179.0, 14.0];
  const TOP = 32;                                            // コマの大きさ (地図の度単位)
  // コマの傾き (度) と歳差の向き
  const tiltDeg = t => {
    const base = 23.4 + 0.6 * Math.sin(t * 3.1);
    const a = Math.min(1, Math.max(0, (t - wobbleAt) / 1.0)) * (1 - Math.min(1, Math.max(0, (t - (backAt + 0.2)) / 0.9)));
    return base + a * (26 * Math.sin((t - wobbleAt) * 5.2) + 9 * Math.sin((t - wobbleAt) * 11.3 + 1));
  };
  const precess = t => 0.45 * t + 2.2 * Math.max(0, Math.min(backAt + 0.6, t) - wobbleAt) ** 1.3;
  const orbitPos = t => { const a = t * 1.15 + 0.6; return [topAt[0] + Math.cos(a) * TOP * 0.95, topAt[1] + Math.sin(a) * TOP * 0.4, TOP * 0.62]; };
  const moonSeen = t => (t < vanish + 0.4) || (t > 8.25 && t < goneAt + 0.35) || t > backAt;

  const T = {
    duration: 20.0,
    fps: 60,
    camera: {
      keys: [
        { t: 0.00, v: { lon: 133.4, lat: 43.6, w: 15, pitch: 30 } },
        { t: 0.10, v: { lon: 133.4, lat: 43.5, w: 15.3, pitch: 30 }, ease: 'linear' },
        { t: 1.05, v: { lon: 134.5, lat: 39.5, w: 44, pitch: 32 }, ease: 'premium' },     // 月から引いて日本列島を見せる
        { t: 2.95, v: { lon: 134.5, lat: 39.3, w: 42, pitch: 32 }, ease: 'inOutSine' },
        { t: 3.55, v: { lon: 130.28, lat: 33.12, w: 4.0, pitch: 42 }, ease: 'outExpo' },   // 有明海へ急接近
        { t: 6.95, v: { lon: 130.28, lat: 33.1, w: 3.8, pitch: 43 }, ease: 'inOutSine' },
        { t: 7.75, v: { lon: 179.0, lat: 21.0, w: 104, pitch: 38 }, ease: 'premium' },     // 太平洋上のコマへ
        { t: goneAt, v: { lon: 179.0, lat: 21.0, w: 98, pitch: 39 }, ease: 'inOutSine' },
        { t: climateAt, v: { lon: 179.0, lat: 22.0, w: 140, pitch: 34 }, ease: 'premium' }, // 気候の激変を見せる引き
        { t: 15.6, v: { lon: 179.0, lat: 22.0, w: 136, pitch: 34 }, ease: 'inOutSine' },
        { t: 16.4, v: { lon: 179.0, lat: 21.0, w: 104, pitch: 38 }, ease: 'premium' },
        { t: 20.0, v: { lon: 179.0, lat: 21.0, w: 98, pitch: 39 }, ease: 'inOutSine' },
      ],
      shakes: [{ t: vanish, dur: 0.18, amp: 0.012 }, { t: wobbleAt, dur: 0.2, amp: 0.006 }, { t: kw, dur: 0.14, amp: 0.005 }],
    },
    mapBright: [[0, 0.78], [vanish - 0.02, 0.78], [vanish + 0.4, 0.6], [3.0, 0.6], [3.5, 0.95], [climateAt, 0.95], [climateAt + 0.4, 0.8], [15.6, 0.8], [16.2, 0.95]],
    topShade: [[0, 0], [3.3, 0], [3.6, 1], [7.1, 1], [7.5, 0], [climateAt - 0.1, 0], [climateAt + 0.3, 1], [15.4, 1], [15.8, 0]],
    flash: [[0, 0], [vanish, 0], [vanish + 0.02, 1], [vanish + 0.45, 0]],

    decals: [
      // 月明かり (海面の照り返し) — 月が消えると無くなる
      { kind: 'cold', colA: '#9db8de', colB: '#f2f6ff', seed: 3, blending: 'add', keys: [{ t: 0, v: { lon: 133.0, lat: 40.5, w: 22, d: 30, rot: 0 } }],
        opacity: [[0, 0.5], [vanish, 0.5], [vanish + 0.3, 0]] },
      // 気候の激変 (模式図): 氷期の拡大と高温化が交互に
      { kind: 'cold', colA: '#bfe6ff', colB: '#ffffff', seed: 8, blending: 'normal', keys: [{ t: 0, v: { lon: 180, lat: 56, w: 260, d: 70, rot: 0 } }],
        opacity: [[0, 0], [climateAt, 0], [climateAt + 0.3, 0.75], [climateAt + 0.9, 0.75], [climateAt + 1.2, 0.15], [climateAt + 1.9, 0.8], [15.3, 0.8], [15.8, 0]] },
      { kind: 'warm', colA: '#FF4D21', colB: '#FFD447', seed: 9, blending: 'normal', keys: [{ t: 0, v: { lon: 180, lat: 2, w: 260, d: 60, rot: 0 } }],
        opacity: [[0, 0], [climateAt + 0.7, 0], [climateAt + 1.0, 0.7], [climateAt + 1.6, 0.7], [climateAt + 1.9, 0.1], [15.0, 0.6], [15.8, 0]] },
    ],

    props: [
      { make: 'moon',
        init: (o, A) => { o.root.scale.setScalar(6); },
        update: (o, t, A) => {
          let s = 1, pos;
          if (t < vanish + 0.4) { // 冒頭: 日本の上空。消える瞬間に一瞬膨らんで収縮
            const u = t - vanish;
            s = u < 0 ? 1 : u < 0.1 ? 1 + 0.12 * (u / 0.1) : Math.max(0, 1.12 * (1 - A.ease.inBack(Math.min(1, (u - 0.1) / 0.28))));
            pos = [lonX(moonHome[0]), 9, -mercY(moonHome[1])];
            o.root.scale.setScalar(6);
          } else { // コマの周りを公転する月 (重りの役割)
            const p = orbitPos(t);
            pos = [lonX(p[0]), p[2], -mercY(p[1])];
            const k = t < goneAt + 0.35 ? A.popScale(t, 8.25, 0.34) * (1 - A.ease.inBack(A.clamp((t - goneAt) / 0.32))) : A.popScale(t, backAt, 0.4);
            s = k; o.root.scale.setScalar(5.5);
          }
          o.root.position.set(...pos);
          o.body.scale.setScalar(Math.max(1e-4, s));
          o.root.visible = moonSeen(t) && s > 0.001;
          o.mesh.rotation.y = t * 0.12 + 2.4;
        } },
      { make: 'cylinder',
        init: (o, A) => { o.root.position.set(lonX(ariake[0]), 0.02, -mercY(ariake[1])); o.root.scale.setScalar(1.9); },
        update: (o, t, A) => {
          const k = A.popScale(t, 3.45, 0.34) * (1 - A.ease.inBack(A.clamp((t - 7.0) / 0.3)));
          o.body.scale.setScalar(Math.max(1e-4, k)); o.root.visible = k > 0.001;
          o.setLevel(0.08 + 0.84 * tideNow(t).v / 600);
          o.waterTop.material.color.set(tideNow(t).mode ? '#ffe28a' : '#9fe8ff');
        } },
      { make: 'top',
        init: (o, A) => { o.root.position.set(lonX(topAt[0]), 0.1, -mercY(topAt[1])); o.root.scale.setScalar(TOP); },
        update: (o, t, A) => {
          const k = A.popScale(t, 7.75, 0.36);
          o.root.visible = k > 0.001; o.root.scale.setScalar(Math.max(1e-4, k * TOP));
          // 2.5D: 横から見えるよう、コマ全体 (地面ごと) をカメラ側へ傾ける
          o.root.rotation.set(0, 0, 0); o.root.rotateX(-A.THREE.MathUtils.degToRad(Math.max(0, 64 - A.cam.pitch)));
          o.tilt.rotation.set(0, 0, 0);
          o.tilt.rotateY(precess(t)); o.tilt.rotateZ(-A.THREE.MathUtils.degToRad(tiltDeg(t)));
          o.spin.rotation.y = t * 2 * Math.PI * 1.9;
        } },
    ],

    overlays: [
      // ---- 月が消える瞬間: 光の輪と破片 ----
      (ctx, glow, t, A, props) => {
        const u = t - vanish; if (u < 0 || u > 1.2) return;
        const p = A.proj(lonX(moonHome[0]), 9, -mercY(moonHome[1]));
        for (let k = 0; k < 3; k++) {
          const v = (u - k * 0.08) / 0.9; if (v < 0 || v > 1) continue;
          const r = A.ease.outCubic(v) * (380 + k * 120);
          ctx.strokeStyle = `rgba(235,244,255,${(1 - v) * 0.9})`; ctx.lineWidth = 4 * (1 - v) + 1;
          ctx.beginPath(); ctx.arc(p.x, p.y, r, 0, 6.283); ctx.stroke();
          glow.strokeStyle = `rgba(140,190,255,${(1 - v)})`; glow.lineWidth = 16 * (1 - v);
          glow.beginPath(); glow.arc(p.x, p.y, r, 0, 6.283); glow.stroke();
        }
        let seed = 12345;
        const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
        for (let i = 0; i < 90; i++) {
          const ang = rnd() * 6.283, sp = 250 + rnd() * 700, life = 0.5 + rnd() * 0.6, sz = 1.5 + rnd() * 3;
          const w = u - 0.12; if (w < 0 || w > life) continue;
          const d = sp * A.ease.outCubic(w / life) * life;
          const x = p.x + Math.cos(ang) * d, y = p.y + Math.sin(ang) * d;
          ctx.fillStyle = `rgba(225,230,240,${(1 - w / life) * 0.9})`; ctx.beginPath(); ctx.arc(x, y, sz, 0, 6.283); ctx.fill();
          glow.fillStyle = `rgba(150,190,255,${(1 - w / life) * 0.6})`; glow.beginPath(); glow.arc(x, y, sz * 3, 0, 6.283); glow.fill();
        }
      },
      // ---- 月のハロー (月明かり) ----
      (ctx, glow, t, A, props) => {
        const m = props[0].o; if (!m.root.visible) return;
        const p = A.projObj(m.root); const s = m.body.scale.x;
        const R = (t < vanish + 0.4 ? 330 : 150) * s;
        const g = ctx.createRadialGradient(p.x, p.y, R * 0.3, p.x, p.y, R * 1.5);
        g.addColorStop(0, 'rgba(200,220,255,0.0)'); g.addColorStop(0.35, 'rgba(190,210,255,0.22)'); g.addColorStop(1, 'rgba(160,190,255,0)');
        ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.fillStyle = g; ctx.fillRect(p.x - R * 1.6, p.y - R * 1.6, R * 3.2, R * 3.2); ctx.restore();
      },
      // ---- 潮位グラフ (気象庁 推算値 + 太陽の潮のみの推定) ----
      (ctx, glow, t, A) => {
        const a = A.smooth(3.5, 3.8, t) * (1 - A.smooth(6.95, 7.25, t)); if (a <= 0) return;
        const X0 = 120, X1 = 1000, Y0 = 250, Y1 = 560;  // プロット範囲
        ctx.save(); ctx.globalAlpha = a;
        ctx.fillStyle = 'rgba(2,14,24,0.62)'; ctx.beginPath(); ctx.roundRect(40, 140, 1000, 480, 26); ctx.fill();
        ctx.font = '700 34px "Noto Sans JP"'; ctx.fillStyle = '#eaf7ff'; ctx.textAlign = 'left'; ctx.textBaseline = 'alphabetic';
        ctx.fillText('有明海・大浦の潮位（24時間）', 70, 198);
        ctx.font = '700 21px "Noto Sans JP"'; ctx.fillStyle = 'rgba(205,230,245,0.85)';
        ctx.fillText(`気象庁 潮位表 推算値 ${TIDE.year}年4月の大潮の日`, 70, 230);
        const yv = v => Y1 - (v / 600) * (Y1 - Y0), xh = h => X0 + (h / HN) * (X1 - X0);
        ctx.strokeStyle = 'rgba(200,225,240,0.22)'; ctx.lineWidth = 1.5; ctx.font = '700 22px "Noto Sans JP"'; ctx.fillStyle = 'rgba(205,230,245,0.8)'; ctx.textAlign = 'right';
        for (let m = 0; m <= 6; m += 2) { ctx.beginPath(); ctx.moveTo(X0, yv(m * 100)); ctx.lineTo(X1, yv(m * 100)); ctx.stroke(); ctx.fillText(`${m}m`, X0 - 10, yv(m * 100) + 8); }
        ctx.textAlign = 'center';
        for (let h = 0; h <= 24; h += 6) ctx.fillText(`${h}時`, xh(h), Y1 + 34);
        const curve = (arr, t0, t1, col, gcol, w) => {
          const prog = A.clamp((t - t0) / (t1 - t0)); if (prog <= 0) return null;
          ctx.beginPath(); glow.beginPath();
          const n = Math.max(2, Math.floor(prog * HN * 8));
          let last;
          for (let i = 0; i <= n; i++) { const h = (i / n) * prog * HN; const x = xh(h), y = yv(cr(arr, h)); i ? ctx.lineTo(x, y) : ctx.moveTo(x, y); i ? glow.lineTo(x, y) : glow.moveTo(x, y); last = [x, y]; }
          ctx.strokeStyle = col; ctx.lineWidth = w; ctx.stroke(); glow.strokeStyle = gcol; glow.lineWidth = w * 3; glow.stroke();
          if (prog < 1) { ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.arc(last[0], last[1], 7, 0, 6.283); ctx.fill(); }
          return last;
        };
        curve(real, T0r, T1r, '#c9f0ff', `rgba(56,189,248,${0.9 * a})`, 5);
        const e2 = curve(sunc, T0s, T1s, '#FFD447', `rgba(255,170,40,${0.9 * a})`, 5);
        // 凡例・干満差
        ctx.textAlign = 'left'; ctx.font = '700 26px "Noto Sans JP"';
        const la = A.smooth(T1r - 0.2, T1r + 0.1, t);
        ctx.fillStyle = `rgba(201,240,255,${la})`; ctx.fillText(`いま：干満差 約${(rangeReal / 100).toFixed(1)}m`, 610, 198);
        const lb = A.smooth(T0s + 0.6, T0s + 0.9, t);
        ctx.fillStyle = `rgba(255,212,71,${lb})`; ctx.fillText(`月がない場合：約${(rangeSun / 100).toFixed(1)}m`, 610, 232);
        ctx.restore();
      },
      // ---- コマの軸と鉛直線・傾きの角度 ----
      (ctx, glow, t, A, props) => {
        const top = props[2].o; if (!top.root.visible) return;
        const a = A.smooth(8.0, 8.4, t) * (1 - A.smooth(climateAt, climateAt + 0.3, t)) + A.smooth(16.3, 16.7, t);
        if (a <= 0) return;
        const V = new A.THREE.Vector3();
        V.set(0, 0, 0).applyMatrix4(top.root.matrixWorld); const base = A.proj(V.x, V.y, V.z);
        V.set(0, 1.45, 0).applyMatrix4(top.root.matrixWorld); const up = A.proj(V.x, V.y, V.z);   // コマにとっての鉛直方向
        const ax = A.projObj(top.axisTop);
        ctx.save(); ctx.globalAlpha = Math.min(1, a);
        ctx.setLineDash([12, 10]); ctx.strokeStyle = 'rgba(230,240,255,0.85)'; ctx.lineWidth = 3;
        ctx.beginPath(); ctx.moveTo(base.x, base.y); ctx.lineTo(up.x, up.y); ctx.stroke(); ctx.setLineDash([]);
        ctx.strokeStyle = '#38BDF8'; ctx.lineWidth = 5; ctx.beginPath(); ctx.moveTo(base.x, base.y); ctx.lineTo(ax.x, ax.y); ctx.stroke();
        glow.strokeStyle = 'rgba(56,189,248,0.9)'; glow.lineWidth = 14; glow.beginPath(); glow.moveTo(base.x, base.y); glow.lineTo(ax.x, ax.y); glow.stroke();
        // 角度の弧
        const a1 = Math.atan2(up.y - base.y, up.x - base.x), a2 = Math.atan2(ax.y - base.y, ax.x - base.x);
        const r = Math.hypot(ax.x - base.x, ax.y - base.y) * 0.55;
        ctx.strokeStyle = '#FFD447'; ctx.lineWidth = 4; ctx.beginPath(); ctx.arc(base.x, base.y, r, Math.min(a1, a2), Math.max(a1, a2)); ctx.stroke();
        const am = (a1 + a2) / 2;
        ctx.font = '700 40px "Noto Sans JP"'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        ctx.shadowColor = 'rgba(0,0,0,0.7)'; ctx.shadowBlur = 8; ctx.fillStyle = '#FFD447';
        const wob = t > wobbleAt && t < backAt + 0.8;
        ctx.fillText(wob ? '?' : '23.4°', base.x + Math.cos(am) * (r + 50), base.y + Math.sin(am) * (r + 50));
        ctx.restore();
      },
      // ---- 月の公転軌道 (点線) ----
      (ctx, glow, t, A, props) => {
        const a = A.smooth(8.25, 8.6, t) * (1 - A.smooth(goneAt, goneAt + 0.35, t)) + A.smooth(backAt, backAt + 0.4, t);
        if (a <= 0) return;
        ctx.save(); ctx.globalAlpha = a * 0.7; ctx.setLineDash([10, 12]); ctx.strokeStyle = 'rgba(220,232,255,0.9)'; ctx.lineWidth = 2.5;
        ctx.beginPath();
        for (let i = 0; i <= 96; i++) { const q = (i / 96) * 6.283, x = topAt[0] + Math.cos(q) * TOP * 0.95, y = topAt[1] + Math.sin(q) * TOP * 0.4;
          const p = A.proj(lonX(x), TOP * 0.62, -mercY(y)); i ? ctx.lineTo(p.x, p.y) : ctx.moveTo(p.x, p.y); }
        ctx.stroke(); ctx.restore();
      },
    ],

    labels: [
      { text: '有明海', lon: 130.36, lat: 33.17, t0: 3.75, t1: 6.95, size: 44 },
      { text: '地軸', lon: topAt[0] + 9, lat: topAt[1] + 30, h: TOP * 1.2, t0: 8.4, t1: goneAt, size: 44 },
      { text: '月', lon: topAt[0] - 33, lat: topAt[1] + 12, h: TOP * 0.9, t0: 8.6, t1: goneAt, size: 48 },
      { text: '傾きが大きく揺らぐ', lon: topAt[0], lat: topAt[1] + 42, h: TOP * 1.2, t0: wobbleAt + 0.1, t1: climateAt, size: 46, color: a => `rgba(255,212,71,${0.95 * a})` },
      { text: '氷期の拡大', lon: 180, lat: 60, t0: climateAt + 0.4, t1: 15.4, size: 44 },
      { text: '高温化', lon: 180, lat: -8, t0: climateAt + 1.1, t1: 15.4, size: 44 },
    ],
    keywords: [{ text: '月の力', t0: kw - 0.05, t1: 19.4, y: 24, size: 190 }],
    caption: { t0: climateAt + 0.2, t1: 15.4, html: '月がない地球で起こりうる変化（模式図）<small>地軸の傾きの変動は数百万年〜数億年をかけて進むと考えられています</small>' },
    voiceCredit: { t0: 16.2, t1: 19.45 },
    wipe: { t0: 19.52, dur: 0.42 },
    hum: [[0, 0], [7.7, 0], [7.95, 7], [20, 7]],     // コマの回転音
    windSound: [[0, 0], [20, 0]],

    sfx: [
      [0.0, 'whoosh_big', -6], [0.05, 'shimmer', -14],
      [vanish, 'impact', -4], [vanish, 'sub_hit', -7], [vanish + 0.02, 'shimmer', -9],
      [2.95, 'whoosh_big', -5], [3.45, 'pop', -6], [3.5, 'water', -9], [3.75, 'blip', -13], [sunAt, 'line_draw', -9], [sunAt + 0.7, 'blip', -12],
      [6.95, 'whoosh', -5], [7.75, 'pop', -5], [8.25, 'pop', -8], [8.4, 'blip', -13], [8.6, 'blip', -13],
      [goneAt, 'pop_out', -7], [wobbleAt, 'creak', -11], [climateAt - 0.25, 'whoosh', -13], [climateAt + 0.1, 'riser', -17], [climateAt + 0.2, 'air_rumble', -16],
      [15.55, 'whoosh', -7], [backAt, 'pop', -6], [backAt + 0.02, 'shimmer', -11],
      [kw, 'impact', -5], [kw + 0.02, 'shimmer', -11],
      [19.5, 'whoosh_big', -5], [19.86, 'sub_hit', -6],
    ],
    music: { bpm: 120, breakAt: goneAt, rebuild: goneAt + 0.1, hit: kw, calm: 18.2, end: 19.86, tapeStop: true },
    credits: [],
  };
  return T;
}

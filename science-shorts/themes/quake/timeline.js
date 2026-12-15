// テーマ: なぜ日本は地震が多いのか (20 秒)
// 座標は [経度, 緯度] (東経は正、エンジン側で -330..30 に展開)。時間は秒。
// 主要なタイミングはナレーションの字幕時刻から決める (narr = build/quake/narration.json)。
import { mercY, lonX } from '../../src/engine/util.js';

export function buildTimeline(narr) {
  const sub = txt => { for (const l of narr.lines) for (const s of l.subs) if (s.text === txt) return s.start; throw new Error('sub not found: ' + txt); };
  const snap = sub('跳ね返ると') + 0.12;        // 陸のプレートが跳ね返る瞬間
  const kw1 = sub('約1割が') + 0.05;
  const kw2 = sub('日本に地震が多い理由です') - 0.1;
  const epi = [143.0, 38.25];                    // 地震波の中心 (日本海溝付近)
  const ex = lonX(epi[0]), ey = mercY(epi[1]);
  const japanBoundaries = new Set(['PA\\OK', 'OK/PA', 'ON/PS', 'AM/PS', 'OK-PS', 'PS/PA', 'OK-AM']);

  const T = {
    duration: 20.0,
    fps: 60,
    camera: {
      keys: [
        { t: 0.00, v: { lon: 140.6, lat: 37.9, w: 13, pitch: 30 } },
        { t: 0.10, v: { lon: 140.6, lat: 37.8, w: 12.8, pitch: 30 }, ease: 'linear' },
        { t: 1.00, v: { lon: 138.6, lat: 36.6, w: 34, pitch: 22 }, ease: 'premium' },     // 日本から急速ズームアウト
        { t: 2.90, v: { lon: 138.6, lat: 36.4, w: 32, pitch: 22 }, ease: 'inOutSine' },
        { t: 3.60, v: { lon: 175, lat: 14, w: 170, pitch: 10 }, ease: 'outExpo' },        // 世界 (環太平洋) へ
        { t: 6.45, v: { lon: 175, lat: 14, w: 162, pitch: 10 }, ease: 'inOutSine' },
        { t: 7.10, v: { lon: 138.6, lat: 35.6, w: 40, pitch: 20 }, ease: 'premium' },     // 日本へ戻る
        { t: 9.95, v: { lon: 138.9, lat: 35.8, w: 37, pitch: 22 }, ease: 'inOutSine' },
        { t: 10.65, v: { lon: 144.4, lat: 37.6, w: 20, pitch: 48 }, ease: 'premium' },    // コンベアへ接近
        { t: snap, v: { lon: 144.2, lat: 37.7, w: 18, pitch: 50 }, ease: 'inOutSine' },
        { t: 16.25, v: { lon: 144.0, lat: 37.7, w: 19.5, pitch: 48 }, ease: 'inOutSine' },
        { t: 16.85, v: { lon: 139.2, lat: 36.6, w: 36, pitch: 24 }, ease: 'outExpo' },    // 震源の分布へ引き
        { t: 20.00, v: { lon: 139.2, lat: 36.4, w: 34, pitch: 26 }, ease: 'inOutSine' },
      ],
      shakes: [
        { t: kw1, dur: 0.15, amp: 0.004 },
        { t: snap, dur: 0.5, amp: 0.04 },
        { t: snap + 0.55, dur: 0.25, amp: 0.012 },
        { t: kw2, dur: 0.15, amp: 0.006 },
      ],
    },
    mapBright: [[0, 0.9], [3.0, 0.9], [3.5, 0.85], [6.6, 0.85], [7.1, 0.95], [snap - 0.02, 0.95], [snap, 1.25], [snap + 0.4, 0.95], [kw2 - 0.05, 0.95], [kw2 + 0.25, 0.78], [19.6, 0.78]],
    topShade: [[0, 0], [3.3, 0], [3.6, 1], [6.5, 1], [6.9, 0], [16.7, 0], [17.0, 1]],
    flash: [[0, 0], [snap - 0.01, 0], [snap, 1], [snap + 0.35, 0]],

    // ---------------- 震源 (USGS カタログ) ----------------
    quakes: [
      { // 1995〜2024 年の M4.5 以上を時系列に早回しで (30 年 → 2.7 秒)
        source: 'japan', mode: 0, magMin: 4.5, magK: 3.0, px: [30, 0.5, 1.2],
        schedule: (i, r) => 0.15 + r[4] * 2.7,
        opacity: [[0, 1], [2.95, 1], [3.4, 0]] },
      { // 世界の M6 以上 (2004〜2013)。日本周辺の枠内は赤
        source: 'world', mode: 2, magMin: 6, magK: 4.5, px: [1, 2.4, 2.4],
        schedule: (i, r, d) => 3.35 + (i / d.length) * 1.25,
        opacity: [[0, 0], [3.3, 0], [3.35, 1], [6.45, 1], [6.9, 0]] },
      { // 震源の深さで色分け: 跳ね返りの瞬間に震央から広がるように出現
        source: 'japan', mode: 1, magMin: 4.5, magK: 2.6, px: [30, 0.45, 1.1],
        schedule: (i, r) => 16.3 + Math.min(1, Math.hypot(r[0] - ex, r[1] - ey) / 18) * 1.2,
        opacity: [[0, 0], [16.25, 0], [16.3, 1], [19.7, 1]] },
    ],

    // ---------------- プレート境界 (PB2002) ----------------
    boundaries: [
      { filter: () => true, t0: 3.3, draw: 1.1, t1: 6.5, width: 1.6, color: [255, 150, 100], alpha: 0.55, glow: 0 },
      { filter: b => japanBoundaries.has(b.name), t0: 7.0, draw: 0.9, width: 4, color: [255, 77, 33], pulse: true },
    ],

    // ---------------- プレートの動き (矢印の流線) ----------------
    streams: [
      { seed: 31, count: 26, x0: lonX(156.5), dir: -1, angle: -0.35, y0: mercY(37), spreadY: 13, spreadX: 2, length: 12, wave: 0.15, converge: 0,
        speed: 0.45, stagger: 0.3, t0: 8.6, h: 0.6, particles: 30, color: [255, 240, 220], particleColor: [255, 210, 170], widthScale: 2.2,
        strength: [[0, 0], [8.6, 0], [8.95, 1, 'outCubic'], [10.0, 1], [10.45, 0]] },
      { seed: 37, count: 14, x0: lonX(140.5), dir: -1, angle: -0.78, y0: mercY(27.5), spreadY: 6, spreadX: 2, length: 8, wave: 0.1, converge: 0,
        speed: 0.4, stagger: 0.3, t0: 8.75, h: 0.6, particles: 16, color: [255, 240, 220], particleColor: [255, 210, 170], widthScale: 2.2,
        strength: [[0, 0], [8.75, 0], [9.1, 1, 'outCubic'], [10.0, 1], [10.45, 0]] },
    ],

    // ---------------- 3D: 海のプレート = ベルトコンベア / 陸のプレート = しなる板 ----------------
    conveyor: { at: [147.7, 37.15], h: 1.3, size: 8, width: 0.32, yaw: 160, dip: 9, popIn: 10.45, popOut: 16.25,
      speed: [[0, 0], [10.5, 0], [10.9, 0.32], [20, 0.32]] },
    slab: { at: [140.93, 39.1], h: 1.32, size: 4.2, width: 0.45, thick: 0.06, yaw: -20, popIn: 11.0, popOut: 16.3,
      dragFrom: 11.4, snapAt: snap, maxBend: 0.22, freq: 2.4, damp: 3.4 },
    hum: [[0, 0], [10.4, 0], [10.7, 6], [16.2, 6], [16.45, 0]],    // コンベアのモーター音
    windSound: [[0, 0], [20, 0]],

    shocks: [{ x: ex, z: -ey, t0: snap, rings: 4, gap: 0.16, dur: 1.4, radius: 15 }],
    ellipses: [{ cx: lonX(136), cy: mercY(35.5), rx: 17, ry: 19, rot: 0.1, start: -2.6, t0: 4.55, draw: 0.45, t1: 6.4, seed: 5, width: 7 }],

    labels: [
      { text: '日本', lon: 136, lat: 52, t0: 4.85, t1: 6.4, size: 46 },
      { text: '太平洋プレート', lon: 151.5, lat: 33, t0: 7.55, t1: 10.0, size: 42 },
      { text: '北米プレート', lon: 147.5, lat: 46, t0: 7.8, t1: 10.0, size: 42 },
      { text: 'ユーラシアプレート', lon: 130.5, lat: 40.5, t0: 8.05, t1: 10.0, size: 42 },
      { text: 'フィリピン海プレート', lon: 135.5, lat: 26.5, t0: 8.3, t1: 10.0, size: 42 },
      { text: '年に約8cm', lon: 152.5, lat: 39.6, t0: 8.95, t1: 10.0, size: 36 },
      { text: '年に約4cm', lon: 139.5, lat: 29.3, t0: 9.15, t1: 10.0, size: 36 },
      { text: '海のプレート', lon: 149.2, lat: 35.0, h: 2.4, t0: 10.75, t1: 16.2, size: 44 },
      { text: '陸のプレート', lon: 141.2, lat: 40.5, h: 2.4, t0: 11.25, t1: 16.2, size: 44 },
      { text: '日本海溝', lon: 145.2, lat: 40.9, h: 0.5, t0: 11.7, t1: 16.2, size: 36 },
      { text: 'ひずみ', lon: 143.4, lat: 37.3, h: 2.4, t0: 13.5, t1: snap, size: 46, color: a => `rgba(255,170,150,${0.95 * a})` },
    ],

    keywords: [
      { text: '約1割', t0: kw1, t1: 6.35, y: 55, color: 'red', size: 190 },
      { text: '4枚のプレート', t0: kw2, t1: 19.4, y: 46, size: 126 },
    ],
    caption: { t0: 3.6, t1: 6.4, html: '世界のM6以上の地震 1651回のうち 186回が日本周辺<small>2004〜2013年／東経122〜150°・北緯24〜46°（USGS 地震カタログ）</small><small>日本の面積は世界の陸地のわずか約0.25%</small>' },
    legend: { t0: 17.0, t1: 19.45, html: '<div>震源の深さ</div><div class="depth"></div><div class="ticks"><span>0km</span><span>200</span><span>400</span><span>600km</span></div><div class="src">USGS 地震カタログ M4.5以上 1995〜2024年（24,293回）</div>' },
    voiceCredit: { t0: 16.9, t1: 19.45 },
    wipe: { t0: 19.52, dur: 0.42 },

    sfx: [
      [0.0, 'whoosh_big', -4], [0.02, 'sub_hit', -8], [0.15, 'tick_bed', -9],
      [3.0, 'whoosh_big', -5], [3.35, 'tick_bed', -12], [4.55, 'scribble', -10], [4.85, 'blip', -12],
      [kw1, 'impact', -4], [kw1 + 0.02, 'shimmer', -12],
      [6.45, 'whoosh', -6], [7.0, 'line_draw', -9], [7.55, 'blip', -12], [7.8, 'blip', -13], [8.05, 'blip', -12], [8.3, 'blip', -13],
      [8.6, 'air_rumble', -11], [8.95, 'blip', -14],
      [9.95, 'whoosh', -6], [10.45, 'pop', -5], [11.0, 'pop', -7], [11.25, 'blip', -13], [11.7, 'blip', -14],
      [snap - 2.2, 'creak', -6], [snap, 'quake', -7], [snap, 'impact', -10], [snap, 'sub_hit', -8],
      [16.25, 'pop_out', -11], [16.3, 'whoosh_big', -6], [16.9, 'tick_bed', -13],
      [kw2, 'impact', -5], [kw2 + 0.02, 'shimmer', -11],
      [19.5, 'whoosh_big', -5], [19.86, 'sub_hit', -6],
    ],
    music: { bpm: 120, breakAt: 12.85, rebuild: 12.95, hit: kw2, calm: 18.0, end: 19.86, tapeStop: false },
    credits: [],
  };
  return T;
}
